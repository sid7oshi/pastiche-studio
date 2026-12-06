"""Cut detection (RGB + colour-histogram change, adaptive) and pacing statistics."""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

from .media import FFMPEG, probe


def frame_differences(path: str | Path, width: int = 64) -> tuple[np.ndarray, float]:
    """Per-frame change score in [0,1] at full frame rate: mean RGB pixel difference blended with a colour
    histogram distance. Unlike luma-only detectors this catches cuts between equally bright colours
    (flat-colour explainer graphics)."""
    p = probe(path)
    h = max(2, int(round(p.height * width / p.width / 2)) * 2)
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-an", "-vf", f"scale={width}:{h}:flags=area",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = len(raw) // (width * h * 3)
    f = np.frombuffer(raw[: n * width * h * 3], np.uint8).reshape(n, h, width, 3)
    if n < 2:
        return np.zeros(0), p.fps
    pix = np.abs(np.diff(f.astype(np.int16), axis=0)).mean((1, 2, 3)) / 255.0
    q = (f // 32).astype(np.int32)                          # 8x8x8 colour histogram
    codes = (q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]).reshape(n, -1)
    hist = np.stack([np.bincount(c, minlength=512) for c in codes]).astype(np.float32) / codes.shape[1]
    hd = 0.5 * np.abs(np.diff(hist, axis=0)).sum(1)       # total-variation distance in [0,1]
    return 0.5 * pix * 2.0 + 0.5 * hd, p.fps                # pix rarely exceeds 0.5, so scale it to match


def detect_cuts(path: str | Path, threshold: float = 12.0, min_shot: float | None = None) -> list[dict]:
    """Return [{t, score}] per cut. `threshold` is 0-100 (default 12 = 0.12 change score).

    A frame is a cut when its change score clears the threshold AND is >= 3x the local 75th percentile of its
    neighbours (so fast camera moves and animated graphics don't read as cuts). The 75th percentile, not the
    median, matters for 60 fps captures of 24/30 fps content: there every other frame is a duplicate, the
    median collapses to noise and every moving frame would look like a cut. Cuts closer than `min_shot`
    (default 2 frames) merge.
    """
    d, fps = frame_differences(path)
    return cuts_from_diffs(d, fps, threshold, min_shot)


def cuts_from_diffs(d: np.ndarray, fps: float, threshold: float = 12.0, min_shot: float | None = None) -> list[dict]:
    """detect_cuts on precomputed frame differences (so one decode can serve several thresholds)."""
    if not len(d):
        return []
    min_shot = min_shot if min_shot is not None else 2.0 / max(fps, 1.0)
    thr = threshold / 100.0
    local = local_level(d, max(4, int(round(fps / 3))))
    hits = np.where((d >= thr) & (d >= 3.0 * local))[0]
    raw = [{"t": round((i + 1) / fps, 4), "score": round(float(d[i]) * 100, 1)} for i in hits]
    return merge_close(raw, min_shot)


def local_level(d: np.ndarray, w: int, q: float = 75) -> np.ndarray:
    """Per-frame q-th percentile of the w neighbours on each side (the frame itself excluded)."""
    pad = np.pad(d, w, mode="edge")
    return np.array([np.percentile(np.concatenate([pad[i:i + w], pad[i + w + 1:i + 2 * w + 1]]), q) for i in range(len(d))])


def merge_close(cuts: list[dict], min_gap: float) -> list[dict]:
    out: list[dict] = []
    for c in sorted(cuts, key=lambda c: c["t"]):
        if c["t"] <= 0.0:
            continue
        if out and c["t"] - out[-1]["t"] < min_gap:
            if c["score"] > out[-1]["score"]:
                out[-1] = c
            continue
        out.append(c)
    return out


def shots_from_cuts(cut_times: list[float], duration: float) -> list[tuple[float, float]]:
    edges = [0.0] + [t for t in sorted(cut_times) if 0 < t < duration] + [duration]
    return [(a, b) for a, b in zip(edges, edges[1:]) if b - a > 1e-6]


def pacing_stats(cut_times: list[float], duration: float, window: float = 10.0) -> dict:
    """Average shot length, distribution, cuts/min, and a pacing curve (cuts per `window` seconds)."""
    shots = shots_from_cuts(cut_times, duration)
    lens = np.array([b - a for a, b in shots]) if shots else np.array([duration])
    n_win = max(1, int(np.ceil(duration / window)))
    curve = np.zeros(n_win, int)
    for t in cut_times:
        if 0 < t < duration:
            curve[min(n_win - 1, int(t // window))] += 1
    buckets = {"<0.5s": 0, "0.5-1s": 0, "1-2s": 0, "2-4s": 0, "4-8s": 0, ">8s": 0}
    for L in lens:
        k = "<0.5s" if L < .5 else "0.5-1s" if L < 1 else "1-2s" if L < 2 else "2-4s" if L < 4 else "4-8s" if L < 8 else ">8s"
        buckets[k] += 1
    third = duration / 3
    def asl_in(a: float, b: float) -> float | None:
        xs = [y - x for x, y in shots if a <= (x + y) / 2 < b]
        return round(float(np.mean(xs)), 3) if xs else None
    return {
        "shots": len(shots),
        "cuts": len(shots) - 1,
        "duration": round(duration, 3),
        "asl": round(float(lens.mean()), 3),
        "median_shot": round(float(np.median(lens)), 3),
        "p10_shot": round(float(np.percentile(lens, 10)), 3),
        "p90_shot": round(float(np.percentile(lens, 90)), 3),
        "longest_shot": round(float(lens.max()), 3),
        "cuts_per_min": round((len(shots) - 1) / duration * 60, 2) if duration else 0.0,
        "shot_length_buckets": buckets,
        "pacing_curve": {"window_s": window, "cuts": curve.tolist()},
        "asl_by_third": {"open": asl_in(0, third), "middle": asl_in(third, 2 * third), "close": asl_in(2 * third, duration + 1)},
        "acceleration": _acceleration(curve),
    }


def _acceleration(curve: np.ndarray) -> str:
    """Describe the pacing shape: does the cut rate build, decay, or hold?"""
    if len(curve) < 3 or curve.sum() == 0:
        return "flat"
    x = np.arange(len(curve))
    slope = float(np.polyfit(x, curve, 1)[0])
    rel = slope * len(curve) / max(curve.mean(), 1e-6)
    if rel > 0.5:
        return "builds"
    if rel < -0.5:
        return "decays"
    peak = int(curve.argmax())
    if 0 < peak < len(curve) - 1 and curve[peak] > 1.8 * curve.mean():
        return f"spikes in window {peak + 1} of {len(curve)}"
    return "steady"
