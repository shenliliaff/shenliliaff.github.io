"""Source 2: Mixkit free stock videos (keyless, verified slug-id, 1080p->720p)."""

from __future__ import annotations

from pathlib import Path
import re
import urllib.parse
import urllib.request

from pipeline.media_sources.base import DEFAULT_UA, MediaCandidate, download_file

LINK_RE = re.compile(r'href="/free-stock-video/([a-z0-9-]+)-(\d+)/"')


def build_candidate(slug: str, vid: int, quality: str = "1080") -> MediaCandidate:
    return MediaCandidate(
        source="mixkit",
        asset_id=f"mixkit:{vid}",
        title=slug.replace("-", " "),
        download_url=f"https://assets.mixkit.co/videos/{vid}/{vid}-{quality}.mp4",
        page_url=f"https://mixkit.co/free-stock-video/{slug}-{vid}/",
        width=1920 if quality == "1080" else (1280 if quality == "720" else 3840),
        height=1080 if quality == "1080" else (720 if quality == "720" else 2160),
        license_name="Mixkit Stock Video Free License",
        extra={"slug": slug, "mixkitId": vid},
    )


CATEGORY_FALLBACKS: dict[str, str] = {
    "ai": "technology",
    "tech": "technology",
    "chip": "technology",
    "server": "technology",
    "code": "computer",
    "coding": "computer",
    "laptop": "computer",
    "wallet": "finance",
    "money": "finance",
    "payment": "finance",
    "bank": "finance",
    "work": "office",
    "workplace": "office",
    "meeting": "business",
    "phone": "smartphone",
    "mobile": "smartphone",
    "privacy": "security",
    "street": "city",
}


def _fetch_slug_page(slug_path: str, per_page: int) -> list[MediaCandidate]:
    url = f"https://mixkit.co/free-stock-video/{urllib.parse.quote(slug_path)}/"
    req = urllib.request.Request(url, headers={"User-Agent": DEFAULT_UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            html = resp.read().decode("utf-8", errors="replace")
    except Exception:
        return []

    seen: set[int] = set()
    results: list[MediaCandidate] = []
    for slug, vid_str in LINK_RE.findall(html):
        vid = int(vid_str)
        if vid in seen:
            continue
        seen.add(vid)
        results.append(build_candidate(slug, vid, quality="1080"))
        if len(results) >= per_page:
            break
    return results


def search(query: str, per_page: int = 8) -> list[MediaCandidate]:
    """Fetch verified Mixkit slug-id pairs from Mixkit pages with safe category fallbacks."""
    raw = query.strip().lower()
    if not raw:
        return []
    candidates_paths = [raw.replace(" ", "-")]
    for token in re.split(r"[\s,_-]+", raw):
        mapped = CATEGORY_FALLBACKS.get(token)
        if mapped and mapped not in candidates_paths:
            candidates_paths.append(mapped)
        elif token and token not in candidates_paths:
            candidates_paths.append(token)

    for path in candidates_paths:
        results = _fetch_slug_page(path, per_page=per_page)
        if results:
            return results
    return []


def download_with_quality_fallback(candidate: MediaCandidate, dest: Path) -> tuple[Path, str]:
    vid = candidate.extra.get("mixkitId")
    if not vid:
        return download_file(candidate.download_url, dest, headers={"Referer": "https://mixkit.co/"}, provider="mixkit"), candidate.download_url

    last_exc: Exception | None = None
    for quality in ("1080", "720", "4k"):
        url = f"https://assets.mixkit.co/videos/{vid}/{vid}-{quality}.mp4"
        try:
            return download_file(url, dest, headers={"Referer": "https://mixkit.co/"}, provider="mixkit"), url
        except Exception as exc:
            last_exc = exc
            continue
    raise RuntimeError(f"Mixkit download failed for id={vid}: {last_exc}")
