"""CloneSpec -> clone.jsx: an ExtendScript that builds the clone as a native, editable After Effects comp.

Run it in AE with File > Scripts > Run Script File (no MCP eval needed). What you get:
- rect / ellipse -> shape layers (Rectangle / Ellipse path + Fill + Stroke), size keyed on the shape itself
- path -> shape layer with real bezier vertices; stroked paths draw on with Trim Paths
- text -> text layers (PostScript font names from our resolver); typewriter reveal = a "Reveal" slider + expression
- group -> a null; children are parented, and inherit opacity through an expression (AE parenting doesn't)
- plate -> a grey solid named "PLATE: ..." to replace with footage (Alt-drag a clip onto it)
- left-to-right reveals -> a keyed rectangular mask; blur -> Gaussian Blur; shadow -> Drop Shadow
- eases -> bezier keyframes (in / out / inout / expo), linear, or hold; back / elastic are baked as extra keys.
ExtendScript is ES3 (no JSON, no let/const, no arrow functions); the data is emitted as a literal.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from . import fonts
from .easing import ease, pose
from .raster import _ARGS, _TOK, _arc
from .spec import CloneSpec, Key, Layer

BAKE = {"back", "elastic"}
BAKE_STEPS = 8


def hex_rgb(h: str) -> list[float]:
    h = h.lstrip("#")
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]


def hex_alpha(h: str) -> float:
    h = h.lstrip("#")
    return int(h[6:8], 16) / 255 if len(h) == 8 else 1.0


def expand_keys(layer: Layer) -> list[Key]:
    """Bake back/elastic segments into linear sub-keys so AE reproduces them exactly."""
    out: list[Key] = []
    for a, b in zip(layer.keys, layer.keys[1:] + [None]):
        if b is None or a.ease not in BAKE or b.t <= a.t:
            out.append(a)
            continue
        out.append(a.model_copy(update={"ease": "linear"}))
        for i in range(1, BAKE_STEPS):
            t = a.t + (b.t - a.t) * i / BAKE_STEPS
            p = pose(layer, t)
            out.append(Key(t=t, **{k: v for k, v in p.items()}, ease="linear"))
    return out


def ease_table(keys: list[Key]) -> list[dict]:
    """Per key: interpolation in/out ('L','B','H') and bezier influences (AE KeyframeEase, speed 0)."""
    n = len(keys)
    table = [{"i": "L", "o": "L", "ii": 16.7, "oi": 16.7} for _ in range(n)]
    for idx in range(n - 1):
        e = keys[idx].ease
        a, b = table[idx], table[idx + 1]
        if e == "hold":
            a["o"] = "H"
        elif e == "linear":
            a["o"], b["i"] = "L", "L"
        elif e == "in":
            a["o"], a["oi"], b["i"] = "B", 75.0, "L"
        elif e == "out":
            a["o"], b["i"], b["ii"] = "L", "B", 75.0
        elif e == "expo":
            a["o"], b["i"], b["ii"] = "L", "B", 92.0
        else:  # inout
            a["o"], a["oi"], b["i"], b["ii"] = "B", 60.0, "B", 60.0
    return table


def _prop(times, values):
    """Static if every value is equal, else keyed."""
    first = values[0]
    if all(v == first for v in values):
        return {"v": first}
    return {"t": times, "v": values}


def _r(v, n=3):
    return [round(x, n) for x in v] if isinstance(v, (list, tuple)) else round(v, n)


def bezier_paths(d: str, w: float, h: float) -> list[dict]:
    """SVG path -> AE shapes: vertices + in/out tangents (relative), centred on the layer origin."""
    toks = _TOK.findall(d)
    subs, cur = [], None
    x = y = sx = sy = 0.0
    last = None
    cmd = None
    i = 0

    def P(px, py):
        return [round(px / 100 * w - w / 2, 3), round(py / 100 * h - h / 2, 3)]

    def start(px, py):
        nonlocal cur
        if cur and len(cur["v"]) > 1:
            subs.append(cur)
        cur = {"v": [P(px, py)], "i": [[0, 0]], "o": [[0, 0]], "c": False}

    def line(px, py):
        cur["v"].append(P(px, py))
        cur["i"].append([0, 0])
        cur["o"].append([0, 0])

    def cubic(p1, p2, p3):
        v0 = cur["v"][-1]
        a, b, c = P(*p1), P(*p2), P(*p3)
        cur["o"][-1] = [round(a[0] - v0[0], 3), round(a[1] - v0[1], 3)]
        cur["v"].append(c)
        cur["i"].append([round(b[0] - c[0], 3), round(b[1] - c[1], 3)])
        cur["o"].append([0, 0])

    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if cur:
                    if len(cur["v"]) > 1 and cur["v"][-1] == cur["v"][0]:
                        cur["v"].pop()
                        first_in = cur["i"].pop()
                        cur["o"].pop()
                        cur["i"][0] = first_in if first_in != [0, 0] else cur["i"][0]
                    cur["c"] = True
                    subs.append(cur)
                    cur = None
                x, y = sx, sy
                last = None
                continue
        n = _ARGS[cmd.upper()]
        args = [float(v) for v in toks[i:i + n]]
        if len(args) < n:
            break
        i += n
        ox, oy = (x, y) if cmd.islower() else (0.0, 0.0)
        c = cmd.upper()
        if c == "M":
            x, y = args[0] + ox, args[1] + oy
            sx, sy = x, y
            start(x, y)
            cmd = "l" if cmd.islower() else "L"
            last = None
            continue
        if cur is None:
            start(x, y)
        if c == "L":
            x, y = args[0] + ox, args[1] + oy
            line(x, y)
            last = None
        elif c == "H":
            x = args[0] + ox
            line(x, y)
            last = None
        elif c == "V":
            y = args[0] + oy
            line(x, y)
            last = None
        elif c in "CS":
            if c == "C":
                p1 = (args[0] + ox, args[1] + oy)
                p2, p3 = (args[2] + ox, args[3] + oy), (args[4] + ox, args[5] + oy)
            else:
                p1 = (2 * x - last[1][0], 2 * y - last[1][1]) if last and last[0] == "C" else (x, y)
                p2, p3 = (args[0] + ox, args[1] + oy), (args[2] + ox, args[3] + oy)
            cubic(p1, p2, p3)
            last = ("C", p2)
            x, y = p3
        elif c in "QT":
            if c == "Q":
                q1 = (args[0] + ox, args[1] + oy)
                p3 = (args[2] + ox, args[3] + oy)
            else:
                q1 = (2 * x - last[1][0], 2 * y - last[1][1]) if last and last[0] == "Q" else (x, y)
                p3 = (args[0] + ox, args[1] + oy)
            p1 = (x + 2 / 3 * (q1[0] - x), y + 2 / 3 * (q1[1] - y))
            p2 = (p3[0] + 2 / 3 * (q1[0] - p3[0]), p3[1] + 2 / 3 * (q1[1] - p3[1]))
            cubic(p1, p2, p3)
            last = ("Q", q1)
            x, y = p3
        elif c == "A":
            end = (args[5] + ox, args[6] + oy)
            for px, py in _arc((x, y), args[0], args[1], args[2], int(args[3]), int(args[4]), end, n=8):
                line(px, py)
            x, y = end
            last = None
    if cur and len(cur["v"]) > 1:
        subs.append(cur)
    return subs


def mask_rect(w: float, h: float, reveal: float, pad: float, origin_centre: bool) -> list[list[float]]:
    x0 = -w / 2 if origin_centre else 0.0
    y0 = -h / 2 if origin_centre else 0.0
    right = x0 + w * reveal if reveal < 1 else x0 + w + pad
    return [_r([x0 - pad, y0 - pad]), _r([right, y0 - pad]), _r([right, y0 + h + pad]), _r([x0 - pad, y0 + h + pad])]


def layer_data(layer: Layer, spec: CloneSpec, warnings: list[str]) -> dict:
    st = layer.style
    keys = expand_keys(layer)
    times = [round(k.t, 4) for k in keys]
    k0 = keys[0]
    w0, h0 = k0.w, k0.h
    d: dict = {"id": layer.id, "kind": layer.kind, "parent": layer.parent, "in": round(layer.start, 4),
               "out": round(layer.end, 4), "ease": ease_table(keys), "w0": round(w0, 3), "h0": round(h0, 3)}
    shaped = layer.kind in ("rect", "ellipse")
    pos = [_r([k.x + k.w / 2, k.y + k.h / 2]) for k in keys]
    if layer.kind == "group" or shaped:
        scl = [_r([k.scale * 100, k.scale * 100, 100]) for k in keys]
    else:
        scl = [_r([k.scale * 100 * k.w / w0, k.scale * 100 * k.h / h0, 100]) for k in keys]
    d["pos"], d["scl"] = _prop(times, pos), _prop(times, scl)
    d["rot"] = _prop(times, [round(k.rotation, 3) for k in keys])
    d["opa"] = _prop(times, [round(k.opacity * 100, 3) for k in keys])
    if shaped:
        d["size"] = _prop(times, [_r([k.w, k.h]) for k in keys])
    if any(k.blur > 0 for k in keys):
        d["blur"] = _prop(times, [round(k.blur, 3) for k in keys])
    reveals = [round(k.reveal, 4) for k in keys]
    if any(r < 1 for r in reveals):
        if layer.kind == "text":
            d["typewriter"] = _prop(times, [round(r * 100, 3) for r in reveals])
        elif layer.kind == "path" and st.stroke:
            d["trim"] = _prop(times, [round(r * 100, 3) for r in reveals])
        elif layer.kind != "group":
            pad = st.stroke_width + st.shadow_blur * 2 + 40
            centre = layer.kind != "plate"
            if shaped:
                d["mask"] = _prop(times, [mask_rect(k.w, k.h, k.reveal, pad, centre) for k in keys])
            else:
                d["mask"] = _prop(times, [mask_rect(w0, h0, k.reveal, pad, centre) for k in keys])
    if st.fill:
        d["fill"], d["fillA"] = hex_rgb(st.fill), round(hex_alpha(st.fill) * 100, 2)
    if st.fill2:
        warnings.append(f"{layer.id}: gradient {st.fill}->{st.fill2} ({st.angle} deg) built as a flat fill; "
                        f"add a Gradient Overlay layer style to finish it")
        d["note"] = f"gradient {st.fill} -> {st.fill2} at {st.angle} deg"
    if st.stroke and st.stroke_width:
        d["stroke"], d["sw"] = hex_rgb(st.stroke), st.stroke_width
    if st.radius:
        d["radius"] = st.radius
    if st.shadow:
        dist = math.hypot(st.shadow_x, st.shadow_y)
        d["shadow"] = {"c": hex_rgb(st.shadow), "a": round(hex_alpha(st.shadow) * 255, 1),
                       "dir": round(math.degrees(math.atan2(st.shadow_x, -st.shadow_y)) % 360, 2),
                       "dist": round(dist, 2), "soft": round(st.shadow_blur, 2)}
    if layer.kind == "text":
        face, exact = fonts.resolve(st.font or "Helvetica Neue", st.weight, st.italic)
        if not exact:
            warnings.append(f"{layer.id}: font {st.font!r} not installed; used {face.family if face else 'default'}")
        text = layer.text.upper() if st.caps else layer.text
        d.update(text=text.replace("\n", "\r"), ps=face.postscript if face else "ArialMT", size=st.size or 24,
                 align=st.align, tracking=round(st.tracking / (st.size or 24) * 1000, 2), leading=st.leading,
                 colour=hex_rgb(st.fill or "#FFFFFF"))
    if layer.kind == "path":
        d["paths"] = bezier_paths(layer.path, w0, h0)
    if layer.kind == "plate":
        d["name"] = ("PLATE: " + layer.text)[:120]
    return d


def write_jsx(spec: CloneSpec, out: Path) -> tuple[Path, list[str]]:
    warnings: list[str] = []
    data = {"name": spec.title[:120] or "pastiche clone", "width": spec.width, "height": spec.height,
            "fps": spec.fps, "duration": round(spec.duration, 4), "bg": hex_rgb(spec.background),
            "notes": "\r".join(spec.notes)[:4000],
            "layers": [layer_data(l, spec, warnings) for l in spec.layers]}
    literal = json.dumps(data, separators=(",", ":"), ensure_ascii=True)
    out.write_text(JSX.replace("__DATA__", literal), encoding="utf-8")
    return out, warnings


JSX = r"""// Pastiche clone -> After Effects. Run with File > Scripts > Run Script File...
// Generated by `pastiche clone`. Edit the comp freely; regenerate from spec.json to start over.
(function () {
var S = __DATA__;
var warn = [];
function interp(c) { return c === "H" ? KeyframeInterpolationType.HOLD : (c === "B" ? KeyframeInterpolationType.BEZIER : KeyframeInterpolationType.LINEAR); }
function dims(prop) {
  var t = prop.propertyValueType;
  if (t === PropertyValueType.TwoD_SPATIAL || t === PropertyValueType.ThreeD_SPATIAL) return 1;
  if (t === PropertyValueType.ThreeD) return 3;
  if (t === PropertyValueType.TwoD) return 2;
  return 1;
}
function easeArr(n, influence) { var a = []; for (var i = 0; i < n; i++) a.push(new KeyframeEase(0, influence)); return a; }
function shapeOf(verts) { var s = new Shape(); s.vertices = verts; s.closed = true; return s; }
function apply(prop, spec, E, conv) {
  if (!prop || !spec) return;
  conv = conv || function (v) { return v; };
  if (spec.t === undefined) { prop.setValue(conv(spec.v)); return; }
  for (var i = 0; i < spec.t.length; i++) prop.setValueAtTime(spec.t[i], conv(spec.v[i]));
  var n = dims(prop);
  for (var k = 1; k <= prop.numKeys; k++) {
    var e = E[k - 1]; if (!e) continue;
    try { prop.setTemporalEaseAtKey(k, easeArr(n, e.ii), easeArr(n, e.oi)); } catch (err) {}
    prop.setInterpolationTypeAtKey(k, interp(e.i), interp(e.o));
    if (prop.isSpatial) {
      try { var v = prop.keyValue(k), z = []; for (var j = 0; j < v.length; j++) z.push(0);
        prop.setSpatialAutoBezierAtKey(k, false); prop.setSpatialContinuousAtKey(k, false); prop.setSpatialTangentsAtKey(k, z, z); } catch (err2) {}
    }
  }
}
function addFx(L, match, name) { try { var fx = L.property("ADBE Effect Parade").addProperty(match); if (name) fx.name = name; return fx; } catch (e) { warn.push(L.name + ": effect " + match + " unavailable"); return null; } }
function addShapeLayer(comp, d) {
  var L = comp.layers.addShape();
  var grp = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
  grp.name = d.kind;
  var v = grp.property("ADBE Vectors Group");
  if (d.kind === "rect") {
    var r = v.addProperty("ADBE Vector Shape - Rect");
    apply(r.property("ADBE Vector Rect Size"), d.size, d.ease);
    if (d.radius) r.property("ADBE Vector Rect Roundness").setValue(d.radius);
  } else if (d.kind === "ellipse") {
    var el = v.addProperty("ADBE Vector Shape - Ellipse");
    apply(el.property("ADBE Vector Ellipse Size"), d.size, d.ease);
  } else {
    for (var p = 0; p < d.paths.length; p++) {
      var sp = v.addProperty("ADBE Vector Shape - Group"), s = new Shape();
      s.vertices = d.paths[p].v; s.inTangents = d.paths[p].i; s.outTangents = d.paths[p].o; s.closed = d.paths[p].c;
      sp.property("ADBE Vector Shape").setValue(s);
    }
    if (d.trim) apply(v.addProperty("ADBE Vector Filter - Trim").property("ADBE Vector Trim End"), d.trim, d.ease);
  }
  if (d.stroke) {
    var st = v.addProperty("ADBE Vector Graphic - Stroke");
    st.property("ADBE Vector Stroke Color").setValue(d.stroke);
    st.property("ADBE Vector Stroke Width").setValue(d.sw);
    try { st.property("ADBE Vector Stroke Line Cap").setValue(2); st.property("ADBE Vector Stroke Line Join").setValue(2); } catch (e) {}
  }
  if (d.fill) {
    var f = v.addProperty("ADBE Vector Graphic - Fill");
    f.property("ADBE Vector Fill Color").setValue(d.fill);
    f.property("ADBE Vector Fill Opacity").setValue(d.fillA);
  }
  return L;
}
function addTextLayer(comp, d) {
  var L = comp.layers.addText(d.text);
  var prop = L.property("ADBE Text Properties").property("ADBE Text Document");
  var td = prop.value;
  td.resetCharStyle(); td.resetParagraphStyle();
  try { td.font = d.ps; } catch (e) { warn.push(d.id + ": font " + d.ps + " not available in AE"); }
  td.fontSize = d.size; td.applyFill = true; td.fillColor = d.colour; td.applyStroke = false; td.tracking = d.tracking;
  try { td.autoLeading = false; td.leading = d.size * d.leading; } catch (e2) {}
  td.justification = d.align === "center" ? ParagraphJustification.CENTER_JUSTIFY : (d.align === "right" ? ParagraphJustification.RIGHT_JUSTIFY : ParagraphJustification.LEFT_JUSTIFY);
  prop.setValue(td);
  var r = L.sourceRectAtTime(0, false);
  var ax = d.align === "center" ? r.left + r.width / 2 : (d.align === "right" ? r.left + r.width - d.w0 / 2 : r.left + d.w0 / 2);
  L.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([ax, r.top + r.height / 2]);
  if (d.typewriter) {
    var fx = addFx(L, "ADBE Slider Control", "Reveal");
    if (fx) { apply(fx.property(1), d.typewriter, d.ease);
      prop.expression = 'var r = effect("Reveal")(1) / 100; var s = String(value); s.substr(0, Math.ceil(s.length * r));'; }
  }
  return L;
}
app.beginUndoGroup("Pastiche clone: " + S.name);
var folder = app.project.items.addFolder("pastiche clone - " + S.name);
var comp = app.project.items.addComp(S.name, S.width, S.height, 1, S.duration, S.fps);
comp.parentFolder = folder; comp.bgColor = S.bg; comp.comment = S.notes;
var byId = {}, opaChain = {};
for (var i = 0; i < S.layers.length; i++) {
  var d = S.layers[i], L;
  if (d.kind === "group") { L = comp.layers.addNull(S.duration); L.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([d.w0 / 2, d.h0 / 2]); }
  else if (d.kind === "text") L = addTextLayer(comp, d);
  else if (d.kind === "plate") L = comp.layers.addSolid([0.43, 0.43, 0.43], d.name, Math.max(4, Math.round(d.w0)), Math.max(4, Math.round(d.h0)), 1, S.duration);
  else L = addShapeLayer(comp, d);
  L.name = d.id; if (d.note) L.comment = d.note;
  if (d.parent && byId[d.parent]) {
    L.parent = byId[d.parent];
    if (opaChain[d.parent]) L.property("ADBE Transform Group").property("ADBE Opacity").expression =
      "var o = value, p = thisLayer; while (p.hasParent) { p = p.parent; o *= p.transform.opacity / 100; } o;";
  }
  opaChain[d.id] = (d.kind === "group") && (d.opa.t !== undefined || d.opa.v !== 100 || (d.parent && opaChain[d.parent]));
  var T = L.property("ADBE Transform Group");
  apply(T.property("ADBE Position"), d.pos, d.ease);
  apply(T.property("ADBE Scale"), d.scl, d.ease);
  apply(T.property("ADBE Rotate Z"), d.rot, d.ease);
  apply(T.property("ADBE Opacity"), d.opa, d.ease);
  if (d.mask) { var m = L.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"); m.name = "reveal";
    apply(m.property("ADBE Mask Shape"), d.mask, d.ease, shapeOf); }
  if (d.blur) { var b = addFx(L, "ADBE Gaussian Blur 2"); if (b) apply(b.property(1), d.blur, d.ease); }
  if (d.shadow) { var sh = addFx(L, "ADBE Drop Shadow"); if (sh) { sh.property(1).setValue(d.shadow.c); sh.property(2).setValue(d.shadow.a);
    sh.property(3).setValue(d.shadow.dir); sh.property(4).setValue(d.shadow.dist); sh.property(5).setValue(d.shadow.soft); } }
  L.inPoint = d["in"]; L.outPoint = d.out;
  byId[d.id] = L;
}
app.endUndoGroup();
comp.openInViewer();
if (warn.length) alert("Pastiche clone built with notes:\r" + warn.join("\r"));
})();
"""
