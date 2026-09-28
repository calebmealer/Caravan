"""
Draws the Pip-Boy item pictures into web/assets/img/pip_items.png: one 64x64 picture per
item, stacked top to bottom, in the Pip-Boy's green. The store and trade screens show the
picked item's picture, the way the Pip-Boy's inventory shows what's selected.

    0 brahmin    1 food       2 water      3 spare parts   4 ammo       5 stimpak
    6 RadAway    7 hides      8 medicine   9 scrap metal  10 books     11 moonshine
    12 caps      13 a grave by the road
    14 saucer    15 map        16 campfire     17 wagon      18 boot      19 crew
    20 sign      21 binoculars

Run it from the project folder:

    python tools/make_pip_items.py
"""

import math
import os

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'web', 'assets', 'img', 'pip_items.png')
SIZE = 64

# The Pip-Boy's green, dark to bright (the same steps as js/pipview.js)
RAMP = [(0, 0, 0, 0), (12, 58, 28, 255), (26, 120, 56, 255), (48, 196, 92, 255), (96, 255, 140, 255), (190, 255, 210, 255)]
SHADE, MID, LIT, LINE, SHINE = 1, 2, 3, 4, 5


class Picture:
    """One picture, drawn in steps of the ramp (0 is empty)."""

    def __init__(self):
        self.image = Image.new('L', (SIZE, SIZE), 0)
        self.draw = ImageDraw.Draw(self.image)

    def rect(self, box, fill, line=LINE):
        self.draw.rectangle(box, fill=fill, outline=line)

    def ellipse(self, box, fill, line=LINE):
        self.draw.ellipse(box, fill=fill, outline=line)

    def poly(self, points, fill, line=LINE):
        self.draw.polygon(points, fill=fill, outline=line)

    def line(self, points, level=LINE, width=1):
        self.draw.line(points, fill=level, width=width)

    def dot(self, x, y, level=SHINE):
        self.draw.point((x, y), fill=level)

    def shade_right(self, box, level=SHADE, width=4):
        """Darkens the right-hand edge inside a shape, away from the light."""
        x0, y0, x1, y1 = box
        for y in range(y0, y1 + 1):
            for x in range(x1 - width, x1):
                if self.image.getpixel((x, y)) in (MID, LIT):
                    self.image.putpixel((x, y), level)

    def finish(self):
        """Into color, with every other row a touch darker like the screen's scanlines."""
        out = Image.new('RGBA', (SIZE, SIZE))
        for y in range(SIZE):
            for x in range(SIZE):
                step = self.image.getpixel((x, y))
                if step:
                    r, g, b, a = RAMP[step]
                    dark = 0.82 if y % 2 else 1
                    out.putpixel((x, y), (int(r * dark), int(g * dark), int(b * dark), a))
        return out


def brahmin(p):
    # A two-headed brahmin, side on, facing left: a heavy body and two blunt heads
    for x in (21, 28, 44, 51):                                    # legs
        p.rect((x, 40, x + 4, 55), MID)
        p.rect((x - 1, 55, x + 5, 57), LINE)
    p.ellipse((16, 20, 58, 46), MID)                              # body
    p.shade_right((16, 20, 58, 46), SHADE, 9)
    p.line([(57, 28), (61, 38), (60, 46)], LINE, 2)               # tail
    p.line([(24, 22), (50, 21)], SHINE)                           # light along the back
    for dx, dy, level in ((5, -9, MID), (0, 0, LIT)):             # the far head, then the near one
        p.poly([(22 + dx, 22 + dy), (12 + dx, 20 + dy), (4 + dx, 28 + dy), (4 + dx, 35 + dy), (10 + dx, 38 + dy),
                (20 + dx, 36 + dy), (24 + dx, 30 + dy)], level)
        p.dot(7 + dx, 33 + dy, SHADE)                             # nostril
        p.dot(14 + dx, 25 + dy, SHADE)                            # eye
        p.line([(16 + dx, 20 + dy), (14 + dx, 15 + dy), (17 + dx, 12 + dy)], SHINE)   # a curled horn
    p.line([(20, 34), (22, 40)], MID, 3)                          # dewlap


