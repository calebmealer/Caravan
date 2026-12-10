#!/usr/bin/env python3
"""
Takes the hard dark outlines off the scenery, for the game's newer look: each outline pixel
becomes a darker shade of whatever it borders, so shapes are still edged, but in their own
color instead of in black.

Run it after the scripts that draw the scenery (make_web_assets.py, make_scenery.py,
make_vegas_art.py, make_landmark_art.py, make_caravan_art.py), which draw those outlines:

    python3 tools/soften_outlines.py
"""
import glob
import os

from PIL import Image

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'img')
SHEETS = ['bg_ridge', 'bg_far_*', 'bg_mid_*', 'bg_near_*', 'bg_front', 'cover_hd', 'landmark_*', 'vegas_skyline', 'welcome_sign', 'fire_hd', 'props_hd']
DARK = 210                           # red + green + blue under this is an outline


def soften(path):
    image = Image.open(path).convert('RGBA')
    px = image.load()
    w, h = image.size
    changes = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if not a or r + g + b >= DARK:
                continue
            near = []
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                nx, ny = (x + dx) % w, y + dy
                if 0 <= ny < h:
                    n = px[nx, ny]
                    if n[3] and n[0] + n[1] + n[2] >= DARK:
                        near.append(n)
            if near:
                changes.append((x, y, tuple(int(sum(n[i] for n in near) / len(near) * (0.6, 0.6, 0.66)[i]) for i in range(3)) + (a,)))
    for x, y, color in changes:
        px[x, y] = color
    image.save(path)
    return len(changes)


def main():
    for pattern in SHEETS:
        for path in sorted(glob.glob(os.path.join(IMG, pattern + '.png'))):
            if path.endswith('_lights.png'):
                continue
            print(os.path.basename(path), soften(path))


if __name__ == '__main__':
    main()
