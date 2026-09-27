"""
Paints the overworld map of the route in the style of the classic Fallout world map: dark
brown shaded relief under a faint survey grid, amber pictograms and ink, the NCR's
border in green and the Legion's in red, and a frame of ruler ticks.

    web/assets/img/map.png     the map, 400x150, drawn at twice that size in the game
    web/data/map_route.js      where each stop sits on the map, and the road between them
                               as a line of points (the game moves the caravan along it)

Run it from the project folder:

    python tools/make_map_art.py

The stops are placed in STOPS below, in trail order (the same order as web/data/trail.js).
Move one and run this again to redraw the map and the road with it.
"""

import json
import math
import os
import random

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
IMG_OUT = os.path.join(ROOT, 'web', 'assets', 'img')
DATA_OUT = os.path.join(ROOT, 'web', 'data')

W, H = 400, 150                 # the whole map, parchment and all
MARGIN = 8                      # the frame around the land
BORDER_X = 248                  # California / Nevada

# Every stop, in trail order: its name (as in trail.js), where it sits, and what's drawn there
STOPS = [
    ('Shady Sands', (46, 38), 'farms'),
    ('Necropolis', (70, 102), 'ruins'),
    ('The Hub', (130, 114), 'walls'),
    ('Baker', (192, 102), 'thermometer'),
    ('Mojave Outpost', (240, 82), 'statues'),
    ('Novac', (282, 114), 'dinosaur'),
    ('Primm', (278, 68), 'coaster'),
    ('Goodsprings', (300, 40), 'village'),
    ('Sloan', (330, 64), 'quarry'),
    ('New Vegas', (362, 32), 'strip'),
]

# Which side of its marker each stop's name goes on (the pictogram sits above it)
LABELS = {'Shady Sands': 'left', 'Necropolis': 'left', 'The Hub': 'below', 'Baker': 'below', 'Mojave Outpost': 'below',
          'Novac': 'right', 'Primm': 'left', 'Goodsprings': 'right', 'Sloan': 'right', 'New Vegas': 'left'}

# Bends in the road between stops, so it winds through the valleys
BENDS = {
    0: [(52, 62), (62, 84)],
    1: [(92, 112), (112, 118)],
    2: [(152, 116), (174, 106)],
    3: [(212, 96), (228, 88)],
    4: [(258, 90), (272, 104)],
    5: [(290, 100), (286, 80)],
    6: [(286, 54)],
    7: [(314, 44), (324, 54)],
    8: [(340, 50), (352, 40)],
}

BAYER4 = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)


# ---- Noise ----------------------------------------------------------------------------------

def value_noise(width, height, cell, seed):
    rng = random.Random(seed)
    gw, gh = width // cell + 2, height // cell + 2
    grid = [[rng.random() for _ in range(gw)] for _ in range(gh)]

    def smooth(t):
        return t * t * (3 - 2 * t)

    out = [[0.0] * width for _ in range(height)]
    for y in range(height):
        gy, fy = divmod(y / cell, 1)
        gy = int(gy)
        sy = smooth(fy)
        for x in range(width):
            gx, fx = divmod(x / cell, 1)
            gx = int(gx)
            sx = smooth(fx)
            top = grid[gy][gx] * (1 - sx) + grid[gy][gx + 1] * sx
            bottom = grid[gy + 1][gx] * (1 - sx) + grid[gy + 1][gx + 1] * sx
            out[y][x] = top * (1 - sy) + bottom * sy
    return out


def fractal(width, height, seed, cells=(40, 18, 8, 4), weights=(0.5, 0.28, 0.15, 0.07)):
    layers = [value_noise(width, height, c, seed + i) for i, c in enumerate(cells)]
    return [[sum(layer[y][x] * w for layer, w in zip(layers, weights)) for x in range(width)] for y in range(height)]


# ---- The road -------------------------------------------------------------------------------

def catmull_rom(points, steps=16):
    """A smooth curve through the points."""
    curve = []
    padded = [points[0]] + points + [points[-1]]
    for i in range(1, len(padded) - 2):
        p0, p1, p2, p3 = padded[i - 1], padded[i], padded[i + 1], padded[i + 2]
        for s in range(steps):
            t = s / steps
            t2, t3 = t * t, t * t * t
            curve.append(tuple(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                      + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in range(2)))
    curve.append(points[-1])
    return curve


