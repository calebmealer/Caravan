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

    # Clouds
    for cx, cy, width in ((30, 10, 26), (120, 18, 34), (200, 8, 22)):
        for puff in range(0, width, 6):
            canvas.ellipse(cx + puff, cy + (2 if puff % 12 else 0), 6, 3, 8)

        canvas.rect(cx - 2, cy + 3, cx + width + 2, cy + 4, 9)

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

        # Tail
        canvas.line(5, oy + 15, 3, oy + 21, 3)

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
# (skin, top, bottom, hat or hair color, hat style)
CREW_LOOKS = [
    (10, 15, 8, 8, 'hat'),          # Marlow: leather duster and a wide hat
    (11, 14, 8, 8, 'hair'),         # Juno: green scout jacket
    (10, 13, 8, 0, 'bald'),         # Big Tom: red shirt, big build
    (11, 5, 12, 8, 'hair'),         # Doc Ines: pale coat
    (10, 12, 15, 9, 'helmet'),      # Rook: NCR blue and a steel helmet
]


def make_crew():
    frames = 2
    canvas = Canvas(16, 32 * frames * len(CREW_LOOKS), CARAVAN_PALETTE)

    for member, (skin, top, bottom, head, style) in enumerate(CREW_LOOKS):
        big = style == 'bald'

        for frame in range(frames):
            oy = (member * frames + frame) * 32
            stride = 2 if frame else -2

            # Legs and boots
            canvas.line(7, oy + 20, 7 + stride, oy + 28, bottom)
            canvas.line(8, oy + 20, 8 - stride, oy + 28, bottom)
            canvas.rect(6 + stride, oy + 29, 8 + stride, oy + 29, 8)
            canvas.rect(7 - stride, oy + 29, 9 - stride, oy + 29, 8)

            # Body and swinging arm
            canvas.rect(5 - big, oy + 10, 10 + big, oy + 20, top)
            canvas.line(7, oy + 12, 7 - stride, oy + 18, skin)

            if top == 15:   # duster tails
                canvas.rect(4, oy + 19, 11, oy + 22, 15)

            # Head
            canvas.ellipse(8, oy + 6, 3, 3.2, skin)
            canvas.set(10, oy + 6, 1)

            if style == 'hat':
                canvas.rect(3, oy + 3, 13, oy + 3, head)
                canvas.rect(5, oy + 1, 11, oy + 2, head)
            elif style == 'helmet':
                canvas.ellipse(8, oy + 4, 4, 2.5, head)
            elif style == 'hair':
                canvas.rect(5, oy + 2, 10, oy + 4, head)
                canvas.rect(5, oy + 4, 6, oy + 7, head)

            canvas.outline(1, 0, oy, 15, oy + 31)

    canvas.save('crew', '{\n    "type": "sprite",\n    "height": 32\n}\n')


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
    print('Placeholder art written to graphics/')
