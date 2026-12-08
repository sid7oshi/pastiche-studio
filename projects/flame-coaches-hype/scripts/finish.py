"""PASS 3: finish. Grade, holds, flashes, fast-motion background (textured), COLD CROWN aura, grain, vignette.
Reads media/derived/flame-coaches/base/####.png (+ mattes), writes final/####.png.
usage: python3 finish.py [a b]"""
import glob, math, os, sys
import numpy as np, cv2

D = os.path.expanduser("~/Desktop/Claude Video Editor v2.0/media/derived/flame-coaches")
BASE, OUT = f"{D}/base", f"{D}/final"
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
cv2.setNumThreads(4)


def hexc(h):  # -> BGR float 0..1
    h = h.lstrip("#"); return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32) / 255


def load(T):
    return cv2.imread(f"{BASE}/{T:04d}.png").astype(np.float32) / 255


def luma(x): return x[..., 0] * 0.114 + x[..., 1] * 0.587 + x[..., 2] * 0.299
def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def screen(a, b): return 1 - (1 - a) * (1 - b)


# ---------------------------------------------------------------- grade: "steel night"
R2 = ((GX / W - 0.5) ** 2 + (GY / H - 0.5) ** 2) / 0.5
VIG = (1 - 0.38 * R2 ** 1.1)[..., None]
NAVY = np.array([0.030, 0.006, -0.010], np.float32)


def curve(y):
    y = 0.5 + (y - 0.5) * 1.12
    y = np.clip((y - 0.025) / 0.975, 0, 1)
    return np.where(y > 0.84, 0.84 + (y - 0.84) * 0.55, y)


def grade(img, preset):
    if preset == "drone":
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        g = np.clip(1 - np.abs(h - 58) / 40, 0, 1)          # grass measured at H=50 (yellow-green)
        hsv[..., 0] = h + 70 * g                              # -> teal
        hsv[..., 1] = s * (1 - 0.62 * g) * 0.88
        hsv[..., 2] = v * (1 - 0.3 * g)
        img = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        img = img ** 1.12
    else:
        l = luma(img)[..., None]
        img = l + (img - l) * 0.9
    img = curve(img)
    l = luma(img)[..., None]
    img = img + (1 - l) ** 2.5 * NAVY
    return np.clip(img * VIG, 0, 1)


def gradient_map(l, dark, light):
    return dark + (light - dark) * l[..., None]


# ---------------------------------------------------------------- texture (fast-motion background)
ANG = math.radians(30); CELL = 8.0
U = GX * math.cos(ANG) + GY * math.sin(ANG); V = -GX * math.sin(ANG) + GY * math.cos(ANG)
DIST = np.sqrt(((U % CELL) - CELL / 2) ** 2 + ((V % CELL) - CELL / 2) ** 2)
SCAN = np.where((np.arange(H) % 3) == 0, 0.62, 1.0).astype(np.float32)[:, None, None]


def halftone(l):
    lb = cv2.GaussianBlur(l, (0, 0), 3)
    r = CELL * 0.5 * 1.3 * np.sqrt(np.clip(lb, 0, 1))
    return np.clip(r - DIST + 0.5, 0, 1)


WASH = {"ultra": (hexc("#050A2A"), hexc("#6E9BFF")), "teal": (hexc("#021A1E"), hexc("#59E3E0")),
        "mono": (hexc("#060606"), hexc("#BDBDBD")), "red": (hexc("#1A0000"), hexc("#FF3B2F"))}
POOLS = [(0, 96), (144, 72), (342, 90), (528, 48)]
B_SNARES = [252, 276, 300, 324]


