#!/usr/bin/env python3
"""
Draws the clouds for the phone version's sky.

    clouds_hd.png          320x112 frames, drawn at half size: six clouds, shaded in clean
                           bands (no checkered shading), from a big cumulus down to a wisp
    clouds_hd_top.png      the same frames, only the light the tops catch from overhead
    clouds_hd_glow_l.png   only the light a low sun paints along the left side and the belly
    clouds_hd_glow_r.png   the same from the right

The game tints the first with the sky's colors, then adds the others on top as the light
calls for: bright tops at noon, gold along the sunward side at dusk, a thin cold edge under
the moon.

Run it from the project folder:   python3 tools/make_sky_art.py
"""
import math
import os
import random

from PIL import Image

IMG_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'img')
W, H = 320, 112
BASE = 96                                   # a little below the flat underside of a cloud

# From the sunlit top down to the shaded belly
TONES = [(252, 250, 246), (236, 234, 238), (212, 214, 226), (184, 190, 210), (156, 164, 192)]

GLOW = (255, 170, 96)                       # the color a low sun paints them

# Each cloud: how wide it is, how tall, how many billows, and how ragged
SHAPES = [
    dict(span=(34, 286), height=66, puffs=13, lean=0.0),      # a big cumulus
    dict(span=(20, 300), height=44, puffs=15, lean=0.1),      # a long, lower one
    dict(span=(80, 250), height=70, puffs=11, lean=-0.1),     # a tower
    dict(span=(100, 220), height=36, puffs=7, lean=0.0),      # a small puff
    dict(span=(34, 286), height=20, puffs=9, lean=0.2, stretch=4.0),      # a flat streak
    dict(span=(110, 214), height=18, puffs=4, lean=0.0, stretch=2.6),     # a wisp
]


def build(shape, rng):
    """The billows a cloud is made of: (center x, center y, radius, how far it's stretched
    sideways), biggest in the middle."""
    stretch = shape.get('stretch', 1)
    x0, x1 = shape['span']
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    puffs = []
    for i in range(shape['puffs']):
        t = (i + rng.uniform(-0.3, 0.3)) / (shape['puffs'] - 1)
        x = x0 + (x1 - x0) * min(max(t, 0), 1)
        # How tall the cloud stands here: a dome, pushed a little to one side
        u = (x - mid) / half + shape['lean']
        dome = max(1 - u * u, 0) ** 0.6
        r = max(shape['height'] * (0.2 + 0.36 * dome) * rng.uniform(0.8, 1.15), 5)
        r = min(r, (x - x0) / stretch + 6, (x1 - x) / stretch + 6)
        lift = shape['height'] * dome * rng.uniform(0.35, 0.62)
        puffs.append((x, max(BASE - r * 0.5 - lift, r + 3), r, stretch))
    # A bed of low billows so the base is solid from end to end
    for x in range(x0 + 14, x1 - 12, 9):
        u = (x - mid) / half
        r = max(shape['height'] * 0.22 * max(1 - u * u, 0.05) ** 0.5, 4)
        puffs.append((x, BASE - 4 - r * 0.15, r, max(stretch, 1.6)))
    return puffs


def draw(shape, seed):
    rng = random.Random(seed)
    puffs = build(shape, rng)
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    glow_l = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    glow_r = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    inside = [[None] * W for _ in range(H)]

    for y in range(H):
        for x in range(W):
            if y > BASE - 4:
                continue
            best, depth = None, 0
            for cx, cy, r, sx in puffs:
                d = 1 - math.hypot((x - cx) / sx, y - cy) / r
                if d > depth:
                    best, depth = (cx, cy, r, sx), d
            if best:
                inside[y][x] = best

    highest = min((y for y in range(H) for x in range(W) if inside[y][x]), default=0)

    def is_in(x, y):
        return 0 <= x < W and 0 <= y < H and inside[y][x] is not None

    for y in range(H):
        for x in range(W):
            puff = inside[y][x]
            if not puff:
                continue
            cx, cy, r, sx = puff
            nx, ny = (x - cx) / (r * sx), (y - cy) / r
            down = (y - highest) / max(BASE - highest, 1)
            # Each billow is bright on top and shaded where it tucks under; the whole cloud
            # darkens toward its belly. A slow wobble keeps the bands from running dead level.
            wobble = math.sin(x * 0.11 + seed) * 0.05 + math.sin(x * 0.043 + y * 0.07) * 0.04
            level = (ny * 0.5 + 0.5) * 0.5 + down * 0.62 + wobble - 0.14
            tone = TONES[min(max(int(level * len(TONES)), 0), len(TONES) - 1)]
            base.putpixel((x, y), tone + (255,))

            # Light from straight overhead: the skyline of the cloud and the crown of each billow
            open_above = min((k for k in range(1, 7) if not is_in(x, y - k)), default=None)
            if open_above:
                top.putpixel((x, y), (255, 255, 255, (255, 230, 170, 110, 60, 30)[open_above - 1]))
            elif ny < -0.72 and down < 0.7:
                top.putpixel((x, y), (255, 255, 255, 70))

            # Light from a low sun: the side facing it, the flanks of the billows, and the belly
            for image, side in ((glow_l, -1), (glow_r, 1)):
                open_side = min((k for k in range(1, 9) if not is_in(x + side * k, y)), default=None)
                amount = 0
                if open_side:
                    amount = (255, 235, 200, 160, 120, 85, 55, 30)[open_side - 1]
                elif nx * side > 0.55:
                    amount = 80
                if y > BASE - 12:
                    amount = max(amount, 60 + (y - (BASE - 12)) * 22)
                if amount:
                    image.putpixel((x, y), GLOW + (min(amount, 255),))

    return base, top, glow_l, glow_r


def main():
    sheets = [Image.new('RGBA', (W, H * len(SHAPES)), (0, 0, 0, 0)) for _ in range(4)]
    for index, shape in enumerate(SHAPES):
        for sheet, image in zip(sheets, draw(shape, 31 + index * 7)):
            sheet.paste(image, (0, index * H))
    for sheet, name in zip(sheets, ('clouds_hd', 'clouds_hd_top', 'clouds_hd_glow_l', 'clouds_hd_glow_r')):
        sheet.save(os.path.join(IMG_OUT, f'{name}.png'))
    print('Sky art written to web/assets/img/')


if __name__ == '__main__':
    main()
