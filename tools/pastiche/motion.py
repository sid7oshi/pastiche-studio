"""Motion energy: how much the picture moves inside shots (camera + subject + animation)."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from .media import frames_stream


def motion_profile(path: str | Path, cut_times: list[float], fps: float = 4.0) -> dict:
    frames, fps = frames_stream(path, fps=fps)
    if len(frames) < 2:
        return {"mean_energy": 0.0, "still_ratio": 1.0, "curve": []}
    f = frames.astype(np.float32) / 255.0
    diff = np.abs(np.diff(f, axis=0)).mean((1, 2))  # per step
    t = (np.arange(1, len(frames)) - 0.5) / fps
    # drop steps that straddle a cut so hard cuts don't count as motion
    keep = np.ones(len(diff), bool)
    for c in cut_times:
        keep &= np.abs(t - c) > (0.75 / fps)
    d = diff[keep] if keep.any() else diff
    curve_win = max(1, int(fps * 5))
    curve = [round(float(diff[i:i + curve_win].mean()), 4) for i in range(0, len(diff), curve_win)]
    return {
        "mean_energy": round(float(d.mean()), 4),
        "p90_energy": round(float(np.percentile(d, 90)), 4),
        "still_ratio": round(float((d < 0.004).mean()), 3),   # locked-off / static graphics
        "label": "kinetic" if d.mean() > 0.04 else "lively" if d.mean() > 0.018 else "calm" if d.mean() > 0.006 else "static",
        "curve_5s": curve,
    }