def food(p):
    # A tin of food with a paper label and a pull-tab lid
    p.ellipse((16, 12, 48, 22), LIT)
    p.rect((16, 17, 48, 52), MID)
    p.ellipse((16, 46, 48, 56), MID)
    p.rect((17, 17, 47, 51), MID, MID)
    p.rect((16, 26, 48, 42), LIT)
    p.line([(16, 17), (16, 51)])
    p.line([(48, 17), (48, 51)])
    p.shade_right((16, 17, 48, 56), SHADE, 7)
    p.ellipse((26, 29, 38, 39), MID)                              # a label picture
    p.line([(29, 34), (35, 34)], SHINE)
    p.ellipse((28, 15, 36, 19), MID)                              # the tab
    p.line([(20, 20), (20, 50)], SHINE)


def water(p):
    # A bottle of purified water
    p.rect((28, 6, 36, 12), LIT)                                  # cap
    p.poly([(28, 12), (36, 12), (38, 20), (44, 26), (44, 56), (20, 56), (20, 26), (26, 20)], MID)
    p.rect((21, 30, 43, 44), LIT)                                 # label
    p.poly([(32, 33), (36, 39), (32, 42), (28, 39)], SHINE, SHINE)  # a drop
    p.shade_right((20, 12, 44, 56), SHADE, 6)
    p.line([(24, 27), (24, 52)], SHINE)
    p.line([(20, 48), (44, 48)], LINE)


def parts(p):
    # A gear and a wrench
    cx, cy, r = 26, 30, 15
    teeth = []
    for i in range(16):
        angle = i * math.pi / 8
        radius = r + 4 if i % 2 == 0 else r
        teeth.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    p.poly(teeth, MID)
    p.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), 0)
    p.shade_right((cx - 20, cy - 20, cx + 20, cy + 20), SHADE, 8)
    p.line([(38, 58), (54, 34)], LINE, 7)                         # wrench handle
    p.line([(38, 58), (54, 34)], LIT, 4)
    p.ellipse((48, 24, 60, 36), LIT)
    p.rect((52, 22, 56, 29), 0, 0)                                # jaw opening


def ammo(p):
    # Three cartridges standing up
    for i, x in enumerate((14, 27, 40)):
        p.rect((x, 30, x + 10, 56), LIT)                          # brass case
        p.rect((x - 1, 54, x + 11, 57), LINE)                     # rim
        p.poly([(x, 30), (x + 10, 30), (x + 10, 22), (x + 5, 12 - i), (x, 22)], MID)  # bullet
        p.line([(x + 2, 32), (x + 2, 52)], SHINE)
        p.shade_right((x, 12, x + 10, 56), SHADE, 3)


def stimpak(p):
    # A stimpak: the syringe on a slant, the round reservoir with its gauge, the grip
    p.line([(6, 58), (20, 44)], LINE, 2)                          # needle
    p.poly([(18, 40), (24, 46), (30, 40), (24, 34)], LIT)        # needle collar
    p.poly([(24, 34), (44, 14), (52, 22), (32, 42)], MID)         # barrel
    p.line([(28, 34), (44, 18)], SHINE)
    p.shade_right((24, 14, 52, 42), SHADE, 4)
    p.line([(46, 8), (58, 20)], LINE, 4)                          # plunger grip
    p.line([(48, 16), (52, 12)], LINE, 2)
    p.ellipse((30, 36, 48, 54), MID)                              # reservoir
    p.ellipse((34, 40, 44, 50), SHINE)                            # gauge
    p.line([(39, 45), (42, 42)], SHADE)


