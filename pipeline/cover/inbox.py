"""Pull manually generated Nano Banana covers from Google Drive inbox and convert at $0 cost.

Zero-cost workflow ($0 extra API spend):
  1. User manually generates cover in Google Flow / Gemini Web (Nano Banana, 0 Flow credits)
  2. User uploads raw PNG/JPG via `rclone copy <file> gdrive:fengsKB-inbox/covers/<YYYY-MM-DD>-<slug>.png`
  3. Before daily production (08:05 auto-sync or Step 1 of render pipeline), this module:
       - Downloads raw image via `rclone` (`drive.file` least-privilege scope)
       - Strips any corner watermark (e.g. bottom-right AI sparkle) via 100% free local Pillow safe-margin trim
       - Invokes existing protected `scripts/optimize-cover.py` -> docs/.vuepress/public/covers/<stem>.webp (1536x1024 WebP)
       - Invokes `.github/skills/wechat-editor/scripts/make_cover.py` -> output/wechat/<stem>/cover.png (1800x766 PNG)
       - Archives raw image to `gdrive:fengsKB-inbox/covers/_processed/<name>` (idempotent)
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


def strip_corner_watermark(src_image: Path, dest_image: Path, trim_ratio: float = 0.045) -> Path:
    """Trim a clean symmetric outer margin using free local Pillow to remove corner watermarks ($0).

    Falls back to copying raw bytes if Pillow is not installed (e.g. minimal local Mac).
    """
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        dest_image.write_bytes(src_image.read_bytes())
        return dest_image

    im = Image.open(src_image)
    w, h = im.size
    if w >= 200 and h >= 200 and 0.0 < trim_ratio < 0.15:
        dx = max(1, round(w * trim_ratio))
        dy = max(1, round(h * trim_ratio))
        # Crop slightly more from bottom-right where generator corner marks sit while keeping composition centered
        im = im.crop((dx // 2, dy // 2, w - dx, h - dy))
    im.save(dest_image)
    return dest_image


def process_local_cover(
    src_image: Path,
    blog_name: str | None = None,
    wechat_out_dir: Path | None = None,
    trim_watermark: bool = True,
) -> dict:
    stem = blog_name or src_image.stem
    if stem.endswith(".webp"):
        stem = stem[:-5]
    DOCS_COVERS_DIR.mkdir(parents=True, exist_ok=True)
    blog_webp = DOCS_COVERS_DIR / f"{stem}.webp"

    with tempfile.TemporaryDirectory() as tmp:
        clean_src = src_image
        if trim_watermark:
            clean_src = strip_corner_watermark(src_image, Path(tmp) / f"{stem}-clean.png")

        subprocess.run(
            [sys.executable, str(OPTIMIZE_COVER_SCRIPT), str(clean_src), str(blog_webp)],
            check=True,
        )
        result = {
            "source": str(src_image),
            "blogCover": str(blog_webp),
            "watermarkTrimmed": trim_watermark,
        }

        if wechat_out_dir is not None:
            wechat_out_dir.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                [
                    sys.executable,
                    str(WECHAT_MAKE_COVER_SCRIPT),
                    str(clean_src),
                    "--out", str(wechat_out_dir),
                    "--name", "cover.png",
                ],
                check=True,
            )
            result["wechatCover"] = str(wechat_out_dir / "cover.png")

    return result


def _resolve_cover_targets(raw_stem: str) -> tuple[str, str]:
    """Return (blog_webp_stem, wechat_dir_name) from inbox filename stem."""
    clean = raw_stem[:-5] if raw_stem.endswith(".webp") else raw_stem
    return clean, clean


def process_drive_inbox(include_wechat: bool = True, archive: bool = True) -> list[dict]:
    if not _rclone_bin():
        raise FileNotFoundError("rclone is required to pull covers from Google Drive inbox")
    try:
        raw = _run_rclone(["lsjson", "--files-only", GDRIVE_INBOX_COVERS_DIR], timeout=30)
    except RuntimeError as exc:
        if "not found" in str(exc).lower() or "directory not found" in str(exc).lower():
            _run_rclone(["mkdir", GDRIVE_INBOX_COVERS_DIR], timeout=30)
            return []
        raise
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
            blog_stem, wc_folder = _resolve_cover_targets(local_raw.stem)
            wc_dir = (REPO_ROOT / "output" / "wechat" / wc_folder) if include_wechat else None
            entry = process_local_cover(local_raw, blog_name=blog_stem, wechat_out_dir=wc_dir, trim_watermark=True)
            if archive:
                remote_dst = f"{GDRIVE_INBOX_COVERS_DIR}/_processed/{name}"
                _run_rclone(["moveto", remote_src, remote_dst], timeout=60)
                entry["archivedTo"] = remote_dst
            processed.append(entry)
    return processed
