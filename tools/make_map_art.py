"""
Paints the land for the map of the route, like the Pip-Boy world map in Fallout 3 and
New Vegas: a monochrome, satellite-like relief in the Pip-Boy's amber, bright ridges and dark
valleys, dry lakes, farm fields, the roads in pale lines and every town as a cluster of
little buildings. The game draws the markers, names and the caravan over it (web/js/map.js).

    web/assets/img/map.png     the land, 800x300 (twice the 400x150 the stops are placed on)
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
MARGIN = 0                      # the land fills the whole map
DETAIL = 2                      # the land is painted this many times finer than the map's grid
BORDER_X = 262                  # California / Nevada

# The map takes in the West from the Pacific to New Vegas, which sits at its east edge.
# Every stop, in trail order: its name (as in trail.js), where it sits, and its icon
STOPS = [
    ('Shady Sands', (150, 32), 'farms'),
    ('Junktown', (160, 58), 'gate'),
    ('Necropolis', (118, 94), 'ruins'),
    ('Dayglow', (108, 138), 'trefoil'),
    ('The Hub', (170, 118), 'walls'),
    ('Baker', (252, 104), 'thermometer'),
    ('Mojave Outpost', (282, 92), 'statues'),
    ('Nipton', (292, 118), 'flame'),
    ('Camp Searchlight', (316, 140), 'trefoil'),
    ('Novac', (348, 126), 'dinosaur'),
    ('Primm', (312, 94), 'coaster'),
    ('Goodsprings', (322, 66), 'village'),
    ('Sloan', (356, 80), 'quarry'),
    ('New Vegas', (386, 44), 'strip'),
]

# Which side of its icon each stop's name goes on
LABELS = {'Shady Sands': 'right', 'Junktown': 'right', 'Necropolis': 'left', 'Dayglow': 'right', 'The Hub': 'below',
          'Baker': 'below', 'Mojave Outpost': 'left', 'Nipton': 'below', 'Camp Searchlight': 'left', 'Novac': 'right',
          'Primm': 'below', 'Goodsprings': 'above', 'Sloan': 'below', 'New Vegas': 'below'}

# Places off the route, shown on the map for the lore: name, where, icon, and a line or two
PLACES = [
    ('Vault 13', (112, 24), 'vault', "Where it all started. The Vault Dweller came out of here to save it, and was thanked with exile."),
    ('Vault 15', (228, 20), 'vault', "Its survivors founded Shady Sands. Squatters and scavengers pick over it now."),
    ('Lost Hills', (70, 72), 'military', "The bunker of the Brotherhood of Steel, sealed tight. They don't answer the door."),
    ('Mariposa', (86, 50), 'military', "The old military base where the Master made his super mutants. Blown to rubble, officially."),
    ('The Boneyard', (72, 124), 'ruins', "What's left of Los Angeles. The Followers of the Apocalypse run a library there."),
    ('The Glow', (134, 138), 'crater', "West Tek's research lab, hit square by a bomb. The crater still glows at night, and the Brotherhood sends initiates down into it to prove themselves."),
    ('Death Valley', (244, 40), 'peaks', "Hotter than anywhere has a right to be. Nobody goes in on purpose."),
    ('The Big Empty', (208, 70), 'crater', "Old Big MT's crater. Strange lights, stranger scientists. Stay on the road."),
    ('The Divide', (280, 46), 'storm', "Where the storms never stop and the ground itself is torn open."),
    ('Red Rock Canyon', (350, 30), 'peaks', "The Great Khans' camp, in the red rocks west of the Strip."),
]

# Bends in the road between stops, so it winds through the valleys
BENDS = {
    0: [(154, 46)],
    1: [(142, 74), (128, 86)],
    2: [(112, 116)],
    3: [(136, 134), (156, 126)],
    4: [(210, 120), (236, 112)],
    5: [(268, 98)],
    6: [(286, 106)],
    7: [(302, 132)],
    8: [(334, 138)],
    9: [(332, 112)],
    10: [(316, 80)],
    11: [(340, 72)],
    12: [(374, 62)],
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
    ([(52, 0), (60, 40), (58, 80)], 0.55),                      # the coast ranges
    ([(96, 58), (104, 0)], 0.5),                                # the Sierra's southern end
    ([(84, 104), (110, 114), (146, 132)], 0.45),                # the San Gabriels, over the Boneyard
    ([(130, 60), (128, 76)], 0.35),                             # the Tehachapis
    ([(232, 0), (236, 30), (232, 62)], 0.6),                    # the Panamints, west of Death Valley
    ([(260, 12), (266, 44), (262, 70)], 0.55),                  # the Amargosa Range
    ([(186, 132), (214, 142), (240, 136)], 0.4),
    ([(270, 76), (282, 84)], 0.4),                              # the Clark Mountains
    ([(340, 20), (346, 48), (340, 62)], 0.6),                   # the Spring Mountains, west of Vegas
    ([(360, 96), (372, 118), (366, 150)], 0.45),                # the McCulloughs
]

# Soda Lake by Zzyzx, Ivanpah by Primm, a salt flat, and Death Valley's floor
LAKES = [((224, 124), 12, 4), ((312, 108), 9, 3), ((180, 136), 10, 3), ((248, 44), 5, 12)]

# The Pacific coast: the land lies east of this line
COAST = [(40, 0), (46, 26), (40, 52), (44, 76), (54, 98), (66, 116), (82, 132), (96, 144), (102, 150)]

# Old highways leading off the map
SIDE_ROADS = [
    [(150, 32), (120, 14), (100, 0)], [(150, 32), (190, 12), (200, 0)], [(118, 94), (80, 116), (70, 126)],
    [(118, 94), (72, 72)], [(170, 118), (140, 140), (112, 146)], [(252, 104), (248, 70), (244, 44)],
    [(348, 126), (364, 104), (376, 76), (386, 44)],            # Highway 95, Novac up to Vegas
    [(384, 48), (396, 30), (400, 20)],
]

# How big a cluster of buildings each stop is on the map
TOWN_SIZE = {'farms': 16, 'gate': 10, 'ruins': 14, 'walls': 14, 'palm': 4, 'thermometer': 5, 'statues': 5,
             'flame': 7, 'trefoil': 10, 'dinosaur': 7, 'coaster': 8, 'village': 5, 'quarry': 3, 'strip': 30}

# Amber, from black to the brightest glow
RAMP = [(0.0, (6, 4, 2)), (0.25, (58, 34, 10)), (0.5, (140, 88, 30)), (0.75, (214, 146, 58)), (1.0, (255, 214, 142))]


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


def tint(value):
    value = max(0.0, min(1.0, value))
    for (a, ca), (b, cb) in zip(RAMP, RAMP[1:]):
        if value <= b:
            t = (value - a) / (b - a)
            return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
    return RAMP[-1][1]


def road_distance(road):
    """How far each point of the map's grid is from the road."""
    return [[distance_to_road(x, y, road) for x in range(W)] for y in range(H)]


