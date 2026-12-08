"""Original score for FLAME COACHES hype: 150 BPM D-minor drill/trap, synthesized in numpy (no licence risk),
plus a few client-safe Mixkit hits. Beat = 0.4 s = 12 frames @ 30 fps; bar = 1.6 s = 48 frames.
Writes media/derived/flame-coaches/score_raw.wav (48 kHz stereo). Loudness is normalised afterwards with ffmpeg."""
import os, subprocess
import numpy as np

SR = 48000
DUR = 21.0
N = int(SR * DUR)
R = os.path.expanduser("~/Desktop/Claude Video Editor v2.0")
MIX = f"{R}/media/sfx/mixkit"
OUT = f"{R}/media/derived/flame-coaches/score_raw.wav"
rng = np.random.default_rng(7)
L = np.zeros(N); Rt = np.zeros(N)      # dry bus (stereo)
REV = np.zeros(N)                      # reverb send (mono)
BEAT = 0.4


def t_(d): return np.arange(int(d * SR)) / SR


def put(sig, at, gain=1.0, pan=0.0, rev=0.0):
    i = int(at * SR)
    if i >= N: return
    if sig.ndim == 1:
        sig = sig[: N - i]
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        L[i:i + len(sig)] += sig * gain * l * 1.414; Rt[i:i + len(sig)] += sig * gain * r * 1.414
        REV[i:i + len(sig)] += sig * gain * rev
    else:
        sig = sig[: N - i]
        L[i:i + len(sig)] += sig[:, 0] * gain; Rt[i:i + len(sig)] += sig[:, 1] * gain
        REV[i:i + len(sig)] += sig.mean(1) * gain * rev


def band(x, lo=0, hi=SR / 2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.ones_like(f)
    if lo > 0: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi < SR / 2: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))


def sweep(x, lo_curve, hi_curve, win=2048):
    """time-varying band-pass by overlap-add of FFT-filtered windows."""
    out = np.zeros(len(x) + win); w = np.hanning(win); hop = win // 4
    f = np.fft.rfftfreq(win, 1 / SR)
    for i in range(0, len(x) - 1, hop):
        seg = np.zeros(win); s = x[i:i + win]; seg[:len(s)] = s
        u = i / len(x); lo, hi = lo_curve(u), hi_curve(u)
        m = (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
        out[i:i + win] += np.fft.irfft(np.fft.rfft(seg * w) * m, win) * 0.5
    return out[:len(x)]


def mixkit(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{MIX}/{name}", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


# ------------------------------------------------------------------ instruments
def kick(g=1.0):
    t = t_(0.45); f = 45 + 110 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t / 0.22) + 0.6 * np.exp(-t / 0.004) * rng.standard_normal(len(t)) * 0.3
    return np.tanh(2.2 * s) * g


def b808(f0, dur, glide_to=None, g=1.0):
    t = t_(dur + 0.08); f = np.full(len(t), f0)
    if glide_to:
        k = t > dur * 0.55
        f[k] = f0 * (glide_to / f0) ** np.clip((t[k] - dur * 0.55) / 0.09, 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(t / 0.003, 1) * np.where(t < dur, np.exp(-t / (dur * 1.6)), np.exp(-dur / (dur * 1.6)) * np.exp(-(t - dur) / 0.02))
    return np.tanh(2.6 * np.sin(ph) * env) * 0.8 * g


def clap(g=1.0):
    t = t_(0.35); n = rng.standard_normal(len(t)); e = np.zeros(len(t))
    for d in (0, 0.009, 0.019): e += (t >= d) * np.exp(-np.maximum(t - d, 0) / 0.006)
    e += (t >= 0.028) * np.exp(-np.maximum(t - 0.028, 0) / 0.11)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.5
    return (band(n * e, 900, 5200) * 1.6 + body) * g


def hat(open_=False, g=1.0):
    t = t_(0.25 if open_ else 0.06)
    return band(rng.standard_normal(len(t)), 7000) * np.exp(-t / (0.09 if open_ else 0.014)) * g


def tick(g=1.0):
    t = t_(0.03)
    return (np.sin(2 * np.pi * 2600 * t) * 0.6 + band(rng.standard_normal(len(t)), 5000) * 0.6) * np.exp(-t / 0.006) * g


def crash(g=1.0, dur=1.8):
    t = t_(dur)
    return band(rng.standard_normal(len(t)), 4200) * np.exp(-t / 0.55) * g


def boom(g=1.0, tail=0.45):
    t = t_(2.2); f = 26 + 38 * np.exp(-t / 0.3)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tail)
    s += band(rng.standard_normal(len(t)), 0, 400) * np.exp(-t / 0.25) * 0.6
    return np.tanh(2.0 * s) * g


def heartbeat(g=1.0):
    t = t_(0.5); s = np.zeros(len(t))
    for d, a in ((0, 1.0), (0.14, 0.7)):
        tt = np.maximum(t - d, 0); s += (t >= d) * np.sin(2 * np.pi * 52 * tt) * np.exp(-tt / 0.07) * a
    return np.tanh(1.8 * s) * g


def whoosh(dur=0.35, peak=0.7, g=1.0):
    t = t_(dur); n = rng.standard_normal(len(t))
    env = np.where(t / dur < peak, (t / dur / peak) ** 2, np.exp(-(t / dur - peak) * 9))
    return sweep(n * env, lambda u: 250 + 1500 * u, lambda u: 1200 + 9000 * min(u / peak, 1)) * g


def riser(dur, g=1.0):
    t = t_(dur); u = t / dur; n = rng.standard_normal(len(t))
    s = sweep(n * u ** 2.2, lambda x: 150 + 2500 * x ** 2, lambda x: 900 + 12000 * x ** 1.5)
    s += np.sin(2 * np.pi * np.cumsum(90 + 700 * u ** 2) / SR) * u ** 3 * 0.25
    return s * g


def rev_cymbal(dur, g=1.0):
    c = crash(1.0, dur)[::-1]
    return c * g


def saw(f, t):
    return 2 * ((f * t) % 1) - 1


def stab(g=1.0, dur=0.32):
    t = t_(dur + 0.25); s = np.zeros(len(t))
    for f in (73.42, 146.83, 174.61, 220.0, 293.66):  # D2 D3 F3 A3 D4
        for c in (-0.006, 0.006): s += saw(f * (1 + c), t)
    env = np.minimum(t / 0.004, 1) * np.exp(-t / (dur * 0.6))
    return band(s * env, 60, 1900) * 0.18 * g


def pad(dur, g=1.0):
    t = t_(dur); s = np.zeros(len(t))
    for f, a in ((73.42, 1), (110.0, 0.7), (146.83, 0.6), (174.61, 0.45), (220.0, 0.3)):
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.1 * t + f)
        s += a * np.sin(2 * np.pi * np.cumsum(f * vib) / SR) + 0.15 * a * saw(f * 1.003, t)
    env = np.minimum(t / 0.6, 1) * np.minimum((dur - t) / 0.3, 1)
    return band(s * env, 50, 1400) * 0.22 * g


