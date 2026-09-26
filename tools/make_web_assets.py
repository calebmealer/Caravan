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

    make_sky()
    make_mid()
    make_near()
    make_front()
    make_audio()
    print('Web assets written to web/assets/')
