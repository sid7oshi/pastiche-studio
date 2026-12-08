"""PASS 1: base frames for FLAME COACHES hype (20 s @ 30 fps = 600 frames).

Engine: every output frame = mean of K sub-samples across a 180-degree synthetic shutter.
Each sub-sample evaluates (a) the speed curve -> fractional source time and (b) the camera transform
(zoom / centre / rotation / offset). Fractional source times are filled with DIS optical-flow interpolation,
so speed-ups smear smoothly (no stepped ghosts) and ramps into slow-mo stay fluid. Zoom/whip motion blur
comes for free because the transform is sampled inside the shutter too.

Only source: ~/Downloads/dji_sportsatflame/Coach_seq.mp4 (Gato's rule).
Run with Homebrew python3 (has cv2 + numpy):  python3 pass1_base.py [first_frame last_frame]
"""
import math, os, subprocess, sys
import numpy as np, cv2

SRC = os.path.expanduser("~/Downloads/dji_sportsatflame/Coach_seq.mp4")
OUT = os.path.expanduser("~/Desktop/Claude Video Editor v2.0/media/derived/flame-coaches/base")
FPS_SRC = 30000 / 1001
W, H = 1920, 1080
N = 600
SHUTTER = 0.5  # output frames (180 deg)
os.makedirs(OUT, exist_ok=True)
cv2.setNumThreads(int(os.environ.get("CV_THREADS", "2")))


# ---------------------------------------------------------------- source readers
class Reader:
    """Sequential ffmpeg decode with a small cache, addressed by absolute source frame index."""

    def __init__(self, t0, t1, sw, sh):
        self.sw, self.sh = sw, sh
        self.first = math.ceil(t0 * FPS_SRC - 1e-6)
        self.last = int((t1) * FPS_SRC)
        self.t0, self.t1 = t0, t1
        self.p = None
        self.next = None
        self.cache = {}

    def _open(self):
        vf = f"scale={self.sw}:{self.sh}:flags=lanczos" if self.sw != 3840 else "null"
        self.p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-threads", "2", "-hwaccel", "videotoolbox", "-ss", f"{self.first / FPS_SRC:.6f}", "-i", SRC,
             "-t", f"{(self.last - self.first + 2) / FPS_SRC:.4f}", "-an", "-vf", vf,
             "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=10**8)
        self.next = self.first

    def get(self, k):
        k = int(min(max(k, self.first), self.last))
        if k in self.cache:
            return self.cache[k]
        if self.p is None or k < self.next:
            if self.p: self.p.kill()
            self.cache.clear(); self.first_saved = self.first
            self._open()
            while self.next < k:  # only happens on reopen; skip
                self._read()
        while self.next <= k:
            self._read()
        return self.cache[k]

    def _read(self):
        n = self.sw * self.sh * 3
        buf = self.p.stdout.read(n)
        if len(buf) < n:  # past end: repeat last
            self.cache[self.next] = self.cache[max(self.cache)]
        else:
            self.cache[self.next] = np.frombuffer(buf, np.uint8).reshape(self.sh, self.sw, 3)
        self.next += 1
        if len(self.cache) > 16:
            for key in sorted(self.cache)[:-12]:
                del self.cache[key]


# ---------------------------------------------------------------- curves
def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_in_out(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t


def speed_curve(T0, T1, s0, s1, keys):
    """keys: [(T, relative speed)] piecewise linear; integrated and scaled so s(T0)=s0, s(T1)=s1."""
    Ts = np.linspace(T0, T1, int((T1 - T0) * 40) + 1)
    v = np.interp(Ts, [k[0] for k in keys], [k[1] for k in keys])
    cum = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(Ts))])
    s = s0 + (s1 - s0) * cum / cum[-1]
    return lambda T: float(np.interp(T, Ts, s))


def hold(s):
    return lambda T: s


# ---------------------------------------------------------------- segments
# drone target (where the Head of Sports stands) as a function of source time
TGT = [(0, 0.5, 0.45), (8, 0.5, 0.36), (10, 0.5, 0.40), (12, 0.494, 0.51), (14.6, 0.4921, 0.545)]
def drone_target(s):
    ts = [k[0] for k in TGT]
    return float(np.interp(s, ts, [k[1] for k in TGT])), float(np.interp(s, ts, [k[2] for k in TGT]))


SNARE_C1 = [348, 372, 396, 420]
def punch(T, hits, amp=0.08, dur=7):
    z = 0
    for h in hits:
        if h <= T < h + dur:
            z = max(z, amp * (1 - (T - h) / dur) ** 2)
    return z


