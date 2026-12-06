"""Build a contact sheet (3 columns x 4 rows, 640x360 tiles) from clips for watermark checks.

Usage: python contact-sheet.py <out.png> <clip.mp4> [<clip.mp4> ...]
Each clip contributes two tiles sampled at 25% and 70% of its duration.
Uses Remotion's bundled ffmpeg (minimal build: scale + png pipe) and a pure-Python PNG codec.
"""

from __future__ import annotations

import json
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffmpeg.exe"
FFPROBE = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffprobe.exe"
COLS, ROWS, TW, TH = 3, 4, 640, 360
BG = (32, 32, 32)


def probe(path: Path) -> tuple[int, int, float]:
    info = json.loads(subprocess.check_output(
        [str(FFPROBE), "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height:format=duration", "-of", "json", str(path)],
        text=True,
    ))
    s = info["streams"][0]
    return int(s["width"]), int(s["height"]), float(info["format"]["duration"])


def tile_rgb(path: Path, at_sec: float, w: int, h: int) -> bytes:
    png = subprocess.check_output(
        [str(FFMPEG), "-v", "error", "-ss", f"{at_sec:.3f}", "-i", str(path),
         "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "image2pipe", "-c:v", "png", "-"],
    )
    return decode_png_rgb(png, w, h)


def decode_png_rgb(data: bytes, w: int, h: int) -> bytes:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("not a png")
    idat = bytearray()
    pos = 8
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", body)
            if (width, height, depth, color, interlace) != (w, h, 8, 2, 0):
                raise SystemExit(f"unexpected png header {(width, height, depth, color, interlace)}")
        elif kind == b"IDAT":
            idat += body
        pos += 12 + length
    raw = zlib.decompress(bytes(idat))
    stride = w * 3
    out = bytearray(h * stride)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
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
        elif ftype != 0:
            raise SystemExit(f"unsupported png filter {ftype}")
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return bytes(out)


def write_png(path: Path, width: int, height: int, rgb: bytes) -> None:
    stride = width * 3
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
        + chunk(b"IEND", b""),
    )


def main() -> None:
    out = Path(sys.argv[1])
    sources = [Path(p) for p in sys.argv[2:]]
    if len(sources) * 2 > COLS * ROWS:
        raise SystemExit(f"too many clips: {len(sources)}")
    sheet = bytearray(bytes(BG) * (COLS * TW * ROWS * TH))
    for i, src in enumerate(sources):
        w, h, total = probe(src)
        ratio = min(TW / w, TH / h)
        tw, th = max(2, int(w * ratio) // 2 * 2), max(2, int(h * ratio) // 2 * 2)
        for j, frac in enumerate((0.25, 0.7)):
            slot = i * 2 + j
            col, row = slot % COLS, slot // COLS
            frame = tile_rgb(src, total * frac, tw, th)
            expected = tw * th * 3
            if len(frame) < expected:
                raise SystemExit(f"short frame from {src.name} at {frac}")
            ox, oy = col * TW + (TW - tw) // 2, row * TH + (TH - th) // 2
            stride = COLS * TW * 3
            for y in range(th):
                start = (oy + y) * stride + ox * 3
                sheet[start:start + tw * 3] = frame[y * tw * 3:(y + 1) * tw * 3]
    out.parent.mkdir(parents=True, exist_ok=True)
    write_png(out, COLS * TW, ROWS * TH, bytes(sheet))
    print("wrote", out)


if __name__ == "__main__":
    main()
