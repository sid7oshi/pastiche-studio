"""copylook: take the LOOK of a reference (tone curve, split tone, saturation, vignette, grain) and put it on our footage.

Our version of ghost-editor's "match this reel" grade (its grade_lib conform) grown into a colourist tool:
- measure:  the reference's look in CIE Lab, read on many frames: the L* tone curve as quantiles (black point,
            roll-off, contrast all live there), the white balance per tonal zone from the LEAST chromatic pixels
            (walls and skin carry the light's colour; a blue sky or a red wall don't), chroma per zone, vignette,
            grain, letterbox.
- make:     style/looks/<name>/look.json + a generic.cube (assumes a typical Rec.709 source) for Premiere/AE.
- apply:    measures the CLIP too and bakes a clip-specific LUT that moves the clip's stats onto the look
            (quantile-mapped L*, zone tint removed then the look's added, chroma rescaled), plus vignette and grain;
            then re-measures the result and reports the error. --strength blends with identity.
- describe: optional Gemini pass that writes the look in colourist language (look.md).
The .cube files are standard (LUT_3D_SIZE 33, R fastest): Lumetri > Creative > Look, or AE "Apply Color LUT".
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np

from . import paths
from .media import FFMPEG, frames_at, probe



def looks_dir() -> Path:
    return paths.STYLE / "looks"


QS = np.array([0.5, 1, 2, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 98, 99, 99.5])
ZONES = ("shadows", "mids", "highlights")
# A typical, well-exposed Rec.709 source: what generic.cube assumes it is fed.
NEUTRAL = {"L_q": [3, 5, 8, 14, 21, 31, 39, 46, 52, 58, 64, 71, 80, 87, 93, 96, 98],
           "tint": {z: [0.0, 0.0] for z in ZONES}, "chroma": {"shadows": 9.0, "mids": 16.0, "highlights": 12.0}}


# ---------------------------------------------------------------- colour maths (sRGB D65 <-> CIE Lab)
def srgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    c = rgb.astype(np.float64)
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def lab_to_srgb(lab: np.ndarray) -> np.ndarray:
    fy = (lab[..., 0] + 16) / 116
    fx, fz = fy + lab[..., 1] / 500, fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f ** 3 > 216 / 24389, f ** 3, (116 * f - 16) / (24389 / 27)) * np.array([0.95047, 1.0, 1.08883])
    Minv = np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]])
    c = np.clip(xyz @ Minv.T, 0, None)
    c = np.where(c > 0.0031308, 1.055 * c ** (1 / 2.4) - 0.055, 12.92 * c)
    return np.clip(c, 0, 1)


def zone_weights(L: np.ndarray) -> np.ndarray:
    """Soft membership of each L* in shadows / mids / highlights (sums to 1)."""
    s = np.clip((50 - L) / 35, 0, 1)
    h = np.clip((L - 50) / 35, 0, 1)
    return np.stack([s, 1 - s - h, h], -1)


# ---------------------------------------------------------------- measuring
def letterbox(frames: np.ndarray) -> dict:
    lum = frames.mean(axis=3).mean(axis=0)  # (h, w)
    rows, cols = lum.mean(axis=1), lum.mean(axis=0)
    h, w = lum.shape
    top = int(np.argmax(rows > 6)) if (rows > 6).any() else 0
    bot = int(np.argmax(rows[::-1] > 6)) if (rows > 6).any() else 0
    left = int(np.argmax(cols > 6)) if (cols > 6).any() else 0
    right = int(np.argmax(cols[::-1] > 6)) if (cols > 6).any() else 0
    ih, iw = h - top - bot, w - left - right
    bars = (top + bot) / h > 0.04 or (left + right) / w > 0.04
    return {"bars": bool(bars), "crop": [top, bot, left, right], "aspect": round(iw / max(1, ih), 3) if bars else round(w / h, 3)}


def measure(frames: np.ndarray) -> dict:
    """The look of a set of RGB frames (N,H,W,3 uint8). Letterbox bars and blank frames are left out."""
    lb = letterbox(frames)
    t, b, l, r = lb["crop"]
    frames = frames[:, t:frames.shape[1] - b or None, l:frames.shape[2] - r or None]
    keep = [f for f in frames if f.std() > 4 and f.mean() > 4]
    if not keep:
        raise ValueError("no usable frames (all blank or black)")
    lab = srgb_to_lab(np.stack(keep) / 255.0)
    L, A, B = lab[..., 0].ravel(), lab[..., 1].ravel(), lab[..., 2].ravel()
    C = np.hypot(A, B)
    out = {"L_q": np.percentile(L, QS).round(2).tolist(), "tint": {}, "chroma": {}, "share": {}}
    for z, (lo, hi) in zip(ZONES, ((0, 33), (33, 66), (66, 101))):
        m = (L >= lo) & (L < hi) & (L > 2) & (L < 99)
        out["share"][z] = round(float(m.mean()), 3)
        if m.sum() < 200:
            out["tint"][z], out["chroma"][z] = [0.0, 0.0], NEUTRAL["chroma"][z]
            continue
        cz = C[m]
        quiet = cz <= np.percentile(cz, 40)  # the least chromatic 40 % carry the light's colour
        out["tint"][z] = [round(float(np.median(A[m][quiet])), 2), round(float(np.median(B[m][quiet])), 2)]
        out["chroma"][z] = round(float(np.mean(cz)), 2)
    # vignette: corner vs centre L* (per frame, median)
    Lf = lab[..., 0]
    h, w = Lf.shape[1:]
    ch, cw = max(1, h // 6), max(1, w // 6)
    centre = Lf[:, h // 2 - ch:h // 2 + ch, w // 2 - cw:w // 2 + cw].mean(axis=(1, 2))
    corners = np.mean([Lf[:, :ch, :cw].mean(axis=(1, 2)), Lf[:, :ch, -cw:].mean(axis=(1, 2)),
                       Lf[:, -ch:, :cw].mean(axis=(1, 2)), Lf[:, -ch:, -cw:].mean(axis=(1, 2))], axis=0)
    out["vignette"] = round(float(np.median(corners / np.maximum(centre, 1))), 3)
    # grain: high-frequency L* noise in flat areas
    from scipy.ndimage import gaussian_filter
    hf, flat = [], []
    for f in Lf:
        smooth = gaussian_filter(f, 1.2)
        grad = np.hypot(*np.gradient(gaussian_filter(f, 2.0)))
        m = grad < np.percentile(grad, 30)
        if m.sum() > 100:
            hf.append(float((f - smooth)[m].std()))
    out["grain"] = round(float(np.median(hf)), 3) if hf else 0.0
    out["letterbox"] = lb
    out["frames"] = len(keep)
    return out


def sample_frames(src: Path, n: int = 32, width: int = 480) -> np.ndarray:
    p = probe(src)
    lo, hi = p.duration * 0.03, p.duration * 0.97
    times = list(np.linspace(lo, hi, n)) if p.duration > 1 else [0.0]
    return frames_at(src, times, width=width)


def describe_look(m: dict) -> str:
    q = dict(zip(QS.tolist(), m["L_q"]))
    tint = lambda z: "neutral" if math.hypot(*m["tint"][z]) < 2 else \
        ("warm" if m["tint"][z][1] > 0 else "cool") + ("/magenta" if m["tint"][z][0] > 2 else "/green" if m["tint"][z][0] < -2 else "")
    return (f"black point L*{q[1.0]:.0f} (p1), shadows L*{q[10.0]:.0f}, mid L*{q[50.0]:.0f}, highlights L*{q[90.0]:.0f}, "
            f"white L*{q[99.0]:.0f} (p99) · contrast p5-p95 {q[95.0] - q[5.0]:.0f} · "
            f"shadows {tint('shadows')}, mids {tint('mids')}, highlights {tint('highlights')} · "
            f"chroma {m['chroma']['shadows']:.0f}/{m['chroma']['mids']:.0f}/{m['chroma']['highlights']:.0f} · "
            f"vignette {1 - m['vignette']:.0%} · grain {m['grain']:.2f} · aspect {m['letterbox']['aspect']}")


# ---------------------------------------------------------------- LUTs
def _mono(xs: list[float]) -> np.ndarray:
    return np.maximum.accumulate(np.asarray(xs, float))


SLOPE = (0.35, 2.2)   # the tone curve may compress or stretch, never posterise
TINT_REMOVE = 0.75     # quiet pixels still carry some content colour: don't neutralise all of it
CHROMA_K = (0.55, 1.6)


def tone_curve(src_q: list[float], look_q: list[float]) -> tuple[np.ndarray, np.ndarray]:
    """L* -> L* curve that moves the source quantiles onto the look's: smoothed, slope-limited, median-anchored."""
    from scipy.ndimage import gaussian_filter1d
    sx = np.concatenate([[0], _mono(src_q), [100]]) + np.arange(len(src_q) + 2) * 1e-6
    lx = np.concatenate([[0], _mono(look_q), [100]])
    grid = np.linspace(0, 100, 401)
    raw = gaussian_filter1d(np.interp(grid, sx, lx), 6, mode="nearest")
    slope = np.clip(np.gradient(raw, grid), *SLOPE)
    curve = np.concatenate([[0], np.cumsum((slope[1:] + slope[:-1]) / 2 * np.diff(grid))])
    mid_src, mid_look = np.interp(50, QS, src_q), np.interp(50, QS, look_q)
    curve += mid_look - np.interp(mid_src, grid, curve)          # the median lands where the look's does
    lo, hi = np.interp(0.5, QS, look_q), np.interp(99.5, QS, look_q)
    return grid, np.clip(curve, min(0, lo), max(100, hi))


