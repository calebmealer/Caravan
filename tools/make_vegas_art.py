"""
Draws the approach to New Vegas into web/assets/img/:

    vegas_skyline.png         360x220, the Strip on the horizon (drawn at half size)
    vegas_skyline_lights.png  the same size: windows and neon that glow at dusk and night
    welcome_sign.png          128x160, the "Welcome to Fabulous New Vegas" sign (drawn at half size)
    welcome_sign_lights.png   the same size: the bulbs that still work
    bg_mid_vegas.png          the outskirts: a broken overpass, a motel, dead palms
    bg_far_vegas.png          the Spring Mountains behind the city
    landmarks.png             adds Goodsprings as the ninth landmark picture (run this
                              after make_web_assets.py, which rebuilds the first eight)

The game uses these from Sloan (mile 385) to New Vegas. Run it from the project folder:

    python tools/make_vegas_art.py

Once you replace any of these with your own art, remove it from the list at the
bottom so this script doesn't draw over it.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_placeholder_art as art  # noqa: E402
from make_web_assets import HEIGHT, IMG_OUT, WIDTH, save_png, smooth_noise, wave  # noqa: E402
from make_scenery import canvas_with, draw_billboard, draw_scrub, outline_wrapped, put  # noqa: E402
from make_caravan_art import outline, rgba, darker, lighter  # noqa: E402


# ---- A tiny pixel font for signs ------------------------------------------------------

FONT_5X7 = {
    'W': ['10001', '10001', '10001', '10101', '10101', '11011', '10001'],
    'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'],
    'L': ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
    'C': ['01110', '10001', '10000', '10000', '10000', '10001', '01110'],
    'O': ['01110', '10001', '10001', '10001', '10001', '10001', '01110'],
    'M': ['10001', '11011', '10101', '10101', '10001', '10001', '10001'],
    'N': ['10001', '11001', '10101', '10101', '10011', '10001', '10001'],
    'V': ['10001', '10001', '10001', '10001', '01010', '01010', '00100'],
    'G': ['01110', '10001', '10000', '10111', '10001', '10001', '01111'],
    'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    'S': ['01111', '10000', '10000', '01110', '00001', '00001', '11110'],
    'T': ['11111', '00100', '00100', '00100', '00100', '00100', '00100'],
    'F': ['11111', '10000', '10000', '11110', '10000', '10000', '10000'],
    'B': ['11110', '10001', '10001', '11110', '10001', '10001', '11110'],
    'U': ['10001', '10001', '10001', '10001', '10001', '10001', '01110'],
    'K': ['10001', '10010', '10100', '11000', '10100', '10010', '10001'],
    'Y': ['10001', '10001', '01010', '00100', '00100', '00100', '00100'],
    '3': ['11110', '00001', '00001', '01110', '00001', '00001', '11110'],
    '8': ['01110', '10001', '10001', '01110', '10001', '10001', '01110'],
    ' ': ['00000'] * 7,
}


def write(draw, x, y, words, color, scale=1, spacing=1):
    for letter in words:
        glyph = FONT_5X7[letter]
        for row, line in enumerate(glyph):
            for col, bit in enumerate(line):
                if bit == '1':
                    draw.rectangle((x + col * scale, y + row * scale, x + col * scale + scale - 1,
                                    y + row * scale + scale - 1), fill=rgba(color))
        x += (5 + spacing) * scale
    return x


def text_width(words, scale=1, spacing=1):
    return len(words) * (5 + spacing) * scale - spacing * scale


# ---- The Strip on the horizon ------------------------------------------------------------

SKY_W, SKY_H = 360, 220


def tower(draw, lights, rng, left, width, top, bottom, lit, shade, window, glow, broken=False, crown=None):
    """A tower: lit left face, shaded right face, rows of windows, some lit at night."""
    split = left + int(width * 0.6)
    draw.rectangle((left, top, split, bottom), fill=rgba(lit))
    draw.rectangle((split + 1, top, left + width, bottom), fill=rgba(shade))

    if broken:
        for x in range(left, left + width + 1):
            bite = rng.choice((0, 0, 1, 2, 4, 6)) if rng.random() < 0.6 else 0
            draw.line([(x, top), (x, top + bite)], fill=(0, 0, 0, 0))

    for y in range(top + 5, bottom - 3, 5):
        for x in range(left + 2, left + width - 1, 3):
            if rng.random() < 0.8:
                draw.rectangle((x, y, x + 1, y + 2), fill=rgba(window if x <= split else darker(window, 0.85)))
                if rng.random() < 0.35:
                    lights.rectangle((x, y, x + 1, y + 2), fill=rgba(glow))

    if crown:
        crown(draw, lights)


def make_skyline():
    image = Image.new('RGBA', (SKY_W, SKY_H), (0, 0, 0, 0))
    glow_image = Image.new('RGBA', (SKY_W, SKY_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow_image)
    rng = random.Random(38)
    base = SKY_H - 1

    concrete = ((170, 158, 146), (124, 112, 108), (70, 62, 64))
    warm = (255, 200, 110)

    # Ruined towers of the outer city, on both sides
    for left, width, height in ((4, 16, 70), (22, 12, 52), (36, 20, 92), (58, 10, 60), (292, 18, 84), (312, 12, 58),
                                (326, 22, 76), (350, 9, 48)):
        tower(draw, lights, rng, left, width, base - height, base, concrete[0], concrete[1], concrete[2],
              (230, 170, 90), broken=True)

    # The casinos of the Strip
    def tops_crown(d, l):
        # A red sign band across the top
        d.rectangle((88, base - 124, 118, base - 118), fill=rgba((180, 60, 50)))
        l.rectangle((88, base - 124, 118, base - 118), fill=rgba((255, 90, 70)))

    tower(draw, lights, rng, 86, 34, base - 118, base, (206, 190, 168), (150, 136, 124), (78, 70, 72), warm,
          crown=tops_crown)

    def luxe_crown(d, l):
        d.polygon([(248, base - 136), (262, base - 150), (276, base - 136)], fill=rgba((230, 226, 214)))
        l.polygon([(254, base - 140), (262, base - 147), (270, base - 140)], fill=rgba((255, 240, 200)))

    tower(draw, lights, rng, 248, 28, base - 136, base, (232, 228, 216), (176, 172, 164), (96, 100, 112), (220, 230, 255),
          crown=luxe_crown)
    tower(draw, lights, rng, 214, 24, base - 96, base, (196, 150, 120), (140, 104, 88), (72, 56, 56), (255, 120, 150))
    tower(draw, lights, rng, 124, 20, base - 84, base, (186, 172, 150), (134, 122, 110), (74, 66, 66), warm)

    # The Lucky 38: a tall shaft, a round pod up top, and a needle
    cx = 178
    gold, gold_shade, gold_dark = (232, 208, 150), (178, 154, 108), (120, 102, 74)
    # Podium at the foot
    draw.rectangle((cx - 34, base - 26, cx + 34, base), fill=rgba((190, 170, 130)))
    draw.rectangle((cx + 10, base - 26, cx + 34, base), fill=rgba((140, 124, 96)))
    for x in range(cx - 30, cx + 32, 6):
        draw.rectangle((x, base - 20, x + 2, base - 14), fill=rgba((80, 70, 60)))
        lights.rectangle((x, base - 20, x + 2, base - 14), fill=rgba(warm))
    # Shaft, with fins down its sides
    draw.rectangle((cx - 8, base - 176, cx + 8, base - 26), fill=rgba(gold))
    draw.rectangle((cx + 2, base - 176, cx + 8, base - 26), fill=rgba(gold_shade))
    for side in (-1, 1):
        x = cx + side * 11
        draw.polygon([(cx + side * 8, base - 170), (x, base - 150), (x, base - 30), (cx + side * 8, base - 26)],
                     fill=rgba(gold_shade if side > 0 else gold))
    for y in range(base - 170, base - 30, 7):
        draw.line([(cx - 5, y), (cx + 5, y)], fill=rgba(gold_dark))
        if rng.random() < 0.6:
            lights.line([(cx - 5, y), (cx + 5, y)], fill=rgba((255, 220, 140)))
    # The pod: a wide disc with a band of windows
    pod_y = base - 182
    draw.ellipse((cx - 26, pod_y - 10, cx + 26, pod_y + 10), fill=rgba(gold))
    draw.pieslice((cx - 26, pod_y - 10, cx + 26, pod_y + 10), 0, 180, fill=rgba(gold_shade))
    draw.rectangle((cx - 24, pod_y - 2, cx + 24, pod_y + 2), fill=rgba((70, 60, 56)))
    for x in range(cx - 22, cx + 23, 4):
        draw.rectangle((x, pod_y - 1, x + 1, pod_y + 1), fill=rgba((110, 96, 84)))
        lights.rectangle((x, pod_y - 1, x + 1, pod_y + 1), fill=rgba((255, 236, 170)))
    draw.ellipse((cx - 16, pod_y - 16, cx + 16, pod_y - 4), fill=rgba(gold))
    draw.pieslice((cx - 16, pod_y - 16, cx + 16, pod_y - 4), 270, 90, fill=rgba(gold_shade))
    # The needle, with a light at the tip
    draw.polygon([(cx - 3, pod_y - 14), (cx + 3, pod_y - 14), (cx, base - 218)], fill=rgba(gold))
    draw.line([(cx + 1, pod_y - 14), (cx, base - 216)], fill=rgba(gold_shade))
    lights.ellipse((cx - 2, base - 220, cx + 2, base - 216), fill=rgba((255, 90, 70)))
    lights.rectangle((cx - 12, base - 164, cx + 12, base - 160), fill=rgba((255, 200, 120)))
    write(draw, cx - 5, base - 158, '3', (180, 60, 50), 1)
    write(draw, cx + 1, base - 158, '8', (180, 60, 50), 1)
    write(lights, cx - 5, base - 158, '3', (255, 90, 70), 1)
    write(lights, cx + 1, base - 158, '8', (255, 90, 70), 1)

    # A wall of low buildings along the bottom (Freeside)
    for x in range(0, SKY_W, 6):
        # Lower toward both ends, so the city trails off into the desert
        height = int(rng.randint(6, 16) * min(1, x / 60, (SKY_W - x) / 60))
        if height < 2:
            continue
        shade = rng.choice(concrete[:2])
        draw.rectangle((x, base - height, x + 5, base), fill=rgba(shade))
        if rng.random() < 0.3:
            lights.point((x + 2, base - height + 3), fill=rgba((255, 190, 100)))

    outline(image, (0, 0, SKY_W, SKY_H))
    image.save(os.path.join(IMG_OUT, 'vegas_skyline.png'))
    glow_image.save(os.path.join(IMG_OUT, 'vegas_skyline_lights.png'))


# ---- The Welcome sign ----------------------------------------------------------------------

SIGN_W, SIGN_H = 128, 160


def make_welcome_sign():
    image = Image.new('RGBA', (SIGN_W, SIGN_H), (0, 0, 0, 0))
    glow_image = Image.new('RGBA', (SIGN_W, SIGN_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow_image)
    rng = random.Random(1959)
    cream, cream_shade = (232, 222, 196), (190, 178, 152)
    red, red_dark = (196, 50, 44), (140, 34, 32)
    steel, steel_dark = (140, 144, 150), (96, 98, 104)
    rust = (150, 92, 60)
    bulb, bulb_lit = (220, 200, 150), (255, 230, 150)

    # Two posts, leaning a little
    for x in (40, 84):
        draw.rectangle((x, 96, x + 5, SIGN_H - 1), fill=rgba(steel))
        draw.rectangle((x + 3, 96, x + 5, SIGN_H - 1), fill=rgba(steel_dark))
        draw.rectangle((x - 2, SIGN_H - 4, x + 7, SIGN_H - 1), fill=rgba((110, 104, 100)))

    # The diamond board, tilted slightly
    tilt = 2
    board = [(6, 70 - tilt), (64, 30), (122, 70 + tilt), (64, 110)]
    draw.polygon(board, fill=rgba(red))
    inner = [(14, 70 - tilt), (64, 38), (114, 70 + tilt), (64, 102)]
    draw.polygon(inner, fill=rgba(cream))
    draw.polygon([(64, 70), (114, 70 + tilt), (64, 102)], fill=rgba(cream_shade))

    # Bulbs around the edge, most of them dead
    for i in range(40):
        t = i / 40
        corner = int(t * 4)
        frac = t * 4 - corner
        (x0, y0), (x1, y1) = board[corner], board[(corner + 1) % 4]
        x, y = x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac
        draw.rectangle((x - 1, y - 1, x, y), fill=rgba(bulb))
        if rng.random() < 0.3:
            lights.rectangle((x - 1, y - 1, x, y), fill=rgba(bulb_lit))

    # WELCOME, one letter in each little circle
    x = 19
    for letter in 'WELCOME':
        draw.ellipse((x - 1, 45, x + 11, 57), fill=rgba(cream_shade))
        draw.ellipse((x, 46, x + 10, 56), fill=rgba((244, 238, 222)))
        write(draw, x + 3, 48, letter, red, 1)
        x += 13

    # "TO FABULOUS" small and blue, then NEW VEGAS in thick red letters
    small = 'TO FABULOUS'
    write(draw, 64 - text_width(small) // 2, 61, small, (60, 100, 160), 1)
    big = 'NEW VEGAS'
    left = 64 - text_width(big) // 2
    write(draw, left + 1, 73, big, red_dark, 1)
    write(draw, left, 72, big, red, 1)
    lights.rectangle((left - 2, 70, left + text_width(big) + 2, 81), fill=(255, 80, 60, 70))

    # Rust streaks and bullet holes
    for _ in range(14):
        x, y = rng.randint(20, 108), rng.randint(44, 98)
        if draw.im.getpixel((x, y))[3]:
            draw.line([(x, y), (x, y + rng.randint(2, 6))], fill=rgba(rust))
    for _ in range(6):
        x, y = rng.randint(24, 104), rng.randint(46, 96)
        draw.point((x, y), fill=rgba((40, 32, 30)))

    # The star on top, on its own pole
    draw.rectangle((62, 12, 65, 32), fill=rgba(steel_dark))
    sx, sy = 64, 12
    points = []
    for i in range(16):
        r = 11 if i % 2 == 0 else 4
        angle = i * math.pi / 8 - math.pi / 2
        points.append((sx + math.cos(angle) * r, sy + math.sin(angle) * r))
    draw.polygon(points, fill=rgba((222, 96, 50)))
    draw.polygon([(p[0] * 0.5 + sx * 0.5, p[1] * 0.5 + sy * 0.5) for p in points], fill=rgba((250, 190, 90)))
    lights.polygon([(p[0] * 0.6 + sx * 0.4, p[1] * 0.6 + sy * 0.4) for p in points], fill=rgba((255, 150, 80)))

    outline(image, (0, 0, SIGN_W, SIGN_H))
    image.save(os.path.join(IMG_OUT, 'welcome_sign.png'))
    glow_image.save(os.path.join(IMG_OUT, 'welcome_sign_lights.png'))


# ---- The outskirts, and the mountains behind -----------------------------------------------

def make_far_vegas():
    """The Spring Mountains: a high, jagged range west of the city."""
    palette = [(178, 120, 110), (132, 86, 92), (156, 104, 102), (204, 150, 128), (112, 74, 84)]
    canvas = art.Canvas(WIDTH, HEIGHT, palette)
    base = 124
    rough = smooth_noise(11, 48)
    tops = [int(base - (40 + 18 * wave(x, 2, 1.1) + 9 * abs(wave(x, 6, 0.4)) + 4 * rough(x) + 2 * wave(x, 23)))
            for x in range(WIDTH)]

    for x in range(WIDTH):
        light = tops[(x + 3) % WIDTH] - tops[(x - 3) % WIDTH]
        for y in range(tops[x], base):
            depth = y - tops[x]
            color = 1 if light > 1 else 5 if light < -2 else 2
            if light in (-1, 0, 1):
                color = 3
            if depth < 1 and light >= 0:
                color = 4
            if depth > 20 and art.dither(x, y, min(16, (depth - 20) // 2 + 2)):
                color = 3
            canvas.set(x, y, color)

    save_png(canvas, 'bg_far_vegas')


def make_mid_vegas():
    palette = [
        (214, 196, 168),   # 1 concrete lit
        (176, 158, 136),   # 2 concrete mid
        (130, 116, 108),   # 3 concrete shade
        (88, 76, 76),      # 4 deep shadow
        (120, 72, 56),     # 5 rebar / rust
        (228, 180, 128),   # 6 ground lit
        (208, 156, 110),   # 7 ground
        (150, 132, 84),    # 8 scrub
        (112, 100, 66),    # 9 scrub dark
        (54, 42, 42),      # 10 outline
        (110, 84, 64),     # 11 palm trunk
        (84, 64, 50),      # 12 palm trunk dark
        (120, 110, 70),    # 13 dead fronds
        (220, 204, 170),   # 14 sign panel
        (190, 84, 66),     # 15 red
        (150, 120, 100),   # 16 faded
        (70, 110, 160),    # 17 motel blue
        (150, 150, 150),   # 18 chain-link
        (196, 170, 136),   # 19 rubble lit
        (150, 126, 106),   # 20 rubble shade
    ]
    canvas = canvas_with(WIDTH, HEIGHT, palette)
    rng = random.Random(420)
    ground = 122

    for x in range(WIDTH):
        for y in range(ground - 2, 136):
            canvas.set(x, y, 7 if art.dither(x, y, 5 + (y - ground) // 3) else 6)

    # A broken freeway overpass: a deck on columns, snapped off in the middle
    deck_top = ground - 34
    for x in range(30, 250):
        if 150 < x < 176:
            continue
        sag = 0
        if 130 <= x <= 150:
            sag = (x - 130) // 3
        if 176 <= x <= 190:
            sag = (190 - x) // 3
        for y in range(deck_top + sag, deck_top + 7 + sag):
            put(canvas, x, y, 1 if y < deck_top + 2 + sag else 2 if y < deck_top + 5 + sag else 3)
        put(canvas, x, deck_top - 1 + sag, 3 if x % 8 else 4)          # railing
        if x % 8 == 0:
            put(canvas, x, deck_top - 2 + sag, 3)
    for x in (60, 110, 210, 240):
        for y in range(deck_top + 7, ground):
            for dx in range(6):
                put(canvas, x + dx, y, 2 if dx < 3 else 3)
    # Rebar hanging from the broken ends, rubble below the gap
    for x in (150, 176):
        for i in range(5):
            put(canvas, x + (1 if x == 150 else -1) * i // 2, deck_top + 7 + i, 5)
            put(canvas, x + (1 if x == 150 else -1) * (i // 2 + 2), deck_top + 7 + i * 2, 5)
    for _ in range(40):
        x = rng.randint(146, 182)
        y = rng.randint(ground - 6, ground)
        put(canvas, x, y, 19 if rng.random() < 0.6 else 20)

    # A ruined motel with a tall sign
    motel = 300
    for y in range(ground - 18, ground):
        for x in range(motel, motel + 60):
            put(canvas, x, y, 1 if x < motel + 44 else 3)
    for x in range(motel + 4, motel + 56, 8):
        for y in range(ground - 12, ground - 2):
            put(canvas, x, y, 4)
            put(canvas, x + 1, y, 4)
    for x in range(motel - 2, motel + 62):
        put(canvas, x, ground - 19, 17)
        put(canvas, x, ground - 20, 17)
    for y in range(ground - 52, ground):
        put(canvas, motel - 10, y, 18)
        put(canvas, motel - 9, y, 3)
    for y in range(ground - 60, ground - 44):
        for x in range(motel - 20, motel + 2):
            put(canvas, x, y, 15 if 2 < y - (ground - 60) < 14 and motel - 18 < x < motel else 14)

    draw_billboard(canvas, 420, ground, (11, 12, 14, 15, 16), rng)

    # Dead palm trees
    for base, height in ((12, 40), (274, 34), (386, 44), (482, 30)):
        lean = rng.choice((-1, 1))
        for i in range(height):
            x = base + (lean * i * i) // (height * 6)
            put(canvas, x, ground - i, 11)
            put(canvas, x + 1, ground - i, 12)
        tx, ty = base + lean * height // 6, ground - height
        for angle in (-2.6, -2.1, -1.2, -0.5, 0.2, 0.7):
            for r in range(1, 9):
                droop = (r * r) // 12
                put(canvas, round(tx + math.cos(angle) * r), round(ty + math.sin(angle) * r * 0.6 + droop), 13)

    # A sagging chain-link fence along the road
    for x in range(0, WIDTH):
        if (x // 90) % 3 == 1:
            continue
        top = ground - 6 + (1 if (x % 30) in (13, 14, 15, 16) else 0)
        if x % 10 == 0:
            for y in range(ground - 8, ground + 1):
                put(canvas, x, y, 3)
        if (x + top) % 2 == 0:
            put(canvas, x, top, 18)

    for x in range(0, WIDTH, 9):
        if rng.random() < 0.5:
            draw_scrub(canvas, rng, x + rng.randint(0, 5), ground + rng.randint(0, 9), (8, 8, 9), rng.randint(1, 3))

    outline_wrapped(canvas, 10, 30, ground + 1)
    save_png(canvas, 'bg_mid_vegas')



# ---- Goodsprings, on the horizon ----------------------------------------------------------

def make_goodsprings_landmark():
    """The ninth 64x128 landmark: the saloon, the store, and the water tower on the hill."""
    path = os.path.join(IMG_OUT, 'landmarks.png')
    sheet = Image.open(path).convert('RGBA')
    sheet = sheet.crop((0, 0, 64, 128 * 8))
    frame = Image.new('RGBA', (64, 128), (0, 0, 0, 0))
    draw = ImageDraw.Draw(frame)
    wood, wood_dark, wood_lit = (138, 98, 64), (96, 66, 46), (170, 124, 82)
    hill, hill_dark = (150, 112, 80), (118, 86, 64)
    ground = 127

    # The hill behind town, with the water tower on top
    draw.polygon([(0, ground), (6, 104), (22, 94), (40, 98), (58, 108), (63, ground)], fill=rgba(hill))
    draw.polygon([(34, 97), (40, 98), (58, 108), (63, ground), (44, ground)], fill=rgba(hill_dark))
    for x in (18, 28):
        draw.line([(x, 96), (x + (2 if x == 18 else -2), 76)], fill=rgba(wood_dark), width=2)
    draw.line([(19, 90), (27, 82)], fill=rgba(wood_dark))
    draw.line([(19, 82), (27, 90)], fill=rgba(wood_dark))
    draw.rectangle((14, 64, 32, 76), fill=rgba(wood))
    draw.rectangle((26, 64, 32, 76), fill=rgba(wood_dark))
    draw.polygon([(13, 64), (23, 57), (33, 64)], fill=rgba(wood_dark))
    for y in (67, 71):
        draw.line([(14, y), (32, y)], fill=rgba((80, 72, 70)))

    # The Prospector Saloon: a false front with a sign, and a porch
    draw.rectangle((2, 100, 30, ground), fill=rgba(wood))
    draw.rectangle((2, 96, 24, 100), fill=rgba(wood_lit))
    draw.rectangle((4, 98, 22, 102), fill=rgba((196, 170, 120)))
    for x in range(6, 21, 3):
        draw.point((x, 100), fill=rgba((96, 60, 44)))
    draw.rectangle((0, 112, 32, 113), fill=rgba(wood_dark))           # porch roof
    for x in (1, 11, 21, 31):
        draw.line([(x, 113), (x, ground)], fill=rgba(wood_dark))
    draw.rectangle((12, 116, 18, ground), fill=rgba((60, 44, 34)))    # doors
    draw.rectangle((4, 104, 8, 108), fill=rgba((230, 190, 110)))
    draw.rectangle((22, 104, 26, 108), fill=rgba((230, 190, 110)))

    # The general store, lower, with a slanted roof
    draw.rectangle((36, 108, 58, ground), fill=rgba((150, 140, 124)))
    draw.polygon([(34, 108), (60, 104), (60, 107), (34, 111)], fill=rgba((110, 96, 88)))
    draw.rectangle((44, 116, 49, ground), fill=rgba((70, 58, 50)))
    draw.rectangle((38, 113, 42, 117), fill=rgba((230, 190, 110)))

    # A dead tree beside the store
    draw.line([(61, ground), (60, 100)], fill=rgba(wood_dark), width=2)
    draw.line([(60, 106), (55, 99)], fill=rgba(wood_dark))
    draw.line([(60, 103), (63, 97)], fill=rgba(wood_dark))

    outline(frame, (0, 0, 64, 128))
    full = Image.new('RGBA', (64, 128 * 9), (0, 0, 0, 0))
    full.paste(sheet, (0, 0))
    full.paste(frame, (0, 128 * 8))
    full.save(path)


if __name__ == '__main__':
    os.makedirs(IMG_OUT, exist_ok=True)
    make_skyline()
    make_welcome_sign()
    make_far_vegas()
    make_mid_vegas()
    make_goodsprings_landmark()
    print('New Vegas art written to web/assets/img/')
