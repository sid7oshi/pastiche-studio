"""Topic scout: parsing, scoring, dedupe, covered-topic removal, cross-source boost, rendering (no network)."""
import datetime as dt
import json
from pathlib import Path

import pytest

from pastiche import topics as T

FIX = Path(__file__).parent / "fixtures" / "topics"
NOW = dt.datetime(2026, 12, 8, 6, 0, tzinfo=dt.timezone.utc)


@pytest.fixture
def ani():
    return T.parse_rss((FIX / "ani_business.xml").read_bytes(), "ani:business")


@pytest.fixture
def hn():
    return T.parse_hn_algolia(json.loads((FIX / "hn_front.json").read_text()))


def test_parse_rss_skips_empty_and_strips_html(ani):
    assert [s.title for s in ani][:2] == ["Onion prices soar 40% in Delhi after monsoon damage, traders say",
                                          "Minister inaugurates new office complex in Lucknow"]
    assert len(ani) == 4                                  # the empty-title item is dropped
    assert "<" not in ani[0].summary and "surged" in ani[0].summary
    assert ani[0].published.startswith("2026-12-08T01:00:00")  # +0530 converted to UTC
    assert ani[2].published == ""                         # unparseable date tolerated


def test_parse_hn_fallbacks(hn):
    assert len(hn) == 3
    lisp = next(s for s in hn if "Lisp" in s.title)
    assert lisp.url == "https://news.ycombinator.com/item?id=102"     # Show HN without url -> HN thread
    fares = next(s for s in hn if "fares" in s.title)
    assert fares.published == "" and fares.points == 300              # story_title fallback, no timestamp


def test_score_rewards_formula_and_penalises_hard_news(ani):
    onion, minister, chip, crash = [T.score_story(s) for s in ani]
    assert onion.score > 8 and any(w.startswith("money") for w in onion.why) and any(w.startswith("india") for w in onion.why)
    assert minister.score < 0 and any("hard news" in w for w in minister.why)
    assert crash.score < 0
    assert chip.score > minister.score


def test_bucket_hits_are_capped():
    s = T.score_story(T.Story("price prices cost costlier cheaper expensive", "u", "ani:x"))
    assert s.score == pytest.approx(6.0)                  # money weight 3.0 x max 2 hits


def test_word_boundaries():
    assert T._has("the ai boom", "ai") and not T._has("the rain fell", "ai")
    assert T._has("costs ₹500", "₹") and T._has("costs rs. 500", "₹")


def test_covered_topics_removed(tmp_path, ani, hn):
    extra = tmp_path / "covered.txt"
    extra.write_text("# done\nonion prices delhi\n")
    cov = T.load_covered(extra)
    ranked = T.rank(ani + hn, covered=cov)
    assert not any("Onion" in s.title for s in ranked)
    assert T.is_covered(T.Story("Manglik kundli match ruins wedding", "u", "ani:x"), T.load_covered(tmp_path / "none.txt"))


def test_cross_source_boost_and_dedupe(ani, hn):
    ranked = T.rank(ani + hn, covered=[])
    chip_ani = next(s for s in ranked if s.source.startswith("ani") and "chip" in s.title.lower())
    chip_hn = next(s for s in ranked if s.source == "hn" and "DRAM" in s.title)
    assert any("cross-source" in w for w in chip_ani.why) and any("cross-source" in w for w in chip_hn.why)
    assert all(s.score > 0 for s in ranked)               # hard news and zero-score items filtered
    assert [s.score for s in ranked] == sorted([s.score for s in ranked], reverse=True)
    dup = T.dedupe([T.score_story(T.Story("Onion prices soar in Delhi markets today", "a", "ani:a")),
                    T.score_story(T.Story("Onion prices soar in Delhi markets", "b", "ani:b"))])
    assert len(dup) == 1


def test_scout_writes_md_and_json_offline(tmp_path, ani, hn):
    md, ranked, errors = T.scout(limit=5, out_dir=tmp_path, now=NOW, ani=ani, hn=hn, covered_file=tmp_path / "none.txt")
    assert md.name == "2026-12-08.md" and errors == []
    text = md.read_text()
    assert "| # | score | source | headline | why |" in text and "Starting angles" in text
    data = json.loads((tmp_path / "2026-12-08.json").read_text())
    assert data["n_in"] == len(ani) + len(hn) and len(data["candidates"]) == len(ranked) <= 5


def test_fetch_errors_are_collected_not_raised(monkeypatch):
    def boom(url):
        raise OSError("offline")
    monkeypatch.setattr(T, "_get", boom)
    errs: list[str] = []
    assert T.fetch_ani({"x": "http://nope"}, errs) == [] and "both failed" in errs[0]
    errs2: list[str] = []
    assert T.fetch_hn(NOW, errs2) == [] and any("firebase" in e for e in errs2)


def test_cli_topics_offline(tmp_path, monkeypatch, ani, hn, capsys):
    from pastiche import cli
    monkeypatch.setattr(T, "fetch_ani", lambda errors=None: ani)
    monkeypatch.setattr(T, "fetch_hn", lambda now=None, errors=None: hn)
    assert cli.main(["topics", "--limit", "3", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "->" in out and " 1. " in out


def test_ani_falls_back_to_google_news_mirror(monkeypatch):
    xml = (FIX / "ani_business.xml").read_bytes().replace(b"</title>\n<link>https://aninews.in/news/business/onion",
                                                          b" - ANI News</title>\n<link>https://aninews.in/news/business/onion")
    def fake(url):
        if "news.google.com" in url:
            assert "site%3Aaninews.in%2Fnews%2Fbusiness" in url
            return xml
        raise OSError("403")
    monkeypatch.setattr(T, "_get", fake)
    errs: list[str] = []
    got = T.fetch_ani({"business": "https://aninews.in/rss/x.xml"}, errs)
    assert len(got) == 4 and got[0].title.endswith("traders say")     # " - ANI News" suffix stripped
    assert "Google News mirror (4 items)" in errs[0]


def test_mirror_retries_on_429(monkeypatch):
    import urllib.error
    calls = {"n": 0}
    def flaky(url):
        calls["n"] += 1
        if calls["n"] < 3:
            raise urllib.error.HTTPError(url, 429, "Too Many Requests", {}, None)
        return b"ok"
    monkeypatch.setattr(T, "_get", flaky)
    assert T._get_patient("http://x") == b"ok" and calls["n"] == 3
