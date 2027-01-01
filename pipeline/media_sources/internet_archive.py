"""Source 5: Internet Archive Advanced Search API (keyless, public domain / CC videos)."""

from __future__ import annotations

import urllib.parse

from pipeline.media_sources.base import MediaCandidate, http_get_json

SEARCH_URL = "https://archive.org/advancedsearch.php"
META_URL = "https://archive.org/metadata/"


def search(query: str, per_page: int = 6, allow_cc_by: bool = False) -> list[MediaCandidate]:
    lic_clause = (
        "(licenseurl:*publicdomain* OR licenseurl:*creativecommons*)"
        if allow_cc_by
        else "(licenseurl:*publicdomain* OR licenseurl:*publicdomain/zero*)"
    )
    q_expr = f"({query}) AND mediatype:(movies) AND {lic_clause}"
    params = {
        "q": q_expr,
        "fl[]": "identifier,title,licenseurl",
        "rows": str(max(1, min(per_page, 15))),
        "page": "1",
        "output": "json",
    }
    url = f"{SEARCH_URL}?{urllib.parse.urlencode(params)}"
    try:
        payload, _ = http_get_json(url, provider="internet-archive")
    except Exception:
        return []

    docs = (payload.get("response") or {}).get("docs") or []
    results: list[MediaCandidate] = []
    for doc in docs:
        ident = doc.get("identifier", "")
        if not ident:
            continue
        try:
            meta, _ = http_get_json(f"{META_URL}{urllib.parse.quote(ident)}/files", provider="internet-archive", timeout=15)
        except Exception:
            continue
        files = meta.get("result") or []
        mp4_file = next(
            (
                f for f in files
                if isinstance(f, dict)
                and str(f.get("name", "")).lower().endswith(".mp4")
                and int(f.get("size", 0) or 0) > 200_000
                and int(f.get("size", 0) or 0) < 80_000_000
            ),
            None,
        )
        if not mp4_file:
            continue
        fname = mp4_file["name"]
        results.append(
            MediaCandidate(
                source="internet-archive",
                asset_id=f"archive:{ident}/{fname}",
                title=doc.get("title", ident),
                download_url=f"https://archive.org/download/{urllib.parse.quote(ident)}/{urllib.parse.quote(fname)}",
                page_url=f"https://archive.org/details/{urllib.parse.quote(ident)}",
                license_name=str(doc.get("licenseurl", "Public Domain / CC")),
            )
        )
        if len(results) >= per_page:
            break
    return results