def air(dur, g=1.0):
    t = t_(dur); env = np.sin(np.pi * t / dur) ** 2
    return band(rng.standard_normal(len(t)), 5500, 11000) * env * g


# ------------------------------------------------------------------ arrangement
D1, F1, A1, C1 = 36.71, 43.65, 55.0, 32.70

# INTRO 0 – 3.2: sub drone, accelerating ticks, riser
t = t_(3.2); drone = (np.sin(2 * np.pi * D1 * t) + 0.5 * np.sin(2 * np.pi * A1 * t)) * (t / 3.2) ** 1.5
put(np.tanh(1.5 * drone) * 0.22, 0.0)
put(kick(0.45), 0.0)
times = list(np.arange(0, 1.6, 0.4)) + list(np.arange(1.6, 2.4, 0.2)) + list(np.arange(2.4, 2.8, 0.1)) + list(np.arange(2.8, 3.2, 0.05))
for x in times:
    put(tick(0.12 + 0.4 * x / 3.2), x, pan=0.25 * np.sin(x * 9))
put(riser(2.8, 0.35), 0.4, rev=0.15)
put(whoosh(0.5, 0.92, 0.6), 2.74)          # hyperzoom punch
# 3.2 HOLD: boom, flash, silence + heartbeat
put(boom(1.0), 3.2, rev=0.3)
put(crash(0.25, 0.9), 3.2, rev=0.1)
put(mixkit("cinematic-deep-boom.wav") * np.exp(-t_(len(mixkit('cinematic-deep-boom.wav')) / SR) / 0.5)[:, None], 3.2, 0.45)
put(mixkit("tech-camera-flash.wav"), 3.2, 0.5)
put(heartbeat(0.9), 3.75)
put(rev_cymbal(0.5, 0.5), 4.3)
put(mixkit("cc0-whoosh-reverse.wav") if os.path.exists(f"{MIX}/cc0-whoosh-reverse.wav") else whoosh(0.4), 4.8 - 0.55, 0.5)


