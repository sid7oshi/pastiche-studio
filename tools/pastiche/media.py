"""Thin ffmpeg/ffprobe layer. All decoding goes through here so the rest is pure numpy and testable."""
from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"


@dataclass
class Probe:
    path: str
    duration: float
    width: int
    height: int
    fps: float
    fps_exact: str
    vcodec: str
    has_audio: bool
    acodec: str | None
    sample_rate: int | None

    @property
    def aspect(self) -> str:
        r = Fraction(self.width, self.height).limit_denominator(32)
        return f"{r.numerator}:{r.denominator}"

    @property
    def orientation(self) -> str:
        return "vertical" if self.height > self.width else "square" if self.height == self.width else "horizontal"


def probe(path: str | Path) -> Probe:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if v is None:
        raise ValueError(f"no video stream in {path}")
    rate = v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1"
    if rate in ("0/0", "0/1"):
        rate = v.get("r_frame_rate", "30/1")
    fr = Fraction(rate)
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", rot) or 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    dur = float(d["format"].get("duration") or v.get("duration") or 0)
    return Probe(str(path), dur, w, h, float(fr), f"{fr.numerator}/{fr.denominator}", v["codec_name"],
                 a is not None, a["codec_name"] if a else None, int(a["sample_rate"]) if a else None)


def frames_at(path: str | Path, times: list[float], width: int = 160) -> np.ndarray:
    """Decode one RGB frame at each timestamp, scaled to `width` (height keeps aspect, even). Returns (N,H,W,3) uint8."""
    p = probe(path)
    height = max(2, int(round(p.height * width / p.width / 2)) * 2)
    frames = []
    for t in times:
        t = min(max(0.0, t), max(0.0, p.duration - 0.05))
        raw = subprocess.run(
            [FFMPEG, "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
             "-vf", f"scale={width}:{height}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True, check=True,
        ).stdout
        if len(raw) < width * height * 3:  # past the last decodable frame: reuse previous
            frames.append(frames[-1] if frames else np.zeros((height, width, 3), np.uint8))
            continue
        frames.append(np.frombuffer(raw[: width * height * 3], np.uint8).reshape(height, width, 3))
    return np.stack(frames) if frames else np.zeros((0, height, width, 3), np.uint8)


def frames_stream(path: str | Path, fps: float = 4.0, width: int = 96) -> tuple[np.ndarray, float]:
    """Decode the whole video at a low fixed fps (for motion energy). Returns (frames, fps)."""
    p = probe(path)
    height = max(2, int(round(p.height * width / p.width / 2)) * 2)
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale={width}:{height}:flags=area",
         "-f", "rawvideo", "-pix_fmt", "gray", "-"],
        capture_output=True, check=True,
    ).stdout
    n = len(raw) // (width * height)
    return np.frombuffer(raw[: n * width * height], np.uint8).reshape(n, height, width), fps


def audio_mono(path: str | Path, sr: int = 11025) -> np.ndarray:
    """Decode audio to mono float32 at `sr`. Empty array when there is no audio."""
    if not probe(path).has_audio:
        return np.zeros(0, np.float32)
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.float32).copy()


def run_filter_log(path: str | Path, vf: str | None = None, af: str | None = None) -> str:
    """Run ffmpeg with a filter to a null sink and return stderr (where scdet/ebur128 report)."""
    cmd = [FFMPEG, "-hide_banner", "-nostats", "-i", str(path)]
    if vf:
        cmd += ["-an", "-vf", vf]
    if af:
        cmd += ["-vn", "-af", af]
    cmd += ["-f", "null", "-"]
    return subprocess.run(cmd, capture_output=True, text=True).stderr
