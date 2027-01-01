"""Batch-specific score for xhs-tencent-ai-quota-apology (r1).

A restrained "office deadline" bed in D minor: felt electric-piano chords,
warm pad, sub bass, a soft clock tick-tock that enters after the opening bars
and a sparse glass-pluck melody in the second half.
Distinct arrangement (tempo, harmony, timbre, seed) from every earlier batch.
Pure Python synthesis -> Remotion's bundled ffmpeg.
Outputs: video/public/media/clips-tencent-ai-quota-apology/r1/score.mp3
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
OUT_MP3 = ROOT / "public" / "media" / "clips-fifteen-minutes-to-a-human" / "r1" / "score.mp3"

SR = 44100
BPM = 78.0
BEAT_SEC = 60.0 / BPM
BARS = 17
TOTAL_SEC = BARS * 4 * BEAT_SEC  # ~52.3s, longer than the 49.4s narration
TOTAL_SAMPLES = round(TOTAL_SEC * SR)
SEED = 20261207


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def _mix(left: list[float], right: list[float], start_sec: float, gen) -> None:
    """Lay a mono generator (yielding float samples) into the stereo bed, centered with a pan."""
    start_idx = round(start_sec * SR)
    for i, (val, pan) in enumerate(gen):
        idx = (start_idx + i) % TOTAL_SAMPLES
        l_gain = math.sqrt((1.0 - pan) * 0.5)
        r_gain = math.sqrt((1.0 + pan) * 0.5)
        left[idx] += val * l_gain
        right[idx] += val * r_gain


def felt_ep(hz: float, dur_sec: float, amp: float, pan: float):
    """Felt electric piano: soft fundamental, mild 2nd/3rd harmonics, quick but rounded decay."""
    two_pi = 2.0 * math.pi
    n = round(dur_sec * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.010)
        rel = min(1.0, (dur_sec - t) / 0.20)
        val = (
            math.sin(two_pi * hz * t)
            + 0.34 * math.sin(two_pi * hz * 2.0 * t) * math.exp(-t * 2.6)
            + 0.11 * math.sin(two_pi * hz * 3.0 * t) * math.exp(-t * 5.0)
        ) * math.exp(-t * 1.55) * att * rel * amp
        yield val, pan


def glass_pluck(hz: float, dur_sec: float, amp: float, pan: float):
    """Glassy pluck: fundamental + slightly inharmonic bell partial, long tail."""
    two_pi = 2.0 * math.pi
    n = round(dur_sec * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.005)
        rel = min(1.0, (dur_sec - t) / 0.14)
        val = (
            math.sin(two_pi * hz * t) * math.exp(-t * 1.5)
            + 0.22 * math.sin(two_pi * hz * 2.01 * t) * math.exp(-t * 3.4)
            + 0.10 * math.sin(two_pi * hz * 4.03 * t) * math.exp(-t * 7.5)
        ) * att * rel * amp
        yield val, pan


def pad_note(hz: float, dur_sec: float, amp: float, pan: float):
    """Warm pad: detuned pair plus octave shimmer, slow swell and slow release."""
    two_pi = 2.0 * math.pi
    n = round(dur_sec * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 1.2)
        rel = min(1.0, (dur_sec - t) / 1.4)
        lfo = 1.0 + 0.07 * math.sin(two_pi * 0.19 * t)
        val = (
            math.sin(two_pi * hz * 0.996 * t)
            + math.sin(two_pi * hz * 1.004 * t)
            + 0.28 * math.sin(two_pi * hz * 2.0 * t)
            + 0.10 * math.sin(two_pi * hz * 3.0 * t)
        ) * att * rel * lfo * amp / 2.38
        yield val, pan


def sub_bass(hz: float, dur_sec: float, amp: float):
    two_pi = 2.0 * math.pi
    n = round(dur_sec * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.06)
        rel = min(1.0, (dur_sec - t) / 0.30)
        val = (math.sin(two_pi * hz * t) + 0.12 * math.sin(two_pi * hz * 2.0 * t)) * att * rel * math.exp(-t * 0.35) * amp
        yield val, 0.0


def tick(hz: float, amp: float, pan: float):
    """Dry clock tick: very short damped sine, no click transient."""
    two_pi = 2.0 * math.pi
    n = round(0.045 * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.002)
        yield math.sin(two_pi * hz * t) * math.exp(-t * 130.0) * att * amp, pan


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
    rng = random.Random(SEED)
    left = [0.0] * TOTAL_SAMPLES
    right = [0.0] * TOTAL_SAMPLES

    # 4-bar loop: Dm9 -> Bbmaj7 -> Gm7 -> A7sus4
    progression = [
        (38, [53, 57, 60, 64, 65]),  # Dm9
        (34, [53, 58, 62, 65, 69]),  # Bbmaj7
        (43, [53, 58, 62, 65, 67]),  # Gm7
        (45, [52, 57, 62, 64, 67]),  # A7sus4
    ]

    # (bar offset in 4-bar loop, beat position, midi, length in beats)
    motif_a = [(0, 1.5, 77, 1.5), (1, 0.5, 74, 2.0), (2, 2.5, 72, 1.5), (3, 1.0, 69, 2.5)]
    motif_b = [(0, 0.5, 81, 1.5), (1, 2.0, 77, 1.5), (2, 1.0, 74, 2.0), (3, 2.5, 76, 1.5)]

    for bar in range(BARS):
        bar_start = bar * 4 * BEAT_SEC
        bass_midi, chord = progression[bar % 4]
        loop_bar = bar % 4

        # pad bed
        for j, m in enumerate(chord):
            pan = -0.40 + (j / (len(chord) - 1)) * 0.80
            _mix(left, right, bar_start, pad_note(midi_to_hz(m), BEAT_SEC * 4.2, 0.026 * rng.uniform(0.93, 1.07), pan))

        # felt EP: chord on beat 1, softer answer on the "and" of beat 2
        for j, m in enumerate(chord):
            pan = 0.36 - (j / (len(chord) - 1)) * 0.72
            _mix(left, right, bar_start, felt_ep(midi_to_hz(m + 12), BEAT_SEC * 2.6, 0.030, pan))
        if loop_bar in (0, 2):
            for j, m in enumerate(chord[1:4]):
                _mix(left, right, bar_start + 2.5 * BEAT_SEC,
                     felt_ep(midi_to_hz(m + 12), BEAT_SEC * 1.4, 0.017, -0.22 + j * 0.22))

        _mix(left, right, bar_start, sub_bass(midi_to_hz(bass_midi), BEAT_SEC * 2.8, 0.082))
        if loop_bar == 3:
            _mix(left, right, bar_start + 3.0 * BEAT_SEC, sub_bass(midi_to_hz(bass_midi - 5), BEAT_SEC * 0.9, 0.036))

        # clock tick-tock: enters at bar 4, thins out again for the closing bars
        if 4 <= bar < 20:
            for beat in range(4):
                hz = 1850.0 if beat % 2 == 0 else 1380.0
                amp = 0.020 if beat % 2 == 0 else 0.013
                _mix(left, right, bar_start + beat * BEAT_SEC + rng.uniform(-0.004, 0.004),
                     tick(hz, amp, -0.18 if beat % 2 == 0 else 0.18))

        # sparse glass melody in the second half
        if bar >= 8:
            motif = motif_a if loop_bar < 2 else motif_b
            for _off, beat_pos, m, dur_beats in motif:
                t = bar_start + beat_pos * BEAT_SEC + rng.uniform(-0.006, 0.006)
                _mix(left, right, t,
                     glass_pluck(midi_to_hz(m), dur_beats * BEAT_SEC, 0.034 * rng.uniform(0.9, 1.08), rng.uniform(-0.28, 0.28)))

    pink = 0.0
    for i in range(TOTAL_SAMPLES):
        w = rng.uniform(-1.0, 1.0)
        pink = 0.965 * pink + 0.035 * w
        air = pink * 0.0020
        left[i] += air
        right[i] += air * 0.88

    left = lowpass_1pole(left, 2400.0)
    right = lowpass_1pole(right, 2400.0)

    peak = max(max(abs(x) for x in left), max(abs(x) for x in right), 1e-6)
    gain = 0.7 / peak

    pcm = array.array("h")
    for l_val, r_val in zip(left, right):
        pcm.append(max(-32767, min(32767, round(l_val * gain * 32767))))
        pcm.append(max(-32767, min(32767, round(r_val * gain * 32767))))

    OUT_MP3.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_wav = Path(tmp.name)
    try:
        with wave.open(str(tmp_wav), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        subprocess.run(
            [str(FFMPEG), "-y", "-loglevel", "error", "-i", str(tmp_wav),
             "-c:a", "libmp3lame", "-b:a", "192k", str(OUT_MP3)],
            check=True,
        )
    finally:
        tmp_wav.unlink(missing_ok=True)

    dur = subprocess.check_output(
        [str(FFPROBE), "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(OUT_MP3)],
        text=True,
    ).strip()
    print(f"Generated {OUT_MP3} ({dur}s, 78 BPM Dm9->Bbmaj7->Gm7->A7sus4, seed {SEED})")


if __name__ == "__main__":
    main()
