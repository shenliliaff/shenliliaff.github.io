"""Base abstractions and HTTP download utilities for the 7 free zero-watermark media sources."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
import urllib.error
import urllib.request

from pipeline.config import QuotaExceededError

DEFAULT_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


@dataclass
class MediaCandidate:
    source: str                 # flow-clips | self-shot | pixabay | mixkit | wikimedia | nasa | internet-archive
    asset_id: str               # Globally unique per source, e.g. "pixabay:12345"
    title: str
    download_url: str
    page_url: str = ""
    width: int = 0
    height: int = 0
    duration_sec: float = 0.0
    license_name: str = "royalty-free"
    scene_type: str = ""
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def http_get_json(url: str, headers: dict[str, str] | None = None, provider: str = "http", timeout: int = 25) -> tuple[dict, dict[str, str]]:
    req_headers = {"User-Agent": DEFAULT_UA, **(headers or {})}
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            remaining = resp_headers.get("x-ratelimit-remaining")
            if remaining is not None and remaining.isdigit() and int(remaining) <= 1:
                raise QuotaExceededError(provider, f"X-RateLimit-Remaining={remaining}")
            import json
            return json.loads(resp.read().decode("utf-8")), resp_headers
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            raise QuotaExceededError(provider, "HTTP 429 Too Many Requests") from exc
        if exc.code == 403 and "quota" in (exc.reason or "").lower():
            raise QuotaExceededError(provider, f"HTTP 403 {exc.reason}") from exc
        raise


def download_file(
    url: str,
    dest: Path,
    headers: dict[str, str] | None = None,
    provider: str = "http",
    timeout: int = 60,
) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req_headers = {"User-Agent": DEFAULT_UA, **(headers or {})}
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp, dest.open("wb") as out:
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                out.write(chunk)
    except urllib.error.HTTPError as exc:
        dest.unlink(missing_ok=True)
        if exc.code == 429:
            raise QuotaExceededError(provider, "HTTP 429 during media download") from exc
        raise
    except Exception:
        dest.unlink(missing_ok=True)
        raise
    if dest.stat().st_size == 0:
        dest.unlink(missing_ok=True)
        raise RuntimeError(f"Downloaded empty file from {url}")
    return dest
