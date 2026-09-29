"""
Draws the travel HUD's pictures into web/assets/img/:

    portraits_hd.png     56x56 crew portraits: five living, then the same five greyed out
    hud_icons.png        16x16 icons for the supply bar, the weather, and the crew cards
    vault_gear.png       32x32 gear badge for the corner of the HUD
    banner_icons_hd.png  32x32 icons for the news banners: skull, radiation, water, food, wagon, weak
    marks_hd.png         32x32 shot marks: hit spark, dust puff, warning

Run it from the project folder:

    python tools/make_hud_art.py

Once you replace any of these with your own art, remove it from the list at the
bottom so this script doesn't draw over it. Portraits go in crew order (the order
in web/data/crew.js), each 56 pixels square, stacked top to bottom.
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
    'ghoul': ((188, 158, 112), (156, 124, 88), (112, 86, 66)),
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
    # Fenn: ghoul prospector, peeling skin, no hair to speak of, an old duster
    dict(skin='ghoul', hair=(96, 78, 60), headwear='ghoul', hat=None, hat_band=None,
         coat=(132, 116, 82), coat_dark=(96, 84, 60), collar=(112, 98, 70), beard=None, scarf=None),
    # Kasi: ex-Great Khan, black mohawk, black leather
    dict(skin='brown', hair=(34, 28, 28), headwear='mohawk', hat=None, hat_band=None,
         coat=(64, 56, 58), coat_dark=(42, 36, 40), collar=(84, 74, 76), beard=None, scarf=None, earrings=True),
    # Dutch: escaped convict, brown cap, prison denim, a beard
    dict(skin='dark', hair=(40, 30, 28), headwear='cap', hat=(126, 98, 64), hat_band=(96, 74, 48),
         coat=(78, 104, 144), coat_dark=(54, 74, 108), collar=(92, 118, 156), beard='full', scarf=None),
    # Colm: Brotherhood scribe washout, sandy receding hair, glasses, the red scribe's robe
    dict(skin='light', hair=(176, 128, 74), headwear='receding', hat=None, hat_band=None,
         coat=(156, 58, 48), coat_dark=(112, 40, 34), collar=(128, 48, 42), beard=None, scarf=None, glasses=True),
]

# ---- HD portraits ------------------------------------------------------------------
# The same five people at 56x56, shaded part by part like the sprites on the trail.

PORTRAIT = 56


def pal4(base):
    """Lit, mid, shade, and deep tones from one color."""
    return (tuple(min(255, int(v * 1.18 + 10)) for v in base), tuple(base),
            tuple(int(v * 0.76) for v in base), tuple(int(v * 0.56) for v in base))


def paint_portrait_hd(look):
    """One 56x56 portrait: head and shoulders turned a little to the right, lit from the
    upper left, with each person's own hair, headwear, and gear."""
    from PIL import ImageDraw
    import make_caravan_art as ca

    size = (PORTRAIT, PORTRAIT)
    image = Image.new('RGBA', size, (0, 0, 0, 0))
    px = image.load()
    lit, mid, shade = SKIN[look['skin']]
    skin = (lit, mid, shade, tuple(int(v * 0.78) for v in shade))
    neck = (mid, shade, skin[3], skin[3])
    hair = pal4(look['hair'])
    coat = (tuple(min(255, int(v * 1.12 + 8)) for v in look['coat']), look['coat'], look['coat_dark'],
            tuple(int(v * 0.72) for v in look['coat_dark']))
    hw = look['headwear']
    broad = 3 if look['beard'] == 'full' else 0

    def part(shape, palette):
        # Drawn on a taller mask, so the bottom of the frame doesn't read as an edge
        mask = Image.new('L', (PORTRAIT, PORTRAIT + 12), 0)
        shape(ImageDraw.Draw(mask))
        for x in range(PORTRAIT):
            if mask.getpixel((x, PORTRAIT - 1)):
                ImageDraw.Draw(mask).line([(x, PORTRAIT), (x, PORTRAIT + 11)], fill=255)
        image.alpha_composite(ca.shade_part(mask, palette, False).crop((0, 0, PORTRAIT, PORTRAIT)))

    def put(x, y, color):
        if 0 <= x < PORTRAIT and 0 <= y < PORTRAIT:
            px[x, y] = tuple(color[:3]) + (255,)

    def dim(x, y, amount):
        if 0 <= x < PORTRAIT and 0 <= y < PORTRAIT and px[x, y][3]:
            put(x, y, tuple(int(v * amount) for v in px[x, y][:3]))

    def skin_at(x, y):
        return 0 <= x < PORTRAIT and 0 <= y < PORTRAIT and px[x, y][:3] in skin

    # Behind the head: a bun, or a tail of hair down the back
    if hw == 'bun':
        part(lambda d: d.ellipse((12, 3, 25, 15), fill=255), hair)
    if hw == 'tied':
        part(lambda d: ca.limb(d, [(20, 14), (15, 26), (13, 38), (15, 46)], (4, 3.5, 3, 2)), hair)

    # Shoulders and chest
    part(lambda d: d.polygon([(0, 56), (3, 47), (13 - broad, 42), (22, 40), (34, 40), (44 + broad, 42),
                              (53, 47), (56, 56)], fill=255), coat)
    # The neck, in the shadow of the jaw
    part(lambda d: d.polygon([(22 - broad // 2, 29), (34 + broad // 2, 29), (35 + broad // 2, 43),
                              (21 - broad // 2, 43)], fill=255), neck)

    # Collars and what's worn at the neck
    collar = pal4(look['collar'])
    if hw == 'hat':
        # A duster's collar turned up
        part(lambda d: d.polygon([(13, 45), (17, 33), (23, 39), (22, 47)], fill=255), collar)
        part(lambda d: d.polygon([(43, 45), (39, 33), (34, 39), (35, 47)], fill=255), collar)
    elif look.get('stethoscope'):
        # Lapels of a white coat over a dark top
        part(lambda d: d.polygon([(22, 41), (28, 56), (34, 41)], fill=255), pal4((70, 96, 104)))
        part(lambda d: d.polygon([(20, 41), (27, 56), (23, 56), (16, 44)], fill=255), collar)
        part(lambda d: d.polygon([(36, 41), (29, 56), (33, 56), (40, 44)], fill=255), collar)
    else:
        # Shirt collar points
        part(lambda d: d.polygon([(19, 41), (23, 39), (27, 46)], fill=255), collar)
        part(lambda d: d.polygon([(37, 41), (33, 39), (29, 46)], fill=255), collar)
        if look['beard'] == 'full':
            part(lambda d: d.polygon([(25, 40), (31, 40), (28, 47)], fill=255), neck)

    # The head: skull, a squarer jaw, and a nose that turns the face to the right
    part(lambda d: (d.ellipse((18, 7, 38, 33), fill=255),
                    d.polygon([(19, 24), (24, 35), (31, 37), (36, 34), (38, 25)], fill=255),
                    d.polygon([(34, 19), (39, 26), (38, 28), (34, 28)], fill=255)), skin)
    # The ear, on the far-left side of the head
    part(lambda d: d.ellipse((16, 18, 22, 27), fill=255), skin)
    put(19, 21, skin[3]), put(19, 22, skin[3]), put(20, 23, skin[2]), put(18, 20, skin[0])

    # Face: eye sockets, eyes, brows, nostril, mouth, cheekbone
    white, iris = (232, 226, 214), (44, 34, 30)
    for x in (25, 26, 27, 28, 29, 32, 33, 34, 35):
        dim(x, 22, 0.86)
    put(26, 21, white), put(27, 21, iris), put(28, 21, iris)
    put(33, 21, white), put(34, 21, iris)
    for x in range(25, 30):
        put(x, 20, skin[3])
    for x in range(32, 36):
        put(x, 20, skin[3])
    brow = hair[2] if hw != 'bald' else hair[1]
    for x, y in ((24, 18), (25, 17), (26, 17), (27, 17), (28, 17), (29, 18),
                 (32, 18), (33, 17), (34, 17), (35, 18)):
        put(x, y, brow)
    put(36, 27, skin[3]), put(35, 27, skin[2])                                        # nostril
    for x in range(30, 36):
        put(x, 31, (132, 70, 60) if look['skin'] in ('light', 'tan') else (82, 44, 38))
    put(29, 30, skin[2]), put(36, 30, skin[2])
    for x in range(31, 35):
        put(x, 32, skin[0] if x < 33 else skin[1])
    put(24, 26, skin[2]), put(25, 27, skin[2]), put(26, 28, skin[2])               # cheekbone
    put(32, 35, skin[0]), put(33, 35, skin[0])                                        # chin

    if look.get('scar'):
        for x, y in ((30, 23), (31, 24), (31, 25), (32, 26), (32, 27)):
            put(x, y, (214, 150, 132))

    # Stubble: a dither of darker skin over the jaw
    if look['beard'] == 'stubble':
        for y in range(28, 38):
            for x in range(19, 40):
                if skin_at(x, y) and not (29 <= x <= 36 and 30 <= y <= 32) and not (x > 34 and y < 30) \
                        and ca.BAYER4[(y % 4) * 4 + x % 4] < (5 if y > 32 else 3):
                    dim(x, y, 0.84)

    # A full beard, with a mustache over the mouth
    if look['beard'] == 'full':
        part(lambda d: d.polygon([(19, 23), (22, 23), (24, 29), (29, 29), (37, 28), (39, 26), (39, 33),
                                  (35, 41), (29, 45), (23, 42), (19, 34)], fill=255), hair)
        for x in range(30, 36):
            put(x, 31, (70, 38, 32))
        for x, y in ((26, 33), (27, 37), (31, 38), (34, 35), (24, 38), (29, 41), (22, 31)):
            put(x, y, hair[3]), put(x, y + 1, hair[2])
        put(28, 30, hair[0]), put(29, 29, hair[0]), put(30, 29, hair[0])

    # Hair and headwear
    if hw in ('tied', 'bun'):
        part(lambda d: (d.chord((17, 5, 39, 27), 180, 360, fill=255),
                        d.polygon([(17, 16), (22, 14), (23, 20), (21, 26), (17, 24)], fill=255)), hair)
        for x in range(21, 29):
            put(x, 8 if x < 25 else 7, hair[0])
        for x in (24, 28, 32):
            put(x, 11, hair[3]), put(x + 1, 12, hair[3])
        if hw == 'tied':
            put(18, 17, (176, 58, 50)), put(19, 17, (176, 58, 50))                  # the hair tie
    elif hw == 'bald':
        for x, y in ((23, 10), (24, 9), (25, 9), (26, 9), (24, 10)):
            put(x, y, tuple(min(255, v + 34) for v in lit))
        part(lambda d: d.polygon([(17, 17), (21, 15), (22, 21), (18, 24)], fill=255), hair)
    elif hw == 'hat':
        hat = pal4(look['hat'])
        for y in range(15, 21):                                                          # the brim's shadow
            for x in range(18, 41):
                if skin_at(x, y):
                    dim(x, y, 0.72)
        part(lambda d: d.polygon([(19, 13), (20, 5), (23, 3), (33, 3), (36, 5), (37, 13)], fill=255), hat)
        for y in range(4, 9):
            put(28, y, hat[3])                                                            # the crease in the crown
        put(27, 4, hat[2])
        part(lambda d: d.rectangle((19, 10, 37, 12), fill=255), pal4(look['hat_band']))
        part(lambda d: d.polygon([(4, 14), (12, 11), (28, 10), (44, 11), (52, 15), (47, 17), (28, 16),
                                  (9, 17)], fill=255), hat)
        for x in range(8, 49):
            put(x, 17 if 9 < x < 47 else 16, hat[3])
    elif hw == 'ghoul':
        # Mottled, peeling skin: raw red patches with darker edges all over the head and neck
        import random as _random
        rng = _random.Random(5)
        for _ in range(26):
            cx, cy = rng.randint(19, 38), rng.randint(8, 40)
            size = rng.choice((1, 1, 2, 2, 3))
            for dy in range(-size, size + 1):
                for dx in range(-size, size + 1):
                    if dx * dx + dy * dy <= size * size and skin_at(cx + dx, cy + dy):
                        edge = dx * dx + dy * dy > (size - 1) ** 2
                        put(cx + dx, cy + dy, (116, 70, 58) if edge else (184, 108, 88))
        # Sunken eyes with a pale glint, the nose mostly gone, a lipless mouth with teeth
        for x in range(25, 30):
            put(x, 21, (64, 40, 34)), put(x, 22, (86, 56, 46))
        for x in range(32, 36):
            put(x, 21, (64, 40, 34)), put(x, 22, (86, 56, 46))
        put(27, 21, (226, 214, 168)), put(34, 21, (226, 214, 168))
        put(36, 26, (50, 30, 26)), put(37, 27, (50, 30, 26)), put(36, 27, (50, 30, 26))
        for x in range(29, 37):
            put(x, 31, (54, 32, 28))
        for x in (30, 32, 34):
            put(x, 31, (224, 210, 170))
        for x, y in ((22, 9), (21, 10), (28, 7), (29, 7), (33, 8)):
            put(x, y, hair[2])
    elif hw == 'mohawk':
        part(lambda d: d.polygon([(23, 10), (25, 1), (30, 0), (35, 3), (37, 9), (33, 9), (28, 5), (25, 10)], fill=255), hair)
        for x, y in ((26, 3), (29, 1), (32, 2)):
            put(x, y, hair[0])
        for y in range(10, 17):                                                                  # shaved sides
            for x in range(19, 24):
                if skin_at(x, y) and (x + y) % 2:
                    dim(x, y, 0.88)
    elif hw == 'cap':
        cap = pal4(look['hat'])
        part(lambda d: d.chord((17, 5, 39, 25), 180, 360, fill=255), cap)
        part(lambda d: d.polygon([(34, 13), (47, 14), (46, 17), (34, 16)], fill=255), pal4(look['hat_band']))
        for y in range(16, 19):
            for x in range(26, 40):
                if skin_at(x, y):
                    dim(x, y, 0.74)
        put(27, 6, cap[0]), put(28, 6, cap[0])
    elif hw == 'receding':
        part(lambda d: (d.chord((17, 7, 30, 24), 180, 300, fill=255),
                        d.polygon([(17, 16), (21, 13), (22, 22), (18, 25)], fill=255)), hair)
        for x in range(23, 30):
            put(x, 9 if x < 27 else 8, hair[0])
    elif hw == 'helmet':
        helmet = pal4(look['hat'])
        part(lambda d: d.chord((15, 2, 41, 30), 180, 360, fill=255), helmet)
        part(lambda d: d.ellipse((12, 14, 44, 19), fill=255), helmet)
        # Goggles strapped round the helmet
        part(lambda d: d.rectangle((16, 11, 40, 12), fill=255), pal4((70, 58, 46)))
        part(lambda d: d.ellipse((29, 8, 36, 14), fill=255), pal4((150, 130, 90)))
        put(31, 10, (120, 170, 170)), put(32, 10, (180, 220, 214)), put(32, 11, (60, 90, 96)), put(33, 11, (60, 90, 96))
        for i in range(12):                                                              # chin strap
            put(20 + i // 3, 19 + i, (74, 60, 48))

    # Gear
    if hw == 'tied':
        # Goggles pushed up on the forehead, and a red scarf
        part(lambda d: d.rectangle((18, 11, 38, 12), fill=255), pal4((66, 52, 40)))
        for cx, r in ((27, 3), (34, 2.5)):
            part(lambda d, cx=cx, r=r: d.ellipse((cx - r, 12 - r, cx + r, 12 + r), fill=255), pal4((188, 150, 84)))
            put(cx, 12, (84, 150, 150)), put(cx - 1, 11, (190, 230, 220))
        scarf = pal4(look['scarf'])
        part(lambda d: d.polygon([(19, 40), (23, 37), (34, 37), (38, 40), (35, 46), (21, 46)], fill=255), scarf)
        part(lambda d: d.polygon([(22, 44), (15, 54), (19, 56), (26, 46)], fill=255), scarf)
        put(19, 29, (220, 190, 110))                                                 # earring
    if look.get('earrings'):
        put(19, 28, (220, 190, 110)), put(19, 29, (220, 190, 110)), put(18, 25, (220, 190, 110))
    if look.get('glasses'):
        rim = (70, 60, 52)
        for x, y in ((24, 20), (25, 19), (26, 19), (27, 19), (28, 19), (29, 20), (29, 22), (28, 23), (25, 23), (24, 22),
                     (30, 20), (31, 20), (32, 19), (33, 19), (34, 19), (35, 20), (35, 22), (34, 23), (32, 23), (32, 22)):
            put(x, y, rim)
        put(26, 20, (200, 220, 220)), put(33, 20, (200, 220, 220))
    if look.get('stethoscope'):
        # Round glasses and a stethoscope
        rim = (182, 166, 120)
        for x, y in ((25, 19), (26, 19), (27, 19), (28, 19), (29, 20), (29, 21), (29, 22), (28, 23), (27, 23),
                     (26, 23), (25, 23), (24, 22), (24, 21), (24, 20), (30, 21), (31, 21),
                     (32, 20), (33, 19), (34, 19), (35, 20), (35, 21), (35, 22), (34, 23), (33, 23), (32, 22)):
            put(x, y, rim)
        put(25, 20, (250, 250, 240))
        tube = (70, 74, 80)
        for i in range(12):
            put(21 + i // 4, 41 + i, tube), put(35 - i // 5, 41 + i, tube)
        part(lambda d: d.ellipse((30, 51, 35, 56), fill=255), pal4((176, 180, 188)))
        part(lambda d: d.polygon([(44, 47), (46, 47), (46, 45), (48, 45), (48, 47), (50, 47), (50, 49), (48, 49),
                                  (48, 51), (46, 51), (46, 49), (44, 49)], fill=255), pal4((196, 58, 50)))
    if hw == 'helmet':
        # Dog tags on a chain
        for i in range(8):
            put(24 + i // 2, 42 + i, (150, 150, 144)), put(33 - i // 2, 42 + i, (150, 150, 144))
        part(lambda d: d.rectangle((27, 49, 30, 53), fill=255), pal4((176, 176, 170)))
    if look['beard'] == 'full':
        # Suspenders over the work shirt
        part(lambda d: d.polygon([(12, 56), (16, 43), (19, 43), (16, 56)], fill=255), pal4((70, 52, 40)))
        part(lambda d: d.polygon([(44, 56), (40, 43), (37, 43), (40, 56)], fill=255), pal4((70, 52, 40)))

    ca.outline(image, (0, 0, PORTRAIT, PORTRAIT))
    return image


def make_portraits_hd():
    sheet = Image.new('RGBA', (PORTRAIT, PORTRAIT * len(LOOKS) * 2), (0, 0, 0, 0))

    for index, look in enumerate(LOOKS):
        face = paint_portrait_hd(look)
        sheet.alpha_composite(face, (0, index * PORTRAIT))

        # The same face, faded and grey, for someone who has died
        grey = face.copy()
        pixels = grey.load()
        for y in range(PORTRAIT):
            for x in range(PORTRAIT):
                r, g, b, a = pixels[x, y]
                if a:
                    v = int((r * 0.3 + g * 0.59 + b * 0.11) * 0.7)
                    pixels[x, y] = (v, v, int(v * 1.05), a)
        sheet.alpha_composite(grey, (0, (index + len(LOOKS)) * PORTRAIT))

    sheet.save(os.path.join(IMG_OUT, 'portraits_hd.png'))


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

ICONS = ['gear', 'food', 'water', 'ammo', 'meds', 'caps', 'sun', 'moon', 'dust', 'heat', 'health', 'rads', 'rain', 'radstorm']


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
    elif name in ('rain', 'radstorm'):
        # A cloud, with rain or a green bolt under it
        for y in range(16):
            for x in range(16):
                a = (x - 5) ** 2 + (y - 6) ** 2 <= 10
                b = (x - 9.5) ** 2 + (y - 5) ** 2 <= 14
                c = 3 <= x <= 13 and 6 <= y <= 9
                if a or b or c:
                    s(x, y, 12 if y < 6 else 17)
        if name == 'rain':
            for x in (4, 8, 12):
                s(x, 11, 5), s(x - 1, 13, 5), s(x - 2, 15, 6) if x > 4 else None
        else:
            for x, y in ((9, 10), (8, 11), (7, 12), (9, 12), (8, 13), (7, 14)):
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
    make_portraits_hd()
    make_icons()
    make_vault_gear()
    make_banner_icons()
    make_marks()
    print('HUD art written to web/assets/img/')
