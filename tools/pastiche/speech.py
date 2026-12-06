"""Speech: word-timed transcript (mlx-whisper on Apple silicon), VO density, words-per-minute."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from .media import FFMPEG, probe

MODEL = os.environ.get("PASTICHE_WHISPER_MODEL", "mlx-community/whisper-large-v3-turbo")


def transcribe(path: str | Path, out_json: Path, language: str | None = None) -> dict:
    """Write [{word,start,end}] + segments to out_json (gitignored media/derived). Returns the stats dict."""
    import mlx_whisper  # lazy: heavy import

    out_json.parent.mkdir(parents=True, exist_ok=True)
    wav = out_json.with_suffix(".wav")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True)
    res = mlx_whisper.transcribe(str(wav), path_or_hf_repo=MODEL, word_timestamps=True, language=language,
                                 condition_on_previous_text=False)
    wav.unlink(missing_ok=True)
    words = [{"word": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
             for seg in res.get("segments", []) for w in seg.get("words", [])]
    segs = [{"start": round(s["start"], 3), "end": round(s["end"], 3), "text": s["text"].strip()} for s in res.get("segments", [])]
    from .study import to_json
    out_json.write_text(to_json({"language": res.get("language"), "words": words, "segments": segs}))
    return speech_stats(words, probe(path).duration, res.get("language"))


def speech_stats(words: list[dict], duration: float, language: str | None = None) -> dict:
    if not words:
        return {"has_speech": False}
    spoken = 0.0
    last_end = -1.0
    for w in words:  # union of word spans (gaps < 0.35 s count as continuous speech)
        s, e = w["start"], w["end"]
        if s - last_end < 0.35 and last_end >= 0:
            spoken += max(0.0, e - last_end)
        else:
            spoken += max(0.0, e - s)
        last_end = max(last_end, e)
    gaps = [b["start"] - a["end"] for a, b in zip(words, words[1:])]
    long_pauses = sum(g > 0.6 for g in gaps)
    return {
        "has_speech": True,
        "language": language,
        "words": len(words),
        "wpm": round(len(words) / (duration / 60), 1) if duration else None,
        "wpm_while_speaking": round(len(words) / (spoken / 60), 1) if spoken else None,
        "speech_coverage": round(spoken / duration, 3) if duration else None,
        "pauses_over_600ms": long_pauses,
        "first_word_at": words[0]["start"],
    }


def cuts_vs_speech(cut_times: list[float], words: list[dict]) -> dict:
    """Does the editor cut mid-word, on word boundaries, or in pauses?"""
    if not words or not cut_times:
        return {}
    mid, boundary, pause = 0, 0, 0
    for t in cut_times:
        inside = any(w["start"] + 0.04 < t < w["end"] - 0.04 for w in words)
        near_edge = any(abs(t - w["start"]) <= 0.08 or abs(t - w["end"]) <= 0.08 for w in words)
        if inside:
            mid += 1
        elif near_edge:
            boundary += 1
        else:
            pause += 1
    n = len(cut_times)
    return {"cut_mid_word": round(mid / n, 3), "cut_on_word_edge": round(boundary / n, 3), "cut_in_pause": round(pause / n, 3)}


def plain_text(segments: list[dict]) -> str:
    from .sheets import tc
    return "\n".join(f"[{tc(s['start'])}] {s['text']}" for s in segments)
