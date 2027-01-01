"""Shared paths, quality thresholds, and D9 quota circuit-breaker for fengsKB pipeline."""

from __future__ import annotations

import os
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
HOT_DIR = DATA_DIR / "hot"
MEDIA_HISTORY_PATH = DATA_DIR / "media-history.json"
VIDEO_ROOT = REPO_ROOT / "video"
JOBS_DIR = REPO_ROOT / "jobs"
DOCS_COVERS_DIR = REPO_ROOT / "docs" / ".vuepress" / "public" / "covers"
OPTIMIZE_COVER_SCRIPT = REPO_ROOT / "scripts" / "optimize-cover.py"
WECHAT_MAKE_COVER_SCRIPT = REPO_ROOT / ".github" / "skills" / "wechat-editor" / "scripts" / "make_cover.py"

# Google Drive rclone remote paths (isolated under drive.file scope)
RCLONE_REMOTE = os.environ.get("FENGSKB_RCLONE_REMOTE", "gdrive")
GDRIVE_PUBLISH_DIR = f"{RCLONE_REMOTE}:fengsKB-publish"
GDRIVE_INBOX_COVERS_DIR = f"{RCLONE_REMOTE}:fengsKB-inbox/covers"
GDRIVE_FLOW_CLIPS_DIR = f"{RCLONE_REMOTE}:fengsKB-assets/flow-clips"
GDRIVE_SELF_SHOT_DIR = f"{RCLONE_REMOTE}:fengsKB-assets/self-shot"
GDRIVE_BGM_POOL_DIR = f"{RCLONE_REMOTE}:fengsKB-assets/bgm-pool"

# Hard quality gates (from 2026-12-30 quality upgrade rules)
MIN_BRIGHTNESS_MEAN = 95.0      # Grayscale mean >= 95 / 255
MAX_DARK_PIXEL_RATIO = 0.35     # Pixels < 60 must be < 35%
MIN_ACCEPTABLE_WIDTH = 1280     # Prefer 1920x1080; 720p fallback only if no 1080p
PREFERRED_WIDTH = 1920
DEDUP_WINDOW_DAYS = 7           # Never reuse same asset/fingerprint within 7 days
SCENE_TYPE_BAN_DAYS = 2         # Same sceneType banned across 2 consecutive days
DHASH_MAX_HAMMING = 8           # Visual near-duplicate threshold on 64-bit dHash

# Exit code reserved for D9 quota circuit-breaker
QUOTA_EXIT_CODE = 42


class QuotaExceededError(RuntimeError):
    """Raised whenever ANY Google plan or external free-tier quota is reached (Rule D9).

    Callers MUST halt immediately and notify the user rather than incurring charges
    or padding deliverables with low-quality fallback assets.
    """

    def __init__(self, provider: str, detail: str) -> None:
        self.provider = provider
        self.detail = detail
        super().__init__(f"[QUOTA-STOP] {provider} quota reached: {detail}")


def ensure_video_scripts_on_path() -> None:
    scripts_dir = str(VIDEO_ROOT / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