def route():
    """The road as one list of points, and the index of each stop in it."""
    points, stops = [], []
    for index, (_, position, _) in enumerate(STOPS):
        stops.append(len(points))
        points.append(position)
        points.extend(BENDS.get(index, []))
    # Smooth it, keeping track of where each stop lands
    curve, stop_index = [], []
    marks = set(stops)
    padded = [points[0]] + points + [points[-1]]
    for i in range(len(points) - 1):
        if i in marks:
            stop_index.append(len(curve))
        p0, p1, p2, p3 = padded[i], padded[i + 1], padded[i + 2], padded[i + 3]
        for s in range(12):
            t = s / 12
            t2, t3 = t * t, t * t * t
            curve.append(tuple(round(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                            + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3), 1) for k in range(2)))
    stop_index.append(len(curve))
    curve.append(tuple(float(v) for v in points[-1]))
    return curve, stop_index


def distance_to_road(x, y, road):
    return min((x - rx) ** 2 + (y - ry) ** 2 for rx, ry in road) ** 0.5


# ---- The land -------------------------------------------------------------------------------

# Mountain ranges as ridge lines: points and height
RANGES = [
    ([(12, 8), (20, 40), (14, 78), (20, 120)], 0.55),           # the coast ranges, west of Shady Sands
    ([(96, 20), (110, 60), (100, 84)], 0.5),                    # the Tehachapis, between the farms and the ruins
    ([(150, 70), (170, 60), (206, 54)], 0.42),                  # hills north of the Hub
    ([(160, 136), (200, 132), (230, 128)], 0.4),
    ([(236, 20), (246, 46), (256, 62)], 0.6),                   # the Clark Mountains, over the border
    ([(300, 88), (316, 100), (320, 128)], 0.45),                # the McCulloughs
    ([(318, 10), (326, 26), (340, 30)], 0.35),
    ([(376, 70), (384, 100), (380, 130)], 0.5),                 # the River Mountains, east of Vegas
]

LAKES = [((200, 80), 16, 5), ((274, 88), 10, 4), ((150, 132), 12, 3)]   # Soda Lake, Ivanpah, a salt flat

# The classic Fallout map: dark brown relief, amber ink
DARK = (30, 23, 16)
RELIEF = [(44, 34, 24), (58, 45, 31), (74, 57, 39), (92, 71, 48), (112, 87, 59)]
AMBER = (242, 176, 84)
AMBER_DIM = (170, 122, 62)
ROAD = (196, 164, 112)
NCR_GREEN = (112, 164, 72)
LEGION_RED = (178, 54, 40)


def ridge_height(x, y):
    height = 0.0
    for line, peak in RANGES:
        best = 1e9
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - (x0 + dx * t), y - (y0 + dy * t)))
        height = max(height, peak * math.exp(-(best / 10) ** 1.6))
    return height


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def heights(width, height, road):
    base = fractal(width, height, 3)
    rugged = fractal(width, height, 13, cells=(9, 5, 3), weights=(0.5, 0.3, 0.2))
    out = [[0.0] * width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            h = base[y][x] * 0.4 + ridge_height(x, y) * (0.55 + 0.9 * rugged[y][x])
            d = distance_to_road(x, y, road)
            if d < 10:
                h *= 0.55 + 0.45 * d / 10                    # the road keeps to the valleys
            out[y][x] = h
    return out


def paint_relief(width, height, h):
    """Shaded relief in a few browns, lit from the northwest, like an old survey map."""
    land = Image.new('RGBA', (width, height))
    px = land.load()
    for y in range(height):
        for x in range(width):
            level = min(h[y][x] / 0.7, 1) * 2.2
            if 0 < x < width - 1 and 0 < y < height - 1:
                level += max(-1.6, min(1.8, (h[y - 1][x - 1] - h[y + 1][x + 1]) * -26))
            level += (BAYER4[(y % 4) * 4 + x % 4] / 16 - 0.5) * 0.45
            px[x, y] = RELIEF[max(0, min(len(RELIEF) - 1, round(level + 1)))] + (255,)
    return land


def line(draw, points, color, width=1, dash=None):
    if dash is None:
        draw.line(points, fill=color, width=width)
        return
    on, off = dash
    travelled = 0.0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        steps = max(int(length), 1)
        for s in range(steps):
            if (travelled + s) % (on + off) < on:
                t = s / steps
                draw.point((round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)), fill=color)
        travelled += steps


