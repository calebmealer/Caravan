"""
Builds the web version's pictures and sounds into web/assets/. Run it from the
project folder:

    python tools/make_web_assets.py

Sprites are converted from the GBA art in graphics/ (so art changes there carry
over); the four background layers are drawn here, wide, for the phone screen.
Music is rendered from the tracker songs in audio/ to MP3, which iPhones play.

Once you replace any file in web/assets/ with your own art or audio, remove it
from the lists below so this script doesn't draw over it.
"""

import os
import random
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_placeholder_art as art  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GRAPHICS = os.path.join(ROOT, 'graphics')
AUDIO = os.path.join(ROOT, 'audio')
IMG_OUT = os.path.join(ROOT, 'web', 'assets', 'img')
AUDIO_OUT = os.path.join(ROOT, 'web', 'assets', 'audio')

SPRITES = [
    'wagon', 'brahmin', 'crew', 'dust', 'landmarks', 'sun_moon', 'star', 'clouds', 'fire', 'spark',
    'portraits', 'calendar', 'calendar_digits', 'banner_icons', 'sky_icon', 'logo',
]

# The scene is 432x200; backgrounds are 512 wide and repeat
WIDTH = 512
HEIGHT = 200


def save_png(canvas, name):
    image = Image.new('RGBA', (canvas.width, canvas.height))
    pixels = image.load()

    for y in range(canvas.height):
        for x in range(canvas.width):
            index = canvas.pixels[y][x]

            if index:
                r, g, b = canvas.palette[index]
                pixels[x, y] = (r & 0xF8, g & 0xF8, b & 0xF8, 255)

    image.save(os.path.join(IMG_OUT, name + '.png'))


