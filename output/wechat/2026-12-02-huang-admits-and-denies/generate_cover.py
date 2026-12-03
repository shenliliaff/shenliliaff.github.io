from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDTH = 1800
HEIGHT = 766
SEED = 20261202


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def build_background(rng: np.random.Generator) -> np.ndarray:
    """Create a deep Capitol hearing-room atmosphere with volumetric light and depth of field."""
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    nx = xx / WIDTH
    ny = yy / HEIGHT

    # Base dusk architectural gradient (deep slate-navy to warm charcoal)
    r = 7.0 + 10.0 * (1.0 - ny) + 14.0 * np.exp(-((nx - 0.52) / 0.38) ** 2 - ((ny - 0.25) / 0.45) ** 2)
    g = 12.0 + 16.0 * (1.0 - ny) + 22.0 * np.exp(-((nx - 0.55) / 0.35) ** 2 - ((ny - 0.28) / 0.42) ** 2)
    b = 20.0 + 26.0 * (1.0 - ny) + 34.0 * np.exp(-((nx - 0.56) / 0.36) ** 2 - ((ny - 0.26) / 0.42) ** 2)

    # Distant classical Capitol hall columns & tall arched windows (upper 64%)
    upper_mask = 1.0 - smoothstep(0.58, 0.68, ny)
    col_centers = [0.08, 0.21, 0.34, 0.47, 0.61, 0.74, 0.87, 0.96]
    for cx in col_centers:
        # Column body shadow and soft rim light
        dist = np.abs(nx - cx)
        col_body = np.exp(-((dist / 0.024) ** 4)) * upper_mask
        # Subtle fluted shading inside column
        flute = 0.5 + 0.5 * np.cos((nx - cx) * 320.0)
        r -= col_body * (5.5 + 2.0 * flute)
        g -= col_body * (7.5 + 2.5 * flute)
        b -= col_body * (10.5 + 3.0 * flute)
        # Warm amber rim on left edge, cool cyan rim on right edge
        rim_l = np.exp(-(((nx - (cx - 0.023)) / 0.0055) ** 2)) * upper_mask
        rim_r = np.exp(-(((nx - (cx + 0.023)) / 0.0055) ** 2)) * upper_mask
        r += rim_l * 24.0 + rim_r * 6.0
        g += rim_l * 15.0 + rim_r * 19.0
        b += rim_l * 6.0 + rim_r * 25.0

    # Tall recessed windows glowing softly between columns
    win_centers = [0.145, 0.275, 0.405, 0.54, 0.675, 0.805]
    for idx, wx in enumerate(win_centers):
        w_mask = np.exp(-((nx - wx) / 0.036) ** 4) * smoothstep(0.06, 0.14, ny) * (1.0 - smoothstep(0.50, 0.60, ny))
        # Center windows cooler/brighter, outer windows warmer/dimmer
        if idx in (2, 3):
            r += w_mask * 18.0
            g += w_mask * 44.0
            b += w_mask * 58.0
        else:
            r += w_mask * 26.0
            g += w_mask * 24.0
            b += w_mask * 26.0

    # Volumetric god-rays cutting diagonally from upper right toward center subject
    ray_u = (nx - 0.68) * 0.88 + (ny - 0.02) * 0.47
    ray_v = -(nx - 0.68) * 0.47 + (ny - 0.02) * 0.88
    ray1 = np.exp(-((ray_u + 0.06) / 0.09) ** 2) * np.exp(-((ray_v - 0.28) / 0.55) ** 2)
    ray2 = np.exp(-((ray_u - 0.11) / 0.06) ** 2) * np.exp(-((ray_v - 0.25) / 0.52) ** 2)
    ray_fade = smoothstep(0.0, 0.15, ny) * (1.0 - smoothstep(0.75, 0.98, ny))
    cyan_beam = (ray1 * 0.9 + ray2 * 0.65) * ray_fade
    r += cyan_beam * 12.0
    g += cyan_beam * 58.0
    b += cyan_beam * 72.0

    # Warm amber architectural light from upper left (hearing chamber chandeliers)
    amber_u = (nx - 0.22) * 0.82 - (ny - 0.05) * 0.57
    amber_beam = np.exp(-((amber_u) / 0.14) ** 2) * np.exp(-((ny - 0.34) / 0.40) ** 2)
    r += amber_beam * 54.0
    g += amber_beam * 30.0
    b += amber_beam * 11.0

    bg = np.stack([r, g, b], axis=-1)
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    bg_img = Image.fromarray(bg, mode="RGB").filter(ImageFilter.GaussianBlur(radius=9.5))

    # Add out-of-focus cinematic bokeh lights in the hall background
    bokeh = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bokeh)
    for _ in range(42):
        bx = int(rng.uniform(40, WIDTH - 40))
        by = int(rng.uniform(40, HEIGHT * 0.56))
        rad = int(rng.uniform(7, 24))
        if rng.random() < 0.55:
            col = (255, 184, 108, int(rng.uniform(18, 52)))
        else:
            col = (72, 224, 232, int(rng.uniform(16, 48)))
        bdraw.ellipse((bx - rad, by - rad, bx + rad, by + rad), fill=col)
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(radius=14))
    bg_img = Image.alpha_composite(bg_img.convert("RGBA"), bokeh).convert("RGB")
    return np.array(bg_img, dtype=np.float32)


