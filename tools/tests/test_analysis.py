import json

import numpy as np
import pytest

from conftest import CUTS
from pastiche import audio, color, cuts, speech
from pastiche.media import probe

FRAME = 1 / 24


# ---------- cuts / pacing ----------

def test_probe(synth_video):
    p = probe(synth_video)
    assert (p.width, p.height) == (320, 180)
    assert abs(p.fps - 24) < 0.01
    assert abs(p.duration - 6.5) < 0.1
    assert p.has_audio and p.orientation == "horizontal" and p.aspect == "16:9"


def test_detect_cuts_finds_every_cut_within_a_frame(synth_video):
    found = [c["t"] for c in cuts.detect_cuts(synth_video)]
    assert len(found) == len(CUTS), found
    for want, got in zip(CUTS, found):
        assert abs(want - got) <= FRAME + 1e-6


def test_merge_close_keeps_stronger():
    merged = cuts.merge_close([{"t": 1.0, "score": 20}, {"t": 1.02, "score": 40}, {"t": 2.0, "score": 15}], 0.1)
    assert merged == [{"t": 1.02, "score": 40}, {"t": 2.0, "score": 15}]


def test_pacing_stats_math():
    st = cuts.pacing_stats([1.0, 2.5, 3.0, 5.0], 6.5)
    assert st["shots"] == 5 and st["cuts"] == 4
    assert st["asl"] == pytest.approx(1.3)
    assert st["median_shot"] == pytest.approx(1.5)
    assert st["cuts_per_min"] == pytest.approx(4 / 6.5 * 60, abs=0.01)
    assert sum(st["shot_length_buckets"].values()) == 5
    assert st["shot_length_buckets"]["0.5-1s"] == 1  # the 0.5 s shot


def test_pacing_shape_builds():
    t = np.cumsum(np.linspace(3.0, 0.3, 30)).tolist()
    st = cuts.pacing_stats(t, t[-1] + 0.3, window=5)
    assert st["acceleration"] == "builds"


def test_shots_from_cuts_ignores_out_of_range():
    assert cuts.shots_from_cuts([-1, 0, 2, 9], 4) == [(0.0, 2), (2, 4)]


# ---------- colour ----------

def test_palette_two_colours():
    img = np.zeros((10, 20, 3), np.uint8)
    img[:, :10] = (255, 0, 0)
    img[:, 10:] = (0, 0, 255)
    pal = color.kmeans_palette(img, k=2)
    assert {p["hex"] for p in pal} == {"#ff0000", "#0000ff"}
    assert all(abs(p["share"] - 0.5) < 0.01 for p in pal)


def test_palette_is_deterministic():
    rng = np.random.default_rng(0)
    img = rng.integers(0, 255, (40, 40, 3), dtype=np.uint8)
    assert color.kmeans_palette(img) == color.kmeans_palette(img)


def test_look_tags():
    warm_dark = np.full((1, 8, 8, 3), (90, 50, 30), np.uint8)
    tags = color.grade_fingerprint(warm_dark)["look"]
    assert "low-key" in tags and "warm" in tags and "flat/soft contrast" in tags


def test_hsv_matches_colorsys():
    import colorsys
    rgb = np.array([[0.2, 0.6, 0.9], [0.9, 0.1, 0.1], [0.5, 0.5, 0.5]], np.float32)
    ours = color.rgb_to_hsv(rgb)
    for o, r in zip(ours, rgb):
        assert np.allclose(o, colorsys.rgb_to_hsv(*r), atol=1e-5)


# ---------- audio ----------

def test_loudness_and_onsets_align_with_cuts(synth_video):
    res = audio.analyze(synth_video, CUTS)
    assert res["has_audio"]
    assert res["loudness"]["integrated_lufs"] is not None
    assert res["cut_alignment"]["cuts_on_onset_ratio"] >= 0.75   # clicks sit exactly on the cuts
    assert res["silence_ratio"] > 0.8


def test_tempo_on_click_track():
    sr = audio.SR
    y = np.zeros(sr * 20, np.float32)
    for t in np.arange(0, 20, 0.5):  # 120 BPM
        i = int(t * sr)
        y[i:i + 200] = np.sin(np.arange(200) * 0.5)
    bpm = audio.tempo(audio.onset_envelope(y))["bpm"]
    assert bpm == pytest.approx(120, abs=3)


def test_cut_alignment_none_safe():
    assert audio.cut_alignment([], np.array([1.0]))["cuts_on_onset_ratio"] is None


# ---------- speech ----------