def drop_bar(b0, rolls=False, stab_on=True, busy=False):
    s = lambda k: b0 + k * 0.1
    for k, f, d, gl in ((0, D1, 0.28, None), (3, D1, 0.2, None), (6, F1, 0.3, D1), (10, D1, 0.15, None), (11, A1, 0.25, F1), (14, C1, 0.2, None)):
        put(b808(f, d, gl, 0.6), s(k))
    for k in (0, 6, 10): put(kick(0.9), s(k))
    for k in (4, 12): put(clap(0.85), s(k), rev=0.25)
    for k in range(0, 16, 1 if busy else 2):
        put(hat(g=0.32 if k % 2 == 0 else 0.2), s(k), pan=0.3 if k % 4 else -0.3)
    if rolls:
        for j in range(6): put(hat(g=0.22), s(14) + j * 0.1 / 3, pan=-0.2)
    put(hat(True, 0.18), s(7), pan=0.4)
    if stab_on:
        put(stab(0.9), s(0), rev=0.35)
        if rolls: put(stab(0.6, 0.18), s(7), rev=0.35)


# DROP 4.8 – 14.4 (6 bars)
put(whoosh(0.3, 0.3, 0.9), 4.75)            # rotational whip-in
put(crash(0.4), 4.8, rev=0.2)
for i, b0 in enumerate(np.arange(4.8, 14.39, 1.6)):
    drop_bar(b0, rolls=(i % 2 == 1))
# 7.2: hold #2 snap-zoom + ultramarine flash
put(whoosh(0.22, 0.85, 0.7), 7.0)
put(mixkit("impact-1.wav"), 7.2, 0.55)
put(mixkit("tech-camera-flash.wav"), 7.2, 0.45)
# 8.0: fast-motion background hits
put(mixkit("cinematic-cine-hit.wav"), 8.0, 0.6)
put(crash(0.45), 8.0, rev=0.2)
for x in np.arange(8.0, 11.2, 0.2):          # glitch texture under the strobing plates
    put(band(rng.standard_normal(int(0.02 * SR)), 2500, 9000) * 0.12, x + 0.1, pan=rng.uniform(-0.6, 0.6))
# 11.2: horizontal streak whip into the posterized track
put(whoosh(0.32, 0.75, 1.0), 11.2 - 0.24)
put(crash(0.3), 11.2)

# AURA 14.4 – 17.6: thin to 808 + pad + air, freeze hit at 16.0
put(kick(1.0), 14.4); put(b808(D1, 1.3, g=0.65), 14.4); put(crash(0.35), 14.4, rev=0.3)
put(pad(3.3, 1.0), 14.35, rev=0.4)
put(air(3.1, 0.12), 14.45, pan=0.0, rev=0.5)
put(clap(0.6), 15.2, rev=0.5)
put(b808(F1, 0.35, D1, 0.6), 15.6)
put(boom(0.6), 16.0, rev=0.3)
put(mixkit("tech-camera-flash.wav"), 16.0, 0.4)
put(heartbeat(0.7), 16.45)
put(b808(D1, 0.9, g=0.6), 16.4)
put(riser(0.5, 0.6), 17.1)
# 17.6 – 19.2: last bar, busy hats
put(whoosh(0.32, 0.75, 1.0), 17.6 - 0.24)
drop_bar(17.6, rolls=True, busy=True)
# 19.2: final
put(boom(1.0, tail=0.9), 19.2, rev=0.4)
put(crash(0.5, 2.0), 19.2, rev=0.3)
put(mixkit("cinematic-deep-boom.wav"), 19.2, 0.6)
put(mixkit("tech-camera-flash.wav"), 19.2, 0.5)

# ------------------------------------------------------------------ reverb + master
ir_t = t_(1.4); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.32); ir = band(ir, 300, 7000); ir /= np.abs(ir).sum() / 6
wet = np.fft.irfft(np.fft.rfft(REV, N + len(ir)) * np.fft.rfft(ir, N + len(ir)))[:N]
wetR = np.roll(wet, int(0.011 * SR))
L += wet * 0.5; Rt += wetR * 0.5
st = np.stack([L, Rt], 1)
st /= np.abs(st).max() / 0.89
fade = np.ones(N); e = int(20.0 * SR); fade[e:] = 0; fade[int(19.85 * SR):e] = np.linspace(1, 0, e - int(19.85 * SR))
st *= fade[:, None]
pcm = (st[: int(20.0 * SR)] * 32767).astype(np.int16)
import wave
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("wrote", OUT)
