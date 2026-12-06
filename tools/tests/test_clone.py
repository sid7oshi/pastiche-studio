"""pastiche clone: spec rules, renderer, emitters (executed), scoring and the full loop with a stand-in author."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from pastiche.clone import emit_html, emit_jsx, pipeline, raster
from pastiche.clone.easing import ease, pose
from pastiche.clone.remix import house_colour, remix
from pastiche.clone.spec import (CloneSpec, Key, Layer, SceneDraft, SceneRevision, apply_revision, gemini_schema,
                                 merge_scenes, replace_scene, scene_of)

HERE = Path(__file__).parent
DEMO = HERE / "fixtures" / "demo_spec.json"
NODE = shutil.which("node") or "/opt/homebrew/bin/node"


def demo(**over) -> CloneSpec:
    data = json.loads(DEMO.read_text())
    data.update(over)
    return CloneSpec.model_validate(data)


# ---------------------------------------------------------------- spec
def test_spec_rejects_bad_data():
    base = dict(id="a", kind="rect", end=1, keys=[dict(t=0, x=0, y=0, w=10, h=10)])
    with pytest.raises(ValueError):
        Layer.model_validate({**base, "style": {"fill": "red"}})
    with pytest.raises(ValueError):
        Layer.model_validate({**base, "start": 2})
    with pytest.raises(ValueError):
        Layer.model_validate({**base, "kind": "path", "path": "M0 0 L10 10; alert(1)"})
    with pytest.raises(ValueError):  # child before its group
        SceneDraft(title="x", background="#000000", layers=[
            Layer.model_validate({**base, "id": "c", "parent": "g"}),
            Layer.model_validate({**base, "id": "g", "kind": "group"})])
    with pytest.raises(ValueError):  # unknown field
        Layer.model_validate({**base, "onclick": "x"})


def test_schema_is_inline_and_complete():
    s = json.dumps(gemini_schema(SceneDraft))
    assert "$ref" not in s and "$defs" not in s
    layer = gemini_schema(SceneDraft)["properties"]["layers"]["items"]
    assert {"id", "kind", "keys", "style"} <= set(layer["properties"])
    assert "anyOf" not in json.dumps(gemini_schema(SceneRevision))


def test_easing_endpoints_and_pose():
    for name in ("linear", "in", "out", "inout", "back", "elastic", "expo"):
        assert ease(name, 0) == pytest.approx(0, abs=1e-9)
        assert ease(name, 1) == pytest.approx(1, abs=1e-9)
    assert ease("hold", 0.99) == 0
    assert ease("back", 0.7) > 1  # overshoots
    layer = Layer(id="a", kind="rect", end=2, keys=[Key(t=0, x=0, y=0, w=10, h=10, ease="linear"),
                                                     Key(t=1, x=100, y=0, w=10, h=10)])
    assert pose(layer, 0.5)["x"] == pytest.approx(50)
    assert pose(layer, 5)["x"] == 100


def test_js_easing_matches_python():
    fn = re.search(r"function ease\(n, q\)\{.*?return q; \}", emit_html.RUNTIME, re.S).group(0)
    qs = [0.1, 0.25, 0.5, 0.75, 0.9]
    names = ["linear", "in", "out", "inout", "expo", "back", "elastic"]
    code = fn + f"; console.log(JSON.stringify({json.dumps(names)}.map(n=>{json.dumps(qs)}.map(q=>ease(n,q)))))"
    out = json.loads(subprocess.run([NODE, "-e", code], capture_output=True, text=True, check=True).stdout)
    for n, row in zip(names, out):
        assert row == pytest.approx([ease(n, q) for q in qs], abs=1e-9)


# ---------------------------------------------------------------- renderer
def test_path_parser_and_drawon():
    subs = raster.parse_path("M0 0 L100 0 L100 100 Z M10 10 h20 v20 h-20 z")
    assert len(subs) == 2 and subs[0][1] is True
    arc = raster.parse_path("M0 50 A50 50 0 0 1 100 50")[0][0]
    assert max(y for _, y in arc) == pytest.approx(50, abs=1) and min(y for _, y in arc) == pytest.approx(0, abs=1)
    half = raster.truncate(raster.parse_path("M0 0 L100 0"), 0.5)
    assert half[0][0][-1] == pytest.approx((50, 0))


def _px(img, x, y):
    return np.asarray(img)[y, x].astype(int)


def test_renderer_places_and_transforms():
    spec = CloneSpec(title="t", width=200, height=100, fps=10, duration=2, background="#000000", layers=[
        Layer(id="g", kind="group", end=2, keys=[Key(t=0, x=100, y=0, w=100, h=100, scale=0.5)]),
        Layer(id="r", parent="g", kind="rect", end=2, style={"fill": "#FF0000"}, keys=[Key(t=0, x=0, y=0, w=100, h=100)]),
        Layer(id="wipe", kind="rect", end=2, style={"fill": "#00FF00"},
              keys=[Key(t=0, x=0, y=0, w=80, h=20, reveal=0.5)]),
    ])
    img = raster.Renderer(spec).frame(0)
    assert _px(img, 150, 50)[0] > 200            # group scaled 0.5 around its centre: red covers 125..175
    assert _px(img, 110, 50)[0] < 30             # ...and not its old full box
    assert _px(img, 20, 10)[1] > 200 and _px(img, 60, 10)[1] < 30   # reveal 0.5 wipes from the left


def test_demo_renders_with_typewriter():
    r = raster.Renderer(demo(grain=0, vignette=0), 0.5)
    early, late = np.asarray(r.frame(0.7)), np.asarray(r.frame(1.3))
    dark = lambda a: int((a[100:200, 140:500].mean(axis=2) < 80).sum())
    assert dark(late) > dark(early) > 0          # the headline types on
    assert not r.missing_fonts


# ---------------------------------------------------------------- scenes + scoring
def test_scene_ranges_snap_to_cuts():
    r = pipeline.scene_ranges(20.0, [5.2, 13.0], 6.0)
    assert r[0] == (0.0, 5.2) and r[-1][1] == 20.0
    assert all(b - a >= 3 for a, b in r)
    assert pipeline.scene_ranges(7.0, [], 6.0) == [(0.0, 7.0)]  # no runt scene
    t = pipeline.sample_times(0, 6, [2.0, 4.0], 25, limit=10)
    assert t[0] < 0.05 and t[-1] > 5.9 and any(abs(x - 1.96) < 0.01 for x in t) and len(t) == 10


def test_ssim_rgb():
    rng = np.random.default_rng(0)
    a = rng.integers(0, 255, (60, 80, 3), dtype=np.uint8)
    assert pipeline.ssim_rgb(a, a) == pytest.approx(1.0)
    assert pipeline.ssim_rgb(a, 255 - a) < 0.2


def test_merge_split_replace_roundtrip():
    sd = SceneDraft(title="x", background="#101010", notes=["n"], layers=[
        Layer(id="g", kind="group", end=10, keys=[Key(t=0, x=0, y=0, w=10, h=10)]),
        Layer(id="t", parent="g", kind="text", text="hi", end=10, keys=[Key(t=0, x=0, y=0, w=10, h=10)])])
    spec = merge_scenes([sd, sd], [(0, 5), (5, 10)], title="x", width=100, height=100, fps=25, duration=10)
    assert [l.id for l in spec.layers] == ["s00_bg", "s00_g", "s00_t", "s01_bg", "s01_g", "s01_t"]
    back = scene_of(spec, 1)
    assert [l.id for l in back.layers] == ["g", "t"] and back.layers[1].parent == "g" and back.notes == ["n"]
    patched = apply_revision(back, SceneRevision(updates=[{"id": "t", "text": "yo", "style": {"fill": "#FF0000"}}],
                                                 remove=[], add=[]))
    spec2 = replace_scene(spec, 1, patched, (5, 10))
    t = next(l for l in spec2.layers if l.id == "s01_t")
    assert t.text == "yo" and t.style.fill == "#FF0000" and [l.id for l in spec2.layers][:3] == ["s00_bg", "s00_g", "s00_t"]
    with pytest.raises(ValueError):
        apply_revision(back, SceneRevision(remove=["nope"]))


# ---------------------------------------------------------------- emitters
def test_jsx_executes_in_ae_mock(tmp_path):
    spec = demo()
    out, warnings = emit_jsx.write_jsx(spec, tmp_path / "clone.jsx")
    template = "\n".join(l for l in emit_jsx.JSX.splitlines() if not l.lstrip().startswith("//"))
    assert not re.search(r"=>|\blet\b|\bconst\b|`|\.\.\.", template), "clone.jsx must stay ES3 (ExtendScript)"
    res = json.loads(subprocess.run([NODE, str(HERE / "ae_mock.js"), str(out)], capture_output=True, text=True,
                                    check=True).stdout)
    assert res["errors"] == [], res["errors"]
    assert res["comps"] == 1 and res["layers"] == len(spec.layers)
    assert res["kinds"] == {"shape": 4, "text": 2, "null": 1, "solid": 1}
    assert res["parented"] == 2 and res["keys"] > 20 and res["masks"] == 1
    assert "ADBE Slider Control" in res["effects"] and "ADBE Gaussian Blur 2" in res["effects"]
    assert any("gradient" in w for w in warnings)  # the badge gradient is reported, not silently flattened


def test_back_ease_is_baked_for_ae():
    layer = Layer(id="a", kind="rect", end=2, keys=[Key(t=0, x=0, y=0, w=10, h=10, scale=0, ease="back"),
                                                     Key(t=1, x=0, y=0, w=10, h=10, scale=1)])
    keys = emit_jsx.expand_keys(layer)
    assert len(keys) == 1 + emit_jsx.BAKE_STEPS and max(k.scale for k in keys) > 1


def test_bezier_paths_keep_curves():
    paths = emit_jsx.bezier_paths("M0 50 C 30 0, 70 100, 100 50", 200, 100)
    assert len(paths) == 1 and len(paths[0]["v"]) == 2 and paths[0]["o"][0] != [0, 0]
    assert paths[0]["v"][0] == [-100, 0]  # centred on the layer origin


def test_html_is_self_contained_and_valid_js(tmp_path):
    out = emit_html.write_html(demo(), tmp_path / "index.html", ref_src="../ref.mp4")
    html = out.read_text()
    assert "window.SPEC=" in html and "_poly" in html and "drawFrame" in html
    scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
    js = tmp_path / "check.js"
    js.write_text("\n".join(scripts))
    subprocess.run([NODE, "--check", str(js)], check=True)


def test_house_remix():
    assert house_colour("#F7F2EA") == "#F2EDE4" and house_colour("#0A0A0A") == "#141414"
    assert house_colour("#D93A30") == "#E8372C" and house_colour("#3060D0CC") == "#2B59C3CC"
    r = remix(demo())
    assert r.background == "#F2EDE4" and r.grain >= 0.06
    assert all(l.style.fill in ("", "#F2EDE4", "#141414", "#8C877F", "#FFE14D", "#E8372C", "#2B59C3")
               or len(l.style.fill) == 9 for l in r.layers)


# ---------------------------------------------------------------- the full loop, no network
@pytest.fixture()
def clone_env(sandbox_root, monkeypatch):
    monkeypatch.setattr(pipeline, "CLONES", sandbox_root / "projects" / "clones")
    return sandbox_root


def _reference(tmp_path, spec: CloneSpec) -> Path:
    return pipeline.render_video(spec, tmp_path / "ref.mp4", width=640, progress=lambda *_: None)


def test_clone_loop_scores_revises_and_exports(clone_env, tmp_path):
    truth = demo(grain=0, vignette=0)
    ref = _reference(tmp_path, truth)
    layers = [l.model_dump() for l in truth.layers]

    def shifted(dx):
        out = json.loads(json.dumps(layers))
        for l in out:
            if not l["parent"]:
                for k in l["keys"]:
                    k["x"] += dx
        return out

    def author(idx, a, b, stills, meta, brief):  # a sloppy author: everything 60 px to the right
        assert stills and meta["width"] == 640
        return SceneDraft(title="demo", background=truth.background, layers=shifted(60 * 0.5))

    calls = []

    def reviser(idx, a, b, scene, ref_frames, reb_frames, times, meta):
        calls.append(idx)  # the fix: put every top-level layer back where it belongs
        ups = []
        for l in scene.layers:
            if not l.parent:
                ups.append({"id": l.id, "keys": [{**k.model_dump(), "x": k.x - 30} for k in l.keys]})
        return SceneRevision(updates=ups[:16])

    # the reference was rendered at 640 px: the author works in its coordinates
    half = CloneSpec.model_validate({**truth.model_dump(), "width": 640, "height": 360,
                                     "layers": [scale_layer(l, 0.5) for l in truth.model_dump()["layers"]]})
    layers = [l.model_dump() for l in half.layers]
    res = pipeline.run(str(ref), "demo", author=author, reviser=reviser, revise=2, render=True,
                       progress=lambda *_: None, scene_seconds=6)
    assert calls, "the low-scoring scene was sent for revision"
    assert any(r["accepted"] for r in res.revisions)
    assert res.mean > 0.9, res.scores
    proj = clone_env / "projects" / "clones" / "demo"
    for f in ("spec.json", "index.html", "clone.jsx", "report.md", "report.json", "source.json", "scenes/scene-00.json"):
        assert (proj / f).exists(), f
    assert (clone_env / "media/derived/clones/demo/compare.mp4").stat().st_size > 1000
    # second run reuses the authored scene (no author call)
    res2 = pipeline.run(str(ref), "demo", author=lambda *a, **k: pytest.fail("re-authored"), revise=0,
                        render=False, progress=lambda *_: None)
    assert res2.scores


def scale_layer(l: dict, k: float) -> dict:
    l = json.loads(json.dumps(l))
    for key in l["keys"]:
        for p in ("x", "y", "w", "h", "blur"):
            key[p] *= k
    st = l["style"]
    for p in ("stroke_width", "radius", "size", "tracking", "shadow_blur", "shadow_x", "shadow_y"):
        st[p] = st.get(p, 0) * k
    return l


def test_manual_mode_writes_prompt_pack(clone_env, tmp_path):
    ref = _reference(tmp_path, demo(grain=0, vignette=0))
    pack = pipeline.run(str(ref), "manual", author_mode="manual", progress=lambda *_: None)
    scene = pack / "scene-00"
    assert (scene / "prompt.md").exists() and list(scene.glob("t*.jpg"))
    assert "SCHEMA" in (scene / "prompt.md").read_text()
