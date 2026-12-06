"""Audio analysis: loudness (EBU R128), onsets, tempo, cut-to-beat alignment, silence/density."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from .media import audio_mono, probe, run_filter_log

SR = 11025
HOP = 256  # ~23 ms
N_FFT = 1024


def loudness(path: str | Path) -> dict | None:
    if not probe(path).has_audio:
        return None
    log = run_filter_log(path, af="ebur128=peak=true")
    summary = log[log.rfind("Summary:"):] if "Summary:" in log else log
    def grab(pat):
        m = re.search(pat, summary)
        return float(m.group(1)) if m else None
    return {
        "integrated_lufs": grab(r"I:\s*(-?[\d.]+) LUFS"),
        "loudness_range_lu": grab(r"LRA:\s*(-?[\d.]+) LU"),
        "true_peak_dbfs": grab(r"Peak:\s*(-?[\d.]+) dBFS"),
    }


def onset_envelope(y: np.ndarray, sr: int = SR, hop: int = HOP) -> np.ndarray:
    """Half-wave-rectified spectral flux, normalised to [0,1]."""
    n_fft = N_FFT
    if len(y) < n_fft:
        return np.zeros(0)
    win = np.hanning(n_fft).astype(np.float32)
    n = 1 + (len(y) - n_fft) // hop
    idx = np.arange(n_fft)[None, :] + hop * np.arange(n)[:, None]
    mag = np.abs(np.fft.rfft(y[idx] * win, axis=1))
    logmag = np.log1p(10 * mag)
    flux = np.maximum(0, np.diff(logmag, axis=0)).sum(1)
    flux = np.concatenate([[0], flux])
    flux -= np.convolve(flux, np.ones(16) / 16, mode="same")  # remove slow trend
    flux = np.maximum(flux, 0)
    return flux / flux.max() if flux.max() > 0 else flux


def pick_peaks(env: np.ndarray, sr: int = SR, hop: int = HOP, min_gap_s: float = 0.1, thresh: float = 0.25) -> np.ndarray:
    """Onset times (s): local maxima above an adaptive threshold."""
    if len(env) < 3:
        return np.zeros(0)
    gap = max(1, int(min_gap_s * sr / hop))
    local = np.convolve(env, np.ones(32) / 32, mode="same")
    cand = np.where((env[1:-1] > env[:-2]) & (env[1:-1] >= env[2:]) & (env[1:-1] > np.maximum(thresh, 1.5 * local[1:-1])))[0] + 1
    peaks: list[int] = []
    # frame i's FFT window is centred n_fft/2 samples after i*hop
    for c in cand:
        if peaks and c - peaks[-1] < gap:
            if env[c] > env[peaks[-1]]:
                peaks[-1] = c
            continue
        peaks.append(int(c))
    return (np.array(peaks) * hop + N_FFT / 2) / sr


def tempo(env: np.ndarray, sr: int = SR, hop: int = HOP, lo: float = 70, hi: float = 180) -> dict:
    """Global tempo by autocorrelation of the onset envelope. Confidence = peak height vs. median."""
    if len(env) < sr / hop * 4:
        return {"bpm": None, "confidence": 0.0}
    e = env - env.mean()
    ac = np.correlate(e, e, mode="full")[len(e) - 1:]
    ac /= ac[0] if ac[0] else 1
    fps = sr / hop
    lags = np.arange(int(fps * 60 / hi), int(fps * 60 / lo) + 1)
    lags = lags[lags < len(ac)]
    if not len(lags):
        return {"bpm": None, "confidence": 0.0}
    best = lags[ac[lags].argmax()]
    conf = float(ac[best] / (np.median(np.abs(ac[lags])) + 1e-6))
    return {"bpm": round(60 * fps / best, 1), "confidence": round(min(conf / 10, 1.0), 3)}


def cut_alignment(cut_times: list[float], onsets: np.ndarray, tol: float = 0.06) -> dict:
    """How many cuts land on an audio onset (music hit / SFX / syllable) within ±tol seconds."""
    if not len(cut_times) or not len(onsets):
        return {"cuts_on_onset_ratio": None, "tolerance_s": tol, "median_offset_ms": None}
    offs = []
    hits = 0
    for t in cut_times:
        j = np.abs(onsets - t).argmin()
        o = onsets[j] - t
        offs.append(o)
        hits += abs(o) <= tol
    # baseline: chance of a random time being within tol of an onset
    dens = len(onsets) / max(onsets.max(), 1e-6)
    chance = min(1.0, dens * 2 * tol)
    return {
        "cuts_on_onset_ratio": round(hits / len(cut_times), 3),
        "chance_ratio": round(chance, 3),
        "tolerance_s": tol,
        "median_offset_ms": round(float(np.median(offs)) * 1000, 1),
    }


def silence_ratio(y: np.ndarray, sr: int = SR, frame: float = 0.05, db: float = -45) -> float:
    n = int(sr * frame)
    if len(y) < n:
        return 1.0
    k = len(y) // n
    rms = np.sqrt((y[: k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
    return round(float((20 * np.log10(rms) < db).mean()), 3)


def analyze(path: str | Path, cut_times: list[float]) -> dict:
    y = audio_mono(path, SR)
    if not len(y):
        return {"has_audio": False}
    env = onset_envelope(y)
    ons = pick_peaks(env)
    return {
        "has_audio": True,
        "loudness": loudness(path),
        "tempo": tempo(env),
        "onsets_per_sec": round(len(ons) / (len(y) / SR), 2),
        "silence_ratio": silence_ratio(y),
        "cut_alignment": cut_alignment(cut_times, ons),
    }
