#!/usr/bin/env python3
"""Phase 0 baseline & cross-platform environment audit for fengsKB.

Pure Python 3.9+ standard library. Reports:
  1. Host OS/arch and available toolchain binaries (node, pnpm, python3, ffmpeg, ffprobe, chrome, rclone, gh)
  2. Key Python package availability (Pillow, edge_tts, requests)
  3. Repository baseline metrics (blogs, hot-ranking size/items, covers, duplicated slug scripts, dist pages)

Usage:
    python3 scripts/phase0-check.py [--json] [--write-baseline <path>]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "video" / "scripts"))

import platform_utils  # noqa: E402


def _cmd_version(cmd: list[str]) -> str | None:
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=10)
        return out.strip().splitlines()[0] if out.strip() else ""
    except Exception:
        return None


def _check_bin(name: str, version_arg: str = "--version") -> dict:
    hit = shutil.which(name)
    if not hit:
        for extra in ("/opt/homebrew/bin", "/usr/local/bin"):
            cand = Path(extra) / name
            if cand.is_file():
                hit = str(cand)
                break
    return {
        "found": bool(hit),
        "path": hit,
        "version": _cmd_version([hit, version_arg]) if hit else None,
    }


def _check_media_tool(fn) -> dict:
    try:
        p = fn()
        return {"found": True, "path": str(p)}
    except FileNotFoundError as exc:
        return {"found": False, "path": None, "detail": str(exc)}


def _dir_stats(directory: Path, suffix: str | None = None) -> dict:
    if not directory.is_dir():
        return {"exists": False, "count": 0, "bytes": 0}
    count = 0
    total_bytes = 0
    for item in directory.rglob("*"):
        if item.is_file():
            if suffix and item.suffix.lower() != suffix.lower():
                continue
            count += 1
            total_bytes += item.stat().st_size
    return {"exists": True, "count": count, "bytes": total_bytes, "mb": round(total_bytes / (1024 * 1024), 2)}


def collect_report() -> dict:
    hot_dir = REPO_ROOT / "data" / "hot"
    hot_file = REPO_ROOT / "docs" / ".vuepress" / "data" / "hot-ranking.ts"
    if hot_dir.is_dir() and list(hot_dir.glob("*.json")):
        hot_files = sorted(hot_dir.glob("*.json"))
        hot_bytes = sum(p.stat().st_size for p in hot_files)
        hot_items = sum(len(json.loads(p.read_text(encoding="utf-8"))) for p in hot_files)
    else:
        hot_bytes = hot_file.stat().st_size if hot_file.is_file() else 0
        hot_text = hot_file.read_text(encoding="utf-8") if hot_file.is_file() else ""
        hot_items = len(re.findall(r'^\s*id:\s*"', hot_text, flags=re.MULTILINE))

    blog_dir = REPO_ROOT / "docs" / "blog"
    blog_posts = [
        p for p in blog_dir.glob("*.md")
        if p.name != "README.md" and not p.name.startswith("_")
    ] if blog_dir.is_dir() else []

    video_scripts_dir = REPO_ROOT / "video" / "scripts"
    all_video_scripts = list(video_scripts_dir.iterdir()) if video_scripts_dir.is_dir() else []
    fetch_clip_scripts = [p for p in all_video_scripts if p.name.startswith("fetch-clips-") and p.suffix == ".py"]
    gen_bgm_scripts = [p for p in all_video_scripts if p.name.startswith("generate-bgm-") and p.suffix == ".py"]
    platform_jsons = [
        p for p in all_video_scripts
        if p.suffix == ".json" and p.name.startswith(("xhs-", "dy-", "bili-"))
    ]

    return {
        "host": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": sys.version.split()[0],
            "python_executable": sys.executable,
        },
        "tools": {
            "node": _check_bin("node", "-v"),
            "pnpm": _check_bin("pnpm", "-v"),
            "npm": _check_bin("npm", "-v"),
            "ffmpeg": _check_media_tool(platform_utils.find_ffmpeg),
            "ffprobe": _check_media_tool(platform_utils.find_ffprobe),
            "chrome": _check_media_tool(platform_utils.find_chrome),
            "rclone": _check_bin("rclone", "version"),
            "gh": _check_bin("gh", "--version"),
        },
        "python_packages": {
            pkg: importlib.util.find_spec(mod) is not None
            for pkg, mod in (("Pillow", "PIL"), ("edge-tts", "edge_tts"), ("requests", "requests"))
        },
        "baseline": {
            "blog_posts": len(blog_posts),
            "hot_ranking_bytes": hot_bytes,
            "hot_ranking_mb": round(hot_bytes / (1024 * 1024), 2),
            "hot_ranking_items": hot_items,
            "covers": _dir_stats(REPO_ROOT / "docs" / ".vuepress" / "public" / "covers"),
            "dist_html": _dir_stats(REPO_ROOT / "docs" / ".vuepress" / "dist", suffix=".html"),
            "video_scripts": {
                "total_files": len(all_video_scripts),
                "fetch_clips_py": len(fetch_clip_scripts),
                "generate_bgm_py": len(gen_bgm_scripts),
                "platform_script_jsons": len(platform_jsons),
            },
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="Print JSON output")
    ap.add_argument("--write-baseline", type=Path, help="Write JSON report to a file")
    args = ap.parse_args()

    report = collect_report()
    if args.write_baseline:
        args.write_baseline.parent.mkdir(parents=True, exist_ok=True)
        args.write_baseline.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    h = report["host"]
    print(f"Host: {h['system']} {h['release']} ({h['machine']}) | Python {h['python']}")
    print("\nTools:")
    for name, info in report["tools"].items():
        status = "OK" if info["found"] else "MISSING"
        extra = info.get("version") or info.get("path") or ""
        print(f"  - {name:8s}: {status:7s} {extra}")
    print("\nPython packages:")
    for pkg, ok in report["python_packages"].items():
        print(f"  - {pkg:10s}: {'OK' if ok else 'MISSING'}")
    b = report["baseline"]
    print("\nRepository baseline:")
    print(f"  - Blog posts        : {b['blog_posts']}")
    print(f"  - hot-ranking.ts    : {b['hot_ranking_mb']} MB ({b['hot_ranking_items']} items)")
    print(f"  - Covers            : {b['covers']['count']} files ({b['covers']['mb']} MB)")
    print(f"  - Built dist HTML   : {b['dist_html']['count']} files (exists={b['dist_html']['exists']})")
    vs = b["video_scripts"]
    print(
        f"  - video/scripts     : {vs['total_files']} total "
        f"(fetch-clips={vs['fetch_clips_py']}, generate-bgm={vs['generate_bgm_py']}, "
        f"platform-jsons={vs['platform_script_jsons']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
