"""Repo-relative paths. Everything resolves from the repo root so commands work from any cwd."""
from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(os.environ.get("PASTICHE_ROOT", Path(__file__).resolve().parents[2]))

STYLE = ROOT / "style"
REFS = STYLE / "references"          # committed: analysis, metrics, small frames
MEDIA = ROOT / "media"               # gitignored: source videos, renders, derived audio
MEDIA_REFS = MEDIA / "refs"
DERIVED = MEDIA / "derived"
MEMORY = ROOT / "memory"
DIARY = MEMORY / "diary"
ASSETS = ROOT / "assets"
VENDOR = ROOT / "vendor"
SKILL = ROOT / ".claude" / "skills" / "pastiche"

GENRES = ("vox-explainer", "lifestyle", "film", "documentary", "music-video", "commercial", "other")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return re.sub(r"-{2,}", "-", s)[:60] or "untitled"


def ref_dir(slug: str) -> Path:
    d = REFS / slug
    d.mkdir(parents=True, exist_ok=True)
    return d


def rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)
