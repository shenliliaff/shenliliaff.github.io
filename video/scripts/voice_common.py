"""Shared natural-rate online synthesis and measured sentence timing."""

import array
import json
import math
from pathlib import Path
import random
import re
import subprocess
import tempfile
import wave

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffmpeg.exe"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"
SR = 44100


async def synthesize(text, voice, audio, metadata, offset_ms=250):
    audio.parent.mkdir(parents=True, exist_ok=True)
    await edge_tts.Communicate(
        text, voice, rate="+0%", boundary="SentenceBoundary",
        connect_timeout=20, receive_timeout=60,
    ).save(str(audio), str(metadata))
    duration = float(subprocess.check_output([
        str(FFPROBE), "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio),
    ], text=True).strip())
    captions = []
    for line in metadata.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event["type"] != "SentenceBoundary":
            continue
        start = event["offset"] / 10000 + offset_ms
        end = start + event["duration"] / 10000
        captions.append({
            "text": event["text"], "startMs": round(start), "endMs": round(end),
            "timestampMs": None, "confidence": None,
        })
    if not captions or duration <= 0:
        raise ValueError(f"Missing speech or timing data: {voice}")
    # Service sentence boundaries can overlap slightly around punctuation.
    for current, following in zip(captions, captions[1:]):
        current["endMs"] = min(current["endMs"], following["startMs"])
    for caption in captions:
        if caption["startMs"] >= caption["endMs"]:
            raise ValueError(f"Invalid sentence timing: {caption}")
    if captions[-1]["endMs"] > duration * 1000 + offset_ms + 100:
        raise ValueError(f"Caption exceeds audio: {voice}")
    return duration, captions


