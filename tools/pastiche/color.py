"""Colour and tone analysis: palette (k-means), luma/contrast/saturation/warmth per shot, grade fingerprint."""
from __future__ import annotations

import numpy as np


def rgb_to_hsv(rgb: np.ndarray) -> np.ndarray:
    """rgb float in [0,1], (...,3) -> hsv in [0,1]."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    rm = m & (mx == r)
    gm = m & (mx == g) & ~rm
    bm = m & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = (b - r)[gm] / d[gm] + 2
    h[bm] = (r - g)[bm] / d[bm] + 4
    h = h / 6.0
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return np.stack([h, s, mx], -1)


def luma(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def frame_stats(frame: np.ndarray) -> dict:
    f = frame.astype(np.float32) / 255.0
    y = luma(f)
    hsv = rgb_to_hsv(f)
    return {
        "luma": round(float(y.mean()), 4),
        "contrast": round(float(y.std()), 4),
        "saturation": round(float(hsv[..., 1].mean()), 4),
        "warmth": round(float((f[..., 0] - f[..., 2]).mean()), 4),   # >0 warm, <0 cool
        "tint": round(float((f[..., 1] - (f[..., 0] + f[..., 2]) / 2).mean()), 4),  # >0 green, <0 magenta
        "crushed_blacks": round(float((y < 0.04).mean()), 4),
        "clipped_whites": round(float((y > 0.97).mean()), 4),
    }


def kmeans_palette(pixels: np.ndarray, k: int = 8, iters: int = 20, seed: int = 7) -> list[dict]:
    """Deterministic k-means (k-means++ init) on (N,3) uint8 pixels. Returns [{hex, share}] sorted by share."""
    rng = np.random.default_rng(seed)
    x = pixels.reshape(-1, 3).astype(np.float32)
    if len(x) > 40000:
        x = x[rng.choice(len(x), 40000, replace=False)]
    k = min(k, len(np.unique(x, axis=0)))
    centers = [x[rng.integers(len(x))]]
    for _ in range(1, k):
        d2 = np.min(((x[:, None, :] - np.array(centers)[None]) ** 2).sum(-1), axis=1)
        probs = d2 / d2.sum() if d2.sum() > 0 else np.full(len(x), 1 / len(x))
        centers.append(x[rng.choice(len(x), p=probs)])
    c = np.array(centers)
    for _ in range(iters):
        lab = ((x[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
        new = np.array([x[lab == i].mean(0) if (lab == i).any() else c[i] for i in range(len(c))])
        if np.allclose(new, c, atol=0.5):
            c = new
            break
        c = new
    lab = ((x[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
    shares = np.bincount(lab, minlength=len(c)) / len(lab)
    order = np.argsort(-shares)
    return [{"hex": "#%02x%02x%02x" % tuple(int(round(v)) for v in c[i]), "share": round(float(shares[i]), 4)}
            for i in order]


def grade_fingerprint(frames: np.ndarray) -> dict:
    """Aggregate tone/colour stats over representative frames (one per shot)."""
    stats = [frame_stats(f) for f in frames]
    keys = stats[0].keys() if stats else []
    agg = {k: round(float(np.mean([s[k] for s in stats])), 4) for k in keys}
    spread = {k: round(float(np.std([s[k] for s in stats])), 4) for k in ("luma", "saturation", "warmth")} if stats else {}
    f = frames.astype(np.float32) / 255.0
    y = luma(f).ravel()
    shadows, mids, highs = y < 0.25, (y >= 0.25) & (y < 0.75), y >= 0.75
    flat = f.reshape(-1, 3)
    def cast(mask):
        if not mask.any():
            return None
        m = flat[mask].mean(0)
        return {"r-b": round(float(m[0] - m[2]), 4), "g-rb": round(float(m[1] - (m[0] + m[2]) / 2), 4)}
    hist = np.histogram(y, bins=10, range=(0, 1))[0]
    return {
        "mean": agg,
        "shot_to_shot_spread": spread,
        "split_tone": {"shadows": cast(shadows), "midtones": cast(mids), "highlights": cast(highs)},
        "luma_histogram_10": (hist / max(hist.sum(), 1)).round(4).tolist(),
        "look": describe_look(agg),
    }


def describe_look(m: dict) -> list[str]:
    if not m:
        return []
    tags = []
    tags.append("high-key" if m["luma"] > 0.55 else "low-key" if m["luma"] < 0.3 else "mid-key")
    tags.append("punchy contrast" if m["contrast"] > 0.26 else "flat/soft contrast" if m["contrast"] < 0.15 else "moderate contrast")
    tags.append("saturated" if m["saturation"] > 0.45 else "desaturated" if m["saturation"] < 0.2 else "natural saturation")
    tags.append("warm" if m["warmth"] > 0.04 else "cool" if m["warmth"] < -0.03 else "neutral white balance")
    if m["crushed_blacks"] > 0.08:
        tags.append("crushed blacks")
    if m["clipped_whites"] > 0.05:
        tags.append("blown highlights")
    if m["tint"] > 0.02:
        tags.append("green/teal tint")
    elif m["tint"] < -0.02:
        tags.append("magenta tint")
    return tags
