"""Source 1: Pixabay Videos REST API (free key, 100 req/min, zero watermark, 1080p MP4)."""

from __future__ import annotations

import os
import urllib.parse

from pipeline.media_sources.base import MediaCandidate, http_get_json

API_URL = "https://pixabay.com/api/videos/"


def search(query: str, per_page: int = 10, orientation: str = "any", api_key: str | None = None) -> list[MediaCandidate]:
    key = (api_key or os.environ.get("PIXABAY_API_KEY", "")).strip()
    if not key:
        return []

    params = {
        "key": key,
        "q": query,
        "video_type": "film",
        "safesearch": "true",
        "per_page": str(max(3, min(per_page, 50))),
    }
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    payload, _ = http_get_json(url, provider="pixabay")

    results: list[MediaCandidate] = []
    for hit in payload.get("hits", []):
        videos = hit.get("videos") or {}
        # Prefer 1080p ("large"), fallback to 720p ("medium")
        chosen = None
        for tier in ("large", "medium"):
            cand = videos.get(tier)
            if cand and cand.get("url") and int(cand.get("width", 0)) >= 1280:
                chosen = cand
                break
        if not chosen:
            continue
        w, h = int(chosen.get("width", 0)), int(chosen.get("height", 0))
        if orientation == "portrait" and h < w:
            # Pixabay landscape clips can still be center-cropped to 9:16; keep but deprioritize
            pass
        results.append(
            MediaCandidate(
                source="pixabay",
                asset_id=f"pixabay:{hit['id']}",
                title=hit.get("tags", query),
                download_url=chosen["url"],
                page_url=hit.get("pageURL", ""),
                width=w,
                height=h,
                duration_sec=float(hit.get("duration", 0)),
                license_name="Pixabay License (free commercial, no watermark)",
            )
        )
    return results
