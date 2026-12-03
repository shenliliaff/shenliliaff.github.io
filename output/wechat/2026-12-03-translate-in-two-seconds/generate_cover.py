from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

WIDTH = 1920
HEIGHT = 1080
SCALE = 2
SMALL_WIDTH = WIDTH // SCALE
SMALL_HEIGHT = HEIGHT // SCALE
RNG = random.Random(20261203)


def make_background() -> Image.Image:
    image = Image.new("RGB", (SMALL_WIDTH, SMALL_HEIGHT))
    pixels = image.load()
    for y in range(SMALL_HEIGHT):
        vertical = y / SMALL_HEIGHT
        for x in range(SMALL_WIDTH):
            horizontal = x / SMALL_WIDTH
            warm = math.exp(-(((horizontal - 0.18) / 0.22) ** 2 + ((vertical - 0.38) / 0.34) ** 2))
            cool = math.exp(-(((horizontal - 0.82) / 0.25) ** 2 + ((vertical - 0.28) / 0.42) ** 2))
            grain = RNG.randrange(-2, 3)
            red = max(4, min(255, int(8 + warm * 38 + cool * 10 + grain)))
            green = max(7, min(255, int(18 + warm * 26 + cool * 31 + vertical * 12 + grain)))
            blue = max(12, min(255, int(25 + warm * 12 + cool * 43 + grain)))
            pixels[x, y] = (red, green, blue)

    image = image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    windows = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(windows)
    for x, slant in ((150, 18), (620, 0), (1210, -16), (1760, 10)):
        draw.line((x, 0, x + slant, 760), fill=(177, 202, 202, 13), width=6)
    draw.line((0, 676, WIDTH, 654), fill=(190, 205, 198, 12), width=4)
    image = Image.alpha_composite(image.convert("RGBA"), windows).convert("RGB")

    lights = Image.new("RGBA", image.size, (0, 0, 0, 0))
    light_draw = ImageDraw.Draw(lights)
    for _ in range(110):
        x = RNG.randint(0, WIDTH)
        y = RNG.randint(95, 690)
        radius = RNG.randint(4, 22)
        if RNG.random() < 0.52:
            color = (255, 183, 116, RNG.randint(30, 125))
        else:
            color = (125, 216, 229, RNG.randint(22, 105))
        light_draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)
    lights = lights.filter(ImageFilter.GaussianBlur(18))
    image = Image.alpha_composite(image.convert("RGBA"), lights)

    table = Image.new("RGBA", image.size, (0, 0, 0, 0))
    table_draw = ImageDraw.Draw(table)
    table_draw.polygon([(0, 830), (WIDTH, 758), (WIDTH, HEIGHT), (0, HEIGHT)], fill=(11, 18, 21, 215))
    for _ in range(260):
        y = RNG.randint(825, HEIGHT)
        x = RNG.randint(0, WIDTH)
        length = RNG.randint(12, 160)
        color = (135, 174, 178, RNG.randint(2, 12))
        table_draw.line((x, y, min(WIDTH, x + length), y - RNG.randint(0, 3)), fill=color, width=1)
    image = Image.alpha_composite(image.convert("RGBA"), table)
    return image.convert("RGB")


def make_phone() -> Image.Image:
    phone = Image.new("RGBA", (500, 820), (0, 0, 0, 0))
    draw = ImageDraw.Draw(phone)
    draw.rounded_rectangle((24, 16, 476, 804), radius=62, fill=(3, 7, 10, 255), outline=(150, 166, 164, 220), width=5)
    draw.rounded_rectangle((31, 23, 469, 797), radius=57, outline=(49, 62, 64, 255), width=5)
    draw.rounded_rectangle((39, 31, 461, 789), radius=51, fill=(18, 30, 34, 255), outline=(81, 97, 98, 255), width=3)

    screen = Image.new("RGBA", (398, 724), (0, 0, 0, 0))
    pixels = screen.load()
    for y in range(screen.height):
        blend = y / screen.height
        for x in range(screen.width):
            glow = max(0.0, 1.0 - abs(x / screen.width - 0.52) * 1.9)
            pixels[x, y] = (int(5 + glow * 5), int(18 + glow * 17 + blend * 7), int(24 + glow * 18 + blend * 10), 255)
    screen_mask = Image.new("L", screen.size, 0)
    ImageDraw.Draw(screen_mask).rounded_rectangle((0, 0, 397, 723), radius=39, fill=255)
    phone.alpha_composite(screen, (51, 47), (0, 0, 398, 724))
    phone.putalpha(Image.alpha_composite(Image.new("RGBA", phone.size, (0, 0, 0, 0)), phone).getchannel("A"))

    screen_draw = ImageDraw.Draw(phone)
    screen_draw.rounded_rectangle((195, 46, 305, 66), radius=10, fill=(4, 8, 10, 255))
    screen_draw.ellipse((286, 52, 296, 62), fill=(42, 105, 118, 255))
    screen_draw.ellipse((68, 96, 95, 123), fill=(44, 149, 158, 255))
    screen_draw.arc((72, 100, 91, 119), 200, 520, fill=(208, 247, 241, 230), width=3)
    screen_draw.rounded_rectangle((112, 99, 240, 106), radius=4, fill=(177, 198, 197, 200))
    screen_draw.rounded_rectangle((112, 115, 215, 120), radius=3, fill=(91, 128, 132, 170))

    # Two distinct speech-wave bands suggest live translation without fake UI text.
    for band_y, color, phase in ((270, (74, 205, 207, 240), 0.4), (505, (246, 171, 105, 235), 1.9)):
        screen_draw.rounded_rectangle((78, band_y - 88, 422, band_y + 88), radius=28, fill=(17, 39, 44, 165), outline=(115, 145, 143, 80), width=2)
        screen_draw.ellipse((102, band_y - 13, 128, band_y + 13), fill=color)
        for index in range(31):
            x = 151 + index * 8
            envelope = math.sin(index / 30 * math.pi) * 32 + 5
            height = 7 + abs(math.sin(index * 0.72 + phase)) * envelope
            screen_draw.rounded_rectangle((x, band_y - height, x + 4, band_y + height), radius=2, fill=color)
        screen_draw.rounded_rectangle((103, band_y + 49, 378, band_y + 55), radius=3, fill=(139, 165, 165, 120))
        screen_draw.rounded_rectangle((103, band_y + 62, 320, band_y + 67), radius=2, fill=(91, 126, 130, 120))

    screen_draw.rounded_rectangle((166, 706, 334, 713), radius=4, fill=(165, 184, 183, 160))
    reflection = Image.new("RGBA", phone.size, (0, 0, 0, 0))
    reflection_draw = ImageDraw.Draw(reflection)
    reflection_draw.polygon([(70, 120), (208, 45), (428, 45), (210, 470)], fill=(210, 244, 241, 15))
    phone = Image.alpha_composite(phone, reflection)
    return phone.rotate(5, resample=Image.Resampling.BICUBIC, expand=True)