def radaway(p):
    # A RadAway IV bag with the radiation sign on it
    p.line([(32, 4), (32, 10)], LINE, 2)
    p.poly([(18, 10), (46, 10), (48, 44), (40, 54), (24, 54), (16, 44)], MID)
    p.shade_right((16, 10, 48, 54), SHADE, 7)
    p.ellipse((24, 22, 40, 38), LIT)
    for i in range(3):                                            # the trefoil
        angle = -math.pi / 2 + i * 2 * math.pi / 3
        a1, a2 = angle - 0.5, angle + 0.5
        p.poly([(32, 30), (32 + 8 * math.cos(a1), 30 + 8 * math.sin(a1)), (32 + 8 * math.cos(a2), 30 + 8 * math.sin(a2))], SHADE, SHADE)
    p.ellipse((30, 28, 34, 32), LIT, SHADE)
    p.line([(32, 54), (32, 62)], LINE, 2)                         # tube
    p.line([(20, 14), (19, 42)], SHINE)


def hides(p):
    # A hide stretched on a frame
    p.rect((8, 8, 56, 56), 0, LINE)
    p.line([(8, 8), (56, 8)], LINE, 2)
    p.line([(8, 56), (56, 56)], LINE, 2)
    p.poly([(16, 14), (26, 18), (38, 16), (48, 14), (46, 26), (50, 38), (46, 50), (34, 46), (22, 50), (14, 48),
            (18, 36), (14, 24)], MID)
    for x, y in ((16, 14), (48, 14), (46, 50), (14, 48)):
        p.line([(x, y), (8 if x < 32 else 56, 8 if y < 32 else 56)], LIT)
    p.ellipse((26, 26, 34, 34), SHADE, SHADE)                     # a darker patch
    p.ellipse((34, 34, 42, 40), SHADE, SHADE)
    p.line([(20, 20), (24, 40)], SHINE)


def medicine(p):
    # A doctor's bag with a cross on it
    p.poly([(24, 16), (40, 16), (42, 22), (22, 22)], 0)           # handle
    p.poly([(10, 24), (54, 24), (58, 56), (6, 56)], MID)
    p.line([(10, 24), (54, 24)], SHINE, 2)
    p.shade_right((6, 24, 58, 56), SHADE, 9)
    p.rect((28, 32, 36, 50), SHINE, LINE)
    p.rect((23, 37, 41, 45), SHINE, LINE)
    p.rect((29, 33, 35, 49), SHINE, SHINE)


def scrap(p):
    # A heap of scrap: a pipe, a sheet of tin, a tyre
    p.ellipse((6, 34, 30, 58), MID)                               # tyre
    p.ellipse((13, 41, 23, 51), 0)
    p.poly([(22, 22), (52, 16), (58, 44), (30, 52)], LIT)         # bent sheet
    for i in range(4):
        p.line([(26 + i * 7, 22 - i), (32 + i * 7, 50 - i * 2)], MID)
    p.line([(8, 20), (46, 58)], LINE, 6)                          # pipe
    p.line([(8, 20), (46, 58)], MID, 3)
    p.shade_right((22, 16, 58, 52), SHADE, 5)


def books(p):
    # A stack of three books
    for i, (x, y, w) in enumerate(((10, 44, 44), (14, 32, 40), (8, 20, 42))):
        p.rect((x, y, x + w, y + 10), MID)
        p.rect((x + w - 6, y + 1, x + w - 1, y + 9), SHINE, SHINE)  # pages
        for j in range(y + 3, y + 9, 2):
            p.line([(x + w - 6, j), (x + w - 1, j)], LIT)
        p.line([(x + 4, y + 3), (x + 14 + i * 3, y + 3)], LIT)       # title on the spine
    p.line([(8, 20), (50, 20)], SHINE)