def transfer(rgb: np.ndarray, src: dict, look: dict, strength: float = 1.0) -> np.ndarray:
    """Map RGB in [0,1] (any shape, last axis 3) from the source's stats onto the look's."""
    lab = srgb_to_lab(rgb)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    grid, curve = tone_curve(src["L_q"], look["L_q"])
    L2 = np.clip(np.interp(L, grid, curve), 0, 100)
    ws, wl = zone_weights(L), zone_weights(L2)
    st = np.array([src["tint"][z] for z in ZONES]) * TINT_REMOVE
    lt = np.array([look["tint"][z] for z in ZONES])
    sc = np.array([max(1.0, src["chroma"][z]) for z in ZONES])
    lc = np.array([look["chroma"][z] for z in ZONES])
    k = np.clip(wl @ lc / np.maximum(ws @ sc, 1e-6), *CHROMA_K)
    a2 = (A - ws @ st[:, 0]) * k + wl @ lt[:, 0]
    b2 = (B - ws @ st[:, 1]) * k + wl @ lt[:, 1]
    out = lab_to_srgb(np.stack([L2, a2, b2], -1))
    return rgb + (out - rgb) * strength if strength != 1.0 else out


def write_cube(path: Path, src: dict, look: dict, size: int = 33, strength: float = 1.0, title: str = "") -> Path:
    g = np.linspace(0, 1, size)
    b, gg, r = np.meshgrid(g, g, g, indexing="ij")  # R varies fastest in .cube order
    rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
    out = transfer(rgb, src, look, strength)
    lines = [f'TITLE "{title or path.stem}"', f"LUT_3D_SIZE {size}", "DOMAIN_MIN 0 0 0", "DOMAIN_MAX 1 1 1"]
    lines += [f"{x:.6f} {y:.6f} {z:.6f}" for x, y, z in out]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
    return path