def test_speech_stats_and_cut_classes():
    words = [{"word": "a", "start": 0.0, "end": 0.4}, {"word": "b", "start": 0.5, "end": 1.0},
             {"word": "c", "start": 2.0, "end": 2.5}]
    st = speech.speech_stats(words, 60)
    assert st["words"] == 3 and st["wpm"] == 3.0 and st["pauses_over_600ms"] == 1
    cv = speech.cuts_vs_speech([0.2, 1.0, 1.5], words)
    assert cv == {"cut_mid_word": pytest.approx(1 / 3, abs=1e-3), "cut_on_word_edge": pytest.approx(1 / 3, abs=1e-3),
                  "cut_in_pause": pytest.approx(1 / 3, abs=1e-3)}


# ---------- end to end ----------

def test_study_end_to_end(synth_video, sandbox_root):
    from pastiche.study import EYE_NOTES_TEMPLATE, study
    out = study(str(synth_video), slug="synth", genre="other", speech="off")
    m = json.loads((out / "metrics.json").read_text())
    assert m["pacing"]["shots"] == 5
    assert len(list((out / "frames").glob("*.jpg"))) >= 5   # 5 shot frames, topped up because cuts are sparse
    assert [f["shot"] for f in m["frames"]] == sorted(f["shot"] for f in m["frames"])
    for f in ("contact.jpg", "palette.png", "analysis.md", "source.json"):
        assert (out / f).exists()
    # eye notes survive a re-run; numbers block is replaced
    a = out / "analysis.md"
    a.write_text(a.read_text().replace("- **Steal this:**", "- **Steal this:** MY NOTE"))
    study(str(synth_video), slug="synth", genre="other", speech="off")
    txt = a.read_text()
    assert "MY NOTE" in txt and txt.count("<!-- AUTO:START") == 1 and EYE_NOTES_TEMPLATE.strip()[:20] in txt
    idx = (sandbox_root / "style/INDEX.md").read_text()
    assert "| [synth](references/synth/analysis.md) | other |" in idx
    sb = (sandbox_root / "style/STYLEBOOK.md").read_text()
    assert "| other | 1 |" in sb and sb.endswith("prose stays\n")
    assert json.loads((sandbox_root / "style/genome.json").read_text())["other"]["n_refs"] == 1


def test_to_json_handles_numpy():
    from pastiche.study import to_json
    out = json.loads(to_json({"a": np.int64(3), "b": np.float32(0.5), "c": np.arange(3), "d": np.bool_(True)}))
    assert out == {"a": 3, "b": 0.5, "c": [0, 1, 2], "d": True}


def test_sample_times_tops_up_sparse_cuts():
    from pastiche.study import sample_times
    one_shot = sample_times([(0.0, 12.0)], 12.0, min_frames=12)
    assert len(one_shot) >= 12 and one_shot == sorted(one_shot) and 6.0 in one_shot
    many = [(i * 1.0, i * 1.0 + 1) for i in range(100)]
    assert len(sample_times(many, 100.0, max_frames=48)) == 48


def test_study_with_crop(synth_video, sandbox_root):
    from pastiche.study import study
    out = study(str(synth_video), slug="cropped", speech="off", crop="160:90:0:0")
    m = json.loads((out / "metrics.json").read_text())
    assert (m["format"]["width"], m["format"]["height"]) == (160, 90)
    assert json.loads((out / "source.json").read_text())["crop"] == "160:90:0:0"
    with pytest.raises(ValueError):
        study(str(synth_video), slug="bad", speech="off", crop="oops")


def test_duplicate_frame_capture_is_not_all_cuts(tmp_path):
    """60 fps capture of moving 30 fps content (every other frame duplicated) with one real cut at 2.0 s."""
    import subprocess
    out = tmp_path / "dup60.mp4"
    subprocess.run(["/opt/homebrew/bin/ffmpeg", "-v", "error", "-y",
                    "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=2",
                    "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=2",
                    "-filter_complex", "[1:v]negate,hflip[b];[0:v][b]concat=n=2:v=1[c];[c]fps=60[v]",
                    "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out)], check=True)
    found = [c["t"] for c in cuts.detect_cuts(out)]
    assert len(found) == 1 and abs(found[0] - 2.0) <= 2 / 60, found


def test_non_clean_capture_audio_left_out_of_genome(synth_video, sandbox_root):
    from pastiche.study import study
    study(str(synth_video), slug="screen", genre="film", speech="off", capture="screen")
    g = json.loads((sandbox_root / "style/genome.json").read_text())["film"]
    assert g["lufs"] is None and g["n_clean_audio"] == 0 and g["asl"] is not None
    assert "NOT trustworthy" in (sandbox_root / "style/references/screen/analysis.md").read_text()