def paint_map_marks(land, road):
    draw = ImageDraw.Draw(land)
    lw, lh = land.size

    # A faint survey grid
    grid = mix(RELIEF[1], AMBER, 0.14)
    for x in range(0, lw, 24):
        line(draw, [(x, 0), (x, lh)], grid, dash=(1, 1))
    for y in range(0, lh, 24):
        line(draw, [(0, y), (lw, y)], grid, dash=(1, 1))

    # Dry lakes: dark flats ringed in faint ink
    for (cx, cy), rx, ry in LAKES:
        draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=DARK, outline=mix(DARK, AMBER, 0.35))

    # The Colorado, winding down the far east
    river = [(378, 0), (372, 30), (378, 58), (370, 90), (376, 118), (372, lh)]
    line(draw, river, (112, 120, 110), width=2)

    # Old highways leading off the map, faint
    for path in ([(46, 38), (30, 18), (10, 4)], [(130, 114), (126, 130), (120, lh)], [(46, 38), (70, 10), (88, 0)],
                 [(282, 114), (300, 126), (330, lh)], [(362, 32), (376, 20), (lw, 12)], [(192, 102), (210, 128), (214, lh)]):
        line(draw, path, mix(RELIEF[2], ROAD, 0.45), dash=(2, 1))

    # Borders: the NCR's, green, round California and its Mojave outposts; the Legion's,
    # red, across the river
    ncr = [(214, 0), (226, 22), (232, 60), (256, 96), (300, 108), (340, 104), (356, 80), (368, 50), (366, 0)]
    line(draw, ncr, NCR_GREEN, dash=(3, 2))
    legion = [(lw - 4, 0), (lw - 6, 40), (lw - 3, 80), (lw - 5, lh)]
    line(draw, legion, LEGION_RED, dash=(3, 2))

    # The state line
    line(draw, [(BORDER_X, 0), (BORDER_X, lh)], mix(RELIEF[2], AMBER, 0.3), dash=(1, 3))

    # Interstate 15, in pale ink
    for (x0, y0), (x1, y1) in zip(road, road[1:]):
        draw.line([(x0, y0), (x1, y1)], fill=ROAD, width=1)


def glyph(draw, points, fill=AMBER):
    draw.polygon(points, fill=fill)


def paint_icons(land):
    """An amber pictogram at every stop, in the old map's style."""
    draw = ImageDraw.Draw(land)
    a = AMBER
    for name, (x, y), kind in STOPS:
        x, y = x, y - 6                                     # icons sit just above the road
        if kind == 'farms':
            # A walled town: houses and a water tower
            draw.rectangle((x - 6, y - 1, x + 5, y + 2), fill=a)
            for dx in (-5, -1, 3):
                glyph(draw, [(dx + x - 1, y - 1), (dx + x + 1, y - 3), (dx + x + 3, y - 1)])
            draw.rectangle((x + 5, y - 6, x + 7, y - 4), fill=a)
            draw.line([(x + 6, y - 4), (x + 6, y + 2)], fill=a)
        elif kind == 'ruins':
            for dx, top in ((-5, -3), (-2, -6), (1, -4), (4, -2)):
                draw.rectangle((x + dx, y + top, x + dx + 1, y + 2), fill=a)
            draw.point((x - 1, y - 7), fill=a)
        elif kind == 'walls':
            draw.rectangle((x - 6, y - 3, x + 6, y + 2), outline=a)
            draw.rectangle((x - 3, y - 1, x + 3, y + 2), fill=a)
            draw.rectangle((x - 1, y - 7, x + 1, y - 3), fill=a)
        elif kind == 'thermometer':
            draw.rectangle((x, y - 7, x + 1, y + 1), fill=a)
            draw.ellipse((x - 1, y, x + 2, y + 3), fill=a)
            draw.rectangle((x - 5, y - 1, x - 2, y + 2), fill=a)
        elif kind == 'statues':
            for dx in (-4, 3):
                draw.rectangle((x + dx, y - 5, x + dx + 1, y + 2), fill=a)
                draw.point((x + dx, y - 6), fill=a)
                draw.point((x + dx + 1, y - 6), fill=a)
            draw.line([(x - 2, y - 3), (x + 2, y - 3)], fill=a)
        elif kind == 'dinosaur':
            glyph(draw, [(x - 5, y + 2), (x - 2, y - 2), (x + 1, y - 3), (x + 3, y - 7), (x + 5, y - 7), (x + 4, y - 4),
                         (x + 3, y + 2), (x + 1, y + 2), (x + 1, y), (x - 2, y + 2)])
        elif kind == 'coaster':
            draw.arc((x - 5, y - 6, x + 1, y), 180, 360, fill=a)
            draw.arc((x, y - 4, x + 6, y + 2), 180, 360, fill=a)
            draw.rectangle((x - 6, y + 1, x + 6, y + 2), fill=a)
        elif kind == 'village':
            glyph(draw, [(x - 4, y - 1), (x, y - 5), (x + 4, y - 1)])
            draw.rectangle((x - 3, y - 1, x + 3, y + 2), fill=a)
            draw.point((x, y + 1), fill=DARK)
        elif kind == 'quarry':
            draw.line([(x - 4, y + 2), (x + 3, y - 5)], fill=a)
            draw.arc((x - 2, y - 7, x + 6, y - 1), 200, 340, fill=a)
            draw.line([(x - 4, y + 2), (x + 3, y - 5)], fill=a, width=2)
        elif kind == 'strip':
            # The Strip's skyline, the Lucky 38 over everything
            for dx, top in ((-7, -3), (-4, -5), (2, -4), (5, -2)):
                draw.rectangle((x + dx, y + top, x + dx + 1, y + 2), fill=a)
            draw.rectangle((x - 1, y - 9, x + 1, y + 2), fill=a)
            draw.ellipse((x - 2, y - 12, x + 2, y - 8), fill=a)
            draw.point((x, y - 13), fill=a)