def plate(T):
    k = T - 240
    p0, plen = POOLS[(k // 8) % len(POOLS)]
    src = load(p0 + (k * 3 + 17 * (k // 6)) % plen)
    l = luma(src)
    l = np.clip((l - 0.06) / 0.55, 0, 1) ** 0.8
    snare = any(s <= T < s + 2 for s in B_SNARES)
    snare = False
    wash = ["ultra", "mono"][(k // 4) % 2]
    ht = halftone(l)
    lt = 0.75 * l + 0.25 * ht * np.clip(l * 1.6, 0, 1)       # halftone over a faint continuous tone
    col = gradient_map(lt, *WASH[wash])
    rng = np.random.default_rng(T)
    col = col * (0.85 + 0.15 * SCAN) + rng.normal(0, 0.025, (H, W, 1)).astype(np.float32)
    return np.clip(col, 0, 1) * 0.6


def fast_bg(T, img, raw):
    m = cv2.imread(f"{D}/b_all/{T:04d}.png", 0).astype(np.float32) / 255
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 1.5)
    l = cv2.GaussianBlur(luma(raw), (0, 0), 2)
    dark = np.clip((0.17 - l) / 0.10, 0, 1)
    bg = (dark * (1 - m))[..., None]
    return img * (1 - bg) + plate(T) * bg


# ---------------------------------------------------------------- COLD CROWN aura
RIM_C, IN_C, OUT_C, HAZE_C = hexc("#E6F4FF"), hexc("#7FB2FF"), hexc("#2B5BFF"), hexc("#1A2A6B")
rng0 = np.random.default_rng(3)
def _fbm(h, w):
    acc = np.zeros((h, w), np.float32)
    for o, a in ((8, 1.0), (16, 0.5), (32, 0.25), (64, 0.12)):
        acc += a * cv2.resize(rng0.standard_normal((max(2, h * o // 1080), max(2, w * o // 1080))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return acc / 1.9
NOISE_X, NOISE_Y = _fbm(H * 3, W), _fbm(H * 3, W)
AURA_HITS = [432, 456, 468, 480, 492]
_prev_c = [None]


def _candidates(T):
    raw = load(T); L = luma(raw); S = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV)[..., 1]; out = []
    for f in sorted(glob.glob(f"{D}/aura_inst/{T:04d}_i*.png")):
        m = cv2.imread(f, 0); sel = m > 128
        if sel.mean() < 0.015: continue
        ys, xs = np.nonzero(sel); torso = sel & (GY > ys.mean())
        if torso.sum() < 500: continue
        l, sat = float(np.median(L[torso])), float(np.median(S[torso]))
        if l < 0.23 and sat > 0.5:   # navy suit: grey polos measure luma 0.29-0.37, S ~0.4
            out.append((l, f, xs.mean()))
    return out


def track_suit():
    """one pass over the aura frames: navy-suit candidates + continuity (<300 px jump), else hold last matte."""
    import json
    path = f"{D}/suit_track.json"
    if os.path.exists(path): return json.load(open(path))
    pick, prev = {}, None
    for T in range(432, 528):
        c = _candidates(T)
        if prev is not None: c = [x for x in c if abs(x[2] - prev[1]) < 300]
        if c:
            best = min(c); prev = (best[1], best[2])
        pick[str(T)] = prev[0] if prev else None
    json.dump(pick, open(path, "w"), indent=0)
    return pick


_TRACK = {}
def suit_matte(T, raw):
    if not _TRACK: _TRACK.update(track_suit())
    f = _TRACK.get(str(T))
    return None if f is None else cv2.imread(f, 0).astype(np.float32) / 255


def aura(T, img, raw):
    env = ease_out((T - 436) / 22) * (1 - ease_out((T - 512) / 12))
    if env <= 0.001: return img
    m = suit_matte(T, raw)
    if m is None: return img
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    breath = 1 + sum(0.15 * math.exp(-(T - h) / 4) for h in AURA_HITS if T >= h)
    l = luma(img)[..., None]
    world = (img + (l - img) * 0.5 * env) * (1 - 0.15 * env)
    img = img * m[..., None] + world * (1 - m[..., None])
    Tn = 342 + ((T - 342) // 2) * 2                 # noise rides the posterize steps
    off = int((Tn - 432) / 30 * 0.5 * H) % (H * 2)
    nx, ny = NOISE_X[off:off + H], NOISE_Y[off:off + H]
    dil = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    rim = cv2.GaussianBlur(np.clip(dil - m, 0, 1), (0, 0), 1.5)
    m_up = np.roll(m, -18, 0)
    c1, c2 = cv2.GaussianBlur(m_up, (0, 0), 14), cv2.GaussianBlur(m_up, (0, 0), 40)
    cor = np.clip(c1 * 1.25 + c2 * 0.9 - m * 1.6, 0, 1)
    cor = cv2.remap(cor, GX + nx * 10, GY + np.abs(ny) * 34, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    cor *= np.clip(0.55 + 0.6 * nx, 0.15, 1.3) * (1 - m)      # glow lives OUTSIDE him
    col = OUT_C + (IN_C - OUT_C) * np.clip(c1 * 1.6, 0, 1)[..., None]
    haze = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4)), (0, 0), 28)
    haze = cv2.resize(haze, (W, H))[..., None]
    img = screen(img, HAZE_C * (haze * (1 - 0.8 * m[..., None])) * 0.3 * env)
    img = screen(img, col * (cor * 0.45 * env * breath)[..., None])
    img = screen(img, RIM_C * (rim * 0.6 * env * breath)[..., None])
    return np.clip(img, 0, 1)


# ---------------------------------------------------------------- holds, flashes, grain
FLASH = {96: 0.55, 97: 0.2, 144: 0.25, 240: 0.4, 241: 0.12, 480: 0.3, 481: 0.1, 576: 0.45, 577: 0.15}
ULTRA_FLASH = {216: 0.5, 217: 0.25}


def hold1(T, raw):
    l = luma(raw)
    l = np.clip((l - 0.05) / 0.75, 0, 1) ** 1.2
    k = ease_out((T - 96) / 10)                       # eases in over 10 frames, no snap
    r = np.sqrt((GX - W / 2) ** 2 + (GY - H * 0.5) ** 2) / (H * 0.5)
    spot = 1 / (1 + (r / 1.05) ** 4)                  # very soft falloff, no visible edge
    l = l * (1 - 0.55 * k * (1 - spot))
    return np.repeat(l[..., None], 3, 2) * VIG


def finish(T):
    if T >= 594:
        return np.zeros((H, W, 3), np.float32)
    raw = load(T)
    if 96 <= T < 144:
        img = hold1(T, raw)
        gs = 0.022
    else:
        img = grade(raw, "drone" if T < 240 else "night")
        gs = 0.018
        if 240 <= T < 336: img = fast_bg(T, img, raw)
        if 432 <= T < 528: img = aura(T, img, raw)
    if T in ULTRA_FLASH:
        img = img * (1 - ULTRA_FLASH[T]) + gradient_map(luma(img), hexc("#06103A"), hexc("#7FA6FF")) * ULTRA_FLASH[T]
    if T in FLASH:
        img = img + (1 - img) * FLASH[T]
    rng = np.random.default_rng(1000 + T)
    g = cv2.GaussianBlur(rng.normal(0, gs, (H, W)).astype(np.float32), (0, 0), 0.7)
    return np.clip(img + g[..., None], 0, 1)


if __name__ == "__main__":
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    b = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    for T in range(a, b):
        cv2.imwrite(f"{OUT}/{T:04d}.png", (finish(T) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        if T % 24 == 0: print(T, flush=True)