def _decode_mp3_mono(mp3_path: Path) -> list[float]:
    wav_path = mp3_path.with_suffix(".wav")
    subprocess.run([
        str(FFMPEG), "-y", "-loglevel", "error",
        "-i", str(mp3_path),
        "-ac", "1", "-ar", str(SR),
        "-c:a", "pcm_s16le",
        str(wav_path),
    ], check=True)
    with wave.open(str(wav_path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    pcm = array.array("h")
    pcm.frombytes(raw)
    return [s / 32768.0 for s in pcm]


def _trim_and_fade(samples: list[float], threshold: float = 0.0045) -> list[float]:
    n = len(samples)
    if n == 0:
        return []
    first = 0
    while first < n and abs(samples[first]) < threshold:
        first += 1
    last = n - 1
    while last > first and abs(samples[last]) < threshold:
        last -= 1
    if first >= last:
        return samples
    pad_pre = round(0.016 * SR)
    pad_post = round(0.022 * SR)
    start = max(0, first - pad_pre)
    end = min(n, last + pad_post)
    out = samples[start:end]
    fade_in = min(round(0.012 * SR), len(out) // 4)
    fade_out = min(round(0.018 * SR), len(out) // 4)
    for i in range(fade_in):
        out[i] *= 0.5 * (1.0 - math.cos(math.pi * i / max(1, fade_in)))
    for i in range(fade_out):
        idx = len(out) - 1 - i
        out[idx] *= 0.5 * (1.0 - math.cos(math.pi * i / max(1, fade_out)))
    return out


def _biquad(samples: list[float], b0: float, b1: float, b2: float, a1: float, a2: float) -> list[float]:
    out = [0.0] * len(samples)
    x1 = x2 = y1 = y2 = 0.0
    for i, x0 in enumerate(samples):
        y0 = b0 * x0 + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        out[i] = y0
        x2, x1 = x1, x0
        y2, y1 = y1, y0
    return out


def _highpass_coeffs(fc: float, q: float = 0.707) -> tuple[float, float, float, float, float]:
    w0 = 2.0 * math.pi * fc / SR
    alpha = math.sin(w0) / (2.0 * q)
    cos_w0 = math.cos(w0)
    a0 = 1.0 + alpha
    return (
        ((1.0 + cos_w0) / 2.0) / a0,
        (-(1.0 + cos_w0)) / a0,
        ((1.0 + cos_w0) / 2.0) / a0,
        (-2.0 * cos_w0) / a0,
        (1.0 - alpha) / a0,
    )


def _peaking_coeffs(fc: float, gain_db: float, q: float) -> tuple[float, float, float, float, float]:
    a = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * fc / SR
    alpha = math.sin(w0) / (2.0 * q)
    cos_w0 = math.cos(w0)
    a0 = 1.0 + alpha / a
    return (
        (1.0 + alpha * a) / a0,
        (-2.0 * cos_w0) / a0,
        (1.0 - alpha * a) / a0,
        (-2.0 * cos_w0) / a0,
        (1.0 - alpha / a) / a0,
    )


def _lowshelf_coeffs(fc: float, gain_db: float, slope: float = 0.8) -> tuple[float, float, float, float, float]:
    a = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * fc / SR
    cos_w0 = math.cos(w0)
    sin_w0 = math.sin(w0)
    alpha = sin_w0 / 2.0 * math.sqrt((a + 1.0 / a) * (1.0 / slope - 1.0) + 2.0)
    two_sqrt_a_alpha = 2.0 * math.sqrt(a) * alpha
    a0 = (a + 1.0) + (a - 1.0) * cos_w0 + two_sqrt_a_alpha
    return (
        (a * ((a + 1.0) - (a - 1.0) * cos_w0 + two_sqrt_a_alpha)) / a0,
        (2.0 * a * ((a - 1.0) - (a + 1.0) * cos_w0)) / a0,
        (a * ((a + 1.0) - (a - 1.0) * cos_w0 - two_sqrt_a_alpha)) / a0,
        (-2.0 * ((a - 1.0) + (a + 1.0) * cos_w0)) / a0,
        ((a + 1.0) + (a - 1.0) * cos_w0 - two_sqrt_a_alpha) / a0,
    )


def _master_voice(samples: list[float]) -> list[float]:
    # Close-mic warmth: clean sub-rumble, add chest warmth, soften metallic Edge TTS sibilance.
    x = _biquad(samples, *_highpass_coeffs(85.0))
    x = _biquad(x, *_lowshelf_coeffs(195.0, 1.8))
    x = _biquad(x, *_peaking_coeffs(3400.0, -2.0, 1.1))
    # Gentle 1-pole low-pass at 8.8 kHz to smooth high-frequency synthetic buzz
    rc = 1.0 / (2.0 * math.pi * 8800.0)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    lp = 0.0
    for i, val in enumerate(x):
        lp = lp + alpha * (val - lp)
        x[i] = lp

    # Gentle loudness leveling + soft saturation ceiling
    sq_sum = sum(v * v for v in x if abs(v) > 0.01)
    active_count = max(1, sum(1 for v in x if abs(v) > 0.01))
    rms = math.sqrt(sq_sum / active_count)
    target_rms = 0.165
    gain = min(2.2, target_rms / max(rms, 1e-4))
    out = [0.0] * len(x)
    for i, v in enumerate(x):
        s = v * gain
        if abs(s) > 0.72:
            s = math.copysign(0.72 + 0.15 * math.tanh((abs(s) - 0.72) / 0.15), s)
        out[i] = max(-0.88, min(0.88, s))
    return out


def _split_clauses(text: str) -> list[tuple[str, int]]:
    # Split dramatic colon / em-dash reveals for natural spoken breath while preserving full caption text.
    parts = re.split(r"(：|——)", text)
    if len(parts) <= 1:
        return [(text, 0)]
    clauses: list[tuple[str, int]] = []
    i = 0
    while i < len(parts):
        seg = parts[i]
        if i + 1 < len(parts) and parts[i + 1] in ("：", "——"):
            seg += parts[i + 1]
            pause_ms = 185 if parts[i + 1] == "：" else 170
            i += 2
        else:
            pause_ms = 0
            i += 1
        seg = seg.strip()
        if seg:
            clauses.append((seg, pause_ms))
    return clauses or [(text, 0)]


def _default_prosody(text: str, idx: int, total: int) -> tuple[str, str, int]:
    is_last = idx == total - 1
    is_before_last = idx == total - 2
    has_question = "？" in text or "?" in text
    has_reveal = "：" in text or "——" in text
    is_short = len(text) <= 18

    if idx == 0:
        rate, pitch = "-3%", "-2Hz"
    elif is_last:
        rate, pitch = "-6%", "-3Hz"
    elif is_short or has_reveal or has_question:
        rate, pitch = "-4%", "-2Hz"
    else:
        rate, pitch = "-2%", "-1Hz"

    if is_last:
        pause_ms = 340
    elif is_before_last:
        pause_ms = 500
    elif has_question or has_reveal or is_short:
        pause_ms = 420
    else:
        pause_ms = 270
    return rate, pitch, pause_ms


async def synthesize_humanized(
    sentences: list[str | dict],
    voice: str,
    audio: Path,
    metadata: Path,
    lead_in_ms: int = 220,
) -> tuple[float, list[dict]]:
    """Synthesize sentence-by-sentence with natural human pauses, micro-cadence, and close-mic warmth."""
    audio.parent.mkdir(parents=True, exist_ok=True)
    total = len(sentences)
    timeline_chunks: list[float] = [0.0] * round(lead_in_ms / 1000.0 * SR)
    captions: list[dict] = []
    meta_records: list[dict] = []

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        for idx, item in enumerate(sentences):
            if isinstance(item, dict):
                text = item["text"]
                def_rate, def_pitch, def_pause = _default_prosody(text, idx, total)
                rate = item.get("rate", def_rate)
                pitch = item.get("pitch", def_pitch)
                pause_ms = int(item.get("pauseAfterMs", def_pause))
            else:
                text = item
                rate, pitch, pause_ms = _default_prosody(text, idx, total)

            clauses = _split_clauses(text)
            speech_start_sample = len(timeline_chunks)
            for c_idx, (clause_text, intra_pause_ms) in enumerate(clauses):
                chunk_mp3 = tmp_path / f"s{idx:02d}_c{c_idx:02d}.mp3"
                await edge_tts.Communicate(
                    clause_text,
                    voice,
                    rate=rate,
                    pitch=pitch,
                    connect_timeout=20,
                    receive_timeout=60,
                ).save(str(chunk_mp3))
                pcm = _trim_and_fade(_decode_mp3_mono(chunk_mp3))
                timeline_chunks.extend(pcm)
                if c_idx < len(clauses) - 1 and intra_pause_ms > 0:
                    timeline_chunks.extend([0.0] * round(intra_pause_ms / 1000.0 * SR))

            speech_end_sample = len(timeline_chunks)
            start_ms = max(0, round(speech_start_sample / SR * 1000) - 30)
            end_ms = round(speech_end_sample / SR * 1000) + min(110, max(40, pause_ms // 2))
            captions.append({
                "text": text,
                "startMs": start_ms,
                "endMs": end_ms,
                "timestampMs": None,
                "confidence": None,
            })
            meta_records.append({
                "idx": idx,
                "text": text,
                "rate": rate,
                "pitch": pitch,
                "pauseAfterMs": pause_ms,
                "startMs": start_ms,
                "endMs": end_ms,
            })
            timeline_chunks.extend([0.0] * round(pause_ms / 1000.0 * SR))

    # Add subtle natural room-air floor (-62 dB) so pauses feel organic instead of digital mute
    rng = random.Random(20261130)
    pink = 0.0
    for i in range(len(timeline_chunks)):
        pink = 0.96 * pink + 0.04 * rng.uniform(-1.0, 1.0)
        timeline_chunks[i] += pink * 0.0008

    mastered = _master_voice(timeline_chunks)
    pcm_out = array.array("h", (max(-32767, min(32767, round(v * 32767))) for v in mastered))

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_wav_file:
        tmp_wav = Path(tmp_wav_file.name)
    try:
        with wave.open(str(tmp_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm_out.tobytes())
        subprocess.run(
            [
                str(FFMPEG), "-y", "-loglevel", "error",
                "-i", str(tmp_wav),
                "-c:a", "libmp3lame", "-b:a", "192k",
                str(audio),
            ],
            check=True,
        )
    finally:
        tmp_wav.unlink(missing_ok=True)

    duration = float(subprocess.check_output([
        str(FFPROBE), "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio),
    ], text=True).strip())

    for current, following in zip(captions, captions[1:]):
        current["endMs"] = min(current["endMs"], following["startMs"])

    meta_records_lines = [json.dumps(r, ensure_ascii=False) for r in meta_records]
    metadata.write_text("\n".join(meta_records_lines) + "\n", encoding="utf-8")
    return duration, captions
