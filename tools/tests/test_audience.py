"""Audience loop: logging, multiples against our own median, learned weights and their guard rails (no network)."""
import json

import pytest

from pastiche import audience as A
from pastiche import topics as T


@pytest.fixture
def f(tmp_path):
    return tmp_path / "audience.jsonl"


def _post(f, slug, views, title="plain", platform="yt", **kw):
    return A.log(slug, platform, title=title, views=views, file=f, **kw)


def test_log_validates_and_appends(f):
    with pytest.raises(ValueError, match="platform"):
        A.log("a", "tiktok", views=1, file=f)
    with pytest.raises(ValueError, match="views is required"):
        A.log("a", "yt", likes=3, file=f)
    with pytest.raises(ValueError, match="plausible"):
        A.log("a", "yt", views=-1, file=f)
    with pytest.raises(ValueError, match="unknown"):
        A.log("a", "yt", views=1, vibes=9, file=f)
    assert not f.exists()
    _post(f, "a", 10)
    assert json.loads(f.read_text())["views"] == 10


def test_newer_reading_replaces_older_and_keeps_text(f):
    _post(f, "a", 10, title="Onion prices", theme="farmers vs traders")
    A.log("a", "yt", views=500, file=f)
    (row,) = A.latest(f)
    assert row["views"] == 500 and row["title"] == "Onion prices" and row["theme"] == "farmers vs traders"
    assert len(f.read_text().splitlines()) == 2


def test_no_multiple_until_enough_posts_per_platform(f):
    for i in range(3):
        _post(f, f"e{i}", 100)
        _post(f, f"e{i}", 100, platform="ig")
    assert all(r["multiple"] is None for r in A.scored(f)) and A.weights(f) == {}
    _post(f, "e3", 400)
    assert {r["platform"] for r in A.scored(f) if r["multiple"] is not None} == {"yt"}
    assert A.scored(f)[0]["slug"] == "e3" and A.scored(f)[0]["multiple"] == 4.0


def test_weights_need_three_episodes_and_are_clamped(f):
    for i in range(4):
        _post(f, f"dull{i}", 100)
    _post(f, "m1", 900, "Onion prices")
    _post(f, "m2", 900, "Petrol prices")
    assert "money" not in A.weights(f)
    _post(f, "m3", 900, "Gold prices")
    assert A.weights(f)["money"] == A.CLAMP[1]


def test_one_episode_on_two_platforms_is_one_piece_of_evidence(f):
    for p in A.PLATFORMS:
        for i in range(4):
            _post(f, f"dull{i}", 100, platform=p)
        _post(f, "m1", 900, "Onion prices", platform=p)
        _post(f, "m2", 900, "Gold prices", platform=p)
    assert "money" not in A.weights(f)


def test_learned_weight_moves_the_scout_and_says_so():
    base = T.score_story(T.Story("prices", "u", "ani:x"))
    up = T.score_story(T.Story("prices", "u", "ani:x"), {"money": 1.5})
    assert base.score == pytest.approx(3.0) and up.score == pytest.approx(4.5)
    assert "audience ×1.5" in up.why[0] and "audience" not in base.why[0]


def test_report_empty_then_filled(f, tmp_path):
    out = tmp_path / "A.md"
    assert "No posts logged yet" in A.report(f, out)[1]
    _post(f, "a", 0, shares=0)                       # zero views must not divide
    _post(f, "b", 1000, shares=20, hold3=71.5, theme="a|b")
    txt = A.report(f, out)[1]
    assert "| b | yt | 1,000 | too few posts | 71.5% | · | 20.0 | a/b |" in txt and "2 of 4 posts" in txt


def test_cli_log_uses_public_youtube_numbers(sandbox_root, monkeypatch, capsys):
    from pastiche import cli
    monkeypatch.setattr(A, "youtube_stats", lambda url: {"title": "T", "views": 50, "likes": 5, "comments": None})
    assert cli.main(["audience", "log", "ep", "--platform", "yt", "--url", "http://y", "--likes", "9"]) == 0
    row = json.loads(capsys.readouterr().out)
    assert (row["title"], row["views"], row["likes"]) == ("T", 50, 9) and "comments" not in row
    assert cli.main(["audience", "log", "ep2", "--platform", "ig"]) == 1
    assert cli.main(["audience", "report"]) == 0 and (sandbox_root / "episodes/AUDIENCE.md").exists()


def test_ani_search_scopes_filters_and_sorts(monkeypatch):
    item = "<item><title>{t} - ANI News</title><link>{u}</link><pubDate>{d}</pubDate></item>"
    xml = "<rss><channel>" + "".join(item.format(t=t, u=u, d=d) for t, u, d in [
        ("Onion prices cool in Delhi", "a", "Mon, 07 Dec 2026 01:00:00 GMT"), ("Latest News on onion", "b", "Tue, 08 Dec 2026 01:00:00 GMT"),
        ("Crop Prices", "d", "Tue, 08 Dec 2026 02:00:00 GMT"),
        ("Onion prices soar in Delhi", "c", "Wed, 09 Dec 2026 01:00:00 GMT")]) + "</channel></rss>"
    seen = {}
    monkeypatch.setattr(T, "_get", lambda url: seen.update(url=url) or xml.encode())
    assert [s.title for s in T.search_ani("onion prices", days=7)] == ["Onion prices soar in Delhi", "Onion prices cool in Delhi"]
    assert "site%3Aaninews.in+onion+prices+when:7d" in seen["url"]
    with pytest.raises(ValueError):
        T.search_ani("  ")
