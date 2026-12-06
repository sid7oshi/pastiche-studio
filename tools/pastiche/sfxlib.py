"""Free, licence-clean SFX for the studio, plus a catalogue that knows each sound's licence.

Sources (both commercial-safe, logged in assets/REGISTRY.md):
- Mixkit free SFX: the editing kit ghost-editor curated (whooshes, pops, impacts, risers, glitches, paper, typing),
  pinned by Mixkit id in its manifest. Mixkit licence: commercial use OK, no attribution, but the files may not be
  redistributed as-is, so they are fetched into media/sfx/mixkit (gitignored), never committed.
- Freesound CC0 pack: 27 reaction/foley sounds already shipped inside vendor/ghost-editor/library/sfx (public domain).
Every fetched file is trimmed of silence, cut to its role's max length, faded, 48 kHz WAV, peak-normalised to -1 dBFS.
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from . import paths
from .media import FFMPEG, FFPROBE

GHOST_SFX = lambda: paths.VENDOR / "ghost-editor" / "library" / "sfx"  # noqa: E731
MIXKIT_DIR = lambda: paths.MEDIA / "sfx" / "mixkit"  # noqa: E731
URL = "https://assets.mixkit.co/active_storage/sfx/{id}/{id}-preview.mp3"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 15_0) pastiche-studio/0.2"
MIXKIT_LICENCE = "Mixkit Free SFX licence (commercial OK, no attribution, no redistribution as-is)"


def mixkit_entries() -> list[dict]:
    m = GHOST_SFX() / "manifest.json"
    if not m.exists():
        raise FileNotFoundError(f"{m} missing: run `git submodule update --init vendor/ghost-editor`")
    out = []
    for key, v in json.loads(m.read_text()).items():
        hit = re.search(r"mixkit\.co.*#(\d+)\s*(.*)", v.get("source", ""))
        if v.get("licensed") and hit:
            out.append({"id": key, "mixkit_id": hit.group(1), "title": hit.group(2).strip(), "role": v.get("role", ""),
                        "tags": v.get("tags", []), "max": float(v.get("duration") or 2.0)})
    return out


def _tls():
    """Verified TLS with certifi's CA bundle (uv's standalone Python has no system CA store)."""
    import ssl
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def _normalise(src: Path, dst: Path, max_s: float) -> None:
    fade = min(0.25, max_s / 4)
    chain = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.01,"
             f"atrim=0:{max_s},afade=t=out:st={max(0.0, max_s - fade):.3f}:d={fade:.3f}")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "a.wav"
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(src), "-af", chain, "-ac", "2", "-ar", "48000", str(tmp)],
                       check=True)
        log = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(tmp), "-af", "volumedetect", "-f", "null",
                              "-"], capture_output=True, text=True).stderr
        peak = float(re.search(r"max_volume: (-?[\d.]+) dB", log).group(1))
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={-1.0 - peak:.2f}dB", "-ar", "48000",
                        "-c:a", "pcm_s16le", str(dst)], check=True)


def fetch_mixkit(only: list[str] | None = None, force: bool = False, progress=print) -> dict:
    dest = MIXKIT_DIR()
    dest.mkdir(parents=True, exist_ok=True)
    man_path = dest / "manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() else {}
    got, failed = 0, []
    for e in mixkit_entries():
        if only and e["id"] not in only:
            continue
        out = dest / f"{e['id']}.wav"
        if out.exists() and not force:
            continue
        try:
            req = urllib.request.Request(URL.format(id=e["mixkit_id"]), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30, context=_tls()) as r, \
                    tempfile.NamedTemporaryFile(suffix=".mp3") as tmp:
                tmp.write(r.read())
                tmp.flush()
                _normalise(Path(tmp.name), out, e["max"])
            manifest[e["id"]] = {"file": out.name, "role": e["role"], "tags": e["tags"], "title": e["title"],
                                 "source": f"https://mixkit.co/free-sound-effects/ #{e['mixkit_id']} {e['title']}",
                                 "licence": MIXKIT_LICENCE, "commercial": True}
            got += 1
            progress(f"  {e['id']:<26} {e['title']}")
        except Exception as exc:  # report, never write a fake entry
            failed.append(f"{e['id']}: {str(exc)[:80]}")
    man_path.write_text(json.dumps(manifest, indent=1))
    return {"fetched": got, "failed": failed, "total": len(manifest), "dir": paths.rel(dest)}


# ---------------------------------------------------------------- catalogue with licences
SFX_EXT = {".wav", ".mp3", ".aif", ".aiff", ".flac", ".m4a", ".ogg"}
FOLDER_RULES = [  # (path substring, licence) when a folder has no manifest
    (r"bbc|remarc", "BBC RemArc: personal/educational ONLY, never client or monetised work"),
    (r"Desktop/SFX", "own folder, licence unknown: check before client work"),
]


def _manifest_for(folder: Path) -> dict:
    m = folder / "manifest.json"
    if not m.exists():
        return {}
    try:
        data = json.loads(m.read_text())
    except ValueError:
        return {}
    return {v.get("file", k): v for k, v in data.items() if isinstance(v, dict)}


def licence_of(f: Path, entry: dict | None) -> str:
    if entry and entry.get("licence"):
        return entry["licence"]
    for rx, lic in FOLDER_RULES:
        if re.search(rx, str(f), re.I):
            return lic
    return "unknown: check before client work"


def catalog(folders: list[Path]) -> Path:
    """assets/sfx/catalog.tsv: name, seconds, licence, tags, path. `pastiche sfx` greps it (all words must match)."""
    rows = ["name\tseconds\tlicence\ttags\tpath"]
    seen = set()
    for root in folders:
        root = Path(root).expanduser()
        if not root.exists():
            continue
        manifests: dict[Path, dict] = {}
        for f in sorted(root.rglob("*")):
            if f.suffix.lower() not in SFX_EXT or any(p.startswith(".") or p == "CacheClip" for p in f.parts):
                continue
            if f.resolve() in seen:
                continue
            seen.add(f.resolve())
            man = manifests.setdefault(f.parent, _manifest_for(f.parent))
            entry = man.get(f.name)
            try:
                d = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(f)], capture_output=True, text=True, timeout=10).stdout.strip()
                secs = f"{float(d):.2f}" if d else ""
            except Exception:
                secs = ""
            tags = ",".join(([entry.get("role", "")] if entry and entry.get("role") else []) + (entry or {}).get("tags", []))
            path = str(f).replace(str(Path.home()), "~", 1)
            rows.append(f"{f.stem}\t{secs}\t{licence_of(f, entry)}\t{tags}\t{path}")
    out = paths.ASSETS / "sfx" / "catalog.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(rows) + "\n")
    return out


def default_folders() -> list[Path]:
    return [Path.home() / "Desktop/SFX", MIXKIT_DIR(), GHOST_SFX(), paths.ASSETS / "sfx"]


def search(words: list[str], commercial_only: bool = False) -> list[str]:
    cat = paths.ASSETS / "sfx" / "catalog.tsv"
    if not cat.exists():
        raise FileNotFoundError("no catalogue yet: run `pastiche sfx-index`")
    lines = cat.read_text().splitlines()[1:]
    hits = [l for l in lines if all(w.lower() in l.lower() for w in words)]
    if commercial_only:
        hits = [l for l in hits if re.search(r"CC0|commercial OK", l.split("\t")[2])]
    return hits
