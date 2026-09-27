"""
Paints the overworld map of the route: an old road map on torn parchment, the land
seen from above with its ranges, dry lakes and farms, a little town at every stop, and
Interstate 15 winding from Shady Sands to New Vegas.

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
MARGIN = 10                     # parchment around the land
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

# Which side of its marker each stop's name goes on, where the default (above) would crowd
LABELS = {'Necropolis': 'left', 'The Hub': 'below', 'Baker': 'below', 'Mojave Outpost': 'above',
          'Novac': 'right', 'Primm': 'left', 'Goodsprings': 'above', 'Sloan': 'right', 'New Vegas': 'left'}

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


def paint_land(road):
    lw, lh = W - 2 * MARGIN, H - 2 * MARGIN
    base = fractal(lw, lh, 3)
    grain = value_noise(lw, lh, 3, 9)
    rugged = fractal(lw, lh, 13, cells=(9, 5, 3), weights=(0.5, 0.3, 0.2))
    growth = fractal(lw, lh, 17, cells=(30, 12), weights=(0.7, 0.3))
    height = [[0.0] * lw for _ in range(lh)]
    for y in range(lh):
        for x in range(lw):
            ridge = ridge_height(x, y)
            h = base[y][x] * 0.4 + ridge * (0.55 + 0.9 * rugged[y][x])
            d = distance_to_road(x, y, road)
            if d < 10:
                h *= 0.55 + 0.45 * d / 10                    # the road keeps to the valleys
            height[y][x] = h

    land = Image.new('RGBA', (lw, lh))
    px = land.load()
    for y in range(lh):
        for x in range(lw):
            h = height[y][x]
            mojave = min(max((x - BORDER_X + 20) / 40, 0), 1)
            sand = mix((198, 172, 124), (220, 192, 148), mojave)
            # Scrubby flats where a little more rain falls: olive in California, dusty in the Mojave
            green = max(0.0, growth[y][x] - 0.45) * 2.2
            sand = mix(sand, mix((150, 150, 96), (184, 168, 118), mojave), min(green, 0.7))
            scrub = mix((160, 146, 100), (190, 160, 118), mojave)
            rock = mix((146, 120, 100), (176, 120, 94), mojave)
            high = mix((112, 96, 88), (140, 94, 80), mojave)
            if h < 0.3:
                color = mix(sand, scrub, h / 0.3 * 0.6)
            elif h < 0.45:
                color = mix(scrub, rock, (h - 0.3) / 0.15)
            else:
                color = mix(rock, high, min((h - 0.45) / 0.2, 1))
            # Light from the northwest: slopes facing it brighten, the others fall into shade
            if 0 < x < lw - 1 and 0 < y < lh - 1:
                slope = (height[y - 1][x - 1] - height[y + 1][x + 1]) * 9
                light = max(-0.4, min(0.3, -slope))
                # In bands, like painted pixel art, with a dither where they meet
                threshold = BAYER4[(y % 4) * 4 + x % 4] / 16 - 0.5
                light = round((light + threshold * 0.1) / 0.12) * 0.12
                color = tuple(max(0, min(255, int(c * (1 + light)))) for c in color)
            # A little grain in the sand
            color = tuple(max(0, min(255, int(c * (0.96 + grain[y][x] * 0.08)))) for c in color)
            px[x, y] = color + (255,)
    return land, height


def paint_features(land, height, road):
    draw = ImageDraw.Draw(land)
    rng = random.Random(21)
    lw, lh = land.size

    # Dry lake beds: pale, cracked, with a darker rim
    for (cx, cy), rx, ry in LAKES:
        draw.ellipse((cx - rx - 1, cy - ry - 1, cx + rx + 1, cy + ry + 1), fill=(186, 170, 140))
        draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(236, 226, 204))
        for _ in range(rx):
            x = cx + rng.randint(-rx + 2, rx - 2)
            y = cy + rng.randint(-ry + 1, ry - 1)
            draw.line([(x, y), (x + rng.choice((-2, 2)), y + 1)], fill=(210, 198, 172))

    # NCR farmland around Shady Sands: a patchwork of fields, and trees along the edges
    fields = [(24, 22, 40, 32), (42, 18, 60, 28), (58, 28, 76, 40), (26, 44, 40, 58), (60, 44, 78, 54), (40, 56, 56, 66)]
    colors = [(170, 176, 72), (206, 184, 74), (130, 150, 64), (196, 170, 70), (150, 162, 70), (214, 196, 96)]
    for (x0, y0, x1, y1), color in zip(fields, colors):
        draw.rectangle((x0, y0, x1, y1), fill=color)
        for y in range(y0, y1 + 1, 2):
            draw.line([(x0, y), (x1, y)], fill=tuple(int(c * 0.88) for c in color))
        draw.rectangle((x0, y0, x1, y1), outline=tuple(int(c * 0.7) for c in color))
    for _ in range(26):
        x, y = rng.randint(18, 84), rng.randint(14, 70)
        if 0 <= x < lw and 0 <= y < lh:
            draw.ellipse((x - 2, y - 2, x + 1, y + 1), fill=(74, 104, 52))
            draw.point((x - 1, y - 1), fill=(110, 140, 70))

    # Scrub and Joshua trees across the desert
    for _ in range(260):
        x, y = rng.randint(2, lw - 3), rng.randint(2, lh - 3)
        if height[y][x] > 0.42 or distance_to_road(x, y, road) < 3:
            continue
        if x < 90 and y < 72:
            continue
        joshua = x > BORDER_X - 30 and rng.random() < 0.4
        if joshua:
            draw.line([(x, y), (x, y - 2)], fill=(92, 80, 58))
            draw.point((x - 1, y - 3), fill=(98, 120, 64))
            draw.point((x + 1, y - 2), fill=(98, 120, 64))
        else:
            draw.point((x, y), fill=(136, 128, 76))
            draw.point((x + 1, y), fill=(116, 110, 64))

    # The state line, dashed
    for y in range(0, lh, 4):
        draw.line([(BORDER_X, y), (BORDER_X, y + 1)], fill=(120, 92, 72))

    # Interstate 15: an old grey road with a pale edge
    for (x0, y0), (x1, y1) in zip(road, road[1:]):
        draw.line([(x0 + 0.5, y0 + 0.8), (x1 + 0.5, y1 + 0.8)], fill=(150, 130, 104), width=2)
    for (x0, y0), (x1, y1) in zip(road, road[1:]):
        draw.line([(x0, y0), (x1, y1)], fill=(108, 100, 96), width=2)


def house(draw, x, y, wall=(222, 214, 196), roof=(150, 96, 64)):
    draw.rectangle((x, y, x + 3, y + 2), fill=wall)
    draw.rectangle((x + 3, y, x + 3, y + 2), fill=tuple(int(c * 0.8) for c in wall))
    draw.line([(x - 1, y - 1), (x + 4, y - 1)], fill=roof)
    draw.point((x + 1, y + 1), fill=(60, 50, 46))


def paint_stops(land):
    draw = ImageDraw.Draw(land)
    rng = random.Random(5)
    for name, (x, y), kind in STOPS:
        if kind == 'farms':
            # A walled town: adobe houses in a ring of wall, a water tower
            draw.ellipse((x - 9, y - 7, x + 9, y + 6), outline=(140, 112, 84))
            for dx, dy in ((-6, -3), (-1, -5), (4, -3), (-4, 1), (2, 1), (6, -1)):
                house(draw, x + dx, y + dy, (224, 204, 168), (160, 90, 60))
            draw.line([(x + 8, y - 8), (x + 8, y - 4)], fill=(96, 84, 70))
            draw.rectangle((x + 6, y - 11, x + 10, y - 8), fill=(170, 150, 120))
        elif kind == 'ruins':
            for dx, dy, h in ((-6, 0, 4), (-2, -2, 7), (2, -1, 5), (6, 1, 3)):
                draw.rectangle((x + dx, y + dy - h, x + dx + 2, y + dy), fill=(150, 142, 136))
                draw.line([(x + dx + 2, y + dy - h), (x + dx + 2, y + dy)], fill=(112, 104, 100))
                draw.point((x + dx + 1, y + dy - h + 1), fill=(60, 56, 56))
            draw.ellipse((x - 3, y - 4, x + 3, y + 1), outline=(120, 150, 90))           # the vault's glow, long gone
        elif kind == 'walls':
            draw.rectangle((x - 9, y - 7, x + 9, y + 5), outline=(128, 100, 76))
            for dx, dy in ((-6, -4), (-1, -4), (4, -4), (-6, 0), (-1, 0), (4, 0)):
                house(draw, x + dx, y + dy, (206, 190, 160), (120, 110, 104))
            draw.rectangle((x - 1, y - 11, x + 1, y - 7), fill=(170, 160, 150))           # the old water tower
        elif kind == 'thermometer':
            for dx in (-5, -1, 4):
                house(draw, x + dx, y, (196, 184, 164), (110, 100, 96))
            draw.rectangle((x + 8, y - 10, x + 9, y + 2), fill=(236, 232, 224))
            draw.line([(x + 8, y - 4), (x + 8, y + 2)], fill=(200, 60, 50))
        elif kind == 'statues':
            for dx in (-4, 4):
                draw.rectangle((x + dx - 1, y - 8, x + dx + 1, y + 1), fill=(176, 170, 160))
                draw.point((x + dx, y - 9), fill=(176, 170, 160))
            draw.line([(x - 3, y - 5), (x + 3, y - 5)], fill=(176, 170, 160))            # shaking hands
            house(draw, x - 8, y + 2, (190, 180, 150), (90, 110, 70))
            house(draw, x + 5, y + 2, (190, 180, 150), (90, 110, 70))
        elif kind == 'dinosaur':
            house(draw, x - 6, y, (212, 196, 170), (170, 80, 60))
            house(draw, x - 1, y, (212, 196, 170), (170, 80, 60))
            draw.polygon([(x + 4, y + 3), (x + 6, y - 5), (x + 9, y - 8), (x + 11, y - 7), (x + 8, y - 4), (x + 9, y + 3)],
                         fill=(96, 150, 84))
            draw.point((x + 10, y - 7), fill=(240, 230, 120))
        elif kind == 'coaster':
            for dx, dy in ((-6, 0), (-1, -1), (4, 0)):
                house(draw, x + dx, y + dy, (220, 206, 180), (140, 70, 60))
            for i in range(14):
                cx = x - 7 + i
                draw.point((cx, y - 6 - round(3 * math.sin(i * 0.7))), fill=(170, 64, 54))
        elif kind == 'village':
            for dx, dy in ((-5, 0), (0, -2), (4, 1)):
                house(draw, x + dx, y + dy, (206, 184, 150), (120, 80, 58))
            draw.ellipse((x + 7, y - 3, x + 10, y), fill=(90, 116, 64))
        elif kind == 'quarry':
            draw.ellipse((x - 7, y - 4, x + 7, y + 4), fill=(186, 172, 150))
            for r in (5, 3):
                draw.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), outline=(150, 138, 120))
            house(draw, x + 8, y - 1, (190, 176, 150), (110, 100, 96))
        elif kind == 'strip':
            # The Strip behind its wall, the Lucky 38 over everything, lights on
            draw.rectangle((x - 12, y - 4, x + 12, y + 7), outline=(140, 116, 96))
            for dx, dy, h in ((-9, 4, 5), (-5, 5, 7), (4, 5, 6), (8, 4, 4)):
                draw.rectangle((x + dx, y + dy - h, x + dx + 2, y + dy), fill=(200, 190, 176))
                draw.point((x + dx + 1, y + dy - h + 1), fill=(250, 210, 110))
            draw.rectangle((x - 1, y - 12, x + 1, y + 5), fill=(220, 214, 200))
            draw.ellipse((x - 3, y - 16, x + 3, y - 11), fill=(226, 220, 206))
            draw.line([(x, y - 19), (x, y - 16)], fill=(160, 150, 140))
            for _ in range(10):
                draw.point((x + rng.randint(-10, 10), y + rng.randint(-2, 6)), fill=rng.choice(((255, 214, 110), (255, 120, 170), (140, 220, 255))))


# ---- Parchment ------------------------------------------------------------------------------

def parchment(land):
    """The land laid on an old sheet of paper: torn edges, a clouded border where the map
    fades out, stains, and a pin in each corner."""
    sheet = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = sheet.load()
    edge = value_noise(W, H, 5, 31)
    fade = value_noise(W, H, 7, 33)
    stain = value_noise(W, H, 22, 35)
    paper = (232, 218, 186)
    lpx = land.load()

    for y in range(H):
        for x in range(W):
            # Distance in from the paper's torn outer edge
            inset = min(x, y, W - 1 - x, H - 1 - y) - edge[y][x] * 4
            if inset < 0:
                continue
            aged = 0.9 + stain[y][x] * 0.12
            color = tuple(int(c * aged) for c in paper)
            if inset < 2.2:
                color = tuple(int(c * 0.78) for c in color)                               # a darker, worn rim
            # The land, fading into the paper through a cloudy border
            lx, ly = x - MARGIN, y - MARGIN
            if 0 <= lx < land.width and 0 <= ly < land.height:
                depth = min(lx, ly, land.width - 1 - lx, land.height - 1 - ly) - fade[y][x] * 7 + 2
                if depth > 0:
                    # The land fades into the paper through a soft, cloudy edge, in two steps
                    t = min(depth / 3, 1)
                    land_color = lpx[lx, ly][:3]
                    color = land_color if t >= 0.67 else mix(color, land_color, 0.35 if t < 0.34 else 0.7)
            px[x, y] = color + (255,)

    draw = ImageDraw.Draw(sheet)
    for x, y in ((4, 4), (W - 6, 4), (4, H - 6), (W - 6, H - 6)):
        draw.ellipse((x, y, x + 2, y + 2), fill=(120, 116, 112))
        draw.point((x, y), fill=(200, 196, 190))

    # A compass rose in the corner, faded into the paper
    cx, cy = MARGIN + 18, H - MARGIN - 16
    ink = (120, 92, 70)
    draw.line([(cx, cy - 8), (cx, cy + 8)], fill=ink)
    draw.line([(cx - 8, cy), (cx + 8, cy)], fill=ink)
    draw.polygon([(cx, cy - 9), (cx - 2, cy - 3), (cx + 2, cy - 3)], fill=(160, 60, 50))
    draw.point((cx, cy), fill=(240, 230, 200))
    return sheet


def main():
    road, stop_index = route()
    land, height = paint_land(road)
    paint_features(land, height, road)
    paint_stops(land)
    sheet = parchment(land)
    sheet.save(os.path.join(IMG_OUT, 'map.png'))

    # Where things are on the map, for the game (the land sits MARGIN in from the edge)
    data = {
        'width': W, 'height': H,
        'road': [[round(x + MARGIN, 1), round(y + MARGIN, 1)] for x, y in road],
        'stops': [{'name': name, 'x': x + MARGIN, 'y': y + MARGIN, 'road': index, 'label': LABELS.get(name, 'above')}
                  for (name, (x, y), _), index in zip(STOPS, stop_index)],
        'regions': [{'name': 'NEW CALIFORNIA', 'x': 170, 'y': 18}, {'name': 'MOJAVE', 'x': 318, 'y': 134}],
    }
    with open(os.path.join(DATA_OUT, 'map_route.js'), 'w') as out:
        out.write('// Made by tools/make_map_art.py: where the stops and the road are on the map.\n')
        out.write('// Change them there (STOPS and BENDS) and run it again, rather than here.\n\n')
        out.write('export const map = ' + json.dumps(data, separators=(',', ':')) + ';\n')
    print('Map written to web/assets/img/map.png and web/data/map_route.js')


if __name__ == '__main__':
    main()