def heights(road):
    w, h = W * DETAIL, H * DETAIL
    base = fractal(w, h, 3, cells=(80, 36, 16, 8), weights=(0.5, 0.28, 0.15, 0.07))
    rugged = fractal(w, h, 13, cells=(18, 9, 5, 3), weights=(0.4, 0.3, 0.2, 0.1))
    crests = fractal(w, h, 29, cells=(12, 6, 3), weights=(0.5, 0.3, 0.2))
    near = road_distance(road)
    ridges = [[ridge_height(x, y) for x in range(W)] for y in range(H)]
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            gx, gy = min(x // DETAIL, W - 1), min(y // DETAIL, H - 1)
            ridge = ridges[gy][gx]
            crest = 1 - abs(crests[y][x] * 2 - 1)                     # sharp crests and gullies
            v = base[y][x] * 0.35 + ridge * (0.4 + 0.9 * rugged[y][x]) + ridge * crest * 0.45 + crest * 0.04
            d = near[gy][gx]
            if d < 10:
                v *= 0.55 + 0.45 * d / 10                    # the road keeps to the valleys
            out[y][x] = v
    return out


def paint_relief(h):
    """Brightness from the land's height and the light on its slopes, with a fine grain of
    washes and gullies, like the Pip-Boy's satellite relief."""
    w, hh = W * DETAIL, H * DETAIL
    grain = fractal(w, hh, 41, cells=(6, 3, 2), weights=(0.5, 0.3, 0.2))
    light = [[0.0] * w for _ in range(hh)]
    for y in range(hh):
        for x in range(w):
            v = 0.1 + h[y][x] * 0.6
            if 0 < x < w - 1 and 0 < y < hh - 1:
                v += max(-0.32, min(0.4, (h[y - 1][x - 1] - h[y + 1][x + 1]) * -11))
            v += (grain[y][x] - 0.5) * 0.14
            light[y][x] = max(0.0, v) ** 1.25                            # deep valleys, bright crests
    return light


def paint_marks(light):
    """The things on the land, painted into the brightness: dry lakes, the river, fields,
    roads and towns."""
    w, hh = W * DETAIL, H * DETAIL
    canvas = Image.new('L', (w, hh))
    canvas.putdata([int(max(0, min(1, v)) * 255) for row in light for v in row])
    draw = ImageDraw.Draw(canvas)
    d = DETAIL
    rng = random.Random(8)

    def scaled(points):
        return [(x * d, y * d) for x, y in points]

    # Dry lakes: flat and pale, a darker rim
    for (cx, cy), rx, ry in LAKES:
        draw.ellipse(((cx - rx - 1) * d, (cy - ry - 1) * d, (cx + rx + 1) * d, (cy + ry + 1) * d), fill=70)
        draw.ellipse(((cx - rx) * d, (cy - ry) * d, (cx + rx) * d, (cy + ry) * d), fill=150)
        for _ in range(rx * 2):
            x, y = cx + rng.uniform(-rx + 2, rx - 2), cy + rng.uniform(-ry + 1, ry - 1)
            draw.line([(x * d, y * d), ((x + rng.choice((-1.5, 1.5))) * d, (y + 0.6) * d)], fill=128)

    # The Pacific: flat and dark, with long swells, and a bright line of surf on the coast
    ocean = [(0, 0)] + COAST + [(0, H)]
    draw.polygon(scaled(ocean), fill=26)
    for y in range(0, hh, 5):
        for x in range(0, w, 1):
            if draw.im.getpixel((x, y)) == 26 and (x // 9 + y // 5) % 3 == 0:
                draw.point((x, y), fill=44)
    draw.line(scaled(COAST), fill=190, width=2)
    # The Big Empty's crater: a dark bowl with a bright rim
    bx, by = 208, 72
    draw.ellipse(((bx - 12) * d, (by - 8) * d, (bx + 12) * d, (by + 8) * d), fill=200)
    draw.ellipse(((bx - 10) * d, (by - 6.5) * d, (bx + 10) * d, (by + 6.5) * d), fill=40)
    # The Divide: a torn scar across the ground
    for i in range(10):
        x0 = 278 + i * 2.6
        draw.line([(x0 * d, (48 + i * 1.3) * d), ((x0 + 3) * d, (50 + i * 1.3) * d)], fill=12, width=3)

    # NCR farmland round Shady Sands: a patchwork of fields
    for fx in range(124, 176, 5):
        for fy in range(10, 54, 4):
            if math.hypot(fx - 146, fy - 30) > 19 or rng.random() < 0.35:
                continue
            tone = rng.choice((110, 125, 140, 155))
            draw.rectangle((fx * d, fy * d, (fx + 4) * d, (fy + 3) * d), fill=tone)
            for row in range(fy * d, (fy + 3) * d, 2):
                draw.line([(fx * d, row), ((fx + 4) * d, row)], fill=tone - 16)

    # Side roads, faint; Interstate 15, pale and clear
    for path in SIDE_ROADS:
        draw.line(scaled(path), fill=150, width=1)
    road, _ = route()
    draw.line(scaled(road), fill=40, width=4)
    draw.line(scaled(road), fill=222, width=2)

    # Every town a cluster of little buildings, bright roofs and dark shadows
    for name, (x, y), kind in STOPS:
        count = TOWN_SIZE[kind]
        spread = 3 + count ** 0.5 * 1.6
        for _ in range(count):
            bx = x + rng.gauss(0, spread / 2)
            by = y + rng.gauss(0, spread / 2.6) - 2
            bw, bh = rng.choice(((2, 2), (3, 2), (2, 3), (4, 3))) if kind != 'ruins' else (2, 2)
            box = (bx * d, by * d, (bx + bw) * d - 1, (by + bh) * d - 1)
            draw.rectangle((box[0] + 1, box[1] + 2, box[2] + 1, box[3] + 2), fill=20)        # shadow
            draw.rectangle(box, fill=235 if kind != 'ruins' else 160)
        if kind == 'strip':
            # The Lucky 38 stands over everything
            draw.rectangle(((x - 1) * d, (y - 12) * d, (x + 1) * d, (y + 1) * d), fill=250)
            draw.ellipse(((x - 2.5) * d, (y - 15) * d, (x + 2.5) * d, (y - 10) * d), fill=255)
    return canvas


def main():
    road, stop_index = route()
    h = heights(road)
    light = paint_relief(h)
    canvas = paint_marks(light)

    # Tint it amber, in a limited number of steps, like a phosphor screen
    ramp = [tint(i / 255) for i in range(256)]
    image = Image.new('RGBA', canvas.size)
    image.putdata([ramp[(v // 12) * 12] + (255,) for v in canvas.get_flattened_data()])
    image.save(os.path.join(IMG_OUT, 'map.png'))

    # Where things are on the map, for the game
    data = {
        'width': W, 'height': H,
        'road': [[round(x + MARGIN, 1), round(y + MARGIN, 1)] for x, y in road],
        'stops': [{'name': name, 'x': x + MARGIN, 'y': y + MARGIN, 'road': index, 'label': LABELS.get(name, 'above'), 'icon': kind}
                  for (name, (x, y), kind), index in zip(STOPS, stop_index)],
        'places': [{'name': name, 'x': x, 'y': y, 'icon': icon, 'about': about} for name, (x, y), icon, about in PLACES],
        'regions': [
            {'name': 'NEW CALIFORNIA REPUBLIC', 'x': 226, 'y': 147},
            {'name': 'MOJAVE WASTELAND', 'x': 306, 'y': 7},
            {'name': 'PACIFIC OCEAN', 'x': 18, 'y': 75, 'vertical': True},
        ],
    }
    with open(os.path.join(DATA_OUT, 'map_route.js'), 'w') as out:
        out.write('// Made by tools/make_map_art.py: where the stops and the road are on the map.\n')
        out.write('// Change them there (STOPS and BENDS) and run it again, rather than here.\n\n')
        out.write('export const map = ' + json.dumps(data, separators=(',', ':')) + ';\n')
    print('Map written to web/assets/img/map.png and web/data/map_route.js')


if __name__ == '__main__':
    main()
