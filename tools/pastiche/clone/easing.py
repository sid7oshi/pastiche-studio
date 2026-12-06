"""Easing + key interpolation. The JS twin lives in emit_html.RUNTIME; tests compare the two."""
from __future__ import annotations

import math

from .spec import Key, Layer

PROPS = ("x", "y", "w", "h", "opacity", "scale", "rotation", "reveal", "blur")


def ease(name: str, q: float) -> float:
    q = min(1.0, max(0.0, q))
    if name == "linear":
        return q
    if name == "hold":
        return 0.0
    if name == "in":
        return q ** 3
    if name == "out":
        return 1 - (1 - q) ** 3
    if name == "inout":
        return 4 * q ** 3 if q < 0.5 else 1 - (-2 * q + 2) ** 3 / 2
    if name == "expo":
        return 1.0 if q >= 1 else 1 - 2 ** (-10 * q)
    if name == "back":
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * (q - 1) ** 3 + c1 * (q - 1) ** 2
    if name == "elastic":
        if q in (0.0, 1.0):
            return q
        return 2 ** (-10 * q) * math.sin((q * 10 - 0.75) * (2 * math.pi) / 3) + 1
    raise ValueError(f"unknown ease {name}")


def pose(layer: Layer, t: float) -> dict[str, float]:
    """Interpolated key values of one layer at absolute time t."""
    keys: list[Key] = layer.keys
    if t <= keys[0].t or len(keys) == 1:
        k = keys[0]
        return {p: getattr(k, p) for p in PROPS}
    if t >= keys[-1].t:
        k = keys[-1]
        return {p: getattr(k, p) for p in PROPS}
    for a, b in zip(keys, keys[1:]):
        if a.t <= t < b.t:
            q = ease(a.ease, (t - a.t) / (b.t - a.t)) if b.t > a.t else 1.0
            return {p: getattr(a, p) + (getattr(b, p) - getattr(a, p)) * q for p in PROPS}
    k = keys[-1]
    return {p: getattr(k, p) for p in PROPS}