def moonshine(p):
    # A stoneware jug marked XXX
    p.rect((26, 6, 34, 12), LIT)                                  # cork
    p.ellipse((10, 14, 50, 58), MID)
    p.poly([(24, 12), (36, 12), (40, 20), (20, 20)], MID)
    p.ellipse((40, 20, 56, 38), 0, LINE)                          # handle loop
    p.ellipse((44, 24, 52, 34), 0, 0)
    p.shade_right((10, 14, 50, 58), SHADE, 10)
    p.ellipse((10, 14, 50, 32), LIT, LINE)                        # glazed shoulder
    for i, x in enumerate((18, 27, 36)):
        p.line([(x, 38), (x + 6, 48)], SHINE, 2)
        p.line([(x + 6, 38), (x, 48)], SHINE, 2)


def caps(p):
    # A bottle cap, crimped round the edge
    points = []
    for i in range(42):
        angle = i * math.pi * 2 / 42
        radius = 26 if i % 2 == 0 else 23
        points.append((32 + radius * math.cos(angle), 32 + radius * math.sin(angle)))
    p.poly(points, MID)
    p.ellipse((14, 14, 50, 50), LIT)
    p.shade_right((6, 6, 58, 58), SHADE, 8)
    p.ellipse((22, 22, 42, 42), MID, SHINE)
    p.line([(18, 22), (24, 16)], SHINE, 2)


def grave(p):
    # A grave by the road: a mound of stones, a wooden cross, a hat hung on it
    p.poly([(4, 58), (14, 50), (32, 47), (50, 50), (60, 58)], MID)
    for x, y in ((14, 53), (22, 50), (31, 51), (40, 50), (48, 53), (27, 55), (37, 55)):
        p.ellipse((x - 3, y - 2, x + 3, y + 2), LIT)
    p.rect((30, 12, 34, 50), LIT)                                  # post
    p.rect((20, 20, 44, 24), LIT)                                  # crossbar
    p.shade_right((30, 12, 34, 50), SHADE, 2)
    p.poly([(36, 24), (48, 24), (50, 28), (34, 28)], MID)          # hat brim, hung on the arm
    p.poly([(39, 16), (46, 16), (47, 24), (38, 24)], MID)          # hat crown
    p.line([(20, 20), (44, 20)], SHINE)


