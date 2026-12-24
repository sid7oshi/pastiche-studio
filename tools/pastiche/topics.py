"""Topic scout: pull today's stories from ANI (RSS) and Hacker News (API), rank them for KNOCK-ON.

KNOCK-ON's formula (memory/feedback.md): a weird cause -> effect chain, real facts, something a common
viewer lives (their money, their wedding, their phone), and a twist that pays off. This module scores
headlines against that formula, removes what we already covered, boosts stories that show up on both
feeds (a global tech story with an Indian knock-on is the EP01 shape), and writes a ranked shortlist to
projects/_topics/<date>.md (+ .json) for /brief to pick from.

Sources (both free, no key):
- ANI: official RSS feeds listed at https://aninews.in/rss-feed/ (ANI has no public REST API). aninews.in
  answers automated clients with HTTP 403 (bot wall, Dec 2026), so each section falls back to Google News'
  public RSS search scoped to that ANI section (`site:aninews.in/news/<section>`): ANI's own headlines, links
  resolve to ANI. We never spoof a browser to get past a bot wall.
- Hacker News: Algolia search API (front page + last 24 h), falling back to the Firebase API.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from email.utils import parsedate_to_datetime
from pathlib import Path

from . import audience, paths

UA = "pastiche-topic-scout/1.0"
TIMEOUT = 20

ANI_FEEDS = {
    "national": "https://aninews.in/rss/feed/category/national.xml",
    "business": "https://aninews.in/rss/feed/category/business.xml",
    "tech": "https://aninews.in/rss/feed/category/tech.xml",
    "science": "https://aninews.in/rss/feed/category/tech/science.xml",
    "health": "https://aninews.in/rss/feed/category/health.xml",
    "world": "https://aninews.in/rss/feed/category/world.xml",
    "out-of-box": "https://aninews.in/rss/feed/category/entertainment/out-of-box.xml",
}
GNEWS = "https://news.google.com/rss/search?q={q}+when:2d&hl=en-IN&gl=IN&ceid=IN:en"
# Google News indexes ANI's national/business/world/out-of-box paths well; tech/science/health thinly, so those
# are keyword searches scoped to the ANI domain.
ANI_GNEWS_Q = {"national": "site:aninews.in/news/national", "business": "site:aninews.in/news/business",
               "world": "site:aninews.in/news/world", "out-of-box": "site:aninews.in/news/entertainment/out-of-box",
               "tech": "site:aninews.in (technology OR AI OR smartphone OR internet)",
               "science": "site:aninews.in (science OR ISRO OR researchers OR study)",
               "health": "site:aninews.in (health OR doctors OR hospital OR disease)"}
MIRROR_PAUSE = 1.5  # seconds between mirror calls: Google News answers bursts with HTTP 429
GNEWS_ANI_SEARCH = "https://news.google.com/rss/search?q={q}+when:{days}d&hl=en-IN&gl=IN&ceid=IN:en"
HN_FRONT = "https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage=60"
HN_RECENT = "https://hn.algolia.com/api/v1/search_by_date?tags=story&numericFilters=points%3E80,created_at_i%3E{since}&hitsPerPage=60"
HN_FIREBASE_TOP = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_FIREBASE_ITEM = "https://hacker-news.firebaseio.com/v0/item/{id}.json"

# --- the KNOCK-ON formula as weighted keyword buckets (lower-case, word-boundary matched) ---------------
BUCKETS: dict[str, tuple[float, list[str]]] = {
    "money": (3.0, ["price", "prices", "cost", "costlier", "cheaper", "expensive", "inflation", "rupee", "₹", "salary",
                    "salaries", "emi", "tax", "gst", "tariff", "tariffs", "billion", "crore", "lakh", "market", "shortage",
                    "demand", "supply", "bill", "fees", "fare", "fares", "subsidy", "loan", "rent", "wages", "jobs", "layoffs"]),
    "everyday": (2.0, ["phone", "smartphone", "food", "onion", "onions", "tomato", "petrol", "diesel", "train", "metro",
                       "wedding", "weddings", "school", "exam", "exams", "cricket", "ipl", "chatgpt", "ai", "upi", "electricity",
                       "water", "milk", "rice", "sugar", "gold", "flight", "flights", "internet", "app", "apps", "car", "cars",
                       "ev", "battery", "chips", "chip", "ram", "memory", "laptop", "game", "games", "movie", "festival",
                       "diwali", "monsoon", "heatwave", "pollution", "astrology"]),
    "chain": (2.5, ["because", "due to", "leads to", "led to", "impact", "effect", "ripple", "why", "how", "after",
                    "surge", "surges", "spike", "spikes", "soar", "soars", "drop", "drops", "plunge", "plunges", "boom",
                    "crash", "ban", "banned", "blamed", "linked", "causes", "caused", "driving", "behind"]),
    "surprise": (1.5, ["record", "first", "unexpected", "weird", "strange", "secret", "secretly", "hidden", "nobody",
                       "biggest", "largest", "doubled", "tripled", "viral", "study", "researchers", "scientists", "data shows"]),
    "india": (2.0, ["india", "indian", "indians", "delhi", "mumbai", "bengaluru", "bangalore", "chennai", "kolkata",
                    "hyderabad", "pune", "rbi", "sebi", "isro", "modi"]),
}
# Hard news is not knock-on material: we explain chains, we don't cover tragedies.
PENALTY = (-6.0, ["killed", "dies", "died", "death", "dead", "murder", "rape", "attack", "terror", "terrorist", "accident",
                  "crash kills", "injured", "arrested", "condolences", "funeral", "obituary", "rally", "poll results",
                  "lok sabha", "rajya sabha", "minister meets", "pays tribute", "inaugurates", "bilateral"])

# Topics we already made (or have queued): never suggest them again. Extend via projects/_topics/covered.txt.
COVERED_DEFAULT = ["chatgpt phone ram memory prices", "gta 6 sick day billion", "astrology manglik wedding kundli"]
STOP = {"the", "a", "an", "of", "to", "in", "on", "for", "and", "or", "is", "are", "was", "with", "by", "at", "as", "from",
        "its", "it", "this", "that", "be", "has", "have", "will", "can", "after", "how", "why", "new", "says", "said"}


@dataclass
class Story:
    title: str
    url: str
    source: str            # "ani:<feed>" or "hn"
    published: str = ""    # ISO 8601
    summary: str = ""
    points: int = 0
    comments: int = 0
    score: float = 0.0
    why: list[str] = field(default_factory=list)
    angle: str = ""


# --------------------------------------------------------------------------------------- fetching
def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:  # pragma: no cover
        ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as r:
        return r.read()


def _get_patient(url: str, tries: int = 3) -> bytes:
    """GET with a pause before each call and backoff on HTTP 429 (rate limit)."""
    for i in range(tries):
        time.sleep(MIRROR_PAUSE * (2 ** i) if i else MIRROR_PAUSE)
        try:
            return _get(url)
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
    raise RuntimeError("unreachable")


def parse_rss(xml_bytes: bytes, source: str) -> list[Story]:
    """Parse an RSS 2.0 feed into Stories. Tolerates missing fields and HTML in descriptions."""
    root = ET.fromstring(xml_bytes)
    out: list[Story] = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title or not link:
            continue
        desc = re.sub(r"<[^>]+>", " ", item.findtext("description") or "")
        desc = re.sub(r"\s+", " ", desc).strip()
        pub = ""
        raw = item.findtext("pubDate")
        if raw:
            try:
                pub = parsedate_to_datetime(raw).astimezone(dt.timezone.utc).isoformat()
            except (TypeError, ValueError):
                pub = ""
        title = re.sub(r"\s+-\s+ANI News$", "", title)  # Google News suffixes the publisher
        out.append(Story(title=title, url=link, source=source, published=pub, summary=desc[:400]))
    return out


def parse_hn_algolia(payload: dict) -> list[Story]:
    out = []
    for h in payload.get("hits", []):
        title = (h.get("title") or h.get("story_title") or "").strip()
        if not title:
            continue
        oid = h.get("objectID")
        url = h.get("url") or f"https://news.ycombinator.com/item?id={oid}"
        pub = ""
        if h.get("created_at_i"):
            pub = dt.datetime.fromtimestamp(h["created_at_i"], dt.timezone.utc).isoformat()
        out.append(Story(title=title, url=url, source="hn", published=pub,
                         points=int(h.get("points") or 0), comments=int(h.get("num_comments") or 0),
                         summary=f"https://news.ycombinator.com/item?id={oid}"))
    return out


def fetch_ani(feeds: dict[str, str] | None = None, errors: list[str] | None = None) -> list[Story]:
    stories: list[Story] = []
    for name, url in (feeds or ANI_FEEDS).items():
        try:
            stories += parse_rss(_get(url), f"ani:{name}")
            continue
        except Exception as e:  # one dead feed must not kill the scout
            first = f"{type(e).__name__}: {e}"
        mirror = GNEWS.format(q=urllib.parse.quote_plus(ANI_GNEWS_Q.get(name, f"site:aninews.in/news/{name}")))
        try:
            got = parse_rss(_get_patient(mirror), f"ani:{name}")
            stories += got
            if errors is not None:
                errors.append(f"ANI {name}: direct feed refused ({first}); used Google News mirror ({len(got)} items)")
        except Exception as e:
            if errors is not None:
                errors.append(f"ANI {name}: direct ({first}) and mirror ({type(e).__name__}: {e}) both failed")
    return stories


def search_ani(query: str, days: int = 30, limit: int = 20) -> list[Story]:
    """ANI's own headlines about a subject, newest first (Google News index of aninews.in; ANI has no search API)."""
    if not query.strip():
        raise ValueError("search_ani needs a query")
    url = GNEWS_ANI_SEARCH.format(q=urllib.parse.quote_plus(f"site:aninews.in {query.strip()}"), days=max(1, int(days)))
    got = parse_rss(_get_patient(url), "ani:search")
    # ANI's tag pages ("Crop Prices", "Latest News on onion") come back as items: they aren't stories
    got = [s for s in got if len(s.title.split()) > 3 and not s.title.lower().startswith("latest news on ")]
    return sorted(got, key=lambda s: s.published, reverse=True)[:limit]


