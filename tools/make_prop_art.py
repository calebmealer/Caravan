#!/usr/bin/env python3
"""
Draws the props that event pictures can place: things to stand people next to.

    props_hd.png    128x128 frames, drawn at half size, each standing on the bottom edge of
                    its frame, centered:
                    0 orchard tree   1 folding table   2 tent        3 roadside shack
                    4 house front    5 windmill        6 sandbags    7 stone well
                    8 movie screen   9 barrels and crates            10 market stall
                    11 bunting on poles

Pictures name them in web/data/pictures.js (tree, table, tent, shack, house, windmill,
sandbags, well, screen, barrels, stall, bunting).

Run it from the project folder:   python3 tools/make_prop_art.py
"""
import math
import os
import random

from PIL import Image, ImageDraw

IMG_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'img')
SIZE = 128
GROUND = SIZE - 2                    # where a prop's feet are
LINE = (44, 32, 34)                  # the dark outline round everything

WOOD = ((176, 130, 86), (142, 100, 66), (108, 74, 50), (78, 54, 40))
TIN = ((176, 178, 174), (138, 142, 142), (104, 108, 112), (74, 78, 84))
RUST = ((196, 122, 78), (158, 90, 58), (118, 64, 46), (82, 46, 36))
CANVAS = ((214, 204, 160), (180, 170, 128), (142, 134, 100), (106, 100, 78))
OLIVE = ((150, 156, 104), (118, 126, 84), (88, 96, 66), (62, 68, 50))
STONE = ((206, 190, 164), (168, 152, 130), (130, 116, 102), (96, 84, 78))
ADOBE = ((224, 196, 150), (196, 164, 122), (160, 128, 98), (120, 94, 76))
LEAF = ((150, 176, 92), (112, 142, 72), (80, 108, 60), (56, 78, 50))


def c(color):
    return tuple(color) + (255,)


