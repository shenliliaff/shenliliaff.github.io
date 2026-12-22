"""Generate 3 cover A/B candidates from a rendered video (frame=30 etc.).

Usage:
    .venv/Scripts/python.exe video/scripts/cover-ab.py \
        --video video/out/<date>-xhs-<slug>.mp4 \
        --frames 30 90 \
        --out-dir video/out/_tmp_<slug>-frames

Candidates are temporary files for human review only. Keep total images <= 10
per batch and delete the directory before delivery (see xhs-video-generator SKILL).
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffmpeg.exe"


def extract(video: Path, frame: int, dest: Path) -> None:
    subprocess.run(
        [str(FFMPEG), "-y", "-loglevel", "error", "-i", str(video),
         "-vf", f"select=eq(n\\,{frame})", "-frames:v", "1", str(dest)],
        check=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video", required=True)
    ap.add_argument("--frames", nargs="+", type=int, default=[30, 90])
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    video = Path(args.video)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for f in args.frames:
        dest = out_dir / f"cover-frame-{f}.png"
        extract(video, f, dest)
        results.append({"frame": f, "path": str(dest)})
    (out_dir / "candidates.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
