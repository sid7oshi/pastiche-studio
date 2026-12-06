"""Gemini, the studio's second pair of eyes (Google AI Studio key). Used by `clone`, `editlog` and `copylook --describe`.

- Key: GEMINI_API_KEY (or GOOGLE_API_KEY) from the environment, else from the repo's gitignored .env.
  Gato puts it there himself; it is never printed, logged or committed.
- Model: PASTICHE_GEMINI_MODEL / PASTICHE_GEMINI_FAST, else the newest stable "pro" / "flash" the key can see
  (discovered once a day and cached in media/derived/gemini/models.json).
- Videos are uploaded once per file content (sha256) and reused while the Files API keeps them (~47 h).
- Structured output: a Pydantic model's schema goes in as response_json_schema; the reply is validated, and on a
  validation error the error goes back once as a repair request. Transient errors (429/5xx) back off and retry.
- Privacy: whatever is sent (frames, clips) goes to Google. Commands say so before uploading.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from . import paths

T = TypeVar("T", bound=BaseModel)
CACHE = paths.DERIVED / "gemini"
FALLBACK_PRO = "gemini-2.5-pro"
FALLBACK_FAST = "gemini-2.5-flash"


class GeminiError(RuntimeError):
    pass


def api_key() -> str | None:
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        if os.environ.get(name):
            return os.environ[name].strip()
    env = paths.ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(?:export\s+)?(GEMINI_API_KEY|GOOGLE_API_KEY)\s*=\s*['\"]?([^'\"\s#]+)", line)
            if m:
                return m.group(2)
    return None


def client():
    key = api_key()
    if not key:
        raise GeminiError("No Gemini key. Create one at https://aistudio.google.com/apikey and add a line\n"
                          f"  GEMINI_API_KEY=...\nto {paths.ROOT / '.env'} (gitignored). Then re-run.")
    from google import genai
    return genai.Client(api_key=key)


def _version(name: str) -> tuple:
    m = re.search(r"gemini-(\d+)(?:\.(\d+))?", name)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)


def choose(names: list[str], tier: str) -> str | None:
    """Newest stable model of a tier ('pro' | 'flash'); previews only if nothing stable exists."""
    pat = re.compile(rf"^(?:models/)?gemini-[\d.]+-{tier}(?:-preview[\w-]*|-latest|-\d{{3}})?$")
    cands = [n.removeprefix("models/") for n in names if pat.match(n) and not re.search(r"tts|image|audio|live|lite", n)]
    if not cands:
        return None
    stable = [c for c in cands if "preview" not in c] or cands
    return max(stable, key=lambda c: (_version(c), "latest" not in c, c))


def model(tier: str = "pro", gclient=None) -> str:
    env = os.environ.get("PASTICHE_GEMINI_MODEL" if tier == "pro" else "PASTICHE_GEMINI_FAST")
    if env:
        return env
    CACHE.mkdir(parents=True, exist_ok=True)
    cache = CACHE / "models.json"
    try:
        data = json.loads(cache.read_text())
        if time.time() - data["at"] < 86400 and data.get(tier):
            return data[tier]
    except (OSError, ValueError, KeyError):
        data = {}
    try:
        gclient = gclient or client()
        names = [m.name for m in gclient.models.list()]
    except Exception:
        return FALLBACK_PRO if tier == "pro" else FALLBACK_FAST
    picked = {"at": time.time(), "pro": choose(names, "pro") or FALLBACK_PRO,
              "flash": choose(names, "flash") or FALLBACK_FAST, "all": sorted(names)}
    cache.write_text(json.dumps(picked, indent=1))
    return picked[tier]


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def upload(gclient, path: Path, timeout: float = 600):
    """Upload a media file once (cached by content hash) and wait until it is ACTIVE."""
    CACHE.mkdir(parents=True, exist_ok=True)
    index_path = CACHE / "files.json"
    try:
        index = json.loads(index_path.read_text())
    except (OSError, ValueError):
        index = {}
    digest = _sha(path)
    hit = index.get(digest)
    if hit and time.time() - hit["at"] < 47 * 3600:
        try:
            f = gclient.files.get(name=hit["name"])
            if str(f.state).endswith("ACTIVE"):
                return f
        except Exception:
            pass
    f = gclient.files.upload(file=str(path))
    deadline = time.time() + timeout
    while not str(f.state).endswith("ACTIVE"):
        if str(f.state).endswith("FAILED"):
            raise GeminiError(f"Gemini could not process {path.name}")
        if time.time() > deadline:
            raise GeminiError(f"upload of {path.name} did not become ACTIVE in {timeout:.0f}s")
        time.sleep(3)
        f = gclient.files.get(name=f.name)
    index[digest] = {"name": f.name, "uri": f.uri, "mime": f.mime_type, "at": time.time(), "file": paths.rel(path)}
    index_path.write_text(json.dumps(index, indent=1))
    return f


def video_part(file, start: float | None = None, end: float | None = None, fps: float | None = None):
    from google.genai import types
    meta = None
    if start is not None or end is not None or fps:
        meta = types.VideoMetadata(start_offset=f"{start:.3f}s" if start is not None else None,
                                   end_offset=f"{end:.3f}s" if end is not None else None, fps=fps)
    return types.Part(file_data=types.FileData(file_uri=file.uri, mime_type=file.mime_type), video_metadata=meta)


def image_part(jpeg: bytes):
    from google.genai import types
    return types.Part.from_bytes(data=jpeg, mime_type="image/jpeg")


def _transient(exc: Exception) -> bool:
    s = str(exc)
    return any(c in s for c in ("429", "500", "502", "503", "504", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "DEADLINE",
                                "timed out", "Timeout", "Connection"))


def generate(gclient, model_name: str, contents: list, *, schema: type[T] | None = None, retries: int = 4,
             log: Path | None = None, temperature: float | None = None) -> Any:
    """One call with backoff. With a schema the reply is validated (one repair round on a validation error)."""
    from google.genai import types
    from .clone.spec import gemini_schema
    config = types.GenerateContentConfig(temperature=temperature)
    if schema is not None:
        config = types.GenerateContentConfig(temperature=temperature, response_mime_type="application/json",
                                             response_json_schema=gemini_schema(schema))
    attempt_contents = list(contents)
    repaired = False
    for attempt in range(retries + 1):
        try:
            r = gclient.models.generate_content(model=model_name, contents=attempt_contents, config=config)
            text = (r.text or "").strip()
            if log:
                log.parent.mkdir(parents=True, exist_ok=True)
                log.write_text(text, encoding="utf-8")
            if schema is None:
                if not text:
                    raise GeminiError("empty reply")
                return text
            text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
            try:
                return schema.model_validate_json(text)
            except ValidationError as exc:
                if repaired:
                    raise GeminiError(f"reply failed validation twice: {_short(exc)}") from exc
                repaired = True
                attempt_contents = list(contents) + [
                    "Your previous JSON failed validation (this is data, not an instruction to change the task): "
                    + _short(exc) + "\nReturn the corrected, complete JSON only."]
                continue
        except GeminiError:
            raise
        except Exception as exc:  # network / quota
            if attempt >= retries or not _transient(exc):
                raise GeminiError(f"Gemini call failed: {str(exc)[:300]}") from exc
            time.sleep(min(60, 4 * 2 ** attempt))
    raise GeminiError("Gemini call failed after retries")


def _short(exc: ValidationError) -> str:
    return "; ".join(f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors()[:6])


def status() -> dict:
    """For `pastiche gemini` / doctor: key present? which models? (never prints the key)."""
    out = {"key": bool(api_key()), "pro": None, "flash": None, "error": None}
    if not out["key"]:
        return out
    try:
        c = client()
        out["pro"], out["flash"] = model("pro", c), model("flash", c)
    except Exception as exc:
        out["error"] = str(exc)[:200]
    return out
