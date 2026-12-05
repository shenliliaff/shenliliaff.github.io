"""Download Mixkit (free-license) clips for xhs-cheap-api-scam (r1) and write sources.json.

Usage: python fetch-clips-cheap-api-scam.py
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "media" / "clips-cheap-api-scam" / "r1"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

# (local filename, page url, download url)
TARGETS = [
    ("c1-editing.mp4", "https://mixkit.co/free-stock-video/boy-editing-a-video-on-a-computer-44071/", "https://assets.mixkit.co/videos/44071/44071-1080.mp4"),
    ("c2-phone.mp4", "https://mixkit.co/free-stock-video/hands-shown-texting-on-a-smartphone-144/", "https://assets.mixkit.co/videos/144/144-1080.mp4"),
    ("c3-money.mp4", "https://mixkit.co/free-stock-video/man-counting-a-wad-of-bills-seen-very-closely-18296/", "https://assets.mixkit.co/videos/18296/18296-1080.mp4"),
    ("c4-server.mp4", "https://mixkit.co/free-stock-video/bluish-data-center-hallway-23282/", "https://assets.mixkit.co/videos/23282/23282-720.mp4"),
    ("c5-papers.mp4", "https://mixkit.co/free-stock-video/close-up-of-a-tall-stack-of-papers-on-a-45923/", "https://assets.mixkit.co/videos/45923/45923-720.mp4"),
]


def download(url: str, dest: Path) -> str:
    subprocess.run(
        [
            "curl.exe", "-s", "-L", "--fail", "-o", str(dest), url,
            "-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "-H", "Referer: https://mixkit.co/",
        ],
        check=True,
        timeout=300,
    )
    return hashlib.sha256(dest.read_bytes()).hexdigest()


def probe(dest: Path) -> dict:
    out = subprocess.check_output(
        [
            str(FFPROBE), "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate:format=duration",
            "-of", "json", str(dest),
        ],
        text=True,
    )
    info = json.loads(out)
    s = info["streams"][0]
    return {
        "width": s.get("width"),
        "height": s.get("height"),
        "fps": s.get("r_frame_rate"),
        "durationSeconds": float(info["format"]["duration"]),
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clips = []
    for fname, page_url, dl_url in TARGETS:
        dest = OUT_DIR / fname
        print(f"[download] {fname} <- {dl_url}", flush=True)
        sha = download(dl_url, dest)
        meta = probe(dest)
        clips.append({
            "file": fname,
            "pageUrl": page_url,
            "downloadUrl": dl_url,
            "sha256": sha,
            **meta,
        })
        print(f"   {dest.stat().st_size} bytes  {meta['width']}x{meta['height']}  {meta['durationSeconds']:.2f}s  sha256={sha[:16]}...", flush=True)

    manifest = {
        "license": "Mixkit Free License",
        "licenseUrl": "https://mixkit.co/license/",
        "clips": clips,
    }
    (OUT_DIR / "sources.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", OUT_DIR / "sources.json")


if __name__ == "__main__":
    main()
