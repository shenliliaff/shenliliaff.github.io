"""Unified BGM engine replacing 58 duplicated per-slug generate-bgm-*.py scripts.

Supports two zero-cost sources:
  1. `pool`: picks an audio track from Google Drive `fengsKB-assets/bgm-pool/<mood>/`
     (e.g. tracks created with Google Flow Music or Colab open-source models).
  2. `synth`: deterministic pure-Python Rhodes/felt pulse loop parameterized by
     mood (`alert`, `tech`, `daily`, `deep`), BPM, transpose, bars, and seed.
"""

from __future__ import annotations

import array
import json
import math
from pathlib import Path
import random
import subprocess
import tempfile
import wave

from pipeline.config import GDRIVE_BGM_POOL_DIR, QuotaExceededError, ensure_video_scripts_on_path
from pipeline.media_sources.gdrive_pool import _rclone_bin, _run_rclone

ensure_video_scripts_on_path()
from platform_utils import find_ffmpeg, find_ffprobe  # noqa: E402

SR = 44100
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".ogg"}

MOOD_PRESETS: dict[str, dict] = {
    "alert": {"bpm": 98.0, "transpose": -3, "chords": [[50, 53, 57, 60], [48, 52, 55, 58], [46, 50, 53, 57], [45, 48, 52, 55]]},
    "tech": {"bpm": 92.0, "transpose": -2, "chords": [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 67], [52, 55, 59, 62]]},
    "daily": {"bpm": 82.0, "transpose": 0, "chords": [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]},
    "deep": {"bpm": 76.0, "transpose": -5, "chords": [[50, 53, 57, 62], [48, 52, 55, 60], [46, 50, 53, 58], [45, 48, 52, 57]]},
}


def pick_from_drive_pool(mood: str, dest: Path, seed: int = 0) -> Path | None:
    if not _rclone_bin():
        return None
    for remote_dir in (f"{GDRIVE_BGM_POOL_DIR}/{mood}", GDRIVE_BGM_POOL_DIR):
        try:
            raw = _run_rclone(["lsjson", "-R", "--files-only", remote_dir], timeout=30)
        except QuotaExceededError:
            raise
        except Exception:
            continue
        files = [
            item["Path"] for item in json.loads(raw or "[]")
            if Path(item.get("Path", "")).suffix.lower() in AUDIO_EXTS
        ]
        if files:
            rng = random.Random(seed)
            chosen = rng.choice(sorted(files))
            dest.parent.mkdir(parents=True, exist_ok=True)
            _run_rclone(["copyto", f"{remote_dir}/{chosen}", str(dest)], timeout=90)
            return dest
    return None


def synthesize_bgm(
    dest: Path,
    mood: str = "tech",
    bpm: float | None = None,
    transpose: int | None = None,
    bars: int = 16,
    seed: int = 20270101,
) -> dict:
    preset = MOOD_PRESETS.get(mood, MOOD_PRESETS["tech"])
    eff_bpm = float(bpm or preset["bpm"])
    eff_trans = int(preset["transpose"] if transpose is None else transpose)
    chords = preset["chords"]

    beat_sec = 60.0 / eff_bpm
    total_sec = bars * 4 * beat_sec
    total_samples = round(total_sec * SR)
    left = [0.0] * total_samples
    right = [0.0] * total_samples
    rng = random.Random(seed)

    def midi_to_hz(m: float) -> float:
        return 440.0 * (2.0 ** ((m + eff_trans - 69.0) / 12.0))

    def add_tone(start_s: float, dur_s: float, midi: float, amp: float, pan: float) -> None:
        hz = midi_to_hz(midi)
        n = round(dur_s * SR)
        start_idx = round(start_s * SR)
        lg = math.sqrt((1.0 - pan) * 0.5) * amp
        rg = math.sqrt((1.0 + pan) * 0.5) * amp
        w = 2.0 * math.pi * hz
        for i in range(n):
            t = i / SR
            env = min(1.0, t / 0.016) * min(1.0, (dur_s - t) / 0.16) * math.exp(-t * 1.1)
            val = (math.sin(w * t) + 0.24 * math.sin(2.0 * w * t) + 0.05 * math.sin(4.0 * w * t)) * env
            idx = (start_idx + i) % total_samples
            left[idx] += val * lg
            right[idx] += val * rg

    for bar in range(bars):
        chord = chords[bar % len(chords)]
        bar_start = bar * 4 * beat_sec
        for note_i, midi in enumerate(chord):
            pan = -0.35 + 0.23 * note_i
            add_tone(bar_start + note_i * 0.03, 3.6 * beat_sec, midi, 0.095, pan)
        # Subtle bass pulse on beats 1 and 3
        bass = chord[0] - 12
        add_tone(bar_start, 1.7 * beat_sec, bass, 0.12, 0.0)
        add_tone(bar_start + 2.0 * beat_sec, 1.5 * beat_sec, bass, 0.09, 0.0)
        # Light melodic motif on beat 2.5
        if rng.random() > 0.25:
            top = chord[-1] + 12
            add_tone(bar_start + 2.5 * beat_sec, 1.2 * beat_sec, top, 0.055, rng.uniform(-0.3, 0.3))

    # Gentle soft-clipping and stereo 16-bit PCM interleaving
    pcm = array.array("h")
    for l_val, r_val in zip(left, right):
        pcm.append(max(-32767, min(32767, round(math.tanh(l_val * 1.2) * 28000))))
        pcm.append(max(-32767, min(32767, round(math.tanh(r_val * 1.2) * 28000))))

    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp_wav = Path(tf.name)
    try:
        with wave.open(str(tmp_wav), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        if dest.suffix.lower() == ".wav":
            dest.write_bytes(tmp_wav.read_bytes())
        else:
            subprocess.run(
                [
                    str(find_ffmpeg()), "-y", "-loglevel", "error",
                    "-i", str(tmp_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(dest),
                ],
                check=True,
            )
    finally:
        tmp_wav.unlink(missing_ok=True)

    duration = round(total_sec, 2)
    try:
        if dest.suffix.lower() != ".wav":
            duration = round(float(subprocess.check_output([
                str(find_ffprobe()), "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(dest),
            ], text=True).strip()), 2)
    except Exception:
        pass
    return {"path": str(dest), "provider": "synth", "mood": mood, "bpm": eff_bpm, "durationSeconds": duration}


def resolve_bgm(
    dest: Path,
    mood: str = "tech",
    provider: str = "pool-or-synth",
    bpm: float | None = None,
    transpose: int | None = None,
    bars: int = 16,
    seed: int = 20270101,
) -> dict:
    if provider in ("pool-or-synth", "pool"):
        picked = pick_from_drive_pool(mood, dest, seed=seed)
        if picked:
            return {"path": str(picked), "provider": "gdrive-pool", "mood": mood}
        if provider == "pool":
            raise FileNotFoundError(f"No BGM files found in {GDRIVE_BGM_POOL_DIR}/{mood}")
    return synthesize_bgm(dest, mood=mood, bpm=bpm, transpose=transpose, bars=bars, seed=seed)