def convert_sprite(name):
    image = Image.open(os.path.join(GRAPHICS, name + '.bmp')).convert('RGBA')
    pixels = image.load()

    for y in range(image.size[1]):
        for x in range(image.size[0]):
            if pixels[x, y][:3] == (248, 0, 248):
                pixels[x, y] = (0, 0, 0, 0)

    # The logo is stored as 32x32 pieces for the GBA; put it back together
    if name == 'logo':
        whole = Image.new('RGBA', (192, 64))

        for index in range(12):
            piece = image.crop((0, index * 32, 32, index * 32 + 32))
            whole.paste(piece, ((index % 6) * 32, (index // 6) * 32))

        image = whole

    image.save(os.path.join(IMG_OUT, name + '.png'))


def wave(x, divisor, phase=0.0):
    return art.math.sin((x / WIDTH) * 2 * art.math.pi * divisor + phase)


def make_sky():
    palette = [
        (96, 128, 160), (128, 152, 176), (168, 176, 184), (208, 192, 160),
        (136, 104, 112), (104, 80, 96), (80, 64, 80),
    ]
    canvas = art.Canvas(WIDTH, HEIGHT, palette)
    bands = [(0, 1), (34, 2), (66, 3), (94, 4)]
    horizon = 122

    for y in range(horizon):
        for x in range(WIDTH):
            color = 1

            for index, (start, band_color) in enumerate(bands):
                if y >= start:
                    color = band_color

                if index + 1 < len(bands):
                    next_start, next_color = bands[index + 1]

                    if next_start - 8 <= y < next_start and y >= start and art.dither(x, y, (y - next_start + 8) * 2):
                        color = next_color

            canvas.set(x, y, color)

    for x in range(WIDTH):
        height = 18 + 9 * wave(x, 3) + 6 * wave(x, 7, 1.3) + 3 * wave(x, 17, 0.4)
        top = 112 - int(max(height, 4) // 3 * 3)

        for y in range(top, horizon):
            color = 6

            if y < top + 2:
                color = 5
            elif art.dither(x, y, max(0, min(16, (y - top) - 6))):
                color = 7

            canvas.set(x, y, color)

    save_png(canvas, 'bg_sky')


def make_mid():
    palette = [
        (184, 160, 120), (160, 136, 104), (136, 128, 120), (104, 96, 96), (64, 56, 56),
        (144, 88, 64), (104, 72, 56), (152, 152, 144), (176, 72, 64), (216, 208, 184), (48, 40, 40),
    ]
    canvas = art.Canvas(WIDTH, HEIGHT, palette)
    random.seed(15)
    ground = 116

    for y in range(ground, 146):
        for x in range(WIDTH):
            canvas.set(x, y, 2 if art.dither(x, y, 4 + (y - ground) // 3) else 1)

    for left, width, height in ((12, 26, 32), (44, 14, 20), (150, 34, 40), (190, 18, 26),
                                (286, 22, 30), (318, 30, 44), (402, 16, 22), (452, 26, 34)):
        top = ground - height

        for x in range(left, left + width):
            broken = random.randint(0, 6) if random.random() < 0.6 else 0

            for y in range(top + broken, ground):
                canvas.set(x, y, 4 if x > left + width - 5 else 3)

        for wy in range(top + 6, ground - 4, 7):
            for wx in range(left + 3, left + width - 6, 6):
                if random.random() < 0.8:
                    canvas.rect(wx, wy, wx + 2, wy + 3, 5)

    for left in (94, 364):
        top = ground - 30
        canvas.rect(left, top, left + 30, top + 14, 10)
        canvas.rect(left + 2, top + 2, left + 16, top + 12, 9)
        canvas.rect(left + 18, top + 4, left + 28, top + 6, 6)
        canvas.rect(left + 18, top + 9, left + 26, top + 10, 6)
        canvas.rect(left + 5, top + 15, left + 6, ground - 1, 7)
        canvas.rect(left + 24, top + 15, left + 25, ground - 1, 7)

    for base in (238, 496):
        top = ground - 42

        for y in range(top, ground):
            spread = (y - top) // 4
            canvas.set(base - 2 - spread, y, 8)
            canvas.set(base + 2 + spread, y, 8)

            if y % 6 == 0:
                canvas.line(base - 2 - spread, y, base + 2 + spread, y, 8)

        canvas.rect(base - 10, top + 4, base + 10, top + 5, 8)

    for base in (70, 132, 262, 430):
        canvas.line(base, ground, base, ground - 16, 7)
        canvas.line(base, ground - 10, base - 5, ground - 15, 7)
        canvas.line(base, ground - 7, base + 4, ground - 13, 7)

    canvas.outline(11, 0, 0, WIDTH - 1, ground - 1)
    save_png(canvas, 'bg_mid')


def make_near():
    palette = [
        (200, 176, 136), (168, 144, 104), (136, 112, 88), (88, 84, 80), (72, 68, 64), (56, 52, 48),
        (184, 160, 96), (112, 120, 88), (80, 88, 64), (120, 112, 104), (40, 36, 36), (152, 152, 144),
        (240, 232, 216), (104, 72, 56),
    ]
    canvas = art.Canvas(WIDTH, HEIGHT, palette)
    random.seed(61)
    road_top, road_bottom = 140, 160

    for x in range(WIDTH):
        for y in range(road_top - 8, road_top):
            canvas.set(x, y, 1 if y < road_top - 4 else 2)

        for y in range(road_top, road_bottom):
            canvas.set(x, y, 5 if art.dither(x, y, 5) else 4)

        for y in range(road_bottom, HEIGHT):
            canvas.set(x, y, 3 if art.dither(x, y, 6) else 2)

        canvas.set(x, road_top, 6)

        if (x // 16) % 2 == 0:
            canvas.set(x, road_top + 9, 7)
            canvas.set(x, road_top + 10, 7)

    for _ in range(28):
        x, y = random.randint(0, WIDTH - 1), random.randint(road_top + 2, road_bottom - 2)

        for _ in range(random.randint(4, 9)):
            canvas.set(x % WIDTH, y, 6)
            x += 1
            y = min(max(y + random.choice((-1, 0, 1)), road_top + 1), road_bottom - 1)

    for x in (40, 170, 330, 450):
        canvas.ellipse(x, road_bottom - 4, 4, 1.5, 6)

    for x in (84, 224, 356, 480):
        canvas.ellipse(x, road_top - 5, 4, 2, 8)

    # Interstate 15 signs
    for sign_x in (130, 390):
        sign_y = road_top - 22
        canvas.rect(sign_x, sign_y, sign_x + 1, road_top - 4, 14)
        canvas.ellipse(sign_x + 0.5, sign_y + 2, 7, 6, 12)
        canvas.ellipse(sign_x + 0.5, sign_y + 2, 5.5, 4.5, 13)

        for x, y in ((127, 50), (127, 51), (127, 52), (127, 53), (127, 54), (129, 50), (130, 50), (131, 50),
                     (129, 51), (129, 52), (130, 52), (131, 53), (131, 54), (130, 54), (129, 54)):
            canvas.set(x + 1 + sign_x - 130, y + sign_y - 50, 11)

    canvas.outline(11, 0, road_top - 30, WIDTH - 1, road_top - 1)
    save_png(canvas, 'bg_near')


def make_front():
    palette = [
        (168, 144, 104), (136, 112, 88), (112, 120, 88), (80, 88, 64), (136, 128, 120),
        (104, 96, 96), (232, 192, 72), (216, 104, 72), (40, 36, 36),
    ]
    canvas = art.Canvas(WIDTH, HEIGHT, palette)
    random.seed(7)
    bottom = HEIGHT - 1

    for x in range(WIDTH):
        rise = int(22 + 4 * wave(x, 5) + 2 * wave(x, 11, 0.7))

        for y in range(bottom - rise, bottom + 1):
            canvas.set(x, y, 2 if art.dither(x, y, 6) else 1)

    for x in range(10, WIDTH, 52):
        cx = x + random.randint(-8, 8)
        canvas.ellipse(cx, bottom - 24, 12, 8, 3)
        canvas.ellipse(cx + 4, bottom - 21, 8, 5, 4)

        for flower in range(5):
            fx = cx - 8 + flower * 4 + random.randint(-1, 1)
            canvas.set(fx, bottom - 30 + random.randint(0, 4), 7 if flower % 2 else 8)

    for x in (36, 150, 260, 380, 470):
        canvas.ellipse(x, bottom - 21, 7, 4, 5)
        canvas.ellipse(x + 2, bottom - 20, 5, 2, 6)

    for x in (96, 210, 330, 440):
        for blade in range(-3, 4):
            canvas.line(x + blade, bottom - 18, x + blade * 2, bottom - 28 + abs(blade), 3)

    canvas.outline(9, 0, bottom - 40, WIDTH - 1, bottom)
    save_png(canvas, 'bg_front')


# ---- Far scenery: drawn in natural colors; the game adds haze and light ------
# Each is 512 wide and repeats. The game shows bg_far_california before the
# Mojave Outpost and bg_far_mojave after it.

def wrap(x):
    return x % WIDTH


def facing(tops, x, reach=3):
    """How a hillside faces the light (from the upper left): above 0 is lit, below 0 in shadow."""
    return tops[wrap(x + reach)] - tops[wrap(x - reach)]


def smooth_noise(seed, count):
    """A repeating, gently wandering line of values between -1 and 1."""
    rng = random.Random(seed)
    points = [rng.uniform(-1, 1) for _ in range(count)]

    def value(x):
        position = (x % WIDTH) / WIDTH * count
        index = int(position)
        t = position - index
        t = t * t * (3 - 2 * t)
        return points[index % count] * (1 - t) + points[(index + 1) % count] * t

    return value


def make_ridge():
    """The farthest mountains: a pale, jagged range right on the horizon."""
    palette = [(186, 160, 168), (150, 126, 146), (168, 144, 158), (204, 184, 184), (138, 116, 138)]
    canvas = art.Canvas(WIDTH, HEIGHT, palette)
    base = 124
    rough = smooth_noise(4, 64)
    tops = [int(base - (30 + 12 * wave(x, 2, 0.5) + 7 * wave(x, 5, 1.7) + 6 * abs(wave(x, 11, 0.2)) + 3 * rough(x)))
            for x in range(WIDTH)]

    for x in range(WIDTH):
        top = tops[x]
        light = facing(tops, x, 2)

        for y in range(top, base):
            depth = y - top
            color = 1 if light > 0 else 5 if light < -3 else 2
            if light == 0:
                color = 3
            if depth < 1 and light >= 0:
                color = 4
            # Mist gathers at the foot of the range
            if depth > 14 and art.dither(x, y, min(16, (depth - 14) // 2 + 2)):
                color = 3
            canvas.set(x, y, color)

    save_png(canvas, 'bg_ridge')


def make_far_mojave():
    """Red-rock buttes and spires rising from slopes of fallen rock, lit from the left."""
    palette = [
        (240, 176, 112),   # 1 rim light
        (210, 128, 80),    # 2 lit face
        (160, 90, 68),     # 3 shadow face
        (116, 64, 58),     # 4 deep shadow
        (188, 118, 82),    # 5 talus light
        (142, 90, 72),     # 6 talus shade
        (190, 112, 76),    # 7 strata on the lit face
        (200, 146, 104),   # 8 plain
        (172, 122, 92),    # 9 plain dark
        (226, 150, 96),    # 10 talus highlight
    ]
    canvas = art.Canvas(WIDTH, HEIGHT, palette)
    rng = random.Random(300)
    ground = 122

    # (center, top width, top y, where the walls meet the slope)
    buttes = [(70, 40, 62, 96), (112, 7, 70, 98), (124, 9, 76, 100), (256, 58, 72, 101),
              (376, 26, 56, 96), (404, 8, 74, 99), (470, 64, 88, 105)]

    for center, width, top, wall_bottom in buttes:
        edge_noise = [rng.choice((0, 0, 0, 1, 1, 2)) for _ in range(wall_bottom - top + 1)]
        crown = [rng.choice((0, 0, 0, 0, 1, 2, 3)) for _ in range(width + 8)]

        # Talus: a concave skirt of fallen rock spreading from the base of the walls
        for y in range(wall_bottom - 4, ground):
            d = (y - (wall_bottom - 4)) / (ground - wall_bottom + 4)
            spread = 4 + (d ** 1.6) * (ground - wall_bottom) * 2.4
            left, right = center - width / 2 - spread, center + width / 2 + spread
            for x in range(int(left), int(right) + 1):
                across = (x - left) / max(right - left, 1)
                color = 5 if across < 0.45 else 6
                if across < 0.12 and art.dither(x, y, 6):
                    color = 10
                if rng.random() < 0.05:
                    color = 6 if color != 6 else 4
                canvas.set(wrap(x), y, color)

        # The walls: slightly wider toward the base, rough at the edges
        for y in range(top, wall_bottom + 1):
            flare = (y - top) / max(wall_bottom - top, 1) * 3
            half = width / 2 + flare
            left = int(center - half) + edge_noise[y - top]
            right = int(center + half) - edge_noise[(y - top + 3) % len(edge_noise)]
            for x in range(left, right + 1):
                across = (x - left) / max(right - left, 1)
                crown_drop = crown[min(max(x - int(center - width / 2), 0), len(crown) - 1)]
                if y < top + crown_drop:
                    continue
                color = 2 if across < 0.45 else 3 if across < 0.8 else 4
                if y <= top + crown_drop + 1:
                    color = 1 if across < 0.6 else 3
                elif across < 0.45 and (y - top) % 11 == 5 and art.dither(x, y, 10):
                    color = 7
                elif across < 0.08:
                    color = 1
                canvas.set(wrap(x), y, color)

    # The desert floor between them
    for x in range(WIDTH):
        for y in range(ground - 5, ground + 2):
            if canvas.get(x, y) == 0:
                canvas.set(x, y, 9 if art.dither(x, y, 5) else 8)

    save_png(canvas, 'bg_far_mojave')


def make_far_california():
    """Dry rolling hills, with the broken skyline of an old city far off."""
    palette = [
        (204, 170, 124),   # 1 hill lit
        (156, 126, 100),   # 2 hill shade
        (182, 150, 112),   # 3 hill middle
        (130, 122, 134),   # 4 skyline
        (108, 102, 118),   # 5 skyline shade
        (222, 194, 146),   # 6 crest highlight
        (132, 112, 88),    # 7 scrub
        (170, 138, 106),   # 8 near hills middle
        (140, 112, 92),    # 9 near hills shade
    ]
    canvas = art.Canvas(WIDTH, HEIGHT, palette)
    rng = random.Random(170)
    ground = 122

    # A ruined city, far away between the hills
    for left, width, height in ((250, 10, 34), (262, 8, 26), (272, 14, 44), (288, 7, 30), (297, 12, 38),
                                (311, 9, 22), (322, 6, 28)):
        top = ground - 22 - height
        for x in range(left, left + width):
            broken = rng.randint(0, 5) if rng.random() < 0.5 else 0
            for y in range(top + broken, ground):
                canvas.set(x, y, 5 if x >= left + width - 3 else 4)

    # Two bands of rolling hills, the nearer one darker
    for band, (base, amp, seed) in enumerate(((104, 14, 1), (113, 8, 2))):
        rough = smooth_noise(seed, 24)
        tops = [int(base - amp * (0.55 + 0.45 * wave(x, 3, seed)) - 5 * rough(x) - 2 * wave(x, 17))
                for x in range(WIDTH)]
        lit, middle, shade = (1, 3, 2) if band == 0 else (3, 8, 9)
        for x in range(WIDTH):
            light = facing(tops, x, 4)
            for y in range(tops[x], ground):
                color = lit if light > 1 else shade if light < -1 else middle
                if y == tops[x] and light >= 0 and band == 0:
                    color = 6
                canvas.set(x, y, color)

        # Scattered scrub
        for _ in range(70 if band == 0 else 50):
            x = rng.randrange(WIDTH)
            y = rng.randint(tops[x] + 2, ground - 1)
            canvas.set(x, y, 7)
            if rng.random() < 0.5:
                canvas.set(wrap(x + 1), y, 7)

    save_png(canvas, 'bg_far_california')


def make_big_clouds():
    """Big cumulus clouds: lit tops, soft shaded bellies. Three shapes, 160x56 each."""
    palette = [(250, 246, 238), (230, 222, 214), (204, 194, 198), (176, 166, 180), (150, 142, 162)]
    width, height = 160, 56
    canvas = art.Canvas(width, height * 3, palette)
    rng = random.Random(11)

    for shape in range(3):
        oy = shape * height
        belly = 44
        puffs = [(80, 34, 58, 12)]
        for _ in range(9 + shape * 2):
            cx = rng.randint(34, 126)
            rx = rng.randint(12, 26)
            puffs.append((cx, rng.randint(18, 32) - (10 if abs(cx - 80) < 30 else 0), rx, rng.randint(10, 16)))

        for y in range(height):
            for x in range(width):
                if y > belly:
                    continue
                inside = [p for p in puffs if ((x - p[0]) / p[2]) ** 2 + ((y - p[1]) / p[3]) ** 2 <= 1]
                if not inside:
                    continue
                # Light comes from above: tops of puffs are bright, the underside is shaded
                cx, cy, rx, ry = min(inside, key=lambda p: p[1] - p[3])
                within = (y - (cy - ry)) / (2 * ry)
                shade = within * 0.9 + (y / belly) * 1.6 - (0.25 if x < cx else 0)
                level = shade * 1.9
                whole = int(level)
                if art.dither(x, y, int((level - whole) * 16)):
                    whole += 1
                canvas.set(x, oy + y, min(max(whole, 0), 4) + 1)

    save_png(canvas, 'clouds_big')


def make_audio():
    os.makedirs(AUDIO_OUT, exist_ok=True)

    with tempfile.TemporaryDirectory() as temp:
        for song in ('campfire', 'long15'):
            source = os.path.join(temp, song + '.mod')
            shutil.copy(os.path.join(AUDIO, song + '.mod'), source)
            subprocess.run(['openmpt123', '--quiet', '--render', '--force', '--output-type', 'wav', source],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', source + '.wav', '-ac', '2', '-b:a', '128k',
                            os.path.join(AUDIO_OUT, song + '.mp3')], check=True)

    for name in os.listdir(AUDIO):
        if name.endswith('.wav'):
            shutil.copy(os.path.join(AUDIO, name), os.path.join(AUDIO_OUT, name))


if __name__ == '__main__':
    os.makedirs(IMG_OUT, exist_ok=True)

    for sprite in SPRITES:
        convert_sprite(sprite)

    make_ridge()
    make_far_mojave()
    make_far_california()
    make_big_clouds()
    make_mid()
    make_near()
    make_front()
    make_audio()
    print('Web assets written to web/assets/')
