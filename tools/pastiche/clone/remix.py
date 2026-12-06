"""Make a clone ours: keep the reference's grammar (layout, timing, motion), swap its surface for the house look.

ART-DIRECTION.md: paper / ink / highlighter / signal red / xerox blue; a high-contrast serif for headlines, a grotesk
for body, a mono for metrics; texture on everything. Neutrals map by lightness, colours by nearest hue, fonts by genre.
The result is a new variant (spec.house.json ...), never an overwrite of the faithful clone.
"""
from __future__ import annotations

import colorsys

from . import fonts
from .spec import CloneSpec

PAPER, INK, GREY = "#F2EDE4", "#141414", "#8C877F"
ACCENTS = {"#FFE14D": 50 / 360, "#E8372C": 4 / 360, "#2B59C3": 222 / 360}
HOUSE_FONTS = {"serif": ["Editorial New", "Playfair Display", "Georgia"],
               "sans": ["Neue Haas Grotesk Display Pro", "Inter", "Helvetica Neue"],
               "mono": ["JetBrains Mono", "Menlo"]}


def house_colour(hexstr: str) -> str:
    if not hexstr:
        return hexstr
    h = hexstr.lstrip("#")
    alpha = h[6:8] if len(h) == 8 else ""
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    chroma = max(r, g, b) - min(r, g, b)  # HLS saturation balloons near white/black; chroma doesn't
    if chroma < 0.18 or light < 0.06 or light > 0.96:
        base = INK if light < 0.35 else PAPER if light > 0.7 else GREY
    else:
        base = min(ACCENTS, key=lambda c: min(abs(hue - ACCENTS[c]), 1 - abs(hue - ACCENTS[c])))
    return base + alpha.upper()


def house_font(family: str) -> str:
    g = fonts.genre(family or "")
    if g not in HOUSE_FONTS:
        return family  # condensed labels and hand-drawn marks stay: they are grammar, not surface
    fams = fonts.families()
    for name in HOUSE_FONTS[g]:
        if fonts._norm(name) in fams:
            return name
    return HOUSE_FONTS[g][-1]


def remix(spec: CloneSpec, grain: float = 0.06, vignette: float = 0.15) -> CloneSpec:
    data = spec.model_dump()
    data["background"] = house_colour(data["background"])
    data["title"] = spec.title + " (house)"
    data["grain"] = max(spec.grain, grain)
    data["vignette"] = max(spec.vignette, vignette)
    for layer in data["layers"]:
        st = layer["style"]
        for k in ("fill", "fill2", "stroke"):
            st[k] = house_colour(st[k])
        if layer["kind"] == "text":
            st["font"] = house_font(st["font"])
        if st["fill2"] and st["fill2"][:7] == st["fill"][:7]:
            st["fill2"] = ""  # a gradient between two identical house colours is just a fill
    data["notes"] = list(spec.notes) + ["house remix: palette, type and texture from ART-DIRECTION.md"]
    return CloneSpec.model_validate(data)
