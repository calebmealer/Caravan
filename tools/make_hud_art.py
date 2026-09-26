"""
Draws the travel HUD's pictures into web/assets/img/:

    portraits_large.png  40x40 crew portraits: five living, then the same five greyed out
    hud_icons.png        16x16 icons for the supply bar, the weather, and the crew cards
    vault_gear.png       32x32 gear badge for the corner of the HUD
    banner_icons_hd.png  32x32 icons for the news banners: skull, radiation, water, food, wagon, weak
    marks_hd.png         32x32 shot marks: hit spark, dust puff, warning

Run it from the project folder:

    python tools/make_hud_art.py

Once you replace any of these with your own art, remove it from the list at the
bottom so this script doesn't draw over it. Portraits go in crew order (the order
in web/data/crew.js), each 40 pixels square, stacked top to bottom.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_placeholder_art as art  # noqa: E402
from make_web_assets import IMG_OUT, save_png  # noqa: E402

from PIL import Image  # noqa: E402


def canvas_with(width, height, palette):
    canvas = art.Canvas(width, height, palette[:15])
    canvas.palette = [art.TRANSPARENT] + palette
    return canvas


# ---- Portraits --------------------------------------------------------------------

SKIN = {
    'light': ((236, 194, 156), (212, 160, 124), (164, 112, 88)),
    'tan': ((220, 168, 120), (186, 132, 94), (138, 92, 68)),
    'brown': ((176, 118, 80), (140, 90, 60), (98, 62, 46)),
    'dark': ((132, 86, 60), (104, 66, 48), (72, 46, 36)),
}

# One look per crew member, in crew.js order
LOOKS = [
    # Marlow: weathered caravan master, wide-brim hat, leather duster, stubble
    dict(skin='light', hair=(96, 70, 50), headwear='hat', hat=(120, 84, 56), hat_band=(70, 50, 36),
         coat=(170, 124, 78), coat_dark=(120, 86, 56), collar=(96, 68, 44), beard='stubble', scarf=None),
    # Juno: scout, hair tied back, green jacket, red scarf
    dict(skin='brown', hair=(40, 30, 28), headwear='tied', hat=None, hat_band=None,
         coat=(96, 120, 74), coat_dark=(66, 86, 52), collar=(80, 100, 60), beard=None, scarf=(176, 58, 50)),
    # Big Tom: bald brahmin driver, bushy beard, red work shirt
    dict(skin='tan', hair=(122, 82, 52), headwear='bald', hat=None, hat_band=None,
         coat=(164, 66, 54), coat_dark=(118, 44, 40), collar=(140, 56, 46), beard='full', scarf=None),
    # Doc Ines: medic, hair in a bun, pale coat
    dict(skin='dark', hair=(28, 22, 22), headwear='bun', hat=None, hat_band=None,
         coat=(222, 214, 196), coat_dark=(170, 162, 150), collar=(196, 188, 172), beard=None, scarf=None,
         stethoscope=True),
    # Rook: ex-NCR trooper, steel helmet, blue uniform, a scar
    dict(skin='tan', hair=(60, 44, 36), headwear='helmet', hat=(110, 114, 104), hat_band=(78, 82, 76),
         coat=(74, 98, 140), coat_dark=(52, 70, 104), collar=(90, 116, 156), beard='stubble', scar=True, scarf=None),
]

OUTLINE = (34, 26, 26)


def paint_portrait(look):
    """Paints one 40x40 portrait onto an RGBA image: a head and shoulders turned a
    little to the right, lit from the left."""
    image = Image.new('RGBA', (40, 40), (0, 0, 0, 0))
    px = image.load()
    lit, mid, shade = SKIN[look['skin']]

    def put(x, y, color):
        if 0 <= x < 40 and 0 <= y < 40:
            px[x, y] = tuple(color) + (255,)

    def get(x, y):
        return px[x, y] if 0 <= x < 40 and 0 <= y < 40 else (0, 0, 0, 0)

    # Shoulders and chest
    for y in range(29, 40):
        spread = min(16, 8 + (y - 29) * 1.6)
        for x in range(int(20 - spread), int(21 + spread)):
            across = (x - (20 - spread)) / (2 * spread)
            put(x, y, look['coat'] if across < 0.55 else look['coat_dark'])
    # Collar or lapels
    for y in range(29, 35):
        put(15 + (y - 29) // 2, y, look['collar'])
        put(26 - (y - 29) // 2, y, look['collar'])

    # Neck
    for y in range(24, 31):
        for x in range(16, 24):
            put(x, y, mid if x < 21 else shade)

    # Head: an oval, lit on the left and shaded on the right and under the jaw
    cx, cy, rx, ry = 20.5, 15.5, 7.5, 9.5
    for y in range(4, 27):
        for x in range(10, 32):
            dx, dy = (x - cx) / rx, (y - cy) / ry
            if dx * dx + dy * dy <= 1:
                light = dx * 0.8 + dy * 0.5
                put(x, y, lit if light < -0.25 else mid if light < 0.45 else shade)
    # Jaw and chin, a little squarer
    for y in range(21, 26):
        for x in range(15, 26):
            if get(x, y)[3] == 0 and y < 25:
                put(x, y, shade)

    # Ear on the left side of the head
    for y in range(14, 19):
        put(12, y, mid)
        put(13, y, shade if y in (15, 16) else mid)

    # Nose sticking out a little on the right, with a shadow under it
    put(27, 16, mid)
    put(28, 17, mid)
    put(28, 18, shade)
    put(27, 18, shade)
    put(26, 19, shade)

    # Eyes: white, iris, and a brow above each
    for ex in (19, 24):
        put(ex, 15, (236, 230, 220))
        put(ex + 1, 15, (46, 34, 30))
        put(ex, 13, look['hair'])
        put(ex + 1, 13, look['hair'])
        put(ex + 2, 13, look['hair'] if ex == 19 else shade)
        put(ex, 16, shade)
    # Mouth
    for x in range(21, 25):
        put(x, 21, (120, 64, 56) if look['skin'] in ('light', 'tan') else (70, 40, 34))
    put(25, 20, shade)

    if look.get('scar'):
        put(23, 17, (200, 140, 120))
        put(24, 18, (200, 140, 120))
        put(24, 19, (200, 140, 120))

    # Beards
    if look['beard'] == 'stubble':
        for y in range(19, 26):
            for x in range(14, 28):
                if get(x, y)[3] and y > 19 and not (21 <= x <= 24 and y == 21) and get(x, y)[:3] != OUTLINE:
                    c = get(x, y)
                    put(x, y, tuple(int(v * (0.84 if (x * 7 + y * 3) % 5 else 0.74)) for v in c[:3]))
    elif look['beard'] == 'full':
        for y in range(18, 29):
            for x in range(13, 29):
                if get(x, y)[3] and (y > 19 or x < 15 or x > 26):
                    edge = y == 28 or x in (13, 28)
                    shade_beard = x > 22
                    color = tuple(int(v * (0.75 if shade_beard else 1)) for v in look['hair'])
                    if not (20 <= x <= 25 and y == 21) and not edge or (x + y) % 2:
                        put(x, y, color)
        for x in range(21, 25):
            put(x, 21, (96, 50, 44))

    # Hair and headwear
    hw = look['headwear']
    if hw in ('tied', 'bun'):
        for y in range(5, 14):
            for x in range(11, 29):
                dx, dy = (x - 20.5) / 8.5, (y - 12) / 8
                if dx * dx + dy * dy <= 1 and (y < 10 or x < 15):
                    put(x, y, look['hair'])
        for y in range(10, 20):
            put(11, y, look['hair'])
            put(12, y, look['hair']) if y < 14 else None
        if hw == 'bun':
            for y in range(3, 9):
                for x in range(8, 15):
                    if (x - 11) ** 2 + (y - 6) ** 2 <= 9:
                        put(x, y, look['hair'])
        else:
            for y in range(12, 24):
                put(10 - (y - 12) // 6, y, look['hair'])
                put(11 - (y - 12) // 6, y, look['hair'])
        # A shine on the hair
        for x in range(15, 20):
            put(x, 6, tuple(min(255, v + 40) for v in look['hair']))
    elif hw == 'bald':
        for x in range(15, 19):
            put(x, 7, (min(255, lit[0] + 14), min(255, lit[1] + 14), min(255, lit[2] + 14)))
        for y in range(11, 17):
            put(12, y, look['hair'])
    elif hw == 'hat':
        # Crown, band, and a wide brim tilted down on the right
        for y in range(1, 10):
            for x in range(13, 29):
                if abs(x - 20.5) <= 7 - max(0, 3 - y) * 0.8:
                    put(x, y, look['hat'] if x < 23 else tuple(int(v * 0.8) for v in look['hat']))
        for x in range(13, 29):
            put(x, 8, look['hat_band'])
            put(x, 9, look['hat_band'])
        for x in range(4, 37):
            tilt = (x - 20) // 9
            put(x, 10 + tilt, look['hat'])
            put(x, 11 + tilt, tuple(int(v * 0.7) for v in look['hat']))
        # Shadow of the brim across the brow
        for x in range(13, 29):
            if get(x, 12)[3]:
                c = get(x, 12)
                put(x, 12, tuple(int(v * 0.75) for v in c[:3]))
    elif hw == 'helmet':
        for y in range(2, 13):
            for x in range(10, 32):
                dx, dy = (x - 20.5) / 10.5, (y - 12) / 9.5
                if dx * dx + dy * dy <= 1:
                    put(x, y, look['hat'] if x < 22 else look['hat_band'])
        for x in range(9, 33):
            put(x, 12, look['hat_band'])
        for x in range(13, 18):
            put(x, 5, tuple(min(255, v + 36) for v in look['hat']))
        # Chin strap
        for y in range(13, 24):
            put(13 + (y - 13) // 4, y, (70, 58, 48))

    if look.get('scarf'):
        for y in range(26, 32):
            for x in range(13, 28):
                if abs(x - 20) <= 7 - abs(y - 28):
                    put(x, y, look['scarf'] if x < 22 else tuple(int(v * 0.75) for v in look['scarf']))
        for y in range(31, 38):
            put(14 - (y - 31) // 3, y, look['scarf'])
            put(15 - (y - 31) // 3, y, look['scarf'])

    if look.get('stethoscope'):
        for y in range(30, 38):
            put(15 + (y - 30) // 3, y, (80, 84, 90))
            put(26 - (y - 30) // 3, y, (80, 84, 90))
        put(21, 38, (160, 164, 170))
        put(22, 38, (160, 164, 170))

    # Dark outline around everything
    marks = []
    for y in range(40):
        for x in range(40):
            if px[x, y][3] == 0 and any(get(x + dx, y + dy)[3] and get(x + dx, y + dy)[:3] != OUTLINE
                                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                marks.append((x, y))
    for x, y in marks:
        put(x, y, OUTLINE)

    return image


def make_portraits():
    sheet = Image.new('RGBA', (40, 40 * len(LOOKS) * 2), (0, 0, 0, 0))

    for index, look in enumerate(LOOKS):
        face = paint_portrait(look)
        sheet.paste(face, (0, index * 40))

        # The same face, faded and grey, for someone who has died
        grey = face.copy()
        pixels = grey.load()
        for y in range(40):
            for x in range(40):
                r, g, b, a = pixels[x, y]
                if a:
                    v = int((r * 0.3 + g * 0.59 + b * 0.11) * 0.7)
                    pixels[x, y] = (v, v, int(v * 1.05), a)
        sheet.paste(grey, (0, (index + len(LOOKS)) * 40))

    sheet.save(os.path.join(IMG_OUT, 'portraits_large.png'))


# ---- Icons -------------------------------------------------------------------------

CREAM = (236, 222, 190)
BRASS = (204, 172, 110)
BRASS_DARK = (140, 110, 70)
DARK = (30, 24, 22)

ICON_PALETTE = [
    CREAM,              # 1
    BRASS,              # 2
    BRASS_DARK,         # 3
    DARK,               # 4
    (120, 180, 230),    # 5 water
    (70, 120, 190),     # 6 water dark
    (220, 190, 90),     # 7 brass shell
    (170, 136, 60),     # 8 shell dark
    (220, 70, 60),      # 9 red
    (255, 214, 110),    # 10 sun
    (240, 160, 60),     # 11 sun rays
    (200, 206, 230),    # 12 moon
    (190, 160, 110),    # 13 dust
    (120, 200, 90),     # 14 green
    (230, 216, 90),     # 15 radiation yellow
    (160, 120, 220),    # 16 purple
    (150, 150, 150),    # 17 steel
]

ICONS = ['gear', 'food', 'water', 'ammo', 'meds', 'caps', 'sun', 'moon', 'dust', 'heat', 'health', 'rads']


def draw_icon(canvas, name, oy):
    s = lambda x, y, c: canvas.set(x, oy + y, c)  # noqa: E731

    def disc(cx, cy, r, color):
        for y in range(16):
            for x in range(16):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    s(x, y, color)

    if name == 'gear':
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 7.5)
                angle = math.atan2(y - 7.5, x - 7.5)
                tooth = math.cos(angle * 8) > 0.3
                if d <= 5.5 or (d <= 7.3 and tooth):
                    s(x, y, 2 if x + y < 15 else 3)
        disc(7.5, 7.5, 3.4, 4)
        disc(7.5, 7.5, 2.2, 1)
        disc(7.5, 7.5, 1.1, 4)
    elif name == 'food':
        # Fork and knife
        for y in range(2, 14):
            s(4, y, 1)
            s(11, y, 1 if y > 6 else 2)
        for x in (3, 4, 5):
            for y in range(2, 6):
                if x != 4 or y > 3:
                    s(x, y, 1)
        for y in range(2, 8):
            s(12, y, 2)
        s(3, 2, 1), s(5, 2, 1)
    elif name == 'water':
        for y in range(2, 15):
            for x in range(16):
                if y < 8:
                    half = (y - 2) * 0.75
                else:
                    half = math.sqrt(max(0, 25 - (y - 9.5) ** 2))
                if abs(x - 7.5) <= half:
                    s(x, y, 5 if x < 8 else 6)
        s(5, 9, 1), s(5, 10, 1), s(6, 11, 1)
    elif name == 'ammo':
        for bx in (3, 7, 11):
            for y in range(5, 14):
                s(bx, y, 7), s(bx + 1, y, 8)
            for y in range(2, 5):
                s(bx, y, 3), s(bx + 1, y, 3)
            s(bx, 1, 3)
            s(bx, 13, 8), s(bx + 1, 13, 8)
    elif name == 'meds':
        for y in range(2, 14):
            for x in range(5, 11):
                s(x, y, 1)
        for y in range(5, 11):
            for x in range(2, 14):
                s(x, y, 1)

    elif name == 'caps':
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 7.5)
                angle = math.atan2(y - 7.5, x - 7.5)
                if d <= 6.2 or (d <= 7.3 and math.cos(angle * 10) > 0):
                    s(x, y, 2)
        disc(7.5, 7.5, 4.6, 3)
        # A "C"
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 7.5)
                if 1.8 <= d <= 3.9 and not (x > 8 and abs(y - 7.5) < 1.8):
                    s(x, y, 1)
    elif name == 'sun':
        for i in range(8):
            a = i * math.pi / 4
            for r in (6, 7):
                s(round(7.5 + math.cos(a) * r), round(7.5 + math.sin(a) * r), 11)
        disc(7.5, 7.5, 4.2, 10)
    elif name == 'moon':
        disc(7.5, 7.5, 5.5, 12)
        disc(10, 5.5, 4.5, 0)
    elif name == 'dust':
        for y, (x0, x1) in zip((4, 7, 10, 13), ((2, 12), (4, 15), (1, 11), (5, 14))):
            for x in range(x0, x1):
                s(x, y, 13)
        s(12, 3, 13), s(15, 6, 13), s(11, 9, 13)
    elif name == 'heat':
        disc(7.5, 6, 3.8, 10)
        for i in range(5):
            a = math.pi + i * math.pi / 4
            s(round(7.5 + math.cos(a) * 6), round(6 + math.sin(a) * 6), 11)
        for x in range(2, 14):
            s(x, 12 + (1 if (x // 2) % 2 else 0), 11)
            s(x, 14 + (1 if (x // 2) % 2 else 0), 9)
    elif name == 'health':
        for y in range(16):
            for x in range(16):
                a = (x - 5) ** 2 + (y - 5.5) ** 2 <= 9.5
                b = (x - 10) ** 2 + (y - 5.5) ** 2 <= 9.5
                c = 6 <= y <= 13 and abs(x - 7.5) <= (13.5 - y) * 0.95
                if a or b or c:
                    s(x, y, 14)
    elif name == 'rads':
        disc(7.5, 7.5, 7, 15)
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 7.5)
                angle = (math.degrees(math.atan2(y - 7.5, x - 7.5)) + 360) % 360
                blade = int((angle + 30) // 60) % 2 == 0
                if 2.2 <= d <= 6 and blade:
                    s(x, y, 4)
        disc(7.5, 7.5, 1.2, 4)

    canvas.outline(4, 0, oy, 15, oy + 15)


def make_icons():
    canvas = canvas_with(16, 16 * len(ICONS), ICON_PALETTE)

    for index, name in enumerate(ICONS):
        draw_icon(canvas, name, index * 16)

    save_png(canvas, 'hud_icons')


def make_vault_gear():
    """A gear with speed lines on each side, for the HUD's corner card."""
    canvas = canvas_with(32, 32, ICON_PALETTE)

    for y in range(32):
        for x in range(32):
            d = math.hypot(x - 15.5, y - 15.5)
            angle = math.atan2(y - 15.5, x - 15.5)
            if d <= 9.5 or (d <= 12 and math.cos(angle * 10) > 0.25):
                canvas.set(x, y, 2 if (x - 15.5) + (y - 15.5) < 0 else 3)
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - 15.5, y - 15.5)
            if d <= 6.5:
                canvas.set(x, y, 4)
            if d <= 4.5:
                canvas.set(x, y, 1)
            if d <= 2.2:
                canvas.set(x, y, 4)
    for y, (x0, x1) in ((12, (0, 4)), (15, (0, 3)), (18, (0, 4))):
        for x in range(x0, x1 + 1):
            canvas.set(x, y, 2)
            canvas.set(31 - x, y, 2)

    canvas.outline(4)
    save_png(canvas, 'vault_gear')