def read_cube(path: Path) -> tuple[int, np.ndarray]:
    size, rows = 0, []
    for line in path.read_text().splitlines():
        if line.startswith("LUT_3D_SIZE"):
            size = int(line.split()[1])
        elif line and (line[0].isdigit() or line[0] in "-."):
            rows.append([float(v) for v in line.split()])
    return size, np.asarray(rows)


# ---------------------------------------------------------------- commands
def resolve_source(src: str) -> Path:
    p = Path(src).expanduser()
    if p.exists():
        return p
    meta = paths.REFS / src / "source.json"
    if meta.exists():
        d = json.loads(meta.read_text())
        for k in ("local_path", "path", "src"):
            if d.get(k) and (paths.ROOT / d[k]).exists():
                return paths.ROOT / d[k]
            if d.get(k) and Path(d[k]).exists():
                return Path(d[k])
    raise FileNotFoundError(f"{src}: not a file or a studied reference slug with local media")


def make(src: str, name: str, *, frames: int = 32, describe: bool = False) -> dict:
    path = resolve_source(src)
    fr = sample_frames(path, frames)
    look = measure(fr)
    folder = looks_dir() / paths.slugify(name)
    folder.mkdir(parents=True, exist_ok=True)
    look.update(name=name, source=str(src), summary=describe_look(look))
    (folder / "look.json").write_text(json.dumps(look, indent=1))
    write_cube(folder / "generic.cube", NEUTRAL, look, title=f"pastiche {name} (generic)")
    from .sheets import contact_sheet
    idx = np.linspace(0, len(fr) - 1, min(12, len(fr))).astype(int)
    contact_sheet(fr[idx], [0.0] * len(idx), folder / "reference.jpg", cols=6, thumb_w=160)
    if describe:
        look["description"] = gemini_describe(fr, look, folder)
    return look


