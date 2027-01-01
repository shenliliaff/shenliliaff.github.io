"""Generate cover A/B candidates from a rendered video (frame=30 etc.).

Usage:
    python3 video/scripts/cover-ab.py \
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

from platform_utils import find_ffmpeg, find_ffprobe

ROOT = Path(__file__).resolve().parent.parent


def probe_fps(video: Path, fallback: float = 30.0) -> float:
    try:
        raw = subprocess.check_output(
            [str(find_ffprobe()), "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=avg_frame_rate",
             "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
            text=True,
        ).strip()
        if "/" in raw:
            num, den = raw.split("/", 1)
            val = float(num) / float(den)
            return val if val > 0 else fallback
        val = float(raw)
        return val if val > 0 else fallback
    except Exception:
        return fallback


def extract(video: Path, frame: int, dest: Path, fps: float) -> None:
    at_sec = max(0.0, frame / fps)
    subprocess.run(
        [str(find_ffmpeg()), "-y", "-loglevel", "error",
         "-ss", f"{at_sec:.3f}", "-i", str(video),
         "-frames:v", "1", str(dest)],
        check=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video", required=True)
    ap.add_argument("--frames", nargs="+", type=int, default=[30, 90])
    ap.add_argument("--fps", type=float, default=0.0, help="Override FPS (0 = auto-probe)")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    video = Path(args.video)
    fps = args.fps if args.fps > 0 else probe_fps(video)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for f in args.frames:
        dest = out_dir / f"cover-frame-{f}.png"
        extract(video, f, dest, fps)
        results.append({"frame": f, "path": str(dest)})
    (out_dir / "candidates.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
