"""Download fresh Mixkit (free-license) clips for the 2026-12-30 four-track batch."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

BATCHES = {
    "xhs": (
        "xiaoyuan-invite-code",
        [
            ("c1-courier-pizza", "courier-man-in-yellow-uniform-drops-the-pizza-boxes-on", 13091),
            ("c2-desk-phone", "hands-using-mobile-phone-on-the-desk", 14101),
            ("c3-cafe-counter", "two-girls-choosing-at-the-counter-in-a-coffee-shop", 41229),
            ("c4-eat-takeout", "man-eats-take-out-food-at-desk-in-minimal-office", 13235),
        ],
    ),
    "dy": (
        "google-gemini-code-theft-dy",
        [
            ("c1-padlocked-door", "man-tries-to-open-a-padlocked-wooden-door", 35896),
            ("c2-code-reflection", "computer-code-reflection", 22923),
            ("c3-late-businessman", "focused-businessman-working-late-at-night", 24344),
            ("c4-unlock-phone", "unlocking-phone-and-typing", 17585),
        ],
    ),
    "bili": (
        "huang-nvidia-customers-leave-bili",
        [
            ("c1-server-team", "engineer-team-working-in-a-server-room", 23158),
            ("c2-factory-conveyor", "conveyor-inside-a-factory", 21797),
            ("c3-microchips", "closeup-video-of-a-hardware-microchips", 1136),
            ("c4-business-graphs", "business-man-exposing-graphs", 42648),
        ],
    ),
}


def download(url: str, dest: Path) -> None:
    subprocess.run(
        ["curl.exe", "-s", "-L", "--fail", "--max-time", "60", "-o", str(dest), url,
         "-H", f"User-Agent: {UA}", "-H", "Referer: https://mixkit.co/"],
        check=True, timeout=90,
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
    try:
        req = urllib.request.Request(page_url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=40) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        start, end = html.find("<title>"), html.find("</title>")
        return html[start + 7:end].strip() if start >= 0 and end > start else ""
    except Exception:
        return ""


def main() -> None:
    key = sys.argv[1]
    clip_dir, targets = BATCHES[key]
    out_dir = ROOT / "public" / "media" / f"clips-{clip_dir}" / "r1"
    out_dir.mkdir(parents=True, exist_ok=True)
    clips = []
    for fname, slug, vid in targets:
        page_url = f"https://mixkit.co/free-stock-video/{slug}-{vid}/"
        dest = out_dir / f"{fname}.mp4"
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
        sha = hashlib.sha256(dest.read_bytes()).hexdigest()
        entry = {
            "file": dest.name, "slug": slug, "mixkitId": vid, "pageUrl": page_url,
            "downloadUrl": dl_url, "title": page_title(page_url),
            "width": meta["width"], "height": meta["height"], "fps": meta["fps"],
            "durationSeconds": meta["durationSeconds"], "sha256": sha,
        }
        clips.append(entry)
        print(json.dumps(entry, ensure_ascii=False), flush=True)
    (out_dir / "candidates.json").write_text(
        json.dumps(clips, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[done:{key}] {len(clips)}/{len(targets)} clips -> {out_dir}", flush=True)


if __name__ == "__main__":
    main()