def shake(T, hits, amp=10, dur=6):
    dx = dy = 0
    for h in hits:
        if h <= T < h + dur:
            a = amp * (1 - (T - h) / dur) ** 2
            dx += a * math.sin(T * 2.7 + h); dy += a * math.cos(T * 3.3 + h * 0.7)
    return dx, dy


def tA1(T):
    s = sA1(T)
    z = 1.0 + 2.0 * (T / 96) ** 2.4
    tx, ty = drone_target(s)
    w = min(max((z - 1) / 1.2, 0), 1)
    return dict(z=z, cx=lerp(0.5, tx, w), cy=lerp(0.5, ty, w))


def tH1(T):
    return dict(z=3.0 + 0.25 * ease_out((T - 96) / 48), cx=0.4921, cy=0.545)


def tA2(T):
    u = ease_out((T - 144) / 8)
    return dict(z=lerp(1.2, 1.25, (T - 144) / 72) + 0.35 * (1 - u), cx=lerp(0.48, 0.47, (T - 144) / 72),
                cy=lerp(0.55, 0.60, (T - 144) / 72), rot=-40 * (1 - u))


def tH2(T):
    u = ease_in_out((T - 216) / 6)
    return dict(z=lerp(1.25, 2.4, u) + 0.1 * (T - 216) / 24, cx=lerp(0.47, 0.459, u), cy=0.60)


def tB(T):
    dx, dy = shake(T, [252, 276, 300, 324])
    return dict(z=1.03, cx=0.5, cy=0.5, dx=dx, dy=dy)


def tC1(T):
    u = ease_out((T - 336) / 6)
    return dict(z=1.03 + punch(T, SNARE_C1), cx=0.5, cy=0.5, dx=-1100 * (1 - u))


def tC2(T):
    return dict(z=lerp(1.03, 1.10, (T - 432) / 96), cx=0.5, cy=0.5)


def tC3(T):
    u = ease_out((T - 528) / 6)
    return dict(z=1.03 + punch(T, [540, 564]), cx=0.5, cy=0.5, dx=-1100 * (1 - u))


def tH3(T):
    return dict(z=1.03 + 0.06 * ease_out((T - 576) / 24), cx=0.5, cy=0.5)


sA1 = speed_curve(0, 96, 2.0, 14.6, [(0, 3), (40, 4), (80, 6), (96, 8)])
sA2 = speed_curve(144, 216, 14.62, 46.4, [(144, 6), (156, 16), (196, 16), (210, 4), (216, 1.0)])
sB = speed_curve(240, 336, 48.25, 54.2, [(240, 1), (336, 1)])
sC1 = speed_curve(336, 432, 69.40, 76.35, [(336, 1), (432, 1)])
sC2a = speed_curve(432, 480, 76.35, 78.2, [(432, 1.3), (470, 1.0), (480, 0.35)])
sC2c = speed_curve(498, 528, 78.2, 79.3, [(498, 0.4), (510, 1.3), (528, 1.4)])
sC3 = speed_curve(528, 576, 83.0, 86.2, [(528, 1), (576, 1)])

# (T0, T1, reader, s(T), transform(T), flow, posterize_group_start or None)
SEGS = [
    (0, 96, "A", sA1, tA1, True, None),
    (96, 144, "A", hold(14.6), tH1, False, None),
    (144, 216, "A", sA2, tA2, True, None),
    (216, 240, "A", hold(46.4), tH2, False, None),
    (240, 336, "B", sB, tB, True, None),
    (336, 432, "C", sC1, tC1, True, 342),
    (432, 480, "C", sC2a, tC2, True, 342),
    (480, 498, "C", hold(78.2), tC2, False, 342),
    (498, 528, "C", sC2c, tC2, True, 342),
    (528, 576, "C", sC3, tC3, True, 534),
    (576, 600, "C", hold(86.2), tH3, False, 534),
]
READERS = {"A": Reader(0.0, 47.0, 3840, 2160), "B": Reader(48.2, 54.6, 1920, 1080), "C": Reader(69.35, 87.6, 1920, 1080)}


def seg_of(T):
    for sg in SEGS:
        if sg[0] <= T < sg[1]:
            return sg
    return SEGS[-1]


# ---------------------------------------------------------------- sampling
def affine(tf, sw, sh):
    z = tf.get("z", 1.0) * (W / sw)
    cxp, cyp = tf.get("cx", 0.5) * sw, tf.get("cy", 0.5) * sh
    if abs(tf.get("rot", 0)) < 0.01:  # keep the crop inside the frame
        hw, hh = W / (2 * z), H / (2 * z)
        cxp = min(max(cxp, hw), sw - hw); cyp = min(max(cyp, hh), sh - hh)
    M = cv2.getRotationMatrix2D((cxp, cyp), tf.get("rot", 0.0), z)
    M[0, 2] += W / 2 - cxp + tf.get("dx", 0.0)
    M[1, 2] += H / 2 - cyp + tf.get("dy", 0.0)
    return M


DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
_flow_cache = {}


def flows(o0, o1, key):
    if key in _flow_cache:
        return _flow_cache[key]
    g0 = cv2.cvtColor(cv2.resize(o0, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    g1 = cv2.cvtColor(cv2.resize(o1, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    f01 = cv2.resize(DIS.calc(g0, g1, None), (W, H)) * 2
    f10 = cv2.resize(DIS.calc(g1, g0, None), (W, H)) * 2
    if len(_flow_cache) > 8: _flow_cache.clear()
    _flow_cache[key] = (f01, f10)
    return f01, f10


def flow_interp(o0, o1, t, key):
    f01, f10 = flows(o0, o1, key)
    ft0 = -(1 - t) * t * f01 + t * t * f10
    ft1 = (1 - t) ** 2 * f01 - t * (1 - t) * f10
    w0 = cv2.remap(o0, GX + ft0[..., 0], GY + ft0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w1 = cv2.remap(o1, GX + ft1[..., 0], GY + ft1[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return w0.astype(np.float32) * (1 - t) + w1.astype(np.float32) * t


def sample(rd, s, tf, use_flow):
    r = READERS[rd]
    x = s * FPS_SRC
    i0 = math.floor(x + 1e-6); a = x - i0
    M = affine(tf, r.sw, r.sh)
    wa = lambda f: cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    o0 = wa(r.get(i0))
    if a < 0.04:
        return o0.astype(np.float32)
    o1 = wa(r.get(i0 + 1))
    if a > 0.96:
        return o1.astype(np.float32)
    if use_flow:
        return flow_interp(o0, o1, a, (rd, i0, M.round(4).tobytes()))
    return o0.astype(np.float32) * (1 - a) + o1.astype(np.float32) * a


def corners_disp(tf_a, tf_b, rd):
    r = READERS[rd]
    Ma, Mb = affine(tf_a, r.sw, r.sh), affine(tf_b, r.sw, r.sh)
    pts = np.array([[0, 0, 1], [r.sw, 0, 1], [0, r.sh, 1], [r.sw, r.sh, 1]], np.float64).T
    return float(np.abs(Ma @ pts - Mb @ pts).max())


def render_raw(T):
    T0, T1, rd, sfun, tfun, use_flow, _ = seg_of(T)
    lo, hi = max(T - SHUTTER / 2, T0), min(T + SHUTTER / 2, T1 - 1e-3)
    span_src = abs(sfun(hi) - sfun(lo)) * FPS_SRC
    disp = corners_disp(tfun(lo), tfun(hi), rd)
    if use_flow:
        K = math.ceil(max(span_src * 3, disp / 4, 1))
    else:
        K = math.ceil(max(span_src + 1, disp / 4, 1))
    K = min(K, 36)
    acc = np.zeros((H, W, 3), np.float32)
    for k in range(K):
        t = lo + (hi - lo) * (k + 0.5) / K if K > 1 else T
        acc += sample(rd, sfun(t), tfun(t), use_flow)
    return acc / K, K


_post_cache = {}
def render(T):
    sg = seg_of(T)
    pg = sg[6]
    if pg is not None and T >= pg:  # posterize time: 15 dps on 30 (hold 2 frames) + ghost lag of previous step
        Tq = pg + ((T - pg) // 2) * 2
        if Tq not in _post_cache:
            _post_cache[Tq] = render_raw(Tq)
        cur, K = _post_cache[Tq]
        prev = _post_cache.get(Tq - 2)
        if prev is not None and seg_of(Tq - 2)[2] == sg[2]:
            out = cur * (0.88 if T >= 528 else 0.78) + prev[0] * (0.12 if T >= 528 else 0.22)
        else:
            out = cur
        for k in list(_post_cache):
            if k < Tq - 4: del _post_cache[k]
        return out, K
    return render_raw(T)


if __name__ == "__main__":
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    b = int(sys.argv[2]) if len(sys.argv) > 2 else N
    import time
    t0 = time.time()
    for T in range(max(a - 4, 342), a) if a > 342 else []:  # prime the posterize ghost cache
        render(T)
    for T in range(a, b):
        if os.path.exists(f"{OUT}/{T:04d}.png") and os.environ.get("RESUME"):
            continue
        img, K = render(T)
        cv2.imwrite(f"{OUT}/{T:04d}.png", np.clip(img + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        if T % 12 == 0:
            print(f"T={T} K={K} {time.time() - t0:.0f}s", flush=True)
    print("done", time.time() - t0)
