"""
Builds the web version's pictures and sounds into web/assets/. Run it from the
project folder:

    python tools/make_web_assets.py

Sprites are converted from the GBA art in graphics/ (so art changes there carry
over); the far background layers are drawn here, wide, for the phone screen.
The nearer scenery is drawn by make_scenery.py.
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
    """The old NCR heartland seen from the road: a pale blue range far off, the broken
    skyline of a pre-war city in the haze, and golden rolling hills in front, lit from the
    left and dotted with dark scrub oaks in the folds."""
    image = Image.new('RGBA', (WIDTH, HEIGHT))
    pixels = image.load()
    rng = random.Random(170)
    ground = 122
    back = [(182, 178, 190), (160, 158, 176), (142, 140, 162)]              # far range, lit to shade
    city = [(150, 148, 166), (128, 126, 148), (112, 110, 134)]               # skyline, lit to shade
    hills = [(230, 196, 138), (212, 176, 122), (188, 152, 108), (160, 126, 94), (132, 104, 84)]
    near = [(198, 162, 112), (174, 138, 98), (148, 116, 88), (122, 96, 76)]
    oak, oak_dark = (112, 104, 72), (84, 78, 58)

    def put(x, y, color):
        if 0 <= y < HEIGHT:
            pixels[x % WIDTH, y] = color + (255,)

    def ridge(peaks, seed, rough):
        heights = [0.0] * WIDTH
        for peak_x, peak_h, spread in peaks:
            for x in range(WIDTH):
                for shift in (-WIDTH, 0, WIDTH):
                    d = abs(x - peak_x + shift) / spread
                    if d < 1:
                        heights[x] = max(heights[x], peak_h * (1 - d * d) ** 1.5)
        noise = smooth_noise(seed, 60)
        return [max(0.0, h + noise(x) * rough) for x, h in enumerate(heights)]

    def slope_of(tops, x, reach):
        return tops[(x + reach) % WIDTH] - tops[(x - reach) % WIDTH]

    # The far range: soft, two tones, a lit rim
    far = ridge(((40, 22, 90), (130, 16, 60), (190, 28, 90), (300, 18, 80), (420, 26, 100)), 3, 3)
    far_smooth = [sum(far[(x + d) % WIDTH] for d in range(-6, 7)) / 13 for x in range(WIDTH)]
    for x in range(WIDTH):
        top = round(ground - 22 - far[x])
        slope = -slope_of(far_smooth, x, 5)
        for y in range(top, ground):
            lit = slope > 0.3 or (abs(slope) <= 0.3 and art.dither(x, y, 8))
            put(x, y, back[0] if y == top and slope > 0 else back[1] if lit else back[2])

    # The city: towers of different heights, some snapped off, one leaning, lit on the left
    for left, width, height, lean in ((236, 9, 30, 0), (247, 7, 22, 0), (256, 12, 42, 0), (270, 6, 26, 0),
                                      (278, 10, 36, 0), (290, 8, 18, 0), (300, 5, 30, 1), (308, 9, 24, 0)):
        top = ground - 20 - height
        for i in range(width):
            x = left + i
            broken = rng.randint(0, 4) if rng.random() < 0.45 else 0
            for y in range(top + broken, ground - 10):
                dx = (ground - 10 - y) // 8 if lean else 0
                color = city[0] if i < 2 else city[2] if i >= width - 2 else city[1]
                if (y - top) % 4 == 2 and 1 < i < width - 2 and rng.random() < 0.5:
                    color = city[2]                                   # rows of empty windows
                put(x + dx, y, color)

    # The golden hills, rolling, lit from the left, darker in the folds
    tops = [ground - 14 - 16 * (0.5 + 0.5 * wave(x, 3, 1.3)) - 7 * smooth_noise(11, 30)(x) - 3 * wave(x, 13)
            for x in range(WIDTH)]
    smooth = [sum(tops[(x + d) % WIDTH] for d in range(-4, 5)) / 9 for x in range(WIDTH)]
    for x in range(WIDTH):
        top = round(tops[x])
        light = -slope_of(smooth, x, 3)                               # rising to the right: lit
        for y in range(top, ground):
            depth = y - top
            level = 0 if light > 1.2 else 1 if light > 0.2 else 2 if light > -0.8 else 3
            level = min(level + depth // 9, 4)
            if 0 < level < 4 and art.dither(x, y, 6):
                level -= 1
            put(x, y, hills[level])
        if light > 0:
            put(x, top, (240, 212, 158))                              # sunlit crest
    # Scrub oaks gathered in the folds, where the shade is
    for _ in range(140):
        x = rng.randrange(WIDTH)
        if slope_of(smooth, x, 3) < -0.3 or round(tops[x]) + 3 > ground - 2:
            continue
        y = rng.randint(round(tops[x]) + 3, ground - 2)
        size = rng.choice((1, 1, 2, 2, 3))
        for dy in range(-size, 1):
            for dx in range(-size - 1, size + 2):
                if abs(dx) * 0.7 + abs(dy) <= size:
                    put(x + dx, y + dy, oak_dark if dx > 0 or dy == 0 else oak)

    # A nearer band of low hills, browner, closing off the foot of the view
    front = [ground - 4 - 6 * (0.5 + 0.5 * wave(x, 5, 0.4)) - 3 * smooth_noise(21, 40)(x) for x in range(WIDTH)]
    for x in range(WIDTH):
        top = round(front[x])
        light = -slope_of(front, x, 3)
        for y in range(top, ground):
            level = 0 if light > 0.6 else 1 if light > -0.4 else 2
            if y > top + 5:
                level = min(level + 1, 3)
            put(x, y, near[level])

    image.save(os.path.join(IMG_OUT, 'bg_far_california.png'))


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
    make_front()
    make_audio()
    print('Web assets written to web/assets/')
