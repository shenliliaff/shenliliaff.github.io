"""Download Mixkit (free-license) candidate clips for xhs-zhongnanshan-ai-clone (r1).

Usage: python fetch-clips-zhongnanshan-ai-clone.py
Writes candidate clips + probe metadata to video/public/media/clips-zhongnanshan-ai-clone/r1/candidates.json
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "media" / "clips-zhongnanshan-ai-clone" / "r1"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# (local filename, mixkit slug, numeric id)
TARGETS = [
    ("k01-conference-audience", "listening-and-applauding-in-the-conference", 24214),
    ("k02-conference-speaker", "woman-giving-a-talk-in-front-of-an-audience", 23292),
    ("k03-phone-night", "hands-texting-on-a-mobile-phone-at-night", 14669),
    ("k04-phone-texting", "happy-man-texting-on-his-smartphone", 41174),
    ("k05-doctor-patient", "doctor-talking-with-a-sick-man", 5959),
    ("k06-doctor-heartbeat", "doctor-listening-to-a-heartbeat-at-hospital", 6562),
    ("k07-family-video-call", "family-making-a-video-call-on-smartphone", 4523),
    ("k08-mother-daughter-call", "mother-and-daughter-having-a-video-call", 40429),
    ("k09-apartment-call", "man-in-his-apartment-during-a-phone-call", 39803),
    ("k10-laughing-call", "young-happy-woman-laughing-during-a-phone-call", 39791),
    ("k11-grandparents-letter", "grandparents-reading-a-letter-from-their-family", 21674),
    ("k12-old-couple-tv", "old-couple-watching-a-tv-comedy-show", 21638),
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
    clips = []
    for fname, slug, vid in TARGETS:
        page_url = f"https://mixkit.co/free-stock-video/{slug}-{vid}/"
        dest = OUT_DIR / f"{fname}.mp4"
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
        clips.append({
            "file": dest.name,
            "id": vid,
            "slug": slug,
            "pageTitle": page_title(page_url),
            "pageUrl": page_url,
            "downloadUrl": dl_url,
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
            "bytes": dest.stat().st_size,
            **meta,
        })
        print(
            f"[ok] {fname} {meta['width']}x{meta['height']} {meta['durationSeconds']}s "
            f"{dest.stat().st_size} bytes",
            flush=True,
        )
        (OUT_DIR / "candidates.json").write_text(
            json.dumps({"license": "Mixkit Free License", "clips": clips}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print("wrote", OUT_DIR / "candidates.json")


if __name__ == "__main__":
    main()
