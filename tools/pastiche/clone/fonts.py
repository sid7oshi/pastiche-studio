"""Font resolver: family + weight + italic -> an installed font file (and its PostScript name, for After Effects).

Indexes the macOS font folders (plus Adobe Fonts synced through Creative Cloud) once, caches the index in
media/derived/fonts.json, and falls back by genre (serif / sans / condensed / mono / hand) when a family is missing,
so a clone always renders and the miss is reported instead of silently swapped.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .. import paths

FONT_DIRS = [
    Path("/System/Library/Fonts"),
    Path("/System/Library/Fonts/Supplemental"),
    Path("/Library/Fonts"),
    Path.home() / "Library/Fonts",
    Path.home() / "Library/Application Support/Adobe/CoreSync/plugins/livetype/.r",
]
EXTS = {".ttf", ".otf", ".ttc", ".otc"}

FALLBACKS = {
    "serif": ["Playfair Display", "Editorial New", "Georgia", "Baskerville", "Times New Roman", "Didot"],
    "condensed": ["DIN Condensed", "Oswald", "Bebas Neue", "Avenir Next Condensed", "Impact", "Helvetica Neue"],
    "mono": ["JetBrains Mono", "SF Mono", "Menlo", "Courier New", "Monaco"],
    "hand": ["Permanent Marker", "Marker Felt", "Noteworthy", "Chalkboard SE"],
    "sans": ["Inter", "Neue Haas Grotesk Display Pro", "Helvetica Neue", "Avenir Next", "Arial"],
}
GENRE_HINTS = [
    ("mono", r"mono|courier|menlo|consol|code|typewriter"),
    ("hand", r"marker|hand|felt|brush|script|chalk|note|scribble|permanent"),
    ("condensed", r"condensed|compressed|narrow|impact|oswald|bebas|anton|league gothic|knockout|din"),
    ("serif", r"serif(?!.*sans)|georgia|times|garamond|playfair|editorial|baskerville|bodoni|didot|caslon|tiempos|"
              r"canela|freight|super|minion|charter|palatino|cheltenham|publico|domaine|recoleta|cooper"),
]
# Families we offer the author by name (only the ones actually installed are listed in the prompt).
OFFER = ["Helvetica Neue", "Arial", "Avenir Next", "Avenir Next Condensed", "Futura", "Gill Sans", "DIN Alternate",
         "DIN Condensed", "Impact", "Georgia", "Times New Roman", "Baskerville", "Didot", "Bodoni 72", "Charter",
         "Playfair Display", "Inter", "Menlo", "Courier New", "American Typewriter", "Marker Felt", "Noteworthy",
         "Rockwell", "Copperplate", "Optima", "Big Caslon", "SF Pro", "Oswald", "Bebas Neue", "JetBrains Mono"]


@dataclass(frozen=True)
class FontFace:
    family: str
    style: str
    postscript: str
    weight: int
    italic: bool
    path: str
    index: int


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _scan_file(path: Path) -> list[FontFace]:
    from fontTools.ttLib import TTCollection, TTFont
    try:
        fonts = TTCollection(str(path), lazy=True).fonts if path.suffix.lower() in (".ttc", ".otc") \
            else [TTFont(str(path), lazy=True, fontNumber=0)]
    except Exception:
        return []
    out = []
    for i, f in enumerate(fonts):
        try:
            name = f["name"]
            fam = name.getDebugName(16) or name.getDebugName(1) or ""
            sty = name.getDebugName(17) or name.getDebugName(2) or "Regular"
            ps = name.getDebugName(6) or ""
            os2 = f["OS/2"] if "OS/2" in f else None
            weight = int(getattr(os2, "usWeightClass", 400) or 400)
            italic = bool(os2 and (os2.fsSelection & 1)) or "italic" in sty.lower() or "oblique" in sty.lower()
            if fam:
                out.append(FontFace(fam, sty, ps, min(900, max(100, weight)), italic, str(path), i))
        except Exception:
            continue
    return out


def _signature() -> str:
    parts = []
    for d in FONT_DIRS:
        try:
            parts.append(f"{d}:{int(d.stat().st_mtime)}:{len(os.listdir(d))}")
        except OSError:
            parts.append(f"{d}:-")
    return "|".join(parts)


@lru_cache(maxsize=1)
def index() -> tuple[FontFace, ...]:
    cache = paths.DERIVED / "fonts.json"
    sig = _signature()
    if cache.exists():
        try:
            data = json.loads(cache.read_text())
            if data.get("sig") == sig:
                return tuple(FontFace(**f) for f in data["faces"])
        except (ValueError, TypeError, KeyError):
            pass
    faces: list[FontFace] = []
    for d in FONT_DIRS:
        if not d.is_dir():
            continue
        for p in sorted(d.iterdir()):
            if p.suffix.lower() in EXTS or (d.name == ".r" and p.is_file()):
                faces.extend(_scan_file(p))
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"sig": sig, "faces": [f.__dict__ for f in faces]}))
    return tuple(faces)


def families() -> dict[str, list[FontFace]]:
    out: dict[str, list[FontFace]] = {}
    for f in index():
        out.setdefault(_norm(f.family), []).append(f)
    return out


def genre(family: str) -> str:
    low = family.lower()
    for g, rx in GENRE_HINTS:
        if re.search(rx, low):
            return g
    return "sans"


def _pick(faces: list[FontFace], weight: int, italic: bool) -> FontFace:
    def cost(f: FontFace):
        width_penalty = 300 if re.search(r"condensed|compressed|narrow|expanded|wide", f.style, re.I) else 0
        return abs(f.weight - weight) + (0 if f.italic == italic else 1000) + width_penalty
    return min(faces, key=cost)


@lru_cache(maxsize=512)
def resolve(family: str, weight: int = 400, italic: bool = False) -> tuple[FontFace | None, bool]:
    """(face, exact). exact=False means a genre fallback was used."""
    fams = families()
    want = _norm(family or "")
    if want and want in fams:
        return _pick(fams[want], weight, italic), True
    if want:  # 'Helvetica Neue Condensed Bold' style names: longest installed family that prefixes it
        hits = [k for k in fams if want.startswith(k) and len(k) >= 4]
        if hits:
            return _pick(fams[max(hits, key=len)], weight, italic), False
    for name in FALLBACKS[genre(family or "")] + FALLBACKS["sans"]:
        if _norm(name) in fams:
            return _pick(fams[_norm(name)], weight, italic), False
    return None, False


def offered() -> list[str]:
    fams = families()
    return [n for n in OFFER if _norm(n) in fams]
