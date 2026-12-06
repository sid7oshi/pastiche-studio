"""Gemini plumbing (no network), the licence-aware SFX catalogue, and the edit-log context."""
import json
import shutil

import pytest

from pastiche import editlog, gemini, sfxlib


def test_model_choice_prefers_newest_stable():
    names = ["models/gemini-2.5-pro", "models/gemini-3-pro-preview", "models/gemini-3.1-pro", "models/gemini-3.1-flash",
             "models/gemini-3.1-flash-lite", "models/gemini-3.1-pro-tts", "models/gemini-2.0-flash"]
    assert gemini.choose(names, "pro") == "gemini-3.1-pro"
    assert gemini.choose(names, "flash") == "gemini-3.1-flash"
    assert gemini.choose(["models/gemini-4-pro-preview-05"], "pro") == "gemini-4-pro-preview-05"
    assert gemini.choose(["models/text-bison"], "pro") is None


def test_key_from_dotenv_never_env_leak(sandbox_root, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    assert gemini.api_key() is None
    with pytest.raises(gemini.GeminiError, match="aistudio"):
        gemini.client()
    (sandbox_root / ".env").write_text("# secrets\nexport GEMINI_API_KEY='abc123'  # mine\n")
    assert gemini.api_key() == "abc123"


def test_generate_validates_and_repairs():
    from pastiche.clone.spec import SceneRevision

    class R:
        def __init__(self, t): self.text = t

    class Models:
        def __init__(self): self.calls = []
        def generate_content(self, model, contents, config):
            self.calls.append(contents)
            return R('{"updates": "nope"}') if len(self.calls) == 1 else R('```json\n{"remove": []}\n```')

    class C:
        models = Models()

    out = gemini.generate(C(), "m", ["hi"], schema=SceneRevision)
    assert isinstance(out, SceneRevision) and len(C.models.calls) == 2
    assert "failed validation" in C.models.calls[1][-1]


def test_mixkit_entries_from_vendor_manifest():
    entries = sfxlib.mixkit_entries()
    assert len(entries) >= 40 and all(e["mixkit_id"].isdigit() for e in entries)
    assert {"whoosh-1", "impact-1"} <= {e["id"] for e in entries}


def test_catalog_knows_licences(sandbox_root, tmp_path, synth_video):
    cc0 = tmp_path / "pack"
    cc0.mkdir()
    shutil.copy(synth_video, cc0 / "cc0-boom.wav")
    (cc0 / "manifest.json").write_text(json.dumps({"boom": {"file": "cc0-boom.wav", "role": "impact",
                                                            "tags": ["reveal"], "licence": "CC0 1.0"}}))
    bbc = tmp_path / "BBC RemArc"
    bbc.mkdir()
    shutil.copy(synth_video, bbc / "rain.wav")
    out = sfxlib.catalog([cc0, bbc])
    rows = [r.split("\t") for r in out.read_text().splitlines()]
    assert rows[0] == ["name", "seconds", "licence", "tags", "path"]
    by = {r[0]: r for r in rows[1:]}
    assert by["cc0-boom"][2] == "CC0 1.0" and "reveal" in by["cc0-boom"][3]
    assert "personal/educational" in by["rain"][2]
    assert [h.split("\t")[0] for h in sfxlib.search(["reveal"], commercial_only=True)] == ["cc0-boom"]
    assert sfxlib.search(["rain"], commercial_only=True) == []


def test_editlog_measured_summary(sandbox_root):
    d = sandbox_root / "style/references/x"
    d.mkdir(parents=True)
    (d / "metrics.json").write_text(json.dumps({"format": {"duration": 12.0, "width": 1920, "height": 1080, "fps": 24},
                                                "capture": "clean", "pacing": {"asl": 2.0, "cuts_per_min": 30,
                                                                               "acceleration": "decays"},
                                                "cuts": [{"t": 1.5}, {"t": 4.25}], "grade": {"look": ["low-key"]}}))
    s = editlog.measured_summary("x")
    assert "1.50, 4.25" in s and "low-key" in s and "decays" in s
    assert "PASTICHE" in editlog.PROMPT and "{MEASURED}" in editlog.PROMPT