def add_conference_table(canvas: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Render a dark polished obsidian-mahogany hearing table with perspective reflections."""
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    nx = xx / WIDTH
    ny = yy / HEIGHT

    horizon = 0.615
    table_mask = smoothstep(horizon - 0.004, horizon + 0.008, ny)
    depth = np.clip((ny - horizon) / (1.0 - horizon), 0.0, 1.0)

    # Dark lacquered wood / obsidian surface
    tr = 7.0 + 10.0 * (1.0 - depth) ** 1.6
    tg = 11.0 + 13.0 * (1.0 - depth) ** 1.6
    tb = 16.0 + 17.0 * (1.0 - depth) ** 1.6

    # Broad specular pool under the central chip & smartphone
    spec_cyan = np.exp(-((nx - 0.56) / 0.16) ** 2 - ((ny - 0.78) / 0.15) ** 2)
    spec_amber = np.exp(-((nx - 0.36) / 0.15) ** 2 - ((ny - 0.77) / 0.16) ** 2)
    tr += spec_cyan * 14.0 + spec_amber * 46.0
    tg += spec_cyan * 52.0 + spec_amber * 25.0
    tb += spec_cyan * 62.0 + spec_amber * 10.0

    # Subtle brushed horizontal surface micro-grain
    micro = rng.normal(0.0, 1.6, size=(HEIGHT, WIDTH // 6)).astype(np.float32)
    micro = np.repeat(micro, 6, axis=1)[:, :WIDTH]
    tr += micro * (0.4 + 0.6 * depth)
    tg += micro * (0.4 + 0.6 * depth)
    tb += micro * (0.4 + 0.6 * depth)

    # Subtle crisp table horizon edge highlight
    edge = np.exp(-((ny - horizon) / 0.0045) ** 2) * (0.35 + 0.65 * np.exp(-((nx - 0.50) / 0.35) ** 2))
    tr += edge * 36.0
    tg += edge * 54.0
    tb += edge * 62.0

    out = canvas.copy()
    out[..., 0] = out[..., 0] * (1.0 - table_mask) + tr * table_mask
    out[..., 1] = out[..., 1] * (1.0 - table_mask) + tg * table_mask
    out[..., 2] = out[..., 2] * (1.0 - table_mask) + tb * table_mask
    return np.clip(out, 0, 255)


def draw_perspective_chip() -> Image.Image:
    """Draw a high-precision dark AI accelerator chip package with brushed metal IHS and glowing silicon core."""
    size = 640
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Substrate PCB (deep matte obsidian-graphite, NOT generic bright green)
    pad = 92
    d.rounded_rectangle((pad, pad, size - pad, size - pad), radius=26, fill=(15, 22, 28, 255), outline=(66, 98, 108, 220), width=4)

    # Subtle dark precision micro-contacts around the perimeter (gold-bronze & titanium)
    for i in range(18):
        pos = pad + 38 + i * 22.2
        col = (165, 134, 82, 185) if i % 2 == 0 else (76, 114, 122, 175)
        d.rectangle((pos, pad + 14, pos + 10, pad + 26), fill=col)
        d.rectangle((pos, size - pad - 26, pos + 10, size - pad - 14), fill=col)
        d.rectangle((pad + 14, pos, pad + 26, pos + 10), fill=col)
        d.rectangle((size - pad - 26, pos, size - pad - 14, pos + 10), fill=col)

    # Outer brushed titanium heatspreader frame
    ihs = 138
    frame = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    # Brushed anisotropic metallic shading across the heatspreader
    diag = (xx - ihs) / (size - 2 * ihs) * 0.65 + (yy - ihs) / (size - 2 * ihs) * 0.35
    sheen = np.exp(-((diag - 0.38) / 0.16) ** 2) * 58.0 + np.exp(-((diag - 0.78) / 0.10) ** 2) * 26.0
    brush = np.sin(yy * 1.9) * 3.2 + np.sin(yy * 0.45) * 2.0
    mr = np.clip(28.0 + sheen * 0.85 + brush, 0, 255)
    mg = np.clip(36.0 + sheen * 0.98 + brush, 0, 255)
    mb = np.clip(44.0 + sheen * 1.08 + brush, 0, 255)
    metal_arr = np.stack([mr, mg, mb, np.full_like(mr, 255.0)], axis=-1).astype(np.uint8)
    metal_img = Image.fromarray(metal_arr, mode="RGBA")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((ihs, ihs, size - ihs, size - ihs), radius=22, fill=255)
    frame.paste(metal_img, (0, 0), mask)
    img = Image.alpha_composite(img, frame)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle((ihs, ihs, size - ihs, size - ihs), radius=22, outline=(138, 178, 188, 220), width=3)
    d.rounded_rectangle((ihs + 10, ihs + 10, size - ihs - 10, size - ihs - 10), radius=16, outline=(18, 28, 34, 230), width=3)

    # Recessed dark obsidian silicon die in the center with iridescent cyan/amber reflection
    die = 204
    die_arr = np.zeros((size, size, 4), dtype=np.uint8)
    u = (xx - die) / (size - 2 * die)
    v = (yy - die) / (size - 2 * die)
    irid_c = np.exp(-(((u + v - 0.85) / 0.24) ** 2))
    irid_a = np.exp(-(((u - v + 0.18) / 0.26) ** 2))
    # Ultra-fine architectural wafer grid inside silicon die (restrained, dark)
    grid_x = (np.sin(u * math.pi * 16.0) ** 18)
    grid_y = (np.sin(v * math.pi * 16.0) ** 18)
    grid = np.clip(grid_x + grid_y, 0.0, 1.0) * 0.35

    dr = np.clip(10.0 + irid_a * 68.0 + irid_c * 14.0 + grid * 22.0, 0, 255)
    dg = np.clip(18.0 + irid_a * 36.0 + irid_c * 96.0 + grid * 58.0, 0, 255)
    db = np.clip(26.0 + irid_a * 14.0 + irid_c * 118.0 + grid * 64.0, 0, 255)
    die_arr[..., 0] = dr.astype(np.uint8)
    die_arr[..., 1] = dg.astype(np.uint8)
    die_arr[..., 2] = db.astype(np.uint8)
    die_arr[..., 3] = 255
    die_img = Image.fromarray(die_arr, mode="RGBA")
    die_mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(die_mask).rounded_rectangle((die, die, size - die, size - die), radius=12, fill=255)
    img.paste(die_img, (0, 0), die_mask)

    # Crisp glass bevel & subtle neon cyan/emerald inner perimeter energy glow
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((die - 2, die - 2, size - die + 2, size - die + 2), radius=13, outline=(30, 224, 212, 195), width=4)
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(radius=7)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((die, die, size - die, size - die), radius=12, outline=(120, 245, 240, 220), width=2)

    # Diagonal glass specular sweep across silicon core
    glint = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(glint).polygon(
        [(die + 12, die + 10), (die + 130, die + 10), (die + 42, size - die - 10), (die + 12, size - die - 10)],
        fill=(210, 248, 255, 34),
    )
    img = Image.alpha_composite(img, glint)

    # Isometric perspective foreshortening to sit naturally on the conference table
    rotated = img.rotate(-32, resample=Image.Resampling.BICUBIC, expand=True)
    rw, rh = rotated.size
    squashed = rotated.resize((int(rw * 0.78), int(rh * 0.42)), Image.Resampling.LANCZOS)

    # Extrude dark metallic side thickness underneath for 3D solidity
    thickness = 18
    out = Image.new("RGBA", (squashed.width, squashed.height + thickness + 10), (0, 0, 0, 0))
    alpha = squashed.getchannel("A")
    side_base = Image.new("RGBA", squashed.size, (14, 24, 30, 255))
    side_edge = Image.new("RGBA", squashed.size, (46, 138, 148, 175))
    for dy in range(thickness, 0, -1):
        layer = side_edge if dy in (thickness, thickness - 1, 2) else side_base
        out.paste(layer, (0, dy), alpha)
    out.alpha_composite(squashed, (0, 0))
    return out


def draw_perspective_phone() -> Image.Image:
    """Draw a sleek dark smartphone resting on the table (echoing the unmonitored device detail)."""
    w, h = 290, 540
    phone = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(phone)
    # Brushed titanium chassis & black glass screen
    d.rounded_rectangle((12, 12, w - 12, h - 12), radius=42, fill=(10, 14, 18, 255), outline=(146, 158, 168, 225), width=4)
    d.rounded_rectangle((22, 22, w - 22, h - 22), radius=34, fill=(6, 11, 15, 255), outline=(42, 56, 66, 230), width=2)

    # Subtle ambient screen glow (cool cyan + warm amber edge reflection, NO text/icons)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = xx / w
    ny = yy / h
    g1 = np.exp(-((nx - 0.65) / 0.42) ** 2 - ((ny - 0.32) / 0.36) ** 2)
    g2 = np.exp(-((nx - 0.25) / 0.35) ** 2 - ((ny - 0.72) / 0.30) ** 2)
    sr = np.clip(8.0 + g2 * 52.0 + g1 * 12.0, 0, 255)
    sg = np.clip(14.0 + g2 * 28.0 + g1 * 56.0, 0, 255)
    sb = np.clip(20.0 + g2 * 14.0 + g1 * 72.0, 0, 255)
    scr = Image.fromarray(np.stack([sr, sg, sb, np.full_like(sr, 255)], axis=-1).astype(np.uint8), mode="RGBA")
    smask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(smask).rounded_rectangle((24, 24, w - 24, h - 24), radius=32, fill=255)
    phone.paste(scr, (0, 0), smask)

    # Diagonal reflection across black glass
    refl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(refl).polygon([(24, 90), (160, 24), (255, 24), (24, 285)], fill=(210, 240, 250, 26))
    phone = Image.alpha_composite(phone, refl)

    # Subtle edge rim light along right chamfer (catching chip glow)
    rim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle((13, 13, w - 13, h - 13), radius=41, outline=(88, 222, 232, 165), width=3)
    phone = Image.alpha_composite(phone, rim)

    # Perspective laydown on table facing slightly toward the chip
    rotated = phone.rotate(38, resample=Image.Resampling.BICUBIC, expand=True)
    rw, rh = rotated.size
    squashed = rotated.resize((int(rw * 0.74), int(rh * 0.38)), Image.Resampling.LANCZOS)

    thickness = 10
    out = Image.new("RGBA", (squashed.width, squashed.height + thickness + 4), (0, 0, 0, 0))
    alpha = squashed.getchannel("A")
    body = Image.new("RGBA", squashed.size, (32, 39, 46, 255))
    for dy in range(thickness, 0, -1):
        out.paste(body, (0, dy), alpha)
    out.alpha_composite(squashed, (0, 0))
    return out


def add_table_reflection(base: Image.Image, obj: Image.Image, pos: tuple[int, int], opacity: float = 0.24) -> Image.Image:
    """Create a soft, vertically flipped reflection beneath an object on the polished table."""
    flipped = obj.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    # Fade reflection vertically
    arr = np.array(flipped, dtype=np.float32)
    h = arr.shape[0]
    fade = np.linspace(opacity, 0.0, h, dtype=np.float32)[:, None]
    arr[..., 3] = np.clip(arr[..., 3] * fade, 0, 255)
    refl = Image.fromarray(arr.astype(np.uint8), mode="RGBA").filter(ImageFilter.GaussianBlur(radius=6.0))
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.alpha_composite(refl, (pos[0], pos[1] + int(obj.height * 0.62)))
    return Image.alpha_composite(base, layer)


def main() -> None:
    rng = np.random.default_rng(SEED)

    bg_arr = build_background(rng)
    scene_arr = add_conference_table(bg_arr, rng)
    scene = Image.fromarray(scene_arr.astype(np.uint8), mode="RGB").convert("RGBA")

    # Build centered hero subjects so both 1800x766 wide banner and centered 766x766 square crop read cleanly
    phone = draw_perspective_phone()
    chip = draw_perspective_chip()

    phone_pos = (528, 444)
    chip_pos = (772, 372)

    # Soft reflections on the polished table
    scene = add_table_reflection(scene, phone, phone_pos, opacity=0.22)
    scene = add_table_reflection(scene, chip, chip_pos, opacity=0.30)

    # Contact shadows under phone and chip
    shadows = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadows)
    sd.ellipse((phone_pos[0] + 18, phone_pos[1] + phone.height - 62, phone_pos[0] + phone.width - 10, phone_pos[1] + phone.height + 16), fill=(0, 0, 0, 175))
    sd.ellipse((chip_pos[0] + 24, chip_pos[1] + chip.height - 78, chip_pos[0] + chip.width - 24, chip_pos[1] + chip.height + 22), fill=(0, 0, 0, 195))
    scene = Image.alpha_composite(scene, shadows.filter(ImageFilter.GaussianBlur(radius=22)))

    # Subtle glowing energy aura beneath & around the chip (restrained futuristic tension)
    aura = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aura)
    cx = chip_pos[0] + chip.width // 2
    cy = chip_pos[1] + chip.height // 2
    ad.ellipse((cx - 240, cy - 110, cx + 240, cy + 125), fill=(12, 195, 206, 48))
    ad.ellipse((cx - 125, cy - 60, cx + 125, cy + 68), fill=(0, 137, 61, 36))
    scene = Image.alpha_composite(scene, aura.filter(ImageFilter.GaussianBlur(radius=38)))

    # Composite phone & chip
    scene.alpha_composite(phone, phone_pos)
    scene.alpha_composite(chip, chip_pos)

    # Crisp directional specular optical flare on the chip edge (cinema anamorphic streak)
    flare = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    fd = ImageDraw.Draw(flare)
    fx, fy = chip_pos[0] + int(chip.width * 0.50), chip_pos[1] + int(chip.height * 0.44)
    fd.ellipse((fx - 260, fy - 4, fx + 260, fy + 4), fill=(110, 245, 250, 90))
    fd.ellipse((fx - 95, fy - 2, fx + 95, fy + 2), fill=(220, 255, 255, 165))
    fd.ellipse((fx - 14, fy - 14, fx + 14, fy + 14), fill=(240, 255, 255, 145))
    scene = Image.alpha_composite(scene, flare.filter(ImageFilter.GaussianBlur(radius=5)))

    # Subtle amber rim highlight bridging the phone edge
    pflare = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pflare)
    px, py = phone_pos[0] + int(phone.width * 0.42), phone_pos[1] + int(phone.height * 0.48)
    pd.ellipse((px - 115, py - 3, px + 115, py + 3), fill=(255, 190, 115, 78))
    scene = Image.alpha_composite(scene, pflare.filter(ImageFilter.GaussianBlur(radius=6)))

    # Cinematic vignette + subtle 35mm film grain
    final_arr = np.array(scene.convert("RGB"), dtype=np.float32)
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    vx = (xx - WIDTH * 0.5) / (WIDTH * 0.54)
    vy = (yy - HEIGHT * 0.52) / (HEIGHT * 0.62)
    vignette = 1.0 - 0.46 * np.clip(vx * vx + vy * vy - 0.18, 0.0, 1.4)
    final_arr *= vignette[..., None]

    # Restrained cinema color grade (slight teal shadows, warm highlights)
    grain = rng.normal(0.0, 2.3, size=(HEIGHT, WIDTH, 1)).astype(np.float32)
    final_arr = np.clip(final_arr + grain, 0, 255).astype(np.uint8)

    output = Path(__file__).with_name("cover.png")
    Image.fromarray(final_arr, mode="RGB").save(output, format="PNG", optimize=True)
    print(f"Created {output} ({WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
