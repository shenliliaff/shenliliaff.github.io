"""Batch-specific score for xhs-cheap-api-scam (r1).

A warm-but-unsettled lo-fi bed in A minor, distinct from the default
fengskb-theme. Pure Python synthesis -> Remotion's bundled ffmpeg.
Outputs: video/public/media/clips-cheap-api-scam/r1/score.mp3
"""

from __future__ import annotations

import array
import math
from pathlib import Path
import random
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffmpeg.exe"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"

SR = 44100
BPM = 66.0
BEAT_SEC = 60.0 / BPM
BARS = 16
TOTAL_SEC = BARS * 4 * BEAT_SEC  # ~58.18s seamless loop
TOTAL_SAMPLES = round(TOTAL_SEC * SR)


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def add_note(
    left: list[float],
    right: list[float],
    start_sec: float,
    dur_sec: float,
    midi: float,
    amp: float,
    pan: float,
    bright: float = 0.0,
) -> None:
    hz = midi_to_hz(midi)
    n_samples = round(dur_sec * SR)
    start_idx = round(start_sec * SR)
    l_gain = math.sqrt((1.0 - pan) * 0.5) * amp
    r_gain = math.sqrt((1.0 + pan) * 0.5) * amp
    two_pi_hz = 2.0 * math.pi * hz

    for i in range(n_samples):
        t = i / SR
        att = min(1.0, t / 0.016)
        rel = min(1.0, (dur_sec - t) / 0.18)
        decay = math.exp(-t * 1.25)
        tine = math.exp(-t * 10.0) * 0.14 * math.sin(3.0 * two_pi_hz * t)
        trem = 1.0 + 0.05 * math.sin(2.0 * math.pi * 2.7 * t)
        val = (
            math.sin(two_pi_hz * t)
            + 0.22 * math.sin(2.0 * two_pi_hz * t)
            + bright * math.sin(4.0 * two_pi_hz * t)
            + tine
        ) * att * rel * decay * trem
        idx = (start_idx + i) % TOTAL_SAMPLES
        left[idx] += val * l_gain
        right[idx] += val * r_gain


def add_bass(
    left: list[float],
    right: list[float],
    start_sec: float,
    dur_sec: float,
    midi: float,
    amp: float,
) -> None:
    hz = midi_to_hz(midi)
    n_samples = round(dur_sec * SR)
    start_idx = round(start_sec * SR)
    two_pi_hz = 2.0 * math.pi * hz
    for i in range(n_samples):
        t = i / SR
        att = min(1.0, t / 0.04)
        rel = min(1.0, (dur_sec - t) / 0.2)
        decay = math.exp(-t * 0.55)
        val = (math.sin(two_pi_hz * t) + 0.16 * math.sin(2.0 * two_pi_hz * t)) * att * rel * decay * amp
        idx = (start_idx + i) % TOTAL_SAMPLES
        left[idx] += val * 0.707
        right[idx] += val * 0.707


def add_thump(
    left: list[float],
    right: list[float],
    start_sec: float,
    amp: float,
) -> None:
    n_samples = round(0.16 * SR)
    start_idx = round(start_sec * SR)
    for i in range(n_samples):
        t = i / SR
        att = min(1.0, t / 0.007)
        phase = 2.0 * math.pi * (44.0 * t + 16.0 * (1.0 - math.exp(-t * 30.0)) / 30.0)
        val = math.sin(phase) * math.exp(-t * 22.0) * att * amp
        idx = (start_idx + i) % TOTAL_SAMPLES
        left[idx] += val * 0.707
        right[idx] += val * 0.707


def lowpass_1pole(buf: list[float], cutoff_hz: float) -> list[float]:
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    out = [0.0] * len(buf)
    prev = buf[-1]
    for i, x in enumerate(buf):
        prev = prev + alpha * (x - prev)
        out[i] = prev
    return out


