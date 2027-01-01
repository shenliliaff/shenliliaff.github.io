"""Download Mixkit (free-license) candidate clips for xhs-google-1b-fine-kids-ai (r1)."""
from __future__ import annotations

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "media" / "clips-google-1b-fine-kids-ai" / "r1"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

TARGETS = [
    ("c1-girls-phone", "little-girls-having-fun-with-a-smartphone", 47230),
    ("c2-mom-daughter", "mother-helping-her-daughter-with-online-homework", 48690),
    ("c3-classroom", "classroom-with-children-raising-their-hands", 35954),
    ("c4-boy-study", "concentrated-boy-studying-at-home", 4761),
    ("c5-girl-laptop", "little-girl-doing-homework-on-a-laptop", 4757),
    ("c6-kids-tablet", "children-playing-with-a-tablet", 11672),
]


def download(url: str, dest: Path) -> None:
    subprocess.run(
        ["curl.exe", "-s", "-L", "--fail", "--max-time", "90", "-o", str(dest), url,
         "-H", f"User-Agent: {UA}", "-H", "Referer: https://mixkit.co/"],
        check=True, timeout=120,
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
        sha = hashlib.sha256(dest.read_bytes()).hexdigest()
        entry = {
            "file": dest.name, "slug": slug, "mixkitId": vid, "pageUrl": page_url,
            "downloadUrl": dl_url, "title": page_title(page_url),
            "width": meta["width"], "height": meta["height"], "fps": meta["fps"],
            "durationSeconds": meta["durationSeconds"], "sha256": sha,
        }
        clips.append(entry)
        print(json.dumps(entry, ensure_ascii=False), flush=True)
    (OUT_DIR / "candidates.json").write_text(
        json.dumps(clips, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[done] {len(clips)}/{len(TARGETS)} clips -> {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
