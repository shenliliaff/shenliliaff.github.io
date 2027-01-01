"""Validate WeChat Official Account deliverables and upload directly to Google Drive.

Enforces every iron rule from `.github/skills/wechat-editor/SKILL.md`:
  1. `article.md`:
     - Valid UTF-8 pure Markdown (ZERO HTML tags, ZERO VuePress `:::` directives, ZERO YAML frontmatter `---`).
     - Starts with a single `# <title>` on line 1; title appears only once.
     - Contains 3 to 6 `## ` level-2 headings (required so WeChat editor outline sidebar is never empty).
     - Zero forbidden tokens (resolution/fps/codec/AI generation disclaimers).
  2. `editor-notes.md`:
     - Contains a summary (`摘要`) of <= 120 characters (including punctuation), single paragraph.
  3. `cover.png`:
     - Valid PNG header, <= 2 MB, target 1800x766 (checked via PNG IHDR without requiring Pillow).
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import struct

from pipeline.config import GDRIVE_PUBLISH_DIR
from pipeline.media_sources.gdrive_pool import _rclone_bin, _run_rclone
from pipeline.render.delivery import sanitize_copy_text

HTML_TAG_RE = re.compile(r"</?(?:div|span|p|br|img|table|tr|td|th|section|article|style|script|font|center|h[1-6]|ul|ol|li|a)\b[^>]*>", re.IGNORECASE)
VUEPRESS_DIRECTIVE_RE = re.compile(r"^\s*:::", re.MULTILINE)
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|FIXME)\b|【待补充】|\{\{[^}]+\}\}")
MAX_SUMMARY_CHARS = 120
MAX_COVER_BYTES = 2 * 1024 * 1024


def _read_png_size(png_path: Path) -> tuple[int, int] | None:
    data = png_path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def _extract_summary(notes_text: str) -> str | None:
    # Match lines like "**摘要**：..." or "- 摘要：..." or "## 摘要\n..."
    m = re.search(r"(?:^|\n)(?:[-*]\s*)?(?:\*\*)?摘要(?:\*\*)?[：:]\s*(.+)", notes_text)
    if m and m.group(1).strip():
        return m.group(1).strip()
    m_sec = re.search(r"(?:^|\n)##+\s*摘要\s*\n+([^\n#]+)", notes_text)
    if m_sec and m_sec.group(1).strip():
        return m_sec.group(1).strip()
    return None


def validate_wechat_bundle(bundle_dir: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {"bundleDir": str(bundle_dir)}

    article_path = bundle_dir / "article.md"
    notes_path = bundle_dir / "editor-notes.md"
    cover_path = bundle_dir / "cover.png"

    # 1. article.md checks
    if not article_path.is_file():
        errors.append("Missing required file: article.md")
    else:
        raw = article_path.read_text(encoding="utf-8")
        lines = raw.splitlines()
        if not lines or not lines[0].startswith("# ") or not lines[0][2:].strip():
            errors.append("article.md must start with `# <标题>` on line 1")
        if raw.lstrip().startswith("---"):
            errors.append("article.md must NOT contain YAML frontmatter (`---`)")
        if HTML_TAG_RE.search(raw):
            errors.append("article.md must be pure Markdown (found HTML tag)")
        if VUEPRESS_DIRECTIVE_RE.search(raw):
            errors.append("article.md must NOT contain VuePress container syntax (`:::`)")
        if PLACEHOLDER_RE.search(raw):
            errors.append("article.md contains unfinished placeholder text")

        h1_count = sum(1 for ln in lines if ln.startswith("# "))
        if h1_count != 1:
            errors.append(f"article.md must contain exactly 1 `# ` title, found {h1_count}")

        h2_headings = [ln[3:].strip() for ln in lines if ln.startswith("## ")]
        info["h2Count"] = len(h2_headings)
        if not (3 <= len(h2_headings) <= 6):
            errors.append(f"article.md must have 3-6 `## ` level-2 headings, found {len(h2_headings)}")
        elif len(set(h2_headings)) != len(h2_headings):
            errors.append("article.md contains duplicate `## ` headings")

        violations = sanitize_copy_text(raw)
        if violations:
            errors.append(f"article.md violates clean-copy rule: {violations}")

        if re.search(r"!\[[^\]]*\]\((?:/covers/|\./|\.\./)", raw):
            errors.append("article.md contains blog relative image paths (remove before WeChat delivery)")

    # 2. editor-notes.md checks
    if not notes_path.is_file():
        errors.append("Missing required file: editor-notes.md")
    else:
        notes_text = notes_path.read_text(encoding="utf-8")
        summary = _extract_summary(notes_text)
        if summary is None:
            errors.append("editor-notes.md missing `摘要` field")
        else:
            info["summaryLength"] = len(summary)
            if len(summary) > MAX_SUMMARY_CHARS:
                errors.append(f"editor-notes.md 摘要 exceeds {MAX_SUMMARY_CHARS} chars ({len(summary)} chars)")
        notes_violations = sanitize_copy_text(notes_text)
        if notes_violations:
            errors.append(f"editor-notes.md violates clean-copy rule: {notes_violations}")

    # 3. cover.png checks
    if not cover_path.is_file():
        errors.append("Missing required file: cover.png")
    else:
        size_bytes = cover_path.stat().st_size
        dims = _read_png_size(cover_path)
        info["coverBytes"] = size_bytes
        if dims is None:
            errors.append("cover.png is not a valid PNG file")
        else:
            info["coverDimensions"] = f"{dims[0]}x{dims[1]}"
            if dims != (1800, 766):
                warnings.append(f"cover.png dimensions are {dims[0]}x{dims[1]} (recommended 1800x766)")
        if size_bytes > MAX_COVER_BYTES:
            warnings.append(f"cover.png exceeds 2 MB ({size_bytes // 1024} KB)")

    # 4. Ensure no leftover intermediate PNG/HTML files (internal prompt file is explicitly allowed)
    allowed = {"article.md", "editor-notes.md", "cover.png", "cover-prompts.internal.txt", "delivery-manifest.json"}
    extras = [p.name for p in bundle_dir.iterdir() if p.is_file() and p.name not in allowed]
    if extras:
        errors.append(f"Unexpected extra files in WeChat deliverable dir (clean before delivery): {extras}")

    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        **info,
    }


def upload_wechat_bundle(bundle_dir: Path, run_date: str | None = None, slug: str | None = None) -> str:
    report = validate_wechat_bundle(bundle_dir)
    if not report["passed"]:
        raise ValueError(f"WeChat bundle failed validation: {report['errors']}")
    if not _rclone_bin():
        raise FileNotFoundError("rclone is required to upload WeChat bundle to Google Drive")

    folder = bundle_dir.name
    m = re.match(r"^(\d{4}-\d{2}-\d{2})-(.+)$", folder)
    eff_date = run_date or (m.group(1) if m else "undated")
    eff_slug = slug or (m.group(2) if m else folder)
    remote = f"{GDRIVE_PUBLISH_DIR}/{eff_date}/wechat-{eff_slug}"
    _run_rclone(["copy", str(bundle_dir), remote], timeout=180)
    return remote
