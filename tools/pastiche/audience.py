"""Audience loop: what each published post did, and what that teaches the topic scout.

One line per reading goes into episodes/audience.jsonl (append-only: a later reading of the same post
replaces the earlier one in every calculation). Posts are judged by their MULTIPLE of our own median on the
same platform, never by raw views, because raw views mostly measure how big the account already is.

Learned weights nudge the topic scorer's buckets (money, everyday, chain, surprise, india). They stay at 1.0
until there's enough evidence, and they are clamped: the audience advises, Gato's taste decides.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from statistics import median

from . import paths

PLATFORMS = ("yt", "ig")
MIN_POSTS = 4          # per platform: a median of fewer posts isn't a median
MIN_BUCKET = 3         # posts carrying a bucket before that bucket's weight may move
CLAMP = (0.75, 1.5)
METRICS = ("views", "likes", "comments", "shares", "saves", "follows", "hold3", "watched")


def _file(f: Path | None = None) -> Path:
    return f or (paths.ROOT / "episodes" / "audience.jsonl")


def log(slug: str, platform: str, *, title: str = "", hook: str = "", theme: str = "", url: str = "",
        date: str | None = None, file: Path | None = None, **metrics: float | None) -> dict:
    """Append one reading. `hold3` / `watched` are percentages; `theme` is what the comments argued about."""
    if platform not in PLATFORMS:
        raise ValueError(f"platform must be one of {PLATFORMS}, got {platform!r}")
    unknown = set(metrics) - set(METRICS)
    if unknown:
        raise ValueError(f"unknown metrics: {sorted(unknown)}")
    got = {k: v for k, v in metrics.items() if v is not None}
    if "views" not in got:
        raise ValueError("views is required: every comparison is built on it")
    for k, v in got.items():
        if v < 0 or (k in ("hold3", "watched") and v > 1000):   # loops push 'watched' past 100%
            raise ValueError(f"{k}={v} is not a plausible value")
    prev = next((r for r in latest(file) if (r["slug"], r["platform"]) == (slug, platform)), {})
    row = {"date": date or dt.date.today().isoformat(), "slug": slug, "platform": platform,
           "title": title or prev.get("title", ""), "hook": hook or prev.get("hook", ""),
           "theme": theme or prev.get("theme", ""), "url": url or prev.get("url", ""), **got}
    f = _file(file)
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def latest(file: Path | None = None) -> list[dict]:
    """The newest reading of each (slug, platform)."""
    f = _file(file)
    if not f.exists():
        return []
    out: dict[tuple[str, str], dict] = {}
    for ln in f.read_text().splitlines():
        if ln.strip():
            r = json.loads(ln)
            out[(r["slug"], r["platform"])] = r
    return list(out.values())


def youtube_stats(url: str) -> dict:
    """Public numbers of one YouTube video via yt-dlp: no login, nothing downloaded."""
    import yt_dlp
    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "skip_download": True}) as y:
        i = y.extract_info(url, download=False, process=False)
    return {"title": i.get("title") or "", "views": i.get("view_count"), "likes": i.get("like_count"),
            "comments": i.get("comment_count")}


def buckets_of(row: dict) -> list[str]:
    from .topics import BUCKETS, _has, _norm
    text = _norm(f"{row.get('title', '')} {row.get('hook', '')}")
    return [name for name, (_, terms) in BUCKETS.items() if any(_has(text, t) for t in terms)]


def scored(file: Path | None = None) -> list[dict]:
    """Latest rows plus `multiple` (None until the platform has MIN_POSTS) and `buckets`."""
    rows = latest(file)
    out = []
    for p in PLATFORMS:
        mine = [r for r in rows if r["platform"] == p]
        med = median(r["views"] for r in mine) if len(mine) >= MIN_POSTS else 0
        out += [{**r, "multiple": round(r["views"] / med, 2) if med else None, "buckets": buckets_of(r)} for r in mine]
    return sorted(out, key=lambda r: -(r["multiple"] or 0))


def weights(file: Path | None = None) -> dict[str, float]:
    """Bucket -> learned multiplier. Empty until the evidence clears both thresholds."""
    by: dict[str, list[tuple[str, float]]] = {}
    for r in scored(file):
        if r["multiple"] is not None:
            for b in r["buckets"]:
                by.setdefault(b, []).append((r["slug"], r["multiple"]))
    lo, hi = CLAMP
    # count episodes, not rows: one episode posted on both platforms is one piece of evidence
    return {b: round(min(hi, max(lo, median(m for _, m in ms))), 2)
            for b, ms in by.items() if len({s for s, _ in ms}) >= MIN_BUCKET}


def report(file: Path | None = None, out: Path | None = None) -> tuple[Path, str]:
    rows, w = scored(file), weights(file)
    lines = ["# Audience", "_Generated by `pastiche audience report` from `audience.jsonl`. Ranked by multiple of our own median, not by views._", ""]
    if not rows:
        lines.append("No posts logged yet. After an episode goes live: `/learn <slug> <numbers>`.")
    else:
        lines += ["| post | platform | views | × median | 3 s hold | watched | shares/1k | what they argued about |", "|---|---|---|---|---|---|---|---|"]
        pct = lambda r, k: f"{r[k]:g}%" if k in r else "·"
        for r in rows:
            sh = f"{1000 * r['shares'] / r['views']:.1f}" if r.get("shares") is not None and r["views"] else "·"
            lines.append(f"| {r['slug']} | {r['platform']} | {r['views']:,.0f} | {r['multiple'] if r['multiple'] is not None else 'too few posts'} | "
                         f"{pct(r, 'hold3')} | {pct(r, 'watched')} | {sh} | {(r.get('theme') or '·').replace('|', '/')} |")
        for p in PLATFORMS:
            n = sum(r["platform"] == p for r in rows)
            if 0 < n < MIN_POSTS:
                lines += ["", f"{p}: {n} of {MIN_POSTS} posts needed before multiples mean anything."]
        lines += ["", "## What the topic scout learned"]
        lines += [f"- {b}: ×{v}" for b, v in sorted(w.items(), key=lambda kv: -kv[1])] or \
                 [f"- Nothing yet: a bucket needs {MIN_BUCKET} episodes on a platform with {MIN_POSTS}+ posts."]
    txt = "\n".join(lines) + "\n"
    f = out or (paths.ROOT / "episodes" / "AUDIENCE.md")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(txt)
    return f, txt