def outline(cell):
    """A dark line round everything drawn, like the rest of the game's sprites."""
    px = cell.load()
    edge = []
    for y in range(SIZE):
        for x in range(SIZE):
            if px[x, y][3]:
                continue
            if any(0 <= x + dx < SIZE and 0 <= y + dy < SIZE and px[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                edge.append((x, y))
    for x, y in edge:
        if y <= GROUND:
            px[x, y] = c(LINE)


def planks(d, box, tones, across=False, gap=6, rng=None):
    """A wall of boards, lit along one edge of each, with a few knots."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=c(tones[1]))
    if across:
        for y in range(y0, y1 + 1, gap):
            d.line([(x0, y), (x1, y)], fill=c(tones[0]))
            d.line([(x0, min(y + gap - 1, y1)), (x1, min(y + gap - 1, y1))], fill=c(tones[2]))
    else:
        for x in range(x0, x1 + 1, gap):
            d.line([(x, y0), (x, y1)], fill=c(tones[0]))
            d.line([(min(x + gap - 1, x1), y0), (min(x + gap - 1, x1), y1)], fill=c(tones[2]))
    if rng:
        for _ in range(max((x1 - x0) * (y1 - y0) // 260, 1)):
            d.point((rng.randint(x0 + 1, x1 - 1), rng.randint(y0 + 1, y1 - 1)), fill=c(tones[3]))


def corrugated(d, box, tones, rng, rusty=0.25):
    """A sheet of corrugated iron: ridges running down it, rust creeping in from the edges."""
    x0, y0, x1, y1 = box
    for x in range(x0, x1 + 1):
        ridge = (x - x0) % 4
        tone = tones[0] if ridge == 0 else tones[1] if ridge in (1, 3) else tones[2]
        d.line([(x, y0), (x, y1)], fill=c(tone))
    for _ in range(int((x1 - x0) * (y1 - y0) * rusty / 12)):
        x, y = rng.randint(x0, x1), rng.choice((rng.randint(y0, y1), y1 - rng.randint(0, 4)))
        d.line([(x, y), (x, min(y + rng.randint(1, 4), y1))], fill=c(RUST[rng.randint(1, 2)]))


def shade_blob(cell, cx, cy, rx, ry, tones, rng, speck=None):
    """A rounded mass (a tree's crown, a sandbag) lit from the upper left."""
    px = cell.load()
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if not (0 <= x < SIZE and 0 <= y < SIZE):
                continue
            nx, ny = (x - cx) / rx, (y - cy) / ry
            if nx * nx + ny * ny > 1:
                continue
            shade = nx * 0.55 + ny * 0.8 + rng.uniform(-0.12, 0.12)
            px[x, y] = c(tones[0] if shade < -0.6 else tones[1] if shade < -0.1 else tones[2] if shade < 0.5 else tones[3])
            if speck and rng.random() < 0.02:
                px[x, y] = c(speck)


def grass(d, x0, x1, rng, color=(126, 122, 76)):
    for x in range(x0, x1, 5):
        h = rng.randint(2, 6)
        lean = rng.choice((-1, 0, 1))
        d.line([(x, GROUND), (x + lean, GROUND - h)], fill=c(color))


# ---- The props -----------------------------------------------------------------------

def tree(cell, rng):
    """A mutfruit tree: a twisted trunk and a full crown heavy with purple fruit."""
    d = ImageDraw.Draw(cell)
    for y in range(58, GROUND + 1):
        t = (y - 58) / (GROUND - 58)
        cx = 64 + math.sin(t * 3.0) * 3
        w = 4 + t * 3.5
        for x in range(int(cx - w), int(cx + w) + 1):
            side = (x - cx) / w
            d.point((x, y), fill=c(WOOD[1] if side < -0.3 else WOOD[2] if side < 0.5 else WOOD[3]))
    d.line([(60, 70), (44, 54)], fill=c(WOOD[2]), width=4)
    d.line([(68, 66), (86, 50)], fill=c(WOOD[3]), width=4)
    for cx, cy, rx, ry in ((42, 44, 24, 20), (86, 42, 26, 21), (64, 26, 30, 22), (64, 48, 28, 16), (30, 56, 13, 10), (100, 54, 13, 10)):
        shade_blob(cell, cx, cy, rx, ry, LEAF, rng)
    px = cell.load()
    for _ in range(26):                                                   # the fruit, in twos and threes
        x, y = rng.randint(22, 106), rng.randint(14, 62)
        if px[x, y][3] and px[x, y][:3] in LEAF:
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c((132, 70, 150)))
            d.point((x - 1, y - 1), fill=c((196, 132, 206)))
            d.point((x + 1, y + 1), fill=c((92, 46, 110)))
    grass(d, 48, 84, rng)


def table(cell, rng):
    """A folding table with a ledger, an inkwell and a cash box on it."""
    d = ImageDraw.Draw(cell)
    top = GROUND - 30
    for x0, x1 in ((32, 44), (84, 96)):                                    # crossed legs
        d.line([(x0, top + 4), (x1, GROUND)], fill=c(TIN[2]), width=2)
        d.line([(x1, top + 4), (x0, GROUND)], fill=c(TIN[3]), width=2)
    d.rectangle((24, top, 104, top + 4), fill=c(WOOD[1]))
    d.line([(24, top), (104, top)], fill=c(WOOD[0]))
    d.line([(24, top + 4), (104, top + 4)], fill=c(WOOD[3]))
    d.polygon([(38, top - 1), (60, top - 1), (58, top - 5), (40, top - 5)], fill=c((232, 226, 204)))   # the ledger, open
    d.line([(49, top - 5), (49, top - 1)], fill=c((150, 140, 120)))
    for y in (top - 4, top - 2):
        d.line([(42, y), (47, y)], fill=c((120, 116, 110)))
        d.line([(51, y), (56, y)], fill=c((120, 116, 110)))
    d.rectangle((66, top - 6, 70, top - 1), fill=c((40, 44, 70)))                                      # inkwell
    d.line([(69, top - 7), (75, top - 14)], fill=c((230, 226, 214)))                                   # and a quill
    d.rectangle((80, top - 9, 96, top - 1), fill=c(OLIVE[2]))                                          # cash box
    d.line([(80, top - 9), (96, top - 9)], fill=c(OLIVE[0]))
    d.point((88, top - 5), fill=c((220, 190, 90)))


def tent(cell, rng):
    """An army tent: olive canvas over a ridge pole, one flap tied back, guy ropes pegged out."""
    d = ImageDraw.Draw(cell)
    ridge_y, base = GROUND - 56, GROUND
    for x in range(14, 115):
        # the roof slopes down from the ridge to each side wall
        t = abs(x - 64) / 50
        top = ridge_y + t * 30
        for y in range(int(top), base + 1):
            v = (y - top) / max(base - top, 1)
            tone = OLIVE[0] if v < 0.08 else OLIVE[1] if x < 64 else OLIVE[2]
            if (x + y // 3) % 17 == 0:
                tone = OLIVE[2] if x < 64 else OLIVE[3]                      # folds in the canvas
            d.point((x, y), fill=c(tone))
    d.polygon([(64, ridge_y + 8), (46, base), (82, base)], fill=c((40, 36, 40)))       # the dark inside
    d.polygon([(64, ridge_y + 8), (46, base), (40, base), (52, ridge_y + 30)], fill=c(OLIVE[0]))   # flap tied back
    d.line([(64, ridge_y - 6), (64, base)], fill=c(WOOD[2]), width=2)                # the pole
    for x_peg, x_top in ((4, 22), (124, 106)):
        d.line([(x_top, ridge_y + 26), (x_peg, base)], fill=c((190, 170, 130)))
        d.line([(x_peg, base - 4), (x_peg, base)], fill=c(WOOD[3]), width=2)
    d.rectangle((70, base - 8, 80, base), fill=c(WOOD[2]))                           # a crate just inside
    d.line([(70, base - 8), (80, base - 8)], fill=c(WOOD[0]))


def shack(cell, rng):
    """A roadside shack knocked together from boards and iron: a counter under an awning,
    a hand-painted sign, a stovepipe."""
    d = ImageDraw.Draw(cell)
    planks(d, (16, 44, 112, GROUND), WOOD, gap=7, rng=rng)
    corrugated(d, (10, 30, 118, 46), TIN, rng, 0.5)                                    # the roof
    d.line([(10, 46), (118, 46)], fill=c(TIN[3]))
    d.rectangle((96, 14, 101, 32), fill=c(TIN[2]))                                     # stovepipe
    d.line([(96, 14), (96, 32)], fill=c(TIN[0]))
    d.rectangle((94, 12, 103, 15), fill=c(TIN[3]))
    d.rectangle((24, 62, 76, 92), fill=c((46, 38, 40)))                                # the serving hatch
    d.rectangle((20, 92, 80, 97), fill=c(WOOD[0]))                                     # counter
    d.line([(20, 97), (80, 97)], fill=c(WOOD[3]))
    for x in range(28, 76, 9):                                                         # strips of jerky hung up
        d.line([(x, 63), (x, 63 + rng.randint(8, 14))], fill=c((150, 70, 54)), width=2)
    d.polygon([(18, 58), (82, 58), (88, 50), (12, 50)], fill=c((170, 70, 60)))         # striped awning
    for x in range(20, 84, 12):
        d.polygon([(x, 58), (x + 6, 58), (x + 7, 50), (x + 1, 50)], fill=c((230, 220, 196)))
    d.rectangle((88, 66, 106, GROUND), fill=c(WOOD[2]))                                # the door
    d.rectangle((88, 66, 106, 67), fill=c(WOOD[0]))
    d.point((103, 98), fill=c((220, 190, 90)))
    d.rectangle((30, 18, 80, 30), fill=c((226, 214, 176)))                             # the sign
    for x in range(36, 76, 8):
        d.rectangle((x, 22, x + 4, 26), fill=c((96, 140, 84)))
    d.line([(34, 30), (34, 34)], fill=c(WOOD[3]))
    d.line([(76, 30), (76, 34)], fill=c(WOOD[3]))
    grass(d, 10, 118, rng)


def house(cell, rng):
    """The front of an adobe house: a door standing ajar, a shuttered window, a tiled eave."""
    d = ImageDraw.Draw(cell)
    d.rectangle((10, 30, 118, GROUND), fill=c(ADOBE[1]))
    px = cell.load()
    for y in range(30, GROUND + 1):
        for x in range(10, 119):
            if rng.random() < 0.05:
                px[x, y] = c(ADOBE[2])
            elif x < 14 or y < 36:
                px[x, y] = c(ADOBE[0])
            elif x > 112:
                px[x, y] = c(ADOBE[2])
    for x0, y0, w, h in ((20, 96, 16, 10), (86, 40, 14, 8)):                           # plaster fallen away
        d.rectangle((x0, y0, x0 + w, y0 + h), fill=c(ADOBE[3]))
        for yy in range(y0, y0 + h, 4):
            d.line([(x0, yy), (x0 + w, yy)], fill=c(ADOBE[2]))
    for x in range(4, 124, 8):                                                         # clay tiles along the eave
        d.pieslice((x, 20, x + 9, 36), 180, 360, fill=c(RUST[1]))
        d.arc((x, 20, x + 9, 36), 180, 280, fill=c(RUST[0]))
    d.rectangle((4, 28, 124, 31), fill=c(RUST[2]))
    d.rectangle((50, 60, 78, GROUND), fill=c((34, 28, 32)))                            # the doorway, dark inside
    d.polygon([(50, 60), (62, 64), (62, GROUND), (50, GROUND)], fill=c(WOOD[1]))       # the door, ajar
    d.line([(50, 60), (50, GROUND)], fill=c(WOOD[0]))
    d.line([(62, 64), (62, GROUND)], fill=c(WOOD[3]))
    d.point((59, 96), fill=c((220, 190, 90)))
    d.rectangle((46, 56, 82, 59), fill=c(WOOD[2]))                                     # lintel
    d.rectangle((90, 62, 110, 84), fill=c((52, 58, 76)))                               # window
    planks(d, (90, 62, 99, 84), WOOD, gap=4)                                           # one shutter closed
    d.rectangle((88, 84, 112, 86), fill=c(ADOBE[0]))
    d.rectangle((18, 62, 36, 84), fill=c((52, 58, 76)))
    d.line([(27, 62), (27, 84)], fill=c(WOOD[2]))
    d.line([(18, 73), (36, 73)], fill=c(WOOD[2]))
    d.rectangle((16, 84, 38, 86), fill=c(ADOBE[0]))


def windmill(cell, rng):
    """A homestead's wind pump: a lattice tower, a wheel of tin blades and a tail."""
    d = ImageDraw.Draw(cell)
    hub = (64, 26)
    for side in (-1, 1):
        d.line([(64 + side * 4, 34), (64 + side * 22, GROUND)], fill=c(WOOD[2]), width=2)
    for y0, y1 in ((48, 66), (66, 86), (86, 108)):                                     # cross braces
        w0, w1 = 4 + (y0 - 34) * 0.2, 4 + (y1 - 34) * 0.2
        d.line([(64 - w0, y0), (64 + w1, y1)], fill=c(WOOD[3]))
        d.line([(64 + w0, y0), (64 - w1, y1)], fill=c(WOOD[1]))
        d.line([(64 - w1, y1), (64 + w1, y1)], fill=c(WOOD[2]))
    for blade in range(12):                                                            # the wheel
        a = blade * math.pi / 6 + 0.2
        tip = (hub[0] + math.cos(a) * 22, hub[1] + math.sin(a) * 22)
        left = (hub[0] + math.cos(a - 0.2) * 20, hub[1] + math.sin(a - 0.2) * 20)
        d.polygon([hub, tip, left], fill=c(TIN[blade % 3]))
    d.ellipse((hub[0] - 23, hub[1] - 23, hub[0] + 23, hub[1] + 23), outline=c(TIN[3]))
    d.ellipse((hub[0] - 3, hub[1] - 3, hub[0] + 3, hub[1] + 3), fill=c(RUST[2]))
    d.polygon([(hub[0] + 3, hub[1] - 1), (100, 18), (112, 22), (112, 32), (100, 34), (hub[0] + 3, hub[1] + 1)], fill=c(RUST[1]))   # tail
    d.line([(100, 18), (112, 22)], fill=c(RUST[0]))
    d.rectangle((58, GROUND - 8, 70, GROUND), fill=c(TIN[2]))                          # the pump at its foot
    d.line([(58, GROUND - 8), (70, GROUND - 8)], fill=c(TIN[0]))
    grass(d, 40, 90, rng)


def sandbags(cell, rng):
    """A breastwork of sandbags, three courses high."""
    for row, (y, xs) in enumerate(((GROUND - 6, range(14, 116, 20)), (GROUND - 17, range(24, 106, 20)), (GROUND - 28, range(34, 96, 20)))):
        for x in xs:
            shade_blob(cell, x + rng.randint(-1, 1), y, 11, 7, CANVAS, rng)
    d = ImageDraw.Draw(cell)
    px = cell.load()
    for y in (GROUND - 12, GROUND - 23):                                               # the seams between courses
        for x in range(10, 118):
            if px[x, y][3]:
                px[x, y] = c(CANVAS[3])
    d.line([(96, GROUND - 34), (104, GROUND - 52)], fill=c(TIN[3]), width=2)           # a rifle left leaning


def well(cell, rng):
    """A stone well with a windlass, a rope and a bucket."""
    d = ImageDraw.Draw(cell)
    px = cell.load()
    for y in range(GROUND - 26, GROUND + 1):
        for x in range(38, 91):
            row = (y - GROUND) // 6
            col = (x + (row % 2) * 6) // 12
            tone = STONE[(col * 3 + row * 5) % 3]
            if (y - GROUND) % 6 == 0 or (x + (row % 2) * 6) % 12 == 0:
                tone = STONE[3]
            px[x, y] = c(STONE[0] if y == GROUND - 26 else tone)
    d.rectangle((36, GROUND - 30, 92, GROUND - 26), fill=c(STONE[0]))
    d.line([(36, GROUND - 26), (92, GROUND - 26)], fill=c(STONE[2]))
    for x in (40, 86):
        d.rectangle((x, GROUND - 62, x + 3, GROUND - 30), fill=c(WOOD[2]))
        d.line([(x, GROUND - 62), (x, GROUND - 30)], fill=c(WOOD[0]))
    d.polygon([(34, GROUND - 60), (64, GROUND - 74), (94, GROUND - 60)], fill=c(WOOD[1]))       # the little roof
    d.line([(34, GROUND - 60), (64, GROUND - 74)], fill=c(WOOD[0]))
    d.line([(34, GROUND - 60), (94, GROUND - 60)], fill=c(WOOD[3]))
    d.rectangle((44, GROUND - 52, 86, GROUND - 49), fill=c(WOOD[3]))                            # windlass
    d.line([(64, GROUND - 49), (64, GROUND - 38)], fill=c((200, 184, 140)))
    d.polygon([(59, GROUND - 38), (69, GROUND - 38), (68, GROUND - 31), (60, GROUND - 31)], fill=c(TIN[1]))
    d.line([(59, GROUND - 38), (69, GROUND - 38)], fill=c(TIN[0]))
    grass(d, 30, 100, rng)


def screen(cell, rng):
    """What's left of a picture-house screen: torn silver cloth on a frame, a row of seats."""
    d = ImageDraw.Draw(cell)
    d.rectangle((8, 20, 120, 84), fill=c((196, 198, 204)))
    px = cell.load()
    for y in range(20, 85):
        for x in range(8, 121):
            v = (x - 8) / 112 * 0.5 + (y - 20) / 64 * 0.5
            px[x, y] = c((226, 228, 232) if v < 0.3 else (200, 202, 210) if v < 0.65 else (170, 174, 188))
    d.polygon([(84, 20), (120, 20), (120, 58), (104, 44), (98, 30)], fill=(0, 0, 0, 0))          # a corner torn away
    d.polygon([(98, 30), (104, 44), (100, 58), (94, 40)], fill=c((150, 154, 170)))               # the flap hanging
    d.line([(30, 50), (46, 70), (44, 84)], fill=c((120, 122, 136)))                              # a rip
    for x0, y0, w, h in ((54, 34, 10, 7), (20, 28, 8, 6)):
        d.ellipse((x0, y0, x0 + w, y0 + h), fill=c((176, 166, 150)))                             # water stains
    d.rectangle((4, 16, 124, 20), fill=c(WOOD[2]))                                               # the frame
    d.line([(4, 16), (124, 16)], fill=c(WOOD[0]))
    for x in (4, 120):
        d.rectangle((x, 16, x + 4, GROUND), fill=c(WOOD[2]))
        d.line([(x, 16), (x, GROUND)], fill=c(WOOD[0]))
    d.rectangle((8, 84, 120, 86), fill=c(WOOD[3]))
    for x in range(18, 108, 16):                                                                 # seat backs
        d.rounded_rectangle((x, GROUND - 22, x + 12, GROUND), 3, fill=c((126, 50, 54)))
        d.line([(x + 2, GROUND - 21), (x + 10, GROUND - 21)], fill=c((176, 84, 80)))
        d.rectangle((x, GROUND - 6, x + 12, GROUND), fill=c((84, 36, 44)))


def barrels(cell, rng):
    """Barrels and crates stacked for sale or for shipping."""
    d = ImageDraw.Draw(cell)
    px = cell.load()
    for x0, top in ((22, GROUND - 40), (52, GROUND - 40)):
        for y in range(top, GROUND + 1):
            bulge = round(math.sin((y - top) / 40 * math.pi) * 3)
            for x in range(x0 - bulge, x0 + 24 + bulge + 1):
                t = (x - (x0 - bulge)) / (24 + bulge * 2)
                tone = WOOD[0] if t < 0.18 else WOOD[1] if t < 0.6 else WOOD[2]
                if (x - x0) % 5 == 4:
                    tone = WOOD[3]
                px[x, y] = c(tone)
        for y in (top + 6, GROUND - 6):
            bulge = round(math.sin((y - top) / 40 * math.pi) * 3)
            d.line([(x0 - bulge, y), (x0 + 24 + bulge, y)], fill=c(TIN[3]), width=2)
            d.point((x0 - bulge + 2, y), fill=c(TIN[0]))
        d.ellipse((x0, top - 3, x0 + 24, top + 3), fill=c(WOOD[2]))
        d.arc((x0, top - 3, x0 + 24, top + 3), 180, 360, fill=c(WOOD[0]))
    for x0, y0, w, h in ((82, GROUND - 26, 28, 26), (86, GROUND - 46, 22, 20), (36, GROUND - 58, 22, 16)):
        planks(d, (x0, y0, x0 + w, y0 + h), WOOD, across=True, gap=6, rng=rng)
        d.rectangle((x0, y0, x0 + w, y0 + h), outline=c(WOOD[3]))
        d.line([(x0, y0), (x0 + w, y0 + h)], fill=c(WOOD[3]))
        d.line([(x0, y0), (x0 + w, y0)], fill=c(WOOD[0]))


def stall(cell, rng):
    """A market stall: a striped cloth roof on poles over a table of goods."""
    d = ImageDraw.Draw(cell)
    for x in (18, 108):
        d.rectangle((x, 34, x + 2, GROUND), fill=c(WOOD[2]))
        d.line([(x, 34), (x, GROUND)], fill=c(WOOD[0]))
    for x in range(10, 119):
        sag = round(math.sin((x - 10) / 108 * math.pi) * 5)
        stripe = ((x - 10) // 12) % 2
        for y in range(26 + sag, 40 + sag):
            base = (72, 132, 142) if stripe else (232, 224, 200)
            d.point((x, y), fill=c(base if y < 36 + sag else tuple(int(v * 0.78) for v in base)))
        if (x - 10) % 12 < 6:
            d.line([(x, 40 + sag), (x, 44 + sag)], fill=c((232, 224, 200)))            # a scalloped edge
    d.rectangle((14, GROUND - 34, 114, GROUND - 30), fill=c(WOOD[0]))
    d.rectangle((14, GROUND - 30, 114, GROUND - 28), fill=c(WOOD[3]))
    planks(d, (18, GROUND - 28, 110, GROUND), WOOD, gap=8, rng=rng)
    for x, color in ((24, (200, 90, 70)), (38, (216, 180, 84)), (52, (132, 70, 150)), (66, (120, 160, 90)), (80, (200, 90, 70))):
        for dx, dy in ((0, 0), (5, 0), (2, -4)):                                         # heaps of produce
            d.ellipse((x + dx, GROUND - 40 + dy, x + dx + 5, GROUND - 35 + dy), fill=c(color))
            d.point((x + dx + 1, GROUND - 39 + dy), fill=c(tuple(min(v + 50, 255) for v in color)))
    d.rectangle((94, GROUND - 46, 108, GROUND - 35), fill=c(TIN[1]))                     # scales
    d.line([(94, GROUND - 46), (108, GROUND - 46)], fill=c(TIN[0]))


def bunting(cell, rng):
    """Two poles with a string of little flags between them, for a speech or a fair."""
    d = ImageDraw.Draw(cell)
    for x in (8, 118):
        d.rectangle((x, 10, x + 2, GROUND), fill=c(WOOD[2]))
        d.line([(x, 10), (x, GROUND)], fill=c(WOOD[0]))
    for x in range(10, 119):
        sag = round(math.sin((x - 10) / 108 * math.pi) * 12)
        d.point((x, 14 + sag), fill=c((90, 80, 70)))
        if (x - 12) % 12 == 0 and x < 112:
            color = ((196, 60, 52), (236, 228, 208), (176, 130, 80))[((x - 12) // 12) % 3]
            sag2 = round(math.sin((x + 8 - 10) / 108 * math.pi) * 12)
            d.polygon([(x, 15 + sag), (x + 8, 15 + sag2), (x + 4, 26 + (sag + sag2) // 2)], fill=c(color))


PROPS = [tree, table, tent, shack, house, windmill, sandbags, well, screen, barrels, stall, bunting]


def main():
    sheet = Image.new('RGBA', (SIZE, SIZE * len(PROPS)), (0, 0, 0, 0))
    for index, prop in enumerate(PROPS):
        cell = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
        prop(cell, random.Random(100 + index))
        outline(cell)
        sheet.paste(cell, (0, index * SIZE))
    sheet.save(os.path.join(IMG_OUT, 'props_hd.png'))
    print('Prop art written to web/assets/img/')


if __name__ == '__main__':
    main()
