from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDTH = 1800
HEIGHT = 766
SEED = 20261204
OUT = Path(__file__).with_name("cover.png")

rng = np.random.default_rng(SEED)
yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
nx = xx / WIDTH
ny = yy / HEIGHT

r = 8 + 12 * (1 - ny) + 18 * np.exp(-((nx - 0.28) / 0.30) ** 2)
g = 13 + 23 * (1 - ny) + 42 * np.exp(-((nx - 0.28) / 0.30) ** 2)
b = 19 + 31 * (1 - ny) + 52 * np.exp(-((nx - 0.28) / 0.30) ** 2)

# Warm amber light from the desk edge.
amber = np.exp(-((nx - 0.82) / 0.13) ** 2) * np.exp(-((ny - 0.72) / 0.26) ** 2)
r += amber * 64
g += amber * 38
b += amber * 12

# Cyan rim light above the screen.
cyan = np.exp(-((nx - 0.52) / 0.24) ** 2) * np.exp(-((ny - 0.18) / 0.16) ** 2)
r += cyan * 8
g += cyan * 54
b += cyan * 68

bg = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
canvas = Image.fromarray(bg, "RGB").convert("RGBA")

# Out-of-focus background hints.
bokeh = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
bd = ImageDraw.Draw(bokeh)
for _ in range(34):
    bx = int(rng.uniform(80, WIDTH - 80))
    by = int(rng.uniform(40, HEIGHT * 0.48))
    rad = int(rng.uniform(8, 24))
    col = (104, 224, 224, int(rng.uniform(18, 44))) if rng.random() < 0.7 else (255, 173, 92, int(rng.uniform(18, 38)))
    bd.ellipse((bx-rad, by-rad, bx+rad, by+rad), fill=col)
bokeh = bokeh.filter(ImageFilter.GaussianBlur(16))
canvas = Image.alpha_composite(canvas, bokeh)

# Polished editing desk with perspective.
desk = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
dd = ImageDraw.Draw(desk)
dd.polygon([(0, 560), (1800, 520), (1800, 766), (0, 766)], fill=(7, 12, 16, 255))
dd.line([(0, 560), (1800, 520)], fill=(89, 145, 148, 180), width=3)
for i in range(18):
    x = i * 120 - 80
    dd.line([(x, 766), (x + 180, 520)], fill=(33, 43, 48, 95), width=2)
canvas = Image.alpha_composite(canvas, desk)

# Central editing monitor, slightly in perspective.
monitor = Image.new("RGBA", (820, 520), (0, 0, 0, 0))
md = ImageDraw.Draw(monitor)
md.rounded_rectangle((18, 18, 802, 502), radius=24, fill=(5, 12, 16, 255), outline=(105, 170, 174, 230), width=5)
md.rounded_rectangle((42, 42, 778, 478), radius=14, fill=(12, 25, 30, 255), outline=(28, 54, 59, 255), width=3)

# Timeline and video preview.
md.rounded_rectangle((68, 68, 752, 310), radius=10, fill=(18, 34, 40, 255))
md.polygon([(68, 310), (752, 310), (752, 235), (620, 170), (470, 235), (348, 142), (210, 256), (68, 220)], fill=(25, 68, 72, 255))
md.polygon([(68, 310), (752, 310), (752, 270), (690, 220), (560, 250), (420, 190), (260, 275), (68, 248)], fill=(13, 46, 52, 255))
md.ellipse((336, 138, 486, 288), fill=(42, 78, 78, 255), outline=(104, 190, 185, 220), width=4)
md.polygon([(391, 178), (447, 213), (391, 248)], fill=(176, 226, 219, 220))

# Timeline tracks.
md.rectangle((68, 338, 752, 346), fill=(44, 64, 68, 255))
md.rectangle((68, 362, 752, 370), fill=(44, 64, 68, 255))
md.rectangle((68, 386, 752, 394), fill=(44, 64, 68, 255))
md.rectangle((88, 334, 330, 350), fill=(41, 131, 132, 210))
md.rectangle((320, 358, 610, 374), fill=(121, 91, 58, 210))
md.rectangle((156, 382, 470, 398), fill=(57, 99, 122, 210))
md.line((516, 328, 516, 430), fill=(233, 143, 87, 255), width=4)

# Warning panel at lower left of screen.
md.rounded_rectangle((68, 420, 344, 458), radius=8, fill=(89, 35, 29, 235), outline=(220, 104, 72, 255), width=3)
md.ellipse((86, 431, 102, 447), fill=(244, 132, 79, 255))

monitor = monitor.filter(ImageFilter.GaussianBlur(radius=0.35))
canvas.alpha_composite(monitor, (490, 82))

# Connection line and severed interface node.
interface = Image.new("RGBA", (650, 300), (0, 0, 0, 0))
idraw = ImageDraw.Draw(interface)
idraw.line((55, 150, 248, 150), fill=(62, 138, 143, 255), width=9)
idraw.line((402, 150, 595, 150), fill=(62, 138, 143, 255), width=9)
idraw.rounded_rectangle((248, 62, 402, 238), radius=22, fill=(8, 18, 21, 255), outline=(117, 193, 191, 255), width=5)
for i in range(5):
    y = 92 + i * 28
    idraw.line((276, y, 374, y), fill=(48, 91, 94, 255), width=3)
# Broken bridge gap.
idraw.polygon([(327, 126), (352, 150), (327, 174), (302, 150)], fill=(238, 146, 79, 255))
interface_glow = interface.filter(ImageFilter.GaussianBlur(18))
canvas.alpha_composite(interface_glow, (575, 520))
canvas.alpha_composite(interface, (575, 520))

# Film grain and soft vignette.
arr = np.array(canvas.convert("RGB")).astype(np.int16)
noise = rng.normal(0, 2.2, arr.shape[:2])[:, :, None]
arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
canvas = Image.fromarray(arr, "RGB").convert("RGBA")
vignette = Image.new("L", (WIDTH, HEIGHT), 255)
vd = ImageDraw.Draw(vignette)
vd.rectangle((56, 56, WIDTH-56, HEIGHT-56), outline=0, width=56)
vignette = vignette.filter(ImageFilter.GaussianBlur(54))
shade = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
shade.putalpha(Image.eval(vignette, lambda p: 255-p))
canvas = Image.alpha_composite(canvas, shade)

canvas.convert("RGB").save(OUT, quality=96, optimize=True)
print(OUT)
