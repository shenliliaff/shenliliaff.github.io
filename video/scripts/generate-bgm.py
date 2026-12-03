"""Generate fengsKB's signature warm lo-fi midnight Rhodes theme (seamless loop).

Produces `video/public/audio/fengskb-theme.mp3` deterministically using pure
Python synthesis + Remotion's bundled ffmpeg (no external samples or copyright).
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
BPM = 78.0
BEAT_SEC = 60.0 / BPM
BARS = 16
TOTAL_SEC = BARS * 4 * BEAT_SEC  # ~49.2308s seamless loop
TOTAL_SAMPLES = round(TOTAL_SEC * SR)


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def add_rhodes_note(
    left: list[float],
    right: list[float],
    start_sec: float,
    dur_sec: float,
    midi: float,
    amp: float,
    pan: float,
) -> None:
    hz = midi_to_hz(midi)
    n_samples = round(dur_sec * SR)
    start_idx = round(start_sec * SR)
    l_gain = math.sqrt((1.0 - pan) * 0.5) * amp
    r_gain = math.sqrt((1.0 + pan) * 0.5) * amp
    attack_s = 0.014
    two_pi_hz = 2.0 * math.pi * hz

    for i in range(n_samples):
        t = i / SR
        att = min(1.0, t / attack_s)
        rel = min(1.0, (dur_sec - t) / 0.16)
        decay = math.exp(-t * 1.15)
        tine = math.exp(-t * 11.0) * 0.16 * math.sin(3.0 * two_pi_hz * t)
        trem = 1.0 + 0.045 * math.sin(2.0 * math.pi * 3.2 * t)
        val = (
            math.sin(two_pi_hz * t)
            + 0.24 * math.sin(2.0 * two_pi_hz * t)
            + 0.06 * math.sin(4.0 * two_pi_hz * t)
            + tine
        ) * att * rel * decay * trem
        idx = (start_idx + i) % TOTAL_SAMPLES
        left[idx] += val * l_gain
        right[idx] += val * r_gain


def add_felt_note(
    left: list[float],
    right: list[float],
    start_sec: float,
    dur_sec: float,
    midi: float,
    amp: float,
    pan: float,
) -> None:
    hz = midi_to_hz(midi)
    n_samples = round(dur_sec * SR)
    start_idx = round(start_sec * SR)
    l_gain = math.sqrt((1.0 - pan) * 0.5) * amp
    r_gain = math.sqrt((1.0 + pan) * 0.5) * amp
    two_pi_hz = 2.0 * math.pi * hz

    for i in range(n_samples):
        t = i / SR
        att = min(1.0, t / 0.025)
        rel = min(1.0, (dur_sec - t) / 0.22)
        decay = math.exp(-t * 1.45)
        val = (
            0.85 * math.sin(two_pi_hz * t)
            + 0.15 * math.sin(2.0 * two_pi_hz * t + 0.2)
        ) * att * rel * decay
        idx = (start_idx + i) % TOTAL_SAMPLES
        left[idx] += val * l_gain
        right[idx] += val * r_gain


def add_warm_bass(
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
        att = min(1.0, t / 0.035)
        rel = min(1.0, (dur_sec - t) / 0.18)
        decay = math.exp(-t * 0.65)
        val = (
            math.sin(two_pi_hz * t)
            + 0.18 * math.sin(2.0 * two_pi_hz * t)
        ) * att * rel * decay * amp
        idx = (start_idx + i) % TOTAL_SAMPLES
        left[idx] += val * 0.707
        right[idx] += val * 0.707


def add_soft_thump(
    left: list[float],
    right: list[float],
    start_sec: float,
    amp: float,
) -> None:
    n_samples = round(0.18 * SR)
    start_idx = round(start_sec * SR)
    for i in range(n_samples):
        t = i / SR
        att = min(1.0, t / 0.006)
        phase = 2.0 * math.pi * (46.0 * t + 18.0 * (1.0 - math.exp(-t * 28.0)) / 28.0)
        val = math.sin(phase) * math.exp(-t * 20.0) * att * amp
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
    rng = random.Random(20261130)
    left = [0.0] * TOTAL_SAMPLES
    right = [0.0] * TOTAL_SAMPLES

    # Fmaj9 -> Em7 -> Dm9 -> Cmaj9 (warm nocturnal progression)
    progression = [
        (41, [53, 57, 60, 64, 67]),  # Fmaj9
        (40, [52, 55, 59, 62, 67]),  # Em7
        (38, [50, 53, 57, 60, 64]),  # Dm9
        (36, [48, 52, 55, 59, 62]),  # Cmaj9
    ]

    melody_bars = {
        1: [(1.5, 72, 1.3), (3.0, 69, 1.4)],
        3: [(2.0, 71, 1.2), (3.25, 67, 1.3)],
        5: [(0.5, 74, 1.1), (2.5, 72, 1.2), (3.5, 69, 1.1)],
        7: [(1.5, 67, 1.5), (3.0, 64, 1.6)],
        9: [(1.0, 76, 1.2), (2.5, 72, 1.3)],
        11: [(1.5, 71, 1.2), (2.75, 69, 1.3), (3.5, 67, 1.1)],
        13: [(0.5, 74, 1.2), (2.0, 72, 1.4)],
        15: [(1.5, 69, 1.5), (3.0, 67, 1.8)],
    }

    for bar in range(BARS):
        bar_start = bar * 4 * BEAT_SEC
        bass_midi, chord = progression[bar % 4]

        # Rolled Rhodes chord on beat 1, softer echo on beat 3.5
        for j, m in enumerate(chord):
            roll = j * 0.018 + rng.uniform(-0.004, 0.004)
            vel = 0.048 * rng.uniform(0.92, 1.08)
            pan = -0.38 + (j / max(1, len(chord) - 1)) * 0.76
            add_rhodes_note(
                left, right, bar_start + roll, BEAT_SEC * 3.6, m, vel, pan
            )

        if bar % 2 == 1:
            for j, m in enumerate(chord[1:4]):
                roll = j * 0.014 + rng.uniform(-0.003, 0.003)
                add_rhodes_note(
                    left,
                    right,
                    bar_start + 2.5 * BEAT_SEC + roll,
                    BEAT_SEC * 1.45,
                    m,
                    0.026 * rng.uniform(0.9, 1.1),
                    0.22 if j % 2 == 0 else -0.22,
                )

        # Warm root bass on beat 1 and gentle pickup on beat 3.5
        add_warm_bass(left, right, bar_start, BEAT_SEC * 2.8, bass_midi, 0.082)
        if bar % 2 == 0:
            add_warm_bass(
                left, right, bar_start + 3.0 * BEAT_SEC, BEAT_SEC * 0.95, bass_midi + 7, 0.046
            )

        # Felt piano sparse motif in upper register
        if bar in melody_bars:
            for beat_pos, m, dur_beats in melody_bars[bar]:
                t = bar_start + beat_pos * BEAT_SEC + rng.uniform(-0.008, 0.008)
                add_felt_note(
                    left,
                    right,
                    t,
                    dur_beats * BEAT_SEC,
                    m,
                    0.036 * rng.uniform(0.9, 1.08),
                    rng.uniform(-0.25, 0.25),
                )

        # Soft brushed lofi pulse (beats 1 & 3, subtle)
        add_soft_thump(left, right, bar_start, 0.048)
        add_soft_thump(left, right, bar_start + 2.0 * BEAT_SEC, 0.034)

    # Subtle vinyl/tape air floor (-48 dB)
    pink = 0.0
    for i in range(TOTAL_SAMPLES):
        w = rng.uniform(-1.0, 1.0)
        pink = 0.96 * pink + 0.04 * w
        air = pink * 0.0032
        left[i] += air
        right[i] += air * 0.92

    # Warmth low-pass at 2.3 kHz so vocal range stays crystal clear
    left = lowpass_1pole(left, 2300.0)
    right = lowpass_1pole(right, 2300.0)

    peak = max(max(abs(x) for x in left), max(abs(x) for x in right), 1e-6)
    gain = 0.72 / peak  # gentle mastering ceiling (~ -2.8 dBFS)

    pcm = array.array("h")
    for l_val, r_val in zip(left, right):
        l_s = max(-32767, min(32767, round(l_val * gain * 32767)))
        r_s = max(-32767, min(32767, round(r_val * gain * 32767)))
        pcm.append(l_s)
        pcm.append(r_s)

    out_mp3 = ROOT / "public" / "audio" / "fengskb-theme.mp3"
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
                str(FFMPEG),
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(tmp_wav),
                "-c:a",
                "libmp3lame",
                "-b:a",
                "192k",
                str(out_mp3),
            ],
            check=True,
        )
    finally:
        tmp_wav.unlink(missing_ok=True)

    dur = subprocess.check_output(
        [
            str(FFPROBE),
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(out_mp3),
        ],
        text=True,
    ).strip()
    print(f"Generated {out_mp3} ({dur}s seamless loop, 78 BPM Fmaj9->Em7->Dm9->Cmaj9)")


if __name__ == "__main__":
    main()