def main() -> None:
    rng = random.Random(20261204)
    left = [0.0] * TOTAL_SAMPLES
    right = [0.0] * TOTAL_SAMPLES

    # Am9 -> Fmaj9 -> Cmaj9 -> Gsus : wistful, slightly unsettled nocturnal loop
    progression = [
        (33, [57, 60, 64, 67, 71]),  # Am9
        (29, [53, 57, 60, 64, 67]),  # Fmaj9
        (36, [55, 59, 62, 64, 67]),  # Cmaj9
        (31, [55, 57, 60, 62, 65]),  # Gsus
    ]

    melody_bars = {
        1: [(1.25, 72, 1.2), (3.0, 69, 1.3)],
        3: [(1.75, 71, 1.1), (3.25, 67, 1.2)],
        5: [(0.5, 74, 1.0), (2.5, 71, 1.1)],
        7: [(1.5, 67, 1.4), (3.0, 64, 1.5)],
        9: [(1.0, 76, 1.1), (2.75, 72, 1.2)],
        11: [(1.25, 71, 1.2), (2.5, 69, 1.3)],
        13: [(0.75, 74, 1.1), (2.0, 71, 1.3)],
        15: [(1.5, 69, 1.4), (3.0, 67, 1.6)],
    }

    for bar in range(BARS):
        bar_start = bar * 4 * BEAT_SEC
        bass_midi, chord = progression[bar % 4]

        for j, m in enumerate(chord):
            roll = j * 0.02 + rng.uniform(-0.004, 0.004)
            vel = 0.044 * rng.uniform(0.9, 1.08)
            pan = -0.36 + (j / max(1, len(chord) - 1)) * 0.72
            add_note(left, right, bar_start + roll, BEAT_SEC * 3.4, m, vel, pan, bright=0.05)

        if bar % 2 == 1:
            for j, m in enumerate(chord[1:4]):
                roll = j * 0.016 + rng.uniform(-0.003, 0.003)
                add_note(
                    left, right,
                    bar_start + 2.5 * BEAT_SEC + roll, BEAT_SEC * 1.3,
                    m, 0.024 * rng.uniform(0.9, 1.1),
                    0.2 if j % 2 == 0 else -0.2,
                )

        add_bass(left, right, bar_start, BEAT_SEC * 2.6, bass_midi, 0.075)
        if bar % 2 == 0:
            add_bass(left, right, bar_start + 3.0 * BEAT_SEC, BEAT_SEC * 0.9, bass_midi + 7, 0.042)

        if bar in melody_bars:
            for beat_pos, m, dur_beats in melody_bars[bar]:
                t = bar_start + beat_pos * BEAT_SEC + rng.uniform(-0.008, 0.008)
                add_note(
                    left, right, t, dur_beats * BEAT_SEC, m,
                    0.034 * rng.uniform(0.9, 1.08),
                    rng.uniform(-0.24, 0.24),
                )

        add_thump(left, right, bar_start, 0.042)
        add_thump(left, right, bar_start + 2.0 * BEAT_SEC, 0.03)

    pink = 0.0
    for i in range(TOTAL_SAMPLES):
        w = rng.uniform(-1.0, 1.0)
        pink = 0.96 * pink + 0.04 * w
        air = pink * 0.0028
        left[i] += air
        right[i] += air * 0.9

    left = lowpass_1pole(left, 2200.0)
    right = lowpass_1pole(right, 2200.0)

    peak = max(max(abs(x) for x in left), max(abs(x) for x in right), 1e-6)
    gain = 0.7 / peak

    pcm = array.array("h")
    for l_val, r_val in zip(left, right):
        pcm.append(max(-32767, min(32767, round(l_val * gain * 32767))))
        pcm.append(max(-32767, min(32767, round(r_val * gain * 32767))))

    out_mp3 = ROOT / "public" / "media" / "clips-cheap-api-scam" / "r1" / "score.mp3"
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_wav = Path(tmp.name)

    try:
        with wave.open(str(tmp_wav), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        subprocess.run(
            [
                str(FFMPEG), "-y", "-loglevel", "error",
                "-i", str(tmp_wav),
                "-c:a", "libmp3lame", "-b:a", "192k",
                str(out_mp3),
            ],
            check=True,
        )
    finally:
        tmp_wav.unlink(missing_ok=True)

    dur = subprocess.check_output(
        [
            str(FFPROBE), "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(out_mp3),
        ],
        text=True,
    ).strip()
    print(f"Generated {out_mp3} ({dur}s, 66 BPM Am9->Fmaj9->Cmaj9->Gsus)")


if __name__ == "__main__":
    main()
