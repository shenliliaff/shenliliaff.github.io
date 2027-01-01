"""Unified registry for the 7 free zero-watermark 1080p media sources.

Priority order:
  1. flow-clips       (Google Drive AI Pro Flow pool — highest visual quality)
  2. self-shot        (Google Drive author real footage / screen recordings)
  3. pixabay          (Pixabay Videos API — only source requiring 1 free key)
  4. mixkit           (Mixkit free stock videos — keyless)
  5. wikimedia        (Wikimedia Commons API — keyless CC0/PD real tech footage)
  6. nasa             (NASA Image & Video Library — keyless PD)
  7. internet-archive (Internet Archive API — keyless PD/CC fallback)
"""

from __future__ import annotations

from pathlib import Path

from pipeline.media_sources import gdrive_pool, internet_archive, mixkit, nasa, pixabay, wikimedia
from pipeline.media_sources.base import MediaCandidate, download_file

DEFAULT_SOURCE_ORDER = [
    "flow-clips",
    "self-shot",
    "pixabay",
    "mixkit",
    "wikimedia",
    "nasa",
    "internet-archive",
]


def search_sources(
    query: str,
    sources: list[str] | None = None,
    topic: str | None = None,
    orientation: str = "portrait",
    per_source: int = 6,
) -> list[MediaCandidate]:
    order = sources or DEFAULT_SOURCE_ORDER
    all_candidates: list[MediaCandidate] = []
    for src in order:
        if src in ("flow-clips", "self-shot"):
            all_candidates.extend(gdrive_pool.list_pool(src, topic=topic, per_page=per_source))
        elif src == "pixabay":
            all_candidates.extend(pixabay.search(query, per_page=per_source, orientation=orientation))
        elif src == "mixkit":
            all_candidates.extend(mixkit.search(query, per_page=per_source))
        elif src == "wikimedia":
            all_candidates.extend(wikimedia.search(query, per_page=per_source))
        elif src == "nasa":
            all_candidates.extend(nasa.search(query, per_page=per_source))
        elif src == "internet-archive":
            all_candidates.extend(internet_archive.search(query, per_page=per_source))
    return all_candidates


def download_candidate(candidate: MediaCandidate, dest: Path) -> tuple[Path, str]:
    if candidate.source in ("flow-clips", "self-shot"):
        return gdrive_pool.download_remote(candidate, dest), candidate.download_url
    if candidate.source == "mixkit":
        return mixkit.download_with_quality_fallback(candidate, dest)
    return download_file(candidate.download_url, dest, provider=candidate.source), candidate.download_url
