"""Visual digests Claude can read cheaply: one contact sheet + palette strip instead of dozens of frames."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def tc(t: float) -> str:
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:05.2f}"


def _font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # very old Pillow
        return ImageFont.load_default()


def contact_sheet(frames: np.ndarray, times: list[float], out: Path, cols: int = 6, thumb_w: int = 240,
                  title: str = "") -> Path:
    if not len(frames):
        raise ValueError("no frames")
    h, w = frames.shape[1:3]
    th = int(round(h * thumb_w / w))
    rows = int(np.ceil(len(frames) / cols))
    pad, label_h, head = 6, 18, (28 if title else 0)
    sheet = Image.new("RGB", (cols * (thumb_w + pad) + pad, head + rows * (th + label_h + pad) + pad), (14, 14, 14))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((pad, 6), title, fill=(235, 235, 235), font=_font(16))
    for i, (f, t) in enumerate(zip(frames, times)):
        r, c = divmod(i, cols)
        x, y = pad + c * (thumb_w + pad), head + pad + r * (th + label_h + pad)
        sheet.paste(Image.fromarray(f).resize((thumb_w, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 2), f"#{i + 1}  {tc(t)}", fill=(200, 200, 200), font=_font(12))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=78)
    return out


def palette_strip(palette: list[dict], out: Path, width: int = 960, height: int = 90) -> Path:
    img = Image.new("RGB", (width, height), (0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 0.0
    for p in palette:
        w = p["share"] * width
        rgb = tuple(int(p["hex"][i:i + 2], 16) for i in (1, 3, 5))
        d.rectangle([int(x), 0, int(x + w) + 1, height], fill=rgb)
        lum = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
        if w > 60:
            d.text((int(x) + 4, height - 18), p["hex"], fill=(0, 0, 0) if lum > 140 else (255, 255, 255), font=_font(12))
        x += w
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


def save_frames(frames: np.ndarray, times: list[float], folder: Path, width: int = 320) -> list[str]:
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.jpg"):
        old.unlink()
    names = []
    for i, (f, t) in enumerate(zip(frames, times)):
        im = Image.fromarray(f)
        im = im.resize((width, int(round(im.height * width / im.width))), Image.LANCZOS)
        name = f"{i + 1:03d}_{t:07.2f}.jpg"
        im.save(folder / name, quality=72)
        names.append(name)
    return names