def make_banner_icons():
    """News-banner icons in the HUD's cream and brass: skull, radiation, water, food, wagon, weak."""
    from PIL import ImageDraw
    image = Image.new('RGBA', (32, 32 * 6), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    cream, brass, dark = CREAM + (255,), BRASS + (255,), DARK + (255,)
    red, blue, green = (220, 80, 60, 255), (120, 180, 230, 255), (140, 200, 90, 255)

    # Skull
    oy = 0
    draw.ellipse((7, oy + 4, 25, 22), fill=cream)
    draw.rectangle((10, oy + 18, 22, oy + 26), fill=cream)
    draw.ellipse((10, oy + 11, 15, oy + 16), fill=dark)
    draw.ellipse((17, oy + 11, 22, oy + 16), fill=dark)
    draw.polygon([(16, oy + 17), (14, oy + 20), (18, oy + 20)], fill=dark)
    for x in (12, 15, 18, 21):
        draw.line([(x, oy + 22), (x, oy + 26)], fill=dark)
    # Radiation trefoil
    oy = 32
    draw.ellipse((3, oy + 3, 29, oy + 29), fill=(230, 210, 90, 255))
    for angle in (90, 210, 330):
        draw.pieslice((6, oy + 6, 26, oy + 26), angle - 30, angle + 30, fill=dark)
    draw.ellipse((12, oy + 12, 20, oy + 20), fill=(230, 210, 90, 255))
    draw.ellipse((14, oy + 14, 18, oy + 18), fill=dark)
    # Water drop
    oy = 64
    draw.polygon([(16, oy + 3), (8, oy + 17), (24, oy + 17)], fill=blue)
    draw.ellipse((8, oy + 11, 24, oy + 28), fill=blue)
    draw.ellipse((11, oy + 15, 15, oy + 21), fill=(220, 240, 255, 255))
    # Food: a can of beans
    oy = 96
    draw.rectangle((8, oy + 7, 24, oy + 27), fill=(170, 172, 176, 255))
    draw.ellipse((8, oy + 4, 24, oy + 10), fill=(200, 202, 206, 255))
    draw.rectangle((8, oy + 12, 24, oy + 22), fill=red)
    draw.rectangle((11, oy + 15, 21, oy + 19), fill=cream)
    # Wagon wheel
    oy = 128
    draw.ellipse((4, oy + 4, 28, oy + 28), fill=brass)
    draw.ellipse((7, oy + 7, 25, oy + 25), fill=(0, 0, 0, 0))
    for angle in range(0, 360, 45):
        a = math.radians(angle)
        draw.line([(16, oy + 16), (16 + math.cos(a) * 10, oy + 16 + math.sin(a) * 10)], fill=brass, width=2)
    draw.ellipse((13, oy + 13, 19, oy + 19), fill=cream)
    # Weak: a heart with a crack through it
    oy = 160
    draw.ellipse((5, oy + 7, 17, oy + 19), fill=red)
    draw.ellipse((15, oy + 7, 27, oy + 19), fill=red)
    draw.polygon([(6, oy + 15), (26, oy + 15), (16, oy + 27)], fill=red)
    draw.line([(16, oy + 9), (13, oy + 15), (18, oy + 19), (15, oy + 25)], fill=dark, width=2)

    for oy in range(0, 32 * 6, 32):
        canvas_outline(image, (0, oy, 32, oy + 32))
    image.save(os.path.join(IMG_OUT, 'banner_icons_hd.png'))


def make_marks():
    """Shot marks: a hit spark, a puff of dust for a miss, and the warning over someone about to fire."""
    from PIL import ImageDraw
    image = Image.new('RGBA', (32, 96), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    # Hit: a burst of sparks around a white-hot center
    for i in range(10):
        a = i * math.pi / 5 + 0.2
        length = 14 if i % 2 == 0 else 9
        draw.line([(16, 16), (16 + math.cos(a) * length, 16 + math.sin(a) * length)], fill=(240, 150, 60, 255), width=2)
        draw.line([(16, 16), (16 + math.cos(a) * length * 0.6, 16 + math.sin(a) * length * 0.6)], fill=(255, 220, 120, 255), width=1)
    draw.ellipse((12, 12, 20, 20), fill=(255, 250, 220, 255))
    # Miss: a puff of sand kicked up
    for cx, cy, r, color in ((12, 50, 7, (190, 164, 124)), (20, 48, 8, (206, 182, 142)), (16, 54, 7, (170, 144, 108)),
                             (24, 55, 5, (186, 160, 120))):
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (230,))
    for x, y in ((6, 42), (27, 44), (10, 38), (24, 38)):
        draw.point((x, y), fill=(170, 144, 108, 255))
    # Warning: a red diamond with a white "!"
    draw.polygon([(16, 66), (30, 80), (16, 94), (2, 80)], fill=(40, 20, 20, 255))
    draw.polygon([(16, 68), (28, 80), (16, 92), (4, 80)], fill=(226, 64, 50, 255))
    draw.polygon([(16, 68), (28, 80), (16, 80), (4, 80)], fill=(244, 104, 80, 255))
    draw.rectangle((15, 72, 17, 83), fill=(255, 255, 255, 255))
    draw.rectangle((15, 86, 17, 88), fill=(255, 255, 255, 255))
    image.save(os.path.join(IMG_OUT, 'marks_hd.png'))


def canvas_outline(image, box):
    px = image.load()
    x0, y0, x1, y1 = box
    marks = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if x0 <= nx < x1 and y0 <= ny < y1 and px[nx, ny][3] and px[nx, ny][:3] != DARK:
                    marks.append((x, y))
                    break
    for x, y in marks:
        px[x, y] = DARK + (255,)


if __name__ == '__main__':
    os.makedirs(IMG_OUT, exist_ok=True)
    make_portraits()
    make_icons()
    make_vault_gear()
    make_banner_icons()
    make_marks()
    print('HUD art written to web/assets/img/')
