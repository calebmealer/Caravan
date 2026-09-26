"""
Draws the nearer scenery for the phone version into web/assets/img/:

    bg_mid_california.png, bg_mid_mojave.png    ruins, trees, and poles by the road
    bg_near_california.png, bg_near_mojave.png  the roadside and Interstate 15
    framing.png                                 dark shapes that pass in front

Run it from the project folder:

    python tools/make_scenery.py

The game adds the light for the time of day, so everything here is drawn in
plain afternoon colors. Once you replace any of these pictures with your own
art, remove it from the list at the bottom so this script doesn't draw over it.
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_placeholder_art as art  # noqa: E402
from make_web_assets import HEIGHT, IMG_OUT, WIDTH, save_png, smooth_noise, wrap  # noqa: E402


def canvas_with(width, height, palette):
    """A canvas that allows more than the GBA's 16 colors."""
    canvas = art.Canvas(width, height, palette[:15])
    canvas.palette = [art.TRANSPARENT] + palette
    return canvas


def put(canvas, x, y, color):
    canvas.set(wrap(x), y, color)


def outline_wrapped(canvas, color, y0, y1):
    """Outlines shapes, including where they wrap around the edge of the picture."""
    marks = []

    for y in range(y0, y1 + 1):
        for x in range(canvas.width):
            if canvas.pixels[y][x] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = (x + dx) % canvas.width, y + dy
                    if y0 <= ny <= y1 and canvas.pixels[ny][nx] not in (0, color):
                        marks.append((x, y))
                        break

    for x, y in marks:
        canvas.pixels[y][x] = color


# ---- Pieces used in more than one picture -----------------------------------

