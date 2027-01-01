"""End-to-end platform-differentiated cloud video runner.

Pipeline stages:
  1. Platform profile resolution (`xhs` / `dy` / `bili` — distinct pacing, voice, caption anchor,
     pause cadence, statCard count, filename prefix, and target duration window).
  2. 7-source media fetch + hard QC (1080p preferred, brightness >= 95, dark < 35%, 7-day dHash dedup).
  3. Humanized Chinese TTS (`edge-tts` + `voice_common`, enforcing Douyin pause <= 220ms).
  4. Mood BGM resolution (Drive `bgm-pool/<mood>` or deterministic synth fallback).
  5. Remotion render via reusable `FengsKBJobVideo` with `playbackRate` strictly in [0.85, 1.0].
  6. Platform-specific companion Markdown + `README-copy.txt` + optional Google Drive upload.
"""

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
from pipeline.render.profiles import (
    align_clips_to_captions,
    deterministic_transitions,
    get_profile,
    normalize_sentences_for_platform,
    output_video_filename,
)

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
    """Build platform-differentiated, caption-synced XhsVideoProps payload for FengsKBJobVideo."""
    platform = job["platform"]
    prof = get_profile(platform)
    fps = int((job.get("narration") or {}).get("fps", 30))
    total_frames = max(90, math.ceil((duration_sec + 0.5) * fps))

    synced_plan = align_clips_to_captions(
        captions=captions,
        total_frames=total_frames,
        clip_entries=clip_entries,
        platform=platform,
        fps=fps,
    )
    clips: list[dict] = []
    for i, (rel_src, seg_frames, rate, start_from) in enumerate(synced_plan):
        clips.append({
            "src": rel_src,
            "frames": seg_frames,
            "startFrom": start_from,
            "focal": "50% 50%",
            "playbackRate": rate,
            "motion": MOTION_CYCLE[i % len(MOTION_CYCLE)],
        })

    # Respect per-platform statCard ceiling (Bilibili trims to max 2; XHS/DY allow up to 3)
    raw_cards = job.get("statCards") or {}
    sorted_items = list(raw_cards.items())[: prof.max_stat_cards]
    stat_cards = {str(k): v for k, v in sorted_items}

    transitions = job.get("transitions") or deterministic_transitions(
        int(job.get("seed", 20270101)), job["slug"], platform
    )

    return {
        "durationInFrames": total_frames,
        "title": job["title"],
        "date": job["date"],
        "audioSrc": audio_rel,
        "bgmSrc": bgm_rel,
        "bgmVolume": 0.16,
        "captions": captions,
        "transitions": transitions,
        "clips": clips,
        "statCards": stat_cards,
        "quoteIdx": max(0, len(captions) - 1),
        "captionAnchor": prof.caption_anchor,
    }


def run_video_job(
    job_path: Path,
    job: dict,
    upload: bool = False,
    record_history: bool = False,
    strict_duration: bool = False,
    crf: int = 20,
    concurrency: int = 2,
) -> dict:
    slug = job["slug"]
    batch = job.get("batch", "r1")
    platform = job["platform"]
    prof = get_profile(platform)

    # Platform-isolated media folder (xhs / dy / B) so three tracks never overwrite each other
    dir_suffix = "" if platform == "xhs" else f"-{prof.file_prefix}"
    media_dir = VIDEO_ROOT / "public" / "media" / f"clips-{slug}{dir_suffix}" / batch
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
        raise RuntimeError(f"No clips passed QC for job {slug} ({platform}): {media_manifest.get('gaps')}")

    clip_entries: list[tuple[str, float]] = []
    for item in selected:
        clip_path = media_dir / item["file"]
        rel = clip_path.relative_to(VIDEO_ROOT / "public").as_posix()
        clip_entries.append((rel, probe_duration_sec(clip_path)))

    # 2. Synthesize humanized Chinese voiceover with platform cadence rules
    ensure_video_scripts_on_path()
    import voice_common  # type: ignore

    nar = job["narration"]
    voice_name = nar.get("voice") or prof.default_voice
    platform_sentences = normalize_sentences_for_platform(nar["sentences"], platform)
    voice_mp3 = media_dir / "narration.mp3"
    voice_meta = media_dir / "voice-meta.jsonl"
    duration_sec, captions = asyncio.run(
        voice_common.synthesize_humanized(
            sentences=platform_sentences,
            voice=voice_name,
            audio=voice_mp3,
            metadata=voice_meta,
        )
    )
    audio_rel = voice_mp3.relative_to(VIDEO_ROOT / "public").as_posix()

    duration_warning = ""
    if not (prof.min_sec <= duration_sec <= prof.max_sec):
        duration_warning = (
            f"{prof.label_cn} duration {duration_sec:.2f}s outside golden window "
            f"[{prof.min_sec:.0f}s, {prof.max_sec:.0f}s]"
        )
        if strict_duration:
            raise RuntimeError(duration_warning)

    # 3. Resolve mood BGM (Drive bgm-pool or deterministic synth fallback)
    bgm_cfg = job["bgm"]
    bgm_mp3 = media_dir / "score.mp3"
    resolve_bgm(
        dest=bgm_mp3,
        mood=bgm_cfg["mood"],
        provider=bgm_cfg.get("provider", "pool-or-synth"),
        bars=int(bgm_cfg.get("bars", 16)),
        seed=int(job.get("seed", 20270101)),
    )
    bgm_rel = bgm_mp3.relative_to(VIDEO_ROOT / "public").as_posix()

    # 4. Write dynamic Remotion props & render platform-named MP4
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
    props_path = out_dir / f"{slug}-{prof.file_prefix}-props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    mp4_name = output_video_filename(job["date"], platform, slug)
    mp4_path = out_dir / mp4_name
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

    # 5. Assemble standardized platform-specific bundle & optionally upload to Google Drive
    delivery = build_delivery_bundle(job=job, video_file=mp4_path)
    delivery["renderedVideo"] = str(mp4_path)
    delivery["durationSec"] = round(duration_sec, 2)
    delivery["goldenWindowSec"] = [prof.min_sec, prof.max_sec]
    delivery["clipsUsed"] = len(clip_entries)
    if duration_warning:
        delivery["durationWarning"] = duration_warning
    if upload:
        delivery["uploadedTo"] = upload_delivery_bundle(
            Path(delivery["bundleDir"]),
            job["date"],
            f"{prof.file_prefix}-{slug}",
        )
    return delivery
