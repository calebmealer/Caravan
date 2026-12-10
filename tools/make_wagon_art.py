#!/usr/bin/env python3
"""
Draws the wagon and the pack animals in the game's newer style: big flat shapes, three
tones a material, no outlines. The frames are laid out exactly as the game expects them.

    wagon_hd.png          144x80 frames: 3 wears (clean, worn, battered) x 4 swings of the
                          lantern x 4 wheel positions, then the 3 wears parked at camp
    wagon_rival_hd.png    another outfit's wagon: 4 wheel positions, then parked
    brahmin_hd.png        80x64 frames: for each of 3 hides, 0-3 walking, 4 grazing,
                          5 standing, 6 lying down, 7 standing with its head dipped
    brahmin_loads_hd.png  what they carry, in the same 8 poses: barrels, crates, hay, sacks
                          with a lantern, a mixed pile
    ..._rim_l.png, ..._rim_r.png for each: the edges that catch a low light from that side

Run it from the project folder:   python3 tools/make_wagon_art.py
"""
import math
import os

from PIL import Image, ImageDraw

from make_crew_art import darker, tones

IMG_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'img')


class Pad:
    """A frame being drawn, of any size."""

    def __init__(self, width, height):
        self.w, self.h = width, height
        self.im = Image.new('RGBA', (width, height), (0, 0, 0, 0))

    def shape(self, pts, color, split=None, flat=False, kind='polygon'):
        """Fills a shape in three tones: its left edge lit, from `split` rightward in shade."""
        mask = Image.new('L', (self.w, self.h), 0)
        d = ImageDraw.Draw(mask)
        if kind == 'box':
            d.rectangle([round(v) for v in pts], fill=255)
            xs = [pts[0], pts[2]]
        elif kind == 'oval':
            d.ellipse([round(v) for v in pts], fill=255)
            xs = [pts[0], pts[2]]
        else:
            d.polygon([(round(x), round(y)) for x, y in pts], fill=255)
            xs = [p[0] for p in pts]
        if split is None:
            split = min(xs) + (max(xs) - min(xs)) * 0.62
        lit, base, shade = tones(color)
        px, mp = self.im.load(), mask.load()
        for y in range(self.h):
            row = [x for x in range(self.w) if mp[x, y]]
            for x in row:
                px[x, y] = (base if flat else lit if x == row[0] and len(row) > 2 else shade if x >= split else base) + (255,)

    def box(self, x0, y0, x1, y1, color, **how):
        self.shape((x0, y0, x1, y1), color, kind='box', **how)

    def oval(self, x0, y0, x1, y1, color, **how):
        self.shape((x0, y0, x1, y1), color, kind='oval', **how)

    def limb(self, a, b, width, color, **how):
        (ax, ay), (bx, by) = a, b
        length = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / length * width / 2, (bx - ax) / length * width / 2
        self.shape([(ax + nx, ay + ny), (ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny)], color, **how)

    def dot(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((round(x), round(y)), tuple(color) + (255,))

    def cut(self, pts):
        """Makes a hole."""
        ImageDraw.Draw(self.im).polygon([(round(x), round(y)) for x, y in pts], fill=(0, 0, 0, 0))


# ---- The wagon -----------------------------------------------------------------------

WAGON_W, WAGON_H = 144, 80
WOOD, IRON = (132, 94, 62), (74, 72, 78)
CANVAS = ((228, 218, 194), (206, 190, 150), (170, 154, 128))          # clean, worn, battered
RED, CREAM, GREEN, BEAR = (168, 56, 46), (232, 224, 204), (104, 150, 82), (150, 104, 66)
TEAL, GOLD = (48, 124, 126), (226, 184, 84)


def wheel(p, cx, cy, r, turn, far=False):
    """A wagon wheel: an iron tire, a wooden rim, twelve spokes and a hub."""
    wood = darker(WOOD, 0.62) if far else WOOD
    p.oval(cx - r, cy - r, cx + r, cy + r, darker(IRON, 0.7 if far else 1), flat=True)
    p.oval(cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1, wood, split=cx + r * 0.4)
    inner = Image.new('L', (p.w, p.h), 0)
    ImageDraw.Draw(inner).ellipse((cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4), fill=255)
    px, ip = p.im.load(), inner.load()
    for y in range(p.h):
        for x in range(p.w):
            if ip[x, y]:
                px[x, y] = (0, 0, 0, 0)
    for spoke in range(12):
        a = turn + spoke * math.pi / 6
        p.limb((cx, cy), (cx + math.cos(a) * (r - 3), cy + math.sin(a) * (r - 3)), 1.6, darker(wood, 0.86), flat=True)
    p.oval(cx - 3, cy - 3, cx + 3, cy + 3, darker(wood, 0.7), flat=True)
    p.box(cx - 1, cy - 1, cx + 1, cy + 1, IRON if not far else darker(IRON, 0.7), flat=True)


def bear(p, x, y):
    """The caravan's mark, painted on the canvas: a bear walking under a red star."""
    p.box(x + 2, y + 18, x + 40, y + 21, GREEN, flat=True)                         # the grass it walks on
    p.box(x + 8, y + 6, x + 34, y + 15, BEAR, split=x + 26)                         # body
    p.box(x + 10, y + 4, x + 20, y + 7, BEAR, flat=True)                            # shoulders
    p.box(x + 2, y + 7, x + 10, y + 13, BEAR, flat=True)                            # head, walking left
    p.box(x, y + 10, x + 3, y + 13, darker(BEAR, 0.8), flat=True)                   # muzzle
    p.box(x + 5, y + 5, x + 7, y + 7, BEAR, flat=True)                              # ear
    for leg in (9, 15, 26, 31):
        p.box(x + leg, y + 15, x + leg + 3, y + 19, darker(BEAR, 0.82), flat=True)
    p.dot(x + 4, y + 9, (50, 36, 30))
    star = [(x + 34, y - 1), (x + 35.4, y + 2), (x + 38.6, y + 2), (x + 36, y + 4), (x + 37, y + 7.2), (x + 34, y + 5.2),
            (x + 31, y + 7.2), (x + 32, y + 4), (x + 29.4, y + 2), (x + 32.6, y + 2)]
    p.shape(star, RED, flat=True)
    p.box(x, y + 24, x + 44, y + 25, RED, flat=True)                                # and a red stripe below


def draw_wagon(wheel_step, wear=0, swing=0, parked=False, rival=False):
    p = Pad(WAGON_W, WAGON_H)
    turn = wheel_step * math.pi / 24
    sway = (0, 1, 0, -1)[swing]
    canvas = (240, 238, 230) if rival else CANVAS[wear]
    wood = (156, 114, 74) if rival else WOOD

    # The far wheels and the running gear
    wheel(p, 57, 61, 15, turn + 0.13, far=True)
    wheel(p, 113, 63, 13, turn * 15 / 13 + 0.13, far=True)
    p.box(36, 55, 126, 60, darker(wood, 0.5), flat=True)
    if parked:
        p.limb((112, 57), (139, 76), 3, darker(wood, 0.7), flat=True)               # the tongue down, at camp
        p.box(137, 75, 141, 77, IRON, flat=True)
    else:
        p.box(112, 56, 143, 58, darker(wood, 0.7), flat=True)
        p.box(112, 56, 143, 56, wood, flat=True)

    # A water barrel strapped on behind, and a bucket swinging under it
    p.box(22, 36, 34, 54, (128, 90, 60), split=30)
    for y in (39, 51):
        p.box(22, y, 34, y, IRON, flat=True)
    p.limb((29, 55), (29 + sway, 61), 1.2, IRON, flat=True)
    p.shape([(25 + sway, 61), (33 + sway, 61), (32 + sway, 68), (26 + sway, 68)], (120, 86, 58), split=31 + sway)

    # The canvas cover: arched over hoops, gathered at the back, open at the front
    back = [(40, 44), (35, 39), (31, 30), (29, 20), (30, 12), (33, 7), (36, 6)]
    top = [(x, 6.5 - 2.6 * abs(math.sin(math.pi * (x - 36) / 20.25)) + ((x - 76) / 42) ** 2 * 1.6) for x in range(37, 117)]
    front = [(117, 6), (123, 7), (128, 11), (130, 18), (130, 30), (128, 39), (125, 44)]
    p.shape(back + top + front, canvas, split=104)
    lit, base, shade = tones(canvas)
    px = p.im.load()
    for x in range(30, 131):                                                      # the sky's light along the top, shade under the curve
        column = [y for y in range(0, 46) if px[x, y][3]]
        if not column:
            continue
        for y in column[:2]:
            px[x, y] = lit + (255,)
        for y in column:
            if y > 34 and px[x, y][:3] == base:
                px[x, y] = tuple(int(v * 0.9) for v in base) + (255,)
    for hoop in (56, 76, 96):                                                     # the seams over the hoops
        for y in range(6, 44):
            if px[hoop, y][3]:
                px[hoop, y] = shade + (255,)
    p.shape([(118, 9), (123, 10), (127, 16), (127, 38), (123, 44), (117, 44), (116, 22)], (48, 40, 40), flat=True)   # the dark inside
    p.box(117, 30, 123, 38, (96, 74, 54), flat=True)                              # cargo glimpsed in there
    p.box(119, 24, 124, 29, (78, 88, 74), flat=True)

    if rival:
        for x in range(34, 117):
            for y in range(33, 39):
                if px[x, y][3]:
                    px[x, y] = (tones(TEAL)[0] if y == 33 else TEAL) + (255,)
        p.oval(67, 8, 89, 30, TEAL, split=82)
        p.shape([(78, 10), (80, 17), (87, 19), (80, 21), (78, 28), (76, 21), (69, 19), (76, 17)], GOLD, flat=True)
    else:
        bear(p, 52, 10)
        if wear >= 1:
            p.box(108, 24, 115, 32, (196, 184, 150), flat=True)                   # patches of other cloth
            p.box(40, 10, 48, 17, (150, 160, 170), flat=True)
            p.limb((62, 14), (66, 22), 1.2, darker(canvas, 0.6), flat=True)       # a tear
        if wear >= 2:
            p.shape([(80, 10), (88, 9), (92, 14), (90, 22), (84, 24), (79, 18)], (52, 42, 40), flat=True)   # a hole right through
            p.shape([(84, 24), (90, 22), (91, 31), (87, 33)], shade, flat=True)
            for x, y in ((58, 34), (104, 12), (42, 36)):
                p.oval(x, y, x + 6, y + 4, darker(canvas, 0.8), flat=True)

    # A pennant on a pole at the back, streaming out behind
    p.box(31, 1, 31, 40, darker(wood, 0.7), flat=True)
    for x in range(18, 31):
        t = (30 - x) / 12
        wave = round(math.sin(t * math.pi * 1.5 + swing * math.pi / 2) * 1.3 * t)
        for y in range(1 + wave, 9 + wave):
            band = y - (1 + wave)
            color = (GOLD if 3 <= band <= 4 else TEAL) if rival else (RED if band >= 6 else CREAM)
            p.dot(x, y, color)

    # The bed: three boards, iron brackets, a painted tailgate
    for row, (y0, y1) in enumerate(((42, 46), (47, 51), (52, 57))):
        p.box(31, y0, 130, y1, (wood, darker(wood, 0.9), darker(wood, 1.06))[row], split=118)
        p.box(31, y1, 130, y1, darker(wood, 0.62), flat=True)
    if wear >= 2 and not rival:
        p.box(64, 48, 78, 51, (40, 32, 32), flat=True)                            # a board broken out
    p.box(32, 43, 58, 56, TEAL if rival else RED, split=52)
    p.box(34, 49, 56, 49, GOLD if rival else darker(RED, 0.7), flat=True)
    for x in (60, 82, 102, 124):
        p.box(x, 42, x + 2, 57, IRON, flat=True)
        p.dot(x + 1, 44, tones(IRON)[0])
        p.dot(x + 1, 55, tones(IRON)[0])
    p.box(38, 42, 126, 43, shade, flat=True)                                      # the canvas hem over the rail

    # The driver's bench and footboard, a rifle leaning by it
    p.box(118, 38, 134, 40, wood, flat=True)
    p.box(130, 40, 132, 50, darker(wood, 0.7), flat=True)
    p.box(126, 50, 138, 51, darker(wood, 0.7), flat=True)
    p.limb((135, 22), (131, 40), 1.4, (64, 60, 64), flat=True)

    # Gear hung along the side: a skillet and a pot (they swing), a shovel, canteens
    p.limb((66, 43), (66 + sway, 49), 1, IRON, flat=True)
    p.oval(63 + sway, 49, 69 + sway, 55, (44, 42, 46), flat=True)
    p.limb((75, 43), (75 + sway, 46), 1, IRON, flat=True)
    p.box(71 + sway, 46, 79 + sway, 53, (64, 64, 70), split=77 + sway)
    p.limb((85, 47), (97, 45), 1.4, darker(wood, 1.1), flat=True)
    p.box(97, 43, 102, 48, (128, 126, 126), split=101)
    for x, color in ((110, (90, 110, 84)), (116, (124, 112, 92))):
        p.oval(x - 2 + sway, 45, x + 2 + sway, 50, color, flat=True)

    # The lantern at the front, swinging
    lx = 126 + sway
    p.limb((126, 12), (lx, 16), 1, IRON, flat=True)
    p.box(lx - 2, 16, lx + 2, 21, IRON, flat=True)
    p.box(lx - 1, 17, lx + 1, 20, (246, 200, 104), flat=True)

    # The spare wheel on the side, the brake, and the near wheels
    wheel(p, 46, 32, 9, 0.3)
    p.limb((70, 38), (67, 58), 2, darker(wood, 0.8), flat=True)
    wheel(p, 52, 63, 15, turn)
    wheel(p, 108, 65, 13, turn * 15 / 13)
    return p.im


def make_wagons():
    frames = []
    for wear in range(3):
        for swing in range(4):
            for step in range(4):
                frames.append(draw_wagon(step, wear, swing))
    for wear in range(3):
        frames.append(draw_wagon(0, wear, 0, parked=True))
    save('wagon_hd', frames)
    save('wagon_rival_hd', [draw_wagon(step, rival=True) for step in range(4)] + [draw_wagon(0, parked=True, rival=True)], rims=False)


# ---- The pack animals ----------------------------------------------------------------

OX_W, OX_H = 80, 64
GROUND = 62
REST_DROP = 10
HIDES = ((158, 84, 58), (112, 76, 56), (196, 150, 128))                # red, dark brown, pale
HOOF, HORN = (50, 42, 44), (206, 196, 172)


def draw_ox(pose, step=0, hide=0):
    """A shaggy, hump-backed pack ox, facing right."""
    p = Pad(OX_W, OX_H)
    coat = HIDES[hide]
    far = darker(coat, 0.7)
    walking = pose == 'walk'
    stride = (0, 3, 0, -3)[step] if walking else 0
    dip = 1 if walking and step in (1, 3) else REST_DROP if pose == 'rest' else 0
    shift = -2 if pose == 'graze' else 0                               # grazing, it leans back on its heels
    back, belly = 22 + dip, (42 if pose != 'rest' else 47) + dip
    x0, x1 = 16 + shift, 54 + shift

    def leg(x, swing, color, front_leg):
        if pose == 'rest':
            if color == far:
                return
            # folded under: the knee out in front, the hoof tucked back beside it
            if front_leg:
                p.box(x + 2, GROUND - 5, x + 14, GROUND - 1, coat, split=x + 11)
                p.box(x + 2, GROUND - 1, x + 6, GROUND, HOOF, flat=True)
            else:
                p.shape([(x - 2, GROUND - 9), (x + 10, GROUND - 7), (x + 12, GROUND - 1), (x - 2, GROUND - 1)], coat, split=x + 8)
                p.box(x + 8, GROUND - 1, x + 12, GROUND, HOOF, flat=True)
            return
        knee = (x + 2 + swing * 0.4, belly + 8)
        foot = (x + 2 + swing, GROUND - 3)
        p.limb((x + 2, belly - 2), knee, 5, color, flat=color == far)
        p.limb(knee, foot, 4, color, flat=color == far)
        p.box(foot[0] - 2, GROUND - 2, foot[0] + 2, GROUND, HOOF, flat=True)

    # The far legs, the tail, the body
    leg(x0 + 8, -stride, far, False)
    leg(x1 - 6, stride, far, True)
    swish = (0, 1, 0, -1)[step] if walking else -3 if pose == 'idle' else 0
    p.limb((x0 + 1, back + 3), (x0 - 3 + swish, back + 16), 2, darker(coat, 0.8), flat=True)
    p.box(x0 - 5 + swish, back + 16, x0 - 2 + swish, back + 21, darker(coat, 0.45), flat=True)
    body = [(x0 + 3, back + 1), (x1 - 12, back), (x1 - 6, back - 4), (x1, back - 3), (x1 + 2, back + 4), (x1 + 1, belly - 3), (x1 - 4, belly),
            (x0 + 4, belly), (x0, belly - 4), (x0, back + 5)]
    p.shape(body, coat, split=x1 - 8)
    p.box(x0 + 5, belly - 2, x1 - 6, belly, darker(coat, 0.72), flat=True)        # the shadow under its belly
    if hide == 2:
        p.oval(x0 + 6, back + 6, x0 + 16, back + 14, (150, 104, 84), flat=True)   # a pale hide has darker patches
        p.oval(x1 - 16, back + 10, x1 - 9, back + 16, (150, 104, 84), flat=True)
    for x in range(x0 + 6, x1 - 8, 5):
        p.box(x, belly, x + 1, belly + 1 + (x % 2), darker(coat, 0.8), flat=True)  # shag hanging off its belly

    # The near legs
    leg(x0 + 3, stride, coat, False)
    leg(x1 - 10, -stride, coat, True)

    # Neck and head: up and forward, or down to the grass
    if pose == 'graze':
        neck_to, head = (x1 + 8, belly + 6), (x1 + 4, GROUND - 15)
    elif pose == 'rest':
        neck_to, head = (x1 + 8, back + 4), (x1 + 6, back - 2)
    elif pose == 'idle':
        neck_to, head = (x1 + 8, back + 6), (x1 + 6, back)
    else:
        neck_to, head = (x1 + 9, back + 2), (x1 + 6, back - 5 + (1 if walking and step in (0, 2) else 0))
    p.limb((x1 - 2, back + 6), neck_to, 11, coat, split=neck_to[0] - 2)
    hx, hy = head
    hy -= 2
    p.box(hx - 1, hy, hx + 13, hy + 14, coat, split=hx + 10)
    p.box(hx + 10, hy + 7, hx + 17, hy + 14, (214, 170, 150), split=hx + 15)      # muzzle
    p.box(hx + 15, hy + 9, hx + 16, hy + 10, (70, 50, 48), flat=True)
    p.box(hx + 8, hy + 5, hx + 9, hy + 6, (40, 30, 30), flat=True)                # eye
    p.box(hx - 4, hy + 3, hx, hy + 6, darker(coat, 0.8), flat=True)               # ear
    p.shape([(hx + 1, hy), (hx + 3, hy - 7), (hx + 8, hy - 9), (hx + 6, hy - 4), (hx + 5, hy)], HORN, flat=True)
    p.box(hx + 1, hy, hx + 9, hy + 3, darker(coat, 0.8), flat=True)               # a shaggy forelock
    return p.im


BLANKETS = ((92, 116, 80), (64, 124, 124), (98, 96, 108), (128, 122, 86), (72, 96, 142))
LOADS = ('barrels', 'crates', 'hay', 'sacks', 'mixed')


def draw_load(load, pose, step=0):
    p = Pad(OX_W, OX_H)
    sway = (0, 1, 0, -1)[step] if pose == 'walk' else 0
    blanket = BLANKETS[load]
    # The pack saddle's blanket, hanging down each flank, cinched with two straps
    p.shape([(15, 23), (52, 23), (53, 34), (14, 34)], blanket, split=44)
    for x in range(15, 53, 2):
        p.dot(x, 35, tones(blanket)[0])                                           # its fringe
    p.box(15, 23, 52, 24, tones(blanket)[0], flat=True)
    for x in (22, 44):
        p.box(x, 24, x + 1, 41, (84, 60, 44), flat=True)
    top = 23
    if load == 0:
        for x in (16, 34):                                                        # two water barrels, ends on
            p.oval(x + sway, top - 20, x + 18 + sway, top - 1, (198, 168, 70), split=x + 13 + sway)
            p.oval(x + 4 + sway, top - 16, x + 14 + sway, top - 5, (170, 140, 56), flat=True)
            p.box(x + 8 + sway, top - 12, x + 10 + sway, top - 9, (110, 88, 40), flat=True)
    elif load == 1:
        p.box(15 + sway, top - 18, 52 + sway, top - 1, (140, 100, 66), split=44 + sway)       # a long crate
        p.box(15 + sway, top - 18, 52 + sway, top - 17, (176, 132, 88), flat=True)
        p.box(33 + sway, top - 17, 33 + sway, top - 1, (96, 68, 46), flat=True)
        p.limb((16 + sway, top - 16), (32 + sway, top - 2), 1.2, (104, 74, 50), flat=True)
        p.box(20 + sway, top - 9, 22 + sway, top - 8, (190, 60, 50), flat=True)
    elif load == 2:
        p.box(16 + sway, top - 13, 52 + sway, top - 1, (212, 178, 84), split=44 + sway)       # hay bales
        p.box(22 + sway, top - 22, 46 + sway, top - 13, (226, 194, 96), split=40 + sway)
        for x in range(18, 52, 6):
            p.box(x + sway, top - 12, x + sway, top - 2, (176, 142, 60), flat=True)
        p.box(16 + sway, top - 7, 52 + sway, top - 7, (120, 92, 50), flat=True)
    elif load == 3:
        p.shape([(16 + sway, top - 1), (18 + sway, top - 12), (30 + sway, top - 15), (40 + sway, top - 11), (50 + sway, top - 13), (52 + sway, top - 1)],
                (196, 180, 140), split=42 + sway)                                                  # grain sacks
        p.limb((20 + sway, top - 2), (36 + sway, top - 16), 1.4, (110, 82, 56), flat=True)     # a pole with a lantern on it
        p.limb((16 + sway, top - 22), (36 + sway, top - 16), 1.4, (110, 82, 56), flat=True)
        p.box(13 + sway, top - 20, 17 + sway, top - 13, IRON, flat=True)
        p.box(14 + sway, top - 19, 16 + sway, top - 14, (246, 200, 104), flat=True)
    else:
        p.box(16 + sway, top - 14, 30 + sway, top - 1, (140, 100, 66), split=27 + sway)        # a bit of everything
        p.oval(31 + sway, top - 15, 45 + sway, top - 1, (198, 168, 70), split=41 + sway)
        p.box(14 + sway, top - 20, 50 + sway, top - 15, (168, 70, 60), split=42 + sway)        # a rolled rug on top
        p.box(46 + sway, top - 9, 52 + sway, top - 1, (196, 180, 140), flat=True)

    dx = -2 if pose == 'graze' else 0
    dy = 1 if pose == 'walk' and step in (1, 3) else REST_DROP if pose == 'rest' else 0
    moved = Image.new('RGBA', p.im.size, (0, 0, 0, 0))
    moved.alpha_composite(p.im, (0, 0)) if (dx, dy) == (0, 0) else moved.paste(p.im, (dx, dy))
    return moved


OX_POSES = [('walk', 0), ('walk', 1), ('walk', 2), ('walk', 3), ('graze', 0), ('stand', 0), ('rest', 0), ('idle', 0)]


def make_oxen():
    bodies = [draw_ox(pose, step, hide) for hide in range(len(HIDES)) for pose, step in OX_POSES]
    loads = [draw_load(load, pose, step) for load in range(len(LOADS)) for pose, step in OX_POSES]
    save('brahmin_hd', bodies, rims=False)
    save('brahmin_loads_hd', loads, rims=False)

    # Their rim light, worked out together: a load sits on the animal, so only edges open to
    # the sky count, and the back under the pack never lights up
    poses = len(OX_POSES)
    for side, dx in (('l', -1), ('r', 1)):
        body_rims, load_rims = [], []
        for index, body in enumerate(bodies):
            covered = loads[index % poses]                                       # every load covers the same of its back
            body_rims.append(rim_of(body, dx, also=covered, skip=covered))
        for index, load in enumerate(loads):
            load_rims.append(rim_of(load, dx, also=bodies[index % poses]))
        sheet(body_rims).save(os.path.join(IMG_OUT, f'brahmin_hd_rim_{side}.png'))
        sheet(load_rims).save(os.path.join(IMG_OUT, f'brahmin_loads_hd_rim_{side}.png'))


# ---- Sheets and rims -----------------------------------------------------------------

def sheet(frames):
    w, h = frames[0].size
    out = Image.new('RGBA', (w, h * len(frames)), (0, 0, 0, 0))
    for index, frame in enumerate(frames):
        out.paste(frame, (0, index * h))
    return out


def rim_of(frame, dx, also=None, skip=None):
    """The pixels of a frame that face open air on one side (dx -1 left, 1 right) or above.
    also: another frame drawn with it, which counts as solid. skip: where not to light."""
    w, h = frame.size
    px = frame.load()
    other = also.load() if also else None
    hidden = skip.load() if skip else None
    out = Image.new('RGBA', frame.size, (0, 0, 0, 0))
    op = out.load()

    def open_at(x, y):
        if not (0 <= x < w) or y < 0:
            return True
        return px[x, y][3] == 0 and not (other and other[x, y][3])

    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0 or (hidden and hidden[x, y][3]):
                continue
            if open_at(x + dx, y) or open_at(x + dx, y - 1) and open_at(x, y - 1):
                op[x, y] = (255, 204, 140, 255)
    return out


def save(name, frames, rims=True):
    sheet(frames).save(os.path.join(IMG_OUT, name + '.png'))
    if rims:
        for side, dx in (('l', -1), ('r', 1)):
            sheet([rim_of(frame, dx) for frame in frames]).save(os.path.join(IMG_OUT, f'{name}_rim_{side}.png'))


if __name__ == '__main__':
    make_wagons()
    make_oxen()
    print('Wagon and pack animals written to web/assets/img/')
