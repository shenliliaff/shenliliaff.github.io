"""Download Mixkit (free-license) candidate clips for xhs-ai-glasses-always-watching (r1).

Usage: .venv/Scripts/python.exe video/scripts/fetch-clips-ai-glasses-always-watching.py
Writes candidate clips + probe metadata to
video/public/media/clips-ai-glasses-always-watching/r1/candidates.json
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "media" / "clips-ai-glasses-always-watching" / "r1"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# 本批次全新素材，slug/id 均来自 mixkit.co 搜索页真实链接，且未出现在历史清单中
TARGETS = [
    ("c1-glasses-screen-reflection", "screen-information-reflects-on-a-womans-glasses", 14771),
    ("c2-restaurant-customers", "customers-in-a-minimalist-style-restaurant", 4385),
    ("c3-shelf-glance", "a-young-woman-scans-the-library-shelf-and-then-picks", 50718),
    ("c4-phone-closeup", "close-up-of-a-woman-using-a-smartphone", 47002),
]


def download(url: str, dest: Path) -> None:
    subprocess.run(
        ["curl.exe", "-s", "-L", "--fail", "-o", str(dest), url,
         "-H", f"User-Agent: {UA}", "-H", "Referer: https://mixkit.co/"],
        check=True, timeout=300,
    )


def probe(dest: Path) -> dict:
    out = subprocess.check_output(
        [str(FFPROBE), "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate:format=duration",
         "-of", "json", str(dest)], text=True,
    )
    info = json.loads(out)
    s = info["streams"][0]
    return {
        "width": s.get("width"), "height": s.get("height"), "fps": s.get("r_frame_rate"),
        "durationSeconds": round(float(info["format"]["duration"]), 3),
    }


def page_title(page_url: str) -> str:
    req = urllib.request.Request(page_url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        html = resp.read().decode("utf-8", errors="replace")
    start, end = html.find("<title>"), html.find("</title>")
    return html[start + 7:end].strip() if start >= 0 and end > start else ""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clips = []
    for fname, slug, vid in TARGETS:
        page_url = f"https://mixkit.co/free-stock-video/{slug}-{vid}/"
        dest = OUT_DIR / f"{fname}.mp4"
        meta, dl_url = None, None
        for quality in ("1080", "720", "4k"):
            candidate = f"https://assets.mixkit.co/videos/{vid}/{vid}-{quality}.mp4"
            try:
                download(candidate, dest)
            except subprocess.CalledProcessError:
                continue
            dl_url, meta = candidate, probe(dest)
            break
        if meta is None:
            print(f"[skip] {fname}: no downloadable asset for id {vid}", flush=True)
            continue
        entry = {
            "file": dest.name, "slug": slug, "mixkitId": vid, "pageUrl": page_url,
            "downloadUrl": dl_url, "title": page_title(page_url),
            "license": "Mixkit Free License", "bytes": dest.stat().st_size,
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
            **meta,
        }
        clips.append(entry)
        print(f"[new] {fname} {meta['width']}x{meta['height']} {meta['durationSeconds']}s "
              f"{entry['title']}", flush=True)
    manifest = OUT_DIR / "candidates.json"
    json.dump({"batch": "r1", "clips": clips}, manifest.open("w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"Wrote {manifest} ({len(clips)} clips)", flush=True)


if __name__ == "__main__":
    main()
