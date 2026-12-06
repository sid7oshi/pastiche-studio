"""The motion spec: the one data model Gemini (or Claude) authors and every renderer reads.

Semantics (identical in raster.py, emit_html.py and emit_jsx.py; tests hold them together):
- Canvas is width x height px. Times are ABSOLUTE seconds. Layers draw in list order (first = bottom).
- A key's x,y is the TOP-LEFT of the layer box in its parent's coordinates; w,h its size.
  `scale` (1 = 100 %) and `rotation` (degrees, clockwise) pivot on the box centre.
- A `group` draws nothing; its box is a local coordinate system whose origin is the group's top-left.
  Children are positioned relative to it and inherit its transform and opacity.
- `ease` on a key shapes the motion FROM that key TO the next one.
- `reveal` 0..1: text types on; stroked paths draw on; everything else is clipped left-to-right.
- Model output is data, never code: colours, fonts and paths are validated, nothing is executed.
"""
from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

HEX = r"^#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$"
PATH_D = r"^[MmLlHhVvCcSsQqTtAaZz0-9eE.,+\s-]*$"
MAX_T = 3600.0
EASES = ("linear", "in", "out", "inout", "hold", "back", "elastic", "expo")
Ease = Literal["linear", "in", "out", "inout", "hold", "back", "elastic", "expo"]
Kind = Literal["text", "rect", "ellipse", "path", "group", "plate"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Style(Strict):
    """Every field optional. Text uses `fill` as its colour."""
    fill: str = Field(default="", description="hex fill (#RRGGBB or #RRGGBBAA); text colour for text; '' = none")
    fill2: str = Field(default="", description="second hex colour: makes `fill` a linear gradient fill -> fill2")
    angle: float = Field(default=180, ge=-360, le=360, description="gradient angle, CSS convention (90 = left->right, 180 = top->bottom)")
    stroke: str = Field(default="", description="hex stroke colour; '' = none")
    stroke_width: float = Field(default=0, ge=0, le=400)
    radius: float = Field(default=0, ge=0, le=4000, description="corner radius px (rect, plate)")
    font: str = Field(default="", description="font family name, e.g. 'Georgia', 'Helvetica Neue', 'Futura'")
    size: float = Field(default=0, ge=0, le=2000, description="font size px")
    weight: int = Field(default=400, ge=100, le=900)
    italic: bool = False
    align: Literal["left", "center", "right"] = "left"
    tracking: float = Field(default=0, ge=-200, le=400, description="extra letter spacing px")
    leading: float = Field(default=1.15, ge=0.5, le=4, description="line height as a multiple of size")
    caps: bool = Field(default=False, description="render text in capitals")
    shadow: str = Field(default="", description="hex shadow colour (with alpha); '' = none")
    shadow_blur: float = Field(default=0, ge=0, le=400)
    shadow_x: float = Field(default=0, ge=-400, le=400)
    shadow_y: float = Field(default=0, ge=-400, le=400)

    @field_validator("fill", "fill2", "stroke", "shadow")
    @classmethod
    def _hex(cls, v: str) -> str:
        if v and not re.match(HEX, v):
            raise ValueError(f"colour must be #RRGGBB or #RRGGBBAA, got {v!r}")
        return v.upper() if v else v


class Key(Strict):
    t: float = Field(ge=0, le=MAX_T)
    x: float = Field(ge=-20000, le=20000)
    y: float = Field(ge=-20000, le=20000)
    w: float = Field(gt=0, le=20000)
    h: float = Field(gt=0, le=20000)
    opacity: float = Field(default=1, ge=0, le=1)
    scale: float = Field(default=1, ge=0, le=100)
    rotation: float = Field(default=0, ge=-7200, le=7200)
    reveal: float = Field(default=1, ge=0, le=1)
    blur: float = Field(default=0, ge=0, le=400)
    ease: Ease = "inout"


class Layer(Strict):
    id: str = Field(pattern=r"^[a-zA-Z][a-zA-Z0-9_-]{0,70}$")
    parent: str = Field(default="", description="id of an earlier group layer, or ''")
    kind: Kind
    text: str = Field(default="", max_length=4000, description="literal copy (text) or a description of the photo/footage (plate)")
    path: str = Field(default="", max_length=20000, description="SVG path d in a 0..100 x 0..100 box, scaled to w x h")
    start: float = Field(default=0, ge=0, le=MAX_T)
    end: float = Field(gt=0, le=MAX_T)
    style: Style = Field(default_factory=Style)
    keys: list[Key] = Field(min_length=1, max_length=160)

    @field_validator("path")
    @classmethod
    def _path(cls, v: str) -> str:
        if v and not re.match(PATH_D, v):
            raise ValueError("path must be SVG path data only (M L H V C S Q T A Z and numbers)")
        return v

    @model_validator(mode="after")
    def _checks(self):
        if self.end <= self.start:
            raise ValueError(f"layer {self.id}: end must follow start")
        if self.kind == "path" and not self.path:
            raise ValueError(f"layer {self.id}: a path layer needs `path`")
        self.keys.sort(key=lambda k: k.t)
        return self


def _hierarchy(layers: list[Layer]) -> None:
    seen: dict[str, str] = {}
    for layer in layers:
        if layer.id in seen:
            raise ValueError(f"duplicate layer id {layer.id}")
        if layer.parent and seen.get(layer.parent) != "group":
            raise ValueError(f"layer {layer.id}: parent {layer.parent!r} must be an EARLIER group layer")
        seen[layer.id] = layer.kind


class SceneDraft(Strict):
    """What the author (Gemini or Claude) returns for one scene of the reference."""
    title: str = Field(max_length=160)
    background: str = Field(pattern=HEX, description="the scene's base colour")
    notes: list[str] = Field(default_factory=list, max_length=20,
                             description="what could NOT be rebuilt (photos, 3D, footage) and any guesses")
    layers: list[Layer] = Field(min_length=1, max_length=120)

    @model_validator(mode="after")
    def _h(self):
        _hierarchy(self.layers)
        return self


class CloneSpec(Strict):
    title: str
    width: int = Field(gt=0, le=8192)
    height: int = Field(gt=0, le=8192)
    fps: float = Field(gt=0, le=240)
    duration: float = Field(gt=0, le=MAX_T)
    background: str = Field(pattern=HEX)
    grain: float = Field(default=0, ge=0, le=1, description="film/paper grain strength")
    vignette: float = Field(default=0, ge=0, le=1)
    source: str = ""
    notes: list[str] = Field(default_factory=list)
    layers: list[Layer] = Field(min_length=1)

    @model_validator(mode="after")
    def _h(self):
        _hierarchy(self.layers)
        return self


# ---------------------------------------------------------------- revision patches
class StylePatch(Strict):
    fill: str | None = None
    fill2: str | None = None
    angle: float | None = None
    stroke: str | None = None
    stroke_width: float | None = None
    radius: float | None = None
    font: str | None = None
    size: float | None = None
    weight: int | None = None
    italic: bool | None = None
    align: Literal["left", "center", "right"] | None = None
    tracking: float | None = None
    leading: float | None = None
    caps: bool | None = None
    shadow: str | None = None
    shadow_blur: float | None = None
    shadow_x: float | None = None
    shadow_y: float | None = None


class LayerUpdate(Strict):
    id: str
    text: str | None = None
    start: float | None = None
    end: float | None = None
    style: StylePatch | None = None
    keys: list[Key] | None = None


class SceneRevision(Strict):
    """A small patch: only what changes. Applied with apply_revision, then re-scored; kept only if it scores better."""
    updates: list[LayerUpdate] = Field(default_factory=list, max_length=16)
    add: list[Layer] = Field(default_factory=list, max_length=16)
    remove: list[str] = Field(default_factory=list, max_length=16)
    background: str | None = None
    notes: list[str] = Field(default_factory=list, max_length=5)


def apply_revision(scene: SceneDraft, patch: SceneRevision) -> SceneDraft:
    data = scene.model_dump()
    ids = {layer.id for layer in scene.layers}
    missing = ({u.id for u in patch.updates} | set(patch.remove)) - ids
    if missing:
        raise ValueError(f"revision refers to missing layers: {sorted(missing)}")
    updates = {u.id: u for u in patch.updates}
    out = []
    for layer in data["layers"]:
        if layer["id"] in patch.remove:
            continue
        u = updates.get(layer["id"])
        if u:
            if u.text is not None:
                layer["text"] = u.text
            if u.start is not None:
                layer["start"] = u.start
            if u.end is not None:
                layer["end"] = u.end
            if u.keys is not None:
                layer["keys"] = [k.model_dump() for k in u.keys]
            if u.style is not None:
                layer["style"] = {**layer["style"], **u.style.model_dump(exclude_none=True)}
        out.append(layer)
    data["layers"] = out + [layer.model_dump() for layer in patch.add]
    if patch.background:
        data["background"] = patch.background
    data["notes"] = (data["notes"] + patch.notes)[-20:]
    return SceneDraft.model_validate(data)


def merge_scenes(scenes: list[SceneDraft], ranges: list[tuple[float, float]], *, title: str, width: int, height: int,
                 fps: float, duration: float, source: str = "") -> CloneSpec:
    """Each scene gets a namespace (s00_...) and a full-frame background layer; layers are clipped to the scene."""
    layers: list[dict] = []
    notes: list[str] = []
    for i, (scene, (a, b)) in enumerate(zip(scenes, ranges)):
        p = f"s{i:02d}_"
        layers.append(dict(id=p + "bg", kind="rect", start=a, end=b, style={"fill": scene.background},
                           keys=[dict(t=a, x=0, y=0, w=width, h=height, ease="hold")]))
        alive: set[str] = set()
        for layer in scene.layers:
            d = layer.model_dump()
            d["start"], d["end"] = max(a, layer.start), min(b, layer.end)
            if d["end"] <= d["start"] or (layer.parent and layer.parent not in alive):
                continue
            alive.add(layer.id)
            d["id"] = p + layer.id
            d["parent"] = p + layer.parent if layer.parent else ""
            layers.append(d)
        if not alive:
            notes.append(f"scene {i + 1}: no layers inside {a:.2f}-{b:.2f}s (background only)")
        notes.extend(f"scene {i + 1}: {n}" for n in scene.notes)
    bg = scenes[0].background if scenes else "#000000"
    return CloneSpec(title=title, width=width, height=height, fps=fps, duration=duration, background=bg,
                     source=source, notes=notes, layers=layers)


def scene_of(spec: CloneSpec, index: int) -> SceneDraft:
    """Pull one scene back out of a merged spec (ids un-prefixed), for a revision round."""
    p = f"s{index:02d}_"
    bg = next((l.style.fill for l in spec.layers if l.id == p + "bg"), spec.background)
    layers = []
    for layer in spec.layers:
        if not layer.id.startswith(p) or layer.id == p + "bg":
            continue
        d = layer.model_dump()
        d["id"] = layer.id[len(p):]
        d["parent"] = layer.parent[len(p):] if layer.parent else ""
        layers.append(d)
    notes = [n.split(": ", 1)[1] for n in spec.notes if n.startswith(f"scene {index + 1}: ")]
    return SceneDraft(title=spec.title, background=bg or spec.background, notes=notes, layers=layers)


def replace_scene(spec: CloneSpec, index: int, scene: SceneDraft, rng: tuple[float, float]) -> CloneSpec:
    p = f"s{index:02d}_"
    other = [l for l in spec.layers if not l.id.startswith(p)]
    merged = merge_scenes([scene], [rng], title=spec.title, width=spec.width, height=spec.height, fps=spec.fps,
                          duration=spec.duration)
    fresh = [l.model_copy(update={"id": p + l.id[4:], "parent": (p + l.parent[4:]) if l.parent else ""})
             for l in merged.layers]
    # keep scene order: insert where the old scene started
    first = next((i for i, l in enumerate(spec.layers) if l.id.startswith(p)), len(other))
    before = [l for l in spec.layers[:first] if not l.id.startswith(p)]
    after = [l for l in spec.layers[first:] if not l.id.startswith(p)]
    notes = [n for n in spec.notes if not n.startswith(f"scene {index + 1}: ")] + \
            [f"scene {index + 1}: {n}" for n in scene.notes]
    return spec.model_copy(update={"layers": before + fresh + after, "notes": notes})


# ---------------------------------------------------------------- schema for structured output
def gemini_schema(model: type[BaseModel]) -> dict:
    """Pydantic JSON schema, inlined ($refs resolved) and trimmed to what structured-output APIs accept."""
    raw = model.model_json_schema()
    defs = raw.pop("$defs", {})

    def walk(node):
        if isinstance(node, dict):
            if "$ref" in node:
                return walk(defs[node["$ref"].split("/")[-1]])
            if "anyOf" in node:  # Optional[X] -> X (omitted == None for patches)
                options = [o for o in node["anyOf"] if o.get("type") != "null"]
                if len(options) == 1:
                    merged = {k: v for k, v in node.items() if k != "anyOf"}
                    return walk({**options[0], **{k: v for k, v in merged.items() if k in ("description",)}})
            out = {}
            for k, v in node.items():
                if k in ("title", "default", "additionalProperties", "exclusiveMinimum", "exclusiveMaximum"):
                    if k == "exclusiveMinimum":
                        out["minimum"] = v
                    if k == "exclusiveMaximum":
                        out["maximum"] = v
                    continue
                out[k] = walk(v)
            return out
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node

    return walk(raw)
