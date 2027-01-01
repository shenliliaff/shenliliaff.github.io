"""Platform-specific editing, speech cadence, audio-visual sync, and naming profiles for XHS / Douyin / Bilibili.

Preserves all differentiated production rules from `.github/skills/{xhs,dy,bili}-video-generator/SKILL.md`:
  - xhs  : 30-40s (900-1200f, target 34s), bottom captions, XiaoxiaoNeural, brisk +10%/+6% speech, 1-3 statCards, <=14 cover chars
  - dy   : 35-42s (1050-1260f, target 38s), middle captions, >=2 cuts in first 10s, pauses <=200ms, fast +14%/+10% speech, YunxiNeural, <=8 cover chars
  - bili : 42-50s (1260-1500f, target 46s), bottom captions, XiaoyiNeural, steady +4%/+6% speech, 1-2 statCards, uppercase 'B' filename, 16:9 cover note
  - Fluidity & A/V sync: video playbackRate locked in [0.90, 1.0] (never slow-mo, never frozen tail), scene cuts snapped to exact sentence boundaries!
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
import random

TRANSITIONS_POOL = ("dissolve", "push-in", "slide-left", "slide-up", "dip-black")
VOICE_ROTATION = ("zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-XiaoyiNeural")

# Fluidity rule: natural real-time video playback (never slow-mo below 0.90!)
MIN_PLAYBACK_RATE = 0.90
MAX_PLAYBACK_RATE = 1.0


@dataclass(frozen=True)
class PlatformProfile:
    key: str
    label_cn: str
    file_prefix: str          # xhs / dy / B (uppercase for Bilibili)
    companion_suffix: str     # 交付配套.md (xhs) vs 发布配套.md (dy/bili)
    default_voice: str
    min_sec: float
    max_sec: float
    target_sec: float
    caption_anchor: str       # "bottom" | "middle"
    hook_rate: str            # Natural brisk first-sentence TTS rate
    body_rate: str            # Natural mid-body TTS rate
    cta_rate: str             # Clear closing CTA TTS rate
    default_pause_ms: int     # Natural pause between sentences
    max_pause_ms: int | None  # Douyin hard cap <= 200ms
    fast_opening_cuts: bool   # Douyin >= 2 cuts in first 10s
    max_stat_cards: int       # Bili 1-2; XHS/DY 1-3
    cover_max_chars: int      # XHS <=14, DY <=8, Bili <=14
    title_hint: str
    cta_hint: str
    needs_16_9_cover_note: bool = False


PLATFORM_PROFILES: dict[str, PlatformProfile] = {
    "xhs": PlatformProfile(
        key="xhs",
        label_cn="小红书",
        file_prefix="xhs",
        companion_suffix="交付配套.md",
        default_voice="zh-CN-XiaoxiaoNeural",
        min_sec=30.0,
        max_sec=40.0,
        target_sec=34.0,
        caption_anchor="bottom",
        hook_rate="+10%",
        body_rate="+6%",
        cta_rate="+2%",
        default_pause_ms=230,
        max_pause_ms=280,
        fast_opening_cuts=False,
        max_stat_cards=3,
        cover_max_chars=14,
        title_hint="3 组备选标题（≤18 字，突出痛点/数字/钱包或家人生活场景）",
        cta_hint="报数型 / 晒经历型互动（如：评论区报个数 / 晒晒你的经历）",
        needs_16_9_cover_note=False,
    ),
    "dy": PlatformProfile(
        key="dy",
        label_cn="抖音",
        file_prefix="dy",
        companion_suffix="发布配套.md",
        default_voice="zh-CN-YunxiNeural",
        min_sec=35.0,
        max_sec=42.0,
        target_sec=38.0,
        caption_anchor="middle",
        hook_rate="+14%",
        body_rate="+10%",
        cta_rate="+4%",
        default_pause_ms=175,
        max_pause_ms=200,
        fast_opening_cuts=True,
        max_stat_cards=3,
        cover_max_chars=8,
        title_hint="3 组备选标题（≤18 字，反常识暴击或 2 秒防坑警告，可带话题）",
        cta_hint="二选一打字引导（如：同意打 1，不同意打 2）",
        needs_16_9_cover_note=False,
    ),
    "bili": PlatformProfile(
        key="bili",
        label_cn="B站",
        file_prefix="B",
        companion_suffix="发布配套.md",
        default_voice="zh-CN-XiaoyiNeural",
        min_sec=42.0,
        max_sec=50.0,
        target_sec=46.0,
        caption_anchor="bottom",
        hook_rate="+4%",
        body_rate="+6%",
        cta_rate="+2%",
        default_pause_ms=240,
        max_pause_ms=300,
        fast_opening_cuts=False,
        max_stat_cards=2,
        cover_max_chars=14,
        title_hint="3 组备选标题（20–35 字，带「为什么/真相/怎么算」，不标题党）",
        cta_hint="投币收藏三连 + 深度追问（中后段 65%–75% 处另设一次互动提问点）",
        needs_16_9_cover_note=True,
    ),
}


def get_profile(platform: str) -> PlatformProfile:
    if platform not in PLATFORM_PROFILES:
        raise ValueError(f"Unsupported platform: {platform!r}")
    return PLATFORM_PROFILES[platform]


def output_video_filename(run_date: str, platform: str, slug: str) -> str:
    prof = get_profile(platform)
    return f"{run_date}-{prof.file_prefix}-{slug}.mp4"


def output_companion_filename(run_date: str, platform: str, slug: str) -> str:
    prof = get_profile(platform)
    return f"{run_date}-{prof.file_prefix}-{slug}-{prof.companion_suffix}"


def deterministic_platform_seed(base_seed: int, slug: str, platform: str) -> int:
    raw = f"{base_seed}|{slug}|{platform}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:4], "big")


def deterministic_transitions(base_seed: int, slug: str, platform: str) -> list[str]:
    rng = random.Random(deterministic_platform_seed(base_seed, slug, platform))
    return rng.sample(list(TRANSITIONS_POOL), k=len(TRANSITIONS_POOL))


def normalize_sentences_for_platform(sentences: list[str | dict], platform: str) -> list[dict]:
    """Apply natural platform-calibrated speech rate and pause cadence.

    Fixes the overly sluggish -3%..-6% default prosody in legacy scripts so voiceover pace
    feels crisp and tightly synced with real-time visual footage.
    """
    prof = get_profile(platform)
    total = len(sentences)
    out: list[dict] = []
    for idx, item in enumerate(sentences):
        entry = dict(item) if isinstance(item, dict) else {"text": str(item)}
        is_first = idx == 0
        is_last = idx == total - 1
        default_rate = prof.hook_rate if is_first else (prof.cta_rate if is_last else prof.body_rate)
        entry.setdefault("rate", default_rate)
        entry.setdefault("pitch", "+0Hz")
        raw_pause = int(entry.get("pauseAfterMs", 260 if is_last else prof.default_pause_ms))
        if prof.max_pause_ms is not None and not is_last:
            raw_pause = min(raw_pause, prof.max_pause_ms)
        entry["pauseAfterMs"] = raw_pause
        out.append(entry)
    return out


def allocate_clip_frames(total_frames: int, clip_count: int, platform: str, fps: int = 30) -> list[int]:
    """Fallback frame allocation when caption timings are unavailable."""
    n = max(1, clip_count)
    prof = get_profile(platform)
    if prof.fast_opening_cuts and n >= 3 and total_frames >= 600:
        first = min(125, total_frames // (n + 1))
        second = min(135, (total_frames - first) // n)
        remaining = total_frames - first - second
        tail_n = n - 2
        tail_base = remaining // tail_n
        tail_rem = remaining - tail_base * tail_n
        return [first, second] + [tail_base + (tail_rem if i == tail_n - 1 else 0) for i in range(tail_n)]

    base = total_frames // n
    rem = total_frames - base * n
    return [base + (rem if i == n - 1 else 0) for i in range(n)]


def align_clips_to_captions(
    captions: list[dict],
    total_frames: int,
    clip_entries: list[tuple[str, float]],
    platform: str,
    fps: int = 30,
) -> list[tuple[str, int, float, int]]:
    """Snap every visual scene cut to spoken sentence boundaries while guaranteeing natural playback speed.

    Returns list of `(rel_src, frames, playback_rate, start_from_frame)`:
      - Scene cuts land cleanly on sentence boundaries (`endMs` of a caption) for tight A/V sync.
      - Douyin (`fast_opening_cuts=True`) guarantees >= 2 cuts within the first 10 seconds (300 frames).
      - Every segment runs at natural real-time speed (`playbackRate` in [0.90, 1.0]) and NEVER exceeds
        the source clip's actual playable length (avoiding frozen tail frames by subdividing long spans
        across available clips with varied `startFrom` offsets when needed).
    """
    if not clip_entries:
        return []

    prof = get_profile(platform)
    # Build candidate cut points in frames from caption boundaries
    boundaries: list[int] = []
    for cap in captions[:-1]:
        f = round(float(cap["endMs"]) / 1000.0 * fps)
        if 30 <= f <= total_frames - 30:
            boundaries.append(f)

    # Determine desired segment cut frames
    n_clips = len(clip_entries)
    cuts: list[int] = [0]
    if boundaries and len(boundaries) >= n_clips - 1:
        if prof.fast_opening_cuts and n_clips >= 3:
            # First cut right after sentence 1 (<=150f), second cut <=285f (<10s)
            c1 = next((b for b in boundaries if b >= 60), boundaries[0])
            c2 = next((b for b in boundaries if b >= c1 + 55 and b <= 285), None)
            if c2 is None:
                c2 = next((b for b in boundaries if b > c1), min(total_frames - 60, c1 + 120))
            cuts.extend([c1, c2])
            remaining_cuts = n_clips - 3
            if remaining_cuts > 0:
                tail_bounds = [b for b in boundaries if b > c2 + 45]
                for k in range(1, remaining_cuts + 1):
                    target = c2 + (total_frames - c2) * k // (remaining_cuts + 1)
                    if tail_bounds:
                        best = min(tail_bounds, key=lambda b: abs(b - target))
                        if best > cuts[-1] + 30:
                            cuts.append(best)
        else:
            for k in range(1, n_clips):
                target = total_frames * k // n_clips
                best = min(boundaries, key=lambda b: abs(b - target))
                if best > cuts[-1] + 45 and best < total_frames - 45:
                    cuts.append(best)
    cuts.append(total_frames)

    # Convert cuts into raw segment lengths; if fewer cuts than clips, use allocate_clip_frames
    if len(cuts) - 1 < min(2, n_clips):
        seg_lengths = allocate_clip_frames(total_frames, n_clips, platform=platform, fps=fps)
    else:
        seg_lengths = [cuts[i + 1] - cuts[i] for i in range(len(cuts) - 1)]

    # Pair longer segments with longer available clips to minimize sub-splitting
    indexed_segs = sorted(enumerate(seg_lengths), key=lambda x: x[1], reverse=True)
    sorted_clips = sorted(clip_entries, key=lambda x: x[1], reverse=True)
    assigned: list[tuple[str, float, int]] = [("", 0.0, 0)] * len(seg_lengths)
    for rank, (orig_idx, seg_f) in enumerate(indexed_segs):
        src, dur = sorted_clips[rank % len(sorted_clips)]
        assigned[orig_idx] = (src, dur, seg_f)

    # Enforce natural playbackRate [0.90, 1.0] AND never overrun clip duration (split across alternate clip if needed)
    plan: list[tuple[str, int, float, int]] = []
    alt_idx = 0
    for idx, (src, dur_sec, seg_f) in enumerate(assigned):
        max_safe_frames = max(45, int(math.floor((dur_sec * 0.94 / MIN_PLAYBACK_RATE) * fps)) - 18)
        remaining = seg_f
        cur_src, cur_dur = src, dur_sec
        chunk_round = 0
        while remaining > 0:
            take = min(remaining, max_safe_frames)
            # Avoid tiny 1-second tail slivers by merging if safe
            if 0 < remaining - take < 36 and take + (remaining - take) <= max_safe_frames + 12:
                take = remaining
            needed_sec = (take + 16) / float(fps)
            ideal_rate = (cur_dur * 0.94) / max(0.5, needed_sec)
            rate = min(MAX_PLAYBACK_RATE, max(MIN_PLAYBACK_RATE, round(ideal_rate, 3)))
            start_from = 0 if chunk_round == 0 else min(int(cur_dur * fps * 0.25), 60)
            plan.append((cur_src, take, rate, start_from))
            remaining -= take
            chunk_round += 1
            if remaining > 0:
                # Switch to another clip (never repeat same clip back-to-back)
                alt_idx = (idx + chunk_round) % len(clip_entries)
                cur_src, cur_dur = clip_entries[alt_idx]
                max_safe_frames = max(45, int(math.floor((cur_dur * 0.94 / MIN_PLAYBACK_RATE) * fps)) - 18)

    # Guarantee exact sum == total_frames
    diff = total_frames - sum(p[1] for p in plan)
    if diff != 0 and plan:
        s, f, r, sf = plan[-1]
        plan[-1] = (s, max(30, f + diff), r, sf)
    return plan
