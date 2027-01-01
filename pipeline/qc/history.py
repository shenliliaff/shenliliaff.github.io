"""7-day media fingerprint & anti-homogenization history store (data/media-history.json).

Enforces the 2026-12-30 quality rules:
  1. Never reuse the same asset_id (ever for stock IDs; 7-day window for custom pools).
  2. Never reuse the same scene_type on 2 consecutive days.
  3. Reject visually near-duplicate shots within 7 days via 64-bit dHash Hamming distance.
"""

from __future__ import annotations

from datetime import date, timedelta
import json
from pathlib import Path

from pipeline.config import (
    DEDUP_WINDOW_DAYS,
    DHASH_MAX_HAMMING,
    MEDIA_HISTORY_PATH,
    SCENE_TYPE_BAN_DAYS,
)


def hamming_distance_hex(hex_a: str, hex_b: str) -> int:
    if not hex_a or not hex_b:
        return 64
    return bin(int(hex_a, 16) ^ int(hex_b, 16)).count("1")


class MediaHistory:
    def __init__(self, path: Path = MEDIA_HISTORY_PATH) -> None:
        self.path = path
        self.data = self._load()

    def _load(self) -> dict:
        if self.path.is_file():
            return json.loads(self.path.read_text(encoding="utf-8"))
        return {"schemaVersion": 1, "entries": []}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def recent_entries(self, as_of: date, days: int = DEDUP_WINDOW_DAYS) -> list[dict]:
        cutoff = as_of - timedelta(days=days)
        out: list[dict] = []
        for entry in self.data.get("entries", []):
            try:
                d = date.fromisoformat(entry["date"])
            except Exception:
                continue
            if cutoff <= d <= as_of:
                out.append(entry)
        return out

    def check_allowed(
        self,
        asset_id: str,
        scene_type: str = "",
        dhash: str = "",
        as_of: date | None = None,
        allow_reuse_after_window: bool = False,
    ) -> tuple[bool, str]:
        today = as_of or date.today()
        all_entries = self.data.get("entries", [])
        recent_7d = self.recent_entries(today, days=DEDUP_WINDOW_DAYS)
        recent_2d = self.recent_entries(today, days=SCENE_TYPE_BAN_DAYS - 1)

        # 1. Exact asset ID check
        pool = recent_7d if allow_reuse_after_window else all_entries
        for entry in pool:
            if entry.get("assetId") == asset_id:
                return False, f"assetId already used on {entry.get('date')}: {asset_id}"

        # 2. Same scene_type banned across 2 consecutive days (yesterday / today)
        if scene_type:
            yesterday = today - timedelta(days=1)
            for entry in recent_2d:
                if entry.get("sceneType") == scene_type and entry.get("date") == yesterday.isoformat():
                    return False, f"sceneType '{scene_type}' already used yesterday ({yesterday.isoformat()})"

        # 3. 7-day visual dHash near-duplicate check
        if dhash:
            for entry in recent_7d:
                prev_hash = entry.get("dhash", "")
                if prev_hash:
                    dist = hamming_distance_hex(dhash, prev_hash)
                    if dist <= DHASH_MAX_HAMMING:
                        return (
                            False,
                            f"visual near-duplicate (hamming={dist} <= {DHASH_MAX_HAMMING}) "
                            f"with {entry.get('assetId')} on {entry.get('date')}",
                        )

        return True, "ok"

    def record(
        self,
        *,
        run_date: str,
        slug: str,
        platform: str,
        source: str,
        asset_id: str,
        scene_type: str = "",
        dhash: str = "",
        tone: str = "",
        brightness: float = 0.0,
    ) -> None:
        self.data.setdefault("entries", []).append({
            "date": run_date,
            "slug": slug,
            "platform": platform,
            "source": source,
            "assetId": asset_id,
            "sceneType": scene_type,
            "dhash": dhash,
            "tone": tone,
            "brightness": round(brightness, 2),
        })