def fetch_hn(now: dt.datetime | None = None, errors: list[str] | None = None) -> list[Story]:
    now = now or dt.datetime.now(dt.timezone.utc)
    since = int((now - dt.timedelta(hours=36)).timestamp())
    stories: list[Story] = []
    for url in (HN_FRONT, HN_RECENT.format(since=since)):
        try:
            stories += parse_hn_algolia(json.loads(_get(url)))
        except Exception as e:
            if errors is not None:
                errors.append(f"HN algolia: {type(e).__name__}: {e}")
    if not stories:  # Algolia down: fall back to the official Firebase API
        try:
            for i in json.loads(_get(HN_FIREBASE_TOP))[:40]:
                it = json.loads(_get(HN_FIREBASE_ITEM.format(id=i)))
                if it and it.get("type") == "story" and it.get("title"):
                    stories.append(Story(title=it["title"], url=it.get("url") or f"https://news.ycombinator.com/item?id={i}",
                                         source="hn", points=int(it.get("score") or 0),
                                         comments=int(it.get("descendants") or 0),
                                         published=dt.datetime.fromtimestamp(it.get("time", 0), dt.timezone.utc).isoformat()))
        except Exception as e:
            if errors is not None:
                errors.append(f"HN firebase: {type(e).__name__}: {e}")
    return stories


