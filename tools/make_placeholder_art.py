"""
Draws the placeholder art for the travel scene: three background layers and
the caravan sprites. Run it from the project folder:

    python tools/make_placeholder_art.py

It overwrites the BMP files in graphics/, so once you replace any of them with
real art, don't run this again (or delete that file's section below first).

Every image uses 16 colors. Color 0 is transparent.
"""

import math
import os
import random

from PIL import Image

GRAPHICS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'graphics')
TRANSPARENT = (255, 0, 255)


class Canvas:
    def __init__(self, width, height, palette):
        assert len(palette) <= 16
        self.width = width
        self.height = height
        self.palette = [TRANSPARENT] + palette
        self.pixels = [[0] * width for _ in range(height)]

    def set(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y][x] = color

    def get(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.pixels[y][x]
        return 0

    def rect(self, x0, y0, x1, y1, color):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)

        for step in range(steps + 1):
            self.set(round(x0 + (x1 - x0) * step / steps), round(y0 + (y1 - y0) * step / steps), color)

    def outline(self, color, x0=0, y0=0, x1=None, y1=None):
        """Gives every shape a dark 1-pixel outline, for chunky readable sprites."""
        x1 = self.width - 1 if x1 is None else x1
        y1 = self.height - 1 if y1 is None else y1
        marks = []

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.pixels[y][x] == 0:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy

                        if x0 <= nx <= x1 and y0 <= ny <= y1 and self.pixels[ny][nx] not in (0, color):
                            marks.append((x, y))
                            break

        for x, y in marks:
            self.pixels[y][x] = color

    def save(self, name, json_text):
        image = Image.new('P', (self.width, self.height))
        flat = []

        for color in self.palette + [(0, 0, 0)] * (16 - len(self.palette)):
            # GBA colors have 5 bits per channel
            flat.extend(channel & 0xF8 for channel in color)

        image.putpalette(flat)
        image.putdata([pixel for row in self.pixels for pixel in row])
        image.save(os.path.join(GRAPHICS, name + '.bmp'))

        with open(os.path.join(GRAPHICS, name + '.json'), 'w') as json_file:
            json_file.write(json_text)


def dither(x, y, amount):
    """Ordered 4x4 dithering: True for `amount` (0-16) of every 16 pixels."""
    # The phone version's scenery is shaded in flat bands with a slightly ragged edge, not a
    # checker (set CARAVAN_CHECKER=1 for the old look, which the GBA version's art uses)
    if not os.environ.get('CARAVAN_CHECKER'):
        return amount + ((x * 7 + y * 13) % 5 - 2) * 0.6 > 8
    bayer = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
    return bayer[(y % 4) * 4 + (x % 4)] < amount


def wave(x, period_divisor, phase=0.0):
    """A wave that repeats seamlessly every 256 pixels."""
    return math.sin((x / 256.0) * 2 * math.pi * period_divisor + phase)


BG_JSON = '{\n    "type": "regular_bg",\n    "bpp_mode": "bpp_4_manual"\n}\n'

# The scene covers the top of the screen. Everything below this row is left
# transparent so the crew cards have a plain dark background.
SCENE_BOTTOM = 120

# Everything below the sky is drawn this many rows lower than the original
# layout, to make room for a taller scene.
DROP = 14


# ---- Background 1: sky and far mesas (scrolls slowest) ----------------------

