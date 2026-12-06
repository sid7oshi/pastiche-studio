"""The reference renderer: CloneSpec -> frames, in pure Python (Pillow + numpy). No browser needed.

It is the renderer that SCORES a clone, so its behaviour defines the spec; emit_html and emit_jsx follow it.
Each visible leaf is drawn into its own supersampled bitmap in box coordinates, then mapped onto the canvas
through its world transform (parents' transforms multiplied in), clipped to the bitmap's footprint.
"""
from __future__ import annotations

import math
import re
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import fonts
from .easing import pose
from .spec import CloneSpec, Layer

SS = 2  # leaf supersampling (Pillow shapes are not anti-aliased)
MAX_BITMAP = 4096


# ---------------------------------------------------------------- colour
def rgba(hexstr: str, opacity: float = 1.0) -> tuple[int, int, int, int]:
    h = hexstr.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    a = int(h[6:8], 16) if len(h) == 8 else 255
    return r, g, b, int(round(a * opacity))


# ---------------------------------------------------------------- SVG paths
_TOK = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


def _bez(points, n=16):
    """Flatten a cubic/quadratic bezier given its control points."""
    out = []
    for i in range(1, n + 1):
        t = i / n
        if len(points) == 4:
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = points
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
            out.append((a * x0 + b * x1 + c * x2 + d * x3, a * y0 + b * y1 + c * y2 + d * y3))
        else:
            (x0, y0), (x1, y1), (x2, y2) = points
            a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t ** 2
            out.append((a * x0 + b * x1 + c * x2, a * y0 + b * y1 + c * y2))
    return out


def _arc(p0, rx, ry, phi, large, sweep, p1, n=24):
    """SVG endpoint arc -> points (F.6.5 of the SVG spec)."""
    (x1, y1), (x2, y2) = p0, p1
    if rx == 0 or ry == 0 or (x1 == x2 and y1 == y2):
        return [p1]
    rx, ry = abs(rx), abs(ry)
    ph = math.radians(phi)
    cp, sp = math.cos(ph), math.sin(ph)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = (x1p / rx) ** 2 + (y1p / ry) ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if large == sweep:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx, cy = cp * cxp - sp * cyp + (x1 + x2) / 2, sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    out = []
    for i in range(1, n + 1):
        a = t1 + dt * i / n
        out.append((cx + rx * math.cos(a) * cp - ry * math.sin(a) * sp, cy + rx * math.cos(a) * sp + ry * math.sin(a) * cp))
    return out


@lru_cache(maxsize=2048)
def parse_path(d: str) -> tuple[tuple[tuple[tuple[float, float], ...], bool], ...]:
    """SVG path data -> ((points, closed), ...) flattened, in the path's own coordinates."""
    toks = _TOK.findall(d)
    subs: list[tuple[list, bool]] = []
    cur: list = []
    x = y = sx = sy = 0.0
    last_ctrl = None
    cmd = None
    i = 0

    def close_sub(closed):
        nonlocal cur
        if len(cur) > 1:
            subs.append((cur, closed))
        cur = []

    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                close_sub(True)
                x, y = sx, sy
                last_ctrl = None
                cur = [(x, y)]
                continue
        if cmd is None:
            raise ValueError("path data must start with a command")
        n = _ARGS[cmd.upper()]
        args = [float(v) for v in toks[i:i + n]]
        if len(args) < n:
            break
        i += n
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if c == "M":
            close_sub(False)
            x, y = args[0] + ox, args[1] + oy
            sx, sy = x, y
            cur = [(x, y)]
            cmd = "l" if rel else "L"  # implicit lineto after the first pair
            last_ctrl = None
        elif c == "L":
            x, y = args[0] + ox, args[1] + oy
            cur.append((x, y))
            last_ctrl = None
        elif c == "H":
            x = args[0] + ox
            cur.append((x, y))
            last_ctrl = None
        elif c == "V":
            y = args[0] + oy
            cur.append((x, y))
            last_ctrl = None
        elif c == "C":
            p1 = (args[0] + ox, args[1] + oy)
            p2 = (args[2] + ox, args[3] + oy)
            p3 = (args[4] + ox, args[5] + oy)
            cur.extend(_bez([(x, y), p1, p2, p3]))
            last_ctrl = ("C", p2)
            x, y = p3
        elif c == "S":
            p1 = (2 * x - last_ctrl[1][0], 2 * y - last_ctrl[1][1]) if last_ctrl and last_ctrl[0] == "C" else (x, y)
            p2 = (args[0] + ox, args[1] + oy)
            p3 = (args[2] + ox, args[3] + oy)
            cur.extend(_bez([(x, y), p1, p2, p3]))
            last_ctrl = ("C", p2)
            x, y = p3
        elif c == "Q":
            p1 = (args[0] + ox, args[1] + oy)
            p2 = (args[2] + ox, args[3] + oy)
            cur.extend(_bez([(x, y), p1, p2]))
            last_ctrl = ("Q", p1)
            x, y = p2
        elif c == "T":
            p1 = (2 * x - last_ctrl[1][0], 2 * y - last_ctrl[1][1]) if last_ctrl and last_ctrl[0] == "Q" else (x, y)
            p2 = (args[0] + ox, args[1] + oy)
            cur.extend(_bez([(x, y), p1, p2]))
            last_ctrl = ("Q", p1)
            x, y = p2
        elif c == "A":
            p1 = (args[5] + ox, args[6] + oy)
            cur.extend(_arc((x, y), args[0], args[1], args[2], int(args[3]), int(args[4]), p1))
            x, y = p1
            last_ctrl = None
    close_sub(False)
    return tuple((tuple(p), closed) for p, closed in subs)


