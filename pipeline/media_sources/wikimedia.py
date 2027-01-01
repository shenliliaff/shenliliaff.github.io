"""Source 3: Wikimedia Commons API (keyless, CC0 / public domain real-world tech & news footage)."""

from __future__ import annotations

import urllib.parse

from pipeline.media_sources.base import MediaCandidate, http_get_json

API_URL = "https://commons.wikimedia.org/w/api.php"


def _is_attribution_free(license_short: str) -> bool:
    low = license_short.strip().lower()
    return any(tok in low for tok in ("cc0", "public domain", "pd-", "pd ", "no restrictions")) or low == "pd"


def search(query: str, per_page: int = 8, allow_cc_by: bool = False) -> list[MediaCandidate]:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",  # File namespace
        "gsrsearch": f"{query} filetype:video",
        "gsrlimit": str(max(1, min(per_page * 2, 20))),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
    }
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    try:
        payload, _ = http_get_json(url, provider="wikimedia")
    except Exception:
        return []

    pages = (payload.get("query") or {}).get("pages") or {}
    results: list[MediaCandidate] = []
    for page_id, page in pages.items():
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = str(info.get("mime", ""))
        if not (mime.startswith("video/") or str(info.get("url", "")).lower().endswith((".mp4", ".webm"))):
            continue
        width = int(info.get("width", 0) or 0)
        height = int(info.get("height", 0) or 0)
        if width and width < 1280:
            continue
        meta = info.get("extmetadata") or {}
        lic = str((meta.get("LicenseShortName") or {}).get("value", "CC / Wikimedia"))
        if not allow_cc_by and not _is_attribution_free(lic):
            continue
        results.append(
            MediaCandidate(
                source="wikimedia",
                asset_id=f"wikimedia:{page_id}",
                title=page.get("title", "").removeprefix("File:"),
                download_url=info.get("url", ""),
                page_url=info.get("descriptionurl", ""),
                width=width,
                height=height,
                duration_sec=float(info.get("duration", 0) or 0),
                license_name=lic,
            )
        )
        if len(results) >= per_page:
            break
    return results
