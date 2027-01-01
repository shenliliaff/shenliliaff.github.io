#!/usr/bin/env python3
"""Export a single monthly Markdown source pack for NotebookLM Pro review & Audio Overview.

Usage:
    python3 scripts/export-notebooklm-pack.py --month 2026-12
    python3 scripts/export-notebooklm-pack.py --month 2027-01 --out output/notebooklm/2027-01-pack.md
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
BLOG_DIR = REPO_ROOT / "docs" / "blog"
HOT_DIR = REPO_ROOT / "data" / "hot"


def build_monthly_pack(month: str) -> tuple[str, dict]:
    if not re.fullmatch(r"\d{4}-\d{2}", month):
        raise ValueError(f"Month must be YYYY-MM, got {month!r}")

    blog_files = sorted(
        p for p in BLOG_DIR.glob(f"{month}-*.md")
        if not p.name.endswith("-monthly-review.md")
    )
    hot_path = HOT_DIR / f"{month}.json"
    hot_items = json.loads(hot_path.read_text(encoding="utf-8")) if hot_path.is_file() else []

    lines: list[str] = [
        f"# fengsKB {month} 月度溯源素材包（NotebookLM 专用）",
        "",
        f"- 统计月份：`{month}`",
        f"- 收录博客文章：**{len(blog_files)} 篇**",
        f"- 收录一手热点条目：**{len(hot_items)} 条**",
        "- 建议用法：上传至 NotebookLM Pro 后，先做跨文章脉络梳理与事实口径冲突核对，再可选一键生成中文双人播客（Audio Overview）。",
        "",
        "---",
        "",
        f"## 一、{month} 一手热点榜单清单（共 {len(hot_items)} 条）",
        "",
    ]

    for item in hot_items:
        lines.append(f"### [{item.get('date')}] {item.get('title')}（{item.get('org')} · 热度 {item.get('heat')}）")
        lines.append(f"- 一手来源：{item.get('sourceName')} — {item.get('sourceUrl')}")
        lines.append(f"- 摘要：{item.get('summary')}")
        for kp in item.get("keyPoints") or []:
            lines.append(f"  - {kp}")
        lines.append("")

    lines.extend([
        "---",
        "",
        f"## 二、{month} 博客文章全文汇编（共 {len(blog_files)} 篇）",
        "",
    ])

    for bf in blog_files:
        text = bf.read_text(encoding="utf-8").strip()
        lines.append(f"<!-- SOURCE_FILE: docs/blog/{bf.name} -->")
        lines.append(f"## 文件：`{bf.name}`")
        lines.append("")
        lines.append(text)
        lines.append("")
        lines.append("---")
        lines.append("")

    stats = {
        "month": month,
        "blogCount": len(blog_files),
        "hotCount": len(hot_items),
    }
    return "\n".join(lines), stats


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--month", required=True, help="Target month in YYYY-MM format")
    ap.add_argument("--out", type=Path, default=None, help="Output Markdown path")
    args = ap.parse_args(argv)

    content, stats = build_monthly_pack(args.month)
    out_path = args.out or (REPO_ROOT / "output" / "notebooklm" / f"{args.month}-pack.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(content, encoding="utf-8")
    print(
        f"[notebooklm-pack] OK: wrote {out_path} "
        f"({stats['blogCount']} blogs, {stats['hotCount']} hot items, {out_path.stat().st_size:,} bytes)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
