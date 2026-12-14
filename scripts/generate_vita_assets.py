#!/usr/bin/env python3
"""Generate PS Vita LiveArea assets and 960x544 arcade bezel for Ultra Elasticity."""

import os
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "src", "assets")
SCE_SYS = os.path.join(ROOT, "src", "sce_sys")
LIVEAREA = os.path.join(SCE_SYS, "livearea", "contents")
os.makedirs(LIVEAREA, exist_ok=True)

FONT_PATH = os.path.join(ASSETS, "monofonto.ttf")


def load_font(size):
    return ImageFont.truetype(FONT_PATH, size)


def crop_grid(img, idx, cw, ch):
    cols = img.width // cw
    col = idx % cols
    row = idx // cols
    return img.crop((col * cw, row * ch, (col + 1) * cw, (row + 1) * ch))


def make_tiled_bg(w, h, tiles_a, tiles_b, seed=42):
    rng = random.Random(seed)
    canvas = Image.new("RGBA", (w, h), (18, 22, 28, 255))
    tw, th = tiles_a[0].size
    cols = (w + tw - 1) // tw
    rows = (h + th - 1) // th
    # Create organic clustered patches like cover.png / ss1.png
    grid = [[0 for _ in range(cols)] for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            # Center band mostly lighter speckled stone (tiles_b), edges darker (tiles_a)
            nx = abs((c + 0.5) / cols - 0.5) * 2.0
            prob_b = 0.72 if nx < 0.65 else 0.25
            grid[r][c] = 1 if rng.random() < prob_b else 0
    # One smoothing pass for clustered patches
    smoothed = [[grid[r][c] for c in range(cols)] for r in range(rows)]
    for r in range(rows):
        for c in range(cols):
            cnt = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < rows and 0 <= cc < cols:
                        cnt += grid[rr][cc]
            smoothed[r][c] = 1 if cnt >= 5 else 0
    for r in range(rows):
        for c in range(cols):
            tile = rng.choice(tiles_b if smoothed[r][c] else tiles_a)
            canvas.paste(tile, (c * tw, r * th))
    return canvas


def draw_logo(canvas, cx, cy, scale=1.0):
    # Tilted yellow "ULTRA" above bold white "ELASTICITY" with drop shadow
    ultra_font = load_font(int(48 * scale))
    elast_font = load_font(int(76 * scale))

    # Render ULTRA rotated slightly counter-clockwise
    tmp = Image.new("RGBA", (int(360 * scale), int(120 * scale)), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    ub = td.textbbox((0, 0), "ULTRA", font=ultra_font)
    uw, uh = ub[2] - ub[0], ub[3] - ub[1]
    ux = (tmp.width - uw) // 2 - ub[0]
    uy = (tmp.height - uh) // 2 - ub[1]
    td.text((ux + int(3 * scale), uy + int(3 * scale)), "ULTRA", font=ultra_font, fill=(20, 20, 20, 220))
    td.text((ux, uy), "ULTRA", font=ultra_font, fill=(255, 212, 0, 255))
    rot = tmp.rotate(10, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(rot, (cx - rot.width // 2, cy - int(68 * scale) - rot.height // 2))

    # Render ELASTICITY
    draw = ImageDraw.Draw(canvas)
    eb = draw.textbbox((0, 0), "ELASTICITY", font=elast_font)
    ew, eh = eb[2] - eb[0], eb[3] - eb[1]
    ex = cx - ew // 2 - eb[0]
    ey = cy - int(18 * scale) - eb[1]
    draw.text((ex + int(4 * scale), ey + int(4 * scale)), "ELASTICITY", font=elast_font, fill=(95, 95, 102, 230))
    draw.text((ex, ey), "ELASTICITY", font=elast_font, fill=(248, 248, 250, 255))


def save_indexed(img, path):
    if img.mode == "RGBA":
        q = img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    else:
        q = img.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q.save(path, optimize=True)


def main():
    sheet24 = Image.open(os.path.join(ASSETS, "24.png")).convert("RGBA")
    bricks = Image.open(os.path.join(ASSETS, "bricks2.png")).convert("RGBA")
    balls = Image.open(os.path.join(ASSETS, "balls.png")).convert("RGBA")
    player2 = Image.open(os.path.join(ASSETS, "player2.png")).convert("RGBA")

    # Terrain tiles from 24.png (indices 12..15 = terrain_1, 16..19 = terrain_2)
    terrain_dark = [crop_grid(sheet24, i, 24, 24) for i in range(12, 16)]
    terrain_light = [crop_grid(sheet24, i, 24, 24) for i in range(16, 20)]

    # Bricks from bricks2.png (58x28)
    brick_red = crop_grid(bricks, 7, 58, 28)
    brick_metal = crop_grid(bricks, 14, 58, 28)
    brick_green = crop_grid(bricks, 25, 58, 28)
    brick_pink = crop_grid(bricks, 26, 58, 28)
    brick_blue = crop_grid(bricks, 27, 58, 28)
    brick_powerup = crop_grid(bricks, 11, 58, 28)

    # Balls (16x16) and Player ship (96x64)
    ball_blue = crop_grid(balls, 0, 16, 16)
    ball_armored = crop_grid(balls, 1, 16, 16)
    ship = crop_grid(player2, 0, 96, 64)

    # 1. LiveArea background (840x500)
    bg = make_tiled_bg(840, 500, terrain_dark, terrain_light, seed=101)
    # Row of crimson bricks along top edge
    for x in range(8, 840 - 58, 64):
        bg.alpha_composite(brick_red, (x, 12))
    # Decorative brick clusters on left and right upper corners
    bg.alpha_composite(brick_blue, (32, 110))
    bg.alpha_composite(brick_metal, (96, 110))
    bg.alpha_composite(brick_green, (32, 144))
    bg.alpha_composite(brick_blue, (748, 110))
    bg.alpha_composite(brick_powerup, (684, 110))
    bg.alpha_composite(brick_pink, (748, 144))
    # Ball trail + ball on upper-left
    ball2x = ball_blue.resize((32, 32), Image.Resampling.NEAREST)
    for i in range(4, 0, -1):
        ghost = ball2x.copy()
        alpha = ghost.getchannel("A").point(lambda a: int(a * (0.14 * (5 - i))))
        ghost.putalpha(alpha)
        bg.alpha_composite(ghost, (160 + i * 16, 250 - i * 14))
    bg.alpha_composite(ball2x, (160, 250))
    # Player ship on right-mid
    ship2x = ship.resize((144, 96), Image.Resampling.NEAREST)
    bg.alpha_composite(ship2x, (648, 220))
    # Logo at bottom of screen
    draw_logo(bg, 420, 425, scale=1.08)
    # revirtualis.net decal in top-left below bricks
    d_bg = ImageDraw.Draw(bg)
    d_bg.text((16, 48), "revirtualis.net", font=load_font(18), fill=(195, 195, 205, 220))
    save_indexed(bg.convert("RGB"), os.path.join(LIVEAREA, "bg.png"))

    # 2. Boot splash pic0.png (960x544)
    pic0 = make_tiled_bg(960, 544, terrain_dark, terrain_light, seed=202)
    for x in range(12, 960 - 58, 64):
        pic0.alpha_composite(brick_red, (x, 14))
        pic0.alpha_composite(brick_red, (x, 544 - 42))
    draw_logo(pic0, 480, 255, scale=1.25)
    pic0.alpha_composite(ball2x, (464, 345))
    pic0.alpha_composite(ship2x, (408, 390))
    save_indexed(pic0.convert("RGB"), os.path.join(SCE_SYS, "pic0.png"))

    # 3. Bubble icon icon0.png (128x128): random red background tiles + centered ship only
    rng_icon = random.Random(303)
    icon = Image.new("RGBA", (128, 128), (35, 22, 26, 255))
    tw, th = terrain_dark[0].size
    for r in range((128 + th - 1) // th):
        for c in range((128 + tw - 1) // tw):
            icon.paste(rng_icon.choice(terrain_dark), (c * tw, r * th))
    ship_tight = ship.crop(ship.getbbox())
    scale_ship = 2
    ship_big = ship_tight.resize(
        (ship_tight.width * scale_ship, ship_tight.height * scale_ship),
        Image.Resampling.NEAREST,
    )
    icon.alpha_composite(
        ship_big,
        ((128 - ship_big.width) // 2, (128 - ship_big.height) // 2),
    )
    save_indexed(icon.convert("RGB"), os.path.join(SCE_SYS, "icon0.png"))

    # 4. Launch button startup.png (280x158)
    startup = Image.new("RGBA", (280, 158), (0, 0, 0, 0))
    ds = ImageDraw.Draw(startup)
    ds.rounded_rectangle((22, 42, 258, 116), radius=14, fill=(142, 42, 46, 245), outline=(235, 140, 140, 255), width=3)
    ds.rounded_rectangle((28, 48, 252, 110), radius=10, outline=(80, 22, 25, 255), width=2)
    f_btn = load_font(34)
    bb = ds.textbbox((0, 0), "PLAY", font=f_btn)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    ds.text((140 - bw // 2 + 2 - bb[0], 79 - bh // 2 + 2 - bb[1]), "PLAY", font=f_btn, fill=(30, 10, 10, 230))
    ds.text((140 - bw // 2 - bb[0], 79 - bh // 2 - bb[1]), "PLAY", font=f_btn, fill=(255, 255, 255, 255))
    save_indexed(startup, os.path.join(LIVEAREA, "startup.png"))

    # 5. LiveArea template.xml
    template_xml = """<?xml version="1.0" encoding="utf-8"?>
<livearea style="a1" format-ver="01.00" content-rev="1">
  <livearea-background>
    <image>bg.png</image>
  </livearea-background>
  <gate>
    <startup-image>startup.png</startup-image>
  </gate>
</livearea>
"""
    with open(os.path.join(LIVEAREA, "template.xml"), "w", encoding="utf-8", newline="\n") as fp:
        fp.write(template_xml)

    # 6. 960x544 Arcade Bezel (src/assets/vita_bezel.png)
    # 4:3 viewport is x=117..842 (725x544), side panels are 0..117 and 842..960
    bezel = Image.new("RGBA", (960, 544), (0, 0, 0, 0))
    db = ImageDraw.Draw(bezel)
    panel_bg = (26, 26, 28, 255)
    rail_accent = (158, 48, 52, 255)  # Crimson red matching bricks
    rail_dark = (58, 24, 26, 255)
    box_fill = (36, 36, 40, 255)
    box_border = (86, 86, 94, 255)
    txt_main = (232, 232, 236, 255)
    txt_sub = (176, 176, 184, 255)
    txt_gold = (255, 212, 0, 255)

    # Fill left & right panels
    db.rectangle((0, 0, 116, 543), fill=panel_bg)
    db.rectangle((843, 0, 959, 543), fill=panel_bg)
    # Subtle vertical grid texture
    for x in range(12, 112, 20):
        db.line((x, 0, x, 543), fill=(32, 32, 35, 255), width=1)
    for x in range(855, 955, 20):
        db.line((x, 0, x, 543), fill=(32, 32, 35, 255), width=1)
    # Inner crimson border rails
    db.rectangle((112, 0, 116, 543), fill=rail_accent)
    db.rectangle((109, 0, 111, 543), fill=rail_dark)
    db.rectangle((843, 0, 847, 543), fill=rail_accent)
    db.rectangle((848, 0, 850, 543), fill=rail_dark)

    f_hdr = load_font(15)
    f_lbl = load_font(14)
    f_sm = load_font(12)

    def draw_centered(draw, cx, y, text, font, fill):
        bb = draw.textbbox((0, 0), text, font=font)
        draw.text((cx - (bb[2] - bb[0]) // 2 - bb[0], y - bb[1]), text, font=font, fill=fill)

    # Left panel: brick + title + MOVE controls
    bezel.alpha_composite(brick_red, (28, 22))
    draw_centered(db, 56, 62, "ULTRA", f_hdr, txt_gold)
    draw_centered(db, 56, 80, "ELASTICITY", load_font(13), txt_main)

    # Left controls card
    db.rounded_rectangle((10, 175, 102, 345), radius=8, fill=box_fill, outline=box_border, width=1)
    draw_centered(db, 56, 188, "CONTROLS", f_sm, txt_gold)
    db.line((18, 208, 94, 208), fill=(62, 62, 68, 255), width=1)
    # D-Pad glyph
    db.rectangle((48, 224, 64, 260), fill=(72, 72, 78, 255), outline=(140, 140, 150, 255))
    db.rectangle((38, 234, 74, 250), fill=(72, 72, 78, 255), outline=(140, 140, 150, 255))
    db.rectangle((49, 235, 63, 249), fill=(72, 72, 78, 255))
    draw_centered(db, 56, 272, "D-PAD", f_sm, txt_sub)
    draw_centered(db, 56, 288, "L-STICK", f_sm, txt_sub)
    draw_centered(db, 56, 312, "MOVE", f_lbl, txt_main)

    # Bottom-left ball sprite
    bezel.alpha_composite(ball_blue.resize((32, 32), Image.Resampling.NEAREST), (40, 476))

    # Right panel: brick + LAUNCH controls + ship sprite
    bezel.alpha_composite(brick_blue, (874, 22))
    draw_centered(db, 903, 62, "PS VITA", f_sm, txt_sub)
    draw_centered(db, 903, 80, "EDITION", f_sm, txt_gold)

    # Right controls card
    db.rounded_rectangle((857, 175, 949, 345), radius=8, fill=box_fill, outline=box_border, width=1)
    draw_centered(db, 903, 188, "ACTION", f_sm, txt_gold)
    db.line((865, 208, 941, 208), fill=(62, 62, 68, 255), width=1)
    # Cross button glyph
    db.ellipse((885, 224, 921, 260), fill=(52, 52, 58, 255), outline=(170, 170, 182, 255), width=2)
    db.line((894, 233, 912, 251), fill=(120, 178, 235, 255), width=3)
    db.line((912, 233, 894, 251), fill=(120, 178, 235, 255), width=3)
    draw_centered(db, 903, 272, "CROSS", f_sm, txt_sub)
    draw_centered(db, 903, 294, "LAUNCH", f_lbl, txt_main)
    draw_centered(db, 903, 314, "CONFIRM", f_sm, txt_sub)

    # Bottom-right ship sprite
    bezel.alpha_composite(ship.resize((84, 56), Image.Resampling.NEAREST), (861, 464))

    bezel.save(os.path.join(ASSETS, "vita_bezel.png"), optimize=True)
    print("Generated all Ultra Elasticity Vita assets successfully.")


if __name__ == "__main__":
    main()
