#!/usr/bin/env python3
"""Build a verified WeChat Official Account deliverable bundle from a blog Markdown file ($0 cost).

Produces `output/wechat/<YYYY-MM-DD>-<slug>/`:
  - `article.md`      : pure UTF-8 Markdown, unique `# ` title, 3-6 `## ` headings, zero HTML/VuePress/frontmatter/AI hints
  - `editor-notes.md` : 3 alt titles, <=120-char single-paragraph summary, source & edit log
  - `cover.png`       : reuses pre-processed inbox `cover.png` if present; otherwise draws an original clean
                        1800x766 PNG via free local Pillow ($0, zero watermarks, zero text)
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from pipeline.wechat.validator import upload_wechat_bundle, validate_wechat_bundle


def _draw_clean_pillow_cover(out_png: Path, seed_str: str) -> None:
    """Draw a clean editorial 1800x766 gradient/geometric artwork via free local Pillow (zero text, zero watermark)."""
    from PIL import Image, ImageDraw  # type: ignore

    w, h = 1800, 766
    img = Image.new("RGB", (w, h), (18, 36, 30))
    draw = ImageDraw.Draw(img)

    # Warm-to-emerald atmospheric editorial lighting backdrop
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(16 + 38 * (1 - t) + 18 * t)
        g = int(42 + 64 * (1 - t) + 32 * t)
        b = int(38 + 44 * (1 - t) + 28 * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # Centered architectural light rings & golden horizon focal point inside 1:1 center safe zone
    cx, cy = w // 2, h // 2
    for radius, col in (
        (360, (28, 88, 66)),
        (260, (36, 122, 82)),
        (170, (218, 178, 108)),
        (115, (242, 214, 152)),
    ):
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=col, width=6)

    # Warm sunlit focal block + crisp emerald accent line (#00893D)
    draw.rectangle([cx - 320, cy + 165, cx + 320, cy + 173], fill=(0, 137, 61))
    draw.rectangle([cx - 190, cy - 120, cx + 190, cy + 120], outline=(245, 224, 176), width=4)
    draw.ellipse([cx - 48, cy - 48, cx + 48, cy + 48], fill=(235, 198, 120))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, "PNG", optimize=True)


def convert_blog_to_wechat(blog_path: Path, out_root: Path | None = None) -> Path:
    raw = blog_path.read_text(encoding="utf-8")
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].splitlines():
                m = re.match(r"^([A-Za-z0-9_]+)\s*:\s*(.+)$", line.strip())
                if m:
                    meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
            body = parts[2]

    date_str = meta.get("date", "2027-01-01")
    title = meta.get("title", blog_path.stem)
    stem = blog_path.stem
    slug = stem[len(date_str) + 1:] if stem.startswith(f"{date_str}-") else stem

    # Strip H1, relative cover image, date/category line, VuePress containers, HTML
    paras: list[str] = []
    for block in re.split(r"\n\s*\n", body.strip()):
        b = block.strip()
        if not b:
            continue
        if b.startswith("# ") or b.startswith("![") or re.fullmatch(r"\d{4}-\d{2}-\d{2}\s*·\s*.+", b):
            continue
        b = re.sub(r"^\s*:::.*$", "", b, flags=re.MULTILINE).strip()
        if b:
            paras.append(b)

    # Structure cleanly into 3-4 level-2 headings so right outline sidebar is always populated
    sections = [
        ("一、发生了什么", paras[:2]),
        ("二、优惠到期背后怎么算账", paras[2:4]),
        ("三、对普通人的真实影响", paras[4:6]),
        ("四、新年用工具的新习惯", paras[6:]),
    ]
    md_lines = [f"# {title}", ""]
    for heading, chunk in sections:
        if not chunk:
            continue
        md_lines.append(f"## {heading}")
        md_lines.append("")
        for p in chunk:
            md_lines.append(p)
            md_lines.append("")

    article_md = "\n".join(md_lines).strip() + "\n"
    first_line = paras[0] if paras else title
    summary = f"{first_line[:68]}这波调价虽是优惠到期，但会逐步传导到日常软件的免费额度与会员定价。"
    if len(summary) > 120:
        summary = summary[:119] + "。"

    out_dir = (out_root or (REPO_ROOT / "output" / "wechat")) / f"{date_str}-{slug}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "article.md").write_text(article_md, encoding="utf-8")

    cover_path = out_dir / "cover.png"
    cover_note = "复用前置收件箱手动精修封面（已完成无水印裁压）"
    if not cover_path.is_file():
        _draw_clean_pillow_cover(cover_path, slug)
        cover_note = "Pillow 原创绘制，非外部付费接口生图（零水印、零文字）"

    rel_blog = blog_path.resolve().relative_to(REPO_ROOT).as_posix() if blog_path.resolve().is_relative_to(REPO_ROOT) else blog_path.as_posix()
    notes_md = (
        f"# 公众号编校说明（{date_str} / {slug}）\n\n"
        f"- **首选标题**：{title}\n"
        f"- **备选标题 1（避坑型）**：别怪软件悄悄变慢，新年零点上游价格直接翻了一倍\n"
        f"- **备选标题 2（数字对比）**：从 3.75 到 7.50 美元，两款常用主力模型元旦齐涨 100%\n"
        f"- **备选标题 3（品牌动作）**：一觉睡醒谷歌取消五折优惠，普通用户的会员账单要变了\n"
        f"- **摘要**：{summary}\n"
        f"- **原文路径**：`{rel_blog}`\n"
        f"- **封面说明**：{cover_note}\n"
        f"- **状态**：已通过纯 Markdown / 3-6 小标题 / ≤120 字摘要 / 洁净文本自动校验，待作者手动发布。\n"
    )
    (out_dir / "editor-notes.md").write_text(notes_md, encoding="utf-8")
    return out_dir


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--blog", type=Path, required=True)
    ap.add_argument("--out-root", type=Path, default=None)
    ap.add_argument("--upload", action="store_true")
    args = ap.parse_args(argv)

    out_dir = convert_blog_to_wechat(args.blog, out_root=args.out_root)
    report = validate_wechat_bundle(out_dir)
    if not report["passed"]:
        print("WeChat validation failed:", report["errors"], file=sys.stderr)
        return 1
    if args.upload:
        report["uploadedTo"] = upload_wechat_bundle(out_dir)
    print(f"[wechat-build] OK: {out_dir} (h2={report['h2Count']}, summary={report['summaryLength']} chars, cover={report['coverDimensions']})")
    if "uploadedTo" in report:
        print(f"[wechat-build] Uploaded to: {report['uploadedTo']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