# --------------------------------------------------------------------------------------- scoring
def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower())


def _has(text: str, term: str) -> bool:
    if term == "₹":
        return "₹" in text or "rs." in text or "rs " in text
    return re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", text) is not None


def tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 and w not in STOP}


def score_story(s: Story, learned: dict[str, float] | None = None) -> Story:
    """`learned` = audience multipliers per bucket (audience.weights()); none = the formula as written."""
    learned = learned or {}
    text = _norm(f"{s.title} {s.summary if not s.source == 'hn' else ''}")
    score, why = 0.0, []
    for name, (w, terms) in BUCKETS.items():
        hits = [t for t in terms if _has(text, t)]
        if hits:
            k = learned.get(name, 1.0)
            score += w * k * min(len(hits), 2)  # two hits max per bucket: no keyword stuffing
            why.append(f"{name}: {', '.join(hits[:3])}" + (f" (audience ×{k})" if k != 1.0 else ""))
    pw, pterms = PENALTY
    bad = [t for t in pterms if _has(text, t)]
    if bad:
        score += pw
        why.append(f"hard news: {', '.join(bad[:2])}")
    if s.source == "hn":  # engagement signal, log-scaled so one mega-thread doesn't dominate
        eng = math.log10(1 + s.points) + 0.5 * math.log10(1 + s.comments)
        score += eng
        why.append(f"hn: {s.points} pts, {s.comments} comments")
    if "?" in s.title:
        score += 0.5
    s.score, s.why = round(score, 2), why
    s.angle = suggest_angle(s)
    return s


def suggest_angle(s: Story) -> str:
    """A KNOCK-ON style question to start the brief from (a prompt for the writer, not a claim)."""
    t = s.title.rstrip(".")
    low = t.lower()
    if any(_has(low, w) for w in BUCKETS["money"][1]):
        return f"Is “{t}” quietly changing what you pay?"
    if s.source == "hn":
        return f"What happens in India when “{t}” lands?"
    return f"What's the weird chain behind “{t}”?"


