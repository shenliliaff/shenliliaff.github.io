# -*- coding: utf-8 -*-
"""Generate a WeChat cover (default 1800x766, 2.35:1) from a source image.

Usage:
    python make_cover.py <src> --out <dir> [--name cover.png] [--size 1800x766]

<src> is an image URL or a local file path. The image is center-cropped to the
target aspect ratio, resized with LANCZOS, saved as PNG, and its SHA-256 is
printed as JSON.
"""

import argparse
import hashlib
import io
import json
import os
import sys
import urllib.request

try:
    from PIL import Image
except ImportError:
    sys.stderr.write("[ERROR] Pillow is required. Run: pip install Pillow\n")
    sys.exit(1)


def _load_image(src):
    if src.startswith(("http://", "https://")):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=120).read()
        return Image.open(io.BytesIO(data)).convert("RGB")
    return Image.open(src).convert("RGB")


def main():
    ap = argparse.ArgumentParser(description="Build a WeChat cover image.")
    ap.add_argument("src", help="Image URL or local file path")
    ap.add_argument("--out", required=True, help="Output directory")
    ap.add_argument("--name", default="cover.png", help="Output filename (default: cover.png)")
    ap.add_argument("--size", default="1800x766", help="Target WIDTHxHEIGHT (default: 1800x766)")
    args = ap.parse_args()

    try:
        target_w, target_h = (int(v) for v in args.size.lower().split("x"))
    except ValueError:
        sys.stderr.write("[ERROR] --size must look like 1800x766\n")
        sys.exit(1)

    img = _load_image(args.src)
    iw, ih = img.size
    target_ratio = target_w / target_h
    cur_ratio = iw / ih

    if cur_ratio > target_ratio:
        # Too wide: crop width.
        new_w = int(ih * target_ratio)
        left = (iw - new_w) // 2
        box = (left, 0, left + new_w, ih)
    else:
        # Too tall: crop height.
        new_h = int(iw / target_ratio)
        top = (ih - new_h) // 2
        box = (0, top, iw, top + new_h)

    cover = img.crop(box).resize((target_w, target_h), Image.LANCZOS)

    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, args.name)
    cover.save(path, "PNG", optimize=True)

    sha256 = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print(json.dumps(
        {"path": path, "size": [target_w, target_h], "source_size": [iw, ih], "sha256": sha256},
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
