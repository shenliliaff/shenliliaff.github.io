"""Video hard quality gates: resolution, brightness (>=95/255), dark pixel ratio (<35%), tone, and 64-bit dHash.

Uses Pillow when installed, and includes a pure-Python PNG decoder fallback so core QC works
even on minimal Python environments (like macOS built-in Python 3.9).
"""

from __future__ import annotations

import io
import json
from pathlib import Path
import struct
import subprocess
import zlib

from pipeline.config import (
    MAX_DARK_PIXEL_RATIO,
    MIN_ACCEPTABLE_WIDTH,
    MIN_BRIGHTNESS_MEAN,
    PREFERRED_WIDTH,
    ensure_video_scripts_on_path,
)

ensure_video_scripts_on_path()
from platform_utils import find_ffmpeg, find_ffprobe  # noqa: E402


def probe_video(path: Path) -> dict:
    raw = subprocess.check_output(
        [
            str(find_ffprobe()),
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate:format=duration",
            "-of", "json",
            str(path),
        ],
        text=True,
    )
    info = json.loads(raw)
    streams = info.get("streams") or []
    if not streams:
        raise ValueError(f"No video stream in {path}")
    s = streams[0]
    w, h = int(s.get("width", 0)), int(s.get("height", 0))
    return {
        "width": w,
        "height": h,
        "fps": s.get("r_frame_rate", "0/1"),
        "durationSeconds": round(float(info["format"].get("duration", 0.0)), 3),
        "is1080p": max(w, h) >= PREFERRED_WIDTH,
    }


def _decode_rgb_pure_png(png_bytes: bytes) -> tuple[int, int, bytes]:
    """Minimal pure-Python 8-bit RGB PNG decoder (no Pillow dependency required)."""
    if png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid PNG header")
    width = height = 0
    idat = bytearray()
    pos = 8
    while pos < len(png_bytes):
        (length,) = struct.unpack(">I", png_bytes[pos:pos + 4])
        kind = png_bytes[pos + 4:pos + 8]
        body = png_bytes[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", body)
            if (depth, color, interlace) != (8, 2, 0):
                raise ValueError(f"Unsupported PNG format: depth={depth} color={color} interlace={interlace}")
        elif kind == b"IDAT":
            idat += body
        pos += 12 + length
    raw = zlib.decompress(bytes(idat))
    stride = width * 3
    out = bytearray(height * stride)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        ftype = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        if ftype == 1:
            for i in range(3, stride):
                line[i] = (line[i] + line[i - 3]) & 255
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ftype == 3:
            for i in range(stride):
                left = line[i - 3] if i >= 3 else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif ftype == 4:
            for i in range(stride):
                a = line[i - 3] if i >= 3 else 0
                b = prev[i]
                c = prev[i - 3] if i >= 3 else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 255
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return width, height, bytes(out)


def compute_frame_metrics(png_bytes: bytes) -> dict:
    """Compute brightness mean, dark pixel ratio (<60), dominant tone, and 64-bit dHash."""
    try:
        from PIL import Image  # type: ignore

        img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        w, h = img.size
        rgb = img.tobytes()
    except ImportError:
        w, h, rgb = _decode_rgb_pure_png(png_bytes)

    n_px = max(1, w * h)
    r_sum = g_sum = b_sum = 0
    luma_sum = 0.0
    dark_count = 0
    gray = [0.0] * n_px

    for i in range(n_px):
        r = rgb[i * 3]
        g = rgb[i * 3 + 1]
        b = rgb[i * 3 + 2]
        r_sum += r
        g_sum += g
        b_sum += b
        y = 0.299 * r + 0.587 * g + 0.114 * b
        gray[i] = y
        luma_sum += y
        if y < 60.0:
            dark_count += 1

    mean_luma = luma_sum / n_px
    dark_ratio = dark_count / n_px

    r_avg, b_avg = r_sum / n_px, b_sum / n_px
    if r_avg - b_avg > 14:
        tone = "warm"
    elif b_avg - r_avg > 14:
        tone = "cool"
    else:
        tone = "neutral"

    # 64-bit difference hash (dHash) on 9x8 downsampled grid
    bits = 0
    for row in range(8):
        sy = min(h - 1, int((row + 0.5) * h / 8))
        vals = [gray[sy * w + min(w - 1, int((col + 0.5) * w / 9))] for col in range(9)]
        for col in range(8):
            bits = (bits << 1) | (1 if vals[col] > vals[col + 1] else 0)
    dhash = f"{bits:016x}"

    return {
        "brightnessMean": round(mean_luma, 2),
        "darkPixelRatio": round(dark_ratio, 4),
        "tone": tone,
        "dhash": dhash,
    }


def _sample_frame_png(path: Path, at_sec: float, width: int = 160, height: int = 90) -> bytes:
    return subprocess.check_output(
        [
            str(find_ffmpeg()),
            "-v", "error",
            "-ss", f"{max(0.0, at_sec):.3f}",
            "-i", str(path),
            "-frames:v", "1",
            "-vf", f"scale={width}:{height}",
            "-f", "image2pipe",
            "-c:v", "png",
            "-",
        ],
    )


def evaluate_clip(
    path: Path,
    min_width: int = MIN_ACCEPTABLE_WIDTH,
    min_brightness: float = MIN_BRIGHTNESS_MEAN,
    max_dark_ratio: float = MAX_DARK_PIXEL_RATIO,
) -> dict:
    meta = probe_video(path)
    dur = meta["durationSeconds"]
    samples = [
        compute_frame_metrics(_sample_frame_png(path, dur * frac))
        for frac in (0.25, 0.70)
    ]
    avg_brightness = round(sum(s["brightnessMean"] for s in samples) / len(samples), 2)
    avg_dark = round(sum(s["darkPixelRatio"] for s in samples) / len(samples), 4)
    reasons: list[str] = []

    if max(meta["width"], meta["height"]) < min_width:
        reasons.append(f"resolution too low: {meta['width']}x{meta['height']} < {min_width}")
    if avg_brightness < min_brightness:
        reasons.append(f"too dark: brightness {avg_brightness} < {min_brightness}")
    if avg_dark >= max_dark_ratio:
        reasons.append(f"dark pixel ratio too high: {avg_dark:.1%} >= {max_dark_ratio:.0%}")

    return {
        "passed": len(reasons) == 0,
        "reasons": reasons,
        **meta,
        "brightnessMean": avg_brightness,
        "darkPixelRatio": avg_dark,
        "tone": samples[0]["tone"],
        "dhash": samples[0]["dhash"],
    }
