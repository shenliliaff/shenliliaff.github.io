"""Generate the NVIDIA shipment narration and measured caption timeline."""

import asyncio
import json
import math
from pathlib import Path

from voice_common import synthesize

ROOT = Path(__file__).resolve().parent.parent


def timestamp(milliseconds):
    milliseconds = round(milliseconds)
    return (
        f"{milliseconds // 3600000:02d}:"
        f"{milliseconds // 60000 % 60:02d}:"
        f"{milliseconds // 1000 % 60:02d},"
        f"{milliseconds % 1000:03d}"
    )


async def main():
    script = json.loads((ROOT / "nvidia-xhs-script.json").read_text(encoding="utf-8"))
    if script["voice"] != "zh-CN-XiaoyiNeural" or script["rate"] != "+0%":
        raise ValueError("Narration must retain the approved Xiaoyi natural-rate voice.")

    audio_dir = ROOT / "public" / "media" / "nvidia-xhs"
    audio = audio_dir / "nvidia-ships-stopped.mp3"
    metadata = audio_dir / "sentence-boundaries.jsonl"
    duration, captions = await synthesize(
        "".join(script["sentences"]),
        script["voice"],
        audio,
        metadata,
        offset_ms=250,
    )
    normalized = lambda text: "".join(text.split())
    if [normalized(caption["text"]) for caption in captions] != [
        normalized(sentence) for sentence in script["sentences"]
    ]:
        raise ValueError("Service sentence output does not match the approved script.")

    fps = script["fps"]
    duration_in_frames = math.ceil((duration + 0.75) * fps)
    if not 40 <= duration_in_frames / fps <= 70:
        raise ValueError("Narration is outside the 40-70s review range; revise the script.")

    timeline = {
        "title": script["title"],
        "date": script["date"],
        "voice": script["voice"],
        "rate": script["rate"],
        "fps": fps,
        "audio": "media/nvidia-xhs/nvidia-ships-stopped.mp3",
        "audioOffsetFrames": round(0.25 * fps),
        "audioDurationSeconds": duration,
        "durationInFrames": duration_in_frames,
        "captions": captions,
    }
    generated = ROOT / "src" / "generated" / "nvidia-xhs.json"
    generated.write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (ROOT / "out" / "nvidia-xhs").mkdir(parents=True, exist_ok=True)
    (ROOT / "out" / "nvidia-xhs" / "nvidia-xhs-zh.srt").write_text(
        "\n".join(
            f'{index + 1}\n{timestamp(caption["startMs"])} --> {timestamp(caption["endMs"])}\n{caption["text"]}\n'
            for index, caption in enumerate(captions)
        ),
        encoding="utf-8",
    )
    print(f'{script["voice"]}: {duration:.3f}s, {duration_in_frames} frames')
    for index, caption in enumerate(captions, start=1):
        print(f'{index:02d} {caption["startMs"] / 1000:05.2f}-{caption["endMs"] / 1000:05.2f}s {caption["text"]}')


if __name__ == "__main__":
    asyncio.run(main())
