#!/usr/bin/env python3
"""Mix QA: render VO / bed / SFX stems of a composition, measure them, fail if the bed or SFX crowd the voice.

    python3 vo/check_mix.py <bundle-dir> <CompositionId> <src/epNN/envelope.json> [--stems-dir DIR]
    python3 vo/check_mix.py --from-stems DIR <envelope.json>          (re-measure stems already rendered)

Rules (Gato's EP02 note: "bg sound was a bit louder and audio ducking was not done properly"):
  - while he speaks, the bed's momentary loudness sits >= 17 LU under the VO (median) and never closer than 12 LU
    (5th percentile of the gap), so every word reads on a phone speaker;
  - SFX can be loud in the gaps (MMH density) but where he is voicing, the loudest 5% of 100 ms frames stay >= 6 dB
    under the VO (simultaneous masking; the 400 ms momentary figure is printed too, but a hit placed in the gap just
    before a word smears into that window, so it is informational for SFX).
Prints the numbers and exits 1 on a fail. Needs Node 24 on PATH for the render (/opt/homebrew/bin).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import statistics as st

FFMPEG = "/opt/homebrew/bin/ffmpeg"
FPS = 30
BED_MEDIAN_MIN, BED_CLOSEST_MIN, SFX_P95_MIN = 17.0, 12.0, 6.0


def momentary(path: Path) -> list[float]:
    """EBU R128 momentary loudness (400 ms window) every 100 ms."""
    err = subprocess.run([FFMPEG, "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return [float(m) for m in re.findall(r"t:\s*[\d.]+\s+TARGET:.*?M:\s*(-?[\d.]+)", err)]


def frames_db(path: Path, hop: float = 0.1) -> list[float]:
    """RMS level (dBFS) of consecutive 100 ms frames, K-weighting approximated by a 100 Hz high-pass + presence shelf."""
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-af", "highpass=f=100,treble=g=4:f=1500", "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    import array
    a = array.array("f"); a.frombytes(raw)
    n = int(16000 * hop)
    out = []
    for i in range(0, len(a) - n + 1, n):
        seg = a[i:i + n]
        ms = sum(x * x for x in seg) / n
        out.append(10 * __import__("math").log10(ms + 1e-12))
    return out


def render_stem(bundle: str, comp: str, stem: str, out: Path) -> None:
    subprocess.run(["npx", "remotion", "render", bundle, comp, str(out), "--codec=wav",
                    f"--props={json.dumps({'stem': stem})}", "--log=error"], check=True)


def pct(xs: list[float], p: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, int(round(p / 100 * (len(xs) - 1)))))]


def analyse(stems: Path, env: list[float]) -> tuple[dict, list[str]]:
    vo, bed, sfx = (momentary(stems / f"{s}.wav") for s in ("vo", "bed", "sfx"))
    n = min(len(vo), len(bed), len(sfx))

    def speaking(i: int) -> bool:  # momentary index i covers (i*0.1 - 0.4, i*0.1]; speech = envelope busy there
        f0, f1 = int(max(0, (i * 0.1 - 0.4)) * FPS), int(i * 0.1 * FPS)
        seg = env[f0:f1 + 1]
        return bool(seg) and sum(v > 0.06 for v in seg) >= 0.6 * len(seg)

    sp = [i for i in range(4, n) if speaking(i) and vo[i] > -60]
    gap_bed = [vo[i] - bed[i] for i in sp]
    gap_sfx = [vo[i] - sfx[i] for i in sp if sfx[i] > -60]
    quiet = [bed[i] for i in range(4, n) if i not in set(sp) and bed[i] > -70]
    vf, sf = frames_db(stems / "vo.wav"), frames_db(stems / "sfx.wav")
    voiced = [i for i in range(min(len(vf), len(sf))) if (env[int((i + 0.5) * 0.1 * FPS)] if int((i + 0.5) * 0.1 * FPS) < len(env) else 0) > 0.06]
    mask = [vf[i] - sf[i] for i in voiced if sf[i] > -70]
    r = {
        "speech_windows": len(sp),
        "vo_momentary_median": round(st.median(vo[i] for i in sp), 1),
        "bed_under_vo_median_LU": round(st.median(gap_bed), 1),
        "bed_under_vo_closest_LU(p5)": round(pct(gap_bed, 5), 1),
        "bed_in_gaps_median": round(st.median(quiet), 1) if quiet else None,
        "sfx_under_vo_p5_LU(400ms, info)": round(pct(gap_sfx, 5), 1) if gap_sfx else None,
        "sfx_under_vo_p5_dB(100ms voiced)": round(pct(mask, 5), 1) if mask else None,
    }
    fails = []
    if r["bed_under_vo_median_LU"] < BED_MEDIAN_MIN:
        fails.append(f"bed too hot under speech: median {r['bed_under_vo_median_LU']} LU under VO (< {BED_MEDIAN_MIN})")
    if r["bed_under_vo_closest_LU(p5)"] < BED_CLOSEST_MIN:
        fails.append(f"bed crowds the VO somewhere: p5 {r['bed_under_vo_closest_LU(p5)']} LU (< {BED_CLOSEST_MIN})")
    if mask and r["sfx_under_vo_p5_dB(100ms voiced)"] < SFX_P95_MIN:
        fails.append(f"SFX mask words: loudest 5% of voiced frames only {r['sfx_under_vo_p5_dB(100ms voiced)']} dB under VO (< {SFX_P95_MIN})")
    return r, fails


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle", nargs="?")
    ap.add_argument("comp", nargs="?")
    ap.add_argument("envelope")
    ap.add_argument("--stems-dir", default=None)
    ap.add_argument("--from-stems", default=None)
    a = ap.parse_args()
    env = json.loads(Path(a.envelope).read_text())
    if a.from_stems:
        stems = Path(a.from_stems)
    else:
        stems = Path(a.stems_dir or f"out/stems_{a.comp}")
        stems.mkdir(parents=True, exist_ok=True)
        for s in ("vo", "bed", "sfx"):
            render_stem(a.bundle, a.comp, s, stems / f"{s}.wav")
    r, fails = analyse(stems, env)
    for k, v in r.items():
        print(f"{k:32s} {v}")
    for f in fails:
        print("FAIL", f)
    print("mix: PASS" if not fails else "mix: FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