def saucer(p):
    # A flying saucer with a beam, for Wild Wasteland
    p.poly([(26, 8), (38, 8), (42, 16), (22, 16)], LIT)            # dome
    p.ellipse((6, 14, 58, 26), MID)
    p.line([(8, 20), (56, 20)], SHINE)
    for x in (16, 26, 38, 48):
        p.dot(x, 23, SHINE)
    p.poly([(24, 26), (40, 26), (50, 58), (14, 58)], SHADE, SHADE)  # the beam
    for y in range(30, 58, 4):
        p.line([(32 - (y - 26) // 2, y), (32 + (y - 26) // 2, y)], MID)
    p.ellipse((26, 50, 38, 58), LIT)                               # a cow? a brahmin? nobody knows


def folded_map(p):
    # A folded road map with a route and an X
    p.poly([(6, 14), (22, 8), (42, 14), (58, 8), (58, 50), (42, 56), (22, 50), (6, 56)], MID)
    p.poly([(22, 8), (42, 14), (42, 56), (22, 50)], LIT)
    p.line([(22, 8), (22, 50)], LINE)
    p.line([(42, 14), (42, 56)], LINE)
    p.line([(10, 46), (18, 36), (30, 38), (36, 26), (50, 22)], SHINE, 2)
    p.line([(47, 17), (53, 23)], SHINE, 2)
    p.line([(53, 17), (47, 23)], SHINE, 2)


def campfire(p):
    # A campfire: logs crossed under a tall flame
    p.line([(10, 56), (54, 44)], MID, 5)
    p.line([(10, 44), (54, 56)], MID, 5)
    p.poly([(32, 6), (44, 30), (42, 44), (22, 44), (20, 30), (28, 22)], LIT)
    p.poly([(32, 20), (38, 34), (36, 44), (28, 44), (26, 34)], SHINE, SHINE)
    for x, y in ((14, 14), (48, 10), (52, 22)):
        p.dot(x, y, SHINE)


def wagon(p):
    # The covered wagon, side on
    p.ellipse((10, 8, 50, 44), MID)
    p.rect((8, 26, 52, 42), MID)
    p.line([(14, 14), (14, 40)], LINE)
    p.line([(30, 8), (30, 40)], LINE)
    p.line([(44, 12), (44, 40)], LINE)
    p.rect((6, 40, 56, 46), LIT)
    for cx in (16, 46):
        p.ellipse((cx - 9, 42, cx + 9, 60), 0)
        p.line([(cx - 8, 51), (cx + 8, 51)], MID)
        p.line([(cx, 43), (cx, 59)], MID)
    p.line([(56, 44), (62, 40)], LINE, 2)
    p.shade_right((10, 8, 52, 46), SHADE, 8)


def boot(p):
    # A hiking boot, for the pace
    p.poly([(18, 6), (34, 6), (36, 36), (56, 44), (58, 54), (12, 54), (14, 30)], MID)
    p.rect((10, 54, 58, 58), LINE)
    for y in range(12, 34, 6):
        p.line([(22, y), (32, y + 2)], SHINE)
    p.shade_right((12, 6, 58, 54), SHADE, 6)


def crew_group(p):
    # Two travelers side by side: one in a wide-brimmed hat, one bareheaded with a pack
    for x, hat in ((22, True), (43, False)):
        p.ellipse((x - 5, 14, x + 5, 25), LIT)                     # head
        p.poly([(x - 9, 27), (x + 9, 27), (x + 10, 44), (x - 10, 44)], MID)   # coat
        p.rect((x - 7, 44, x - 2, 58), MID)                        # legs
        p.rect((x + 2, 44, x + 7, 58), MID)
        if hat:
            p.rect((x - 11, 12, x + 11, 14), LINE)
            p.rect((x - 6, 6, x + 6, 12), MID)
        else:
            p.ellipse((x - 6, 12, x + 6, 20), MID)                 # hair
            p.rect((x + 9, 28, x + 14, 42), SHADE)                 # pack
    p.line([(14, 30), (14, 42)], SHINE)


def road_sign(p):
    # The Interstate 15 shield on its post
    p.rect((30, 34, 34, 60), MID)
    p.poly([(12, 6), (52, 6), (52, 22), (32, 40), (12, 22)], LIT)
    p.rect((14, 8, 50, 12), SHINE, SHINE)
    p.rect((22, 17, 24, 31), SHADE, SHADE)                          # 1
    p.rect((30, 17, 40, 18), SHADE, SHADE)                          # 5
    p.rect((30, 17, 31, 24), SHADE, SHADE)
    p.rect((30, 23, 40, 24), SHADE, SHADE)
    p.rect((39, 23, 40, 31), SHADE, SHADE)
    p.rect((30, 30, 40, 31), SHADE, SHADE)


def binoculars(p):
    # A pair of binoculars, for looking around
    for x in (8, 34):
        p.rect((x + 4, 14, x + 18, 26), MID)
        p.ellipse((x, 22, x + 22, 56), MID)
        p.ellipse((x + 4, 36, x + 18, 52), SHADE)
        p.line([(x + 6, 40), (x + 9, 38)], SHINE, 2)
    p.rect((28, 24, 36, 36), LIT)
    p.line([(10, 22), (10, 40)], SHINE)


DRAWINGS = [brahmin, food, water, parts, ammo, stimpak, radaway, hides, medicine, scrap, books, moonshine, caps, grave,
            saucer, folded_map, campfire, wagon, boot, crew_group, road_sign, binoculars]

if __name__ == '__main__':
    sheet = Image.new('RGBA', (SIZE, SIZE * len(DRAWINGS)))
    for index, drawing in enumerate(DRAWINGS):
        picture = Picture()
        drawing(picture)
        sheet.paste(picture.finish(), (0, index * SIZE))
    sheet.save(OUT)
    print('Wrote', OUT)