def load_covered(extra_file: Path | None = None) -> list[set[str]]:
    lines = list(COVERED_DEFAULT)
    f = extra_file or (paths.ROOT / "projects" / "_topics" / "covered.txt")
    if f.exists():
        lines += [ln.strip() for ln in f.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    return [tokens(ln) for ln in lines]


def is_covered(s: Story, covered: list[set[str]]) -> bool:
    tk = tokens(s.title)
    return any(len(tk & c) >= 2 for c in covered)


def dedupe(stories: list[Story]) -> list[Story]:
    """Collapse near-identical headlines (same story on several ANI feeds, or HN front page + recent)."""
    kept: list[Story] = []
    seen_urls: set[str] = set()
    for s in sorted(stories, key=lambda x: -x.score):
        if s.url in seen_urls:
            continue
        tk = tokens(s.title)
        fam = s.source.split(":")[0]  # only collapse within a feed family: an ANI+HN pair IS the signal
        if any(k.source.split(":")[0] == fam and
               len(tk & tokens(k.title)) >= max(3, int(0.6 * min(len(tk), len(tokens(k.title))))) for k in kept):
            continue
        seen_urls.add(s.url)
        kept.append(s)
    return kept


def cross_boost(stories: list[Story], bonus: float = 2.0) -> None:
    """A topic on BOTH feeds (global tech story + Indian news) is the EP01 shape: boost both sides."""
    ani = [s for s in stories if s.source.startswith("ani")]
    hn = [s for s in stories if s.source == "hn"]
    for a in ani:
        ta = tokens(a.title) - {"india", "indian"}
        for h in hn:
            shared = ta & tokens(h.title)
            if len(shared) >= 2 or any(len(w) >= 6 for w in shared):
                for s in (a, h):
                    if "cross-source" not in " ".join(s.why):
                        s.score = round(s.score + bonus, 2)
                        s.why.append(f"cross-source: {', '.join(sorted(shared)[:3])}")


def rank(stories: list[Story], covered: list[set[str]] | None = None, limit: int = 15,
         learned: dict[str, float] | None = None) -> list[Story]:
    covered = covered if covered is not None else load_covered()
    scored = [score_story(s, learned) for s in stories]
    scored = [s for s in scored if not is_covered(s, covered)]
    cross_boost(scored)
    return [s for s in dedupe(scored) if s.score > 0][:limit]


# --------------------------------------------------------------------------------------- output
def render_md(ranked: list[Story], when: dt.datetime, errors: list[str], n_in: int) -> str:
    lines = [f"# Topic scout · {when:%Y-%m-%d %H:%M} UTC",
             f"_{n_in} stories in from ANI (RSS) + Hacker News (API) → {len(ranked)} KNOCK-ON candidates. "
             "Scored on money · everyday life · cause→effect · surprise · India; hard news penalised; covered topics removed._",
             "", "Pick one, then `/brief` it. Every claim still needs primary sources (non-negotiable 4).", "",
             "| # | score | source | headline | why |", "|---|---|---|---|---|"]
    for i, s in enumerate(ranked, 1):
        title = s.title.replace("|", "/")
        lines.append(f"| {i} | {s.score} | {s.source} | [{title}]({s.url}) | {'; '.join(s.why).replace('|', '/')} |")
    lines += ["", "## Starting angles (prompts, not claims)"]
    lines += [f"{i}. {s.angle}" for i, s in enumerate(ranked[:8], 1)]
    if errors:
        lines += ["", "## Feed notes", *[f"- {e}" for e in errors]]
    return "\n".join(lines) + "\n"


def scout(limit: int = 15, out_dir: Path | None = None, now: dt.datetime | None = None,
          ani: list[Story] | None = None, hn: list[Story] | None = None,
          covered_file: Path | None = None, audience_file: Path | None = None) -> tuple[Path, list[Story], list[str]]:
    """Fetch both feeds (or use the given lists), rank, write <out_dir>/<date>.md + .json."""
    now = now or dt.datetime.now(dt.timezone.utc)
    errors: list[str] = []
    ani = ani if ani is not None else fetch_ani(errors=errors)
    hn = hn if hn is not None else fetch_hn(now, errors=errors)
    ranked = rank(ani + hn, covered=load_covered(covered_file), limit=limit, learned=audience.weights(audience_file))
    out_dir = out_dir or (paths.ROOT / "projects" / "_topics")
    out_dir.mkdir(parents=True, exist_ok=True)
    md = out_dir / f"{now:%Y-%m-%d}.md"
    md.write_text(render_md(ranked, now, errors, len(ani) + len(hn)))
    (out_dir / f"{now:%Y-%m-%d}.json").write_text(json.dumps(
        {"generated": now.isoformat(), "n_in": len(ani) + len(hn), "errors": errors,
         "candidates": [asdict(s) for s in ranked]}, indent=1, ensure_ascii=False))
    return md, ranked, errors
