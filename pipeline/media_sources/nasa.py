"""Source 4: NASA Image & Video Library API (keyless, public domain 1080p space/science/tech footage)."""

from __future__ import annotations

import urllib.parse

from pipeline.media_sources.base import MediaCandidate, http_get_json

SEARCH_URL = "https://images-api.nasa.gov/search"


def search(query: str, per_page: int = 6) -> list[MediaCandidate]:
    params = {"q": query, "media_type": "video", "page_size": str(max(1, min(per_page, 15)))}
    url = f"{SEARCH_URL}?{urllib.parse.urlencode(params)}"
    try:
        payload, _ = http_get_json(url, provider="nasa")
    except Exception:
        return []

    items = (payload.get("collection") or {}).get("items") or []
    results: list[MediaCandidate] = []
    for item in items:
        data_list = item.get("data") or []
        if not data_list:
            continue
        meta = data_list[0]
        nasa_id = meta.get("nasa_id", "")
        asset_manifest_url = item.get("href", "")
        if not nasa_id or not asset_manifest_url:
            continue
        mp4_url = ""
        try:
            assets, _ = http_get_json(asset_manifest_url, provider="nasa", timeout=15)
            if isinstance(assets, list):
                # Prefer ~orig.mp4 or ~medium.mp4 over preview
                mp4s = [u for u in assets if isinstance(u, str) and u.lower().endswith(".mp4")]
                for pref in ("~orig.mp4", "~large.mp4", "~medium.mp4"):
                    hit = next((u for u in mp4s if pref in u.lower()), None)
                    if hit:
                        mp4_url = hit
                        break
                if not mp4_url and mp4s:
                    mp4_url = mp4s[0]
        except Exception:
            continue
        if not mp4_url:
            continue
        results.append(
            MediaCandidate(
                source="nasa",
                asset_id=f"nasa:{nasa_id}",
                title=meta.get("title", nasa_id),
                download_url=mp4_url,
                page_url=f"https://images.nasa.gov/details/{urllib.parse.quote(nasa_id)}",
                license_name="NASA Public Domain",
            )
        )
        if len(results) >= per_page:
            break
    return results
