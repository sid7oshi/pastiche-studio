#!/usr/bin/env python3
"""Measure integrated loudness (EBU R128) of every audio file in public/audio -> src/audio_levels.json.

src/mix.tsx computes bed gains from these numbers (never by ear). Re-run after adding or replacing audio:
    python3 vo/measure_levels.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

FFMPEG = "/opt/homebrew/bin/ffmpeg"
ROOT = Path(__file__).resolve().parent.parent


def loudness(path: Path) -> tuple[float, float]:
    """(integrated LUFS, max momentary LUFS). Short SFX have no reliable integrated value; their max momentary is
    what the ear hears, so src/mix.tsx normalises SFX by it."""
    err = subprocess.run([FFMPEG, "-i", str(path), "-af", "apad=pad_dur=0.5,ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    vals = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    moms = [float(m) for m in re.findall(r"M:\s*(-?[\d.]+)", err)]
    if not vals or not moms:
        raise RuntimeError(f"no loudness for {path}")
    return float(vals[-1]), max(moms)


def main() -> int:
    audio = ROOT / "public" / "audio"
    out = ROOT / "src" / "audio_levels.json"
    levels: dict[str, float] = {}
    for p in sorted(audio.iterdir()):
        if p.suffix in {".wav", ".mp3"}:
            i, m = loudness(p)
            levels[f"audio/{p.name}"] = i          # integrated (VO, beds)
            levels[f"audio/{p.name}#M"] = m        # max momentary (SFX)
    out.write_text(json.dumps(levels, indent=1) + "\n")
    for k, v in levels.items():
        if not k.endswith("#M"):
            print(f"{v:7.1f} LUFS  (max M {levels[k + '#M']:6.1f})  {k}")
    print(f"-> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