def make_sky():
    palette = [
        (96, 128, 160),     # 1 sky top
        (128, 152, 176),    # 2
        (168, 176, 184),    # 3
        (208, 192, 160),    # 4 horizon haze
        (136, 104, 112),    # 5 mesa lit
        (104, 80, 96),      # 6 mesa
        (80, 64, 80),       # 7 mesa shadow
        (224, 216, 200),    # 8 cloud
        (184, 176, 176),    # 9 cloud shade
    ]
    canvas = Canvas(256, 256, palette)
    bands = [(0, 1), (18, 2), (36, 3), (54, 4)]

    for y in range(0, 72 + DROP):
        for x in range(256):
            color = 1

            for index, (start, band_color) in enumerate(bands):
                if y >= start:
                    color = band_color

                # Blend into the next band over 6 rows
                if index + 1 < len(bands):
                    next_start, next_color = bands[index + 1]

                    if next_start - 6 <= y < next_start and y >= start:
                        if dither(x, y, (y - (next_start - 6)) * 16 // 6):
                            color = next_color

            canvas.set(x, y, color)

    # Far mesas: flat-topped plateaus with a sunlit rim
    for x in range(256):
        height = 16 + 8 * wave(x, 2) + 5 * wave(x, 5, 1.3) + 3 * wave(x, 11, 0.4)
        top = 64 + DROP - int(max(height, 4) // 3 * 3)

        for y in range(top, 72 + DROP):
            color = 6

            if y < top + 2:
                color = 5
            elif dither(x, y, max(0, min(16, (y - top) - 6))):
                color = 7

            canvas.set(x, y, color)

    canvas.save('bg_sky', BG_JSON)


# ---- Background 2: ruins and the middle distance -----------------------------

def make_mid():
    palette = [
        (184, 160, 120),    # 1 sand
        (160, 136, 104),    # 2 sand shade
        (136, 128, 120),    # 3 concrete
        (104, 96, 96),      # 4 concrete shade
        (64, 56, 56),       # 5 window / dark
        (144, 88, 64),      # 6 rust
        (104, 72, 56),      # 7 dead wood
        (152, 152, 144),    # 8 steel
        (176, 72, 64),      # 9 faded red paint
        (216, 208, 184),    # 10 faded white paint
        (48, 40, 40),       # 11 outline
    ]
    canvas = Canvas(256, 256, palette)
    random.seed(15)
    ground_top = 62 + DROP

    # Ground
    for y in range(ground_top, 76 + DROP + 10):
        for x in range(256):
            canvas.set(x, y, 2 if dither(x, y, 4 + (y - ground_top) // 2) else 1)

    # Ruined buildings
    for left, width, height in ((12, 26, 30), (44, 14, 20), (150, 34, 36), (190, 18, 24)):
        top = ground_top - height

        for x in range(left, left + width):
            broken = random.randint(0, 5) if random.random() < 0.6 else 0

            for y in range(top + broken, ground_top):
                canvas.set(x, y, 4 if x > left + width - 5 else 3)

        for wy in range(top + 6, ground_top - 4, 7):
            for wx in range(left + 3, left + width - 6, 6):
                if random.random() < 0.8:
                    canvas.rect(wx, wy, wx + 2, wy + 3, 5)

    # A faded billboard
    canvas.rect(94, 34 + DROP, 124, 48 + DROP, 10)
    canvas.rect(96, 36 + DROP, 110, 46 + DROP, 9)
    canvas.rect(112, 38 + DROP, 122, 40 + DROP, 6)
    canvas.rect(112, 43 + DROP, 120, 44 + DROP, 6)
    canvas.rect(99, 49 + DROP, 100, ground_top - 1, 7)
    canvas.rect(118, 49 + DROP, 119, ground_top - 1, 7)

    # Power pylon
    for y in range(22 + DROP, ground_top):
        spread = (y - 22 - DROP) // 4
        canvas.set(236 - spread, y, 8)
        canvas.set(240 + spread, y, 8)

        if y % 6 == 0:
            canvas.line(236 - spread, y, 240 + spread, y, 8)

    canvas.rect(228, 26 + DROP, 248, 27 + DROP, 8)

    # Dead trees
    for base in (70, 132):
        canvas.line(base, ground_top, base, ground_top - 16, 7)
        canvas.line(base, ground_top - 10, base - 5, ground_top - 15, 7)
        canvas.line(base, ground_top - 7, base + 4, ground_top - 13, 7)

    canvas.outline(11, 0, 0, 255, ground_top - 1)
    canvas.save('bg_mid', BG_JSON)


# ---- Background 3: the highway up close (scrolls fastest) --------------------

def make_near():
    palette = [
        (200, 176, 136),    # 1 sand light
        (168, 144, 104),    # 2 sand
        (136, 112, 88),     # 3 sand dark
        (88, 84, 80),       # 4 asphalt
        (72, 68, 64),       # 5 asphalt dark
        (56, 52, 48),       # 6 crack
        (184, 160, 96),     # 7 faded road paint
        (112, 120, 88),     # 8 scrub
        (80, 88, 64),       # 9 scrub dark
        (120, 112, 104),    # 10 rock
        (40, 36, 36),       # 11 outline
        (152, 152, 144),    # 12 sign metal
        (240, 232, 216),    # 13 sign white
        (104, 72, 56),      # 14 wood
    ]
    canvas = Canvas(256, 256, palette)
    random.seed(61)
    road_top, road_bottom = 72 + DROP + 8, 90 + DROP + 8

    for x in range(256):
        for y in range(road_top - 8, road_top):
            canvas.set(x, y, 1 if y < road_top - 4 else 2)

        for y in range(road_top, road_bottom):
            canvas.set(x, y, 5 if dither(x, y, 5) else 4)

        for y in range(road_bottom, SCENE_BOTTOM):
            canvas.set(x, y, 3 if dither(x, y, 6) else 2)

        canvas.set(x, road_top, 6)

    # Faded center line: 16-pixel dashes so it repeats every 256 pixels
    for x in range(256):
        if (x // 16) % 2 == 0:
            canvas.set(x, road_top + 9, 7)
            canvas.set(x, road_top + 10, 7)

    # Cracks and potholes
    for _ in range(14):
        x, y = random.randint(0, 255), random.randint(road_top + 2, road_bottom - 2)

        for _ in range(random.randint(4, 9)):
            canvas.set(x % 256, y, 6)
            x += 1
            y = min(max(y + random.choice((-1, 0, 1)), road_top + 1), road_bottom - 1)

    for x in (40, 170):
        canvas.ellipse(x, road_bottom - 4, 4, 1.5, 6)

    for x in (84, 224):
        canvas.ellipse(x, road_top - 5, 4, 2, 8)

    # An Interstate 15 sign
    sign_y = road_top - 22
    canvas.rect(130, sign_y, 131, road_top - 4, 14)
    canvas.ellipse(130.5, sign_y + 2, 7, 6, 12)
    canvas.ellipse(130.5, sign_y + 2, 5.5, 4.5, 13)
    for x, y in ((127, 50), (127, 51), (127, 52), (127, 53), (127, 54),
                 (129, 50), (130, 50), (131, 50), (129, 51), (129, 52), (130, 52), (131, 53), (131, 54), (130, 54),
                 (129, 54)):
        canvas.set(x + 1, y + sign_y - 50, 11)

    canvas.outline(11, 0, sign_y - 10, 255, road_top - 1)
    canvas.save('bg_near', BG_JSON)


# ---- Background 4: foreground scrub in front of the caravan (fastest) --------

def make_front():
    palette = [
        (168, 144, 104),    # 1 sand
        (136, 112, 88),     # 2 sand dark
        (112, 120, 88),     # 3 scrub
        (80, 88, 64),       # 4 scrub dark
        (136, 128, 120),    # 5 rock
        (104, 96, 96),      # 6 rock shade
        (232, 192, 72),     # 7 brittlebush flower
        (216, 104, 72),     # 8 globemallow flower
        (40, 36, 36),       # 9 outline
    ]
    canvas = Canvas(256, 256, palette)
    random.seed(7)
    bottom = SCENE_BOTTOM - 1

    # A strip of sand along the very bottom of the scene
    for x in range(256):
        rise = int(2 + 2 * wave(x, 4) + wave(x, 9, 0.7))

        for y in range(bottom - rise, bottom + 1):
            canvas.set(x, y, 2 if dither(x, y, 6) else 1)

    # Clumps of scrub, rocks, and wildflowers
    for x in (20, 74, 118, 170, 226):
        canvas.ellipse(x, bottom - 5, 9, 6, 3)
        canvas.ellipse(x + 3, bottom - 3, 6, 4, 4)

        for flower in range(4):
            fx = x - 6 + flower * 4 + random.randint(-1, 1)
            canvas.set(fx, bottom - 9 + random.randint(0, 3), 7 if flower % 2 else 8)

    for x in (46, 144, 200):
        canvas.ellipse(x, bottom - 3, 6, 4, 5)
        canvas.ellipse(x + 2, bottom - 2, 4, 2, 6)

    for x in (96, 250):
        for blade in range(-3, 4):
            canvas.line(x + blade, bottom, x + blade * 2, bottom - 8 + abs(blade), 3)

    canvas.outline(9, 0, bottom - 16, 255, bottom)
    canvas.save('bg_front', BG_JSON)


# ---- Sprites: one shared palette for the whole caravan -----------------------

CARAVAN_PALETTE = [
    (40, 32, 32),       # 1 outline
    (176, 136, 104),    # 2 brahmin hide
    (128, 96, 72),      # 3 brahmin shade
    (224, 208, 176),    # 4 horn / light
    (216, 200, 160),    # 5 canvas
    (168, 152, 120),    # 6 canvas shade
    (120, 84, 56),      # 7 wood
    (80, 56, 40),       # 8 wood dark
    (144, 144, 144),    # 9 metal
    (224, 176, 136),    # 10 skin light
    (152, 104, 72),     # 11 skin dark
    (72, 96, 136),      # 12 blue cloth
    (152, 64, 56),      # 13 red cloth
    (96, 112, 72),      # 14 green cloth
    (184, 136, 80),     # 15 leather
]


def make_brahmin():
    frames = 4
    canvas = Canvas(32, 32 * frames, CARAVAN_PALETTE)

    for frame in range(frames):
        oy = frame * 32
        stride = (0, 1, 0, -1)[frame]

        # Legs (back pair darker), stepping in opposite pairs
        for x, phase, color in ((9, 1, 3), (19, 1, 3), (11, -1, 2), (21, -1, 2)):
            offset = stride * phase
            canvas.rect(x + offset, oy + 22, x + 1 + offset, oy + 28, color)
            canvas.rect(x + offset, oy + 28, x + 1 + offset, oy + 28, 8)

        # Body
        canvas.ellipse(15, oy + 18, 10, 6, 2)
        canvas.rect(7, oy + 20, 23, oy + 23, 3)
        canvas.ellipse(15, oy + 16, 8, 3, 2)

        # Mottled hide
        for spot_x, spot_y in ((10, 15), (17, 17), (13, 20)):
            canvas.ellipse(spot_x, oy + spot_y, 2, 1.2, 3)

        # Tail
        canvas.line(5, oy + 15, 3, oy + 21, 3)
        canvas.set(3, oy + 22, 8)

        # Two heads on two necks, the far one higher and darker
        bob = (0, 1, 0, 1)[frame]
        canvas.line(21, oy + 14, 25, oy + 8 + bob, 3)
        canvas.line(22, oy + 14, 26, oy + 8 + bob, 3)
        canvas.ellipse(27, oy + 7 + bob, 3, 2.5, 3)
        canvas.line(26, oy + 4 + bob, 25, oy + 3 + bob, 4)
        canvas.line(28, oy + 4 + bob, 29, oy + 3 + bob, 4)
        canvas.set(28, oy + 7 + bob, 1)

        canvas.line(22, oy + 17, 27, oy + 16 - bob, 2)
        canvas.line(22, oy + 18, 27, oy + 17 - bob, 2)
        canvas.ellipse(28, oy + 16 - bob, 3, 2.5, 2)
        canvas.line(27, oy + 13 - bob, 26, oy + 12 - bob, 4)
        canvas.line(29, oy + 13 - bob, 30, oy + 12 - bob, 4)
        canvas.set(29, oy + 16 - bob, 1)
        canvas.set(30, oy + 17 - bob, 4)

    for frame in range(frames):
        canvas.outline(1, 0, frame * 32, 31, frame * 32 + 31)

    canvas.save('brahmin', '{\n    "type": "sprite",\n    "height": 32\n}\n')


def make_wagon():
    frames = 2
    canvas = Canvas(64, 32 * frames, CARAVAN_PALETTE)

    for frame in range(frames):
        oy = frame * 32

        # Canvas cover with ribs
        for x in range(10, 53):
            arch = int(3 * math.sin((x - 10) / 42 * math.pi))
            top = oy + 7 - arch

            for y in range(top, oy + 17):
                canvas.set(x, y, 6 if (x - 10) % 9 == 0 else 5)

        canvas.rect(40, oy + 8, 46, oy + 12, 9)            # scrap metal patch
        canvas.rect(50, oy + 9, 53, oy + 16, 8)            # dark front opening

        # Wagon bed, crates, hitch pole
        canvas.rect(7, oy + 17, 55, oy + 21, 7)
        canvas.rect(7, oy + 21, 55, oy + 21, 8)
        canvas.rect(2, oy + 12, 8, oy + 17, 8)
        canvas.rect(3, oy + 13, 7, oy + 16, 7)
        canvas.rect(55, oy + 19, 63, oy + 19, 8)
        canvas.set(4, oy + 11, 9)

        # Wheels with spokes that turn between frames
        for cx in (17, 45):
            canvas.ellipse(cx, oy + 24, 6, 6, 8)
            canvas.ellipse(cx, oy + 24, 4.5, 4.5, 0)

            for spoke in range(4):
                angle = spoke * math.pi / 4 + frame * math.pi / 8
                canvas.line(cx, oy + 24, round(cx + 4 * math.cos(angle)), round(oy + 24 + 4 * math.sin(angle)), 7)
                canvas.line(cx, oy + 24, round(cx - 4 * math.cos(angle)), round(oy + 24 - 4 * math.sin(angle)), 7)

            canvas.set(cx, oy + 24, 9)

    for frame in range(frames):
        canvas.outline(1, 0, frame * 32, 63, frame * 32 + 31)

    canvas.save('wagon', '{\n    "type": "sprite",\n    "height": 32\n}\n')


# One look per crew member, in the same order as crew_data.h:
# (skin, top, bottom, hat or hair color, head style, signature item)
CREW_LOOKS = [
    (10, 15, 8, 8, 'hat', 'holster'),       # Marlow: leather duster, wide hat, sidearm
    (11, 14, 8, 8, 'hair', 'scarf'),        # Juno: green scout jacket, red scarf
    (10, 13, 8, 0, 'bald', 'prod'),         # Big Tom: red shirt, big build, cattle prod
    (11, 5, 12, 8, 'hair', 'bag'),          # Doc Ines: pale coat, medic bag
    (10, 12, 15, 9, 'helmet', 'rifle'),     # Rook: NCR blue, steel helmet, rifle on his back
]

CREW_FRAMES = 4


def make_crew():
    canvas = Canvas(16, 32 * CREW_FRAMES * len(CREW_LOOKS), CARAVAN_PALETTE)

    for member, (skin, top, bottom, head, style, item) in enumerate(CREW_LOOKS):
        big = style == 'bald'

        for frame in range(CREW_FRAMES):
            oy = (member * CREW_FRAMES + frame) * 32
            stride = (-2, 0, 2, 0)[frame]
            lift = 1 if frame % 2 else 0     # the body rises as the legs pass
            by = oy - lift

            if item == 'rifle':
                canvas.line(3, by + 21, 12, by + 8, 7)
                canvas.line(10, by + 11, 12, by + 8, 9)

            # Legs and boots
            canvas.line(7, oy + 20, 7 + stride, oy + 28, bottom)
            canvas.line(8, oy + 20, 8 - stride, oy + 28, bottom)
            canvas.rect(6 + stride, oy + 29, 8 + stride, oy + 29, 8)
            canvas.rect(7 - stride, oy + 29, 9 - stride, oy + 29, 8)

            # Body with a belt
            canvas.rect(5 - big, by + 10, 10 + big, by + 20, top)
            canvas.rect(5 - big, by + 18, 10 + big, by + 18, 8)

            if top == 15:   # duster tails
                canvas.rect(4, by + 19, 11, by + 22, 15)

            # Signature items
            if item == 'holster':
                canvas.rect(10, by + 18, 11, by + 21, 8)
            elif item == 'scarf':
                canvas.rect(5, by + 9, 10, by + 10, 13)
                canvas.line(5, by + 10, 3 - (frame % 2), by + 13, 13)
            elif item == 'bag':
                canvas.rect(3, by + 15, 6, by + 19, 15)
                canvas.set(4, by + 17, 4)
                canvas.line(5, by + 11, 9, by + 15, 8)

            # Swinging arm
            canvas.line(8, by + 11, 8, by + 14, top)
            canvas.line(8, by + 14, 8 - stride, by + 18, skin)

            if item == 'prod':
                canvas.line(8 - stride, by + 18, 15, by + 10 - stride, 9)
                canvas.set(15, by + 10 - stride, 4)

            # Head
            canvas.ellipse(8, by + 6, 3, 3.2, skin)
            canvas.set(10, by + 6, 1)

            if style == 'hat':
                canvas.rect(3, by + 3, 13, by + 3, head)
                canvas.rect(5, by + 1, 11, by + 2, head)
            elif style == 'helmet':
                canvas.ellipse(8, by + 4, 4, 2.5, head)
                canvas.rect(4, by + 5, 12, by + 5, head)
            elif style == 'hair':
                canvas.rect(5, by + 2, 10, by + 4, head)
                canvas.rect(5, by + 4, 6, by + 7, head)

            canvas.outline(1, 0, oy, 15, oy + 31)

    canvas.save('crew', '{\n    "type": "sprite",\n    "height": 32\n}\n')


# ---- Landmarks: each stop's silhouette, seen on the horizon -----------------
# Each landmark is 64x128, stored as two 64x64 sprites (top half, bottom half),
# in the same order as the stops in trail_data.h.

LANDMARK_PALETTE = [
    (40, 32, 32),       # 1 outline
    (176, 168, 160),    # 2 concrete light
    (136, 128, 120),    # 3 concrete
    (104, 96, 96),      # 4 concrete dark
    (56, 48, 48),       # 5 window
    (128, 96, 64),      # 6 wood
    (88, 64, 48),       # 7 wood dark
    (152, 96, 64),      # 8 rust
    (208, 192, 160),    # 9 canvas
    (176, 176, 176),    # 10 metal
    (184, 64, 56),      # 11 red
    (248, 216, 96),     # 12 neon yellow
    (232, 104, 168),    # 13 neon pink
    (144, 120, 96),     # 14 ranger coat
    (80, 72, 72),       # 15 dark steel
]


def draw_windows(canvas, x0, y0, x1, y1, color, lit=None, step_x=5, step_y=6, chance=0.8):
    for y in range(y0, y1 - 2, step_y):
        for x in range(x0, x1 - 1, step_x):
            if random.random() < chance:
                canvas.rect(x, y, x + 1, y + 2, lit if lit and random.random() < 0.35 else color)


def landmark_shady_sands(c):
    c.rect(4, 104, 60, 127, 6)
    for x in range(4, 61, 4):
        c.rect(x, 100, x + 2, 104, 6)
    c.rect(28, 112, 36, 127, 7)
    c.line(46, 60, 46, 104, 10)
    for angle in range(4):
        a = angle * math.pi / 2 + 0.3
        c.line(46, 60, round(46 + 10 * math.cos(a)), round(60 + 10 * math.sin(a)), 9)


def landmark_necropolis(c):
    for left, width, top in ((2, 16, 60), (18, 18, 40), (38, 14, 74), (50, 12, 88)):
        for x in range(left, left + width):
            broken = random.randint(0, 6) if random.random() < 0.5 else 0
            c.rect(x, top + broken, x, 127, 4 if x > left + width - 4 else 3)
        draw_windows(c, left + 2, top + 8, left + width - 2, 124, 5)
    c.rect(0, 118, 63, 127, 4)


def landmark_hub(c):
    # Water tower above the walls
    c.rect(24, 40, 44, 58, 10)
    c.rect(24, 40, 44, 42, 15)
    for x in (26, 42):
        c.line(x, 58, x - 2, 100, 15)
    c.line(26, 70, 40, 90, 15)
    c.line(42, 70, 28, 90, 15)
    # Tents behind the wall
    for x in (8, 50):
        for row in range(10):
            c.line(x - row, 88 + row, x + row, 88 + row, 9)
    # Palisade wall and gate
    for x in range(0, 64, 3):
        c.rect(x, 98 - (x % 2) * 2, x + 1, 127, 6)
    c.rect(24, 108, 39, 127, 7)
    c.rect(22, 102, 41, 105, 7)


def landmark_baker(c):
    # The giant thermometer, stuck at 134
    c.rect(26, 6, 38, 118, 2)
    c.rect(27, 6, 28, 118, 3)
    c.rect(31, 14, 33, 96, 11)
    c.ellipse(32, 100, 4, 4, 11)
    c.rect(18, 22, 46, 34, 15)
    digits = {
        '1': ['.#.', '##.', '.#.', '.#.', '###'],
        '3': ['###', '..#', '###', '..#', '###'],
        '4': ['#.#', '#.#', '###', '..#', '..#'],
    }
    for index, digit in enumerate('134'):
        for row, pattern in enumerate(digits[digit]):
            for column, pixel in enumerate(pattern):
                if pixel == '#':
                    c.set(22 + index * 7 + column, 25 + row, 12)
    c.rect(10, 112, 54, 127, 4)
    draw_windows(c, 12, 116, 52, 126, 5, step_y=8)


def landmark_mojave_outpost(c):
    # Two giant NCR Rangers shaking hands over the road
    for side in (-1, 1):
        cx = 32 + side * 20
        c.rect(cx - 6, 44, cx + 6, 100, 14)        # duster
        c.rect(cx - 7, 90, cx + 7, 104, 14)
        c.rect(cx - 5, 104, cx - 2, 127, 15)        # legs
        c.rect(cx + 2, 104, cx + 5, 127, 15)
        c.ellipse(cx, 36, 5, 6, 15)                 # helmet
        c.rect(cx - 3 + side, 35, cx + 3 + side, 36, 11)   # glowing eyes
        c.rect(cx - 5, 43, cx + 5, 45, 15)          # gas mask collar
        c.line(cx - side * 6, 50, 32 - side * 2, 58, 14)   # reaching arm
        c.line(cx - side * 6, 51, 32 - side * 2, 59, 14)
    c.ellipse(32, 59, 3, 3, 15)                     # the handshake


def landmark_primm(c):
    # The Bison Steve Hotel with a roller coaster wrapped around it
    c.rect(28, 58, 62, 127, 3)
    c.rect(56, 58, 62, 127, 4)
    draw_windows(c, 31, 70, 55, 124, 5, lit=12)
    c.rect(30, 60, 56, 66, 11)
    for x in range(0, 64):
        track = 72 + int(18 * math.cos(x / 64 * 2 * math.pi) + 6 * math.sin(x / 11))
        c.set(x, track, 8)
        c.set(x, track + 1, 8)
        if x % 6 == 0:
            c.line(x, track + 2, x, 127, 7)


def landmark_sloan(c):
    # Quarry crane, conveyor, and gravel piles
    c.line(10, 30, 10, 127, 8)
    c.line(12, 30, 12, 127, 8)
    for y in range(34, 127, 8):
        c.line(10, y, 12, y + 6, 8)
    c.line(10, 30, 56, 38, 8)
    c.line(10, 32, 56, 40, 8)
    c.line(50, 40, 50, 70, 15)
    c.rect(47, 70, 53, 74, 15)
    c.line(20, 110, 44, 78, 7)
    c.line(21, 110, 45, 78, 7)
    for cx, width in ((34, 16), (54, 12)):
        for row in range(width):
            c.line(cx - row, 127 - width + row, cx + row, 127 - width + row, 2 if row < 3 else 3)
    c.rect(0, 104, 16, 127, 4)
    c.rect(0, 102, 17, 104, 10)


def landmark_new_vegas(c):
    # The Strip's skyline: the Lucky 38 in the middle, casinos around it
    for left, width, top, lit in ((0, 14, 64, 13), (46, 16, 56, 12), (14, 10, 80, 12)):
        c.rect(left, top, left + width, 127, 4)
        draw_windows(c, left + 2, top + 4, left + width - 1, 124, 5, lit=lit, step_x=4, step_y=5)
    c.rect(28, 30, 36, 127, 3)
    c.rect(34, 30, 36, 127, 4)
    c.ellipse(32, 26, 16, 5, 3)
    c.ellipse(32, 25, 14, 3, 2)
    for x in range(18, 47, 3):
        c.set(x, 28, 12)
    c.line(32, 6, 32, 20, 10)
    c.set(32, 5, 11)
    draw_windows(c, 29, 36, 34, 124, 5, lit=12, step_x=3, step_y=5)
    c.rect(0, 116, 63, 127, 6)   # Freeside's wall


LANDMARKS = [
    landmark_shady_sands, landmark_necropolis, landmark_hub, landmark_baker,
    landmark_mojave_outpost, landmark_primm, landmark_sloan, landmark_new_vegas,
]


def make_landmarks():
    canvas = Canvas(64, 128 * len(LANDMARKS), LANDMARK_PALETTE)
    random.seed(38)

    for index, draw in enumerate(LANDMARKS):
        piece = Canvas(64, 128, LANDMARK_PALETTE)
        draw(piece)
        piece.outline(1)

        for y in range(128):
            for x in range(64):
                canvas.set(x, index * 128 + y, piece.get(x, y))

    canvas.save('landmarks', '{\n    "type": "sprite",\n    "height": 64\n}\n')


# ---- Sky: sun, moon, stars, and clouds --------------------------------------

SKY_PALETTE = [
    (248, 224, 120),    # 1 sun
    (240, 168, 72),     # 2 sun glow
    (224, 224, 232),    # 3 moon
    (160, 168, 192),    # 4 moon shade
    (255, 255, 255),    # 5 star
    (160, 176, 208),    # 6 star dim
    (232, 224, 208),    # 7 cloud
    (192, 184, 184),    # 8 cloud shade
    (144, 136, 144),    # 9 cloud dark
]


def make_sun_moon():
    canvas = Canvas(16, 32, SKY_PALETTE)
    canvas.ellipse(7.5, 7.5, 6.5, 6.5, 2)
    canvas.ellipse(7.5, 7.5, 5, 5, 1)
    canvas.ellipse(7.5, 16 + 7.5, 5.5, 5.5, 3)
    for x, y in ((5, 21), (9, 25), (6, 26), (10, 20)):
        canvas.set(x, y, 4)
    canvas.save('sun_moon', '{\n    "type": "sprite",\n    "height": 16\n}\n')


def make_star():
    # Frame 0: a small cross with a bright center; frame 1: the same, glinting brighter
    canvas = Canvas(8, 16, SKY_PALETTE)

    for frame in range(2):
        oy = frame * 8
        canvas.set(3, oy + 3, 5)

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            canvas.set(3 + dx, oy + 3 + dy, 5 if frame else 6)

    canvas.save('star', '{\n    "type": "sprite",\n    "height": 8\n}\n')


def make_clouds():
    canvas = Canvas(32, 32, SKY_PALETTE)
    for index, puffs in enumerate(((6, 13, 20, 26), (7, 15, 24))):
        oy = index * 16
        for puff_index, px in enumerate(puffs):
            canvas.ellipse(px, oy + 7 - (puff_index % 2), 5, 3.5, 7)
        canvas.rect(puffs[0] - 3, oy + 10, puffs[-1] + 3, oy + 11, 8)
        canvas.rect(puffs[0], oy + 12, puffs[-1], oy + 12, 9)
    canvas.save('clouds', '{\n    "type": "sprite",\n    "height": 16\n}\n')


HUD_PALETTE = [
    (40, 32, 32),       # 1 outline
    (70, 255, 110),     # 2 Pip-Boy green
    (40, 150, 70),      # 3 green dark
    (24, 48, 32),       # 4 bar empty
    (232, 72, 56),      # 5 red
    (144, 40, 32),      # 6 red dark
    (248, 216, 96),     # 7 sun
    (232, 136, 64),     # 8 sunset
    (208, 216, 232),    # 9 moon
    (144, 152, 176),    # 10 moon shade
    (232, 224, 200),    # 11 bone
    (160, 160, 168),    # 12 steel
    (136, 88, 56),      # 13 brown
    (10, 22, 14),       # 14 panel
    (72, 112, 168),     # 15 blue
]


def make_health_bar():
    # Frames 0-14 are green bars from empty to full; 15-29 are the same in red
    levels = 15
    canvas = Canvas(32, 8 * levels * 2, HUD_PALETTE)

    for red in range(2):
        for level in range(levels):
            oy = (red * levels + level) * 8
            canvas.rect(0, oy + 1, 31, oy + 6, 1)
            canvas.rect(1, oy + 2, 30, oy + 5, 4)
            fill = round(30 * level / (levels - 1))

            if fill:
                canvas.rect(1, oy + 2, fill, oy + 5, 5 if red else 2)
                canvas.rect(1, oy + 5, fill, oy + 5, 6 if red else 3)

    canvas.save('health_bar', '{\n    "type": "sprite",\n    "height": 8\n}\n')


def make_sky_icon():
    # Frame 0: sun, 1: sunrise or sunset, 2: moon
    canvas = Canvas(16, 48, HUD_PALETTE)
    canvas.ellipse(7.5, 7.5, 4, 4, 7)

    for angle in range(8):
        a = angle * math.pi / 4
        canvas.set(round(7.5 + 6.5 * math.cos(a)), round(7.5 + 6.5 * math.sin(a)), 7)

    canvas.ellipse(7.5, 16 + 10, 5, 5, 8)
    canvas.rect(0, 16 + 11, 15, 16 + 15, 0)
    canvas.rect(1, 16 + 11, 14, 16 + 11, 8)
    canvas.ellipse(7.5, 32 + 7.5, 5, 5, 9)
    canvas.ellipse(9.5, 32 + 6, 4, 4, 0)
    canvas.set(5, 32 + 8, 10)
    canvas.outline(1)
    canvas.save('sky_icon', '{\n    "type": "sprite",\n    "height": 16\n}\n')


def make_dust():
    canvas = Canvas(8, 8, CARAVAN_PALETTE)
    canvas.ellipse(3.5, 3.5, 2.5, 1.5, 5)
    canvas.set(2, 3, 4)
    canvas.save('dust', '{\n    "type": "sprite",\n    "height": 8\n}\n')


# ---- Pip-Boy panel: the framed green screen behind menus and text -----------

def make_panel():
    palette = [
        (10, 22, 14),       # 1 screen
        (14, 30, 19),       # 2 scanline
        (28, 80, 44),       # 3 frame dark
        (60, 180, 96),      # 4 frame
        (110, 255, 150),    # 5 ornament
    ]
    canvas = Canvas(256, 256, palette)
    width, height = 240, 160

    for y in range(height):
        for x in range(width):
            canvas.set(x, y, 2 if y % 3 == 0 else 1)

    # Double frame: a dark outer line and a brighter inner one
    canvas.rect(0, 0, width - 1, 0, 3)
    canvas.rect(0, height - 1, width - 1, height - 1, 3)
    canvas.rect(0, 0, 0, height - 1, 3)
    canvas.rect(width - 1, 0, width - 1, height - 1, 3)
    canvas.rect(1, 1, width - 2, 1, 4)
    canvas.rect(1, height - 2, width - 2, height - 2, 4)
    canvas.rect(1, 1, 1, height - 2, 4)
    canvas.rect(width - 2, 1, width - 2, height - 2, 4)

    # Corner ornaments: a little knot of pixels in each corner
    knot = ['.##..', '#..#.', '#.##.', '.##.#', '...#.']

    for flip_x in (False, True):
        for flip_y in (False, True):
            for row, pattern in enumerate(knot):
                for column, pixel in enumerate(pattern):
                    if pixel == '#':
                        x = width - 3 - column if flip_x else 2 + column
                        y = height - 3 - row if flip_y else 2 + row
                        canvas.set(x, y, 5)

    canvas.save('bg_panel', BG_JSON)


# ---- Calendar, day numbers, and crew portraits for the travel HUD ----------

TINY_FONT = {
    'A': ['.#.', '#.#', '###', '#.#', '#.#'], 'B': ['##.', '#.#', '##.', '#.#', '##.'],
    'C': ['.##', '#..', '#..', '#..', '.##'], 'D': ['##.', '#.#', '#.#', '#.#', '##.'],
    'E': ['###', '#..', '##.', '#..', '###'], 'F': ['###', '#..', '##.', '#..', '#..'],
    'G': ['.##', '#..', '#.#', '#.#', '.##'], 'J': ['..#', '..#', '..#', '#.#', '.#.'],
    'L': ['#..', '#..', '#..', '#..', '###'], 'M': ['#.#', '###', '###', '#.#', '#.#'],
    'N': ['##.', '#.#', '#.#', '#.#', '#.#'], 'O': ['.#.', '#.#', '#.#', '#.#', '.#.'],
    'P': ['##.', '#.#', '##.', '#..', '#..'], 'R': ['##.', '#.#', '##.', '#.#', '#.#'],
    'S': ['.##', '#..', '.#.', '..#', '##.'], 'T': ['###', '.#.', '.#.', '.#.', '.#.'],
    'U': ['#.#', '#.#', '#.#', '#.#', '.#.'], 'V': ['#.#', '#.#', '#.#', '.#.', '.#.'],
    'Y': ['#.#', '#.#', '.#.', '.#.', '.#.'],
    '0': ['###', '#.#', '#.#', '#.#', '###'], '1': ['.#.', '##.', '.#.', '.#.', '###'],
    '2': ['##.', '..#', '.#.', '#..', '###'], '3': ['##.', '..#', '.#.', '..#', '##.'],
    '4': ['#.#', '#.#', '###', '..#', '..#'], '5': ['###', '#..', '##.', '..#', '##.'],
    '6': ['.##', '#..', '###', '#.#', '###'], '7': ['###', '..#', '.#.', '.#.', '.#.'],
    '8': ['###', '#.#', '###', '#.#', '###'], '9': ['###', '#.#', '###', '..#', '##.'],
}

MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

CALENDAR_PALETTE = [
    (40, 28, 24),       # 1 outline
    (152, 64, 48),      # 2 header
    (248, 240, 216),    # 3 paper
    (208, 196, 168),    # 4 paper shade
    (160, 160, 168),    # 5 rings
    (64, 40, 32),       # 6 ink
]


def draw_tiny(canvas, text, x, y, color, scale=1):
    for letter in text:
        for row, pattern in enumerate(TINY_FONT[letter]):
            for column, pixel in enumerate(pattern):
                if pixel == '#':
                    canvas.rect(x + column * scale, y + row * scale,
                                x + column * scale + scale - 1, y + row * scale + scale - 1, color)
        x += 4 * scale


def make_calendar():
    canvas = Canvas(32, 32 * 12, CALENDAR_PALETTE)

    for month, name in enumerate(MONTHS):
        oy = month * 32
        canvas.rect(3, oy + 5, 28, oy + 28, 3)
        canvas.rect(3, oy + 26, 28, oy + 28, 4)
        canvas.rect(3, oy + 5, 28, oy + 12, 2)
        draw_tiny(canvas, name, 10, oy + 7, 3)
        canvas.outline(1, 0, oy, 31, oy + 31)

        for ring_x in (9, 22):
            canvas.rect(ring_x, oy + 2, ring_x + 1, oy + 6, 5)
            canvas.set(ring_x, oy + 1, 1)

    canvas.save('calendar', '{\n    "type": "sprite",\n    "height": 32\n}\n')

    # Day numbers: 8x16 digits in ink, drawn over the calendar's paper
    digits = Canvas(8, 16 * 10, CALENDAR_PALETTE)

    for number in range(10):
        draw_tiny(digits, str(number), 1, number * 16 + 3, 6, 2)

    digits.save('calendar_digits', '{\n    "type": "sprite",\n    "height": 16\n}\n')


PORTRAIT_PALETTE = [
    (32, 24, 24),       # 1 outline
    (232, 184, 144),    # 2 skin light
    (200, 148, 112),    # 3 skin light shade
    (160, 108, 76),     # 4 skin dark
    (124, 80, 56),      # 5 skin dark shade
    (56, 40, 32),       # 6 hair
    (120, 84, 56),      # 7 leather
    (168, 64, 56),      # 8 red
    (96, 120, 72),      # 9 green
    (72, 96, 144),      # 10 blue
    (220, 216, 200),    # 11 pale coat
    (150, 150, 160),    # 12 steel
    (160, 160, 160),    # 13 grey light
    (112, 112, 112),    # 14 grey
    (72, 72, 72),       # 15 grey dark
]

# (skin, skin shade, clothes, hair or hat color, style), in crew_data.h order
PORTRAITS = [
    (2, 3, 7, 7, 'hat'),        # Marlow
    (4, 5, 9, 6, 'hair'),       # Juno
    (2, 3, 8, 0, 'bald'),       # Big Tom
    (4, 5, 11, 6, 'bun'),       # Doc Ines
    (2, 3, 10, 12, 'helmet'),   # Rook
]

GREYS = {2: 13, 3: 14, 4: 14, 5: 15, 6: 15, 7: 14, 8: 14, 9: 14, 10: 14, 11: 13, 12: 13}


def make_portraits():
    count = len(PORTRAITS)
    canvas = Canvas(16, 16 * count * 2, PORTRAIT_PALETTE)

    for index, (skin, shade, clothes, hair, style) in enumerate(PORTRAITS):
        face = Canvas(16, 16, PORTRAIT_PALETTE)
        face.rect(2, 12, 13, 15, clothes)               # shoulders
        face.rect(6, 10, 9, 12, shade)                  # neck
        face.ellipse(7.5, 7, 4, 4.5, skin)              # head
        face.rect(9, 5, 11, 10, shade)                  # shadow on one side
        face.set(6, 7, 1)
        face.set(9, 7, 1)
        face.rect(7, 10, 8, 10, shade)

        if style == 'hat':
            face.rect(1, 3, 14, 3, hair)
            face.rect(4, 0, 11, 2, hair)
        elif style == 'hair':
            face.rect(3, 2, 12, 4, hair)
            face.rect(3, 4, 4, 9, hair)
            face.rect(11, 4, 12, 8, hair)
        elif style == 'bun':
            face.rect(3, 2, 12, 4, hair)
            face.ellipse(7.5, 1, 2.5, 1.5, hair)
        elif style == 'helmet':
            face.ellipse(7.5, 3.5, 5, 3, hair)
            face.rect(2, 4, 13, 5, hair)

        face.outline(1)

        for y in range(16):
            for x in range(16):
                color = face.get(x, y)
                canvas.set(x, index * 16 + y, color)
                canvas.set(x, (count + index) * 16 + y, GREYS.get(color, color))

    canvas.save('portraits', '{\n    "type": "sprite",\n    "height": 16\n}\n')


# ---- Banners and speech bubbles over the travel scene -----------------------

def make_banner():
    # Frames: 0 left end, 1 middle, 2 right end (16x16 each)
    canvas = Canvas(16, 48, HUD_PALETTE)

    for frame in range(3):
        oy = frame * 16
        canvas.rect(0, oy + 2, 15, oy + 13, 14)
        canvas.rect(0, oy + 1, 15, oy + 1, 2)
        canvas.rect(0, oy + 14, 15, oy + 14, 2)
        canvas.rect(0, oy, 15, oy, 1)
        canvas.rect(0, oy + 15, 15, oy + 15, 1)

    for frame, edge, inner in ((0, 0, 1), (2, 15, 14)):
        oy = frame * 16
        canvas.rect(edge, oy, edge, oy + 15, 1)
        canvas.rect(inner, oy + 1, inner, oy + 14, 2)
        canvas.set(inner + (1 if frame == 0 else -1), oy + 2, 3)
        canvas.set(inner + (1 if frame == 0 else -1), oy + 13, 3)

    canvas.save('banner', '{\n    "type": "sprite",\n    "height": 16\n}\n')

    # Icons: 0 skull, 1 radiation, 2 canteen, 3 meat, 4 wrench, 5 broken heart
    icons = Canvas(16, 16 * 6, HUD_PALETTE)
    oy = 0
    icons.ellipse(7.5, oy + 6.5, 5, 4.5, 11)
    icons.rect(5, oy + 10, 10, oy + 13, 11)
    icons.rect(5, oy + 6, 6, oy + 7, 14)
    icons.rect(9, oy + 6, 10, oy + 7, 14)
    icons.set(7, oy + 9, 14)
    icons.set(8, oy + 9, 14)
    for x in (6, 8):
        icons.set(x, oy + 13, 14)
    oy = 16
    icons.ellipse(7.5, oy + 7.5, 6.5, 6.5, 7)
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            radius = math.hypot(dx, dy)
            angle = math.degrees(math.atan2(dy, dx)) % 120
            if 2.2 <= radius <= 5.8 and 30 <= angle <= 90:
                icons.set(x, oy + y, 1)
    icons.ellipse(7.5, oy + 7.5, 1.3, 1.3, 1)
    oy = 32
    icons.ellipse(7.5, oy + 9, 5, 5, 15)
    icons.rect(6, oy + 1, 9, oy + 4, 12)
    icons.rect(4, oy + 8, 11, oy + 8, 12)
    oy = 48
    icons.ellipse(8.5, oy + 6.5, 5, 4, 5)
    icons.ellipse(8.5, oy + 6.5, 3, 2, 6)
    icons.line(4, oy + 10, 1, oy + 14, 11)
    icons.set(1, oy + 15, 11)
    oy = 64
    icons.line(3, oy + 12, 10, oy + 5, 12)
    icons.line(4, oy + 12, 11, oy + 5, 12)
    icons.ellipse(11.5, oy + 4, 3, 3, 12)
    icons.rect(11, oy + 2, 13, oy + 4, 0)
    oy = 80
    icons.ellipse(5, oy + 6, 3.5, 3.5, 5)
    icons.ellipse(10, oy + 6, 3.5, 3.5, 5)
    for row in range(6):
        icons.line(2 + row, oy + 8 + row, 13 - row, oy + 8 + row, 5)
    icons.line(8, oy + 3, 6, oy + 7, 14)
    icons.line(6, oy + 7, 9, oy + 10, 14)
    icons.line(9, oy + 10, 7, oy + 14, 14)
    for frame in range(6):
        icons.outline(1, 0, frame * 16, 15, frame * 16 + 15)
    icons.save('banner_icons', '{\n    "type": "sprite",\n    "height": 16\n}\n')


def make_bubble():
    # Frames: 0 left end, 1 middle, 2 right end (8x16), plus a tail (8x8, separate)
    canvas = Canvas(8, 48, HUD_PALETTE)

    for frame in range(3):
        oy = frame * 16
        canvas.rect(0, oy + 3, 7, oy + 12, 14)
        canvas.rect(0, oy + 2, 7, oy + 2, 2)
        canvas.rect(0, oy + 13, 7, oy + 13, 2)

    for frame, edge in ((0, 0), (2, 7)):
        oy = frame * 16
        step = 1 if frame == 0 else -1
        canvas.rect(edge, oy, edge, oy + 15, 0)
        canvas.rect(edge + step, oy + 2, edge + step, oy + 2, 0)
        canvas.rect(edge + step, oy + 13, edge + step, oy + 13, 0)
        canvas.rect(edge + step, oy + 4, edge + step, oy + 11, 2)
        canvas.set(edge + 2 * step, oy + 3, 2)
        canvas.set(edge + 2 * step, oy + 12, 2)
        canvas.rect(edge, oy + 5, edge, oy + 10, 0)

    canvas.save('bubble', '{\n    "type": "sprite",\n    "height": 16\n}\n')

    tail = Canvas(8, 8, HUD_PALETTE)
    for row in range(4):
        tail.rect(row, row, 7 - row, row, 14)
        tail.set(row, row, 2)
        tail.set(7 - row, row, 2)
    tail.rect(3, 4, 4, 4, 2)
    tail.save('bubble_tail', '{\n    "type": "sprite",\n    "height": 8\n}\n')


# ---- Campfire -----------------------------------------------------------------

FIRE_PALETTE = [
    (40, 24, 24),       # 1 outline
    (255, 240, 150),    # 2 flame core
    (250, 190, 70),     # 3 flame
    (236, 112, 48),     # 4 flame edge
    (104, 72, 48),      # 5 log
    (72, 48, 32),       # 6 log dark
    (255, 136, 56),     # 7 ember
    (128, 120, 112),    # 8 stone
    (88, 82, 78),       # 9 stone dark
]


def make_fire():
    frames = 4
    canvas = Canvas(32, 32 * frames, FIRE_PALETTE)

    for frame in range(frames):
        oy = frame * 32
        random.seed(100 + frame)

        # Flames: layered tongues that flicker from frame to frame
        for layer, (color, height, width) in enumerate(((4, 20, 7), (3, 15, 5), (2, 9, 3))):
            for tongue in range(-1, 2):
                top = 24 - height + random.randint(-2, 2) + abs(tongue) * 3
                cx = 16 + tongue * (width // 2 + 1) + random.randint(-1, 1)

                for y in range(top, 25):
                    half = max(0, int(width * (y - top) / max(height, 1) / 2 + 0.5)) - abs(tongue)
                    if half >= 0:
                        canvas.rect(cx - half, oy + y, cx + half, oy + y, color)

        # Crossed logs and a ring of stones
        canvas.line(8, oy + 27, 24, oy + 23, 5)
        canvas.line(8, oy + 26, 24, oy + 22, 6)
        canvas.line(8, oy + 23, 24, oy + 27, 5)
        canvas.line(8, oy + 22, 24, oy + 26, 6)
        canvas.set(14 + frame % 3, oy + 25, 7)
        canvas.set(18 - frame % 2, oy + 24, 7)

        for stone_x in range(5, 28, 5):
            canvas.ellipse(stone_x, oy + 28, 2.5, 1.8, 8)
            canvas.set(stone_x, oy + 29, 9)

        canvas.outline(1, 0, oy, 31, oy + 31)

    canvas.save('fire', '{\n    "type": "sprite",\n    "height": 32\n}\n')

    sparks = Canvas(8, 16, FIRE_PALETTE)
    sparks.rect(3, 3, 4, 4, 7)
    sparks.set(3, 8 + 3, 2)
    sparks.save('spark', '{\n    "type": "sprite",\n    "height": 8\n}\n')


# ---- Title logo -------------------------------------------------------------
# Drawn in our own chunky lettering (not the official Fallout logo), cut into
# 32x32 sprites: 6 across and 2 down, stored top to bottom.

LOGO_PALETTE = [
    (24, 16, 16),       # 1 outline
    (248, 240, 208),    # 2 metal highlight
    (216, 200, 160),    # 3 metal
    (168, 144, 104),    # 4 metal shade
    (112, 88, 64),      # 5 metal dark
    (70, 255, 110),     # 6 Pip-Boy green
    (40, 150, 70),      # 7 green dark
]

LOGO_GLYPHS = {
    'F': ['#####', '#....', '#....', '####.', '#....', '#....', '#....'],
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'L': ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
    'C': ['.####', '#....', '#....', '#....', '#....', '#....', '.####'],
    'R': ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
    'V': ['#...#', '#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..'],
    'N': ['#...#', '##..#', '#.#.#', '#.#.#', '#..##', '#...#', '#...#'],
    'I': ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'],
    ' ': ['...', '...', '...', '...', '...', '...', '...'],
}


def draw_logo_text(canvas, text, x, y, scale, spacing, colors):
    for letter in text:
        glyph = LOGO_GLYPHS[letter]

        for row, pattern in enumerate(glyph):
            for column, pixel in enumerate(pattern):
                if pixel == '#':
                    for dy in range(scale):
                        # Metal shading: bright on top, darker toward the bottom
                        shade = colors[min((row * scale + dy) * len(colors) // (7 * scale), len(colors) - 1)]
                        canvas.rect(x + column * scale, y + row * scale + dy,
                                    x + column * scale + scale - 1, y + row * scale + dy, shade)

        x += len(glyph[0]) * scale + spacing

    return x


def make_logo():
    width, height = 192, 64
    logo = Canvas(width, height, LOGO_PALETTE)

    # "FALLOUT": 7 letters, 5 wide at scale 4 with 3 pixels between = 158 pixels
    draw_logo_text(logo, 'FALLOUT', (width - 158) // 2, 2, 4, 3, [2, 3, 3, 4, 4, 5])

    # "CARAVAN TRAIL" at scale 2
    text_width = sum(len(LOGO_GLYPHS[letter][0]) * 2 + 2 for letter in 'CARAVAN TRAIL') - 2
    draw_logo_text(logo, 'CARAVAN TRAIL', (width - text_width) // 2, 40, 2, 2, [6, 6, 7])
    logo.rect(8, 36, width - 9, 36, 7)
    logo.rect(8, 57, width - 9, 57, 7)
    logo.outline(1)

    # Cut into 32x32 sprites, left to right, then the second row
    columns, rows = width // 32, height // 32
    sheet = Canvas(32, 32 * columns * rows, LOGO_PALETTE)

    for row in range(rows):
        for column in range(columns):
            index = row * columns + column

            for y in range(32):
                for x in range(32):
                    sheet.set(x, index * 32 + y, logo.get(column * 32 + x, row * 32 + y))

    sheet.save('logo', '{\n    "type": "sprite",\n    "height": 32\n}\n')


if __name__ == '__main__':
    make_sky()
    make_mid()
    make_near()
    make_front()
    make_brahmin()
    make_wagon()
    make_crew()
    make_dust()
    make_health_bar()
    make_sky_icon()
    make_landmarks()
    make_sun_moon()
    make_star()
    make_clouds()
    make_logo()
    make_panel()
    make_calendar()
    make_portraits()
    make_banner()
    make_bubble()
    make_fire()
    print('Placeholder art written to graphics/')
