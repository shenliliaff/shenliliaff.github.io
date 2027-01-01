"""Download Mixkit (free-license) candidate clips for xhs-happywan-price-per-second (r1).

Usage: python fetch-clips-happywan-price-per-second.py
Writes candidate clips + probe metadata to
video/public/media/clips-happywan-price-per-second/r1/candidates.json
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "media" / "clips-happywan-price-per-second" / "r1"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# (local filename, mixkit slug, numeric id) — 全部为 Mixkit 真实素材、避开历史已用 id
TARGETS = [
    ("k01-clapperboard", "using-a-clapperboard-to-start-filming-a-shot", 46353),
    ("k02-money-machine", "close-up-to-a-counting-money-machine", 46980),
    ("k03-camera-talk", "professional-video-camera-on-a-tripod-recording-a-talk", 1512),
    ("k04-camera-lens", "close-up-of-a-professional-camera-lens", 46351),
    ("k05-vlogger", "youtuber-vlogging-in-his-studio", 41272),
]


def download(url: str, dest: Path) -> str:
    subprocess.run(
        [
            "curl.exe", "-s", "-L", "--fail", "-o", str(dest), url,
            "-H", f"User-Agent: {UA}",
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
        "durationSeconds": round(float(info["format"]["duration"]), 3),
    }


def page_title(page_url: str) -> str:
    req = urllib.request.Request(page_url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        html = resp.read().decode("utf-8", errors="replace")
    start = html.find("<title>")
    end = html.find("</title>", start)
    return html[start + 7:end].strip() if start >= 0 and end > start else ""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = OUT_DIR / "candidates.json"
    known: dict[str, dict] = {}
    if manifest.exists():
        known = {c["file"]: c for c in json.loads(manifest.read_text(encoding="utf-8")).get("clips", [])}
    clips = []
    for fname, slug, vid in TARGETS:
        page_url = f"https://mixkit.co/free-stock-video/{slug}-{vid}/"
        dest = OUT_DIR / f"{fname}.mp4"
        if dest.name in known and dest.exists() and dest.stat().st_size == known[dest.name]["bytes"]:
            clips.append(known[dest.name])
            print(f"[keep] {fname} {known[dest.name]['width']}x{known[dest.name]['height']} "
                  f"{known[dest.name]['durationSeconds']}s", flush=True)
            continue
        meta = None
        dl_url = None
        for quality in ("1080", "720", "4k"):
            candidate = f"https://assets.mixkit.co/videos/{vid}/{vid}-{quality}.mp4"
            try:
                download(candidate, dest)
            except subprocess.CalledProcessError:
                continue
            dl_url = candidate
            meta = probe(dest)
            break
        if meta is None:
            print(f"[skip] {fname}: no downloadable asset for id {vid}", flush=True)
            continue
        title = page_title(page_url)
        sha = hashlib.sha256(dest.read_bytes()).hexdigest()
        entry = {
            "file": dest.name,
            "slug": slug,
            "mixkitId": vid,
            "pageUrl": page_url,
            "downloadUrl": dl_url,
            "title": title,
            "license": "Mixkit Free License",
            "bytes": dest.stat().st_size,
            "sha256": sha,
            "width": meta["width"],
            "height": meta["height"],
            "fps": meta["fps"],
            "durationSeconds": meta["durationSeconds"],
        }
        clips.append(entry)
        print(f"[new] {fname} {meta['width']}x{meta['height']} {meta['durationSeconds']}s "
              f"{title}", flush=True)
    json.dump({"batch": "r1", "clips": clips}, manifest.open("w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"Wrote {manifest} ({len(clips)} clips)", flush=True)


if __name__ == "__main__":
    main()