def draw_building(canvas, rng, left, width, height, ground, colors, collapsed=False):
    """A ruined concrete building: lit front, shaded side, broken top, empty windows."""
    lit, mid, shade, deep, window, rebar, rubble_lit, rubble_shade = colors
    side = max(3, width // 6)
    tops = []

    for i in range(width):
        drop = 0
        if collapsed and i > width * 0.45:
            drop = int((i - width * 0.45) * 1.3)
        jag = rng.choice((0, 0, 0, 1, 2, 3)) if rng.random() < 0.55 else 0
        tops.append(ground - height + drop + jag)

    for i in range(width):
        x = left + i
        front = i < width - side
        for y in range(tops[i], ground):
            color = (lit if i > 1 else mid) if front else shade
            # Floor slabs every seven rows
            if (ground - y) % 7 == 0 and front:
                color = mid
            if y <= tops[i] + 1:
                color = deep if not front else mid
            put(canvas, x, y, color)

    # Windows: a grid of dark holes, some knocked out into bigger gaps
    for row_bottom in range(ground - 3, ground - height + 4, -7):
        for wx in range(left + 2, left + width - side - 2, 4):
            if rng.random() < 0.85 and row_bottom - 4 > tops[min(wx - left + 1, width - 1)] + 1:
                wide = 3 if rng.random() < 0.12 else 2
                for y in range(row_bottom - 4, row_bottom - 1):
                    for xx in range(wx, wx + wide):
                        put(canvas, xx, y, window)
                put(canvas, wx, row_bottom - 1, deep)

    # Rebar sticking out of the broken top
    for i in range(1, width - 1, rng.randint(3, 5)):
        if rng.random() < 0.6:
            for dy in range(1, rng.randint(2, 5)):
                put(canvas, left + i + (dy // 3), tops[i] - dy, rebar)

    # Rubble piled at the foot
    pile = rng.randint(4, 7)
    for y in range(ground - pile, ground):
        spread = (y - (ground - pile)) * 2 + 2
        for x in range(left + width - side - spread, left + width + spread):
            if rng.random() < 0.85:
                put(canvas, x, y, rubble_lit if (x + y) % 3 else rubble_shade)


def draw_pylon(canvas, base, ground, height, steel, steel_dark):
    top = ground - height
    for y in range(top, ground):
        spread = (y - top) // 5 + 1
        put(canvas, base - spread, y, steel)
        put(canvas, base + spread, y, steel_dark)
        if (y - top) % 6 == 0:
            for x in range(base - spread, base + spread + 1):
                put(canvas, x, y, steel)
        if (y - top) % 6 in (1, 2, 3) and (y - top) > 6:
            put(canvas, base - spread + ((y - top) % 6) * spread // 2, y, steel_dark)
    for x in range(base - 11, base + 12):
        put(canvas, x, top + 4, steel)
        put(canvas, x, top + 5, steel_dark)
    for x in (base - 11, base + 11):
        put(canvas, x, top + 6, steel_dark)
        put(canvas, x, top + 7, steel_dark)


def draw_billboard(canvas, left, ground, colors, rng):
    post, frame, panel, stripe, faded = colors
    top = ground - 34
    for x in (left + 4, left + 5, left + 26, left + 27):
        for y in range(top + 14, ground):
            put(canvas, x, y, post)
    for y in range(top, top + 15):
        for x in range(left, left + 32):
            put(canvas, x, y, frame)
    for y in range(top + 1, top + 14):
        for x in range(left + 1, left + 31):
            put(canvas, x, y, panel)
    # A faded ad: a big red band and a line of lettering
    for y in range(top + 3, top + 7):
        for x in range(left + 3, left + 18):
            put(canvas, x, y, stripe)
    for x in range(left + 20, left + 29, 2):
        put(canvas, x, top + 4, faded)
        put(canvas, x, top + 9, faded)
    for x in range(left + 3, left + 16, 2):
        put(canvas, x, top + 10, faded)
    # A torn corner
    for y in range(top + 1, top + 5):
        for x in range(left + 31 - (5 - (y - top)), left + 31):
            put(canvas, x, y, 0)


def draw_dead_tree(canvas, rng, base, ground, height, bark, bark_dark):
    def branch(x, y, angle, length, thickness):
        if length < 2:
            return
        end_x = x + math.cos(angle) * length
        end_y = y - math.sin(angle) * length
        steps = int(length) + 1
        for s in range(steps):
            px = round(x + (end_x - x) * s / steps)
            py = round(y + (end_y - y) * s / steps)
            for t in range(thickness):
                put(canvas, px + t, py, bark if t == 0 else bark_dark)
        branch(end_x, end_y, angle + rng.uniform(0.3, 0.7), length * rng.uniform(0.55, 0.7), max(thickness - 1, 1))
        if rng.random() < 0.8:
            branch(end_x, end_y, angle - rng.uniform(0.3, 0.7), length * rng.uniform(0.5, 0.65), max(thickness - 1, 1))

    branch(base, ground, math.pi / 2 + rng.uniform(-0.1, 0.1), height * 0.45, 2)


def draw_joshua_tree(canvas, rng, base, ground, height, trunk, trunk_dark, leaves, leaves_dark, leaves_lit):
    """A Joshua tree: a shaggy trunk splitting into crooked arms, spiky tufts at the tips."""
    tips = []

    def arm(x, y, angle, length, depth):
        end_x = x + math.cos(angle) * length
        end_y = y - math.sin(angle) * length
        steps = max(int(length), 1)
        for s in range(steps + 1):
            px = round(x + (end_x - x) * s / steps)
            py = round(y + (end_y - y) * s / steps)
            put(canvas, px, py, trunk)
            put(canvas, px + 1, py, trunk_dark)
            if depth == 0:
                put(canvas, px - 1, py, trunk)
        if depth >= 2 or length < 4:
            tips.append((round(end_x), round(end_y)))
            return
        count = 2 if rng.random() < 0.7 else 3
        for k in range(count):
            spread = (k - (count - 1) / 2) * rng.uniform(0.6, 0.9)
            arm(end_x, end_y, math.pi / 2 + spread + rng.uniform(-0.2, 0.2), length * rng.uniform(0.5, 0.7), depth + 1)

    arm(base, ground, math.pi / 2 + rng.uniform(-0.08, 0.08), height * 0.5, 0)

    for x, y in tips:
        for dy in range(-4, 3):
            for dx in range(-3, 4):
                if abs(dx) + abs(dy) * 0.8 <= 3.6 and rng.random() < 0.85:
                    color = leaves_lit if dx < 0 and dy < 0 else leaves if dx < 1 else leaves_dark
                    put(canvas, x + dx, y + dy, color)
        # Spikes poking out
        for dx, dy in ((-4, -2), (4, -1), (0, -5), (-3, 2), (3, 3)):
            put(canvas, x + dx, y + dy, leaves_dark)


def draw_rocks(canvas, rng, left, ground, count, size, lit, mid, shade):
    for _ in range(count):
        cx = left + rng.randint(0, size * 2)
        rx = rng.randint(size // 2, size)
        ry = rng.randint(max(size // 3, 2), max(size * 2 // 3, 3))
        cy = ground - ry + 2
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and y < ground:
                    lightness = (x - cx) / rx * 0.6 + (y - cy) / ry
                    color = lit if lightness < -0.35 else mid if lightness < 0.45 else shade
                    put(canvas, x, y, color)


def draw_scrub(canvas, rng, x, ground, colors, size=3):
    lit, mid, dark = colors
    for dy in range(size + 1):
        for dx in range(-size - 1, size + 2):
            if abs(dx) * 0.7 + dy <= size and rng.random() < 0.8:
                put(canvas, x + dx, ground - dy, lit if dx < 0 and dy > 1 else mid if dx < 2 else dark)


# ---- The middle distance --------------------------------------------------------

def make_mid_california():
    palette = [
        (212, 190, 156),   # 1 concrete lit
        (182, 160, 134),   # 2 concrete mid
        (140, 120, 112),   # 3 concrete shade
        (96, 80, 80),      # 4 deep shadow
        (62, 52, 58),      # 5 window
        (120, 72, 56),     # 6 rebar / rust
        (196, 170, 136),   # 7 rubble lit
        (150, 126, 106),   # 8 rubble shade
        (166, 102, 70),    # 9 steel
        (116, 70, 54),     # 10 steel dark
        (220, 204, 170),   # 11 billboard panel
        (190, 84, 66),     # 12 faded red
        (150, 120, 100),   # 13 faded lettering
        (110, 84, 64),     # 14 bark
        (78, 58, 48),      # 15 bark dark
        (214, 186, 140),   # 16 ground lit
        (196, 166, 124),   # 17 ground
        (150, 140, 90),    # 18 scrub
        (116, 110, 72),    # 19 scrub dark
        (54, 44, 44),      # 20 outline
        (176, 164, 108),   # 21 scrub lit
    ]
    canvas = canvas_with(WIDTH, HEIGHT, palette)
    rng = random.Random(15)
    ground = 122
    concrete = (1, 2, 3, 4, 5, 6, 7, 8)

    for x in range(WIDTH):
        for y in range(ground - 2, 136):
            canvas.set(x, y, 17 if art.dither(x, y, 5 + (y - ground) // 3) else 16)

    for left, width, height, collapsed in ((8, 34, 48, False), (46, 16, 26, False), (150, 30, 60, True),
                                           (186, 14, 30, False), (310, 34, 40, False), (348, 18, 24, True),
                                           (452, 26, 44, False)):
        draw_building(canvas, rng, left, width, height, ground, concrete, collapsed)

    draw_billboard(canvas, 84, ground, (14, 15, 11, 12, 13), rng)
    draw_billboard(canvas, 392, ground, (14, 15, 11, 12, 13), rng)
    draw_pylon(canvas, 252, ground, 48, 9, 10)

    for base, height in ((128, 22), (286, 26), (430, 18)):
        draw_dead_tree(canvas, rng, base, ground, height, 14, 15)

    for x in range(0, WIDTH, 11):
        if rng.random() < 0.6:
            draw_scrub(canvas, rng, x + rng.randint(0, 6), ground + rng.randint(0, 8), (21, 18, 19), rng.randint(1, 3))

    outline_wrapped(canvas, 20, 30, ground + 1)
    save_png(canvas, 'bg_mid_california')


def make_mid_mojave():
    palette = [
        (98, 78, 58),      # 1 trunk
        (70, 54, 44),      # 2 trunk dark
        (132, 148, 92),    # 3 leaves
        (92, 110, 70),     # 4 leaves dark
        (170, 180, 116),   # 5 leaves lit
        (206, 132, 88),    # 6 rock lit
        (168, 100, 72),    # 7 rock
        (120, 72, 58),     # 8 rock shade
        (120, 88, 64),     # 9 pole
        (60, 50, 50),      # 10 wire
        (190, 180, 160),   # 11 tank / canopy lit
        (146, 136, 122),   # 12 tank shade
        (180, 70, 56),     # 13 sign red
        (228, 180, 128),   # 14 ground lit
        (208, 156, 110),   # 15 ground
        (150, 132, 84),    # 16 scrub
        (112, 100, 66),    # 17 scrub dark
        (54, 42, 42),      # 18 outline
        (212, 196, 164),   # 19 building lit
        (160, 146, 128),   # 20 building shade
        (70, 60, 62),      # 21 window
    ]
    canvas = canvas_with(WIDTH, HEIGHT, palette)
    rng = random.Random(330)
    ground = 122

    for x in range(WIDTH):
        for y in range(ground - 2, 136):
            canvas.set(x, y, 15 if art.dither(x, y, 5 + (y - ground) // 3) else 14)

    # Boulder piles
    for left, count, size in ((20, 5, 8), (206, 4, 6), (330, 6, 9), (470, 3, 6)):
        draw_rocks(canvas, rng, left, ground + 1, count, size, 6, 7, 8)

    # A water tower
    tower = 150
    for leg in (-9, -3, 3, 9):
        for y in range(ground - 30, ground):
            put(canvas, tower + leg + (leg // 3 if y > ground - 20 else 0) * 0, y, 9)
    for y in range(ground - 30, ground, 6):
        for x in range(tower - 9, tower + 10):
            if (x + y) % 2 == 0:
                put(canvas, x, y, 9)
    for y in range(ground - 46, ground - 30):
        for x in range(tower - 12, tower + 13):
            put(canvas, x, y, 11 if x < tower + 4 else 12)
    for x in range(tower - 13, tower + 14):
        put(canvas, x, ground - 46, 12)
    for x in range(tower - 6, tower + 7):
        put(canvas, x, ground - 47, 12)

    # A ruined gas station: canopy on posts, a small shop, a sign
    station = 400
    for y in range(ground - 22, ground - 18):
        for x in range(station - 22, station + 22):
            put(canvas, x, y, 11 if y < ground - 20 else 12)
    for x in (station - 18, station + 16):
        for y in range(ground - 18, ground):
            put(canvas, x, y, 12)
    for y in range(ground - 16, ground):
        for x in range(station + 26, station + 44):
            put(canvas, x, y, 19 if x < station + 40 else 20)
    for x in range(station + 29, station + 37, 4):
        for y in range(ground - 12, ground - 7):
            put(canvas, x, y, 21)
            put(canvas, x + 1, y, 21)
    for y in range(ground - 40, ground):
        put(canvas, station - 30, y, 9)
    for y in range(ground - 44, ground - 34):
        for x in range(station - 37, station - 23):
            put(canvas, x, y, 13 if 1 < y - (ground - 44) < 9 and station - 36 < x < station - 24 else 11)

    # Telephone poles with sagging wires
    poles = [x for x in range(40, WIDTH + 40, 128)]
    for x in poles:
        for y in range(ground - 36, ground):
            put(canvas, x, y, 9)
        for dx in range(-5, 6):
            put(canvas, x + dx, ground - 33, 9)

    # Joshua trees
    for base, height in ((68, 34), (104, 22), (250, 40), (284, 18), (366, 28), (452, 36), (494, 20)):
        draw_joshua_tree(canvas, rng, base, ground + 1, height, 1, 2, 3, 4, 5)

    for x in range(0, WIDTH, 9):
        if rng.random() < 0.55:
            draw_scrub(canvas, rng, x + rng.randint(0, 5), ground + rng.randint(0, 9), (5, 16, 17), rng.randint(1, 3))

    outline_wrapped(canvas, 18, 30, ground + 1)

    # Wires sag between the poles (drawn after the outlines so they stay thin)
    for x in poles:
        for wire in (-4, 4):
            for step in range(129):
                sag = math.sin(step / 128 * math.pi) * 9
                put(canvas, x + wire + step, round(ground - 33 + sag), 10)

    save_png(canvas, 'bg_mid_mojave')


# ---- The roadside and the road ---------------------------------------------------

ROAD_TOP = 140
ROAD_BOTTOM = 160


def draw_road(canvas, rng, colors):
    asphalt, asphalt_dark, crack, patch, dash, dash_worn, edge = colors

    for x in range(WIDTH):
        for y in range(ROAD_TOP, ROAD_BOTTOM):
            canvas.set(x, y, asphalt_dark if art.dither(x, y, 4) or rng.random() < 0.04 else asphalt)
        canvas.set(x, ROAD_TOP, edge)
        canvas.set(x, ROAD_BOTTOM - 1, asphalt_dark)
        canvas.set(x, ROAD_TOP + 1, edge if rng.random() < 0.7 else asphalt)

    # Tar patches
    for _ in range(6):
        left = rng.randrange(WIDTH)
        top = rng.randint(ROAD_TOP + 3, ROAD_BOTTOM - 6)
        for y in range(top, top + rng.randint(3, 5)):
            for x in range(left, left + rng.randint(8, 18)):
                put(canvas, x, y, patch)

    # Faded center dashes
    for start in range(0, WIDTH, 32):
        for x in range(start, start + 14):
            for y in (ROAD_TOP + 9, ROAD_TOP + 10):
                if rng.random() < 0.85:
                    put(canvas, x, y, dash if rng.random() < 0.7 else dash_worn)

    # Cracks wandering across
    for _ in range(26):
        x, y = rng.randrange(WIDTH), rng.randint(ROAD_TOP + 2, ROAD_BOTTOM - 2)
        for _ in range(rng.randint(5, 12)):
            put(canvas, x, y, crack)
            x += 1
            y = min(max(y + rng.choice((-1, 0, 0, 1)), ROAD_TOP + 2), ROAD_BOTTOM - 2)


def draw_shield(canvas, sign_x, colors):
    post, white, blue, red, dark = colors
    sign_y = ROAD_TOP - 24
    for y in range(sign_y + 6, ROAD_TOP - 1):
        put(canvas, sign_x, y, post)
    for y in range(sign_y - 4, sign_y + 8):
        half = 6 if y < sign_y + 3 else 6 - (y - sign_y - 3)
        for x in range(sign_x - half, sign_x + half + 1):
            put(canvas, x, y, white)
    for y in range(sign_y - 3, sign_y + 7):
        half = 5 if y < sign_y + 3 else 5 - (y - sign_y - 3)
        for x in range(sign_x - half, sign_x + half + 1):
            put(canvas, x, y, blue if y > sign_y - 1 else red)
    # "15"
    for y in range(sign_y, sign_y + 5):
        put(canvas, sign_x - 3, y, white)
    for x, y in ((0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 2), (2, 3), (2, 4), (1, 4), (0, 4)):
        put(canvas, sign_x - 1 + x, sign_y + y, white)


def make_near(region):
    mojave = region == 'mojave'
    palette = [
        (82, 78, 76),      # 1 asphalt
        (66, 62, 62),      # 2 asphalt dark
        (44, 40, 40),      # 3 crack
        (54, 52, 54),      # 4 tar patch
        (214, 188, 96),    # 5 dash
        (160, 144, 96),    # 6 dash worn
        (190, 184, 170),   # 7 edge line
        (226, 178, 126) if mojave else (212, 184, 138),   # 8 roadside lit
        (200, 150, 108) if mojave else (188, 160, 118),   # 9 roadside
        (164, 118, 86) if mojave else (156, 128, 96),     # 10 roadside shade
        (110, 96, 60),     # 11 bush dark
        (140, 128, 76),    # 12 bush
        (178, 166, 104),   # 13 bush lit
        (150, 150, 150),   # 14 metal
        (104, 100, 100),   # 15 metal dark
        (240, 236, 224),   # 16 sign white
        (52, 84, 150),     # 17 sign blue
        (176, 52, 48),     # 18 sign red
        (48, 40, 40),      # 19 outline
        (206, 132, 88),    # 20 rock lit
        (164, 98, 72),     # 21 rock
        (116, 70, 58),     # 22 rock shade
        (98, 78, 58),      # 23 trunk
        (70, 54, 44),      # 24 trunk dark
        (132, 148, 92),    # 25 leaves
        (92, 110, 70),     # 26 leaves dark
        (170, 180, 116),   # 27 leaves lit
        (124, 88, 62),     # 28 wood
        (40, 36, 40),      # 29 tire
    ]
    canvas = canvas_with(WIDTH, HEIGHT, palette)
    rng = random.Random(61 if not mojave else 66)

    # The roadside above the road, and the shoulder below it
    for x in range(WIDTH):
        for y in range(ROAD_TOP - 12, ROAD_TOP):
            canvas.set(x, y, 8 if y < ROAD_TOP - 7 else 9 if art.dither(x, y, 8) else 10)
        for y in range(ROAD_BOTTOM, HEIGHT):
            canvas.set(x, y, 9 if art.dither(x, y, 6 + (y - ROAD_BOTTOM) // 6) else 10)

    draw_road(canvas, rng, (1, 2, 3, 4, 5, 6, 7))

    # Pebbles on the shoulder
    for _ in range(90):
        x, y = rng.randrange(WIDTH), rng.randint(ROAD_BOTTOM + 1, HEIGHT - 1)
        put(canvas, x, y, 10 if rng.random() < 0.6 else 8)

    if mojave:
        for x in range(8, WIDTH, 26):
            if rng.random() < 0.8:
                draw_scrub(canvas, rng, x + rng.randint(0, 10), ROAD_TOP - 2, (13, 12, 11), rng.randint(3, 5))
        for left in (60, 300):
            draw_rocks(canvas, rng, left, ROAD_TOP - 1, 3, 5, 20, 21, 22)
        for base, height in ((190, 42), (430, 34)):
            draw_joshua_tree(canvas, rng, base, ROAD_TOP - 2, height, 23, 24, 25, 26, 27)
    else:
        # A rusted guardrail, bent and broken in places
        for x in range(0, WIDTH):
            gap = 150 < x < 200 or 420 < x < 446
            if not gap:
                put(canvas, x, ROAD_TOP - 6, 14)
                put(canvas, x, ROAD_TOP - 5, 15)
                if x % 12 == 0:
                    for y in range(ROAD_TOP - 6, ROAD_TOP):
                        put(canvas, x, y, 15)
        for x in range(4, WIDTH, 18):
            if rng.random() < 0.8:
                draw_scrub(canvas, rng, x + rng.randint(0, 8), ROAD_TOP - 8, (13, 12, 11), rng.randint(2, 3))
        # An old tire
        for y in range(ROAD_BOTTOM + 8, ROAD_BOTTOM + 13):
            for x in range(96, 106):
                if ((x - 100.5) / 5) ** 2 + ((y - 110.5 - ROAD_BOTTOM + 100) / 2.5) ** 2 <= 1:
                    put(canvas, x, y, 29)
        draw_rocks(canvas, rng, 250, ROAD_TOP - 1, 2, 4, 20, 21, 22)

    for sign_x in (130, 390):
        draw_shield(canvas, sign_x, (15, 16, 17, 18, 19))

    outline_wrapped(canvas, 19, 60, ROAD_TOP - 1)
    save_png(canvas, 'bg_near_' + region)


# ---- Framing: dark shapes that slide past in front ------------------------------

FRAME_WIDTH = 112
FRAME_HEIGHT = 128


def make_framing():
    """Frames, bottom-aligned: boulders, a Joshua tree, a dead tree, a wrecked car,
    a rock with brush, and a leaning sign post."""
    palette = [(34, 28, 34), (52, 42, 48), (78, 62, 62), (26, 22, 26)]
    body, mid, rim, deep = 1, 2, 3, 4
    frames = 6
    canvas = canvas_with(FRAME_WIDTH, FRAME_HEIGHT * frames, palette)
    rng = random.Random(4)
    bottom = lambda frame: (frame + 1) * FRAME_HEIGHT - 1  # noqa: E731

    def blob(cx, cy, rx, ry, frame):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and y <= bottom(frame):
                    lit = ((x - cx) / rx + (y - cy) / ry) < -0.9
                    canvas.set(x, y, rim if lit else body if (y - cy) < ry * 0.3 else deep)

    # 0: a heap of boulders
    b = bottom(0)
    for cx, cy, rx, ry in ((30, b - 12, 26, 18), (70, b - 8, 30, 16), (50, b - 30, 20, 16), (90, b - 20, 14, 12)):
        blob(cx, cy, rx, ry, 0)

    # 1: a Joshua tree
    tree_rng = random.Random(8)
    tips = []

    def arm(x, y, angle, length, depth, frame):
        end_x = x + math.cos(angle) * length
        end_y = y - math.sin(angle) * length
        steps = max(int(length), 1)
        width = 9 - depth * 3
        for s in range(steps + 1):
            px = round(x + (end_x - x) * s / steps)
            py = round(y + (end_y - y) * s / steps)
            for w in range(width):
                canvas.set(px + w - width // 2, py, rim if w == 0 else body)
        if depth >= 2:
            tips.append((round(end_x), round(end_y)))
            return
        for k in range(2):
            spread = (k - 0.5) * tree_rng.uniform(0.7, 1.0)
            arm(end_x, end_y, math.pi / 2 + spread, length * tree_rng.uniform(0.55, 0.7), depth + 1, frame)

    arm(56, bottom(1), math.pi / 2 + 0.05, 48, 0, 1)
    for x, y in tips:
        for dy in range(-13, 8):
            for dx in range(-10, 11):
                if abs(dx) * 0.8 + abs(dy) * 0.7 <= 9 and tree_rng.random() < 0.82:
                    canvas.set(x + dx, y + dy, rim if dx + dy < -6 else body if dy < 2 else deep)

    # 2: a dead tree
    tree_rng = random.Random(21)

    def branch(x, y, angle, length, thickness):
        if length < 3:
            return
        end_x = x + math.cos(angle) * length
        end_y = y - math.sin(angle) * length
        steps = int(length) + 1
        for s in range(steps):
            px = round(x + (end_x - x) * s / steps)
            py = round(y + (end_y - y) * s / steps)
            for t in range(thickness):
                canvas.set(px + t - thickness // 2, py, rim if t == 0 else body)
        branch(end_x, end_y, angle + tree_rng.uniform(0.3, 0.6), length * 0.66, max(thickness - 1, 1))
        branch(end_x, end_y, angle - tree_rng.uniform(0.3, 0.7), length * 0.6, max(thickness - 1, 1))

    branch(52, bottom(2), math.pi / 2 - 0.06, 50, 5)

    # 3: a wrecked car, rusted out and sagging
    b = bottom(3)
    for y in range(b - 30, b - 6):
        for x in range(6, 106):
            roof = 28 <= x <= 78 and y >= b - 30
            body_part = y >= b - 18
            if roof or body_part:
                canvas.set(x, y, rim if y in (b - 30, b - 18) and x < 60 else body)
    for x0, x1 in ((34, 50), (54, 74)):
        for y in range(b - 27, b - 20):
            for x in range(x0, x1):
                canvas.set(x, y, 0 if y < b - 22 else deep)
    for cx in (26, 88):
        blob(cx, b - 5, 10, 6, 3)

    # 4: a rock with brush around it
    b = bottom(4)
    blob(56, b - 14, 36, 18, 4)
    for x in range(8, 106, 3):
        height = rng.randint(4, 12)
        for y in range(b - height, b + 1):
            canvas.set(x + (b - y) // 4, y, body if rng.random() < 0.8 else rim)

    # 5: a leaning post with a bent sign
    b = bottom(5)
    for y in range(b - 90, b + 1):
        x = 50 + (b - y) // 12
        for w in range(4):
            canvas.set(x + w, y, rim if w == 0 else body)
    for y in range(b - 96, b - 70):
        for x in range(34 + (b - y) // 12, 82 + (b - y) // 10):
            canvas.set(x, y, mid if (x + y) % 9 else body)
    for x in range(40, 76, 6):
        canvas.set(x + 4, b - 84, 0)
        canvas.set(x + 5, b - 84, 0)

    save_png(canvas, 'framing')


if __name__ == '__main__':
    os.makedirs(IMG_OUT, exist_ok=True)
    make_mid_california()
    make_mid_mojave()
    make_near('california')
    make_near('mojave')
    make_framing()
    print('Scenery written to web/assets/img/')
