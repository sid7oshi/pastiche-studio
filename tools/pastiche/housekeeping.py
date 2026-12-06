"""Diary, context budget, SFX catalogue, doctor."""
from __future__ import annotations

import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path

from . import paths

# Hard caps on the files every session reads. Over budget = the session gets expensive; `pastiche budget` fails.
BUDGET = {
    "CLAUDE.md": 80,
    "memory/STATE.md": 60,
    "style/STYLEBOOK.md": 260,
    ".claude/skills/pastiche/SKILL.md": 160,
}


def budget() -> tuple[bool, str]:
    ok, lines = True, []
    for rel, cap in BUDGET.items():
        f = paths.ROOT / rel
        n = len(f.read_text().splitlines()) if f.exists() else 0
        words = len(f.read_text().split()) if f.exists() else 0
        flag = "OK  " if n <= cap else "OVER"
        ok &= n <= cap
        lines.append(f"{flag} {rel:40s} {n:4d}/{cap} lines  ~{int(words * 1.35)} tokens")
    return ok, "\n".join(lines)


def diary(title: str, body: str = "") -> Path:
    today = dt.date.today().isoformat()
    f = paths.DIARY / f"{today}.md"
    paths.DIARY.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%H:%M")
    if not f.exists():
        f.write_text(f"# {today}\n")
    with f.open("a") as fh:
        fh.write(f"\n## {stamp} — {title}\n\n{body.strip()}\n")
    return f




def sfx_catalog(folders: list[Path]) -> Path:
    """Kept for callers of the old name: the licence-aware catalogue lives in sfxlib."""
    from .sfxlib import catalog
    return catalog(folders)


def doctor() -> list[tuple[str, bool, str]]:
    home = Path.home()
    checks = []
    def add(name, ok, fix=""):
        checks.append((name, bool(ok), fix))
    add("ffmpeg", shutil.which("ffmpeg"), "brew install ffmpeg")
    add("ffprobe", shutil.which("ffprobe"), "brew install ffmpeg")
    try:
        import yt_dlp  # noqa: F401
        add("yt-dlp (python)", True)
    except ImportError:
        add("yt-dlp (python)", False, "cd tools && uv sync")
    try:
        import mlx_whisper  # noqa: F401
        add("mlx-whisper", True)
    except ImportError:
        add("mlx-whisper", False, "cd tools && uv sync")
    add("node >= 24 (/opt/homebrew/bin/node)", Path("/opt/homebrew/bin/node").exists(), "brew install node")
    add("uvx (Blender MCP)", shutil.which("uvx"), "brew install uv")
    add("Premiere connector built", (paths.VENDOR / "premiere-mcp/dist/index.js").exists(),
        "git submodule update --init vendor/premiere-mcp && cd vendor/premiere-mcp && npm install && npm run build")
    add("Premiere CEP panel installed", (home / "Library/Application Support/Adobe/CEP/extensions/MCPBridgeCEP").exists(),
        "cd vendor/premiere-mcp && npm run setup:mac")
    add("Blender MCP addon", any((home / "Library/Application Support/Blender").glob("*/scripts/addons/blender_mcp.py")),
        "uvx mcp-for-blender install-addon")
    add("After Effects installed", any(Path("/Applications").glob("Adobe After Effects*")), "Install via Creative Cloud")
    add("Premiere Pro installed", any(Path("/Applications").glob("Adobe Premiere Pro*")), "Install via Creative Cloud")
    cfg = home / ".claude.json"
    servers = {}
    if cfg.exists():
        servers = json.loads(cfg.read_text()).get("projects", {}).get(str(paths.ROOT), {}).get("mcpServers", {})
    for s in ("premiere-pro", "aftereffects", "blender"):
        add(f"MCP registered: {s}", s in servers, "bash scripts/setup.sh")
    add("vendor submodules checked out", (paths.VENDOR / "ghost-editor/SKILL.md").exists(), "git submodule update --init --depth 1")
    try:
        import google.genai  # noqa: F401
        add("google-genai (clone / editlog / copylook --describe)", True)
    except ImportError:
        add("google-genai (clone / editlog / copylook --describe)", False, "cd tools && uv sync")
    from .gemini import api_key
    add("Gemini key in .env (needed by clone, editlog)", api_key(),
        "get one at https://aistudio.google.com/apikey, then add GEMINI_API_KEY=... to .env (gitignored)")
    add("free SFX kit (media/sfx/mixkit)", any((paths.MEDIA / "sfx/mixkit").glob("*.wav")), "pastiche sfx-fetch")
    return checks