def gemini_describe(fr: np.ndarray, look: dict, folder: Path) -> str:
    from . import gemini
    from .clone.pipeline import jpeg
    g = gemini.client()
    idx = np.linspace(0, len(fr) - 1, min(8, len(fr))).astype(int)
    contents = ["You are a senior colourist. These stills come from one reference film. Measured: " + look["summary"] +
                ". Describe the LOOK so an editor can rebuild it: lighting (key, practicals, colour of light), "
                "contrast curve and black/white handling, split toning, saturation strategy, lens/texture (halation, "
                "bloom, grain, softness), aspect ratio, and a Lumetri recipe (Basic, Curves, Color Wheels, Creative). "
                "Trust the measurements over impressions. Markdown, under 300 words."]
    contents += [gemini.image_part(jpeg(fr[i])) for i in idx]
    text = gemini.generate(g, gemini.model("flash", g), contents)
    (folder / "look.md").write_text(f"# Look: {look['name']}\n\n_Measured: {look['summary']}_\n\n{text}\n")
    return text


def load_look(name: str) -> dict:
    p = looks_dir() / paths.slugify(name) / "look.json"
    if not p.exists():
        raise FileNotFoundError(f"no look named {name!r} (pastiche copylook list)")
    return json.loads(p.read_text())


def finishing_filters(look: dict, grain: float | None = None, vignette: bool = True) -> list[str]:
    vf = []
    v = look.get("vignette", 1.0)
    if vignette and v < 0.93:
        vf.append(f"vignette=angle={min(math.pi / 2, max(0.15, (1 - v) * math.pi * 1.1)):.3f}")
    g = look.get("grain", 0) if grain is None else grain
    if g and g > 0.6:
        vf.append(f"noise=alls={min(24, round(g * 3.5))}:allf=t")
    return vf


def apply(look_name: str, clip: str, out: str, *, strength: float = 1.0, generic: bool = False,
          grain: float | None = None, vignette: bool = True) -> dict:
    look = load_look(look_name)
    clip_p = Path(clip).expanduser()
    out_p = Path(out).expanduser()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    before = measure(sample_frames(clip_p, 16))
    src_stats = NEUTRAL if generic else before
    cube = paths.DERIVED / "looks" / f"{paths.slugify(look_name)}__{paths.slugify(clip_p.stem)}.cube"
    write_cube(cube, src_stats, look, strength=strength, title=f"{look_name} for {clip_p.name}")
    vf = [f"lut3d=file='{cube}':interp=tetrahedral"] + finishing_filters(look, grain, vignette)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(clip_p), "-vf", ",".join(vf), "-c:v", "libx264", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", str(out_p)], check=True)
    after = measure(sample_frames(out_p, 16))
    return {"cube": paths.rel(cube), "out": str(out_p), "error_before": error(before, look),
            "error_after": error(after, look), "look": look.get("summary"), "after": describe_look(after)}


def error(m: dict, look: dict) -> dict:
    """How far a measured clip is from the look (0 = identical)."""
    q = np.asarray(m["L_q"]) - np.asarray(look["L_q"])
    tint = np.mean([math.dist(m["tint"][z], look["tint"][z]) for z in ZONES])
    chroma = np.mean([m["chroma"][z] / max(1, look["chroma"][z]) for z in ZONES])
    return {"tone_rmse_L": round(float(np.sqrt((q ** 2).mean())), 2), "tint_delta_ab": round(float(tint), 2),
            "chroma_ratio": round(float(chroma), 2)}


def split_still(clip: str, look_name: str, out: str, at: float | None = None, strength: float = 1.0) -> Path:
    """One frame: left half original, right half with the look (clip-specific LUT)."""
    look = load_look(look_name)
    clip_p = Path(clip).expanduser()
    p = probe(clip_p)
    t = p.duration / 2 if at is None else at
    frame = frames_at(clip_p, [t], width=min(1280, p.width))[0]
    src_stats = measure(sample_frames(clip_p, 16))
    graded = (transfer(frame / 255.0, src_stats, look, strength) * 255).round().astype(np.uint8)
    w = frame.shape[1]
    out_img = frame.copy()
    out_img[:, w // 2:] = graded[:, w // 2:]
    out_img[:, w // 2 - 1:w // 2 + 1] = 255
    from PIL import Image
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out_img).save(out, quality=90)
    return Path(out)


def list_looks() -> list[dict]:
    out = []
    for p in sorted(looks_dir().glob("*/look.json")):
        d = json.loads(p.read_text())
        out.append({"name": d.get("name", p.parent.name), "summary": d.get("summary", ""), "source": d.get("source")})
    return out
