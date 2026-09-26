"""
Draws landmark pictures at the phone version's finer resolution into
web/assets/img/. These replace the older landmark art for their stops:

    landmark_outpost.png   240x256: the two statues at the Mojave Outpost, an NCR
                           Ranger and a cowboy shaking hands, built from rusted
                           scrap-metal plates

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

    image.save(os.path.join(IMG_OUT, 'landmark_outpost.png'))


if __name__ == '__main__':
    os.makedirs(IMG_OUT, exist_ok=True)
    make_outpost_statues()
    print('Landmark art written to web/assets/img/')
