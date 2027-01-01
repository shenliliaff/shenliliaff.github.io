#!/usr/bin/env python3
"""Scan docs/blog/ within the 24-hour 08:15 Asia/Shanghai window AND run full 4-dimensional
autonomous platform selection (WeChat / XHS / Douyin / Bilibili).

Usage:
    python3 scripts/select-daily-candidates.py
    python3 scripts/select-daily-candidates.py --now 2027-01-01T08:15:00+08:00
    python3 scripts/select-daily-candidates.py --now 2027-01-01T23:00:00+08:00 --out output/four-track-selection.json
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
BLOG_DIR = REPO_ROOT / "docs" / "blog"
CST = timezone(timedelta(hours=8))

RISK_KEYWORDS = (
    "国会", "参议院", "众议院", "总统", "法案", "制裁",
    "抗癌", "治疗", "处方药", "临床治愈",
    "刑事", "判刑", "诈骗罪", "起诉", "民警", "警察",
    "爆仓", "炒币", "合约杠杆",
)

WALLET_FAMILY_KWS = ("涨价", "翻倍", "免费", "额度", "会员", "账单", "付款", "支付", "下单", "钱包", "省钱", "老人", "手机", "骗", "快递", "外卖", "打折", "五折")
BRAND_ANCHOR_KWS = ("谷歌", "Google", "京东", "微信", "腾讯", "字节", "豆包", "阿里", "华为", "苹果", "Apple", "特斯拉", "Tesla", "OpenAI", "ChatGPT", "Claude", "马斯克", "黄仁勋", "英伟达", "DeepSeek", "Kimi")
SOCIAL_CURRENCY_KWS = ("翻倍", "100%", "涨价", "防骗", "被偷", "被封", "删干净", "第一单", "自动", "秘密", "真相", "坑", "醒来", "悄悄")
DEEP_BILI_KWS = ("定价", "词元", "API", "架构", "成本", "算账", "财报", "算力", "芯片", "数据", "比例", "模型", "缓存")
DY_PUNCH_KWS = ("涨价", "翻倍", "100%", "第一单", "被封", "被偷", "骗", "坑", "竟然", "悄悄", "不敢")


def parse_frontmatter_and_lead(md_text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    body = md_text
    if md_text.startswith("---"):
        parts = md_text.split("---", 2)
        if len(parts) == 3:
            fm, body = parts[1], parts[2]
            for line in fm.splitlines():
                m = re.match(r"^([A-Za-z0-9_]+)\s*:\s*(.+)$", line.strip())
                if m:
                    key, val = m.group(1), m.group(2).strip().strip('"').strip("'")
                    meta[key] = val

    paragraphs: list[str] = []
    for block in re.split(r"\n\s*\n", body.strip()):
        cleaned = block.strip()
        if not cleaned or cleaned.startswith("#") or cleaned.startswith("![") or cleaned.startswith(">"):
            continue
        paragraphs.append(re.sub(r"\s+", " ", cleaned))
        if len(paragraphs) >= 2:
            break
    lead = " ".join(paragraphs)[:260]
    return meta, lead


def _count_hits(text: str, keywords: tuple[str, ...]) -> int:
    return sum(1 for kw in keywords if kw.lower() in text.lower())


def score_candidate(title: str, text: str, risk_hits: list[str]) -> dict:
    """Compute 4-dimensional scores (each 1-5) matching the 08:15 four-track rubric."""
    combined = f"{title}\n{text}"
    rel_hits = _count_hits(combined, WALLET_FAMILY_KWS)
    brand_hits = _count_hits(combined, BRAND_ANCHOR_KWS)
    social_hits = _count_hits(combined, SOCIAL_CURRENCY_KWS)
    deep_hits = _count_hits(combined, DEEP_BILI_KWS)
    dy_hits = _count_hits(combined, DY_PUNCH_KWS)

    relevance_3s = min(5, 2 + rel_hits)
    brand_anchor = min(5, 2 + brand_hits)
    social_currency = min(5, 2 + social_hits)
    safety = max(1, 5 - len(risk_hits) * 2)
    total = relevance_3s + brand_anchor + social_currency + safety

    # Platform-specific affinity bonuses (breaks ties meaningfully across 4 tracks)
    wechat_score = total + min(2, deep_hits // 2)
    xhs_score = relevance_3s * 2 + social_currency + safety + (1 if any(k in combined for k in ("第一单", "支付", "外卖", "老人", "手机", "省钱")) else 0)
    dy_score = social_currency * 2 + min(5, 2 + dy_hits) + brand_anchor + safety
    bili_score = min(5, 2 + deep_hits) * 2 + brand_anchor + relevance_3s + safety

    return {
        "relevance3s": relevance_3s,
        "brandAnchor": brand_anchor,
        "socialCurrency": social_currency,
        "safety": safety,
        "total": total,
        "platformFit": {
            "wechat": wechat_score,
            "xhs": xhs_score,
            "dy": dy_score,
            "bili": bili_score,
        },
    }


TRACK_QUALITY_GATES: dict[str, dict[str, int]] = {
    "wechat": {"minTotal": 13, "minSafety": 3, "minRelevance": 3, "minFit": 14},
    "xhs": {"minTotal": 13, "minSafety": 3, "minRelevance": 3, "minFit": 14},
    "dy": {"minTotal": 13, "minSafety": 3, "minRelevance": 3, "minFit": 15},
    "bili": {"minTotal": 13, "minSafety": 3, "minRelevance": 3, "minFit": 14},
}


def assign_four_tracks(pool: list[dict]) -> tuple[dict[str, dict | None], dict[str, str]]:
    """Select ONLY tracks that genuinely clear quality gates (0-4 tracks; never force-fill)."""
    selected: dict[str, dict | None] = {"wechat": None, "xhs": None, "dy": None, "bili": None}
    skipped: dict[str, str] = {}

    if not pool:
        for track in ("wechat", "xhs", "dy", "bili"):
            skipped[track] = "24 小时选题窗内无新稿件，遵循「值得出再出」原则跳过本轨，不硬凑旧稿。"
        return selected, skipped

    def pick(track: str, reason_tpl: str, prefer_unused: set[str] | None = None) -> dict | None:
        gate = TRACK_QUALITY_GATES[track]
        eligible = [
            c for c in pool
            if c["scores"]["total"] >= gate["minTotal"]
            and c["scores"]["safety"] >= gate["minSafety"]
            and c["scores"]["relevance3s"] >= gate["minRelevance"]
            and c["scores"]["platformFit"][track] >= gate["minFit"]
        ]
        if not eligible:
            best = max(pool, key=lambda c: c["scores"]["platformFit"][track])
            skipped[track] = (
                f"窗口内无稿件达到本轨门槛（最高适配分 {best['scores']['platformFit'][track]}/{gate['minFit']}，"
                f"总分 {best['scores']['total']}/{gate['minTotal']}，安全度 {best['scores']['safety']}/{gate['minSafety']}），"
                "宁缺毋滥跳过本轨。"
            )
            return None

        ranked = sorted(
            eligible,
            key=lambda c: (
                c["scores"]["platformFit"][track] + (1 if prefer_unused and c["slug"] not in prefer_unused else 0),
                c["scores"]["safety"],
                c["publishedAt"],
            ),
            reverse=True,
        )
        top = ranked[0]
        return {
            "slug": top["slug"],
            "path": top["path"],
            "title": top["title"],
            "date": top["date"],
            "trackScore": top["scores"]["platformFit"][track],
            "scores": top["scores"],
            "needsDesensitize": top["needsDesensitize"],
            "riskKeywords": top["riskKeywords"],
            "reason": reason_tpl.format(
                title=top["title"],
                total=top["scores"]["total"],
                rel=top["scores"]["relevance3s"],
                safe=top["scores"]["safety"],
            ),
        }

    used: set[str] = set()
    wc = pick("wechat", "达到公众号深度门槛（总分 {total}/20，安全度 {safe}/5），值得出：《{title}》")
    if wc:
        selected["wechat"] = wc
        used.add(wc["slug"])

    xhs = pick("xhs", "钱包/生活场景 3 秒相关性达标（{rel}/5，安全度 {safe}/5），值得出小红书：《{title}》", prefer_unused=used)
    if xhs:
        selected["xhs"] = xhs
        used.add(xhs["slug"])

    dy = pick("dy", "反差数字与 2 秒防坑钩子达标（总分 {total}/20），值得出抖音：《{title}》")
    if dy:
        selected["dy"] = dy

    bili = pick("bili", "信息密度与「为什么/怎么算」深度达标（总分 {total}/20），值得出 B 站：《{title}》")
    if bili:
        selected["bili"] = bili

    return selected, skipped


def scan_window(now_cst: datetime, window_hours: int = 24, blog_dir: Path = BLOG_DIR) -> dict:
    end_dt = now_cst.astimezone(CST)
    start_dt = end_dt - timedelta(hours=window_hours)

    candidates: list[dict] = []

    for md_path in sorted(blog_dir.glob("*.md"), reverse=True):
        if md_path.name.endswith("-monthly-review.md"):
            continue
        text = md_path.read_text(encoding="utf-8")
        meta, lead = parse_frontmatter_and_lead(text)
        date_str = meta.get("date", "")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
            continue
        written_at = meta.get("writtenAt", "08:00")
        if not re.fullmatch(r"\d{2}:\d{2}", written_at):
            written_at = "08:00"
        pub_dt = datetime.fromisoformat(f"{date_str}T{written_at}:00+08:00")

        slug = md_path.stem
        if slug.startswith(f"{date_str}-"):
            slug = slug[len(date_str) + 1:]

        title = meta.get("title", md_path.stem)
        risk_hits = [kw for kw in RISK_KEYWORDS if kw in text]
        entry = {
            "path": md_path.relative_to(REPO_ROOT).as_posix() if md_path.is_relative_to(REPO_ROOT) else str(md_path),
            "slug": slug,
            "title": title,
            "date": date_str,
            "writtenAt": written_at,
            "publishedAt": pub_dt.isoformat(),
            "lead": lead,
            "riskKeywords": risk_hits,
            "needsDesensitize": len(risk_hits) > 0,
            "scores": score_candidate(title, text, risk_hits),
        }
        if start_dt <= pub_dt <= end_dt:
            candidates.append(entry)

    candidates.sort(key=lambda x: x["scores"]["total"], reverse=True)
    assignments, skipped = assign_four_tracks(candidates)
    active_tracks = [k for k, v in assignments.items() if v is not None]

    return {
        "today": end_dt.strftime("%Y-%m-%d"),
        "windowStart": start_dt.isoformat(),
        "windowEnd": end_dt.isoformat(),
        "windowCount": len(candidates),
        "emptyWindow": len(candidates) == 0,
        "retryHint": "窗口暂无文章，若当前早于 08:30 请延至 08:30 后复查一次；仍无则今日零产出" if not candidates else "",
        "policy": "quality_first_selective_0_to_4_tracks",
        "selectedTracks": active_tracks,
        "selectedTracksCount": len(active_tracks),
        "skippedTracks": skipped,
        "candidates": candidates,
        "fourTrackSelection": assignments,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--now", default="", help="Override current Asia/Shanghai ISO timestamp")
    ap.add_argument("--window-hours", type=int, default=24)
    ap.add_argument("--blog-dir", type=Path, default=BLOG_DIR)
    ap.add_argument("--out", type=Path, default=None, help="Optional JSON output file")
    args = ap.parse_args(argv)

    now_cst = datetime.fromisoformat(args.now) if args.now else datetime.now(CST)
    report = scan_window(now_cst, window_hours=args.window_hours, blog_dir=args.blog_dir)
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
