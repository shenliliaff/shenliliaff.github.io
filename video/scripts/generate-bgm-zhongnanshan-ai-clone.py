"""Batch-specific score for xhs-zhongnanshan-ai-clone (r1).

A restrained "quiet concern" bed in E minor: warm detuned pad, music-box plucks,
sub bass and a sparse soft pulse that only enters in the second half.
Distinct arrangement (tempo, harmony, timbre, seed) from every earlier batch.
Pure Python synthesis -> Remotion's bundled ffmpeg.
Outputs: video/public/media/clips-zhongnanshan-ai-clone/r1/score.mp3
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
OUT_MP3 = ROOT / "public" / "media" / "clips-zhongnanshan-ai-clone" / "r1" / "score.mp3"

SR = 44100
BPM = 70.0
BEAT_SEC = 60.0 / BPM
BARS = 24
TOTAL_SEC = BARS * 4 * BEAT_SEC  # ~82.3s, longer than the 67.8s narration
TOTAL_SAMPLES = round(TOTAL_SEC * SR)
SEED = 20261206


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


def pluck(hz: float, dur_sec: float, amp: float, pan: float):
    """Music-box pluck: fundamental + bell partial + faint 2nd harmonic, exponential decay."""
    two_pi = 2.0 * math.pi
    n = round(dur_sec * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.004)
        rel = min(1.0, (dur_sec - t) / 0.12)
        val = (
            math.sin(two_pi * hz * t) * math.exp(-t * 1.9)
            + 0.30 * math.sin(two_pi * hz * 3.01 * t) * math.exp(-t * 5.5)
            + 0.14 * math.sin(two_pi * hz * 2.0 * t) * math.exp(-t * 3.2)
        ) * att * rel * amp
        yield val, pan


def pad_note(hz: float, dur_sec: float, amp: float, pan: float):
    """Slow-swelling warm pad: two slightly detuned sines plus a soft fifth."""
    two_pi = 2.0 * math.pi
    n = round(dur_sec * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.9)
        rel = min(1.0, (dur_sec - t) / 1.1)
        lfo = 1.0 + 0.08 * math.sin(two_pi * 0.23 * t)
        val = (
            math.sin(two_pi * hz * 0.997 * t)
            + math.sin(two_pi * hz * 1.003 * t)
            + 0.22 * math.sin(two_pi * hz * 1.5 * t)
        ) * att * rel * lfo * amp / 2.22
        yield val, pan


def sub_bass(hz: float, dur_sec: float, amp: float):
    two_pi = 2.0 * math.pi
    n = round(dur_sec * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.05)
        rel = min(1.0, (dur_sec - t) / 0.25)
        val = (math.sin(two_pi * hz * t) + 0.10 * math.sin(two_pi * hz * 2.0 * t)) * att * rel * math.exp(-t * 0.4) * amp
        yield val, 0.0


def soft_pulse(amp: float):
    """Muffled heartbeat-like pulse, no click."""
    n = round(0.22 * SR)
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.012)
        phase = 2.0 * math.pi * (52.0 * t + 20.0 * (1.0 - math.exp(-t * 26.0)) / 26.0)
        yield math.sin(phase) * math.exp(-t * 16.0) * att * amp, 0.0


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

    # 8-bar loop: Em9 -> Cmaj7 -> G6/9 -> Dsus2 -> Am7 -> Bm7 -> Cmaj7 -> Dsus4
    progression = [
        (40, [52, 59, 62, 66, 67]),  # Em9
        (36, [52, 55, 59, 64, 67]),  # Cmaj7
        (43, [50, 55, 59, 62, 64]),  # G6/9
        (38, [50, 57, 59, 62, 64]),  # Dsus2
        (33, [52, 57, 60, 64, 67]),  # Am7
        (35, [50, 54, 57, 62, 66]),  # Bm7
        (36, [52, 55, 59, 64, 67]),  # Cmaj7
        (38, [50, 55, 57, 62, 64]),  # Dsus4
    ]

    # (bar offset in 8-bar loop, beat position, midi, length in beats)
    motif_a = [(0, 0.5, 76, 1.5), (0, 2.5, 74, 1.0), (1, 1.0, 72, 2.0),
               (2, 0.5, 74, 1.0), (2, 2.0, 71, 1.5), (3, 1.5, 69, 2.0)]
    motif_b = [(4, 0.5, 72, 1.0), (4, 2.0, 76, 1.5), (5, 1.0, 78, 1.5), (5, 3.0, 74, 1.0),
               (6, 0.5, 76, 2.0), (7, 1.5, 74, 1.0), (7, 3.0, 71, 1.0)]

    for bar in range(BARS):
        bar_start = bar * 4 * BEAT_SEC
        bass_midi, chord = progression[bar % 8]
        loop_bar = bar % 8

        for j, m in enumerate(chord):
            hz = midi_to_hz(m)
            pan = -0.42 + (j / (len(chord) - 1)) * 0.84
            _mix(left, right, bar_start, pad_note(hz, BEAT_SEC * 4.1, 0.030 * rng.uniform(0.92, 1.08), pan))

        _mix(left, right, bar_start, sub_bass(midi_to_hz(bass_midi), BEAT_SEC * 2.4, 0.085))
        if loop_bar in (2, 5, 7):
            _mix(left, right, bar_start + 3.0 * BEAT_SEC, sub_bass(midi_to_hz(bass_midi + 7), BEAT_SEC * 0.95, 0.040))

        motif = motif_a if loop_bar < 4 else motif_b
        if bar < 4 and loop_bar % 2 == 1:
            motif = []
        for off, beat_pos, m, dur_beats in motif:
            t = bar_start + beat_pos * BEAT_SEC + rng.uniform(-0.006, 0.006)
            _mix(left, right, t, pluck(midi_to_hz(m), dur_beats * BEAT_SEC, 0.040 * rng.uniform(0.9, 1.08), rng.uniform(-0.3, 0.3)))

        # arpeggiated low pluck on the off-beat, sparse
        if loop_bar % 2 == 1:
            for k in range(3):
                t = bar_start + (1.5 + k * 0.75) * BEAT_SEC
                m = chord[(k + 1) % len(chord)] - 12
                _mix(left, right, t, pluck(midi_to_hz(m), BEAT_SEC * 0.9, 0.020, -0.15 if k % 2 else 0.15))

        if bar >= 10:
            _mix(left, right, bar_start, soft_pulse(0.036 if bar < 18 else 0.044))
            if bar >= 16:
                _mix(left, right, bar_start + 2.0 * BEAT_SEC, soft_pulse(0.024))

    pink = 0.0
    for i in range(TOTAL_SAMPLES):
        w = rng.uniform(-1.0, 1.0)
        pink = 0.965 * pink + 0.035 * w
        air = pink * 0.0022
        left[i] += air
        right[i] += air * 0.85

    left = lowpass_1pole(left, 2600.0)
    right = lowpass_1pole(right, 2600.0)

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
    print(f"Generated {OUT_MP3} ({dur}s, 70 BPM Em9->Cmaj7->G6/9->Dsus2->Am7->Bm7->Cmaj7->Dsus4, seed {SEED})")


if __name__ == "__main__":
    main()
