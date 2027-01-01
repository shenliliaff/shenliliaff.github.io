"""Generate a batch-exclusive BGM for the openai-ipo-450-billion-burn XhsVideo batch.

Deterministic pure-Python synthesis: a calm-but-optimistic Rhodes bed
(96 BPM, Am7 -> Fmaj7 -> Cmaj7 -> G6) for a cool-headed story about
OpenAI burning cash ahead of a spring IPO: steady, tense-but-forward current. No external samples, no third-party recordings. Outputs
the batch score to `video/public/media/clips-openai-ipo-450-billion-burn/r1/score.mp3`.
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
BPM = 96.0
BEAT_SEC = 60.0 / BPM
BARS = 18
TOTAL_SEC = BARS * 4 * BEAT_SEC  # ~45s seamless loop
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
    attack_s = 0.016
    two_pi_hz = 2.0 * math.pi * hz

    for i in range(n_samples):
        t = i / SR
        att = min(1.0, t / attack_s)
        rel = min(1.0, (dur_sec - t) / 0.18)
        decay = math.exp(-t * 1.05)
        tine = math.exp(-t * 10.0) * 0.14 * math.sin(3.0 * two_pi_hz * t)
        trem = 1.0 + 0.04 * math.sin(2.0 * math.pi * 2.7 * t)
        val = (
            math.sin(two_pi_hz * t)
            + 0.26 * math.sin(2.0 * two_pi_hz * t)
            + 0.05 * math.sin(4.0 * two_pi_hz * t)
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
        att = min(1.0, t / 0.028)
        rel = min(1.0, (dur_sec - t) / 0.26)
        decay = math.exp(-t * 1.3)
        val = (
            0.85 * math.sin(two_pi_hz * t)
            + 0.15 * math.sin(2.0 * two_pi_hz * t + 0.18)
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
        att = min(1.0, t / 0.04)
        rel = min(1.0, (dur_sec - t) / 0.2)
        decay = math.exp(-t * 0.6)
        val = (
            math.sin(two_pi_hz * t)
            + 0.16 * math.sin(2.0 * two_pi_hz * t)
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
    n_samples = round(0.2 * SR)
    start_idx = round(start_sec * SR)
    for i in range(n_samples):
        t = i / SR
        att = min(1.0, t / 0.007)
        phase = 2.0 * math.pi * (42.0 * t + 16.0 * (1.0 - math.exp(-t * 26.0)) / 26.0)
        val = math.sin(phase) * math.exp(-t * 18.0) * att * amp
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
    rng = random.Random(121722)
    left = [0.0] * TOTAL_SAMPLES
    right = [0.0] * TOTAL_SAMPLES

    # Am7 -> Fmaj7 -> Cmaj7 -> G6 (restless ledger at dawn, still pushing forward)
    progression = [
        (33, [33, 43, 45, 48, 52]),  # Am7
        (29, [29, 41, 45, 48, 52]),  # Fmaj7
        (24, [36, 43, 48, 52, 55]),  # Cmaj7
        (31, [31, 43, 47, 50, 52]),  # G6
    ]

    melody_bars = {
        0: [(2.0, 62, 1.4), (3.5, 60, 1.2)],
        2: [(1.0, 65, 1.3), (3.0, 62, 1.5)],
        4: [(0.5, 67, 1.2), (2.5, 65, 1.2), (3.5, 62, 1.1)],
        6: [(1.5, 60, 1.6), (3.0, 57, 1.4)],
        8: [(1.0, 62, 1.3), (2.5, 65, 1.2)],
        10: [(1.5, 65, 1.4), (3.0, 62, 1.3)],
        12: [(0.5, 67, 1.3), (2.0, 69, 1.4), (3.5, 65, 1.1)],
        14: [(1.5, 62, 1.7), (3.0, 60, 1.8)],
    }

    for bar in range(BARS):
        bar_start = bar * 4 * BEAT_SEC
        bass_midi, chord = progression[bar % 4]

        # Rolled Rhodes chord on beat 1, soft echo on beat 3.5
        for j, m in enumerate(chord):
            roll = j * 0.02 + rng.uniform(-0.005, 0.005)
            vel = 0.05 * rng.uniform(0.9, 1.08)
            pan = -0.42 + (j / max(1, len(chord) - 1)) * 0.84
            add_rhodes_note(
                left, right, bar_start + roll, BEAT_SEC * 3.8, m, vel, pan
            )

        if bar % 4 == 3:
            for j, m in enumerate(chord[1:4]):
                roll = j * 0.016 + rng.uniform(-0.004, 0.004)
                add_rhodes_note(
                    left,
                    right,
                    bar_start + 2.5 * BEAT_SEC + roll,
                    BEAT_SEC * 1.4,
                    m,
                    0.024 * rng.uniform(0.9, 1.1),
                    0.24 if j % 2 == 0 else -0.24,
                )

        # Warm root bass on beat 1 and gentle pickup on beat 3
        add_warm_bass(left, right, bar_start, BEAT_SEC * 2.9, bass_midi, 0.085)
        if bar % 2 == 1:
            add_warm_bass(
                left,
                right,
                bar_start + 3.0 * BEAT_SEC,
                BEAT_SEC * 0.9,
                bass_midi + 7,
                0.042,
            )

        # Sparse felt piano motif in upper register
        if bar in melody_bars:
            for beat_pos, m, dur_beats in melody_bars[bar]:
                t = bar_start + beat_pos * BEAT_SEC + rng.uniform(-0.01, 0.01)
                add_felt_note(
                    left,
                    right,
                    t,
                    dur_beats * BEAT_SEC,
                    m,
                    0.034 * rng.uniform(0.9, 1.08),
                    rng.uniform(-0.28, 0.28),
                )

        # Soft brushed pulse (beats 1 & 3, subtle)
        add_soft_thump(left, right, bar_start, 0.044)
        add_soft_thump(left, right, bar_start + 2.0 * BEAT_SEC, 0.03)

    # Subtle tape air floor (-48 dB)
    pink = 0.0
    for i in range(TOTAL_SAMPLES):
        w = rng.uniform(-1.0, 1.0)
        pink = 0.96 * pink + 0.04 * w
        air = pink * 0.003
        left[i] += air
        right[i] += air * 0.92

    # Warmth low-pass at 2.1 kHz so vocal range stays crystal clear
    left = lowpass_1pole(left, 2100.0)
    right = lowpass_1pole(right, 2100.0)

    peak = max(max(abs(x) for x in left), max(abs(x) for x in right), 1e-6)
    gain = 0.7 / peak  # gentle mastering ceiling (~ -3 dBFS)

    pcm = array.array("h")
    for l_val, r_val in zip(left, right):
        l_s = max(-32767, min(32767, round(l_val * gain * 32767)))
        r_s = max(-32767, min(32767, round(r_val * gain * 32767)))
        pcm.append(l_s)
        pcm.append(r_s)

    out_mp3 = ROOT / "public" / "media" / "clips-openai-ipo-450-billion-burn" / "r1" / "score.mp3"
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
    print(f"Generated {out_mp3} ({dur}s seamless loop, 96 BPM Am7-Fmaj7-Cmaj7-G6)")


if __name__ == "__main__":
    main()
