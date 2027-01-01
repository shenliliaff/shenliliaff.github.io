"""Generate humanized single-track narration with natural pauses and measured captions for XhsVideo articles."""

from __future__ import annotations

import argparse
import asyncio
import json
import math
from pathlib import Path

from voice_common import synthesize_humanized

ROOT = Path(__file__).resolve().parent.parent
FPS = 30


def format_srt_ts(ms: int) -> str:
    ms = round(ms)
    return (
        f"{ms // 3600000:02d}:"
        f"{ms // 60000 % 60:02d}:"
        f"{ms // 1000 % 60:02d},"
        f"{ms % 1000:03d}"
    )


async def generate(script_path: Path, lead_in_ms: int = 220) -> None:
    spec = json.loads(script_path.read_text(encoding="utf-8"))
    voice = spec.get("voice", "zh-CN-XiaoxiaoNeural")
    fps = int(spec.get("fps", FPS))
    sentences: list[str | dict] = spec["sentences"]
    audio_out = ROOT / "public" / spec["audio"]
    meta_out = audio_out.with_suffix(".jsonl")
    captions_out = ROOT / "src" / spec["captions"]

    duration, clean_captions = await synthesize_humanized(
        sentences, voice, audio_out, meta_out, lead_in_ms=lead_in_ms,
    )
    captions_out.parent.mkdir(parents=True, exist_ok=True)
    captions_out.write_text(
        json.dumps(clean_captions, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    total_frames = math.ceil((duration + 0.30) * fps)
    if "timeline" in spec:
        timeline_out = ROOT / "src" / spec["timeline"]
        timeline_out.parent.mkdir(parents=True, exist_ok=True)
        timeline = {
            "title": spec.get("title", ""),
            "date": spec.get("date", ""),
            "voice": voice,
            "fps": fps,
            "audio": spec["audio"],
            "audioDurationSeconds": round(duration, 3),
            "durationInFrames": total_frames,
            "captions": clean_captions,
        }
        timeline_out.write_text(
            json.dumps(timeline, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Timeline: {timeline_out}")

    if "srt" in spec:
        srt_out = ROOT / spec["srt"]
        srt_out.parent.mkdir(parents=True, exist_ok=True)
        srt_out.write_text(
            "\n".join(
                f"{i + 1}\n{format_srt_ts(c['startMs'])} --> {format_srt_ts(c['endMs'])}\n{c['text']}\n"
                for i, c in enumerate(clean_captions)
            ),
            encoding="utf-8",
        )

    print(f"Voice: {voice} (humanized cadence & close-mic mastering)")
    print(f"Audio: {audio_out} ({duration:.3f}s, {total_frames} frames @ {fps}fps)")
    print(f"Captions ({len(clean_captions)}): {captions_out}")
    for i, c in enumerate(clean_captions):
        print(f"  [{i:02d}] {c['startMs']:6d} - {c['endMs']:6d} ms : {c['text']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("script", type=Path, help="Path to JSON narration spec")
    parser.add_argument("--lead-in-ms", type=int, default=220)
    args = parser.parse_args()
    asyncio.run(generate(args.script, lead_in_ms=args.lead_in_ms))


if __name__ == "__main__":
    main()
