"""
Draws landmark pictures at the phone version's finer resolution into
web/assets/img/. These replace the older landmark art for their stops:

    landmark_outpost.png   240x256: the two statues at the Mojave Outpost, an NCR
                           Ranger and a cowboy shaking hands, built from rusted
                           scrap-metal plates
    landmark_novac.png     240x256: Dinky the Dinosaur leaning on the MOTEL sign,
                           the motel, the water tower, and the NO VAC sign

The game draws them at half size when you arrive, smaller farther away. Run it
from the project folder:

    python tools/make_landmark_art.py

Once you replace any of these with your own art, remove it from the list at the
bottom so this script doesn't draw over it.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_web_assets import IMG_OUT  # noqa: E402

OUTLINE = (40, 24, 20, 255)


def make_outpost_statues():
    width, height = 240, 256
    ground = height - 1
    rng = random.Random(300)

    # Each body part is drawn as a flat shape into a label map, in back-to-front order.
    # Parts touching one another get a dark seam between them.
    labels = Image.new('L', (width, height), 0)
    draw = ImageDraw.Draw(labels)
    part = iter(range(1, 255))
    shade_of = {}             # part label -> how much it faces away from the light (0 lit, 1 shaded)

    def shape(points, shade=0.0, kind='polygon'):
        label = next(part)
        shade_of[label] = shade
        if kind == 'polygon':
            draw.polygon(points, fill=label)
        elif kind == 'ellipse':
            draw.ellipse(points, fill=label)
        elif kind == 'limb':
            (x0, y0), (x1, y1), thickness = points
            draw.line([(x0, y0), (x1, y1)], fill=label, width=thickness)
            r = thickness / 2
            draw.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=label)
            draw.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=label)
        return label

    # ---- The NCR Ranger, on the left, facing right ----
    # Far arm hanging down behind the coat
    shape(((44, 72), (40, 150), 15), 0.6, 'limb')
    shape((36, 146, 48, 160), 0.6, 'ellipse')
    # Legs and boots, showing below the coat
    shape([(54, 180), (68, 180), (68, 240), (52, 240)], 0.5)
    shape([(74, 180), (88, 180), (90, 240), (74, 240)], 0.2)
    shape([(48, 236), (70, 236), (72, 248), (46, 248)], 0.4)
    shape([(72, 236), (94, 236), (98, 248), (72, 248)], 0.2)
    # The long duster, flaring and tattered at the hem
    hem = [(26, 206)]
    x = 26
    while x < 112:
        x += rng.randint(5, 9)
        hem.append((min(x, 114), 206 + rng.choice((-6, 0, 4, 8, 12))))
    coat = [(46, 60), (88, 60), (98, 90), (116, 206)] + list(reversed(hem)) + [(30, 120)]
    shape(coat, 0.15)
    # A split up the front of the coat, legs showing through
    shape([(92, 150), (100, 150), (110, 206), (92, 206)], 0.55)
    # Armored shoulders, a high collar, the Ranger helmet, and its gas mask
    shape([(36, 60), (60, 56), (62, 78), (38, 82)], 0.1)
    shape([(78, 56), (98, 60), (102, 80), (82, 78)], 0.3)
    shape([(52, 42), (84, 42), (90, 64), (48, 64)], 0.3)
    shape([(50, 34), (86, 34), (92, 44), (46, 46)], 0.2)         # neck guard flaring out behind
    shape((54, 14, 86, 44), 0.1, 'ellipse')                      # helmet dome
    shape([(56, 26), (86, 24), (88, 30), (56, 32)], 0.3)          # helmet rim
    shape([(76, 32), (90, 34), (92, 46), (80, 48)], 0.35)         # mask front
    shape((88, 42, 97, 51), 0.5, 'ellipse')                      # filter
    # The near arm reaching out to shake hands
    shape(((88, 74), (106, 94), 16), 0.25, 'limb')
    shape(((106, 94), (118, 100), 13), 0.25, 'limb')

    # ---- The cowboy, on the right, facing left ----
    shape(((192, 90), (200, 150), 14), 0.55, 'limb')             # far arm at his side
    shape((194, 146, 208, 160), 0.55, 'ellipse')                 # fist
    shape([(152, 148), (168, 148), (166, 236), (150, 236)], 0.3)  # near leg
    shape([(174, 148), (192, 148), (194, 236), (176, 236)], 0.6)  # far leg
    shape([(144, 232), (168, 232), (168, 246), (140, 246)], 0.3)
    shape([(174, 232), (196, 232), (200, 246), (174, 246)], 0.6)
    shape([(142, 80), (200, 80), (194, 150), (150, 150)], 0.35)  # jacket, wide at the shoulders
    shape([(146, 144), (198, 144), (198, 152), (146, 152)], 0.5)  # belt
    shape([(186, 74), (208, 80), (210, 100), (192, 104)], 0.5)    # shoulder plate
    shape((156, 50, 188, 84), 0.3, 'ellipse')                    # head
    shape([(152, 76), (190, 76), (186, 88), (156, 88)], 0.4)      # neckerchief
    shape([(160, 32), (186, 32), (190, 56), (156, 56)], 0.25)     # hat crown
    shape((132, 50, 212, 64), 0.2, 'ellipse')                    # hat brim
    shape(((150, 90), (134, 104), 15), 0.2, 'limb')              # near arm
    shape(((134, 104), (122, 102), 13), 0.2, 'limb')

    # Rubble piled at their feet
    for cx, cy, rx, ry in ((44, 250, 28, 9), (90, 252, 26, 8), (150, 250, 26, 8), (196, 252, 30, 9),
                           (120, 253, 16, 5), (66, 244, 12, 6), (178, 244, 14, 6)):
        label = shape((cx - rx, cy - ry, cx + rx, cy + ry), 0.5, 'ellipse')
        shade_of[label] = -1                                      # rock, not rusted metal

    # ---- Paint: rusted plates, seams, holes, and light from the left ----
    lab = labels.load()
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    px = image.load()

    # Scrap plates: rows of rectangular sheets, each row cut at different places,
    # like metal patched together. Every pixel gets the number of its sheet.
    plate_of = [[0] * width for _ in range(height)]
    tints = []
    y = 0
    while y < height:
        row = rng.randint(5, 16)
        x = -rng.randint(0, 12)
        while x < width:
            sheet = rng.randint(6, 28)
            index = len(tints)
            tints.append(rng.uniform(-0.13, 0.13))
            # Some sheets sit a little higher or lower than the row
            top = y + rng.choice((0, 0, -2, 2, -4, 3))
            for yy in range(max(top, 0), min(y + row, height)):
                for xx in range(max(x, 0), min(x + sheet, width)):
                    plate_of[yy][xx] = index
            x += sheet
        y += row
    plates = [[plate_of[y][x] if lab[x, y] else -1 for x in range(width)] for y in range(height)]

    rust_lit, rust, rust_dark, rust_deep = (224, 136, 76), (170, 92, 52), (118, 62, 40), (78, 42, 32)
    rock_lit, rock, rock_dark = (176, 150, 130), (132, 110, 98), (92, 76, 70)

    def mix(a, b, t):
        return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

    for y in range(height):
        for x in range(width):
            label = lab[x, y]
            if not label:
                continue
            shade = shade_of[label]
            # How close we are to the lit (left) and shaded (right) edges of this part
            left_edge = next((d for d in range(1, 6) if x - d < 0 or lab[x - d, y] != label), 6)
            right_edge = next((d for d in range(1, 6) if x + d >= width or lab[x + d, y] != label), 6)

            if shade < 0:
                color = rock_lit if left_edge <= 2 else rock_dark if right_edge <= 3 else rock
                if rng.random() < 0.12:
                    color = rock_dark if color != rock_dark else rock
                px[x, y] = color + (255,)
                continue

            level = 0.35 + shade * 0.45 + tints[plates[y][x]]
            if left_edge <= 2:
                level -= 0.35                     # a bright rim where the sun catches the edge
            elif right_edge <= 3:
                level += 0.25
            level = min(max(level, 0), 1)
            if level < 0.33:
                color = mix(rust_lit, rust, level / 0.33)
            elif level < 0.66:
                color = mix(rust, rust_dark, (level - 0.33) / 0.33)
            else:
                color = mix(rust_dark, rust_deep, (level - 0.66) / 0.34)

            # Seams between plates, rivets, and rust holes
            p = plates[y][x]
            # Seams where one sheet meets another; some sheets are welded smooth
            neighbors = [q for q in ((plates[y][x + 1] if x + 1 < width else -1),
                                     (plates[y + 1][x] if y + 1 < height else -1)) if q not in (p, -1)]
            seam = any((p * 31 + q * 17) % 4 for q in neighbors)
            if seam:
                color = mix(color, rust_deep, 0.6)
            elif (x * 13 + y * 7 + p) % 97 == 0:
                color = (60, 36, 30)
            elif (x + y * 3 + p * 5) % 61 == 0:
                color = mix(color, rust_lit, 0.5)
            px[x, y] = color + (255,)

    # Dark outlines around each part, and between parts that overlap
    marks = []
    for y in range(height):
        for x in range(width):
            label = lab[x, y]
            for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < width and 0 <= ny < height):
                    continue
                other = lab[nx, ny]
                if label == 0 and other:
                    marks.append((x, y))
                    break
                if label and other and other > label and shade_of[label] >= 0:
                    marks.append((x, y))
                    break
    for x, y in marks:
        px[x, y] = OUTLINE

    # The Ranger's goggles, glinting
    for gx in (80, 86):
        px[gx, 36] = (210, 70, 50, 255)
        px[gx + 1, 36] = (240, 110, 70, 255)
        px[gx, 37] = (150, 40, 34, 255)
        px[gx + 1, 37] = (150, 40, 34, 255)

    feather([image], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_outpost.png'))


# ---- Baker: the world's tallest thermometer -------------------------------------------------

SEGMENTS = {
    '1': 'bc', '3': 'abcdg', '4': 'bcfg',
}


def seven_segment(draw, x, y, digit, color, w=6, h=11):
    """A digital-display digit, w x h, with segments two pixels thick."""
    on = SEGMENTS[digit]
    mid = y + h // 2
    bars = {
        'a': (x + 1, y, x + w - 2, y + 1), 'g': (x + 1, mid - 1, x + w - 2, mid), 'd': (x + 1, y + h - 2, x + w - 2, y + h - 1),
        'f': (x, y + 1, x + 1, mid - 1), 'b': (x + w - 2, y + 1, x + w - 1, mid - 1),
        'e': (x, mid, x + 1, y + h - 2), 'c': (x + w - 2, mid, x + w - 1, y + h - 2),
    }
    for segment in on:
        draw.rectangle(bars[segment], fill=color)


def make_baker_thermometer():
    width, height = 120, 256
    ground = height - 1
    rng = random.Random(134)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)

    cream, cream_lit, cream_shade, cream_dark = (222, 212, 188, 255), (240, 234, 214, 255), (170, 160, 142, 255), (120, 112, 104, 255)
    red, red_dark, red_lit = (196, 50, 40, 255), (130, 30, 28, 255), (236, 96, 70, 255)
    concrete, concrete_shade = (168, 158, 146, 255), (120, 112, 106, 255)

    # A ruined roadside diner at the foot, left side
    draw.rectangle((2, 222, 40, ground), fill=(196, 176, 140, 255))
    draw.rectangle((30, 222, 40, ground), fill=(150, 132, 108, 255))
    draw.polygon([(0, 222), (42, 216), (42, 220), (0, 226)], fill=(176, 70, 56, 255))      # sloped roof
    for x in range(6, 28, 7):
        draw.rectangle((x, 230, x + 4, 240), fill=(60, 52, 50, 255))
    draw.rectangle((12, 244, 20, ground), fill=(70, 58, 50, 255))
    draw.rectangle((4, 202, 30, 212), fill=(226, 206, 150, 255))                           # sign on a pole
    draw.rectangle((16, 212, 17, 216), fill=cream_dark)
    for x in range(7, 28, 3):
        draw.point((x, 207), fill=red)

    # The plinth, with steps
    draw.rectangle((36, 236, 96, ground), fill=concrete)
    draw.rectangle((80, 236, 96, ground), fill=concrete_shade)
    draw.rectangle((42, 228, 90, 236), fill=concrete)
    draw.rectangle((78, 228, 90, 236), fill=concrete_shade)

    # The tower: a tall, tapering column, lit on the left
    for y in range(18, 229):
        t = (y - 18) / 210
        half = 9 + t * 7
        left, right = 64 - half, 64 + half
        draw.line([(left, y), (right, y)], fill=cream)
        draw.line([(left, y), (left + 2, y)], fill=cream_lit)
        draw.line([(64 + half * 0.35, y), (right, y)], fill=cream_shade)
        draw.point((right, y), fill=cream_dark)
    # A rounded cap
    draw.pieslice((54, 8, 74, 28), 180, 360, fill=cream)
    draw.pieslice((54, 8, 74, 28), 270, 360, fill=cream_shade)
    # A red band under the cap, and the beacon on top
    draw.rectangle((54, 18, 74, 21), fill=red)
    draw.rectangle((63, 3, 65, 8), fill=cream_dark)
    draw.rectangle((62, 1, 66, 3), fill=red_dark)
    lights.ellipse((60, -1, 68, 6), fill=(255, 80, 60, 255))

    # The digital display near the top, stuck at 134
    draw.rectangle((51, 26, 77, 42), fill=(40, 36, 36, 255))
    draw.rectangle((51, 26, 77, 27), fill=cream_dark)
    for index, digit in enumerate('134'):
        seven_segment(draw, 54 + index * 8, 29, digit, (150, 60, 40, 255))
        seven_segment(lights, 54 + index * 8, 29, digit, (255, 120, 60, 255))
    draw.point((78, 29), fill=cream_dark)

    # The thermometer tube: glass edges, red "mercury" filled right to the top, and the bulb
    for y in range(48, 206):
        draw.line([(61, y), (67, y)], fill=(236, 232, 224, 255))
        draw.line([(62, y), (66, y)], fill=red if y > 52 else (236, 232, 224, 255))
        draw.point((62, y), fill=red_lit if y > 52 else (236, 232, 224, 255))
        draw.point((66, y), fill=red_dark if y > 52 else (236, 232, 224, 255))
    draw.ellipse((55, 200, 73, 218), fill=(236, 232, 224, 255))
    draw.ellipse((57, 202, 71, 216), fill=red)
    draw.ellipse((59, 204, 63, 208), fill=red_lit)
    draw.pieslice((57, 202, 71, 216), 0, 90, fill=red_dark)
    # Degree marks down both sides, longer every fifth
    for i, y in enumerate(range(56, 200, 6)):
        long = i % 5 == 0
        draw.line([(58 - (3 if long else 1), y), (59, y)], fill=cream_dark)
        draw.line([(69, y), (70 + (3 if long else 1), y)], fill=cream_dark)

    # Weathering: rust streaks running down, cracks, and a panel blown out
    for _ in range(18):
        x = rng.randint(52, 76)
        y = rng.randint(30, 200)
        if image.getpixel((x, y))[:3] in (cream[:3], cream_shade[:3], cream_lit[:3]):
            draw.line([(x, y), (x, y + rng.randint(4, 14))], fill=(170, 124, 90, 255))
    for x0, y0 in ((52, 120), (74, 160), (55, 184)):
        draw.line([(x0, y0), (x0 + rng.choice((-2, 2)), y0 + 5), (x0 + rng.choice((-1, 1)), y0 + 9)], fill=cream_dark)
    draw.polygon([(70, 92), (78, 88), (79, 104), (72, 102)], fill=(70, 62, 60, 255))
    for y in range(92, 102, 3):
        draw.line([(72, y), (77, y + 1)], fill=(130, 90, 70, 255))

    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_baker.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_baker_lights.png'))


# ---- Primm: the Bison Steve Hotel and its roller coaster -------------------------------------

LETTERS = {
    'B': ['110', '101', '110', '101', '110'], 'I': ['111', '010', '010', '010', '111'],
    'S': ['011', '100', '010', '001', '110'], 'O': ['010', '101', '101', '101', '010'],
    'N': ['101', '111', '111', '111', '101'], 'T': ['111', '010', '010', '010', '010'],
    'E': ['111', '100', '110', '100', '111'], 'V': ['101', '101', '101', '101', '010'],
    'H': ['101', '101', '111', '101', '101'], 'L': ['100', '100', '100', '100', '111'],
    'U': ['101', '101', '101', '101', '111'], 'W': ['101', '101', '111', '111', '101'],
    'A': ['010', '101', '111', '101', '101'], 'R': ['110', '101', '110', '101', '101'],
    'C': ['011', '100', '100', '100', '011'], 'M': ['101', '111', '111', '101', '101'],
    'J': ['001', '001', '001', '101', '010'], 'K': ['101', '110', '100', '110', '101'],
    'P': ['110', '101', '110', '100', '100'], 'Z': ['111', '001', '010', '100', '111'],
    'X': ['101', '101', '010', '101', '101'], 'D': ['110', '101', '101', '101', '110'],
    'Y': ['101', '101', '010', '010', '010'], 'G': ['011', '100', '101', '101', '011'],
    ' ': ['000'] * 5,
}


def letters(draw, x, y, words, color, size=1):
    for letter in words:
        for row, line in enumerate(LETTERS[letter]):
            for col, bit in enumerate(line):
                if bit == '1':
                    draw.rectangle((x + col * size, y + row * size, x + col * size + size - 1, y + row * size + size - 1), fill=color)
        x += 4 * size


def catmull_rom(points, steps=24):
    """A smooth curve through the points."""
    curve = []
    padded = [points[0]] + points + [points[-1]]
    for i in range(1, len(padded) - 2):
        p0, p1, p2, p3 = padded[i - 1], padded[i], padded[i + 1], padded[i + 2]
        for step in range(steps):
            t = step / steps
            t2, t3 = t * t, t * t * t
            curve.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
                                      (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    curve.append(points[-1])
    return curve


def make_primm():
    width, height = 240, 256
    ground = height - 1
    rng = random.Random(345)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)

    tan, tan_lit, tan_shade, tan_dark = (206, 180, 140, 255), (228, 206, 166, 255), (156, 132, 104, 255), (110, 92, 76, 255)
    window, window_lit = (70, 60, 58, 255), (255, 200, 120, 255)
    brown = (130, 84, 56, 255)
    steel, steel_dark = (150, 140, 130, 255), (104, 96, 92, 255)
    rail, rail_dark, rail_lit = (176, 70, 50, 255), (116, 44, 36, 255), (214, 110, 80, 255)

    # The hotel tower, lit on the left with a shaded side
    left, right, top = 120, 192, 56
    draw.rectangle((left, top, right, ground), fill=tan)
    draw.rectangle((left, top, left + 2, ground), fill=tan_lit)
    draw.rectangle((174, top, right, ground), fill=tan_shade)
    for y in range(top + 20, 214, 7):
        for x in range(left + 4, right - 3, 5):
            color = window if x < 174 else (58, 50, 50, 255)
            if rng.random() < 0.08:
                continue                                        # a window knocked out entirely
            draw.rectangle((x, y, x + 2, y + 3), fill=color)
            if rng.random() < 0.3:
                lights.rectangle((x, y, x + 2, y + 3), fill=window_lit)
    # The crown and the sign: BISON STEVE, with a bison's horns on top
    draw.rectangle((left - 4, top - 4, right + 4, top + 12), fill=brown)
    draw.rectangle((left - 2, top - 2, right + 2, top + 10), fill=(90, 56, 40, 255))
    letters(draw, left + 12, top + 2, 'BISON STEVE', (236, 196, 110, 255))
    letters(lights, left + 12, top + 2, 'BISON STEVE', (255, 170, 80, 255))
    draw.ellipse((150, top - 18, 164, top - 6), fill=brown)
    draw.line([(150, top - 14), (144, top - 20), (146, top - 24)], fill=(226, 214, 190, 255), width=2)
    draw.line([(164, top - 14), (170, top - 20), (168, top - 24)], fill=(226, 214, 190, 255), width=2)
    draw.rectangle((154, top - 8, 160, top - 4), fill=brown)
    # A blown-out corner near the top
    draw.polygon([(186, top + 12), (192, top + 12), (192, top + 34), (184, top + 26)], fill=(0, 0, 0, 0))

    # The roller coaster: a tall lift hill, a long drop, a hump in front of the hotel
    course = [(4, 244), (22, 190), (40, 130), (58, 72), (68, 50), (80, 56), (96, 120), (110, 200), (126, 214),
              (146, 176), (160, 150), (178, 158), (200, 196), (214, 168), (226, 188), (232, 240)]
    track = catmull_rom(course, 18)
    # A section of track broken away after the hump, one piece dangling
    broken = [i for i, (x, y) in enumerate(track) if 184 < x < 200 and y > 160]
    # Supports: lattice towers from the track down to the ground
    last = None
    towers = 0
    for i, (x, y) in enumerate(track):
        if i in broken or i % 8:
            continue
        draw.line([(x, y + 2), (x, ground)], fill=steel_dark if x > 110 else steel)
        if last:
            lx, ly = last
            # Cross-bracing on every other bay, rungs further apart
            if towers % 2 == 0:
                draw.line([(lx, ly + 2), (x, min(ground, ly + 30))], fill=steel_dark)
            for yy in range(int(max(ly, y)) + 18, ground, 26):
                draw.line([(lx, yy), (x, yy)], fill=steel_dark)
        last = (x, y)
        towers += 1

    # The track itself: two rails with ties between them
    for i in range(len(track) - 1):
        if i in broken:
            continue
        (x0, y0), (x1, y1) = track[i], track[i + 1]
        draw.line([(x0, y0 + 2), (x1, y1 + 2)], fill=rail_dark, width=2)
        draw.line([(x0, y0), (x1, y1)], fill=rail, width=2)
        draw.line([(x0, y0 - 1), (x1, y1 - 1)], fill=rail_lit)
        if i % 3 == 0:
            draw.line([(x0, y0 - 1), (x0, y0 + 3)], fill=(90, 60, 44, 255))
    if broken:
        bx, by = track[broken[0]]
        draw.line([(bx, by), (bx + 3, by + 18), (bx + 1, by + 26)], fill=rail, width=2)

    # A coaster car stuck at the top of the lift hill
    cx, cy = track[len(track) * 3 // 14]
    draw.rectangle((cx - 6, cy - 7, cx + 4, cy - 1), fill=(200, 60, 44, 255))
    draw.rectangle((cx - 6, cy - 7, cx + 4, cy - 6), fill=(236, 120, 90, 255))
    draw.ellipse((cx - 5, cy - 2, cx - 2, cy + 1), fill=(50, 44, 42, 255))
    draw.ellipse((cx + 1, cy - 2, cx + 4, cy + 1), fill=(50, 44, 42, 255))

    # The casino front at the foot: a western false front and a marquee of bulbs
    draw.rectangle((98, 214, 226, ground), fill=tan_shade)
    draw.rectangle((98, 214, 226, 216), fill=tan_lit)
    for x in range(100, 226, 12):
        draw.rectangle((x, 204, x + 8, 214), fill=tan)
    draw.rectangle((140, 226, 190, 240), fill=(70, 40, 34, 255))
    letters(draw, 146, 230, 'HOTEL', (236, 196, 110, 255))
    letters(lights, 146, 230, 'HOTEL', (255, 150, 70, 255))
    for x in range(140, 191, 3):
        draw.point((x, 225), fill=(230, 210, 150, 255))
        if rng.random() < 0.5:
            lights.point((x, 225), fill=(255, 230, 150, 255))
    for x in range(104, 222, 10):
        if not 138 < x < 192:
            draw.rectangle((x, 230, x + 5, 244), fill=window)
            if rng.random() < 0.4:
                lights.rectangle((x, 230, x + 5, 244), fill=window_lit)

    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_primm.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_primm_lights.png'))


# ---- Necropolis: the old ghoul city, half-buried in sand -------------------------------------

def ruined_tower(width, height, rng, colors):
    """A ruined tower on its own image, so it can be tilted: lit and shaded faces,
    empty windows, a broken top with rebar."""
    lit, mid, shade, window = colors
    tower = Image.new('RGBA', (width + 4, height + 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tower)
    split = int(width * 0.62)
    draw.rectangle((2, 8, 2 + width, 8 + height), fill=mid)
    draw.rectangle((2, 8, 4, 8 + height), fill=lit)
    draw.rectangle((2 + split, 8, 2 + width, 8 + height), fill=shade)
    for y in range(16, height, 7):
        for x in range(5, width - 1, 5):
            if rng.random() < 0.85:
                draw.rectangle((x, y, x + 2, y + 3), fill=window)
    # A jagged, broken top with rebar poking out
    for x in range(2, width + 3):
        bite = rng.choice((0, 1, 2, 4, 6, 9)) if rng.random() < 0.7 else 0
        draw.line([(x, 8), (x, 8 + bite)], fill=(0, 0, 0, 0))
        if rng.random() < 0.12:
            draw.line([(x, 8 + bite), (x + rng.choice((-1, 1)), 3 + bite)], fill=(110, 70, 56, 255))
    return tower


def make_necropolis():
    width, height = 240, 256
    ground = height - 1
    rng = random.Random(95)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)

    concrete = ((190, 176, 158, 255), (150, 138, 126, 255), (108, 98, 94, 255), (54, 48, 50, 255))
    sand, sand_lit, sand_shade = (208, 178, 130, 255), (228, 204, 158, 255), (170, 138, 100, 255)
    steel = (86, 80, 80, 255)
    fire = (255, 150, 60, 255)

    # A ruined tower leaning hard to the left, and two more standing on the right
    lean = ruined_tower(40, 170, rng, concrete).rotate(-12, resample=Image.NEAREST, expand=True)
    image.alpha_composite(lean, (4, 40))
    for left, w, h in ((178, 30, 120), (206, 30, 84)):
        tower = ruined_tower(w, h, rng, concrete)
        image.alpha_composite(tower, (left, ground - h - 30))
    # Fires burning in a few of their windows
    for x, y in ((38, 150), (22, 176), (190, 170), (216, 196), (196, 150)):
        lights.rectangle((x, y, x + 2, y + 3), fill=fire)
        draw.rectangle((x, y, x + 2, y + 3), fill=(120, 70, 40, 255))

    # The Watershed: a great dome, its right side caved in to show the ribs
    cx, cy, rx, ry = 124, 214, 62, 82
    draw.pieslice((cx - rx, cy - ry, cx + rx, cy + ry), 180, 360, fill=concrete[1])
    draw.pieslice((cx - rx, cy - ry, cx + rx, cy + ry), 180, 250, fill=concrete[0])
    draw.pieslice((cx - rx, cy - ry, cx + rx, cy + ry), 300, 360, fill=concrete[2])
    # Panel lines around the dome
    for r in (0.8, 0.6, 0.4):
        draw.arc((cx - rx * r, cy - ry * r, cx + rx * r, cy + ry * r), 180, 360, fill=concrete[2])
    # The hole: a jagged tear, dark inside, with bent ribs crossing it and a green glow deep within
    hole = []
    for i in range(22):
        angle = i / 22 * math.pi * 2
        r = rng.uniform(0.7, 1.0)
        hole.append((152 + math.cos(angle) * 24 * r, 170 + math.sin(angle) * 30 * r))
    draw.polygon(hole, fill=(34, 30, 34, 255))
    draw.polygon([(152 + (x - 152) * 0.7, 170 + (y - 170) * 0.7) for x, y in hole], fill=(26, 24, 28, 255))
    lights.polygon([(152 + (x - 152) * 0.55, 176 + (y - 170) * 0.5) for x, y in hole], fill=(90, 220, 110, 90))
    # Ribs run from the top of the dome down its curve, some snapped off inside the hole
    for offset, snapped in ((-14, False), (0, True), (14, False)):
        points = []
        for step in range(13):
            t = step / 12
            y = 138 + t * 66
            x = 152 + offset * (0.6 + 0.4 * math.sin(t * math.pi))
            if snapped and 0.35 < t < 0.7:
                continue
            points.append((x, y))
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            if abs(y1 - y0) < 8:
                draw.line([(x0, y0), (x1, y1)], fill=steel, width=2)
    draw.line([(130, 172), (174, 168)], fill=steel, width=2)
    # Shards of panel hanging at the edge
    for x, y in ((130, 156), (170, 190), (148, 142)):
        draw.polygon([(x, y), (x + 5, y + 2), (x + 2, y + 8)], fill=concrete[2])

    # Dunes drifting over everything, shaded by their slopes, thinning out toward the edges
    for crest_x, crest_y, spread in ((124, 206, 116), (30, 194, 70), (176, 204, 64), (100, 222, 110)):
        tops = {}
        for x in range(width):
            d = abs(x - crest_x) / spread
            if d < 1:
                tops[x] = crest_y + (ground - crest_y) * d ** 1.4
        for x, top in tops.items():
            rising = tops.get(x + 2, ground) < top          # the dune climbs to the right: facing the light
            for y in range(int(top), ground + 1):
                depth = y - top
                color = sand_lit if rising and depth < 4 else sand if rising or depth > 10 else sand_shade
                draw.point((x, y), fill=color)

    # Ripples in the sand
    for _ in range(40):
        x, y = rng.randint(0, width - 8), rng.randint(214, ground - 2)
        if image.getpixel((x, y))[3]:
            draw.line([(x, y), (x + rng.randint(3, 7), y)], fill=sand_shade)

    # A highway sign knocked askew, half-buried
    draw.line([(58, 236), (54, 204)], fill=steel, width=2)
    draw.polygon([(36, 196), (70, 190), (72, 204), (38, 210)], fill=(52, 104, 70, 255))
    draw.line([(40, 198), (68, 193)], fill=(210, 220, 210, 255))
    draw.line([(40, 203), (62, 199)], fill=(210, 220, 210, 255))

    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_necropolis.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_necropolis_lights.png'))


# ---- Shady Sands: the capital of the NCR ------------------------------------------------------

def ncr_flag(draw, x, y, wave=0):
    """A small NCR flag on a pole: a tan field, a brown two-headed bear, a red band."""
    draw.line([(x, y), (x, y + 30)], fill=(90, 84, 80, 255))
    field = [(x + 1, y + 1), (x + 15, y + 1 + wave), (x + 15, y + 10 + wave), (x + 1, y + 10)]
    draw.polygon(field, fill=(226, 206, 160, 255))
    draw.line([(x + 1, y + 9), (x + 15, y + 9 + wave)], fill=(176, 50, 44, 255), width=2)
    draw.rectangle((x + 5, y + 4, x + 10, y + 7), fill=(110, 70, 44, 255))       # the bear's body
    draw.point((x + 4, y + 3), fill=(110, 70, 44, 255))                          # two heads
    draw.point((x + 11, y + 3), fill=(110, 70, 44, 255))


def make_shady_sands():
    width, height = 240, 256
    ground = height - 1
    rng = random.Random(2281)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)

    adobe, adobe_lit, adobe_shade = (214, 176, 128, 255), (234, 204, 158, 255), (164, 128, 96, 255)
    stucco, stucco_shade = (226, 214, 190, 255), (176, 164, 146, 255)
    terracotta = (178, 92, 60, 255)
    window, window_lit = (70, 56, 50, 255), (255, 200, 120, 255)
    wood = (120, 84, 56, 255)

    def block(left, top, right, bottom, lit, shade, windows=True, flat=True):
        split = left + int((right - left) * 0.65)
        draw.rectangle((left, top, right, bottom), fill=lit)
        draw.rectangle((split, top, right, bottom), fill=shade)
        draw.rectangle((left, top, right, top + 1), fill=adobe_lit if flat else terracotta)
        if windows:
            for y in range(top + 5, bottom - 4, 7):
                for x in range(left + 3, right - 3, 6):
                    if rng.random() < 0.75:
                        draw.rectangle((x, y, x + 2, y + 3), fill=window)
                        if rng.random() < 0.5:
                            lights.rectangle((x, y, x + 2, y + 3), fill=window_lit)

    # A windmill from the old farming days, and a water tower
    draw.line([(26, 200), (22, 124)], fill=wood, width=2)
    draw.line([(18, 200), (24, 130)], fill=wood)
    draw.line([(34, 200), (24, 130)], fill=wood)
    for angle in range(0, 360, 45):
        a = math.radians(angle + 10)
        draw.line([(23, 122), (23 + math.cos(a) * 12, 122 + math.sin(a) * 12)], fill=(200, 196, 184, 255), width=2)
    draw.ellipse((20, 119, 26, 125), fill=wood)
    for x in (196, 212):
        draw.line([(x, 200), (x + (4 if x == 196 else -4), 150)], fill=wood, width=2)
    draw.rectangle((190, 128, 218, 150), fill=(150, 140, 128, 255))
    draw.rectangle((208, 128, 218, 150), fill=(112, 104, 98, 255))
    draw.polygon([(188, 128), (204, 118), (220, 128)], fill=(112, 104, 98, 255))

    # The city inside the walls: taller government blocks at the back, houses in front
    block(36, 150, 70, 206, stucco, stucco_shade)
    block(154, 140, 188, 206, stucco, stucco_shade)
    block(176, 164, 214, 206, adobe, adobe_shade)
    block(20, 172, 48, 206, adobe, adobe_shade)

    # The Capitol: columns, a pediment, and a dome with a flag
    draw.rectangle((78, 150, 150, 206), fill=stucco)
    draw.rectangle((128, 150, 150, 206), fill=stucco_shade)
    draw.polygon([(74, 150), (114, 132), (154, 150)], fill=stucco)
    draw.polygon([(114, 132), (154, 150), (114, 150)], fill=stucco_shade)
    for x in range(82, 148, 8):
        draw.rectangle((x, 156, x + 3, 200), fill=(236, 228, 210, 255))
        draw.rectangle((x + 3, 156, x + 4, 200), fill=stucco_shade)
    for x in range(86, 146, 8):
        lights.rectangle((x, 170, x + 2, 196), fill=(255, 200, 120, 160))
    draw.rectangle((96, 118, 132, 132), fill=stucco)
    draw.pieslice((94, 92, 134, 140), 180, 360, fill=(196, 160, 90, 255))
    draw.pieslice((94, 92, 134, 140), 270, 360, fill=(150, 118, 70, 255))
    draw.arc((100, 98, 128, 134), 200, 250, fill=(236, 206, 140, 255))
    ncr_flag(draw, 114, 70, 1)

    # Adobe houses packed in front, with flat roofs and a few awnings
    x = 36
    while x < 204:
        w = rng.randint(14, 24)
        top = rng.randint(186, 196)
        block(x, top, x + w, 214, adobe, adobe_shade)
        if rng.random() < 0.4:
            draw.polygon([(x + 2, top + 8), (x + w - 2, top + 8), (x + w, top + 12), (x, top + 12)], fill=terracotta)
        x += w + rng.randint(0, 3)

    # The wall: thick adobe with crenellations, a gate, and watchtowers
    wall_left, wall_right = 30, 212
    draw.rectangle((wall_left, 210, wall_right, ground), fill=adobe)
    draw.rectangle((wall_left, 210, wall_right, 212), fill=adobe_lit)
    draw.rectangle((wall_left, 236, wall_right, ground), fill=adobe_shade)
    for x in range(wall_left, wall_right, 8):
        draw.rectangle((x, 204, x + 4, 210), fill=adobe)
    # Fields outside the walls: rows of crops on tilled ground
    for left, right in ((0, 30), (212, width)):
        for y in range(238, ground + 1, 4):
            for x in range(left, right):
                draw.point((x, y), fill=(150, 116, 84, 255))
                if (x + y // 4) % 3 == 0:
                    draw.point((x, y - 1), fill=(110, 140, 72, 255))
                    draw.point((x, y - 2), fill=(140, 170, 90, 255))
    # The gate: an arch with wooden doors and torches either side
    draw.rectangle((100, 214, 140, ground), fill=adobe_shade)
    draw.pieslice((102, 214, 138, 250), 180, 360, fill=(60, 44, 36, 255))
    draw.rectangle((102, 232, 138, ground), fill=(60, 44, 36, 255))
    draw.rectangle((104, 232, 118, ground), fill=wood)
    draw.rectangle((122, 232, 136, ground), fill=wood)
    for tx in (96, 144):
        draw.rectangle((tx - 1, 222, tx + 1, 230), fill=(90, 70, 50, 255))
        draw.rectangle((tx - 1, 219, tx + 1, 221), fill=(240, 160, 70, 255))
        lights.ellipse((tx - 5, 214, tx + 5, 226), fill=(255, 150, 60, 200))
    # Watchtowers with little roofs and flags
    for left in (wall_left - 8, wall_right - 10):
        draw.rectangle((left, 176, left + 18, ground), fill=adobe)
        draw.rectangle((left + 12, 176, left + 18, ground), fill=adobe_shade)
        draw.polygon([(left - 3, 176), (left + 9, 166), (left + 21, 176)], fill=terracotta)
        draw.rectangle((left + 5, 182, left + 12, 188), fill=window)
        lights.rectangle((left + 5, 182, left + 12, 188), fill=window_lit)
        ncr_flag(draw, left + 9, 138)
    # Lanterns along the wall
    for x in range(wall_left + 20, wall_right - 10, 30):
        if not 96 < x < 146:
            draw.point((x, 218), fill=(230, 180, 100, 255))
            lights.ellipse((x - 2, 216, x + 2, 220), fill=(255, 190, 100, 200))

    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_shady_sands.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_shady_sands_lights.png'))


# ---- The Hub: the old trading town ---------------------------------------------------------------

def make_hub():
    width, height = 240, 256
    ground = height - 1
    rng = random.Random(170)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)

    wood, wood_lit, wood_dark = (140, 100, 64, 255), (176, 132, 88, 255), (96, 66, 44, 255)
    metal, metal_lit, metal_dark = (150, 146, 140, 255), (186, 182, 174, 255), (104, 100, 98, 255)
    rust = (160, 96, 64, 255)
    window, window_lit = (60, 50, 46, 255), (255, 200, 120, 255)

    # A radio mast at the back, with a red light
    for y in range(58, 200):
        spread = (y - 58) // 20 + 1
        draw.point((214 - spread, y), fill=metal_dark)
        draw.point((214 + spread, y), fill=metal_dark)
        if y % 10 == 0:
            draw.line([(214 - spread, y), (214 + spread, y)], fill=metal_dark)
    lights.ellipse((211, 54, 217, 60), fill=(255, 70, 60, 255))

    # The Water Merchants' tower: a big wooden tank on stilts, WATER painted on it
    for x0, x1 in ((34, 30), (84, 88), (50, 48), (68, 70)):
        draw.line([(x0, 130), (x1, 206)], fill=wood_dark, width=3)
    for y in (150, 176):
        draw.line([(34, y), (86, y)], fill=wood_dark)
    draw.line([(34, 150), (86, 176)], fill=wood_dark)
    draw.line([(86, 150), (34, 176)], fill=wood_dark)
    draw.rectangle((26, 92, 94, 132), fill=wood)
    for x in range(28, 94, 5):
        draw.line([(x, 92), (x, 132)], fill=wood_dark)
    draw.rectangle((26, 92, 30, 132), fill=wood_lit)
    draw.rectangle((78, 92, 94, 132), fill=(112, 80, 54, 255))
    for y in (98, 124):
        draw.line([(24, y), (96, y)], fill=metal_dark, width=2)
    draw.polygon([(22, 92), (60, 70), (98, 92)], fill=metal)
    draw.polygon([(60, 70), (98, 92), (60, 92)], fill=metal_dark)
    draw.rectangle((38, 106, 78, 116), fill=(220, 206, 170, 255))
    letters(draw, 40, 109, 'WATER', (60, 100, 160, 255))
    # A pipe running down, and a spigot
    draw.line([(90, 132), (90, 204)], fill=metal_dark, width=2)

    # Shacks of wood and corrugated metal, and the two-story saloon
    x = 96
    for w, top in ((22, 170), (18, 178), (16, 166)):
        draw.rectangle((x, top, x + w, 214), fill=metal if w != 18 else wood)
        for xx in range(x + 1, x + w, 3):
            draw.line([(xx, top), (xx, 214)], fill=metal_dark if w != 18 else wood_dark)
        draw.rectangle((x, top - 2, x + w + 2, top), fill=rust)
        draw.rectangle((x + 4, top + 8, x + 9, top + 14), fill=window)
        if rng.random() < 0.8:
            lights.rectangle((x + 4, top + 8, x + 9, top + 14), fill=window_lit)
        x += w + 1

    saloon_l, saloon_r, saloon_t = 154, 204, 142
    draw.rectangle((saloon_l, saloon_t, saloon_r, 214), fill=wood)
    draw.rectangle((saloon_l, saloon_t, saloon_l + 2, 214), fill=wood_lit)
    draw.rectangle((188, saloon_t, saloon_r, 214), fill=wood_dark)
    draw.rectangle((saloon_l - 4, 176, saloon_r + 4, 179), fill=wood_dark)            # balcony
    for xx in range(saloon_l - 3, saloon_r + 4, 4):
        draw.line([(xx, 170), (xx, 176)], fill=wood_dark)
    draw.line([(saloon_l - 4, 170), (saloon_r + 4, 170)], fill=wood_dark)
    for row in (150, 184):
        for xx in range(saloon_l + 5, saloon_r - 6, 10):
            draw.rectangle((xx, row, xx + 5, row + 10), fill=window)
            if rng.random() < 0.7:
                lights.rectangle((xx, row, xx + 5, row + 10), fill=window_lit)
    draw.rectangle((174, 200, 184, 214), fill=(60, 44, 36, 255))
    # A neon falcon on the roof
    falcon = [(166, 130), (172, 126), (178, 130), (184, 124), (192, 122), (186, 128), (180, 134), (172, 134)]
    draw.line([(176, 136), (176, 142)], fill=metal_dark)
    draw.line(falcon + [falcon[0]], fill=(120, 130, 150, 255))
    lights.line(falcon + [falcon[0]], fill=(120, 210, 255, 255), width=2)

    # The market: striped canvas tents with lanterns strung above them
    for left, stripe in ((16, (176, 60, 50, 255)), (50, (60, 96, 150, 255)), (86, (176, 60, 50, 255)),
                         (132, (200, 150, 60, 255)), (172, (60, 96, 150, 255))):
        w = 34
        peak = 192 + rng.randint(-2, 2)
        canvas = (228, 218, 196, 255)
        draw.polygon([(left, 212), (left + w // 2, peak), (left + w, 212)], fill=canvas)
        for i in range(0, w, 6):
            draw.polygon([(left + i, 212), (left + w // 2, peak), (left + min(i + 3, w), 212)], fill=stripe)
        draw.rectangle((left + 2, 212, left + w - 2, 228), fill=(80, 64, 52, 255))
        draw.rectangle((left + 4, 220, left + w - 4, 228), fill=(150, 116, 80, 255))  # the stall's counter
        for c in range(left + 6, left + w - 6, 7):
            draw.rectangle((c, 216, c + 4, 220), fill=rng.choice(((196, 160, 90, 255), (120, 140, 90, 255), (180, 90, 60, 255))))
    # String lights sagging from pole to pole
    poles = [14, 66, 118, 170, 222]
    for p in poles:
        draw.line([(p, 180), (p, 228)], fill=wood_dark)
    for a, b in zip(poles, poles[1:]):
        for step in range(0, b - a + 1):
            t = step / (b - a)
            y = 182 + math.sin(t * math.pi) * 8
            draw.point((a + step, y), fill=(60, 50, 44, 255))
            if step % 6 == 3:
                draw.point((a + step, y + 1), fill=(230, 200, 130, 255))
                lights.ellipse((a + step - 1.5, y - 0.5, a + step + 1.5, y + 2.5), fill=(255, 210, 120, 255))

    # The palisade out front, with a gate arch: THE HUB
    ground_patch(draw, rng, 120, 118, 242, ground, ((170, 140, 104, 255), (150, 122, 92, 255), (190, 160, 120, 255)))
    for x in range(12, 226, 5):
        if 104 <= x <= 136:
            continue
        top = 228 + rng.randint(-2, 2)
        draw.polygon([(x, ground), (x, top + 3), (x + 2, top), (x + 4, top + 3), (x + 4, ground)], fill=wood)
        draw.line([(x + 4, top + 3), (x + 4, ground)], fill=wood_dark)
    draw.line([(12, 240), (230, 240)], fill=wood_dark, width=2)
    for x in (10, 228):
        draw.rectangle((x, 222, x + 3, ground), fill=wood_dark)            # corner posts
    for x in (104, 136):
        draw.rectangle((x - 2, 200, x + 2, ground), fill=wood_dark)
    draw.rectangle((100, 198, 140, 208), fill=wood)
    draw.rectangle((100, 198, 140, 199), fill=wood_lit)
    letters(draw, 107, 201, 'THE HUB', (236, 220, 180, 255))
    lights.rectangle((100, 198, 140, 208), fill=(255, 190, 110, 60))

    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_hub.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_hub_lights.png'))


# ---- Sloan: the quarry town ----------------------------------------------------------------------

def make_sloan():
    width, height = 240, 256
    ground = height - 1
    rng = random.Random(385)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)

    # The quarry's freshly cut rock: paler and pinker than the weathered mountainside
    rock, rock_lit, rock_shade, rock_dark = (196, 150, 116, 255), (220, 180, 140, 255), (160, 118, 94, 255), (118, 82, 68, 255)
    red, red_lit, red_shade, red_dark = (190, 120, 84, 255), (222, 156, 108, 255), (148, 90, 70, 255), (112, 66, 56, 255)
    rust, rust_dark = (150, 90, 60, 255), (100, 60, 44, 255)
    steel, steel_dark = (130, 124, 118, 255), (90, 86, 84, 255)
    yellow, yellow_dark = (214, 170, 60, 255), (150, 112, 40, 255)
    window, window_lit = (60, 50, 46, 255), (255, 200, 120, 255)

    # The quarry: a mountain rising out of the desert floor and sloping back down on
    # both sides, with terraced benches cut into its face. Nothing here has hard edges,
    # so it sits in the scenery rather than on top of it.
    base = 252
    rough = [rng.uniform(-1, 1) for _ in range(40)]

    def mountain_top(x):
        t = x / width
        # A broad hump peaking right of center, easing into the ground at both edges
        # Peaking right of center, with a long, gentle slope on the left
        shape = math.sin(math.pi * t ** 1.36) ** 1.4 * (0.92 + 0.08 * math.sin(t * 9))
        bump = rough[int(t * 39)] * 3
        return base - shape * 176 + bump

    tops = [mountain_top(x) for x in range(width)]

    def cut_bounds(y):
        # The quarry pit: narrow near the top, widening as it goes down
        t = (y - 132) / (base - 132)
        return 162 - t * 58, 194 + t * 28

    bench_height = 13
    for x in range(width):
        top = int(tops[x])
        slope = tops[min(x + 3, width - 1)] - tops[max(x - 3, 0)]
        for y in range(top, base + 1):
            left, right = cut_bounds(y)
            inside_cut = y > 132 and y > top + 10 and left <= x <= right
            if inside_cut:
                row = (y - 132) % bench_height
                step_in = (y - 132) // bench_height
                color = rock_lit if row < 2 else rock_dark if row == bench_height - 1 else rock if step_in % 2 else rock_shade
                if row > 3 and (x * 7 + step_in * 13) % 23 == 0:
                    color = rock_dark                                    # drill marks down the bench face
            else:
                # The untouched mountainside matches the red rock of the Mojave around it
                color = red_lit if slope > 1.5 and y < top + 3 else red if slope > 0 else red_shade
                if y > top + 3 and (x * 3 + y * 5) % 37 == 0:
                    color = red_dark
            # Fade the mountain into the desert floor at its foot
            if y > base - 8 and (x + y) % (base - y + 1) == 0:
                continue
            draw.point((x, y), fill=color)

    # Tailings spilling out of the pit and down the slope
    for cx, cy, spread in ((196, 236, 34), (122, 240, 28)):
        for y in range(cy - 14, base + 1):
            half = (y - (cy - 14)) * spread / 18
            for x in range(int(cx - half), int(cx + half)):
                if 0 <= x < width and rng.random() < 0.9:
                    draw.point((x, y), fill=(176, 166, 150, 255) if x < cx else (140, 130, 118, 255))

    # A deathclaw on the top bench, looking down at the road
    dx = 132
    dy = int(tops[dx]) + 2                       # standing on the ridge, above the pit
    body = [(dx - 6, dy), (dx - 2, dy - 12), (dx + 4, dy - 16), (dx + 8, dy - 14), (dx + 10, dy - 8), (dx + 6, dy - 2), (dx + 4, dy)]
    draw.polygon(body, fill=(52, 44, 44, 255))
    draw.line([(dx + 4, dy - 16), (dx + 2, dy - 22)], fill=(52, 44, 44, 255), width=2)     # horns
    draw.line([(dx + 8, dy - 14), (dx + 11, dy - 20)], fill=(52, 44, 44, 255), width=2)
    draw.line([(dx + 8, dy - 10), (dx + 14, dy - 6), (dx + 16, dy - 2)], fill=(52, 44, 44, 255), width=2)  # arm and claws
    draw.line([(dx - 2, dy - 8), (dx - 10, dy - 2)], fill=(52, 44, 44, 255), width=2)
    draw.line([(dx - 6, dy), (dx - 14, dy - 4)], fill=(52, 44, 44, 255))                   # tail
    draw.point((dx + 7, dy - 13), fill=(200, 170, 60, 255))
    lights.ellipse((dx + 5, dy - 15, dx + 9, dy - 11), fill=(255, 210, 80, 255))

    # The rock crusher: a rusted frame with a hopper, and a conveyor running down to the gravel
    for x in (34, 60):
        draw.line([(x, 150), (x, 232)], fill=rust_dark, width=3)
    for y in range(160, 232, 14):
        draw.line([(34, y), (60, y + 10)], fill=rust_dark)
        draw.line([(60, y), (34, y + 10)], fill=rust_dark)
    draw.polygon([(26, 128), (68, 128), (58, 150), (36, 150)], fill=rust)
    draw.polygon([(50, 128), (68, 128), (58, 150), (50, 150)], fill=rust_dark)
    draw.rectangle((30, 150, 64, 166), fill=steel)
    draw.rectangle((54, 150, 64, 166), fill=steel_dark)
    draw.line([(62, 158), (128, 206)], fill=steel_dark, width=4)
    draw.line([(62, 156), (128, 204)], fill=steel, width=1)
    for t in range(0, 11):
        x = 62 + t * 6.6
        y = 160 + t * 4.8
        draw.line([(x, y), (x, 232)], fill=steel_dark) if t % 3 == 1 else None

    # Gravel piles, lit on the left
    for cx, top, spread in ((118, 196, 26), (146, 208, 20)):
        for y in range(top, 236):
            half = (y - top) * spread / (236 - top)
            draw.line([(cx - half, y), (cx + half, y)], fill=(176, 166, 150, 255))
            draw.line([(cx - half, y), (cx - half * 0.4, y)], fill=(204, 196, 182, 255))
            draw.line([(cx + half * 0.3, y), (cx + half, y)], fill=(134, 126, 116, 255))

    # The workers' trailers
    for left, w in ((150, 34), (186, 26)):
        draw.rectangle((left, 214, left + w, 238), fill=(186, 180, 166, 255))
        draw.rectangle((left + w - 6, 214, left + w, 238), fill=(140, 134, 124, 255))
        draw.rectangle((left, 212, left + w + 2, 214), fill=rust)
        for x in range(left + 4, left + w - 8, 9):
            draw.rectangle((x, 220, x + 5, 226), fill=window)
            if rng.random() < 0.5:
                lights.rectangle((x, 220, x + 5, 226), fill=window_lit)
        draw.rectangle((left + 2, 238, left + 6, 242), fill=steel_dark)
        draw.rectangle((left + w - 6, 238, left + w - 2, 242), fill=steel_dark)

    # An abandoned haul truck, rusting in the yard
    tx = 200
    draw.polygon([(tx, 216), (tx + 34, 212), (tx + 38, 232), (tx + 2, 232)], fill=yellow)
    draw.polygon([(tx + 24, 212), (tx + 34, 212), (tx + 38, 232), (tx + 26, 232)], fill=yellow_dark)
    draw.rectangle((tx - 12, 220, tx + 2, 234), fill=yellow)
    draw.rectangle((tx - 10, 222, tx - 3, 228), fill=(70, 80, 90, 255))
    for x0, y0 in ((tx + 8, 214), (tx + 20, 222), (tx - 8, 230)):
        draw.line([(x0, y0), (x0 + 3, y0 + 4)], fill=rust)
    for wx in (tx - 6, tx + 10, tx + 28):
        draw.ellipse((wx - 6, 230, wx + 6, 242), fill=(40, 36, 38, 255))
        draw.ellipse((wx - 2, 234, wx + 2, 238), fill=steel_dark)

    # The town sign
    draw.line([(96, 236), (96, 214)], fill=steel_dark, width=2)
    draw.line([(116, 236), (116, 214)], fill=steel_dark, width=2)
    draw.rectangle((92, 206, 120, 216), fill=(214, 204, 176, 255))
    draw.rectangle((92, 206, 120, 207), fill=rust)
    letters(draw, 96, 209, 'SLOAN', (70, 60, 56, 255))

    # Patches of packed gravel under the yard, fading out at their edges
    for cx, w in ((60, 50), (180, 70)):
        for y in range(246, height):
            for x in range(cx - w, cx + w):
                edge = abs(x - cx) / w
                if 0 <= x < width and rng.random() > edge ** 0.6:
                    draw.point((x, y), fill=rng.choice(((170, 156, 136, 255), (150, 138, 122, 255), (190, 178, 158, 255))))

    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_sloan.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_sloan_lights.png'))


BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)


def feather(images, from_y, edge=26):
    """Thins out pixels toward the left and right edges below from_y, in a dither
    pattern, so whatever reaches the edge of the picture fades into the desert
    instead of ending in a straight line."""
    width, height = images[0].size
    pixels = [image.load() for image in images]
    for y in range(from_y, height):
        # Lower rows fade over a wider band, so the fade follows the ground
        band = edge * (0.6 + 0.4 * (y - from_y) / max(height - from_y, 1))
        for x in range(width):
            distance = min(x, width - 1 - x)
            if distance < band and BAYER[(y % 4) * 4 + x % 4] >= distance / band * 16:
                for px in pixels:
                    px[x, y] = (0, 0, 0, 0)


def ground_patch(draw, rng, cx, half, top, bottom, colors):
    """A patch of dirt or gravel on the desert floor, thinning out at its ends."""
    for y in range(top, bottom + 1):
        for x in range(int(cx - half), int(cx + half)):
            if rng.random() > (abs(x - cx) / half) ** 0.7:
                draw.point((x, y), fill=rng.choice(colors))


def outline(image, box):
    px = image.load()
    x0, y0, x1, y1 = box
    marks = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if x0 <= nx < x1 and y0 <= ny < y1 and px[nx, ny][3] and px[nx, ny] != OUTLINE:
                    marks.append((x, y))
                    break
    for x, y in marks:
        px[x, y] = OUTLINE


# ---- Goodsprings: a handful of houses in the hills ------------------------------------------------

def make_goodsprings():
    width, height = 240, 256
    ground = height - 1
    rng = random.Random(362)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)

    hill, hill_lit, hill_shade, hill_dark = (184, 142, 100, 255), (210, 172, 124, 255), (146, 110, 82, 255), (112, 84, 66, 255)
    wood, wood_lit, wood_dark = (140, 100, 64, 255), (176, 132, 88, 255), (96, 66, 44, 255)
    window, window_lit = (60, 50, 46, 255), (255, 200, 120, 255)
    base = 250

    # The hill behind town, rising gently and easing back into the desert
    tops = []
    for x in range(width):
        t = x / width
        tops.append(base - math.sin(math.pi * t ** 1.15) ** 1.5 * 104 + math.sin(x * 0.21) * 1.5)
    for x in range(width):
        slope = tops[min(x + 3, width - 1)] - tops[max(x - 3, 0)]
        for y in range(int(tops[x]), base + 1):
            color = hill_lit if slope > 1 and y < tops[x] + 3 else hill if slope > -0.5 else hill_shade
            draw.point((x, y), fill=color)
    for _ in range(90):
        x = rng.randint(4, width - 5)
        if tops[x] > base - 6:
            continue
        y = rng.randint(int(tops[x]) + 3, base)
        draw.point((x, y), fill=rng.choice(((120, 120, 70, 255), (96, 96, 60, 255), hill_dark)))
    # A path winding up to the water tower
    for i in range(40):
        t = i / 39
        x = 110 + t * 30 + math.sin(t * 6) * 6
        y = base - t * (base - tops[140] - 4)
        draw.point((x, y), fill=hill_lit)
        draw.point((x + 1, y), fill=hill_lit)

    # The water tower on the hill
    tx, ty = 140, int(tops[140])
    for x0, x1 in ((tx - 10, tx - 12), (tx + 10, tx + 12)):
        draw.line([(x0, ty - 26), (x1, ty + 2)], fill=wood_dark, width=2)
    draw.line([(tx - 11, ty - 12), (tx + 11, ty - 12)], fill=wood_dark)
    draw.line([(tx - 11, ty - 22), (tx + 11, ty - 2)], fill=wood_dark)
    draw.rectangle((tx - 14, ty - 46, tx + 14, ty - 26), fill=wood)
    draw.rectangle((tx + 6, ty - 46, tx + 14, ty - 26), fill=(112, 80, 54, 255))
    for y in (ty - 40, ty - 31):
        draw.line([(tx - 15, y), (tx + 15, y)], fill=(90, 86, 84, 255))
    draw.polygon([(tx - 16, ty - 46), (tx, ty - 56), (tx + 16, ty - 46)], fill=wood_dark)

    # The cemetery on the slope: a few crosses and a mound
    for i, cx in enumerate((168, 178, 188, 198)):
        cy = int(tops[cx]) + 4 + i % 2 * 3
        draw.line([(cx, cy - 7), (cx, cy)], fill=(214, 204, 180, 255))
        draw.line([(cx - 2, cy - 5), (cx + 2, cy - 5)], fill=(214, 204, 180, 255))
    draw.ellipse((180, int(tops[186]) + 6, 194, int(tops[186]) + 11), fill=hill_shade)

    # The Prospector Saloon: a false front with its sign, a porch, and lit windows
    sl, sr, st = 56, 110, 200
    draw.rectangle((sl, st, sr, base + 2), fill=wood)
    draw.rectangle((sl, st, sl + 2, base + 2), fill=wood_lit)
    draw.rectangle((sr - 12, st, sr, base + 2), fill=wood_dark)
    draw.rectangle((sl - 2, st - 10, sr - 10, st), fill=wood_lit)
    draw.rectangle((sl + 4, st - 7, sr - 16, st - 2), fill=(214, 196, 150, 255))
    letters(draw, sl + 8, st - 7, 'SALOON', (110, 50, 40, 255))
    draw.rectangle((sl - 4, 222, sr + 4, 224), fill=wood_dark)                       # porch roof
    for x in range(sl - 3, sr + 4, 9):
        draw.line([(x, 224), (x, base + 2)], fill=wood_dark)
    for x in (sl + 8, sl + 20, sl + 36):
        draw.rectangle((x, 206, x + 6, 216), fill=window)
        lights.rectangle((x, 206, x + 6, 216), fill=window_lit)
    draw.rectangle((sl + 24, 232, sl + 32, base + 2), fill=(60, 44, 36, 255))
    lights.ellipse((sl + 12, 226, sl + 16, 230), fill=(255, 190, 100, 255))            # porch lantern

    # The general store, and a couple of small houses
    gl, gr = 122, 162
    draw.rectangle((gl, 214, gr, base + 2), fill=(170, 160, 140, 255))
    draw.rectangle((gr - 10, 214, gr, base + 2), fill=(130, 122, 108, 255))
    draw.polygon([(gl - 2, 214), (gr + 2, 210), (gr + 2, 213), (gl - 2, 217)], fill=(120, 90, 70, 255))
    draw.rectangle((gl + 4, 218, gl + 26, 224), fill=(214, 196, 150, 255))
    letters(draw, gl + 6, 219, 'STORE', (70, 60, 56, 255))
    draw.rectangle((gl + 6, 230, gl + 14, 240), fill=window)
    lights.rectangle((gl + 6, 230, gl + 14, 240), fill=window_lit)
    for hx, hw, hy in ((18, 26, 226), (176, 24, 230)):
        draw.rectangle((hx, hy, hx + hw, base + 2), fill=wood)
        draw.rectangle((hx + hw - 7, hy, hx + hw, base + 2), fill=wood_dark)
        draw.polygon([(hx - 2, hy), (hx + hw // 2, hy - 8), (hx + hw + 2, hy)], fill=(120, 84, 60, 255))
        draw.rectangle((hx + 5, hy + 6, hx + 10, hy + 12), fill=window)
        if rng.random() < 0.7:
            lights.rectangle((hx + 5, hy + 6, hx + 10, hy + 12), fill=window_lit)

    # A dead tree, and dirt tracks through town
    draw.line([(214, base), (212, 212)], fill=wood_dark, width=2)
    draw.line([(213, 224), (206, 214)], fill=wood_dark)
    draw.line([(212, 218), (218, 208)], fill=wood_dark)
    ground_patch(draw, rng, 110, 104, base - 2, ground, ((190, 156, 116, 255), (170, 138, 104, 255)))

    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_goodsprings.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_goodsprings_lights.png'))


# ---- Novac: Dinky the Dinosaur and the motel ------------------------------------------------------

def shade_shape(image, mask, colors, rng, light=3, dark=6, speckle=None):
    """Fills a shape with a lit left edge, a shaded right side, and a few specks."""
    lit, mid, shade, deep = colors
    px, mk = image.load(), mask.load()
    width, height = mask.size
    for y in range(height):
        for x in range(width):
            if not mk[x, y]:
                continue
            color = mid
            if x + dark >= width or not mk[x + dark, y]:
                color = shade
            if x + 2 >= width or not mk[x + 2, y]:
                color = deep
            if x - light < 0 or not mk[x - light, y] or y - 2 < 0 or not mk[x, y - 2]:
                color = lit
            if speckle and rng.random() < speckle[1]:
                color = speckle[0]
            px[x, y] = color


def make_novac():
    width, height = 240, 256
    base = 250
    rng = random.Random(322)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)

    wall, wall_lit, wall_shade = (206, 186, 150, 255), (226, 208, 172, 255), (164, 146, 118, 255)
    roof, roof_dark = (132, 72, 52, 255), (98, 52, 40, 255)
    door = (70, 108, 104, 255)
    window, window_lit = (60, 50, 46, 255), (255, 206, 130, 255)

    # The water tower behind the motel
    tx = 44
    for x0, x1 in ((tx - 9, tx - 12), (tx + 9, tx + 12)):
        draw.line([(x0, 150), (x1, 204)], fill=(90, 86, 84, 255), width=2)
    draw.line([(tx - 10, 176), (tx + 10, 176)], fill=(90, 86, 84, 255))
    draw.ellipse((tx - 16, 122, tx + 16, 136), fill=(150, 156, 150, 255))
    draw.rectangle((tx - 16, 128, tx + 16, 152), fill=(150, 156, 150, 255))
    draw.rectangle((tx + 6, 128, tx + 16, 152), fill=(116, 120, 116, 255))
    draw.rectangle((tx - 16, 128, tx - 13, 152), fill=(184, 190, 184, 255))
    draw.ellipse((tx - 16, 146, tx + 16, 158), fill=(116, 120, 116, 255))
    draw.polygon([(tx - 17, 128), (tx, 116), (tx + 17, 128)], fill=(126, 130, 126, 255))

    # The motel: two floors of rooms with a walkway, left and right of Dinky
    for left, right, top in ((6, 118, 196), (178, 236, 206)):
        draw.polygon([(left - 3, top), (right + 3, top), (right, top - 7), (left, top - 7)], fill=roof)
        draw.rectangle((left, top, right, base), fill=wall)
        draw.rectangle((left, top, left + 1, base), fill=wall_lit)
        draw.rectangle((left - 2, top + 22, right + 2, top + 24), fill=roof_dark)
        draw.line([(left - 2, top + 21), (right + 2, top + 21)], fill=(110, 104, 98, 255))
        for x in range(left + 6, right - 6, 14):
            for floor in (0, 1):
                y = top + 6 + floor * 24
                draw.rectangle((x, y, x + 4, y + 12), fill=door)
                draw.rectangle((x + 6, y + 3, x + 10, y + 8), fill=window)
                if rng.random() < 0.45:
                    lights.rectangle((x + 6, y + 3, x + 10, y + 8), fill=window_lit)
        draw.rectangle((right - 8, top, right, base), fill=wall_shade)

    # Dinky: a big green concrete T. rex standing upright, mouth open
    mask = Image.new('1', (width, height), 0)
    shape = ImageDraw.Draw(mask)
    shape.polygon([(122, 176), (98, 214), (70, 238), (46, 249), (74, 248), (110, 234), (140, 214)], fill=1)       # tail
    shape.polygon([(150, 62), (134, 104), (122, 160), (124, 204), (176, 206), (186, 150), (182, 100), (186, 80)], fill=1)  # body
    shape.polygon([(146, 46), (164, 30), (196, 30), (216, 38), (222, 48), (214, 56), (186, 60), (212, 66), (214, 74),
                   (204, 82), (178, 84), (164, 94), (148, 72)], fill=1)                                            # head
    shape.ellipse((116, 168, 156, 222), fill=1)            # far thigh
    shape.polygon([(122, 208), (146, 208), (148, 244), (126, 244)], fill=1)
    shape.ellipse((150, 172, 190, 226), fill=1)            # near thigh
    shape.polygon([(160, 210), (184, 210), (186, 244), (162, 244)], fill=1)
    shape.polygon([(120, 242), (152, 242), (156, 250), (116, 250)], fill=1)  # feet
    shape.polygon([(156, 242), (190, 242), (196, 250), (152, 250)], fill=1)
    arm = [(178, 118), (194, 124), (204, 120)]
    for i in range(len(arm) - 1):
        shape.line([arm[i], arm[i + 1]], fill=1, width=6)
    green = ((164, 206, 86, 255), (118, 170, 62, 255), (80, 124, 48, 255), (52, 86, 38, 255))
    dino = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    shade_shape(dino, mask, green, rng, light=3, dark=12, speckle=((104, 90, 52, 255), 0.02))
    ddraw = ImageDraw.Draw(dino)

    # The pale belly and throat
    belly = Image.new('1', (width, height), 0)
    ImageDraw.Draw(belly).polygon([(164, 90), (182, 98), (184, 150), (180, 180), (166, 184), (160, 150), (166, 110)], fill=1)
    belly_px = belly.load()
    dpx = dino.load()
    for y in range(height):
        for x in range(width):
            if belly_px[x, y]:
                edge = not belly_px[min(x + 4, width - 1), y]
                dpx[x, y] = (176, 168, 138, 255) if edge else (214, 206, 172, 255) if (x + y) % 9 else (190, 182, 150, 255)
    for y in range(106, 180, 8):
        ddraw.line([(162, y), (182, y + 1)], fill=(186, 178, 146, 255))

    # Separate the legs and thighs with darker lines
    # Round thighs: shaded underneath and behind, a highlight on top
    ddraw.chord((150, 172, 190, 226), 20, 200, fill=green[2])
    ddraw.chord((154, 176, 186, 222), 30, 180, fill=green[1])
    ddraw.arc((150, 172, 190, 226), 110, 250, fill=green[3])
    ddraw.arc((153, 176, 184, 200), 200, 300, fill=green[0])
    ddraw.chord((116, 168, 156, 222), 20, 200, fill=green[3])
    ddraw.arc((119, 172, 150, 196), 200, 300, fill=green[1])
    # Weathered concrete: rusty stains and chipped paint
    for _ in range(34):
        x, y = rng.randint(120, 214), rng.randint(34, 246)
        if mask.getpixel((x, y)) and not belly.getpixel((x, y)):
            w, h = rng.randint(1, 4), rng.randint(2, 6)
            ddraw.ellipse((x, y, x + w, y + h), fill=rng.choice(((124, 98, 54, 255), (96, 80, 46, 255), (140, 120, 70, 255))))
    # The lower jaw and the neck folds
    ddraw.line([(186, 64), (204, 82)], fill=green[3])
    for y in (90, 96):
        ddraw.arc((150, y - 8, 180, y + 4), 20, 120, fill=green[2])
    for cx in (124, 132, 140, 160, 168, 176, 188):
        ddraw.polygon([(cx, 250), (cx + 3, 246), (cx + 6, 250)], fill=(226, 220, 196, 255))   # claws

    # The open mouth: dark red inside, a row of teeth top and bottom
    ddraw.polygon([(186, 58), (214, 54), (222, 50), (214, 66), (186, 62)], fill=(120, 36, 36, 255))
    ddraw.polygon([(188, 60), (212, 64), (208, 70), (190, 64)], fill=(170, 70, 64, 255))
    for x in range(190, 218, 4):
        ddraw.polygon([(x, 55 - (x - 190) // 7), (x + 2, 59 - (x - 190) // 7), (x + 3, 55 - (x - 190) // 7)], fill=(240, 236, 216, 255))
    for x in range(192, 212, 4):
        ddraw.polygon([(x, 66), (x + 2, 62), (x + 3, 66)], fill=(240, 236, 216, 255))
    # Eye with a heavy brow, nostril, and scaly ridges
    ddraw.line([(172, 38), (184, 36)], fill=green[3], width=2)
    ddraw.rectangle((176, 40, 180, 43), fill=(250, 226, 120, 255))
    ddraw.rectangle((178, 41, 179, 43), fill=(30, 24, 22, 255))
    ddraw.rectangle((212, 42, 214, 43), fill=green[3])
    for y in range(64, 160, 10):
        x = 150 - (y - 64) * 0.2
        ddraw.point((x, y), fill=green[0])
        ddraw.point((x + 1, y + 1), fill=green[0])
    image.alpha_composite(dino)

    # The MOTEL sign Dinky leans on: tall, green, with an orange border
    sx, top = 204, 96
    draw.rectangle((sx - 1, top, sx + 13, base), fill=(64, 58, 56, 255))
    draw.rectangle((sx + 1, top + 4, sx + 11, 232), fill=(210, 106, 50, 255))
    draw.rectangle((sx + 3, top + 6, sx + 9, 230), fill=(70, 128, 70, 255))
    draw.rectangle((sx + 1, top - 10, sx + 11, top + 4), fill=(210, 106, 50, 255))
    for i, letter in enumerate('MOTEL'):
        letters(draw, sx + 3, top + 14 + i * 16, letter, (240, 220, 150, 255), 2)
        letters(lights, sx + 3, top + 14 + i * 16, letter, (255, 150, 70, 255), 2)
    for y in range(top + 8, 230, 6):
        lights.point((sx + 2, y), fill=(255, 210, 120, 255))
        lights.point((sx + 10, y), fill=(255, 210, 120, 255))
    # Dinky's hand wrapped round the sign
    draw.ellipse((sx - 4, 116, sx + 4, 126), fill=green[1])
    draw.point((sx + 3, 119), fill=green[3])

    # The NOVAC sign out front: a bent arrow full of bulbs, over the name
    ax, ay = 14, 180
    draw.rectangle((ax + 20, ay + 26, ax + 22, base), fill=(64, 58, 56, 255))
    draw.rectangle((ax + 40, ay + 26, ax + 42, base), fill=(64, 58, 56, 255))
    arrow = [(ax, ay + 6), (ax + 50, ay + 6), (ax + 50, ay), (ax + 64, ay + 10), (ax + 50, ay + 20), (ax + 50, ay + 14), (ax + 8, ay + 14)]
    draw.polygon(arrow, fill=(196, 62, 46, 255))
    draw.line(arrow[:2], fill=(232, 110, 84, 255))
    for x in range(ax + 4, ax + 50, 5):
        lights.point((x, ay + 10), fill=(255, 226, 150, 255))
        draw.point((x, ay + 10), fill=(250, 214, 150, 255))
    draw.rectangle((ax + 6, ay + 16, ax + 56, ay + 28), fill=(236, 196, 70, 255))
    draw.rectangle((ax + 6, ay + 26, ax + 56, ay + 28), fill=(190, 150, 50, 255))
    letters(draw, ax + 10, ay + 18, 'NO VAC', (110, 50, 40, 255))
    letters(lights, ax + 10, ay + 18, 'NO VAC', (255, 120, 80, 255))
    draw.rectangle((ax + 56, ay + 20, ax + 66, ay + 28), fill=(234, 234, 226, 255))
    letters(draw, ax + 57, ay + 22, 'TV', (60, 60, 150, 255))

    ground_patch(draw, rng, 120, 112, base - 2, height - 1, ((190, 180, 160, 255), (160, 150, 134, 255)))

    outline(image, (0, 0, width, height))
    feather([image, glow], 196)
    image.save(os.path.join(IMG_OUT, 'landmark_novac.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_novac_lights.png'))


# ---- Junktown: a town walled in with scrap ------------------------------------------------------

def make_junktown():
    width, height = 240, 256
    ground = height - 1
    base = 250
    rng = random.Random(45)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)
    rusts = [(150, 88, 58, 255), (126, 72, 50, 255), (170, 110, 70, 255), (112, 104, 96, 255), (140, 132, 120, 255),
             (96, 70, 56, 255), (132, 150, 140, 255)]
    wood, wood_dark = (140, 100, 64, 255), (96, 66, 44, 255)

    # Shacks and a water tower showing over the wall
    for x, w, h in ((30, 28, 30), (70, 22, 40), (150, 30, 34), (192, 24, 26)):
        top = base - 34 - h
        draw.rectangle((x, top, x + w, base - 30), fill=(150, 136, 118, 255))
        draw.rectangle((x + w - 6, top, x + w, base - 30), fill=(116, 104, 92, 255))
        draw.polygon([(x - 2, top), (x + w // 2, top - 7), (x + w + 2, top)], fill=rng.choice(rusts))
        draw.rectangle((x + 5, top + 6, x + 10, top + 12), fill=(60, 50, 46, 255))
        lights.rectangle((x + 5, top + 6, x + 10, top + 12), fill=(255, 196, 110, 255))
    tx = 122
    for leg in (-9, 9):
        draw.line([(tx + leg, base - 110), (tx + leg * 1.3, base - 30)], fill=wood_dark, width=2)
    draw.rectangle((tx - 13, base - 132, tx + 13, base - 110), fill=(146, 136, 124, 255))
    draw.rectangle((tx + 5, base - 132, tx + 13, base - 110), fill=(116, 106, 96, 255))
    letters(draw, tx - 10, base - 124, 'JUNK', (90, 60, 44, 255))

    # The wall: car hoods, doors and sheet metal, propped on posts
    x = 0
    while x < width:
        w = rng.randint(10, 20)
        h = rng.randint(30, 44)
        color = rng.choice(rusts)
        tilt = rng.randint(-3, 3)
        draw.polygon([(x, base + 2), (x + tilt, base - h), (x + w + tilt, base - h + rng.randint(-3, 3)), (x + w, base + 2)], fill=color)
        for _ in range(3):
            rx, ry = x + rng.randint(2, max(3, w - 3)), base - rng.randint(4, h - 4)
            draw.point((rx, ry), fill=(60, 40, 34, 255))
        draw.line([(x + tilt + 1, base - h + 1), (x + w + tilt - 1, base - h + 1)], fill=tuple(min(255, c + 30) for c in color[:3]) + (255,))
        x += w - 2

    # The gate: two posts, a crossbar and the sign
    gl, gr = 96, 146
    draw.rectangle((gl, base - 34, gr, base + 2), fill=(40, 32, 30, 255))
    for gx in (gl - 4, gr):
        draw.rectangle((gx, base - 62, gx + 4, base + 2), fill=wood)
        draw.line([(gx + 3, base - 62), (gx + 3, base + 2)], fill=wood_dark)
    draw.rectangle((gl - 8, base - 70, gr + 8, base - 56), fill=(214, 196, 150, 255))
    letters(draw, gl - 3, base - 67, 'JUNKTOWN', (150, 50, 40, 255))
    for lx in (gl - 2, gr + 2):
        draw.rectangle((lx, base - 52, lx + 3, base - 48), fill=(230, 200, 120, 255))
        lights.ellipse((lx - 5, base - 57, lx + 8, base - 43), fill=(255, 190, 100, 200))

    ground_patch(draw, rng, 120, 110, base - 2, ground, ((190, 156, 116, 255), (170, 138, 104, 255)))
    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_junktown.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_junktown_lights.png'))


# ---- Dayglow: the ghouls' city on the coast --------------------------------------------------------

def make_dayglow():
    width, height = 240, 256
    ground = height - 1
    base = 250
    rng = random.Random(135)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)
    tower = ((186, 176, 160, 255), (150, 140, 128, 255), (110, 102, 96, 255))
    window, green = (56, 52, 50, 255), (170, 255, 120, 255)

    # A skyline of broken towers, windows glowing green at night
    for x, w, h, lean in ((8, 26, 96, 0), (38, 20, 140, -2), (62, 30, 176, 0), (98, 22, 120, 3), (124, 34, 196, 0),
                          (162, 20, 110, 0), (186, 30, 150, -1), (218, 18, 80, 0)):
        top = base - h
        broken = [rng.randint(0, 12) for _ in range(w + 1)]
        for dx in range(w + 1):
            for y in range(top + broken[dx], base + 2):
                shift = round(lean * (base - y) / h)
                draw.point((x + dx + shift, y), fill=tower[0] if dx < 2 else tower[1] if dx < w - 5 else tower[2])
        for wy in range(top + 14, base - 8, 9):
            for wx in range(x + 4, x + w - 5, 6):
                shift = round(lean * (base - wy) / h)
                draw.rectangle((wx + shift, wy, wx + shift + 2, wy + 4), fill=window)
                if rng.random() < 0.3:
                    lights.rectangle((wx + shift, wy, wx + shift + 2, wy + 4), fill=green)

    # A trefoil painted on a wall, and a ghoul trader's stall
    cx, cy = 140, base - 40
    for i in range(3):
        a = -90 + i * 120
        draw.pieslice((cx - 10, cy - 10, cx + 10, cy + 10), a - 28, a + 28, fill=(222, 196, 70, 255))
    draw.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(222, 196, 70, 255))
    draw.rectangle((70, base - 20, 104, base + 2), fill=(132, 104, 74, 255))
    draw.polygon([(66, base - 20), (108, base - 20), (104, base - 28), (70, base - 28)], fill=(170, 70, 56, 255))
    lights.ellipse((78, base - 18, 96, base - 6), fill=(255, 200, 110, 200))

    ground_patch(draw, rng, 120, 110, base - 2, ground, ((180, 160, 130, 255), (150, 134, 112, 255)))
    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_dayglow.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_dayglow_lights.png'))


# ---- Camp Searchlight: the irradiated NCR garrison ----------------------------------------------------

def make_searchlight():
    width, height = 240, 256
    ground = height - 1
    base = 250
    rng = random.Random(317)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)
    wall, wall_shade = (196, 180, 150, 255), (150, 136, 116, 255)
    wood, wood_dark = (140, 100, 64, 255), (96, 66, 44, 255)

    # The water tower, SEARCHLIGHT on its tank
    tx = 176
    for leg in (-12, 12):
        draw.line([(tx + leg, base - 96), (tx + leg * 1.4, base + 2)], fill=wood_dark, width=2)
    draw.line([(tx - 14, base - 60), (tx + 14, base - 30)], fill=wood_dark)
    draw.line([(tx + 14, base - 60), (tx - 14, base - 30)], fill=wood_dark)
    draw.rectangle((tx - 22, base - 124, tx + 22, base - 96), fill=(170, 162, 150, 255))
    draw.rectangle((tx + 12, base - 124, tx + 22, base - 96), fill=(130, 122, 112, 255))
    letters(draw, tx - 21, base - 114, 'SEARCHLIGHT', (80, 70, 64, 255))

    # The church, the police station, a house
    for x, w, h, steeple in ((24, 44, 44, True), (78, 50, 34, False), (136, 22, 26, False)):
        top = base - h
        draw.rectangle((x, top, x + w, base + 2), fill=wall)
        draw.rectangle((x + w - 9, top, x + w, base + 2), fill=wall_shade)
        draw.polygon([(x - 2, top), (x + w // 2, top - 10), (x + w + 2, top)], fill=(120, 90, 70, 255))
        if steeple:
            draw.rectangle((x + w // 2 - 5, top - 34, x + w // 2 + 5, top - 8), fill=wall)
            draw.polygon([(x + w // 2 - 7, top - 34), (x + w // 2, top - 48), (x + w // 2 + 7, top - 34)], fill=(120, 90, 70, 255))
            draw.line([(x + w // 2, top - 56), (x + w // 2, top - 48)], fill=wood_dark)
            draw.line([(x + w // 2 - 3, top - 53), (x + w // 2 + 3, top - 53)], fill=wood_dark)
        for wx in range(x + 6, x + w - 12, 12):
            draw.rectangle((wx, top + 8, wx + 5, top + 16), fill=(60, 50, 46, 255))

    # An NCR flag, tattered, and the Legion's barrels, glowing
    draw.line([(116, base - 34), (116, base - 74)], fill=(150, 150, 150, 255))
    ncr_flag(draw, 117, base - 74)
    for bx in (60, 70, 124, 206):
        draw.rectangle((bx, base - 10, bx + 7, base + 2), fill=(196, 170, 60, 255))
        draw.line([(bx, base - 5), (bx + 7, base - 5)], fill=(120, 100, 40, 255))
        lights.ellipse((bx - 6, base - 18, bx + 13, base + 4), fill=(170, 255, 110, 200))
    # A radiation sign by the road
    draw.rectangle((222, base - 30, 224, base + 2), fill=(120, 120, 120, 255))
    draw.polygon([(214, base - 30), (223, base - 44), (232, base - 30)], fill=(222, 196, 70, 255))
    draw.ellipse((220, base - 38, 226, base - 32), fill=(40, 34, 30, 255))

    ground_patch(draw, rng, 120, 110, base - 2, ground, ((190, 156, 116, 255), (170, 138, 104, 255)))
    outline(image, (0, 0, width, height))
    feather([image, glow], 200)
    image.save(os.path.join(IMG_OUT, 'landmark_searchlight.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_searchlight_lights.png'))


# ---- Nipton: the town the Legion burned ------------------------------------------------------------

def make_nipton():
    width, height = 240, 256
    ground = height - 1
    base = 250
    rng = random.Random(310)
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    lights = ImageDraw.Draw(glow)
    char, char_lit, soot = (84, 70, 64, 255), (118, 100, 88, 255), (46, 38, 36, 255)


    # The town hall with its clock tower, burned out
    hl, hr, ht = 60, 130, base - 52
    draw.rectangle((hl, ht, hr, base + 2), fill=char_lit)
    draw.rectangle((hr - 14, ht, hr, base + 2), fill=char)
    draw.polygon([(hl, ht), (hl + 10, ht - 6), (hl + 26, ht + 2), (hl + 40, ht - 4), (hr, ht)], fill=char)
    draw.rectangle((88, ht - 34, 104, ht), fill=char_lit)
    draw.rectangle((99, ht - 34, 104, ht), fill=char)
    draw.ellipse((91, ht - 30, 101, ht - 20), fill=(214, 204, 180, 255))
    draw.line([(96, ht - 25), (96, ht - 29)], fill=soot)
    for x in range(hl + 6, hr - 16, 12):
        draw.rectangle((x, ht + 12, x + 6, ht + 24), fill=soot)
        lights.rectangle((x, ht + 18, x + 6, ht + 24), fill=(255, 120, 50, 170))        # embers
    draw.rectangle((88, base - 18, 100, base + 2), fill=soot)

    # Charred houses either side
    for x, w, h in ((12, 34, 28), (150, 30, 34), (192, 36, 24)):
        top = base - h
        draw.rectangle((x, top, x + w, base + 2), fill=char_lit)
        draw.rectangle((x + w - 8, top, x + w, base + 2), fill=char)
        for bx in range(x + 2, x + w - 2, 5):
            draw.line([(bx, top), (bx + rng.randint(-2, 2), top - rng.randint(2, 9))], fill=soot)
        draw.rectangle((x + 6, top + 8, x + 12, top + 16), fill=soot)
        lights.rectangle((x + 6, top + 12, x + 12, top + 16), fill=(255, 110, 50, 150))

    # Crosses by the road into town, a Legion warning
    for cx in (136, 146, 176):
        cy = base + 6
        draw.rectangle((cx, cy - 44, cx + 2, cy + 2), fill=(110, 80, 56, 255))
        draw.rectangle((cx - 9, cy - 38, cx + 11, cy - 36), fill=(110, 80, 56, 255))
        draw.ellipse((cx - 1, cy - 44, cx + 3, cy - 40), fill=(70, 56, 50, 255))
        draw.rectangle((cx, cy - 39, cx + 2, cy - 26), fill=(70, 56, 50, 255))

    ground_patch(draw, rng, 120, 110, base - 2, ground, ((150, 130, 110, 255), (120, 104, 92, 255)))
    outline(image, (0, 0, width, height))

    # Smoke still rising from the town hall: soft puffs, no outline, thinning as it climbs
    smoke = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    puffs = ImageDraw.Draw(smoke)
    for i in range(26, -1, -1):
        x = 96 + i * 1.8 + math.sin(i * 0.45) * 7
        y = base - 90 - i * 5
        r = 5 + i * 0.55
        shade = 96 + i * 3
        puffs.ellipse((x - r, y - r, x + r, y + r), fill=(shade, shade - 6, shade - 6, max(40, 170 - i * 5)))
    image = Image.alpha_composite(smoke, image)
    feather([image, glow], 190)
    image.save(os.path.join(IMG_OUT, 'landmark_nipton.png'))
    glow.save(os.path.join(IMG_OUT, 'landmark_nipton_lights.png'))



if __name__ == '__main__':
    os.makedirs(IMG_OUT, exist_ok=True)
    make_outpost_statues()
    make_baker_thermometer()
    make_primm()
    make_necropolis()
    make_shady_sands()
    make_hub()
    make_sloan()
    make_goodsprings()
    make_novac()
    make_junktown()
    make_dayglow()
    make_searchlight()
    make_nipton()
    print('Landmark art written to web/assets/img/')
