# -*- coding: utf-8 -*-
"""Remove the bottom-right "AI生成" provenance watermark added by image_gen.

Auto-detects the watermark in the bottom-right corner of the base image and
inpaints it with a smooth vertical gradient sampled from the surrounding
background plus subtle film grain, then softens the patch boundary.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = r"c:\Code\shenliliaff.github.io\output\wechat\2026-12-07-ai-pays-your-bill\电影级写实科技编辑风格摄影作品_特写一部置于深色木纹桌面上的_2026-12-07T02-28-18.png"
OUT = r"c:\Code\shenliliaff.github.io\output\wechat\2026-12-07-ai-pays-your-bill\_clean.png"

img = Image.open(SRC).convert("RGB")
arr = np.array(img).astype(np.int16)
H, W, _ = arr.shape
lum = arr.mean(axis=2)

# Auto-detect watermark: bright pixels in the bottom-right corner region.
x0, x1, y0, y1 = W - 260, W, H - 200, H
sub = lum[y0:y1, x0:x1]
mask = sub > 95
ys, xs = np.nonzero(mask)
if ys.size == 0:
    raise SystemExit("no watermark detected in bottom-right corner")
bx0, by0 = x0 + xs.min(), y0 + ys.min()
bx1, by1 = x0 + xs.max(), y0 + ys.max()
print("raw watermark bbox:", (bx0, by0, bx1, by1), "size", (bx1 - bx0 + 1, by1 - by0 + 1))

# Expand with padding and clamp.
pad = 10
px0, py0 = max(0, bx0 - pad), max(0, by0 - pad)
px1, py1 = min(W - 1, bx1 + pad), min(H - 1, by1 + pad)
print("padded bbox:", (px0, py0, px1, py1), "size", (px1 - px0 + 1, py1 - py0 + 1))

# Background from a border ring around the padded box (excluding interior).
ring = 16
rx0, ry0 = max(0, px0 - ring), max(0, py0 - ring)
rx1, ry1 = min(W - 1, px1 + ring), min(H - 1, py1 + ring)
bg = []
for c in range(3):
    band = arr[ry0:ry1, rx0:rx1, c].copy()
    ix0, iy0 = px0 - rx0, py0 - ry0
    ix1, iy1 = px1 - rx0 + 1, py1 - ry0 + 1
    band[iy0:iy1, ix0:ix1] = -1000
    vals = band[band > -500]
    bg.append(float(np.median(vals)) if vals.size else 0.0)
bg = np.array(bg)
print("estimated background color:", bg)

# Fill the padded box with a smooth vertical gradient sampled from above/below.
new = arr.astype(np.float32).copy()
for c in range(3):
    top = arr[ry0:py0, px0:px1, c]
    bot = arr[py1:ry1, px0:px1, c]
    topv = float(np.median(top)) if top.size else bg[c]
    botv = float(np.median(bot)) if bot.size else bg[c]
    hh = py1 - py0 + 1
    ramp = np.linspace(topv, botv, hh, dtype=np.float32)
    new[py0:py1 + 1, px0:px1 + 1, c] = ramp[:, None]

# Subtle film grain so the patch blends with the rest of the frame.
rng = np.random.default_rng(20261207)
noise = rng.normal(0, 2.2, (py1 - py0 + 1, px1 - px0 + 1))
new[py0:py1 + 1, px0:px1 + 1] += noise[:, :, None]

# Soften the patch boundary.
patched = Image.fromarray(np.clip(new, 0, 255).astype(np.uint8), "RGB")
mask_im = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask_im).rectangle((px0, py0, px1, py1), fill=255)
mask_im = mask_im.filter(ImageFilter.GaussianBlur(6))
final = Image.composite(patched, img, mask_im)
final.save(OUT, "PNG", optimize=True)

# Verify: peak brightness inside the patch should now match surrounding dark bg.
chk = np.array(final.convert("RGB")).astype(np.int16)[py0:py1 + 1, px0:px1 + 1].mean(axis=2)
print("saved", OUT, "| patch max lum now", int(chk.max()), "(was", int(mask.max() and lum[by0:by1+1, bx0:bx1+1].max()), ")")
