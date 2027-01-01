"""Pull manually curated Nano Banana covers from Google Drive inbox and convert automatically.

Workflow (zero extra API cost):
  1. User generates cover in Google Flow / Gemini Web (Nano Banana, 0 Flow credits)
  2. User uploads raw PNG/JPG via `rclone copy <file> gdrive:fengsKB-inbox/covers/<slug>.png`
  3. This module downloads raw image and invokes existing protected scripts WITHOUT modifying them:
       - `scripts/optimize-cover.py` -> docs/.vuepress/public/covers/<stem>.webp (1536x1024 WebP)
       - `.github/skills/wechat-editor/scripts/make_cover.py` -> output/wechat/<stem>/cover.png (1800x766 PNG)
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile

from pipeline.config import (
    DOCS_COVERS_DIR,
    GDRIVE_INBOX_COVERS_DIR,
    OPTIMIZE_COVER_SCRIPT,
    REPO_ROOT,
    WECHAT_MAKE_COVER_SCRIPT,
)
from pipeline.media_sources.gdrive_pool import _rclone_bin, _run_rclone

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def process_local_cover(
    src_image: Path,
    blog_name: str | None = None,
    wechat_out_dir: Path | None = None,
) -> dict:
    stem = blog_name or src_image.stem
    if stem.endswith(".webp"):
        stem = stem[:-5]
    DOCS_COVERS_DIR.mkdir(parents=True, exist_ok=True)
    blog_webp = DOCS_COVERS_DIR / f"{stem}.webp"

    subprocess.run(
        [sys.executable, str(OPTIMIZE_COVER_SCRIPT), str(src_image), str(blog_webp)],
        check=True,
    )
    result = {"source": str(src_image), "blogCover": str(blog_webp)}

    if wechat_out_dir is not None:
        wechat_out_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                sys.executable,
                str(WECHAT_MAKE_COVER_SCRIPT),
                str(src_image),
                "--out", str(wechat_out_dir),
                "--name", "cover.png",
            ],
            check=True,
        )
        result["wechatCover"] = str(wechat_out_dir / "cover.png")

    return result


def process_drive_inbox(include_wechat: bool = True, archive: bool = True) -> list[dict]:
    if not _rclone_bin():
        raise FileNotFoundError("rclone is required to pull covers from Google Drive inbox")
    raw = _run_rclone(["lsjson", "--files-only", GDRIVE_INBOX_COVERS_DIR], timeout=30)
    items = [
        item["Path"] for item in json.loads(raw or "[]")
        if Path(item.get("Path", "")).suffix.lower() in IMAGE_EXTS
    ]
    processed: list[dict] = []
    if not items:
        return processed

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for name in sorted(items):
            local_raw = tmp_dir / name
            remote_src = f"{GDRIVE_INBOX_COVERS_DIR}/{name}"
            _run_rclone(["copyto", remote_src, str(local_raw)], timeout=90)
            stem = local_raw.stem
            wc_dir = (REPO_ROOT / "output" / "wechat" / stem) if include_wechat else None
            entry = process_local_cover(local_raw, blog_name=stem, wechat_out_dir=wc_dir)
            if archive:
                remote_dst = f"{GDRIVE_INBOX_COVERS_DIR}/_processed/{name}"
                _run_rclone(["moveto", remote_src, remote_dst], timeout=60)
                entry["archivedTo"] = remote_dst
            processed.append(entry)
    return processed
