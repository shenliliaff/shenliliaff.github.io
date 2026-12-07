"""Download Mixkit (free-license) candidate clips for xhs-tencent-ai-quota-apology (r1).

Usage: python fetch-clips-tencent-ai-quota-apology.py
Writes candidate clips + probe metadata to
video/public/media/clips-tencent-ai-quota-apology/r1/candidates.json
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "media" / "clips-tencent-ai-quota-apology" / "r1"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# (local filename, mixkit slug, numeric id)
TARGETS = [
    ("k01-vertical-hands-work", "vertical-close-up-of-hands-at-work", 101542),
    ("k02-woman-office", "professional-woman-working-in-an-office", 42664),
    ("k03-screen-in-glasses", "reflection-of-a-screen-in-glasses", 221),
    ("k04-desk-phone", "programmer-using-his-cell-phone-while-working-at-his-desk", 41638),
    ("k05-woman-typing-phone", "woman-typing-on-her-cell-phone", 43270),
    ("k06-server-racks-lights", "close-up-of-server-racks-lights", 23215),
    ("k07-large-servers", "large-servers-in-a-datacenter", 20822),
    ("k08-brainstorm-table", "brainstorming-over-the-meeting-table", 46680),
    ("k09-work-meeting-table", "people-having-a-work-meeting-around-a-table", 4547),
    ("k10-overtime-office", "exhausted-man-working-in-an-office-overtime", 39854),
    ("k11-young-woman-workplace", "young-woman-focused-at-modern-workplace", 101540),
    ("k12-coworkers-project", "coworkers-working-in-a-project-in-a-meeting", 33407),
    ("k13-server-room-slow", "slow-shot-of-a-server-room", 7892),
    ("k14-rack-hallway", "long-server-rack-hallway", 23216),
    ("k15-fiber-optics", "close-up-of-fiber-optics-in-a-server-room", 47050),
    ("k16-scrolling-phone", "young-man-sitting-scrolling-on-his-cell-phone", 4801),
    ("k17-typing-laptop", "typing-on-a-laptop", 242),
    ("k18-late-evening-office", "lawyers-talk-with-client-in-late-evening-office", 15858),
    ("k19-highrise-silhouette", "silhouette-of-business-people-talking-by-highrise-window", 13218),
    ("k20-girl-computer", "hands-of-a-girl-working-on-a-computer", 4938),
    ("k21-office-typing-devices", "office-workers-hands-typing-on-their-devices", 4835),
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