def paint_emblems(land):
    """The factions' emblems: the NCR's two-headed bear, and the Legion's bull."""
    draw = ImageDraw.Draw(land)
    # The bear, walking left, two heads, in the NCR's box
    bx, by = 150, 20
    glyph(draw, [(bx - 6, by + 3), (bx - 5, by - 1), (bx - 2, by - 3), (bx + 4, by - 3), (bx + 6, by), (bx + 6, by + 3),
                 (bx + 4, by + 3), (bx + 4, by + 1), (bx - 3, by + 1), (bx - 3, by + 3)], fill=AMBER_DIM)
    draw.ellipse((bx - 9, by - 3, bx - 5, by + 1), fill=AMBER_DIM)
    draw.ellipse((bx - 8, by - 5, bx - 4, by - 1), fill=AMBER_DIM)
    # The bull, over the river
    ux, uy = 358, 128
    glyph(draw, [(ux - 5, uy + 3), (ux - 4, uy - 1), (ux + 3, uy - 2), (ux + 5, uy - 4), (ux + 6, uy), (ux + 4, uy + 3),
                 (ux + 3, uy + 1), (ux - 3, uy + 1)], fill=mix(LEGION_RED, AMBER, 0.3))
    draw.line([(ux + 4, uy - 4), (ux + 3, uy - 6)], fill=mix(LEGION_RED, AMBER, 0.3))
    draw.line([(ux + 6, uy - 4), (ux + 7, uy - 6)], fill=mix(LEGION_RED, AMBER, 0.3))


# ---- The frame --------------------------------------------------------------------------------

def frame(land):
    """The land in a dark frame with ruler ticks down every side, like the old map."""
    sheet = Image.new('RGBA', (W, H), DARK + (255,))
    sheet.alpha_composite(land, (MARGIN, MARGIN))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((MARGIN - 1, MARGIN - 1, W - MARGIN, H - MARGIN), outline=AMBER_DIM)
    # Long dashes along the top and bottom, short ticks down the sides
    for x in range(2, W - 2, 12):
        draw.rectangle((x, 2, x + 6, 4), fill=AMBER)
        draw.rectangle((x, H - 5, x + 6, H - 3), fill=AMBER)
    for y in range(MARGIN, H - MARGIN, 5):
        long = (y - MARGIN) % 25 == 0
        draw.line([(2, y), (4 + (2 if long else 0), y)], fill=AMBER if long else AMBER_DIM)
        draw.line([(W - 3 - (2 if long else 0), y), (W - 3, y)], fill=AMBER if long else AMBER_DIM)
    return sheet


def main():
    road, stop_index = route()
    lw, lh = W - 2 * MARGIN, H - 2 * MARGIN
    h = heights(lw, lh, road)
    land = paint_relief(lw, lh, h)
    paint_map_marks(land, road)
    paint_emblems(land)
    paint_icons(land)
    sheet = frame(land)
    sheet.save(os.path.join(IMG_OUT, 'map.png'))

    # Where things are on the map, for the game (the land sits MARGIN in from the edge)
    data = {
        'width': W, 'height': H,
        'road': [[round(x + MARGIN, 1), round(y + MARGIN, 1)] for x, y in road],
        'stops': [{'name': name, 'x': x + MARGIN, 'y': y + MARGIN, 'road': index, 'label': LABELS.get(name, 'above')}
                  for (name, (x, y), _), index in zip(STOPS, stop_index)],
        'regions': [
            {'name': 'NEW CALIFORNIA REPUBLIC', 'x': 150 + MARGIN, 'y': 32 + MARGIN, 'box': True},
            {'name': 'MOJAVE', 'x': 272 + MARGIN, 'y': 12 + MARGIN},
            {'name': "CAESAR'S LEGION", 'x': 290 + MARGIN, 'y': 132 + MARGIN, 'color': 'legion'},
        ],
    }
    with open(os.path.join(DATA_OUT, 'map_route.js'), 'w') as out:
        out.write('// Made by tools/make_map_art.py: where the stops and the road are on the map.\n')
        out.write('// Change them there (STOPS and BENDS) and run it again, rather than here.\n\n')
        out.write('export const map = ' + json.dumps(data, separators=(',', ':')) + ';\n')
    print('Map written to web/assets/img/map.png and web/data/map_route.js')


if __name__ == '__main__':
    main()
