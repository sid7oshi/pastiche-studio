from pastiche import housekeeping, index


def test_diary_appends(sandbox_root):
    f = housekeeping.diary("first", "hello")
    housekeeping.diary("second", "world")
    txt = f.read_text()
    assert txt.startswith("# ") and "— first" in txt and "— second" in txt and txt.index("first") < txt.index("second")


def test_budget_flags_over(sandbox_root, monkeypatch):
    (sandbox_root / "memory").mkdir(exist_ok=True)
    (sandbox_root / "memory/STATE.md").write_text("x\n" * 10)
    monkeypatch.setattr(housekeeping, "BUDGET", {"memory/STATE.md": 5})
    ok, report = housekeeping.budget()
    assert not ok and "OVER" in report


def test_vendor_index(sandbox_root):
    d = sandbox_root / "vendor/pack/skills/kinetic"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text('---\nname: kinetic-typography\ndescription: "This skill should be used when the user asks to animate type"\n---\nbody')
    (sandbox_root / ".claude/skills/pastiche/references").mkdir(parents=True, exist_ok=True)
    index.vendor_index()
    txt = (sandbox_root / ".claude/skills/pastiche/references/vendor-index.md").read_text()
    assert "| kinetic-typography | `vendor/pack/skills/kinetic/SKILL.md` | animate type |" in txt


def test_sfx_catalog(sandbox_root, tmp_path, synth_video):
    import shutil
    lib = tmp_path / "sfx"
    lib.mkdir()
    shutil.copy(synth_video, lib / "Whoosh Fast.wav")  # extension only matters for the filter
    (lib / "notes.txt").write_text("x")
    out = housekeeping.sfx_catalog([lib])
    rows = out.read_text().splitlines()
    assert rows[0] == "name\tseconds\tlicence\ttags\tpath" and len(rows) == 2 and rows[1].startswith("Whoosh Fast\t")
    assert "unknown" in rows[1].split("\t")[2]