def truncate(subpaths, fraction: float):
    """Draw-on: keep the first `fraction` of the total length of all subpaths, in order."""
    if fraction >= 1:
        return subpaths
    lengths = [sum(math.dist(a, b) for a, b in zip(pts, pts[1:] + ((pts[0],) if closed else ()))) for pts, closed in subpaths]
    budget = sum(lengths) * max(0.0, fraction)
    out = []
    for (pts, closed), length in zip(subpaths, lengths):
        seq = list(pts) + ([pts[0]] if closed else [])
        if budget >= length:
            out.append((tuple(seq), False))
            budget -= length
            continue
        kept = [seq[0]]
        for a, b in zip(seq, seq[1:]):
            seg = math.dist(a, b)
            if budget >= seg:
                kept.append(b)
                budget -= seg
            else:
                q = budget / seg if seg else 0
                kept.append((a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q))
                budget = 0
                break
        if len(kept) > 1:
            out.append((tuple(kept), False))
        break
    return tuple(out)


# ---------------------------------------------------------------- matrices
def _m(a=1.0, b=0.0, c=0.0, d=1.0, e=0.0, f=0.0) -> np.ndarray:
    """2D affine [[a c e],[b d f],[0 0 1]] (x' = a x + c y + e)."""
    return np.array([[a, c, e], [b, d, f], [0, 0, 1]], dtype=float)


def local_matrix(p: dict) -> np.ndarray:
    w, h = p["w"], p["h"]
    r = math.radians(p["rotation"])
    s = p["scale"]
    t1 = _m(e=p["x"] + w / 2, f=p["y"] + h / 2)
    rot = _m(math.cos(r), math.sin(r), -math.sin(r), math.cos(r))
    sc = _m(s, 0, 0, s)
    t2 = _m(e=-w / 2, f=-h / 2)
    return t1 @ rot @ sc @ t2


# ---------------------------------------------------------------- text
@lru_cache(maxsize=256)
def _font(family: str, weight: int, italic: bool, px: int):
    face, _ = fonts.resolve(family or "Helvetica Neue", weight, italic)
    if face is None:
        return ImageFont.load_default(size=px)
    return ImageFont.truetype(face.path, px, index=face.index)


def text_lines(layer: Layer, reveal: float) -> list[str]:
    text = layer.text.upper() if layer.style.caps else layer.text
    if reveal < 1:
        visible = math.ceil(len(text.replace("\n", "")) * reveal)
        out, n = [], 0
        for ch in text:
            if ch == "\n":
                out.append(ch)
                continue
            if n >= visible:
                break
            out.append(ch)
            n += 1
        text = "".join(out)
    return text.split("\n")


