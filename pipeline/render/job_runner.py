"""End-to-end cloud video job runner: 7-source fetch -> edge-tts -> mood BGM -> Remotion render -> Drive delivery."""

from __future__ import annotations

import asyncio
import json
import math
from pathlib import Path
import subprocess
import sys

from pipeline.audio.bgm import resolve_bgm
from pipeline.config import VIDEO_ROOT, ensure_video_scripts_on_path
from pipeline.render.delivery import build_delivery_bundle, upload_delivery_bundle

MOTION_CYCLE = ("push", "pan-left", "pull", "pan-right")


def probe_duration_sec(media_path: Path) -> float:
    ensure_video_scripts_on_path()
    from platform_utils import find_ffprobe  # type: ignore

    out = subprocess.check_output(
        [
            str(find_ffprobe()),
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        text=True,
    ).strip()
    return max(0.5, float(out))


def build_remotion_props(
    job: dict,
    duration_sec: float,
    captions: list[dict],
    audio_rel: str,
    bgm_rel: str,
    clip_entries: list[tuple[str, float]],
) -> dict:
    """Build deterministic XhsVideoProps payload for FengsKBJobVideo composition."""
    fps = int((job.get("narration") or {}).get("fps", 30))
    total_frames = max(90, math.ceil((duration_sec + 0.6) * fps))
    platform = job["platform"]
    caption_anchor = "middle" if platform == "dy" else "bottom"

    n = max(1, len(clip_entries))
    base_frames = total_frames // n
    rem = total_frames - base_frames * n
    clips: list[dict] = []
    for i, (rel_src, clip_dur_sec) in enumerate(clip_entries):
        seg_frames = base_frames + (rem if i == n - 1 else 0)
        needed_sec = (seg_frames + 20) / float(fps)
        # Slow playback slightly if source clip is shorter than segment so video never freezes
        rate = min(1.0, max(0.25, round((clip_dur_sec * 0.92) / max(0.5, needed_sec), 3)))
        clips.append({
            "src": rel_src,
            "frames": seg_frames,
            "startFrom": 0,
            "focal": "50% 50%",
            "playbackRate": rate,
            "motion": MOTION_CYCLE[i % len(MOTION_CYCLE)],
        })

    raw_cards = job.get("statCards") or {}
    stat_cards = {str(k): v for k, v in raw_cards.items()}

    return {
        "durationInFrames": total_frames,
        "title": job["title"],
        "date": job["date"],
        "audioSrc": audio_rel,
        "bgmSrc": bgm_rel,
        "bgmVolume": 0.16,
        "captions": captions,
        "clips": clips,
        "statCards": stat_cards,
        "quoteIdx": max(0, len(captions) - 1),
        "captionAnchor": caption_anchor,
    }


def run_video_job(
    job_path: Path,
    job: dict,
    upload: bool = False,
    record_history: bool = False,
    crf: int = 22,
    concurrency: int = 2,
) -> dict:
    slug = job["slug"]
    batch = job.get("batch", "r1")
    platform = job["platform"]
    media_dir = VIDEO_ROOT / "public" / "media" / f"clips-{slug}" / batch
    media_dir.mkdir(parents=True, exist_ok=True)

    # 1. Fetch & QC real footage via unified 7-source CLI
    fetch_cmd = [
        sys.executable, "-m", "pipeline", "media", "fetch",
        "--job", str(job_path),
        "--out-dir", str(media_dir),
    ]
    if record_history:
        fetch_cmd.append("--record-history")
    fetch_proc = subprocess.run(fetch_cmd, check=False)
    if fetch_proc.returncode == 42:
        from pipeline.config import QuotaExceededError
        raise QuotaExceededError("media-fetch", "7-source media fetch hit quota limit")

    manifest_path = media_dir / "candidates.json"
    if not manifest_path.is_file():
        raise RuntimeError(f"Media fetch did not produce manifest: {manifest_path}")
    media_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    selected = media_manifest.get("selected") or []
    if not selected:
        raise RuntimeError(f"No clips passed QC for job {slug}: {media_manifest.get('gaps')}")

    clip_entries: list[tuple[str, float]] = []
    for item in selected:
        clip_path = media_dir / item["file"]
        rel = clip_path.relative_to(VIDEO_ROOT / "public").as_posix()
        clip_entries.append((rel, probe_duration_sec(clip_path)))

    # 2. Synthesize humanized Chinese voiceover via edge-tts + voice_common
    ensure_video_scripts_on_path()
    import voice_common  # type: ignore

    nar = job["narration"]
    voice_name = nar.get("voice", "zh-CN-XiaoxiaoNeural")
    voice_mp3 = media_dir / "voice.mp3"
    voice_meta = media_dir / "voice-meta.jsonl"
    duration_sec, captions = asyncio.run(
        voice_common.synthesize_humanized(
            sentences=nar["sentences"],
            voice=voice_name,
            audio=voice_mp3,
            metadata=voice_meta,
        )
    )
    audio_rel = voice_mp3.relative_to(VIDEO_ROOT / "public").as_posix()

    # 3. Resolve mood BGM (Drive bgm-pool or deterministic synth fallback)
    bgm_cfg = job["bgm"]
    bgm_mp3 = media_dir / "bgm.mp3"
    resolve_bgm(
        dest=bgm_mp3,
        mood=bgm_cfg["mood"],
        provider=bgm_cfg.get("provider", "pool-or-synth"),
        bars=int(bgm_cfg.get("bars", 16)),
        seed=int(job.get("seed", 20270101)),
    )
    bgm_rel = bgm_mp3.relative_to(VIDEO_ROOT / "public").as_posix()

    # 4. Write dynamic Remotion props & render MP4
    out_dir = VIDEO_ROOT / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    props = build_remotion_props(
        job=job,
        duration_sec=duration_sec,
        captions=captions,
        audio_rel=audio_rel,
        bgm_rel=bgm_rel,
        clip_entries=clip_entries,
    )
    props_path = out_dir / f"{slug}-{platform}-props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    mp4_path = out_dir / f"{job['date']}-{platform}-{slug}.mp4"
    subprocess.run(
        [
            "npx", "remotion", "render",
            "FengsKBJobVideo",
            str(mp4_path),
            f"--props={props_path}",
            f"--crf={crf}",
            f"--concurrency={concurrency}",
        ],
        cwd=str(VIDEO_ROOT),
        check=True,
    )

    # 5. Assemble standardized publishing bundle & optionally upload to Google Drive
    delivery = build_delivery_bundle(job=job, video_file=mp4_path)
    delivery["renderedVideo"] = str(mp4_path)
    delivery["durationSec"] = round(duration_sec, 2)
    delivery["clipsUsed"] = len(clip_entries)
    if upload:
        delivery["uploadedTo"] = upload_delivery_bundle(Path(delivery["bundleDir"]), job["date"], job["slug"])
    return delivery