def add_earbud(image: Image.Image) -> None:
    shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((425, 836, 708, 933), fill=(0, 0, 0, 145))
    image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(24)))

    earbud = Image.new("RGBA", (220, 270), (0, 0, 0, 0))
    draw = ImageDraw.Draw(earbud)
    draw.rounded_rectangle((76, 80, 133, 230), radius=28, fill=(189, 202, 202, 255), outline=(235, 243, 240, 255), width=4)
    draw.ellipse((35, 25, 177, 157), fill=(223, 231, 228, 255), outline=(248, 249, 246, 255), width=5)
    draw.ellipse((62, 48, 147, 132), fill=(192, 207, 206, 255))
    draw.arc((47, 35, 166, 148), 195, 325, fill=(255, 255, 250, 220), width=8)
    draw.ellipse((92, 83, 119, 110), fill=(34, 66, 72, 255))
    draw.ellipse((99, 90, 112, 103), fill=(8, 18, 21, 255))
    draw.line((85, 172, 124, 172), fill=(244, 247, 242, 210), width=4)
    rotated = earbud.resize((132, 162), Image.Resampling.LANCZOS).rotate(-19, resample=Image.Resampling.BICUBIC, expand=True)
    image.alpha_composite(rotated, (476, 825))


def main() -> None:
    image = make_background().convert("RGBA")

    # Soft reflections tie the two audio streams to the phone without added text or logos.
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    cyan_wave = [(590 + index * 6, 630 + math.sin(index / 18) * 46 + math.sin(index / 7) * 7) for index in range(118)]
    amber_wave = [(650 + index * 6, 675 + math.sin(index / 18 + 1.1) * 37 + math.sin(index / 8) * 6) for index in range(108)]
    glow_draw.line(cyan_wave, fill=(76, 211, 210, 72), width=9, joint="curve")
    glow_draw.line(amber_wave, fill=(248, 166, 102, 56), width=6, joint="curve")
    image = Image.alpha_composite(image, glow.filter(ImageFilter.GaussianBlur(20)))
    line_layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    line_draw = ImageDraw.Draw(line_layer)
    line_draw.line(cyan_wave, fill=(91, 204, 207, 125), width=2, joint="curve")
    line_draw.line(amber_wave, fill=(239, 166, 111, 105), width=2, joint="curve")
    image = Image.alpha_composite(image, line_layer)

    phone_shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(phone_shadow).ellipse((1000, 815, 1630, 1005), fill=(0, 0, 0, 190))
    image = Image.alpha_composite(image, phone_shadow.filter(ImageFilter.GaussianBlur(46)))
    phone = make_phone()
    image.alpha_composite(phone, (1030, 116))
    add_earbud(image)

    grain = Image.effect_noise((WIDTH, HEIGHT), 7).convert("L")
    grain_layer = Image.new("RGBA", image.size, (255, 255, 255, 0))
    grain_layer.putalpha(grain.point(lambda value: max(0, min(16, int(value / 16)))))
    image = Image.alpha_composite(image, grain_layer)

    output = Path(__file__).with_name("cover.png")
    image.convert("RGB").save(output, format="PNG", optimize=True)
    print(f"Created {output} ({WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