def _line_width(font, line: str, tracking: float) -> float:
    if not line:
        return 0.0
    if tracking == 0:
        return font.getlength(line)
    return sum(font.getlength(ch) for ch in line) + tracking * (len(line) - 1)


# ---------------------------------------------------------------- the renderer
class Renderer:
    def __init__(self, spec: CloneSpec, scale: float = 1.0):
        self.spec = spec
        self.scale = scale
        self.W = max(1, round(spec.width * scale))
        self.H = max(1, round(spec.height * scale))
        self.by_id = {l.id: l for l in spec.layers}
        self.missing_fonts: set[str] = set()
        for l in spec.layers:
            if l.kind == "text":
                face, exact = fonts.resolve(l.style.font or "Helvetica Neue", l.style.weight, l.style.italic)
                if not exact:
                    self.missing_fonts.add(f"{l.style.font or '(none)'} -> {face.family if face else 'default'}")

    # -- helpers
    def _chain(self, layer: Layer) -> list[Layer]:
        chain = [layer]
        while chain[-1].parent:
            chain.append(self.by_id[chain[-1].parent])
        return chain[::-1]

    def frame(self, t: float) -> Image.Image:
        canvas = Image.new("RGBA", (self.W, self.H), rgba(self.spec.background))
        for layer in self.spec.layers:
            if layer.kind == "group" or not (layer.start <= t < layer.end):
                continue
            chain = self._chain(layer)
            if any(not (a.start <= t < a.end) for a in chain):
                continue
            M = _m(self.scale, 0, 0, self.scale)
            opacity = 1.0
            for a in chain:
                p = pose(a, t)
                M = M @ local_matrix(p)
                opacity *= p["opacity"] * (rgba(a.style.fill)[3] / 255 if a.kind == "group" and a.style.fill else 1)
            p = pose(layer, t)
            if opacity <= 0.002 or p["w"] <= 0 or p["h"] <= 0:
                continue
            self._draw_leaf(canvas, layer, p, M, opacity)
        img = canvas.convert("RGB")
        if self.spec.grain or self.spec.vignette:
            img = self._finish(img, t)
        return img

    def _finish(self, img: Image.Image, t: float) -> Image.Image:
        a = np.asarray(img).astype(np.float32)
        if self.spec.vignette:
            yy, xx = np.mgrid[0:self.H, 0:self.W]
            r2 = ((xx - self.W / 2) / (self.W / 2)) ** 2 + ((yy - self.H / 2) / (self.H / 2)) ** 2
            a *= (1 - self.spec.vignette * 0.5 * np.clip(r2 / 2, 0, 1))[..., None]
        if self.spec.grain:
            rng = np.random.default_rng(int(round(t * self.spec.fps)) + 7)
            a += rng.normal(0, self.spec.grain * 18, (self.H, self.W, 1)).astype(np.float32)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def _draw_leaf(self, canvas: Image.Image, layer: Layer, p: dict, M: np.ndarray, opacity: float):
        st = layer.style
        w, h = p["w"], p["h"]
        world = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        # padding (local units) for stroke, shadow, blur and text overflow
        pad = st.stroke_width / 2 + p["blur"] * 3 + 2
        if st.shadow:
            pad += st.shadow_blur * 2 + max(abs(st.shadow_x), abs(st.shadow_y))
        lines, font, lw, overflow = None, None, [], 0.0
        k = max(0.05, world * SS)
        if layer.kind == "text":
            px = max(1, round((st.size or 24) * k))
            font = _font(st.font or "Helvetica Neue", st.weight, st.italic, px)
            lines = text_lines(layer, p["reveal"])
            lw = [_line_width(font, ln, st.tracking * k) for ln in lines]
            overflow = max([0.0] + [x / k - w for x in lw])
            pad += overflow + (st.size or 24) * 0.5
        bw, bh = (w + 2 * pad) * k, (h + 2 * pad) * k
        if max(bw, bh) > MAX_BITMAP:
            k *= MAX_BITMAP / max(bw, bh)
            if layer.kind == "text":  # re-measure at the reduced size
                font = _font(st.font or "Helvetica Neue", st.weight, st.italic, max(1, round((st.size or 24) * k)))
                lw = [_line_width(font, ln, st.tracking * k) for ln in lines]
        bw, bh = max(1, math.ceil((w + 2 * pad) * k)), max(1, math.ceil((h + 2 * pad) * k))
        bmp = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        o = pad * k  # local (0,0) inside the bitmap
        box = [o, o, o + w * k, o + h * k]

        if layer.kind in ("rect", "plate", "ellipse"):
            self._shape(bmp, layer, box, k)
        elif layer.kind == "path":
            self._path(bmp, layer, p, w, h, o, k)
        elif layer.kind == "text":
            self._text(bmp, layer, lines, lw, font, w, h, o, k)

        if p["reveal"] < 1 and layer.kind in ("rect", "plate", "ellipse") or \
                (layer.kind == "path" and not st.stroke and p["reveal"] < 1):
            cut = int(round(o + w * k * p["reveal"]))
            alpha = bmp.getchannel("A")
            ImageDraw.Draw(alpha).rectangle([cut, 0, bw, bh], fill=0)
            bmp.putalpha(alpha)
        if st.shadow:
            bmp = self._shadow(bmp, st, k)
        if p["blur"] > 0:
            bmp = bmp.filter(ImageFilter.GaussianBlur(p["blur"] * k))
        if opacity < 1:
            alpha = bmp.getchannel("A").point(lambda v: int(v * opacity))
            bmp.putalpha(alpha)
        # bitmap pixel -> canvas pixel
        A = M @ _m(e=-pad, f=-pad) @ _m(1 / k, 0, 0, 1 / k)
        corners = A @ np.array([[0, bw, bw, 0], [0, 0, bh, bh], [1, 1, 1, 1]], dtype=float)
        x0, y0 = max(0, math.floor(corners[0].min())), max(0, math.floor(corners[1].min()))
        x1, y1 = min(self.W, math.ceil(corners[0].max())), min(self.H, math.ceil(corners[1].max()))
        if x1 <= x0 or y1 <= y0:
            return
        inv = np.linalg.inv(_m(e=-x0, f=-y0) @ A)  # region pixel -> bitmap pixel
        patch = bmp.transform((x1 - x0, y1 - y0), Image.AFFINE,
                              data=(inv[0, 0], inv[0, 1], inv[0, 2], inv[1, 0], inv[1, 1], inv[1, 2]),
                              resample=Image.BICUBIC)
        canvas.alpha_composite(patch, (x0, y0))

    def _fill_image(self, size, st, k) -> Image.Image | None:
        if not st.fill:
            return None
        if not st.fill2:
            return Image.new("RGBA", size, rgba(st.fill))
        w, h = size
        ang = math.radians(st.angle)
        dx, dy = math.sin(ang), -math.cos(ang)  # CSS: 0deg points up, 90deg right
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        proj = (xx - w / 2) * dx + (yy - h / 2) * dy
        half = (abs(w * dx) + abs(h * dy)) / 2 or 1
        q = np.clip((proj / half + 1) / 2, 0, 1)[..., None]
        c1, c2 = np.array(rgba(st.fill), np.float32), np.array(rgba(st.fill2), np.float32)
        return Image.fromarray((c1 * (1 - q) + c2 * q).astype(np.uint8), "RGBA")

    def _shape(self, bmp, layer, box, k):
        st = layer.style
        mask = Image.new("L", bmp.size, 0)
        dm = ImageDraw.Draw(mask)
        if layer.kind == "ellipse":
            dm.ellipse(box, fill=255)
        else:
            dm.rounded_rectangle(box, radius=st.radius * k, fill=255)
        fill = self._fill_image(bmp.size, st, k)
        if layer.kind == "plate" and fill is None:
            fill = Image.new("RGBA", bmp.size, (110, 110, 110, 255))
        if fill is not None:
            a = Image.composite(fill, Image.new("RGBA", bmp.size, (0, 0, 0, 0)), mask)
            fa = np.asarray(fill.getchannel("A"), np.float32) * np.asarray(mask, np.float32) / 255
            a.putalpha(Image.fromarray(fa.astype(np.uint8)))
            bmp.alpha_composite(a)
        d = ImageDraw.Draw(bmp)
        if layer.kind == "plate":
            ink = (230, 230, 230, 200)
            d.line([box[0], box[1], box[2], box[3]], fill=ink, width=max(1, int(2 * k)))
            d.line([box[0], box[3], box[2], box[1]], fill=ink, width=max(1, int(2 * k)))
            label = ("PLATE: " + layer.text)[:60]
            f = _font("Menlo", 400, False, max(8, int(14 * k)))
            d.text((box[0] + 8 * k, box[1] + 8 * k), label, font=f, fill=ink)
        if st.stroke and st.stroke_width > 0:
            sw = max(1, round(st.stroke_width * k))
            if layer.kind == "ellipse":
                d.ellipse(box, outline=rgba(st.stroke), width=sw)
            else:
                d.rounded_rectangle(box, radius=st.radius * k, outline=rgba(st.stroke), width=sw)

    def _path(self, bmp, layer, p, w, h, o, k):
        st = layer.style
        subs = parse_path(layer.path)
        scaled = tuple((tuple((o + x / 100 * w * k, o + y / 100 * h * k) for x, y in pts), closed) for pts, closed in subs)
        d = ImageDraw.Draw(bmp)
        if st.fill:
            fill = self._fill_image(bmp.size, st, k)
            mask = Image.new("L", bmp.size, 0)
            dm = ImageDraw.Draw(mask)
            for pts, _ in scaled:
                if len(pts) >= 3:
                    dm.polygon(pts, fill=255)
            layer_img = Image.new("RGBA", bmp.size, (0, 0, 0, 0))
            layer_img.paste(fill, (0, 0), mask)
            bmp.alpha_composite(layer_img)
        if st.stroke and st.stroke_width > 0:
            draw_subs = truncate(scaled, p["reveal"]) if p["reveal"] < 1 else scaled
            sw = max(1, round(st.stroke_width * k))
            for pts, closed in draw_subs:
                seq = list(pts) + ([pts[0]] if closed else [])
                if len(seq) >= 2:
                    d.line(seq, fill=rgba(st.stroke), width=sw, joint="curve")
                    r = sw / 2  # round caps, like stroke-linecap: round
                    for cx, cy in (seq[0], seq[-1]):
                        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(st.stroke))

    def _text(self, bmp, layer, lines, lw, font, w, h, o, k):
        st = layer.style
        size = (st.size or 24) * k
        lh = size * st.leading
        asc, desc = font.getmetrics()
        d = ImageDraw.Draw(bmp)
        colour = rgba(st.fill or "#FFFFFF")
        for i, (line, width) in enumerate(zip(lines, lw)):
            if st.align == "center":
                x = o + (w * k - width) / 2
            elif st.align == "right":
                x = o + w * k - width
            else:
                x = o
            base = o + i * lh + (lh - (asc + desc)) / 2 + asc  # CSS half-leading
            if st.tracking == 0:
                d.text((x, base), line, font=font, fill=colour, anchor="ls")
            else:
                for ch in line:
                    d.text((x, base), ch, font=font, fill=colour, anchor="ls")
                    x += font.getlength(ch) + st.tracking * k

    def _shadow(self, bmp, st, k):
        alpha = bmp.getchannel("A")
        sh = Image.new("RGBA", bmp.size, rgba(st.shadow)[:3] + (0,))
        sa = alpha.filter(ImageFilter.GaussianBlur(st.shadow_blur * k / 2)) if st.shadow_blur else alpha
        a = rgba(st.shadow)[3] / 255
        sh.putalpha(sa.point(lambda v: int(v * a)))
        out = Image.new("RGBA", bmp.size, (0, 0, 0, 0))
        dx, dy = int(round(st.shadow_x * k)), int(round(st.shadow_y * k))
        out.alpha_composite(sh, dest=(max(0, dx), max(0, dy)), source=(max(0, -dx), max(0, -dy)))
        out.alpha_composite(bmp)
        return out


def render_frames(spec: CloneSpec, times: list[float], width: int | None = None) -> np.ndarray:
    scale = (width / spec.width) if width else 1.0
    r = Renderer(spec, scale)
    return np.stack([np.asarray(r.frame(t)) for t in times])
