"""Pull a reference from the web with yt-dlp into media/refs/<genre>/ (gitignored) and log where it came from."""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from . import paths


def is_url(s: str) -> bool:
    return s.startswith(("http://", "https://", "www."))


def fetch(url: str, genre: str = "other", max_height: int = 1080) -> tuple[Path, dict]:
    import yt_dlp

    dest = paths.MEDIA_REFS / genre
    dest.mkdir(parents=True, exist_ok=True)
    opts = {
        "format": f"bv*[height<={max_height}][ext=mp4]+ba[ext=m4a]/bv*[height<={max_height}]+ba/b[height<={max_height}]/b",
        "merge_output_format": "mp4",
        "outtmpl": str(dest / "%(extractor)s_%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        file = Path(ydl.prepare_filename(info)).with_suffix(".mp4")
        if not file.exists():  # merged container may differ
            cands = sorted(dest.glob(f"{info['extractor']}_{info['id']}.*"))
            file = cands[0]
    meta = {
        "url": url,
        "webpage_url": info.get("webpage_url"),
        "title": info.get("title"),
        "uploader": info.get("uploader") or info.get("channel"),
        "upload_date": info.get("upload_date"),
        "duration": info.get("duration"),
        "extractor": info.get("extractor"),
        "fetched_at": dt.datetime.now().isoformat(timespec="seconds"),
        "local_path": paths.rel(file),
    }
    return file, meta
