"""
Draws the caravan at the phone version's finer resolution into web/assets/img/:

    crew_hd.png     32x64 frames, 11 per crew member (crew.js order):
                    8 walking, standing, sitting on the wagon seat, aiming a rifle
    wagon_rival_hd.png  another outfit's wagon, for event pictures: 4 wheel frames, then parked
    wagon_hd.png    144x80 frames: 3 wears (clean, worn, battered) x 4 swings of the
                    lantern and pots x 4 with the wheels turning
    brahmin_hd.png  80x64 frames: 4 walking, grazing, standing, lying down, flicking its tail;
                    the 8 again for
                    each hide (red, brown, pink)
    brahmin_loads_hd.png  the same 8 frames for each load a brahmin can carry, drawn on top:
                    barrels, crates, hay, sacks (with a lantern on a pole), mixed
    deathclaw_hd.png  96x96 frames: standing, lunging, roaring, prowling (and
                    deathclaw_hd_lights.png, its eyes, which glow at night)
    mrhandy_hd.png  88x88 frames: hovering, attacking, broken, serving (and
                    mrhandy_hd_lights.png, its jet and flamer, which glow at night)
    securitron_hd.png  88x96 frames: standing, attacking, waving (and
                    securitron_hd_lights.png, its screen and lights, which glow at night)
    fire_hd.png     64x64 frames: 6 of the campfire flickering
    enemies_hd.png  48x64 frames, 5 per attacker: run, run, aim, fire, down
    cover_hd.png    64x32 frames: two boulders and a burned-out car, for fights
    creatures_hd.png  64x48 frames, 4 per creature: move, move, attack, dead
    sun_moon_hd.png  32x32 frames: the sun, then the moon
    crew_hd_rim_l.png, crew_hd_rim_r.png (and the same for wagon_hd and brahmin_hd):
                    the edges that catch the light from the left or the right, for rim light

The game draws these at half size (so a 32x64 frame fills 16x32 of the layout),
which is what makes them look finer than the older art. Everyone faces right.

Run it from the project folder:

    python tools/make_caravan_art.py

Once you replace any of these with your own art, remove it from the list at the
bottom so this script doesn't draw over it.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_web_assets import IMG_OUT  # noqa: E402

OUTLINE = (34, 26, 26, 255)


def rgba(color):
    return tuple(color) + (255,) if len(color) == 3 else tuple(color)


def darker(color, amount=0.75):
    return tuple(int(v * amount) for v in color[:3])


def lighter(color, amount=1.2):
    return tuple(min(255, int(v * amount + 8)) for v in color[:3])


def outline(image, box):
    """Draws a dark one-pixel outline around everything inside box (x0, y0, x1, y1)."""
    px = image.load()
    x0, y0, x1, y1 = box
    marks = []

    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if x0 <= nx < x1 and y0 <= ny < y1 and px[nx, ny][3] and px[nx, ny] != OUTLINE:
                    marks.append((x, y))
                    break

    for x, y in marks:
        px[x, y] = OUTLINE


# Outline pixels drawn by color_outline carry this alpha (invisible on screen), so tools
# like make_rims can tell them from the sprite itself
OUTLINE_ALPHA = 254


def color_outline(image, box):
    """A one-pixel outline in a dark shade of whatever it borders (selective outlining), in
    place of flat black: deeper along the shadowed right and bottom, a touch lighter along
    the lit left and top. It keeps the silhouette crisp without a heavy black line."""
    px = image.load()
    x0, y0, x1, y1 = box
    marks = []

    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3]:
                continue
            touching = []
            lit = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if x0 <= nx < x1 and y0 <= ny < y1 and px[nx, ny][3] and px[nx, ny][3] != OUTLINE_ALPHA:
                    touching.append(px[nx, ny][:3])
                    lit = lit or dx == 1 or dy == 1          # the sprite is to the right or below: its lit side
            if touching:
                average = [sum(c[i] for c in touching) / len(touching) for i in range(3)]
                amount = 0.42 if lit else 0.3
                # Pull toward a warm dark so pale colors still get a firm edge
                color = tuple(int(v * amount + 24 * (1 - amount) * 0.5) for v in average)
                marks.append((x, y, color))

    for x, y, color in marks:
        px[x, y] = color + (OUTLINE_ALPHA,)


def thick_line(draw, points, color, width):
    draw.line(points, fill=rgba(color), width=width)
    # Round the joints so bent limbs don't show gaps
    r = (width - 1) / 2
    if r >= 0.5:
        for x, y in points:
            draw.ellipse((x - r, y - r, x + r, y + r), fill=rgba(color))


# ---- The crew ----------------------------------------------------------------------

# One look per crew member, in crew.js order. Colors are (lit, shade) pairs where it matters.
CREW = [
    # Marlow: wide-brim hat, long leather duster, sidearm, pack
    dict(skin=(226, 176, 136), hair=(96, 70, 50), head='hat', hat=(118, 84, 56),
         top=(170, 124, 78), pants=(92, 78, 70), boots=(64, 46, 36), coat=(158, 114, 72),
         pack=(110, 104, 76), holster=True, collar=True, vest=(112, 58, 48), carry='swing'),
    # Juno: scout out front, hair tied back, green jacket, red scarf, rifle at the ready
    dict(skin=(170, 112, 76), hair=(40, 30, 28), head='ponytail', hat=None,
         top=(98, 122, 76), pants=(106, 92, 72), boots=(70, 52, 40), coat=None,
         pack=None, scarf=(180, 60, 50), brow_goggles=True, carry='rifle'),
    # Big Tom: drives the wagon; bald, bearded, big, red work shirt
    dict(skin=(214, 162, 116), hair=(122, 82, 52), head='bald', hat=None,
         top=(166, 66, 54), pants=(80, 86, 104), boots=(70, 52, 40), coat=None,
         pack=None, beard=True, big=True, suspenders=True, rolled=True, carry='swing'),
    # Doc Ines: pale coat, hair in a bun, medic bag
    dict(skin=(130, 84, 58), hair=(28, 22, 22), head='bun', hat=None,
         top=(226, 218, 200), pants=(84, 80, 84), boots=(60, 46, 40), coat=(218, 210, 192),
         pack=None, medbag=True, glasses=True, stethoscope=True, carry='swing'),
    # Rook: NCR steel helmet, blue uniform, rifle slung, pack
    dict(skin=(206, 154, 110), hair=(60, 44, 36), head='helmet', hat=(108, 112, 100),
         top=(78, 102, 144), pants=(120, 108, 84), boots=(60, 46, 36), coat=None,
         pack=(118, 110, 80), slung=True, helmet_goggles=True, tags=True, carry='swing'),
    # Fenn: ghoul prospector, peeling skin, an old duster, a pack of tools
    dict(skin=(176, 146, 104), hair=(96, 78, 60), head='ghoul', hat=None,
         top=(118, 110, 84), pants=(92, 80, 64), boots=(62, 50, 40), coat=(132, 116, 82),
         pack=(104, 92, 70), holster=True, carry='swing'),
    # Kasi: ex-Great Khan, black mohawk, black leather vest over denim, a bandolier
    dict(skin=(196, 140, 100), hair=(34, 28, 28), head='mohawk', hat=None,
         top=(64, 56, 58), pants=(72, 88, 118), boots=(48, 38, 34), coat=None,
         pack=None, vest=(40, 36, 38), gear=('bandolier',), carry='swing'),
    # Dutch: escaped convict, big, brown cap, prison denim with the number still on it
    dict(skin=(150, 100, 70), hair=(40, 30, 28), head='cap', hat=(126, 98, 64),
         top=(78, 104, 144), pants=(62, 82, 118), boots=(56, 44, 38), coat=None,
         pack=(118, 110, 80), big=True, gear=('number',), rolled=True, carry='swing'),
    # Colm: Brotherhood scribe washout, the red scribe's robe with the hood down, glasses
    dict(skin=(228, 184, 146), hair=(176, 128, 74), head='bald', hat=None,
         top=(128, 48, 42), pants=(96, 70, 60), boots=(64, 48, 40), coat=(156, 58, 48),
         pack=(110, 96, 72), glasses=True, collar=True, carry='swing'),
]

CREW_W, CREW_H = 32, 64
CREW_FRAMES = 11          # 0-7 walk, 8 stand, 9 sit, 10 aiming (in a fight)


def leg_points(hip, thigh_angle, flex, thigh=11, shin=11):
    """Knee and ankle for a leg, angles in radians from straight down (forward is positive)."""
    hx, hy = hip
    knee = (hx + math.sin(thigh_angle) * thigh, hy + math.cos(thigh_angle) * thigh)
    shin_angle = thigh_angle - flex
    ankle = (knee[0] + math.sin(shin_angle) * shin, knee[1] + math.cos(shin_angle) * shin)
    return knee, ankle


def auto_shade(cell, skip=(), light=1.14, dark=0.8, min_size=8):
    """Rounds off flat-colored parts: each area of one color gets a lit left and top edge
    and a shaded right and bottom edge, the usual pixel-art way to give small limbs and
    clothes some volume. Areas close to a color in `skip` (skin, hair: already detailed)
    and tiny areas (eyes, buckles) are left alone."""
    px = cell.load()
    w, h = cell.size
    out = cell.copy()
    opx = out.load()
    seen = set()

    def skipped(color):
        return any(sum(abs(a - b) for a, b in zip(color[:3], s[:3])) < 30 for s in skip)

    for y0 in range(h):
        for x0 in range(w):
            c = px[x0, y0]
            if c[3] == 0 or c == OUTLINE or (x0, y0) in seen:
                continue
            region = []
            stack = [(x0, y0)]
            seen.add((x0, y0))
            while stack:
                x, y = stack.pop()
                region.append((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and px[nx, ny] == c:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            if len(region) < min_size or skipped(c):
                continue
            cells = set(region)
            for x, y in region:
                if (x + 1, y) not in cells or ((x, y + 1) not in cells and (x - 1, y) in cells):
                    opx[x, y] = rgba(darker(c[:3], dark))
                elif (x - 1, y) not in cells or (x, y - 1) not in cells:
                    opx[x, y] = rgba(lighter(c[:3], light))
    return out


def look_skip(look):
    """Colors auto_shade leaves alone for someone: their skin and hair, and shades of them."""
    colors = []
    for key in ('skin', 'hair'):
        if look.get(key):
            colors += [look[key], darker(look[key], 0.8), darker(look[key]), lighter(look[key], 1.15),
                       lighter(look[key], 1.3), lighter(look[key], 1.6), darker(look[key], 0.7)]
    return colors


def cloth(base, lift=1.16, drop=0.76, deep=0.56):
    """Lit, mid, shade, and deep tones for a piece of clothing (or skin) of one color."""
    return (lighter(base, lift), tuple(base[:3]), darker(base, drop), darker(base, deep))


def far_side(palette, amount=0.8):
    """The same tones a step darker, for the arm and leg on the far side of the body."""
    return tuple(darker(color, amount) for color in palette)


def form_shade(mask, palette, light='left'):
    """Shades a part like cloth over a rounded body: a bright edge on the lit side and the top,
    shadow gathering down the other side with a dithered edge, and a dark crease along the
    bottom of the shadowed side. light='right' turns it around (faces, which look right)."""
    lit, mid, shade, deep = palette
    m = mask.load()
    w, h = mask.size
    part = Image.new('RGBA', mask.size, (0, 0, 0, 0))
    px = part.load()
    toward = -1 if light == 'left' else 1

    def run(x, y, dx, dy, cap):
        for d in range(1, cap + 1):
            nx, ny = x + dx * d, y + dy * d
            if not (0 <= nx < w and 0 <= ny < h and m[nx, ny]):
                return d
        return cap + 1

    for y in range(h):
        for x in range(w):
            if not m[x, y]:
                continue
            lit_side = run(x, y, toward, 0, 3)
            dark_side = run(x, y, -toward, 0, 4)
            up = run(x, y, 0, -1, 2)
            down = run(x, y, 0, 1, 3)
            threshold = BAYER4[(y % 4) * 4 + x % 4]
            color = mid
            if dark_side <= 2 or (dark_side == 3 and threshold < 7):
                color = shade
            if (dark_side <= 1 and down <= 3) or (down <= 1 and dark_side <= 3):
                color = deep
            if (lit_side <= 1 or up <= 1) and dark_side > 2:
                color = lit
            px[x, y] = rgba(color)
    return part


def draw_person(image, ox, oy, look, pose, phase=0.0):
    """Draws one person into the frame whose top-left is (ox, oy), built from shaded parts: a
    torso with shoulders and a waist, tapered arms and legs with elbows and knees, hands and
    boots, clothes in layers, and a face turned to the right.
    pose: 'walk' (phase 0-1), 'stand', 'sit' (driving the wagon), 'aim' or 'fire'."""
    cell = Image.new('RGBA', (image.width, CREW_H), (0, 0, 0, 0))

    def part(shape, palette, light='left'):
        mask = Image.new('L', cell.size, 0)
        shape(ImageDraw.Draw(mask))
        cell.alpha_composite(form_shade(mask, palette, light))

    big = look.get('big', False)
    cx = ox + 15
    a = phase * math.pi * 2

    # Legs: angles and knee bends through the stride
    if pose == 'walk':
        legs = []
        for offset in (0.0, math.pi):          # near leg, then far leg
            p = a + offset
            flex = math.radians(8 + 38 * max(0.0, math.cos(p)) ** 1.5)
            legs.append((math.radians(26) * math.sin(p), flex))
    elif pose == 'stand':
        legs = [(math.radians(6), math.radians(2)), (math.radians(-5), math.radians(2))]
    elif pose in ('aim', 'fire'):
        legs = [(math.radians(14), math.radians(6)), (math.radians(-12), math.radians(3))]
    else:
        legs = [(math.radians(80), math.radians(80)), (math.radians(74), math.radians(76))]

    hip_y = 44 if pose == 'sit' else 38
    ankles = [leg_points((cx, hip_y), t, f)[1][1] for t, f in legs]
    if pose != 'sit':
        hip_y = round(hip_y + 58 - max(ankles))  # the lower foot rests on the ground
    hip = (cx, hip_y)

    skin = cloth(look['skin'], 1.1, 0.82, 0.66)
    hair = cloth(look['hair'], 1.25, 0.75, 0.55)
    top = cloth(look['top'])
    pants = cloth(look['pants'])
    boots = cloth(look['boots'], 1.3, 0.72, 0.5)
    coat = cloth(look['coat']) if look.get('coat') else None
    sleeve = coat or top
    tw = 6 if big else 5                        # half the torso's width
    sh = hip_y - 16                             # shoulder line
    neck_top = hip_y - 19
    shoulder = (cx + 1, sh + 2)
    hx, hy = cx + 1, neck_top - 5              # head center
    limb_r = (2.8, 2.3, 1.9) if big else (2.3, 1.9, 1.6)
    draw = ImageDraw.Draw(cell)

    def draw_leg(angles, near):
        thigh_angle, flex = angles
        start = (cx if near else cx - 1, hip_y)
        knee, ankle = leg_points(start, thigh_angle, flex)
        palette = pants if near else far_side(pants)
        part(lambda d: limb(d, [start, knee, ankle], (3.2 if big else 2.7, 2.3 if big else 2.0, 1.8)), palette)
        ax, ay = round(ankle[0]), round(ankle[1])
        boot = boots if near else far_side(boots)
        part(lambda d: d.polygon([(ax - 2, ay - 3), (ax + 1, ay - 3), (ax + 1, ay - 1), (ax + 4, ay), (ax + 4, ay + 2),
                                  (ax - 2, ay + 2)], fill=255), boot)
        d = ImageDraw.Draw(cell)
        d.line([(ax - 2, ay + 2), (ax + 4, ay + 2)], fill=rgba(darker(boot[3], 0.8)))       # the sole

    def hand(point, near=True):
        x, y = point
        palette = skin if near else far_side(skin, 0.85)
        part(lambda d: d.ellipse((x - 1.6, y - 1.4, x + 1.6, y + 1.8), fill=255), palette)

    def draw_arm(near, swing):
        sx, sy = (shoulder[0], shoulder[1]) if near else (shoulder[0] - 2, shoulder[1])
        upper = math.radians(-24 * swing)
        elbow = (sx + math.sin(upper) * 7, sy + math.cos(upper) * 7)
        fore = upper + math.radians(18 + 14 * max(0.0, swing))
        wrist = (elbow[0] + math.sin(fore) * 6, elbow[1] + math.cos(fore) * 6)
        palette = sleeve if near else far_side(sleeve)
        if look.get('rolled'):
            # Sleeves rolled to the elbow, bare forearms
            part(lambda d: limb(d, [(sx, sy), elbow], limb_r[:2]), palette)
            part(lambda d: limb(d, [elbow, wrist], limb_r[1:]), skin if near else far_side(skin, 0.85))
            part(lambda d: d.ellipse((elbow[0] - 2.2, elbow[1] - 1.4, elbow[0] + 2.2, elbow[1] + 1.4), fill=255), palette)
        else:
            part(lambda d: limb(d, [(sx, sy), elbow, wrist], limb_r), palette)
            cuff = palette[3]
            d = ImageDraw.Draw(cell)
            d.point((round(wrist[0]), round(wrist[1]) - 1), fill=rgba(cuff))
        hand((wrist[0] + math.sin(fore) * 1.2, wrist[1] + math.cos(fore) * 1.2), near)

    def reaching_arm(near, elbow, grip):
        sx, sy = (shoulder[0], shoulder[1]) if near else (shoulder[0] - 2, shoulder[1])
        palette = sleeve if near else far_side(sleeve)
        part(lambda d: limb(d, [(sx, sy), elbow, grip], limb_r), palette)
        hand(grip, near)

    near_swing = -math.sin(a) if pose == 'walk' else 0.0

    # ---- Behind the body: a slung rifle, the far arm, a pack ----
    if look.get('slung'):
        thick_line(draw, [(cx - 6, hip_y + 2), (cx + 4, hip_y - 20)], (70, 56, 44), 2)
        draw.line([(cx + 3, hip_y - 19), (cx + 6, hip_y - 24)], fill=rgba((90, 90, 90)), width=1)

    if look['carry'] == 'rifle' and pose == 'walk':
        pass
    elif pose in ('aim', 'fire'):
        reaching_arm(False, (cx + 5, hip_y - 12), (cx + 10, hip_y - 14))
    elif pose == 'sit':
        reaching_arm(False, (cx + 5, hip_y - 8), (cx + 10, hip_y - 9))
    else:
        draw_arm(False, -near_swing)

    if look.get('pack'):
        pack = cloth(look['pack'])
        part(lambda d: d.rounded_rectangle((cx - 10, hip_y - 17, cx - 3, hip_y - 3), 2, fill=255), pack)
        part(lambda d: d.ellipse((cx - 12, hip_y - 22, cx - 2, hip_y - 16), fill=255), cloth((150, 120, 90)))   # bedroll
        draw = ImageDraw.Draw(cell)
        draw.line([(cx - 9, hip_y - 21), (cx - 9, hip_y - 17)], fill=rgba((96, 76, 56)))
        draw.line([(cx - 9, hip_y - 9), (cx - 4, hip_y - 9)], fill=rgba(darker(look['pack'], 0.6)))         # a strap

    # ---- Legs ----
    far, near = legs[1], legs[0]
    draw_leg(far, False)
    draw_leg(near, True)
    part(lambda d: d.ellipse((cx - tw + 1, hip_y - 3, cx + tw, hip_y + 4), fill=255), pants)                # seat

    # ---- The torso ----
    torso = [(cx - tw, sh + 2), (cx - tw + 2, sh - 1), (cx + tw - 1, sh - 1), (cx + tw + 1, sh + 2),
             (cx + tw + 1, sh + 7), (cx + tw, hip_y - 3), (cx + tw, hip_y + 1), (cx - tw + 1, hip_y + 1),
             (cx - tw, hip_y - 4), (cx - tw - 1, sh + 6)]
    part(lambda d: d.polygon(torso, fill=255), top)
    draw = ImageDraw.Draw(cell)
    draw.polygon([(cx + tw - 3, sh - 1), (cx + tw - 1, sh - 1), (cx + tw - 2, sh + 2)], fill=rgba(top[0]))   # collar
    if look.get('buttons', True) and not coat:
        for y in range(sh + 3, hip_y - 3, 3):
            draw.point((cx + tw - 1, y), fill=rgba(top[3]))

    # A long coat over it: open down the front, its tails swinging over the legs
    if coat:
        sway = int(round(math.sin(a) * 1.5)) if pose == 'walk' else 0
        bottom = hip_y + (6 if pose == 'sit' else 12)
        part(lambda d: (d.polygon(torso, fill=255),
                        d.polygon([(cx - tw - 1, hip_y - 4), (cx + tw + 1, hip_y - 4), (cx + tw + 2, bottom),
                                   (cx - tw - 3 - sway, bottom + 1)], fill=255)), coat)
        draw = ImageDraw.Draw(cell)
        # The shirt (or a vest over it) showing down the open front, and the lapels
        inside = cloth(look['vest']) if look.get('vest') else top
        for y in range(sh + 1, hip_y - 2):
            draw.point((cx + tw - 1, y), fill=rgba(inside[1] if y > sh + 2 else top[0]))
            draw.point((cx + tw, y), fill=rgba(inside[2]))
        if look.get('vest'):
            for y in range(sh + 4, hip_y - 3, 3):
                draw.point((cx + tw, y), fill=rgba((200, 176, 110)))                 # vest buttons
        draw.line([(cx + tw - 3, sh), (cx + tw - 2, sh + 5)], fill=rgba(coat[3]))
        draw.line([(cx + 1, hip_y - 2), (cx + 1, bottom - 1)], fill=rgba(coat[2]))          # the split at the back
        draw.line([(cx - tw - 1 - sway, bottom), (cx + tw + 1, bottom - 1)], fill=rgba(coat[3]))   # the hem

    # A belt with a buckle
    draw.rectangle((cx - tw, hip_y - 2, cx + tw, hip_y - 1), fill=rgba((58, 44, 34)))
    draw.point((cx + tw - 2, hip_y - 2), fill=rgba((214, 184, 100)))
    draw.point((cx + tw - 2, hip_y - 1), fill=rgba((150, 120, 60)))

    if look.get('holster'):
        draw.rectangle((cx + 3, hip_y - 1, cx + 5, hip_y + 4), fill=rgba((72, 50, 36)))
        draw.point((cx + 4, hip_y - 2), fill=rgba((120, 120, 120)))
    if look.get('medbag'):
        part(lambda d: d.rounded_rectangle((cx - 9, hip_y - 7, cx - 3, hip_y + 1), 1, fill=255), cloth((150, 118, 80)))
        draw = ImageDraw.Draw(cell)
        draw.line([(cx - 6, hip_y - 5), (cx - 6, hip_y - 1)], fill=rgba((200, 50, 44)))
        draw.line([(cx - 8, hip_y - 3), (cx - 4, hip_y - 3)], fill=rgba((200, 50, 44)))
        draw.line([(cx - 4, hip_y - 16), (cx - 7, hip_y - 7)], fill=rgba((110, 84, 60)))
    if look.get('suspenders'):
        for x in (cx - tw + 2, cx + tw - 2):
            draw.line([(x, sh), (x, hip_y - 3)], fill=rgba((122, 92, 60)))
        draw.point((cx + tw - 2, hip_y - 3), fill=rgba((200, 170, 90)))
    if look.get('stethoscope'):
        draw.line([(cx + 1, sh), (cx + 3, sh + 6)], fill=rgba((80, 84, 90)))
        draw.line([(cx + 5, sh), (cx + 4, sh + 6)], fill=rgba((80, 84, 90)))
        draw.point((cx + 3, sh + 7), fill=rgba((190, 194, 200)))
        draw.point((cx + 4, sh + 7), fill=rgba((150, 154, 160)))
    if look.get('tags'):
        draw.line([(cx + 2, sh), (cx + 4, sh + 4)], fill=rgba((150, 150, 144)))
        draw.point((cx + 4, sh + 5), fill=rgba((206, 206, 198)))
    if look.get('collar') and coat:
        # A duster's collar turned up against the dust
        part(lambda d: d.polygon([(cx - 3, sh + 3), (cx - 2, neck_top - 1), (cx + 1, sh + 1)], fill=255), coat)

    # ---- Neck and head, turned to the right ----
    part(lambda d: d.rectangle((cx, neck_top, cx + 2, neck_top + 3), fill=255), far_side(skin, 0.85))
    part(lambda d: (d.ellipse((hx - 4, hy - 5, hx + 4, hy + 4), fill=255),
                    d.polygon([(hx - 3, hy + 1), (hx - 1, hy + 5), (hx + 3, hy + 5), (hx + 4, hy + 3), (hx + 4, hy)], fill=255),
                    d.polygon([(hx + 4, hy - 1), (hx + 5, hy + 1), (hx + 4, hy + 2)], fill=255)), skin, light='right')
    draw = ImageDraw.Draw(cell)
    # Ear, eye, brow, nostril, mouth
    draw.point((hx - 2, hy), fill=rgba(skin[2]))
    draw.point((hx - 2, hy + 1), fill=rgba(skin[3]))
    draw.point((hx - 1, hy), fill=rgba(skin[3]))
    draw.point((hx + 1, hy - 1), fill=rgba((236, 230, 220)))
    draw.point((hx + 2, hy - 1), fill=rgba((40, 30, 28)))
    brow = darker(look['hair'], 0.8) if look['head'] not in ('bald', 'ghoul') else skin[3]
    draw.line([(hx + 1, hy - 3), (hx + 3, hy - 3)], fill=rgba(brow))
    draw.point((hx + 4, hy + 2), fill=rgba(skin[3]))
    draw.line([(hx + 2, hy + 3), (hx + 3, hy + 3)], fill=rgba(darker(look['skin'], 0.62)))
    draw.point((hx, hy + 2), fill=rgba(skin[2]))                                           # cheekbone

    if look.get('beard'):
        part(lambda d: d.polygon([(hx - 3, hy + 1), (hx + 1, hy + 2), (hx + 4, hy + 2), (hx + 4, hy + 5), (hx + 2, hy + 8),
                                  (hx - 1, hy + 8), (hx - 3, hy + 5)], fill=255), hair, light='right')
        draw = ImageDraw.Draw(cell)
        draw.line([(hx + 2, hy + 3), (hx + 3, hy + 3)], fill=rgba(darker(look['skin'], 0.5)))    # the mouth, in the beard
        draw.line([(hx + 1, hy + 2), (hx + 4, hy + 2)], fill=rgba(hair[0]))                       # mustache

    head = look['head']
    if head == 'hat':
        hat = cloth(look['hat'], 1.2, 0.74, 0.54)
        for x in range(hx - 3, hx + 6):                                                          # the brim's shade
            for y in (hy - 3, hy - 2):
                if cell.getpixel((x, y))[3] and cell.getpixel((x, y))[:3] != (40, 30, 28):
                    draw.point((x, y), fill=rgba(darker(cell.getpixel((x, y)), 0.8)))
        part(lambda d: d.rectangle((hx - 5, hy - 3, hx - 3, hy + 1), fill=255), hair)                     # hair at the back
        part(lambda d: d.polygon([(hx - 4, hy - 4), (hx - 3, hy - 9), (hx + 3, hy - 9), (hx + 4, hy - 4)], fill=255), hat)
        part(lambda d: d.polygon([(hx - 8, hy - 4), (hx - 4, hy - 5), (hx + 5, hy - 5), (hx + 9, hy - 3), (hx + 8, hy - 2),
                                  (hx - 7, hy - 3)], fill=255), hat)
        draw = ImageDraw.Draw(cell)
        draw.line([(hx - 3, hy - 5), (hx + 3, hy - 5)], fill=rgba(darker(look['hat_band'] if look.get('hat_band') else look['hat'], 0.6)))
        draw.point((hx, hy - 9), fill=rgba(hat[2]))                                              # the pinch
    elif head == 'helmet':
        helmet = cloth(look['hat'], 1.22, 0.74, 0.54)
        part(lambda d: d.chord((hx - 6, hy - 9, hx + 6, hy + 3), 180, 360, fill=255), helmet)
        draw = ImageDraw.Draw(cell)
        draw.line([(hx - 6, hy - 3), (hx + 6, hy - 3)], fill=rgba(helmet[3]))
        draw.line([(hx - 1, hy - 2), (hx, hy + 4)], fill=rgba((70, 58, 48)))                              # chin strap
    elif head in ('ponytail', 'bun'):
        part(lambda d: (d.chord((hx - 5, hy - 6, hx + 4, hy + 3), 180, 360, fill=255),
                        d.rectangle((hx - 5, hy - 2, hx - 2, hy + 2), fill=255)), hair)
        if head == 'ponytail':
            sway = int(round(math.sin(a + 1) * 1.5)) if pose == 'walk' else 0
            part(lambda d: limb(d, [(hx - 5, hy - 1), (hx - 8, hy + 3 + sway), (hx - 8, hy + 7 + sway)], (1.6, 1.4, 1)), hair)
            draw = ImageDraw.Draw(cell)
            draw.point((hx - 5, hy - 1), fill=rgba((176, 58, 50)))                                          # the tie
        else:
            part(lambda d: d.ellipse((hx - 8, hy - 7, hx - 3, hy - 2), fill=255), hair)
        draw = ImageDraw.Draw(cell)
        draw.point((hx - 1, hy - 5), fill=rgba(lighter(look['hair'], 1.8)))
    elif head == 'mohawk':
        part(lambda d: d.rectangle((hx - 2, hy - 9, hx + 1, hy - 4), fill=255), hair)
        draw = ImageDraw.Draw(cell)
        draw.point((hx - 3, hy - 7), fill=rgba(hair[1]))
        draw.point((hx, hy - 10), fill=rgba(hair[0]))
    elif head == 'hood':
        part(lambda d: (d.pieslice((hx - 6, hy - 7, hx + 5, hy + 4), 150, 390, fill=255),
                        d.rectangle((hx - 6, hy - 2, hx - 3, hy + 6), fill=255)), hair)
        if not look.get('open_hood'):
            part(lambda d: d.rectangle((hx, hy + 2, hx + 4, hy + 4), fill=255), hair, light='right')        # a wrap over the mouth
    elif head == 'bandana':
        part(lambda d: d.pieslice((hx - 5, hy - 6, hx + 4, hy + 2), 180, 360, fill=255), hair)
        part(lambda d: d.polygon([(hx - 1, hy + 1), (hx + 5, hy + 1), (hx + 4, hy + 4), (hx + 1, hy + 6)], fill=255),
             cloth(look['bandana']), light='right')
    elif head == 'spikes':
        part(lambda d: d.pieslice((hx - 5, hy - 6, hx + 5, hy + 2), 180, 360, fill=255), cloth((110, 110, 110)))
        draw = ImageDraw.Draw(cell)
        for dx in (-3, 0, 3):
            draw.line([(hx + dx, hy - 6), (hx + dx, hy - 9)], fill=rgba((170, 168, 160)))
    elif head == 'cap':
        cap = cloth(look['hat'])
        part(lambda d: d.pieslice((hx - 5, hy - 6, hx + 4, hy + 1), 180, 360, fill=255), cap)
        part(lambda d: d.polygon([(hx + 1, hy - 3), (hx + 7, hy - 3), (hx + 7, hy - 2), (hx + 1, hy - 2)], fill=255), far_side(cap))
    elif head == 'ghoul':
        raw = (168, 96, 78)
        for x, y in ((hx - 2, hy - 3), (hx + 1, hy - 4), (hx - 3, hy + 1), (hx, hy + 3)):
            draw.point((x, y), fill=rgba(raw))
        draw.rectangle((hx + 1, hy - 2, hx + 3, hy), fill=rgba((44, 32, 30)))            # the socket
        draw.point((hx + 2, hy - 1), fill=rgba((230, 120, 60)))
        draw.point((hx + 4, hy + 1), fill=rgba((44, 32, 30)))                             # the nose hole
        draw.line([(hx + 1, hy + 4), (hx + 4, hy + 4)], fill=rgba((226, 214, 180)))       # teeth
        draw.point((hx + 2, hy + 4), fill=rgba((60, 40, 36)))
    elif head == 'bald':
        draw.point((hx - 1, hy - 4), fill=rgba(lighter(look['skin'], 1.2)))
        draw.point((hx, hy - 4), fill=rgba(lighter(look['skin'], 1.2)))
        part(lambda d: d.rectangle((hx - 4, hy - 2, hx - 3, hy + 2), fill=255), hair)

    draw = ImageDraw.Draw(cell)
    if look.get('glasses'):
        rim = (190, 172, 120)
        for x, y in ((hx, hy - 1), (hx + 3, hy - 1), (hx + 1, hy - 2), (hx + 2, hy - 2), (hx + 1, hy), (hx + 2, hy)):
            draw.point((x, y), fill=rgba(rim))
    if look.get('brow_goggles'):
        draw.line([(hx - 4, hy - 4), (hx + 3, hy - 5)], fill=rgba((66, 52, 40)))
        part(lambda d: d.rectangle((hx + 1, hy - 7, hx + 4, hy - 4), fill=255), cloth((188, 150, 84)))
        draw = ImageDraw.Draw(cell)
        draw.point((hx + 2, hy - 6), fill=rgba((150, 210, 210)))
        draw.point((hx + 3, hy - 5), fill=rgba((80, 140, 146)))
    if look.get('helmet_goggles'):
        part(lambda d: d.rectangle((hx + 1, hy - 7, hx + 4, hy - 5), fill=255), cloth((150, 130, 90)))
        draw = ImageDraw.Draw(cell)
        draw.point((hx + 2, hy - 6), fill=rgba((150, 210, 210)))
    if look.get('scarf'):
        scarf = cloth(look['scarf'])
        flutter = int(round(math.sin(a * 2))) if pose == 'walk' else 0
        part(lambda d: d.rounded_rectangle((cx - 2, neck_top + 1, cx + 4, neck_top + 5), 2, fill=255), scarf)
        part(lambda d: limb(d, [(cx - 2, neck_top + 3), (cx - 6, neck_top + 6 + flutter), (cx - 8, neck_top + 5 + flutter)],
                            (1.4, 1.2, 1)), far_side(scarf, 0.88))

    # ---- Gang gear, so each gang reads at a glance ----
    draw = ImageDraw.Draw(cell)
    gear = look.get('gear', ())
    ty = hip_y - 17                                      # top of the torso
    top_color = look['top']
    if 'bandolier' in gear:
        draw.line([(cx - tw, ty + 1), (cx + tw, ty + 13)], fill=rgba((84, 62, 44)), width=2)
        for i in range(4):
            draw.point((cx - tw + 2 + i * 3, ty + 3 + i * 3), fill=rgba((214, 176, 80)))
    if 'wraps' in gear:
        for i in range(3):
            draw.line([(cx - tw, ty + 4 + i * 4), (cx + tw, ty + 2 + i * 4)], fill=rgba(lighter(top_color, 1.25)))
    if 'plates' in gear:
        part(lambda d: d.rectangle((cx - tw + 1, ty + 2, cx + tw, ty + 8), fill=255), cloth((126, 122, 116)))
        part(lambda d: d.rectangle((cx - tw + 2, ty + 9, cx + tw - 1, ty + 14), fill=255), cloth((122, 84, 60)))   # a rusty one
        draw = ImageDraw.Draw(cell)
        for x, y in ((cx - tw + 2, ty + 3), (cx + tw - 1, ty + 3), (cx, ty + 10)):
            draw.point((x, y), fill=rgba((200, 196, 186)))
    if 'number' in gear:
        draw.rectangle((cx - 3, ty + 4, cx + 3, ty + 7), fill=rgba((228, 222, 204)))
        for x in (cx - 2, cx, cx + 2):
            draw.point((x, ty + 5), fill=rgba((40, 40, 44)))
    if 'tatters' in gear:
        for x in range(cx - tw, cx + tw + 1, 3):
            draw.point((x, hip_y), fill=(0, 0, 0, 0))
            draw.point((x + 1, hip_y + 1), fill=rgba(darker(top_color, 0.8)))
        draw.point((cx - 2, ty + 6), fill=rgba(darker(top_color, 0.6)))
        draw.point((cx + 3, ty + 11), fill=rgba(darker(top_color, 0.6)))
    if 'goggles' in gear:
        draw.rectangle((hx - 3, hy - 5, hx + 4, hy - 3), fill=rgba((58, 52, 48)))
        draw.point((hx + 1, hy - 4), fill=rgba((140, 200, 210)))
        draw.point((hx + 3, hy - 4), fill=rgba((140, 200, 210)))
    if 'armband' in gear:
        # A military police armband on the near arm, and a white helmet band
        px_, py_ = shoulder
        draw.rectangle((px_ - 2, py_ + 4, px_ + 2, py_ + 6), fill=rgba((230, 226, 214)))
        draw.point((px_, py_ + 5), fill=rgba((40, 40, 44)))
    if 'redcloth' in gear:
        # The Legion's red: a cloth over the chest and a skirt of red strips
        part(lambda d: d.polygon([(cx - tw, ty + 1), (cx + tw, ty + 1), (cx + tw - 1, ty + 9), (cx - tw + 1, ty + 9)], fill=255),
             cloth((168, 44, 38)))
        draw = ImageDraw.Draw(cell)
        for x in range(cx - tw, cx + tw + 1, 2):
            draw.line([(x, hip_y - 1), (x, hip_y + 3)], fill=rgba((150, 38, 34) if x % 4 else (120, 30, 28)))
    if 'sash' in gear:
        draw.line([(cx + tw, ty + 1), (cx - tw, ty + 12)], fill=rgba((196, 170, 90)), width=2)
    if 'pauldron' in gear:
        px_, py_ = shoulder
        part(lambda d: d.pieslice((px_ - 5, py_ - 4, px_ + 4, py_ + 5), 180, 360, fill=255), cloth((92, 64, 44)))
        draw = ImageDraw.Draw(cell)
        for dx in (-3, 0, 3):
            draw.point((px_ + dx, py_ - 4), fill=rgba((200, 196, 186)))            # spikes

    # ---- The near arm, over the body ----
    if look['carry'] == 'rifle' and pose == 'walk':
        bob = int(round(math.sin(a * 2) * 0.6))
        # Rifle held across the body, muzzle down and forward
        thick_line(draw, [(cx - 4, hip_y - 8 + bob), (cx + 12, hip_y - 2 + bob)], (70, 56, 44), 2)
        draw.line([(cx + 6, hip_y - 5 + bob), (cx + 13, hip_y - 2 + bob)], fill=rgba((96, 96, 100)), width=1)
        reaching_arm(False, (cx + 1, hip_y - 7 + bob), (cx + 6, hip_y - 5 + bob))
        reaching_arm(True, (cx - 1, hip_y - 9 + bob), (cx - 3, hip_y - 8 + bob))
    elif pose in ('aim', 'fire'):
        weapon = look.get('weapon', 'rifle')
        gy = hip_y - 15
        draw = ImageDraw.Draw(cell)
        if weapon == 'rifle':
            thick_line(draw, [(cx - 3, gy + 2), (cx + 12, gy)], (70, 56, 44), 2)
            draw.line([(cx + 8, gy - 1), (cx + 17, gy - 1)], fill=rgba((110, 110, 116)), width=1)
            muzzle = (cx + 18, gy - 1)
        elif weapon == 'pistol':
            draw.rectangle((cx + 9, gy - 1, cx + 14, gy), fill=rgba((110, 110, 116)))
            draw.rectangle((cx + 9, gy + 1, cx + 10, gy + 2), fill=rgba((60, 50, 44)))
            muzzle = (cx + 15, gy - 1)
        elif weapon == 'dynamite':
            gy -= 8
            draw.rectangle((cx + 9, gy - 4, cx + 10, gy + 1), fill=rgba((196, 50, 40)))
            draw.point((cx + 10, gy - 5), fill=rgba((230, 200, 90)))
            muzzle = (cx + 11, gy - 6)
        else:
            muzzle = None                                   # bare hands, reaching
        reaching_arm(True, (cx + 4, gy + 3), (cx + 9, gy + 1))
        if pose == 'fire' and muzzle:
            draw = ImageDraw.Draw(cell)
            mx, my = muzzle
            draw.polygon([(mx, my - 3), (mx + 5, my), (mx, my + 3), (mx + 2, my)], fill=rgba((255, 230, 150)))
            draw.point((mx + 1, my), fill=rgba((255, 255, 230)))
    elif pose == 'sit':
        reaching_arm(True, (cx + 6, hip_y - 7), (cx + 11, hip_y - 8))
    else:
        draw_arm(True, near_swing)

    color_outline(cell, (0, 0, cell.width, CREW_H))
    image.alpha_composite(cell, (0, oy))


def make_crew():
    image = Image.new('RGBA', (CREW_W, CREW_H * CREW_FRAMES * len(CREW)), (0, 0, 0, 0))

    for index, look in enumerate(CREW):
        base = index * CREW_FRAMES * CREW_H
        for frame in range(8):
            draw_person(image, 0, base + frame * CREW_H, look, 'walk', frame / 8)
        draw_person(image, 0, base + 8 * CREW_H, look, 'stand')
        draw_person(image, 0, base + 9 * CREW_H, look, 'sit')
        draw_person(image, 0, base + 10 * CREW_H, look, 'aim')

    image.save(os.path.join(IMG_OUT, 'crew_hd.png'))


# ---- The wagon ---------------------------------------------------------------------

WAGON_W, WAGON_H = 144, 80
WAGON_FRAMES = 4


def draw_wheel(draw, cx, cy, r, turn, shade=1.0):
    """A wooden wagon wheel: an iron tire over a thick wooden rim, twelve tapered spokes,
    and a turned hub with an iron band. Lit from the upper left. shade < 1 darkens it (for
    the far side of the wagon)."""
    def c(color):
        return rgba(tuple(int(v * shade) for v in color))

    tire, tire_lit = (54, 50, 52), (128, 122, 116)
    rim, rim_lit, rim_dark = (138, 96, 62), (170, 124, 82), (92, 62, 42)
    spoke, spoke_dark = (150, 106, 68), (104, 72, 48)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c(tire))
    draw.ellipse((cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2), fill=c(rim))
    draw.arc((cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2), 150, 260, fill=c(rim_lit))
    draw.arc((cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2), 330, 80, fill=c(rim_dark))
    draw.ellipse((cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4), fill=(0, 0, 0, 0))
    # Joints where the rim's wooden segments meet
    for joint in range(6):
        a = joint * math.pi / 3 + turn + math.pi / 12
        draw.point((cx + math.cos(a) * (r - 3), cy + math.sin(a) * (r - 3)), fill=c(rim_dark))
    # Spokes: thick at the hub, thinner at the rim, the lower right ones in shadow
    for n in range(12):
        a = n * math.pi / 6 + turn
        dx, dy = math.cos(a), math.sin(a)
        color = spoke_dark if dx + dy > 0.6 else spoke
        draw.line([(cx + dx * 3, cy + dy * 3), (cx + dx * (r - 3.5), cy + dy * (r - 3.5))], fill=c(color), width=1)
        draw.point((cx + dx * 4 - dy * 0.6, cy + dy * 4 + dx * 0.6), fill=c(color))
    # The hub: wood, an iron band, and the axle cap
    draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=c(rim))
    draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), outline=c((70, 64, 62)))
    draw.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=c((66, 62, 64)))
    draw.point((cx - 1, cy - 1), fill=c((150, 146, 140)))
    draw.point((cx - 3, cy - 2), fill=c(rim_lit))
    # Light glinting on the iron tire, and wear darkening its bottom
    draw.arc((cx - r, cy - r, cx + r, cy + r), 195, 255, fill=c(tire_lit))
    draw.arc((cx - r, cy - r, cx + r, cy + r), 60, 120, fill=c((36, 32, 34)))


WAGON_WEARS = 3            # clean, worn, battered: follows the wagon's condition
WAGON_SWINGS = 4          # the lantern and pots swaying as it rolls

NCR_BROWN, NCR_RED = (112, 66, 42), (168, 52, 42)


def ncr_bear_mask():
    """The NCR's two-headed bear walking left, 46x24: drawn from shapes at four times the
    size, then shrunk, so the silhouette comes out clean. A gap is cut round the near head
    so the two heads read apart."""
    k, w, h = 4, 46, 24
    big = Image.new('L', (w * k, h * k), 0)
    d = ImageDraw.Draw(big)

    def e(x0, y0, x1, y1, v=255):
        d.ellipse((x0 * k, y0 * k, x1 * k, y1 * k), fill=v)

    def poly(pts, v=255):
        d.polygon([(x * k, y * k) for x, y in pts], fill=v)

    e(15, 6, 41, 17)                                   # body
    e(15, 2, 29, 13)                                   # shoulder hump
    e(32, 5, 44, 16)                                   # rump
    for x0 in (15, 21.5, 32, 38):                      # four legs, paws forward
        d.rounded_rectangle((x0 * k, 12 * k, (x0 + 4) * k, 21 * k), k, fill=255)
        e(x0 - 1.8, 19, x0 + 3.6, 22)
    poly([(43, 7), (45.5, 8.5), (43.5, 10)])           # tail
    poly([(19, 4), (11, 3), (10, 8.5), (19, 10)])      # the far head, up and behind
    e(6, 1, 14, 8.5)
    e(1, 3.5, 9, 7.5)
    e(10, 0, 13, 3)
    e(2, 6.5, 15, 18, 0)                               # the gap
    e(-2, 9.5, 10, 16.5, 0)
    poly([(19, 11), (13, 11.5), (13, 16), (19, 16)])   # the near head
    e(4, 9, 12, 16)
    e(-1, 11.5, 7, 15.5)
    e(8.5, 8, 11.5, 11)
    return big.resize((w, h), Image.BOX).point(lambda v: 255 if v > 118 else 0)


def draw_ncr_bear(cell, x0, y0, rng, fade):
    """The bear from the NCR flag painted on the canvas: tan-brown, lit along its back, dark
    underneath, walking on a green grass mound under the red star, over the red stripe.
    Some of the paint has flaked away, more as the wagon wears."""
    paint = Image.new('RGBA', (58, 34), (0, 0, 0, 0))
    px = paint.load()
    mask = ncr_bear_mask()
    lit, mid, dark, line = (196, 146, 96), (162, 108, 66), (116, 72, 44), (70, 42, 30)
    bx, by = 10, 3

    def inside(x, y):
        return 0 <= x < 46 and 0 <= y < 24 and mask.getpixel((x, y))

    # The grass mound it walks on
    d = ImageDraw.Draw(paint)
    d.ellipse((bx - 2, by + 19, bx + 46, by + 27), fill=(84, 136, 64, 255))
    d.ellipse((bx + 2, by + 19, bx + 40, by + 23), fill=(116, 168, 82, 255))
    for x in range(bx, bx + 44, 3):
        px[x, by + 19 + (x % 2)] = (140, 190, 96, 255)
    for y in range(24):
        for x in range(46):
            if not inside(x, y):
                continue
            color = mid
            if not inside(x, y - 1) or not inside(x - 1, y - 1):
                color = lit
            elif not inside(x, y + 1) or not inside(x, y + 2):
                color = dark
            elif (x * 7 + y * 3) % 11 == 0:
                color = dark                                   # fur
            px[x + bx, y + by] = color + (255,)
    # A dark painted outline round the bear
    for y in range(-1, 25):
        for x in range(-1, 47):
            if not inside(x, y) and any(inside(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                if px[x + bx, y + by][3] == 0 or y > 18:
                    px[x + bx, y + by] = line + (255,)
    # The eyes and noses
    for x, y in ((4, 4), (2, 5), (6, 12), (0, 13)):
        px[x + bx, y + by] = line + (255,)
    # The red star and the red stripe
    star = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 3.8 if i % 2 == 0 else 1.6
        star.append((4 + math.cos(a) * r, 4.5 + math.sin(a) * r))
    d.polygon(star, fill=NCR_RED + (255,))
    d.rectangle((2, 31, 56, 32), fill=NCR_RED + (255,))
    # Chips of paint flaked off: small clusters, not single specks
    painted = [(x, y) for y in range(34) for x in range(58) if px[x, y][3]]
    for _ in range(int(len(painted) * fade / 3)):
        x, y = rng.choice(painted)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1))[:rng.randint(2, 4)]:
            if x + dx < 58 and y + dy < 34:
                px[x + dx, y + dy] = (0, 0, 0, 0)
    cell.alpha_composite(paint, (x0, y0))


RIVAL_TEAL, RIVAL_TEAL_LIT, RIVAL_TEAL_DARK, RIVAL_GOLD = (44, 122, 124), (92, 170, 166), (28, 82, 90), (226, 184, 84)


def draw_rival_emblem(cell):
    """A rival outfit's fresh paint: a teal band along the canvas and a roundel with a gold
    compass star in it."""
    px = cell.load()
    for x in range(34, 117):
        for y in range(33, 39):
            if px[x, y][3]:
                px[x, y] = rgba(RIVAL_TEAL_LIT if y == 33 else RIVAL_TEAL_DARK if y == 38 else RIVAL_TEAL)
        if px[x, 30][3]:
            px[x, 30] = rgba(RIVAL_GOLD)
    draw = ImageDraw.Draw(cell)
    cx, cy, r = 78, 19, 10
    draw.ellipse((cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1), fill=rgba(RIVAL_TEAL_DARK))
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba(RIVAL_TEAL))
    draw.arc((cx - r, cy - r, cx + r, cy + r), 180, 300, fill=rgba(RIVAL_TEAL_LIT))
    for long_, turn_ in ((5, math.pi / 4), (8.5, 0)):
        star = []
        for i in range(8):
            a = turn_ - math.pi / 2 + i * math.pi / 4
            d = long_ if i % 2 == 0 else 1.8
            star.append((cx + math.cos(a) * d, cy + math.sin(a) * d))
        draw.polygon(star, fill=rgba(RIVAL_GOLD if turn_ == 0 else (188, 146, 62)))
    draw.point((cx, cy), fill=rgba((255, 240, 190)))


def draw_wagon(image, oy, wheel, wear=0, swing=0, unhitched=False, livery='ncr'):
    cell = Image.new('RGBA', (WAGON_W, WAGON_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(cell)
    rng = random.Random(7 + wear * 31)
    turn = wheel * math.pi / 24
    sway = (0, 1, 0, -1)[swing]
    canvas_lit, canvas_mid, canvas_shade, canvas_deep = (238, 228, 202), (216, 202, 172), (178, 162, 134), (140, 124, 100)
    # Old canvas yellows, then goes dingy
    stain = ((0, 0), (0.24, (214, 188, 124)), (0.38, (164, 144, 116)))[wear]
    if wear:
        canvas_lit, canvas_mid, canvas_shade, canvas_deep = (mix(c, stain[1], stain[0]) for c in (canvas_lit, canvas_mid, canvas_shade, canvas_deep))
    wood, wood_lit, wood_dark = (126, 88, 56), (158, 114, 74), (82, 56, 40)
    if livery == 'rival':
        # New canvas, bleached nearly white, and fresh-cut boards
        canvas_lit, canvas_mid, canvas_shade, canvas_deep = (246, 244, 236), (224, 222, 212), (184, 186, 182), (142, 148, 150)
        wood, wood_lit, wood_dark = (150, 110, 72), (184, 142, 96), (96, 68, 46)
    iron, iron_lit = (64, 60, 62), (150, 146, 140)

    # The far side of the wagon: its two wheels, peeking out behind, in shadow
    draw_wheel(draw, 57, 61, 15, turn + 0.13, 0.62)
    draw_wheel(draw, 113, 63, 13, turn * 15 / 13 + 0.13, 0.62)
    # Running gear under the bed: axles, the reach pole between them, and the dark underside
    draw.rectangle((36, 55, 126, 59), fill=rgba((58, 42, 32)))
    draw.rectangle((49, 58, 112, 60), fill=rgba(wood_dark))
    draw.line([(49, 61), (112, 62)], fill=rgba((70, 50, 36)), width=2)
    for x, y in ((52, 60), (108, 62)):
        draw.rectangle((x - 5, y - 1, x + 5, y + 1), fill=rgba((66, 60, 60)))       # the axles
    if unhitched:
        # At camp the tongue is down, resting on the ground
        draw.line([(112, 57), (139, 76)], fill=rgba(wood_dark), width=3)
        draw.line([(112, 56), (139, 75)], fill=rgba(wood))
        draw.rectangle((137, 75, 141, 77), fill=rgba((66, 60, 60)))              # the iron end
    else:
        draw.rectangle((112, 56, 143, 58), fill=rgba(wood_dark))
        draw.line([(112, 56), (143, 56)], fill=rgba(wood))

    # ---- The canvas bonnet: a prairie schooner's arched cover, bulging in panels between the
    # hoops, flaring out at the back into a gathered end, open at the front
    seams = [36, 56, 76, 96, 117]
    bulge = 3.0 - wear * 0.7 + (0, 0.5, 0, -0.5)[swing]   # a tired canvas sags; the wind fills it and lets go

    def top_at(x):
        for a_, b_ in zip(seams, seams[1:]):
            if a_ <= x <= b_:
                t = (x - a_) / (b_ - a_)
                return 6.5 - bulge * math.sin(math.pi * t) + ((x - 76) / 42) ** 2 * 1.6
        return 7

    back = [(40, 44), (35, 39), (31, 30), (29, 20), (30, 12), (33, 7), (36, 6)]
    front = [(117, 6), (123, 7), (128, 11), (130, 18), (130, 30), (128, 39), (125, 44)]
    outline_pts = back + [(x, top_at(x)) for x in range(37, 117)] + front
    mask = Image.new('L', (WAGON_W, WAGON_H), 0)
    ImageDraw.Draw(mask).polygon(outline_pts, fill=255)
    mpx, px = mask.load(), cell.load()
    tops = {}
    for x in range(WAGON_W):
        column = [y for y in range(WAGON_H) if mpx[x, y]]
        if column:
            tops[x] = column[0]
    for x, top in tops.items():
        left = max([h for h in seams if h <= x], default=29)
        right = min([h for h in seams if h > x], default=131)
        t = (x - left) / max(right - left, 1)
        for y in range(top, 45):
            if not mpx[x, y]:
                continue
            v = (y - top) / max(44 - top, 1)
            level = 0.1 + v * 0.55 + (t - 0.3) * 0.75 + (0.18 if t < 0.12 else 0)
            if x < 37:
                level = 0.35 + v * 0.45 + (37 - x) * 0.03        # the gathered back end, turning away
            if x > 117:
                level = 0.2 + v * 0.4                             # the front rim, facing the light
            level += ((BAYER4[(y % 4) * 4 + x % 4] + 0.5) / 16 - 0.5) * 0.2
            color = canvas_lit if level < 0.28 else canvas_mid if level < 0.56 else canvas_shade if level < 0.84 else canvas_deep
            px[x, y] = rgba(color)
    # The seams over the hoops, bowing out a little, a shadow on one side and light on the other
    for h in seams[1:-1]:
        top = int(round(top_at(h)))
        for y in range(top, 44):
            v = (y - top) / (44 - top)
            x = h + round(math.sin(math.pi * v) * 0.8)
            px[x, y] = rgba(canvas_deep)
            px[x + 1, y] = rgba(canvas_lit if v < 0.7 else canvas_mid)
    # The top edge catches the sky
    for x in range(37, 117):
        px[x, tops[x]] = rgba((248, 242, 222))
    # The back end gathered with a drawstring: pleats fanning out from the pucker
    for i, (x0, y0) in enumerate(((32, 10), (30, 18), (30, 26), (32, 34), (35, 40))):
        draw.line([(x0 + 1, y0), (x0 + 5, y0 + (i - 2) * 0.6)], fill=rgba(canvas_deep))
    draw.line([(34, 8), (32, 16), (32, 28), (35, 38), (39, 43)], fill=rgba(canvas_shade))
    # The front: a rim of canvas round the dark opening, cargo glimpsed inside
    draw.polygon([(118, 9), (123, 10), (127, 16), (127, 38), (123, 44), (117, 44), (116, 22)], fill=rgba((50, 40, 36)))
    draw.line([(118, 8), (124, 9), (128, 14), (129, 22)], fill=rgba((250, 244, 226)))
    draw.line([(129, 22), (128, 38), (125, 43)], fill=rgba(canvas_mid))

    # Patches of other cloth, stitched on
    for x0, y0, w, h, cloth in () if livery == 'rival' else ((108, 24, 7, 8, (196, 184, 150)), (40, 10, 8, 7, (150, 160, 170)), (107, 9, 6, 6, (170, 140, 104))):
        draw.rectangle((x0, y0, x0 + w, y0 + h), fill=rgba(cloth))
        draw.line([(x0, y0), (x0 + w, y0)], fill=rgba(mix(cloth, (255, 255, 255), 0.3)))
        for x in range(x0, x0 + w + 1, 2):
            draw.point((x, y0 + h), fill=rgba(darker(cloth, 0.7)))
        for y in range(y0, y0 + h + 1, 2):
            draw.point((x0, y), fill=rgba(darker(cloth, 0.7)))
            draw.point((x0 + w, y), fill=rgba(darker(cloth, 0.7)))

    # The NCR bear, painted on the side
    if livery == 'rival':
        draw_rival_emblem(cell)
    else:
        draw_ncr_bear(cell, 50, 7, rng, wear * 0.05)

    # Dust and grime climbing up from the bottom, worse as it wears
    px = cell.load()
    reach = 8 + wear * 5 - (5 if livery == 'rival' else 0)
    for x in range(30, 129):
        for y in range(44 - reach, 45):
            if px[x, y][3] and BAYER4[(y % 4) * 4 + x % 4] < (y - (44 - reach)) / reach * (9 + wear * 3):
                px[x, y] = rgba(mix(px[x, y][:3], (150, 118, 84), 0.45))
    for x, y, w, h in () if livery == 'rival' else ((42, 30, 6, 5), (100, 36, 6, 4)) + (((110, 16, 4, 6), (44, 20, 5, 5)) if wear else ()):
        draw.ellipse((x, y, x + w, y + h), fill=rgba((184, 158, 118)))

    if wear >= 1:
        # A tear, and a rope come loose
        draw.line([(62, 14), (66, 20), (64, 23)], fill=rgba((70, 56, 46)), width=1)
        draw.line([(63, 14), (67, 20)], fill=rgba(canvas_lit))
    if wear >= 2:
        # A big ragged hole, the hoop and dark cargo showing through, and a flap hanging down
        hole = [(80, 10), (88, 9), (92, 14), (90, 22), (84, 24), (79, 18)]
        draw.polygon(hole, fill=rgba((52, 42, 38)))
        draw.line([(90, 9), (89, 24)], fill=rgba(wood_dark))                     # the hoop inside
        draw.rectangle((81, 17, 87, 23), fill=rgba((84, 66, 50)))                # a crate inside
        draw.polygon([(84, 24), (90, 22), (91, 31), (87, 33)], fill=rgba(canvas_shade))
        draw.line([(87, 33), (91, 31)], fill=rgba(canvas_deep))
        # Patches of the old paint gone grey, and the canvas stained dark
        for x, y in ((58, 30), (104, 12), (42, 36)):
            draw.ellipse((x, y, x + 6, y + 4), fill=rgba((160, 140, 112)))

    # ---- A little NCR flag on a pole at the back, streaming out behind as the wagon rolls
    draw.line([(31, 40), (31, 1)], fill=rgba((96, 70, 48)))
    draw.point((31, 0), fill=rgba((200, 180, 120)))                                # a brass knob
    for x in range(18, 31):
        t = (30 - x) / 12                                                          # 0 at the pole
        wave = round(math.sin(t * math.pi * 1.5 + swing * math.pi / 2) * 1.3 * t)
        top, bottom = 1 + wave, 8 + wave
        for y in range(top, bottom + 1):
            color = (234, 226, 204) if y < bottom - 1 else NCR_RED                  # cream, a red stripe
            if 23 <= x <= 27 and top + 2 <= y <= top + 4 and (x + y) % 2 == 0:
                color = NCR_BROWN                                                    # the bear
            if y == top:
                color = (248, 244, 228)
            if livery == 'rival':
                color = RIVAL_TEAL_LIT if y == top else RIVAL_GOLD if top + 3 <= y <= top + 4 else RIVAL_TEAL
            if t > 0.4 and (x + swing) % 4 == 0:
                color = darker(color, 0.85)                                          # folds in the cloth
            cell.putpixel((x, y), rgba(color))
    if livery != 'rival':
        cell.putpixel((28, 2), rgba(NCR_RED))                                        # the star

    # ---- The spare wheel, strapped to the side at the back
    draw_wheel(draw, 46, 32, 9, 0.3)
    draw.line([(40, 25), (52, 39)], fill=rgba((96, 64, 42)), width=2)

    # ---- The front: the dark opening with cargo inside, the driver's bench and a rifle
    draw.rectangle((117, 30, 123, 38), fill=rgba((82, 64, 48)))                  # crates glimpsed inside
    draw.line([(117, 30), (123, 30)], fill=rgba((110, 88, 64)))
    draw.rectangle((119, 24, 124, 29), fill=rgba((70, 76, 64)))
    draw.rectangle((118, 38, 134, 40), fill=rgba(wood))
    draw.line([(118, 38), (134, 38)], fill=rgba(wood_lit))
    draw.rectangle((130, 40, 132, 50), fill=rgba(wood_dark))
    draw.rectangle((126, 50, 138, 51), fill=rgba(wood_dark))                     # footboard
    # A hunting rifle leaning by the seat
    draw.line([(135, 22), (131, 40)], fill=rgba((60, 58, 60)), width=1)
    draw.line([(131, 34), (130, 41)], fill=rgba((110, 72, 44)), width=2)        # the stock
    draw.point((135, 21), fill=rgba((120, 118, 118)))

    # ---- The bed: salvaged planks of different woods, iron brackets, and a truck tailgate
    for i, (y0, y1) in enumerate(((42, 46), (47, 51), (52, 57))):
        tone = (wood, (118, 84, 58), (134, 94, 58))[i]
        draw.rectangle((31, y0, 130, y1), fill=rgba(tone))
        draw.line([(31, y0), (130, y0)], fill=rgba(mix(tone, (255, 230, 190), 0.2)))
        draw.line([(31, y1), (130, y1)], fill=rgba(darker(tone, 0.7)))
        for kx in (66 + i * 9, 92 - i * 7):                                        # knots
            draw.point((kx, y0 + 2), fill=rgba(darker(tone, 0.65)))
    if wear >= 2:
        # A plank broken out, the dark inside showing
        draw.rectangle((64, 48, 78, 51), fill=rgba((40, 32, 30)))
        draw.line([(78, 48), (80, 51)], fill=rgba(wood_lit))
    # The tailgate off an old truck, bolted over the back of the bed: faded red, rusting,
    # with its license plate still on
    draw.rectangle((32, 43, 58, 56), fill=rgba((150, 64, 52)))
    draw.line([(32, 43), (58, 43)], fill=rgba((188, 104, 84)))
    draw.line([(32, 49), (58, 49)], fill=rgba((116, 48, 42)))
    for x, y in ((36, 54), (55, 46), (49, 55), (39, 45)) + (((44, 52), (57, 53), (34, 47)) if wear else ()):
        draw.point((x, y), fill=rgba((122, 76, 44)))
        draw.point((x + 1, y), fill=rgba((150, 96, 52)))
    draw.rectangle((41, 50, 50, 54), fill=rgba((32, 32, 36)))                    # the plate
    for x in (42, 44, 46, 48):
        draw.point((x, 52), fill=rgba((230, 196, 70)))
    if livery == 'rival':
        # No scavenged tailgate here: a painted board with a gold line
        draw.rectangle((32, 43, 58, 56), fill=rgba(RIVAL_TEAL))
        draw.line([(32, 43), (58, 43)], fill=rgba(RIVAL_TEAL_LIT))
        draw.line([(32, 56), (58, 56)], fill=rgba(RIVAL_TEAL_DARK))
        draw.line([(34, 49), (56, 49)], fill=rgba(RIVAL_GOLD))
    for x in (32, 58):
        draw.point((x, 44), fill=rgba(iron_lit))
        draw.point((x, 55), fill=rgba(iron_lit))
    # Iron brackets with rivets
    for x in (60, 82, 102, 124):
        draw.rectangle((x, 42, x + 2, 57), fill=rgba(iron))
        draw.point((x + 1, 44), fill=rgba(iron_lit))
        draw.point((x + 1, 50), fill=rgba(iron_lit))
        draw.point((x + 1, 55), fill=rgba(iron_lit))

    # The canvas hem, rolled over the top of the bed rail
    draw.line([(38, 42), (126, 42)], fill=rgba(canvas_mid))
    draw.line([(38, 43), (126, 43)], fill=rgba(canvas_deep))
    for x in range(40, 126, 4):
        draw.point((x, 42), fill=rgba(canvas_lit))

    # The brake: a lever by the seat side of the back wheel, and the shoe against its rim
    draw.line([(70, 38), (67, 58)], fill=rgba((96, 66, 44)), width=2)
    draw.line([(71, 38), (68, 57)], fill=rgba(wood_lit))
    draw.rectangle((69, 36, 72, 38), fill=rgba((70, 64, 62)))                    # the handle
    draw.rectangle((65, 57, 68, 63), fill=rgba((58, 50, 46)))                    # the shoe

    # A water bucket hanging under the back, swinging
    bx = 29 + sway
    draw.line([(29, 55), (bx, 61)], fill=rgba((70, 66, 64)))
    draw.polygon([(bx - 4, 61), (bx + 4, 61), (bx + 3, 68), (bx - 3, 68)], fill=rgba((116, 84, 56)))
    draw.line([(bx - 4, 61), (bx + 4, 61)], fill=rgba((150, 112, 76)))
    draw.line([(bx - 3, 64), (bx + 3, 64)], fill=rgba((66, 62, 60)))               # an iron hoop
    draw.line([(bx + 3, 62), (bx + 2, 67)], fill=rgba((84, 60, 40)))

    # Ropes tying the canvas down to the bed rail
    for x in seams[:-1]:
        draw.line([(x + 6, 43), (x + 3, 45), (x + 10, 45), (x + 7, 43)], fill=rgba((170, 138, 96)))
    if wear >= 1:
        draw.line([(96, 43), (99, 47), (98, 50)], fill=rgba((170, 138, 96)))       # one hanging loose

    # ---- Gear hanging off the side: a frying pan and a pot swinging from hooks, a shovel,
    # canteens, and a string of bottlecaps
    for hx, kind in ((66, 'pan'), (75, 'pot')):
        bx, by = hx + sway, 47
        if kind == 'pan':
            # A black iron skillet hanging by its handle
            draw.line([(hx, 43), (bx, by + 2)], fill=rgba((40, 38, 40)), width=1)
            draw.ellipse((bx - 3, by + 2, bx + 3, by + 8), fill=rgba((40, 38, 42)))
            draw.arc((bx - 3, by + 2, bx + 3, by + 8), 190, 260, fill=rgba((120, 118, 118)))
            draw.point((bx, by + 5), fill=rgba((62, 60, 64)))
        else:
            # An iron cooking pot on a bail handle: rounded belly, a rim, a lid knob
            draw.arc((bx - 4, by - 2, bx + 4, by + 4), 180, 360, fill=rgba((70, 68, 66)))
            draw.line([(hx, 43), (bx, by - 2)], fill=rgba((70, 68, 66)))
            draw.chord((bx - 4, by - 1, bx + 4, by + 8), 0, 180, fill=rgba((58, 58, 62)))
            draw.rectangle((bx - 4, by + 1, bx + 4, by + 3), fill=rgba((58, 58, 62)))
            draw.line([(bx - 4, by + 1), (bx + 4, by + 1)], fill=rgba((128, 128, 128)))    # the rim
            draw.point((bx, by), fill=rgba((150, 150, 148)))                               # lid knob
            draw.point((bx - 3, by + 3), fill=rgba((96, 96, 100)))
    draw.line([(85, 47), (97, 45)], fill=rgba((126, 92, 60)))                      # the shovel's handle
    draw.polygon([(97, 43), (102, 44), (102, 47), (97, 48)], fill=rgba((120, 118, 116)))
    draw.line([(97, 43), (102, 44)], fill=rgba((180, 178, 172)))
    for cx_, color in ((110, (86, 104, 80)), (116, (120, 110, 90))):             # canteens
        draw.line([(cx_, 43), (cx_ + sway, 45)], fill=rgba((80, 60, 40)))
        draw.ellipse((cx_ - 2 + sway, 45, cx_ + 2 + sway, 50), fill=rgba(color))
        draw.point((cx_ - 1 + sway, 46), fill=rgba(mix(color, (255, 255, 255), 0.4)))
    for i, x in enumerate(range(88, 106, 3)):                                      # bottlecaps on a string
        y = 41 + (1 if 90 < x < 102 else 0)
        draw.point((x, y), fill=rgba(((200, 60, 50), (210, 190, 90), (150, 160, 170))[i % 3]))
    draw.line([(88, 40), (97, 42), (106, 40)], fill=rgba((110, 100, 90)))

    # A water barrel strapped to the back, and a crate
    # The water barrel: bulging staves, lit on the left, two iron hoops, and a brass tap
    for y in range(36, 55):
        bulge = round(math.sin((y - 36) / 18 * math.pi) * 1.5)
        x0, x1 = 23 - bulge, 33 + bulge
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(x1 - x0, 1)
            color = (150, 108, 70) if t < 0.2 else (118, 84, 56) if t < 0.65 else (88, 62, 42)
            if (x - x0) % 3 == 2 and 0.2 <= t < 0.9:
                color = darker(color, 0.85)                                    # the joints between staves
            cell.putpixel((x, y), rgba(color))
    for y in (39, 51):
        bulge = round(math.sin((y - 36) / 18 * math.pi) * 1.5)
        draw.line([(23 - bulge, y), (33 + bulge, y)], fill=rgba((66, 62, 60)))
        draw.point((24 - bulge, y), fill=rgba((150, 146, 140)))
    draw.rectangle((21, 47, 22, 48), fill=rgba((196, 160, 80)))                # the tap
    draw.point((21, 49), fill=rgba((150, 118, 60)))
    draw.rectangle((112, 30, 118, 36), fill=rgba((150, 118, 80)))

    # The lantern hanging at the front, swinging
    lx = 126 + sway
    draw.line([(126, 12), (lx, 16)], fill=rgba((60, 56, 54)))
    draw.rectangle((lx - 2, 16, lx + 2, 21), fill=rgba((70, 64, 58)))
    draw.rectangle((lx - 1, 17, lx + 1, 20), fill=rgba((244, 196, 100)))
    draw.point((lx, 18), fill=rgba((255, 242, 190)))

    # The wheels: the back one an odd replacement, darker, with one new pale spoke
    draw_wheel(draw, 52, 63, 15, turn)
    a = turn + math.pi / 6 * 2
    if livery != 'rival':
        draw.line([(52, 63), (52 + math.cos(a) * 12, 63 + math.sin(a) * 12)], fill=rgba((176, 136, 92)))
    draw_wheel(draw, 108, 65, 13, turn * 15 / 13)

    outline(cell, (0, 0, WAGON_W, WAGON_H))
    image.alpha_composite(cell, (0, oy))


def make_wagon_glow():
    """The light of a lantern inside the wagon showing through its canvas at night: warm,
    brightest low in the middle, fading toward the edges of the bonnet."""
    glow = Image.new('RGBA', (WAGON_W, WAGON_H), (0, 0, 0, 0))
    px = glow.load()
    seams = [36, 56, 76, 96, 117]
    for x in range(30, 128):
        for y in range(4, 44):
            # Inside the bonnet, roughly: between the back end and the front opening
            if x < 33 and (y < 10 or y > 40):
                continue
            dx, dy = (x - 80) / 48, (y - 30) / 22
            d = dx * dx + dy * dy
            if d > 1:
                continue
            strength = (1 - d) ** 1.5
            if any(abs(x - h) <= 0 for h in seams):
                strength *= 0.45                      # the hoops cast faint lines
            px[x, y] = (255, int(170 + 40 * strength), int(90 + 50 * strength), int(255 * strength))
    # Paint and patches block the light: the bear and star stand out dark against it, and
    # so do the patches of heavier cloth and the spare wheel strapped to the side
    paint = Image.new('RGBA', (WAGON_W, WAGON_H), (0, 0, 0, 0))
    draw_ncr_bear(paint, 50, 7, random.Random(1), 0)
    ppx = paint.load()
    for y in range(WAGON_H):
        for x in range(WAGON_W):
            blocked = ppx[x, y][3] > 0
            blocked |= (x - 46) ** 2 + (y - 32) ** 2 <= 100                            # the spare wheel
            blocked |= any(x0 <= x <= x0 + w and y0 <= y <= y0 + h
                           for x0, y0, w, h in ((108, 24, 7, 8), (40, 10, 8, 7), (107, 9, 6, 6)))
            blocked |= x > 115                                                        # the open front
            if blocked and px[x, y][3]:
                px[x, y] = px[x, y][:3] + (int(px[x, y][3] * 0.12),)
    glow.save(os.path.join(IMG_OUT, 'wagon_glow.png'))


def make_wagon():
    """Frames: for each wear (clean, worn, battered), for each swing of the lantern and
    pots, the 4 wheel positions; then the 3 wears parked at camp, unhitched."""
    count = WAGON_WEARS * WAGON_SWINGS * WAGON_FRAMES
    image = Image.new('RGBA', (WAGON_W, WAGON_H * (count + WAGON_WEARS)), (0, 0, 0, 0))
    for wear in range(WAGON_WEARS):
        for swing in range(WAGON_SWINGS):
            for wheel in range(WAGON_FRAMES):
                frame = (wear * WAGON_SWINGS + swing) * WAGON_FRAMES + wheel
                draw_wagon(image, frame * WAGON_H, wheel, wear, swing)
    # Then one more for each wear, parked at camp with the tongue down
    for wear in range(WAGON_WEARS):
        draw_wagon(image, (count + wear) * WAGON_H, 0, wear, 0, unhitched=True)
    make_wagon_glow()
    image.save(os.path.join(IMG_OUT, 'wagon_hd.png'))


def make_rival_wagon():
    """Another outfit's wagon, for event pictures: the 4 wheel positions, then parked."""
    image = Image.new('RGBA', (WAGON_W, WAGON_H * (WAGON_FRAMES + 1)), (0, 0, 0, 0))
    for wheel in range(WAGON_FRAMES):
        draw_wagon(image, wheel * WAGON_H, wheel, livery='rival')
    draw_wagon(image, WAGON_FRAMES * WAGON_H, 0, unhitched=True, livery='rival')
    image.save(os.path.join(IMG_OUT, 'wagon_rival_hd.png'))


# ---- Brahmin -----------------------------------------------------------------------

BRAHMIN_W, BRAHMIN_H = 80, 64
BRAHMIN_FRAMES = 8        # 0-3 walking, 4 grazing, 5 standing, 6 lying down to rest,
                          # 7 standing but flicking its tail, one head dipped
REST_DROP = 10            # how far a resting brahmin sinks


# Hides a brahmin can have, after the user's references: Mojave red, a darker brown, and a
# pale pinkish one. brahmin_hd.png has every pose for each, in this order.
BRAHMIN_HIDES = (
    ((214, 122, 88), (180, 82, 58), (136, 52, 42), (94, 34, 34)),       # red
    ((176, 116, 80), (138, 84, 56), (102, 60, 42), (70, 40, 32)),       # brown
    ((236, 170, 150), (206, 130, 116), (160, 94, 86), (116, 64, 62)),   # pink
)
BRAHMIN_HIDE = BRAHMIN_HIDES[0]


def mottle(cell, mask, strength=1.0, seed=0):
    """Blotchy, wrinkled mutant hide: darker patches, paler lumps, the odd fold."""
    px, m = cell.load(), mask.load()
    w, h = cell.size
    for y in range(h):
        for x in range(w):
            if not m[x, y] or px[x, y][3] == 0:
                continue
            # Each seed shifts the pattern, so every hide has its own blotches
            n = math.sin(x * 0.71 + y * 0.33 + seed * 2.7) + math.sin(x * 0.23 - y * 0.87 + 1.3 + seed * 1.9) + math.sin((x + y) * 0.41 + 2.1 + seed * 4.3)
            color = px[x, y][:3]
            if n > 1.7:
                color = mix(color, (110, 40, 52), 0.35 * strength)       # a purplish bruise
            elif n < -2.0:
                color = mix(color, (232, 150, 112), 0.35 * strength)     # a pale lump
            elif abs(n - 0.4) < 0.05:
                color = darker(color, 0.85)                              # a wrinkle
            px[x, y] = rgba(color)


def draw_brahmin(image, oy, pose, step=0, hide=0):
    size_w, size_h = BRAHMIN_W, BRAHMIN_H
    HIDE = BRAHMIN_HIDES[hide]
    FAR = tuple(darker(c, 0.74) for c in HIDE)
    cell = Image.new('RGBA', (size_w, size_h), (0, 0, 0, 0))
    hoof = (50, 42, 44)
    horn, horn_shade = (104, 104, 108), (62, 62, 68)
    ground = 62

    def layer(draw_shape, palette, texture=True, inner=False):
        mask = Image.new('L', (size_w, size_h), 0)
        draw_shape(ImageDraw.Draw(mask))
        behind = cell.copy().load()
        cell.alpha_composite(shade_part(mask, palette, scales=False))
        if texture:
            mottle(cell, mask, seed=hide)
        if inner:
            # A dark edge where this part overlaps what's behind it
            m, px = mask.load(), cell.load()
            for y in range(1, size_h - 1):
                for x in range(1, size_w - 1):
                    if m[x, y] and behind[x, y][3] and any(not m[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        px[x, y] = rgba(palette[3])
        return mask

    walking = pose == 'walk'
    stride = (0, 3, 0, -3)[step] if walking else 0
    bob = (0, -1, 0, 1)[step] if walking else 0
    swish = (0, 1, 0, -1)[step] if walking else 0
    idle = pose == 'idle'
    if idle:
        swish = -3                     # the tail flicked out behind
    # At full stride the body dips a pixel; as the legs pass under it, it rises
    dy = 1 if walking and step % 2 else 0

    def leg_points(x, phase, hind):
        """Joints for one leg: shoulder or hip, knee or hock, fetlock, hoof. Diagonal pairs
        swing together; a leg passing under the body is lifted, its joint bent."""
        offset = stride * phase
        lifted = walking and ((step == 0 and phase == 1) or (step == 2 and phase == -1))
        up = 3 if lifted else 0
        if hind:
            # A heavy thigh, then the hock bending backward
            return [(x + 2, 32 + dy), (x - 3 + offset * 0.4 - (1 if lifted else 0), 46 - up // 2),
                    (x - 1 + offset + (2 if lifted else 0), ground - 5 - up), (x + offset + (2 if lifted else 0), ground - 2 - up)], up
        # A muscled forearm, a knee that bends forward when lifted, a slim cannon bone
        return [(x, 34 + dy), (x + offset * 0.4 + (2 if lifted else 0), 47 - up // 2),
                (x + offset - (1 if lifted else 0), ground - 5 - up), (x + offset, ground - 2 - up)], up

    def leg(d, x, phase, hind):
        pts, up = leg_points(x, phase, hind)
        limb(d, pts, (6.5, 3.2, 2.4, 2.6) if hind else (5, 3, 2.3, 2.6))

    def hooves(legs, color):
        draw = ImageDraw.Draw(cell)
        for x, phase, hind in legs:
            pts, up = leg_points(x, phase, hind)
            hx, hy = pts[-1]
            hx, hy = int(round(hx)), int(round(hy))
            # A cloven hoof: dark, a lighter band at the top, split down the front
            draw.polygon([(hx - 3, hy - 1), (hx + 3, hy - 1), (hx + 4, hy + 2), (hx - 3, hy + 2)], fill=rgba(color))
            draw.line([(hx - 3, hy - 1), (hx + 3, hy - 1)], fill=rgba(mix(color, (180, 150, 130), 0.4)))
            draw.line([(hx + 1, hy), (hx + 1, hy + 2)], fill=rgba((20, 16, 18)))

    FAR_LEGS = [(27, 1, True), (58, -1, False)]
    NEAR_LEGS = [(20, -1, True), (52, 1, False)]

    resting = pose == 'rest'
    # The far legs, in shadow
    if not resting:
        layer(lambda d: [leg(d, x, ph, hind) for x, ph, hind in FAR_LEGS], FAR)
        hooves(FAR_LEGS, darker(hoof, 0.8))

    # The tail, hanging from the rump with a dark tuft
    tail = [(10, 24 + dy), (6 + swish, 34 + dy), (6 + swish, 44 + dy)]
    layer(lambda d: limb(d, tail, (2, 1.5, 1.2)), HIDE, texture=False)
    draw = ImageDraw.Draw(cell)
    draw.ellipse((3 + swish, 42 + dy, 9 + swish, 50 + dy), fill=rgba((52, 30, 30)))

    # The body: a deep, heavy barrel, higher at the shoulders
    def body(d):
        d.ellipse((6, 20 + dy, 62, 50 + dy), fill=255)
        d.ellipse((38, 16 + dy, 66, 46 + dy), fill=255)
    layer(body, HIDE)

    if not resting:
        # The udder, pink and veined, and the near legs
        draw = ImageDraw.Draw(cell)
        draw.ellipse((29, 43 + dy, 40, 51 + dy), fill=rgba((170, 96, 104)))
        draw.ellipse((30, 43 + dy, 37, 47 + dy), fill=rgba((192, 118, 122)))
        draw.line([(32, 46 + dy), (35, 48 + dy), (38, 46 + dy)], fill=rgba((128, 64, 90)))
        for x in (32, 35, 38):
            draw.line([(x, 51 + dy), (x, 52 + dy)], fill=rgba((170, 96, 104)))
        layer(lambda d: [leg(d, x, ph, hind) for x, ph, hind in NEAR_LEGS], HIDE, inner=True)
        hooves(NEAR_LEGS, hoof)

    # The necks, thick and wrinkled, reaching forward to the two heads
    graze = pose == 'graze'
    far_head = (65, 11 + bob + dy - (1 if idle else 0)) if not graze else (72, 44)
    near_head = ((63, 35) if resting else (62, 30 - bob + dy + (2 if idle else 0))) if not graze else (62, 49)
    layer(lambda d: limb(d, [(54, 26 + dy), (far_head[0] - 4, far_head[1] + 4)], (9, 6)), FAR)
    layer(lambda d: limb(d, [(52, 30 + dy), (near_head[0] - 3, near_head[1])], (10, 6.5)), HIDE)
    draw = ImageDraw.Draw(cell)
    for i in range(3):                                   # folds of skin down the neck
        draw.arc((50 + i * 3, 24 + i * 3 + dy, 60 + i * 3, 34 + i * 3 + dy), 80, 170, fill=rgba(HIDE[2]))

    def profile_head(hx, hy, palette, far, k=1.0, sleeping=False):
        """A long cow's face in profile, looking ahead, or tipped down to graze.
        k scales it: the near head is a little bigger, being closer."""
        angle = 1.25 if graze else 0.7 if sleeping else 0.3     # which way the muzzle points
        ca, sa = math.cos(angle), math.sin(angle)

        def turn(dx, dy):
            dx, dy = dx * k, dy * k
            return (hx + dx * ca - dy * sa, hy + dx * sa + dy * ca)

        def face(d):
            r = 5 * k
            d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=255)
            d.polygon([turn(0, -4), turn(11, -3), turn(13, 0), turn(12, 4), turn(0, 5)], fill=255)
        layer(face, palette, inner=not far)
        d = ImageDraw.Draw(cell)
        muzzle = (178, 104, 100) if far else (214, 138, 126)
        if hide == 2:
            muzzle = (150, 80, 86) if far else (188, 100, 106)          # deeper, to show on a pink hide
        d.polygon([turn(9, -3), turn(11, -3), turn(13, 0), turn(12, 4), turn(9, 4)], fill=rgba(muzzle))
        d.point(turn(12, -1), fill=rgba((56, 30, 32)))                            # nostril
        d.line([turn(7, 4), turn(11, 4)], fill=rgba(darker(muzzle, 0.7)))         # mouth
        if sleeping:
            d.line([turn(1, -2), turn(3, -2)], fill=rgba(darker(palette[2], 0.7)))   # an eye closed
        else:
            d.point(turn(2, -2), fill=rgba((24, 30, 38)))                         # eye
        d.point(turn(2, -3), fill=rgba(darker(palette[2], 0.8)))                  # a heavy lid
        d.point(turn(5, 1), fill=rgba((70, 70, 76)))                              # a stud of bone
        # The jaw: a dark curve at the back of the skull, so the head stands off the neck
        d.line([turn(-2, 5), turn(3, 6), turn(7, 5)], fill=rgba(palette[3]))
        d.line([turn(-4, -2), turn(-4, 3), turn(-2, 5)], fill=rgba(palette[3]))
        # An ear sticking out behind the eye, pink inside
        ear = [turn(-3, -3), turn(-10, -4), turn(-10, 0), turn(-3, 0)]
        d.polygon(ear, fill=rgba(palette[2]))
        d.line([turn(-9, -2), turn(-5, -2)], fill=rgba((170, 92, 92) if not far else (120, 64, 64)))
        d.line([ear[1], ear[2]], fill=rgba(palette[3]))
        # A dark horn curving up and forward from the top of the head
        hc = horn_shade if far else horn
        claw(d, turn(1, -4), -1.75 + angle, 5.5 * k, hc, darker(hc, 0.65), width=1.8 * k, curl=1.9)

    # The far head, behind and a little higher
    profile_head(far_head[0], far_head[1], FAR, True)

    # The near head, lower and in front
    profile_head(near_head[0], near_head[1], HIDE, False, k=1.15, sleeping=resting)
    draw = ImageDraw.Draw(cell)

    # A leather collar round the necks, where the harness hooks on
    draw.line([(52, 22 + dy), (56, 38 + dy)], fill=rgba((92, 60, 40)), width=3)
    draw.point((55, 30 + dy), fill=rgba((200, 186, 150)))                                      # the ring

    if resting:
        # Lying down: the whole animal sinks, its legs folded under it
        sunk = Image.new('RGBA', cell.size, (0, 0, 0, 0))
        sunk.alpha_composite(cell.crop((0, 0, size_w, size_h - REST_DROP)), (0, REST_DROP))
        cell = sunk
        tucked = Image.new('RGBA', cell.size, (0, 0, 0, 0))
        mask = Image.new('L', cell.size, 0)
        d = ImageDraw.Draw(mask)
        limb(d, [(50, 52), (57, 57), (66, 59)], (4, 3, 2.5))       # a foreleg folded forward
        limb(d, [(16, 54), (24, 59), (34, 60)], (5, 3, 2.5))       # a hind leg tucked under
        tucked.alpha_composite(shade_part(mask, HIDE, scales=False))
        tucked.alpha_composite(cell)
        cell = tucked
        draw = ImageDraw.Draw(cell)
        for hx, hy in ((66, 59), (34, 60)):
            draw.rectangle((hx - 1, hy - 2, hx + 3, hy + 1), fill=rgba(hoof))
    if graze:
        # Both heads down reach further forward, so nudge the whole animal back a little
        shifted = Image.new('RGBA', cell.size, (0, 0, 0, 0))
        shifted.alpha_composite(cell.crop((2, 0, size_w, size_h)), (0, 0))
        cell = shifted
    outline(cell, (0, 0, size_w, size_h))
    image.alpha_composite(cell, (0, oy))


BRAHMIN_LOADS = ('barrels', 'crates', 'hay', 'sacks', 'mixed')
ROPE = (164, 130, 88)


def draw_pack(cell, load, sway=0):
    """What a brahmin carries: a saddle pad, a blanket, and a load lashed on top."""
    draw = ImageDraw.Draw(cell)
    # Blankets in colors that stand off the brahmin's red hide
    blanket_colors = {'barrels': (98, 112, 70), 'crates': (74, 112, 108), 'hay': (84, 84, 94),
                      'sacks': (116, 108, 72), 'mixed': (82, 100, 138)}
    blanket = blanket_colors[load]
    lit, dark = mix(blanket, (255, 255, 230), 0.22), darker(blanket, 0.74)

    draw.rounded_rectangle((15, 20, 51, 31), 4, fill=rgba((164, 160, 150)))          # the fleece pad
    for x in range(16, 51, 2):
        draw.point((x, 29 + (x % 3 == 0)), fill=rgba((206, 202, 190)))
        draw.point((x + 1, 30), fill=rgba((120, 116, 110)))
    shape = [(18, 14), (48, 14), (51, 18), (50, 27), (46, 29), (40, 27), (33, 29), (26, 27), (20, 29), (16, 27), (15, 18)]
    draw.polygon(shape, fill=rgba(blanket))
    draw.line([(18, 14), (48, 14)], fill=rgba(lit))
    draw.line([(16, 17), (16, 26)], fill=rgba(lit))
    for x0, x1 in ((24, 26), (33, 33), (42, 40)):                                          # folds
        draw.line([(x0, 18), (x1, 27)], fill=rgba(dark))
        draw.line([(x0 + 1, 18), (x1 + 1, 26)], fill=rgba(lit))
    if load == 'mixed':                                                                    # a woven stripe
        draw.line([(16, 22), (50, 22)], fill=rgba((214, 180, 90)))
    draw.line([(20, 30), (20, 40)], fill=rgba((96, 64, 42)), width=2)                      # belly straps
    draw.line([(46, 30), (46, 40)], fill=rgba((96, 64, 42)), width=2)

    def barrel(bx, by=7, r=7):
        colors = ((232, 212, 128), (204, 174, 76), (172, 140, 56), (136, 106, 42), (98, 76, 32))
        draw.rectangle((bx - 1, by - 6, bx + 8, by + 7), fill=rgba(colors[3]))            # the side
        draw.line([(bx + 3, by - 6), (bx + 3, by + 7)], fill=rgba(colors[4]))              # a hoop
        draw.ellipse((bx - r, by - r + 1, bx + r, by + r + 1), fill=rgba(colors[2]))       # the round end
        draw.ellipse((bx - r + 1, by - r + 2, bx + r - 2, by + r - 1), fill=rgba(colors[1]))
        draw.arc((bx - r + 1, by - r + 2, bx + r - 2, by + r - 1), 150, 260, fill=rgba(colors[0]))
        draw.arc((bx - r, by - r + 1, bx + r, by + r + 1), 330, 80, fill=rgba(colors[4]))
        draw.ellipse((bx - 2, by - 1, bx + 1, by + 2), fill=rgba(colors[3]))               # the bung
        draw.point((bx - 1, by), fill=rgba(colors[0]))

    def crate(x0, y0, x1, y1, wood=(158, 114, 68)):
        lit_, dark_ = mix(wood, (255, 240, 200), 0.25), darker(wood, 0.68)
        draw.rectangle((x0, y0, x1, y1), fill=rgba(wood))
        for y in range(y0 + 3, y1, 3):                                                     # planks
            draw.line([(x0 + 1, y), (x1 - 1, y)], fill=rgba(dark_))
        draw.rectangle((x0, y0, x0 + 1, y1), fill=rgba(dark_))                             # corner posts
        draw.rectangle((x1 - 1, y0, x1, y1), fill=rgba(dark_))
        draw.line([(x0 + 2, y0), (x1 - 2, y0)], fill=rgba(lit_))
        draw.line([(x0 + 2, y1 - 1), (x1 - 2, y0 + 1)], fill=rgba(darker(wood, 0.8)))     # a brace
        for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            draw.point((x, y), fill=rgba((196, 196, 190)))                                 # nails

    if load == 'barrels':
        for bx in (25, 41):
            barrel(bx)
        draw.line([(17, 14), (27, 1), (37, 1), (49, 14)], fill=rgba(ROPE))
        draw.line([(18, 14), (18, 8)], fill=rgba(ROPE))
    elif load == 'crates':
        crate(16, 2, 32, 15)
        crate(31, 5, 49, 15, (140, 104, 66))
        draw.line([(16, 15), (22, 2), (40, 5), (49, 15)], fill=rgba(ROPE))
        draw.point((24, 8), fill=rgba((200, 60, 50)))                                      # a red painted mark
        draw.point((25, 8), fill=rgba((200, 60, 50)))
    elif load == 'hay':
        straw, straw_lit, straw_dark, gap = (214, 184, 92), (240, 214, 130), (170, 138, 60), (120, 92, 44)

        def bale(x0, y0, x1, y1):
            draw.rounded_rectangle((x0, y0, x1, y1), 2, fill=rgba(gap))           # a dark edge all round
            draw.rounded_rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), 1, fill=rgba(straw))
            draw.line([(x0 + 2, y0 + 1), (x1 - 2, y0 + 1)], fill=rgba(straw_lit))  # light on top
            draw.line([(x0 + 2, y1 - 1), (x1 - 2, y1 - 1)], fill=rgba(straw_dark))
            for i, x in enumerate(range(x0 + 2, x1 - 1, 2)):                       # stalks
                draw.line([(x, y0 + 3 + i % 2), (x + 1, y1 - 2)], fill=rgba(straw_dark if i % 3 else straw_lit))
            for tx in (x0 + 4, x1 - 4):                                            # twine
                draw.line([(tx, y0 + 1), (tx, y1 - 1)], fill=rgba((126, 84, 50)))

        bale(16, 5, 32, 15)
        bale(32, 6, 49, 15)
        bale(22, -1, 40, 6)
        for x in (18, 27, 45):                                                     # stray wisps
            draw.point((x, 4 + x % 3), fill=rgba(straw_lit))
    elif load == 'sacks':
        sack, sack_lit, sack_dark = (186, 170, 126), (214, 200, 156), (140, 124, 88)
        for x0, x1, y0 in ((17, 31, 5), (29, 43, 4), (40, 50, 7)):
            draw.ellipse((x0, y0, x1, 16), fill=rgba(sack))
            draw.arc((x0, y0, x1, 16), 190, 280, fill=rgba(sack_lit))
            draw.arc((x0, y0, x1, 16), 10, 100, fill=rgba(sack_dark))
            cx_ = (x0 + x1) // 2
            draw.line([(cx_ - 1, y0), (cx_ + 1, y0 - 2)], fill=rgba(sack_dark))            # the tied neck
        draw.line([(16, 12), (50, 12)], fill=rgba(ROPE))
        # A pole lashed on, with a lantern hanging off the end
        draw.line([(40, 15), (16, 1)], fill=rgba((110, 78, 48)), width=2)
        lx = 15 + sway
        draw.line([(15, 1), (lx, 4)], fill=rgba((60, 58, 56)))
        draw.rectangle((lx - 2, 4, lx + 2, 10), fill=rgba((70, 66, 62)))
        draw.rectangle((lx - 1, 5, lx + 1, 9), fill=rgba((255, 214, 110)))
        draw.point((lx, 6), fill=rgba((255, 248, 210)))
    elif load == 'mixed':
        crate(17, 5, 29, 15, (150, 110, 70))
        barrel(40, 8, 6)
        # A rolled-up bedroll across the top, tied at both ends
        draw.rounded_rectangle((20, 0, 44, 5), 2, fill=rgba((150, 64, 50)))
        draw.line([(21, 1), (43, 1)], fill=rgba((186, 96, 76)))
        draw.ellipse((42, 0, 47, 5), fill=rgba((120, 50, 40)))
        draw.arc((43, 1, 46, 4), 0, 300, fill=rgba((186, 96, 76)))
        for x in (25, 38):
            draw.line([(x, 0), (x, 5)], fill=rgba(ROPE))
        # A tin cup and a canteen hanging off the side
        draw.line([(49, 14), (49 + sway, 16)], fill=rgba((80, 60, 40)))
        draw.ellipse((47 + sway, 16, 51 + sway, 21), fill=rgba((90, 110, 90)))
        draw.point((48 + sway, 17), fill=rgba((150, 170, 140)))


def make_brahmin_loads():
    """Every load in every brahmin pose: 8 frames per load, in BRAHMIN_LOADS order."""
    image = Image.new('RGBA', (BRAHMIN_W, BRAHMIN_H * BRAHMIN_FRAMES * len(BRAHMIN_LOADS)), (0, 0, 0, 0))
    for n, load in enumerate(BRAHMIN_LOADS):
        for frame in range(BRAHMIN_FRAMES):
            cell = Image.new('RGBA', (BRAHMIN_W, BRAHMIN_H), (0, 0, 0, 0))
            draw_pack(cell, load, (0, 1, 0, -1)[frame] if frame < 4 else 0)
            if frame == 4:
                # Grazing, the brahmin is drawn 2 pixels further back
                shifted = Image.new('RGBA', cell.size, (0, 0, 0, 0))
                shifted.alpha_composite(cell.crop((2, 0, BRAHMIN_W, BRAHMIN_H)), (0, 0))
                cell = shifted
            if frame in (1, 3):
                # Walking at full stride, the body (and its load) dips a pixel
                shifted = Image.new('RGBA', cell.size, (0, 0, 0, 0))
                shifted.alpha_composite(cell.crop((0, 0, BRAHMIN_W, BRAHMIN_H - 1)), (0, 1))
                cell = shifted
            if frame == 6:
                # Resting, it lies down
                shifted = Image.new('RGBA', cell.size, (0, 0, 0, 0))
                shifted.alpha_composite(cell.crop((0, 0, BRAHMIN_W, BRAHMIN_H - REST_DROP)), (0, REST_DROP))
                cell = shifted
            outline(cell, (0, 0, BRAHMIN_W, BRAHMIN_H))
            image.alpha_composite(cell, (0, (n * BRAHMIN_FRAMES + frame) * BRAHMIN_H))
    image.save(os.path.join(IMG_OUT, 'brahmin_loads_hd.png'))


def make_brahmin():
    image = Image.new('RGBA', (BRAHMIN_W, BRAHMIN_H * BRAHMIN_FRAMES * len(BRAHMIN_HIDES)), (0, 0, 0, 0))

    for hide in range(len(BRAHMIN_HIDES)):
        base = hide * BRAHMIN_FRAMES
        for step in range(4):
            draw_brahmin(image, (base + step) * BRAHMIN_H, 'walk', step, hide)
        draw_brahmin(image, (base + 4) * BRAHMIN_H, 'graze', 0, hide)
        draw_brahmin(image, (base + 5) * BRAHMIN_H, 'stand', 0, hide)
        draw_brahmin(image, (base + 6) * BRAHMIN_H, 'rest', 0, hide)
        draw_brahmin(image, (base + 7) * BRAHMIN_H, 'idle', 0, hide)

    image.save(os.path.join(IMG_OUT, 'brahmin_hd.png'))


# ---- Attackers ----------------------------------------------------------------------------

ENEMY_W, ENEMY_H = 48, 64
ENEMY_FRAMES = 5          # run, run, aim, fire, down (fallen)

# In the order data/fights.js numbers them (art: 0-6)
ENEMIES = [
    # Raider: leather, a red mohawk, a pistol
    dict(skin=(222, 172, 130), hair=(196, 56, 44), head='mohawk', hat=None, top=(120, 84, 56),
         pants=(80, 62, 52), boots=(56, 42, 34), coat=None, pack=None, carry='swing', weapon='pistol',
         gear=('pauldron', 'bandolier')),
    # Viper: green hood and wraps, a rifle
    dict(skin=(160, 108, 76), hair=(96, 124, 68), head='hood', hat=None, top=(112, 136, 72),
         pants=(90, 76, 60), boots=(60, 46, 36), coat=None, pack=None, carry='swing', weapon='rifle',
         gear=('wraps',)),
    # Jackal: dusty rags, a red bandana, a pistol
    dict(skin=(214, 164, 120), hair=(90, 64, 48), head='bandana', bandana=(176, 56, 44), hat=None,
         top=(176, 152, 112), pants=(118, 96, 72), boots=(70, 52, 40), coat=None, pack=None, carry='swing', weapon='pistol',
         gear=('goggles', 'bandolier', 'tatters')),
    # Fiend: dark scrap armor, a spiked helmet, a rifle
    dict(skin=(206, 156, 116), hair=(190, 50, 40), head='spikes', hat=None, top=(76, 60, 52),
         pants=(64, 52, 46), boots=(46, 36, 32), coat=None, pack=None, carry='swing', weapon='rifle',
         gear=('plates',)),
    # Powder Ganger: prison denim, a yellow cap, dynamite
    dict(skin=(170, 116, 80), hair=(40, 30, 28), head='cap', hat=(214, 180, 70), top=(76, 100, 140),
         pants=(64, 84, 120), boots=(56, 44, 38), coat=None, pack=None, carry='swing', weapon='dynamite',
         gear=('number',)),
    None,                                       # super mutant: drawn by draw_mutant
    # Feral ghoul: peeling skin, rags, reaching with bare hands
    dict(skin=(172, 150, 104), hair=(96, 78, 60), head='ghoul', hat=None, top=(88, 80, 70),
         pants=(72, 66, 58), boots=(62, 54, 46), coat=None, pack=None, carry='swing', weapon=None,
         gear=('tatters',)),
    # Great Khan: black leather and denim, long black hair, a pistol
    dict(skin=(196, 140, 100), hair=(30, 26, 26), head='ponytail', hat=None, top=(58, 52, 54),
         pants=(72, 88, 118), boots=(46, 36, 32), coat=None, pack=None, vest=(40, 36, 38), carry='swing',
         weapon='pistol', gear=('bandolier',)),
    # Legionary: red cloth over leather, a red bandana, a rifle
    dict(skin=(214, 164, 120), hair=(70, 52, 40), head='bandana', bandana=(160, 42, 36), hat=None, top=(120, 88, 60),
         pants=(96, 70, 50), boots=(70, 52, 40), coat=None, pack=None, carry='swing', weapon='rifle',
         gear=('redcloth', 'pauldron')),
]


MUTANT_SKIN = ((178, 196, 116), (140, 162, 88), (104, 124, 66), (72, 88, 48))
MUTANT_LEATHER = ((150, 112, 78), (116, 84, 58), (86, 62, 44), (60, 42, 32))
MUTANT_METAL = ((196, 194, 186), (150, 148, 142), (110, 108, 104), (76, 74, 72))


def draw_mutant(image, ox, oy, pose, phase=0.0):
    """A super mutant: huge, hunched, yellow-green, in crude leather and scrap armor, with a
    big rifle. Fills the whole 48x64 frame. pose: walk, aim, fire, or down (slumped to its
    knees)."""
    cell = Image.new('RGBA', (ENEMY_W, ENEMY_H), (0, 0, 0, 0))
    a = phase * math.pi * 2
    stride = math.sin(a) * 4 if pose == 'walk' else 0
    down = pose == 'down'
    sink = 14 if down else 0                  # kneeling, the body drops
    cx, base = 22, 62

    def part(shape, palette):
        mask = Image.new('L', cell.size, 0)
        shape(ImageDraw.Draw(mask))
        cell.alpha_composite(shade_part(mask, palette, scales=False))

    # Legs: short and massive; kneeling, folded under
    for dx, s_, palette in ((-6, stride, tuple(darker(c, 0.8) for c in MUTANT_SKIN)), (5, -stride, MUTANT_SKIN)):
        hip = (cx + dx, 40 + sink)
        if down:
            pts = [hip, (cx + dx + 8, base - 4), (cx + dx - 4, base - 2)]
        else:
            pts = [hip, (cx + dx + s_ * 0.5, 51), (cx + dx + s_, base - 3)]
        part(lambda d, pts=pts: limb(d, pts, (6, 5, 4)), palette)
        fx, fy = pts[-1]
        draw = ImageDraw.Draw(cell)
        draw.rounded_rectangle((fx - 4, fy - 2, fx + 5, fy + 2), 1, fill=rgba((66, 54, 46)))       # a heavy boot
    # Leather shorts over the hips
    part(lambda d: d.rounded_rectangle((cx - 13, 36 + sink, cx + 12, 46 + sink), 3, fill=255), MUTANT_LEATHER)

    # The far arm, in shadow behind
    far_arm = {'walk': [(cx - 8, 22), (cx - 12, 34), (cx - 10 - stride * 0.5, 44)],
               'aim': [(cx - 8, 22), (cx - 2, 30), (cx + 6, 30)],
               'fire': [(cx - 8, 22), (cx - 2, 30), (cx + 6, 30)],
               'down': [(cx - 8, 24 + sink), (cx - 12, 38 + sink), (cx - 14, base - 3)]}[pose]
    part(lambda d: limb(d, far_arm, (5, 4, 4)), tuple(darker(c, 0.75) for c in MUTANT_SKIN))

    # The body: a vast, hunched chest and shoulders
    def body(d):
        d.ellipse((cx - 17, 14 + sink, cx + 13, 44 + sink), fill=255)
        d.ellipse((cx - 15, 8 + sink, cx + 9, 32 + sink), fill=255)            # the hunch
    part(body, MUTANT_SKIN)
    draw = ImageDraw.Draw(cell)
    # Leather harness straps crossing the chest, and a belt
    draw.line([(cx - 13, 14 + sink), (cx + 10, 38 + sink)], fill=rgba(MUTANT_LEATHER[2]), width=3)
    draw.line([(cx - 12, 13 + sink), (cx + 9, 37 + sink)], fill=rgba(MUTANT_LEATHER[0]))
    draw.rectangle((cx - 15, 35 + sink, cx + 12, 38 + sink), fill=rgba(MUTANT_LEATHER[3]))
    draw.rectangle((cx - 2, 35 + sink, cx + 2, 38 + sink), fill=rgba(MUTANT_METAL[1]))                # buckle
    # Scars and veins on the skin
    for (x0, y0), (x1, y1) in (((cx - 8, 26), (cx - 4, 30)), ((cx + 4, 18), (cx + 7, 22))):
        draw.line([(x0, y0 + sink), (x1, y1 + sink)], fill=rgba(MUTANT_SKIN[3]))

    # A small bald head thrust forward from the shoulders
    hx, hy = cx + 7, 10 + sink + (4 if down else 0)
    part(lambda d: d.ellipse((hx - 6, hy - 6, hx + 6, hy + 6), fill=255), MUTANT_SKIN)
    draw = ImageDraw.Draw(cell)
    draw.line([(hx - 1, hy - 2), (hx + 6, hy - 2)], fill=rgba(MUTANT_SKIN[3]), width=2)               # heavy brow
    if down:
        draw.line([(hx + 1, hy), (hx + 4, hy)], fill=rgba((40, 30, 26)))                               # eyes shut
    else:
        draw.point((hx + 3, hy), fill=rgba((230, 200, 70)))                                           # a yellow eye
        draw.point((hx + 4, hy), fill=rgba((40, 30, 26)))
    draw.line([(hx + 1, hy + 4), (hx + 5, hy + 3)], fill=rgba(MUTANT_SKIN[3]))                         # a grimace
    draw.point((hx + 5, hy + 4), fill=rgba((230, 224, 200)))                                          # a tooth

    # A scrap-metal plate strapped over the near shoulder, riveted
    part(lambda d: d.pieslice((cx - 20, 12 + sink, cx - 2, 30 + sink), 180, 360, fill=255), MUTANT_METAL)
    draw = ImageDraw.Draw(cell)
    for x in (cx - 17, cx - 11, cx - 5):
        draw.point((x, 19 + sink), fill=rgba((230, 228, 220)))
    draw.line([(cx - 19, 21 + sink), (cx - 3, 21 + sink)], fill=rgba((110, 72, 50)))                   # a rust line

    # The rifle and the near arm
    if pose in ('aim', 'fire'):
        gy = 28
        draw.rectangle((cx - 2, gy - 1, cx + 22, gy + 2), fill=rgba((58, 54, 52)))                    # the barrel
        draw.rectangle((cx + 2, gy - 3, cx + 14, gy - 1), fill=rgba((110, 106, 100)))
        draw.rectangle((cx - 6, gy + 1, cx + 1, gy + 5), fill=rgba((104, 72, 48)))                    # the stock
        part(lambda d: limb(d, [(cx - 4, 18), (cx + 2, 28), (cx + 10, 28)], (6, 5, 4)), MUTANT_SKIN)
        if pose == 'fire':
            draw = ImageDraw.Draw(cell)
            mx, my = cx + 23, gy
            draw.polygon([(mx, my - 4), (mx + 6, my), (mx, my + 4), (mx + 2, my)], fill=rgba((255, 226, 140)))
            draw.point((mx + 1, my), fill=rgba((255, 255, 230)))
    elif down:
        draw.rectangle((cx + 4, base - 3, cx + 24, base - 1), fill=rgba((58, 54, 52)))                # the dropped rifle
        part(lambda d: limb(d, [(cx - 2, 24 + sink), (cx + 6, 36 + sink), (cx + 10, base - 4)], (6, 5, 4)), MUTANT_SKIN)
    else:
        # Walking: the rifle held low across the body
        draw.line([(cx - 12, 44), (cx + 18, 30)], fill=rgba((58, 54, 52)), width=3)
        draw.line([(cx + 6, 35), (cx + 18, 30)], fill=rgba((110, 106, 100)))
        part(lambda d: limb(d, [(cx - 4, 18), (cx + 4, 30 + stride * 0.3), (cx + 8, 36)], (6, 5, 4)), MUTANT_SKIN)

    outline(cell, (0, 0, ENEMY_W, ENEMY_H))
    image.alpha_composite(cell, (ox, oy))


def lying_down(frame):
    """Turns a standing figure onto its side, fallen."""
    body = frame.rotate(90, resample=Image.NEAREST, expand=False)
    box = body.getbbox()
    fallen = Image.new('RGBA', frame.size, (0, 0, 0, 0))
    if box:
        piece = body.crop(box)
        fallen.alpha_composite(piece, (max(0, (frame.width - piece.width) // 2), frame.height - piece.height - 1))
    return fallen


def make_enemies():
    image = Image.new('RGBA', (ENEMY_W, ENEMY_H * ENEMY_FRAMES * len(ENEMIES)), (0, 0, 0, 0))

    for kind, look in enumerate(ENEMIES):
        base = kind * ENEMY_FRAMES * ENEMY_H
        for frame, (pose, phase) in enumerate((('walk', 0.0), ('walk', 0.5), ('aim', 0), ('fire', 0), ('down', 0))):
            cell = Image.new('RGBA', (ENEMY_W, ENEMY_H), (0, 0, 0, 0))
            if look is None:
                draw_mutant(cell, 0, 0, pose, phase)
            elif pose == 'down':
                # Fallen: crumpled on the ground, drawn from the sitting pose so it fits
                draw_person(cell, 8, 0, look, 'sit')
                cell = lying_down(cell)
            else:
                draw_person(cell, 8, 0, look, pose, phase)
            image.alpha_composite(cell, (0, base + frame * ENEMY_H))

    image.save(os.path.join(IMG_OUT, 'enemies_hd.png'))


# ---- Extras: people who turn up in event pictures ---------------------------------------
# extras_hd.png: 48x64 frames, four per kind (walk, walk, stand, aim), in this order:
#   trooper (NCR), mp (NCR military police), khan (Great Khan), legionary, vulpes (a
#   Frumentarius in a dog-pelt hood), paladin (Brotherhood of Steel power armor), follower
#   (Followers doctor), prospector, caravaneer (Crimson Caravan), wanderer, dog

EXTRAS = [
    # NCR trooper: khaki fatigues, a steel helmet, a rifle
    dict(skin=(206, 154, 110), hair=(60, 44, 36), head='helmet', hat=(118, 116, 92), top=(148, 132, 96),
         pants=(120, 106, 80), boots=(60, 46, 36), coat=None, pack=(118, 110, 80), carry='swing', weapon='rifle',
         helmet_goggles=True),
    # NCR military police: a cap and an armband, a pistol
    dict(skin=(160, 108, 76), hair=(40, 30, 28), head='cap', hat=(132, 114, 80), top=(150, 134, 98),
         pants=(118, 104, 78), boots=(56, 44, 36), coat=None, pack=None, carry='swing', weapon='pistol',
         gear=('armband',)),
    # Great Khan: black leather and denim, long black hair, a bandolier
    dict(skin=(196, 140, 100), hair=(30, 26, 26), head='ponytail', hat=None, top=(58, 52, 54),
         pants=(72, 88, 118), boots=(46, 36, 32), coat=None, pack=None, vest=(40, 36, 38), carry='swing',
         weapon='pistol', gear=('bandolier',)),
    # Legionary: red cloth over leather, a red bandana, a machete arm (a rifle when aiming)
    dict(skin=(214, 164, 120), hair=(70, 52, 40), head='bandana', bandana=(160, 42, 36), hat=None, top=(120, 88, 60),
         pants=(96, 70, 50), boots=(70, 52, 40), coat=None, pack=None, carry='swing', weapon='rifle',
         gear=('redcloth', 'pauldron')),
    # Frumentarius: a dog-pelt hood, dark leather, the Legion's red
    dict(skin=(214, 164, 120), hair=(120, 96, 70), head='hood', open_hood=True, hat=None, top=(62, 50, 44),
         pants=(70, 56, 46), boots=(50, 40, 34), coat=None, pack=None, carry='swing', weapon='pistol',
         gear=('redcloth',)),
    'paladin',
    # Followers of the Apocalypse doctor: a white coat, glasses, a medic bag
    dict(skin=(214, 164, 120), hair=(150, 110, 70), head='bun', hat=None, top=(226, 218, 200), pants=(84, 80, 84),
         boots=(60, 46, 40), coat=(218, 210, 192), pack=None, medbag=True, glasses=True, carry='swing', weapon='pistol'),
    # Old prospector: a miner's helmet, a big pack with a pan tied on, a beard
    dict(skin=(206, 150, 106), hair=(190, 184, 170), head='helmet', hat=(196, 164, 70), top=(132, 96, 66),
         pants=(96, 84, 70), boots=(66, 50, 40), coat=None, pack=(118, 100, 72), beard=True, carry='swing', weapon='pistol'),
    # Crimson Caravan hand: the company's red duster and a wide hat
    dict(skin=(160, 108, 76), hair=(40, 30, 28), head='hat', hat=(96, 70, 50), top=(150, 58, 48),
         pants=(92, 80, 70), boots=(64, 46, 36), coat=(158, 56, 46), pack=None, holster=True, carry='swing', weapon='pistol'),
    # A wanderer: a long duster, goggles, a rifle slung
    dict(skin=(226, 176, 136), hair=(70, 54, 42), head='bald', hat=None, top=(90, 84, 76),
         pants=(80, 72, 64), boots=(56, 44, 36), coat=(112, 100, 84), pack=(104, 96, 74), slung=True,
         brow_goggles=True, carry='swing', weapon='rifle'),
    'dog',
]


def draw_dog(cell, pose, phase=0.0):
    """A wasteland dog, side on, facing right: rangy, brown, ears up, tail out."""
    coat = ((168, 118, 74), (136, 92, 58), (104, 70, 46), (72, 50, 36))
    a = phase * math.pi * 2
    swing = math.sin(a) * 2 if pose == 'walk' else 0
    ground = 63

    def part(shape, palette):
        mask = Image.new('L', cell.size, 0)
        shape(ImageDraw.Draw(mask))
        cell.alpha_composite(form_shade(mask, palette))

    for x, offset in ((14, -swing), (28, swing)):                                   # far legs
        part(lambda d, x=x, o=offset: d.line([(x, ground - 11), (x + o, ground)], fill=255, width=2), far_side(coat, 0.8))
    part(lambda d: d.polygon([(8, ground - 16), (12, ground - 20), (22, ground - 19), (30, ground - 18), (33, ground - 14),
                              (30, ground - 9), (14, ground - 9), (9, ground - 12)], fill=255), coat)       # body
    part(lambda d: d.polygon([(30, ground - 17), (34, ground - 23), (39, ground - 23), (43, ground - 19), (39, ground - 17),
                              (34, ground - 14)], fill=255), coat)                                           # head
    part(lambda d: d.polygon([(34, ground - 23), (35, ground - 27), (37, ground - 23)], fill=255), coat)       # ear
    part(lambda d: d.line([(9, ground - 16), (4, ground - 21), (3, ground - 23)], fill=255, width=2), coat)   # tail
    for x, offset in ((12, swing), (26, -swing)):                                   # near legs
        part(lambda d, x=x, o=offset: d.line([(x, ground - 11), (x + o, ground)], fill=255, width=2), coat)
    draw = ImageDraw.Draw(cell)
    draw.point((39, ground - 21), fill=rgba((30, 22, 18)))                              # eye
    draw.point((43, ground - 19), fill=rgba((30, 22, 18)))                              # nose
    color_outline(cell, (0, 0, cell.width, cell.height))


def draw_power_armor(cell, pose, phase=0.0):
    """A Brotherhood paladin in T-45 power armor: a round helmet with a slotted visor, huge
    shoulders, a barrel chest and thick plated limbs, weathered steel with a little rust.
    Each plate gets its own dark seam, so the suit reads as pieces bolted together."""
    steel = ((184, 182, 172), (146, 144, 136), (108, 106, 102), (74, 72, 70))
    dark = ((124, 120, 112), (96, 92, 86), (70, 68, 64), (48, 46, 44))
    seam = (34, 32, 32)
    rust = (140, 88, 56)
    cx = 22
    a = phase * math.pi * 2
    step = math.sin(a) * 3 if pose == 'walk' else 0

    def part(shape, palette):
        mask = Image.new('L', cell.size, 0)
        shape(ImageDraw.Draw(mask))
        cell.alpha_composite(form_shade(mask, palette))
        m = mask.load()
        px = cell.load()
        w, h = mask.size
        for y in range(h):
            for x in range(w):
                if m[x, y] and any(not (0 <= x + dx < w and 0 <= y + dy < h) or not m[x + dx, y + dy]
                                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = rgba(seam)

    # The far leg, then the near one: thigh, knee plate, shin, boot
    for side, offset in ((-1, -step), (1, step)):
        x = round(cx + side * 4 + offset)
        palette = dark if side < 0 else steel
        part(lambda d, x=x: d.rounded_rectangle((x - 4, 39, x + 3, 50), 2, fill=255), palette)
        part(lambda d, x=x: d.rounded_rectangle((x - 4, 50, x + 3, 59), 2, fill=255), palette)
        part(lambda d, x=x: d.ellipse((x - 3, 47, x + 3, 53), fill=255), palette)
        part(lambda d, x=x: d.rounded_rectangle((x - 5, 58, x + 5, 63), 1, fill=255), dark)
    # The power pack on the back, the far arm, the hip plates
    part(lambda d: d.rounded_rectangle((cx - 14, 19, cx - 8, 33), 2, fill=255), dark)
    part(lambda d: d.rounded_rectangle((cx - 12, 22, cx - 6, 37), 3, fill=255), dark)
    part(lambda d: d.polygon([(cx - 8, 34), (cx + 8, 34), (cx + 7, 41), (cx - 7, 41)], fill=255), dark)
    # The chest: broad at the top, narrowing to the waist
    part(lambda d: d.polygon([(cx - 9, 19), (cx + 9, 19), (cx + 8, 29), (cx + 6, 35), (cx - 6, 35), (cx - 8, 29)], fill=255), steel)
    # Shoulder plates
    part(lambda d: d.pieslice((cx - 13, 14, cx + 1, 28), 180, 360, fill=255), steel)
    part(lambda d: d.pieslice((cx + 1, 14, cx + 14, 28), 180, 360, fill=255), steel)
    # The near arm (raised with a laser rifle when aiming)
    if pose == 'aim':
        part(lambda d: d.rounded_rectangle((cx + 3, 22, cx + 15, 28), 3, fill=255), steel)
        draw = ImageDraw.Draw(cell)
        draw.rectangle((cx + 11, 21, cx + 26, 24), fill=rgba((66, 66, 72)))
        draw.rectangle((cx + 22, 20, cx + 26, 21), fill=rgba((200, 64, 52)))
        draw.line([(cx + 12, 23), (cx + 21, 23)], fill=rgba((104, 104, 112)))
    else:
        swing = math.sin(a) * 2 if pose == 'walk' else 0
        part(lambda d: d.rounded_rectangle((cx + 4, 21, cx + 10, 30), 3, fill=255), steel)
        part(lambda d: d.rounded_rectangle((cx + 4 + swing, 29, cx + 10 + swing, 38), 3, fill=255), steel)
    # The helmet: a dome with a slotted grille and the eye slit
    part(lambda d: d.ellipse((cx - 5, 5, cx + 7, 18), fill=255), steel)
    draw = ImageDraw.Draw(cell)
    draw.rectangle((cx + 1, 10, cx + 7, 11), fill=rgba((40, 40, 42)))
    draw.point((cx + 5, 10), fill=rgba((236, 176, 84)))
    draw.point((cx + 3, 10), fill=rgba((236, 176, 84)))
    for y in (13, 15):
        draw.line([(cx + 2, y), (cx + 6, y)], fill=rgba((70, 70, 68)))
    # Rivets, rust, and the Brotherhood's wings in gold on the chest
    for x, y in ((cx - 6, 21), (cx + 6, 21), (cx - 4, 32), (cx + 4, 32)):
        draw.point((x, y), fill=rgba((214, 212, 204)))
    for x, y in ((cx - 3, 30), (cx + 6, 45), (cx - 10, 24), (cx + 3, 55), (cx - 5, 52)):
        draw.point((x, y), fill=rgba(rust))
    draw.line([(cx - 5, 25), (cx + 5, 25)], fill=rgba((206, 176, 92)))
    draw.line([(cx - 3, 26), (cx + 3, 26)], fill=rgba((206, 176, 92)))
    draw.point((cx, 27), fill=rgba((206, 176, 92)))


def make_extras():
    image = Image.new('RGBA', (ENEMY_W, ENEMY_H * 4 * len(EXTRAS)), (0, 0, 0, 0))
    for kind, look in enumerate(EXTRAS):
        for frame, (pose, phase) in enumerate((('walk', 0.0), ('walk', 0.5), ('stand', 0), ('aim', 0))):
            cell = Image.new('RGBA', (ENEMY_W, ENEMY_H), (0, 0, 0, 0))
            if look == 'paladin':
                draw_power_armor(cell, pose, phase)
            elif look == 'dog':
                draw_dog(cell, pose, phase)
            else:
                draw_person(cell, 8, 0, look, pose, phase)
            image.alpha_composite(cell, (0, (kind * 4 + frame) * ENEMY_H))
    image.save(os.path.join(IMG_OUT, 'extras_hd.png'))


def make_extras_sitting():
    """One more frame for each of the people in extras_hd.png: sitting down, for event
    pictures (by a fire, at cards). The paladin and the dog stay on their feet."""
    image = Image.new('RGBA', (ENEMY_W, ENEMY_H * len(EXTRAS)), (0, 0, 0, 0))
    for kind, look in enumerate(EXTRAS):
        cell = Image.new('RGBA', (ENEMY_W, ENEMY_H), (0, 0, 0, 0))
        if look == 'paladin':
            draw_power_armor(cell, 'stand', 0)
        elif look == 'dog':
            draw_dog(cell, 'stand', 0)
        else:
            draw_person(cell, 8, 0, look, 'sit', 0)
        image.alpha_composite(cell, (0, kind * ENEMY_H))
    image.save(os.path.join(IMG_OUT, 'extras_sit_hd.png'))


# ---- Cover for fights -----------------------------------------------------------------------

def make_cover():
    image = Image.new('RGBA', (64, 32 * 3), (0, 0, 0, 0))
    rng = random.Random(52)
    stone = ((214, 180, 140), (176, 140, 108), (138, 106, 84), (100, 76, 62))

    def part(cell, shape, palette, scales=False):
        mask = Image.new('L', (64, 44), 0)                    # taller, so the buried bottom isn't an edge
        shape(ImageDraw.Draw(mask))
        for x in range(64):
            if mask.getpixel((x, 31)):
                ImageDraw.Draw(mask).line([(x, 32), (x, 43)], fill=255)
        cell.alpha_composite(shade_part(mask, palette, scales).crop((0, 0, 64, 32)))

    # Two boulders, lit from the upper left, with strata, cracks, lichen and scrub.
    # Their bottoms are cut off flat: they're half buried.
    for frame, lumps in enumerate((((30, 22, 26, 18), (48, 26, 14, 10)), ((24, 24, 20, 14), (42, 20, 20, 16)))):
        cell = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
        for cx, cy, rx, ry in lumps:
            part(cell, lambda d, cx=cx, cy=cy, rx=rx, ry=ry: d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255), stone)
        draw = ImageDraw.Draw(cell)
        px = cell.load()
        for y in range(32):                                    # faint strata
            for x in range(64):
                if px[x, y][3] and (y + x // 9) % 6 == 0 and rng.random() < 0.6:
                    px[x, y] = rgba(darker(px[x, y], 0.9))
        for _ in range(3):
            x, y = rng.randint(18, 46), rng.randint(10, 18)
            pts = [(x, y), (x + rng.choice((-2, 2)), y + 4), (x + rng.choice((-1, 1)), y + 8)]
            draw.line(pts, fill=rgba(stone[3]))
            draw.line([(p[0] - 1, p[1]) for p in pts], fill=rgba(stone[0]))
        for _ in range(9):                                     # lichen
            x, y = rng.randint(10, 54), rng.randint(6, 22)
            if px[x, y][3] and px[x, y][:3] != stone[3]:
                draw.point((x, y), fill=rgba((150, 156, 96)))
                draw.point((x + 1, y), fill=rgba((122, 130, 78)))
        for x in (3, 58, 61):                                  # pebbles
            draw.ellipse((x, 28, x + 3, 31), fill=rgba(stone[2]))
            draw.point((x + 1, 28), fill=rgba(stone[0]))
        for x in range(6, 60, 5):
            h = rng.randint(2, 5)
            lean = rng.choice((-1, 1))
            draw.line([(x, 31), (x + lean, 31 - h)], fill=rgba((110, 116, 70)))
            draw.point((x + lean, 31 - h), fill=rgba((150, 150, 90)))
        outline(cell, (0, 0, 64, 32))
        image.alpha_composite(cell, (0, frame * 32))

    # A pre-war car, rounded and finned, rusted through with its old paint flaking off,
    # windows smashed, sitting on flat tires
    cell = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
    rust = ((200, 124, 78), (160, 90, 58), (118, 62, 44), (80, 44, 34))
    paint = (132, 170, 160)
    tire = ((70, 64, 60), (50, 46, 44), (36, 32, 32), (26, 22, 22))
    part(cell, lambda d: d.chord((14, 3, 48, 29), 180, 360, fill=255), rust)                         # cabin
    part(cell, lambda d: (d.rounded_rectangle((2, 13, 62, 27), 6, fill=255),
                          d.polygon([(2, 16), (3, 11), (14, 14)], fill=255)), rust)                     # body and fin
    draw = ImageDraw.Draw(cell)
    px = cell.load()
    # Flaking paint over the rust
    for y in range(4, 26):
        for x in range(3, 62):
            if px[x, y][3] and math.sin(x * 0.7 + y * 0.3) + math.sin(x * 0.23 - y * 0.9) > -0.3 and y < 22:
                c = px[x, y][:3]
                bright = sum(c) / sum(rust[1])
                px[x, y] = rgba(tuple(min(255, int(v * bright)) for v in paint))
    # Smashed windows, with glass teeth
    for x0, x1 in ((19, 30), (33, 44)):
        draw.polygon([(x0, 7), (x1, 7), (x1 + 2, 13), (x0 - 2, 13)], fill=rgba((40, 34, 34)))
        draw.polygon([(x0, 7), (x0 + 3, 7), (x0 + 1, 10)], fill=rgba((170, 200, 200)))
        draw.point((x1, 8), fill=rgba((170, 200, 200)))
    draw.line([(31, 7), (32, 13)], fill=rgba(rust[2]))
    # Chrome: a bumper, a trim line, a headlight and a tail light
    draw.line([(4, 18), (60, 18)], fill=rgba((196, 196, 188)))
    draw.line([(4, 19), (60, 19)], fill=rgba((120, 116, 110)))
    draw.rectangle((58, 22, 63, 24), fill=rgba((170, 168, 160)))
    draw.point((59, 22), fill=rgba((236, 236, 226)))
    draw.ellipse((57, 14, 61, 18), fill=rgba((150, 148, 140)))
    draw.point((58, 15), fill=rgba((240, 236, 210)))
    draw.rectangle((2, 15, 3, 17), fill=rgba((170, 60, 50)))
    # Rust holes
    for x, y in ((12, 21), (26, 23), (41, 16), (50, 22), (34, 24)):
        draw.point((x, y), fill=rgba((40, 26, 22)))
        draw.point((x + 1, y), fill=rgba((40, 26, 22)))
        draw.point((x, y - 1), fill=rgba(rust[0]))
    # Wheel wells and flat tires
    for cx in (14, 50):
        draw.chord((cx - 8, 19, cx + 8, 35), 180, 360, fill=rgba((34, 26, 24)))
        part(cell, lambda d, cx=cx: d.ellipse((cx - 6, 23, cx + 6, 33), fill=255), tire)
        draw = ImageDraw.Draw(cell)
        draw.ellipse((cx - 2, 25, cx + 2, 29), fill=rgba((140, 110, 86)))
        draw.point((cx - 1, 26), fill=rgba((200, 170, 130)))
    outline(cell, (0, 0, 64, 32))
    image.alpha_composite(cell, (0, 64))

    image.save(os.path.join(IMG_OUT, 'cover_hd.png'))


# ---- Wildlife ---------------------------------------------------------------------------

CREATURE_W, CREATURE_H = 64, 48


def blob(draw, cx, cy, rx, ry, lit, mid, shade):
    """An oval lit from the upper left, shaded underneath."""
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dx, dy = (x - cx) / rx, (y - cy) / ry
            if dx * dx + dy * dy <= 1:
                light = dx * 0.5 + dy
                draw.point((x, y), fill=rgba(lit if light < -0.45 else mid if light < 0.45 else shade))


def legs(draw, points, color, step, width=3):
    """Legs from (hip x, hip y, foot y) triples, stepping in diagonal pairs."""
    for i, (x, top, bottom) in enumerate(points):
        swing = (3 if (i % 2) == step else -3)
        thick_line(draw, [(x, top), (x + swing, bottom)], color, width)


def creature_part(cell, shape, palette, scales=False):
    mask = Image.new('L', cell.size, 0)
    shape(ImageDraw.Draw(mask))
    cell.alpha_composite(shade_part(mask, palette, scales))


def draw_gecko(cell, step, attack):
    """A gecko, as in New Vegas: hunched on its hind legs, a long tail, a frill of orange
    spines down its back, bulging yellow eyes."""
    skin = ((200, 204, 116), (160, 168, 86), (118, 126, 62), (82, 88, 44))
    far = tuple(darker(c, 0.75) for c in skin)
    belly = (224, 214, 164)
    lunge = 4 if attack else 0
    # The far leg, the tail, the body
    stride = (4, -4)[step]
    creature_part(cell, lambda d: limb(d, [(24, 30), (29 - stride, 38), (24 - stride, 45), (29 - stride, 46)], (4, 3, 2, 2)), far)
    creature_part(cell, lambda d: limb(d, [(22, 30), (12, 34), (4, 34), (0, 30 + step * 2)], (5, 4, 2.5, 1.2)), skin)
    creature_part(cell, lambda d: limb(d, [(22, 29), (32 + lunge // 2, 23), (40 + lunge, 19)], (7, 6.5, 5)), skin)
    draw = ImageDraw.Draw(cell)
    draw.polygon([(26, 32), (36, 27), (40 + lunge, 24), (38 + lunge, 27), (28, 34)], fill=rgba(belly))     # pale belly
    # Spines down the back, from the neck to the tail
    for i, (x, y) in enumerate(((38 + lunge, 16), (34, 18), (30, 20), (26, 22), (22, 24), (17, 28), (12, 30))):
        tall = 4 if i < 5 else 3
        draw.polygon([(x - 2, y + 2), (x, y - tall), (x + 2, y + 2)], fill=rgba((222, 118, 54)))
        draw.point((x, y - tall + 1), fill=rgba((250, 170, 90)))
    # The near leg
    creature_part(cell, lambda d: limb(d, [(22, 31), (28 + stride, 38), (22 + stride, 45), (28 + stride, 46)], (4.5, 3.5, 2, 2)), skin)
    # Little arms with claws
    creature_part(cell, lambda d: limb(d, [(38 + lunge, 24), (42 + lunge, 29), (45 + lunge, 28)], (2, 1.6, 1.2)), skin)
    # The head: bulging eye, a wide mouth that gapes when it attacks
    hx, hy = 47 + lunge, 18
    creature_part(cell, lambda d: (d.ellipse((hx - 6, hy - 5, hx + 5, hy + 5), fill=255),
                                   d.polygon([(hx, hy - 4), (hx + 11, hy), (hx + 10, hy + 3), (hx, hy + 4)], fill=255)), skin)
    draw = ImageDraw.Draw(cell)
    draw.ellipse((hx - 2, hy - 6, hx + 3, hy - 1), fill=rgba((250, 210, 70)))
    draw.point((hx + 1, hy - 4), fill=rgba((30, 26, 22)))
    if attack:
        draw.polygon([(hx + 2, hy + 1), (hx + 11, hy), (hx + 10, hy + 5), (hx + 3, hy + 4)], fill=rgba((150, 50, 50)))
        for x in (hx + 4, hx + 7, hx + 9):
            draw.point((x, hy + 1), fill=rgba((240, 236, 220)))
    else:
        draw.line([(hx + 2, hy + 2), (hx + 10, hy + 1)], fill=rgba(skin[3]))


def draw_molerat(cell, step, attack):
    """A mole rat: hairless and wrinkled, low to the ground, with big yellow buck teeth,
    beady eyes, clawed feet and a long bare tail."""
    skin = ((220, 166, 146), (190, 132, 116), (148, 94, 86), (106, 64, 62))
    far = tuple(darker(c, 0.75) for c in skin)
    stride = (3, -3)[step]
    reach = 3 if attack else 0
    creature_part(cell, lambda d: limb(d, [(22, 36), (20 - stride, 44)], (3.5, 3)), far)
    creature_part(cell, lambda d: limb(d, [(42, 36), (44 + stride, 44)], (3.5, 3)), far)
    creature_part(cell, lambda d: limb(d, [(12, 34), (5, 38), (1, 43)], (2, 1.5, 1)), skin)       # the tail
    creature_part(cell, lambda d: d.ellipse((9, 22, 50, 43), fill=255), skin)                      # the body
    draw = ImageDraw.Draw(cell)
    for x, y in ((18, 26), (26, 24), (34, 25), (22, 33), (32, 33), (40, 30)):                    # wrinkles
        draw.arc((x - 3, y - 2, x + 4, y + 3), 200, 340, fill=rgba(skin[2]))
    for x, y in ((16, 30), (38, 27), (28, 38)):                                                  # a few sores
        draw.point((x, y), fill=rgba((170, 80, 76)))
    creature_part(cell, lambda d: limb(d, [(24, 38), (24 + stride, 45)], (4, 3)), skin)
    creature_part(cell, lambda d: limb(d, [(44, 37), (46 - stride, 45)], (4, 3)), skin)
    draw = ImageDraw.Draw(cell)
    for fx in (24 + stride, 46 - stride):                                                        # claws
        for dx in (0, 2, 4):
            draw.point((fx - 1 + dx, 46), fill=rgba((230, 220, 190)))
    # The head: a long pointed snout, beady eye, big buck teeth
    hx = 50 + reach
    creature_part(cell, lambda d: (d.ellipse((hx - 9, 22, hx + 5, 38), fill=255),
                                   d.polygon([(hx, 26), (hx + 11, 31), (hx + 10, 35), (hx, 37)], fill=255)), skin)
    draw = ImageDraw.Draw(cell)
    draw.point((hx + 1, 28), fill=rgba((30, 22, 22)))
    draw.point((hx + 10, 32), fill=rgba((80, 40, 40)))
    draw.rectangle((hx + 6, 35, hx + 8, 40 + reach), fill=rgba((236, 218, 150)))
    draw.rectangle((hx + 9, 35, hx + 10, 39 + reach), fill=rgba((214, 194, 128)))
    draw.line([(hx - 3, 26), (hx - 5, 34)], fill=rgba(skin[2]))                                # a fold at the neck


def draw_bighorner(cell, step, attack):
    """A bighorner: a big woolly mutant sheep with huge curled horns and thin dark legs."""
    wool = ((230, 200, 154), (198, 162, 114), (152, 118, 84), (110, 84, 62))
    leg = ((150, 116, 86), (118, 88, 64), (86, 64, 48), (60, 44, 34))
    far_leg = tuple(darker(c, 0.75) for c in leg)
    stride = (3, -3)[step]
    lower = 6 if attack else 0
    for x, s_ in ((16, stride), (40, -stride)):
        creature_part(cell, lambda d, x=x, s_=s_: limb(d, [(x, 30), (x + s_ // 2, 38), (x + s_, 45)], (3, 2.2, 2)), far_leg)
    creature_part(cell, lambda d: d.ellipse((6, 10, 50, 38), fill=255), wool)                      # the woolly body
    draw = ImageDraw.Draw(cell)
    rng = random.Random(7)
    for _ in range(46):                                                                            # curls of wool
        x, y = rng.randint(10, 46), rng.randint(13, 34)
        draw.arc((x - 2, y - 1, x + 2, y + 2), 180, 360, fill=rgba(wool[0] if y < 22 else wool[2]))
    draw.line([(4, 18), (2, 24)], fill=rgba(wool[2]), width=2)                                   # a stubby tail
    for x, s_ in ((20, -stride), (44, stride)):
        creature_part(cell, lambda d, x=x, s_=s_: limb(d, [(x, 32), (x + s_ // 2, 39), (x + s_, 45)], (3.2, 2.4, 2)), leg)
        draw = ImageDraw.Draw(cell)
        draw.rectangle((x + s_ - 2, 44, x + s_ + 2, 46), fill=rgba((50, 40, 34)))                  # hooves
    # The head: a long face with a pale muzzle, lowered to charge
    hx, hy = 52, 18 + lower
    creature_part(cell, lambda d: (limb(d, [(44, 18), (hx - 2, hy)], (7, 5)),
                                   d.polygon([(hx - 4, hy - 5), (hx + 8, hy), (hx + 7, hy + 5), (hx - 4, hy + 5)], fill=255)), leg)
    draw = ImageDraw.Draw(cell)
    draw.polygon([(hx + 3, hy + 1), (hx + 8, hy), (hx + 7, hy + 5), (hx + 3, hy + 5)], fill=rgba((204, 180, 150)))
    draw.point((hx, hy - 2), fill=rgba((24, 20, 18)))
    # A great curled horn: a thick spiral from the top of the head, ridged
    cxh, cyh = hx - 4, hy - 1
    pts = []
    for i in range(22):
        t = i / 21
        ang = -math.pi / 2 - t * math.pi * 1.6
        r = 8 * (1 - t * 0.55)
        pts.append((cxh + math.cos(ang) * r - 2, cyh + math.sin(ang) * r * 0.9))
    creature_part(cell, lambda d: limb(d, pts, [3 - 1.8 * (i / 21) for i in range(22)]),
                  ((168, 150, 120), (128, 112, 90), (96, 84, 68), (66, 58, 48)))
    draw = ImageDraw.Draw(cell)
    for x, y in pts[2:18:3]:
        draw.point((x, y), fill=rgba((70, 60, 48)))                                               # ridges


def draw_radscorpion(cell, step, attack):
    """A radscorpion: a long, low, armored red-brown body on splayed legs, big pincers held
    out front, and a segmented tail arching over its back to a yellow stinger."""
    shell = ((176, 96, 66), (134, 66, 46), (98, 46, 36), (66, 30, 26))
    far = tuple(darker(c, 0.72) for c in shell)
    # Far legs: up to a knee above the body, then down, splayed
    for i, x in enumerate((22, 28, 34, 40)):
        sw = 2 if (i + step) % 2 else -1
        creature_part(cell, lambda d, x=x, sw=sw: limb(d, [(x, 34), (x - 3 + sw, 29), (x - 8 + sw, 42)], (1.2, 1.1, 0.8)), far)
    # The far pincer
    reach = 3 if attack else 0
    creature_part(cell, lambda d: limb(d, [(44, 33), (49 + reach, 32), (53 + reach, 28)], (1.8, 1.6, 2.2)), far)
    # The tail, arching over the back: segments overlapping, the root in front
    strike = 4 if attack else 0
    tail = [(15, 34), (10, 29), (8, 23), (10, 17), (15, 13), (21, 11 + strike // 2), (26, 13 + strike)]
    radii = (5, 4.6, 4.2, 3.8, 3.4, 3.0)
    tx, ty = tail[-1]
    draw = ImageDraw.Draw(cell)
    draw.ellipse((tx - 3, ty - 2, tx + 2, ty + 3), fill=rgba((214, 170, 70)))                  # venom bulb
    draw.polygon([(tx, ty + 1), (tx + 5, ty + 5 + strike // 2), (tx + 1, ty + 3)], fill=rgba((236, 200, 80)))
    draw.point((tx + 4, ty + 4 + strike // 2), fill=rgba((255, 240, 180)))
    draw.point((tx - 1, ty - 1), fill=rgba((250, 226, 150)))
    for i in range(len(radii) - 1, -1, -1):
        x, y = tail[i]
        r = radii[i]
        creature_part(cell, lambda d, x=x, y=y, r=r: d.ellipse((x - r, y - r, x + r, y + r), fill=255), shell)
    # The body: a long, low, plated back
    creature_part(cell, lambda d: (d.ellipse((12, 29, 34, 41), fill=255), d.ellipse((28, 28, 48, 40), fill=255)), shell)
    draw = ImageDraw.Draw(cell)
    for x in (19, 25, 31, 37):
        draw.line([(x, 30), (x - 1, 38)], fill=rgba(shell[3]))
        draw.point((x + 1, 30), fill=rgba(shell[0]))
    # Near legs and the near pincer
    legs = tuple(darker(c, 0.86) for c in shell)
    for i, x in enumerate((22, 29, 36, 43)):
        sw = -1 if (i + step) % 2 else 2
        creature_part(cell, lambda d, x=x, sw=sw: limb(d, [(x, 38), (x - 2 + sw, 34), (x - 8 + sw, 45)], (1.4, 1.3, 0.9)), legs)
    creature_part(cell, lambda d: limb(d, [(44, 35), (48 + reach, 36), (51 + reach, 32)], (2.2, 2, 2.6)), legs)
    px_, py_ = 52 + reach, 31
    claw_shell = ((222, 130, 86), (184, 96, 60), (138, 64, 44), (96, 42, 32))
    creature_part(cell, lambda d: (d.ellipse((px_ - 5, py_ - 4, px_ + 4, py_ + 4), fill=255),
                                   d.polygon([(px_ - 1, py_ - 4), (px_ + 10, py_ - 4), (px_ + 11, py_ - 2), (px_ + 3, py_ - 1)], fill=255),
                                   d.polygon([(px_ - 1, py_ + 2), (px_ + 9, py_ + 2), (px_ + 9, py_ + 4), (px_ + 1, py_ + 4)], fill=255)),
                  claw_shell)
    draw = ImageDraw.Draw(cell)
    for x in range(px_ + 3, px_ + 10):
        draw.point((x, py_), fill=(0, 0, 0, 0))                                                     # the open jaw
        draw.point((x, py_ + 1), fill=(0, 0, 0, 0))
    draw.point((46, 31), fill=rgba((230, 60, 40)))                                               # eyes
    draw.point((44, 30), fill=rgba((230, 60, 40)))


def draw_cazador(cell, step, attack):
    """A cazador: a giant mutant tarantula hawk. An orange-and-black striped abdomen, a dark
    blue-black thorax, see-through wings beating, dangling legs, a long stinger."""
    orange = ((250, 170, 80), (226, 128, 46), (180, 94, 34), (130, 64, 26))
    dark = ((90, 84, 118), (60, 56, 82), (40, 38, 56), (26, 24, 36))
    sting = 6 if attack else 0
    draw = ImageDraw.Draw(cell)
    # Legs dangling under the thorax
    for i, x in enumerate((34, 38, 42)):
        sw = (i + step) % 2
        draw.line([(x, 26), (x - 2, 32 + sw), (x - 1, 37 + sw)], fill=rgba(orange[2]), width=1)
    # The abdomen: striped, curling down into the stinger
    creature_part(cell, lambda d: d.ellipse((6, 16, 30, 34), fill=255), orange)
    draw = ImageDraw.Draw(cell)
    for x in (12, 18, 24):
        draw.arc((x - 3, 15, x + 3, 35), 250, 110, fill=rgba(dark[2]), width=2)
    draw.polygon([(8, 28), (1, 34 + sting), (9, 31)], fill=rgba(dark[3]))
    # The thorax and head, with red eyes and mandibles
    creature_part(cell, lambda d: d.ellipse((27, 16, 41, 30), fill=255), dark)
    creature_part(cell, lambda d: d.ellipse((39, 15, 49, 25), fill=255), dark)
    draw = ImageDraw.Draw(cell)
    draw.point((45, 18), fill=rgba((240, 70, 50)))
    draw.point((46, 18), fill=rgba((255, 140, 110)))
    draw.line([(48, 22), (51, 24)], fill=rgba(orange[1]))
    draw.point((44, 14), fill=rgba(dark[0]))                                                     # antenna
    draw.line([(44, 15), (47, 10)], fill=rgba(dark[1]))
    # Wings: see-through, veined, up on one beat and down on the next
    wing = Image.new('RGBA', cell.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wing)
    tips = [(22, 2), (40, 4)] if step == 0 else [(20, 34), (38, 36)]
    for (tx, ty), root in zip(tips, ((32, 18), (35, 18))):
        wd.polygon([root, (tx, ty), (tx + 8, ty + (4 if step == 0 else -4))], fill=(200, 214, 230, 150))
        wd.line([root, (tx + 4, ty + (2 if step == 0 else -2))], fill=(120, 130, 150, 200))
    cell.alpha_composite(wing)


CREATURE_DRAWERS = [draw_gecko, draw_molerat, draw_bighorner, draw_radscorpion, draw_cazador]


def make_creatures():
    image = Image.new('RGBA', (CREATURE_W, CREATURE_H * 4 * len(CREATURE_DRAWERS)), (0, 0, 0, 0))

    for kind, drawer in enumerate(CREATURE_DRAWERS):
        for frame in range(4):
            cell = Image.new('RGBA', (CREATURE_W, CREATURE_H), (0, 0, 0, 0))
            drawer(cell, 0 if frame == 3 else frame % 2, frame == 2)
            outline(cell, (0, 0, CREATURE_W, CREATURE_H))
            if frame == 3:
                # Dead: rolled onto its back, lying on the ground
                cell = cell.transpose(Image.FLIP_TOP_BOTTOM)
                box = cell.getbbox()
                piece = cell.crop(box)
                cell = Image.new('RGBA', (CREATURE_W, CREATURE_H), (0, 0, 0, 0))
                cell.alpha_composite(piece, (box[0], CREATURE_H - piece.height - 1))
            image.alpha_composite(cell, (0, (kind * 4 + frame) * CREATURE_H))

    image.save(os.path.join(IMG_OUT, 'creatures_hd.png'))


# ---- The sun and the moon ----------------------------------------------------------------

def make_sun_moon():
    image = Image.new('RGBA', (32, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    # The sun: a bright disc, hotter at its heart
    draw.ellipse((6, 6, 26, 26), fill=rgba((255, 222, 140)))
    draw.ellipse((8, 8, 24, 24), fill=rgba((255, 238, 180)))
    draw.ellipse((11, 11, 21, 21), fill=rgba((255, 252, 230)))
    # The moon: pale, with craters and a shaded side
    oy = 32
    draw.ellipse((7, oy + 7, 25, oy + 25), fill=rgba((226, 230, 240)))
    draw.chord((7, oy + 7, 25, oy + 25), 300, 120, fill=rgba((178, 186, 206)))
    for x, y, r in ((12, 13, 2.5), (18, 19, 2), (15, 21, 1.5), (20, 12, 1.5)):
        draw.ellipse((x - r, oy + y - r, x + r, oy + y + r), fill=rgba((190, 196, 214)))
    image.save(os.path.join(IMG_OUT, 'sun_moon_hd.png'))


# ---- The campfire ------------------------------------------------------------------------

FIRE_SIZE = 64
FIRE_FRAMES = 6


def draw_fire(image, oy, frame):
    cell = Image.new('RGBA', (FIRE_SIZE, FIRE_SIZE), (0, 0, 0, 0))
    cx, base = 32, 54
    phase = frame / FIRE_FRAMES * math.pi * 2

    def part(shape, palette):
        mask = Image.new('L', cell.size, 0)
        shape(ImageDraw.Draw(mask))
        cell.alpha_composite(shade_part(mask, palette, False))

    # A bed of embers
    draw = ImageDraw.Draw(cell)
    draw.ellipse((16, base - 5, 48, base + 3), fill=rgba((70, 34, 26)))
    for i in range(22):
        x, y = 18 + (i * 7) % 29, base - 3 + (i * 5) % 5
        hot = (i + frame) % 3
        draw.point((x, y), fill=rgba(((255, 190, 90), (236, 110, 44), (160, 54, 30))[hot]))

    # Crossed logs: bark on top, charred and glowing where they burn
    bark = ((150, 108, 70), (112, 76, 48), (82, 54, 36), (54, 36, 26))
    for (x0, y0), (x1, y1) in (((13, base + 1), (44, base - 8)), ((51, base + 1), (20, base - 8))):
        part(lambda d, x0=x0, y0=y0, x1=x1, y1=y1: limb(d, [(x0, y0), (x1, y1)], (3.2, 2.6)), bark)
        draw = ImageDraw.Draw(cell)
        draw.ellipse((x0 - 3, y0 - 3, x0 + 3, y0 + 3), fill=rgba((176, 136, 92)))            # cut end
        draw.ellipse((x0 - 1, y0 - 1, x0 + 1, y0 + 1), fill=rgba((120, 84, 54)))
        for t in (0.55, 0.7, 0.85):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            draw.point((round(x), round(y)), fill=rgba((40, 28, 24)))
            draw.point((round(x) + 1, round(y) - 1), fill=rgba((250, 140, 50) if (frame + int(t * 10)) % 2 else (200, 70, 36)))

    # A ring of stones, their tops warmed by the firelight
    stone = ((214, 180, 150), (150, 140, 132), (112, 104, 100), (78, 72, 70))
    for x, dy in ((9, -1), (17, 3), (27, 5), (37, 5), (47, 3), (55, -1)):
        part(lambda d, x=x, dy=dy: d.ellipse((x - 5, base + dy - 4, x + 4, base + dy + 3), fill=255), stone)
    outline(cell, (0, 0, FIRE_SIZE, FIRE_SIZE))

    # The flames: a flickering field, hottest low in the middle, licking up in tongues.
    # Drawn after the outline: fire has no dark edge.
    flame = Image.new('RGBA', cell.size, (0, 0, 0, 0))
    fp = flame.load()
    colors = ((255, 250, 214), (255, 216, 104), (250, 146, 52), (218, 72, 38))
    for y in range(4, base):
        h = base - 3 - y
        for x in range(8, 56):
            sway = math.sin(phase + h * 0.18) * h * 0.08
            dx = x - cx - sway
            top = 30 + 7 * math.sin(x * 0.42 + phase) + 4 * math.sin(x * 0.9 - phase * 2) + 3 * math.cos(x * 0.21 + phase * 3)
            if h < 0 or h > top:
                continue
            width = 13 * (1 - h / (top + 6)) ** 0.8
            heat = 1 - abs(dx) / max(width, 0.5) - 0.55 * h / top
            heat += 0.12 * math.sin(x * 1.3 + y * 0.7 + phase * 2)
            dither = BAYER4[(y % 4) * 4 + x % 4] / 16 * 0.14
            for level, edge in enumerate((0.72, 0.5, 0.28, 0.06)):
                if heat + dither > edge:
                    fp[x, y] = rgba(colors[level])
                    break
    # Wisps breaking off the top, rising a little each frame
    for i in range(3):
        rise = (frame * 3 + i * 7) % 14
        x = round(cx - 6 + i * 6 + math.sin(phase + i) * 2)
        y = round(base - 36 - rise)
        if 0 <= y < FIRE_SIZE - 1:
            fp[x, y] = rgba(colors[2 if rise < 7 else 3])
            fp[x, y + 1] = rgba(colors[3])
    cell.alpha_composite(flame)
    image.alpha_composite(cell, (0, oy))


def make_fire():
    image = Image.new('RGBA', (FIRE_SIZE, FIRE_SIZE * FIRE_FRAMES), (0, 0, 0, 0))

    for frame in range(FIRE_FRAMES):
        draw_fire(image, frame * FIRE_SIZE, frame)

    image.save(os.path.join(IMG_OUT, 'fire_hd.png'))


# ---- The deathclaw: bigger than anyone, for event pictures ------------------------------

DEATHCLAW_SIZE = 96
DEATHCLAW_POSES = ('stand', 'lunge', 'roar', 'prowl')

BAYER4 = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)


def limb(draw, points, radii):
    """A tapering limb through the points, thickest at the first."""
    for (x0, y0), (x1, y1), r0, r1 in zip(points, points[1:], radii, radii[1:]):
        angle = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
        dx, dy = math.cos(angle), math.sin(angle)
        draw.polygon([(x0 + dx * r0, y0 + dy * r0), (x1 + dx * r1, y1 + dy * r1),
                      (x1 - dx * r1, y1 - dy * r1), (x0 - dx * r0, y0 - dy * r0)], fill=255)
        draw.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=255)
        draw.ellipse((x1 - r1, y1 - r1, x1 + r1, y1 + r1), fill=255)


def shade_part(mask, palette, scales=True):
    """Colors a part from its shape: lit along the top left, shadowed toward the bottom
    right with a dithered edge between, and a pattern of scales."""
    lit, mid, shade, deep = palette
    size = mask.size
    part = Image.new('RGBA', size, (0, 0, 0, 0))
    m, px = mask.load(), part.load()
    w, h = size

    def inside(x, y):
        return 0 <= x < w and 0 <= y < h and m[x, y]

    for y in range(h):
        for x in range(w):
            if not m[x, y]:
                continue
            # How far to the shape's edge down and to the right, and up and to the left
            down = next((d for d in range(1, 9) if not inside(x + d // 2, y + d)), 9)
            up = next((d for d in range(1, 5) if not inside(x - d // 2, y - d)), 5)
            threshold = BAYER4[(y % 4) * 4 + x % 4]
            color = mid
            if down <= 2:
                color = deep
            elif down <= 5 or (down <= 7 and threshold < 6):
                color = shade
            if up <= 1 or (up == 2 and threshold < 8):
                color = lit
            if scales and color in (mid, shade) and y % 3 == 0 and (x + (y // 3) % 2 * 3) % 6 < 2:
                color = darker(color, 0.86)
            px[x, y] = rgba(color)
    return part


def claw(draw, base, angle, length, color, shadow, width=1.8, curl=1.1):
    """A long hooked claw (or horn): thick at the base, curling to a point."""
    x, y = base
    left, right = [], []
    for i in range(7):
        t = i / 6
        a = angle + t * t * curl
        x += math.cos(a) * length / 6
        y += math.sin(a) * length / 6
        half = width * (1 - t) + 0.2
        nx, ny = -math.sin(a) * half, math.cos(a) * half
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    draw.polygon(left + right[::-1], fill=rgba(color))
    draw.line(right, fill=rgba(shadow))


def draw_deathclaw(pose):
    size = DEATHCLAW_SIZE
    hide = ((128, 142, 166), (86, 98, 124), (58, 66, 92), (38, 42, 62))
    far_hide = tuple(darker(c, 0.72) for c in hide)
    belly = ((226, 222, 204), (188, 186, 170), (146, 146, 138), (112, 112, 108))
    bone, bone_shade = (238, 228, 204), (176, 164, 140)
    cell = Image.new('RGBA', (size, size), (0, 0, 0, 0))

    lean = {'stand': 0, 'lunge': 6, 'roar': -4, 'prowl': 3}[pose]
    # How far the near and far feet reach forward (+) or back (-)
    near_step, far_step = {'stand': (0, 0), 'lunge': (7, -6), 'roar': (4, -4), 'prowl': (-5, 6)}[pose]

    def layer(draw_shape, palette, scales=True, inner=False):
        mask = Image.new('L', (size, size), 0)
        draw_shape(ImageDraw.Draw(mask))
        behind = cell.copy().load()
        cell.alpha_composite(shade_part(mask, palette, scales))
        if inner:
            # A dark edge where this part overlaps what's behind it, to keep the forms apart
            m, px = mask.load(), cell.load()
            for y in range(1, size - 1):
                for x in range(1, size - 1):
                    # Only on the shadow side: edges facing right and down
                    if m[x, y] and behind[x, y][3] and any(not m[x + dx, y + dy] for dx, dy in ((1, 0), (0, 1), (1, 1))):
                        px[x, y] = rgba(palette[3])
        return mask

    # Where the joints are: hips low and back, shoulders hunched high and forward
    hip = (38, 62)
    shoulder = (58 + lean, 34 + lean // 2)
    head = {'stand': (76, 30), 'lunge': (76, 38), 'roar': (70, 24), 'prowl': (77, 44)}[pose]

    # The tail, sweeping back and down to the ground
    tail = [(hip[0] - 2, hip[1]), (23, 70), (12, 80), (6, 89)]
    layer(lambda d: limb(d, tail, (10, 7, 4, 2)), hide)

    # The far arm and leg, in shadow behind the body
    far_arm = {'stand': [(shoulder[0] - 2, shoulder[1] + 4), (66, 54), (74, 64)],
               'lunge': [(shoulder[0] - 2, shoulder[1] + 2), (46, 26), (36, 19)],
               'roar': [(shoulder[0] - 4, shoulder[1] + 2), (42, 28), (32, 18)],
               'prowl': [(shoulder[0] - 2, shoulder[1] + 6), (66, 64), (74, 74)]}[pose]
    layer(lambda d: limb(d, far_arm, (7, 5, 3)), far_hide)
    f = far_step
    far_leg = [(hip[0] - 2, hip[1]), (hip[0] + 6 + f // 2, hip[1] + 14), (hip[0] - 7 + f, 82), (hip[0] - 3 + f, 92), (hip[0] + 8 + f, 93)]
    layer(lambda d: limb(d, far_leg, (8, 5, 4, 3, 3)), far_hide)

    # The body: a heavy, hunched barrel, with a spiny ridge down the back
    def body(d):
        sx, sy = shoulder
        d.polygon([(hip[0] - 8, hip[1] + 2), (hip[0] - 6, hip[1] - 14), (sx - 18, sy - 2), (sx - 4, sy - 8),
                   (sx + 10, sy - 4), (sx + 14, sy + 10), (sx + 8, sy + 24), (hip[0] + 16, hip[1] + 8),
                   (hip[0] - 2, hip[1] + 10)], fill=255)
        d.ellipse((hip[0] - 10, hip[1] - 10, hip[0] + 10, hip[1] + 10), fill=255)
        d.ellipse((sx - 15, sy - 12, sx + 16, sy + 18), fill=255)
        # The neck, reaching forward to the head
        limb(d, [(sx + 4, sy + 2), head], (9, 7))
    body_mask = layer(body, hide)
    # Dark stripes across the back, like a lizard's
    bm, cpx = body_mask.load(), cell.load()
    for x in range(size):
        for y in range(size):
            if bm[x, y] and (x + y * 0.6) % 9 < 2 and y < hip[1] - (x - hip[0]) * 0.3 and cpx[x, y][:3] != hide[0]:
                cpx[x, y] = rgba(darker(cpx[x, y][:3], 0.78))

    # Old scars: three pale claw rakes across the shoulder
    draw = ImageDraw.Draw(cell)
    sx, sy = shoulder
    for i in range(3):
        draw.line([(sx - 10 + i * 3, sy - 2 + i), (sx - 4 + i * 3, sy + 6 + i)], fill=rgba((150, 150, 164)))

    # Spines along the back, from the head down to the tail
    spine = [(head[0] - 8, head[1] - 6), (shoulder[0] - 2, shoulder[1] - 10), (shoulder[0] - 16, shoulder[1] - 4),
             (hip[0] - 4, hip[1] - 12), (hip[0] - 14, hip[1] + 2), (20, 66)]
    draw = ImageDraw.Draw(cell)
    for n, ((x0, y0), (x1, y1)) in enumerate(zip(spine, spine[1:])):
        for t in (0.25, 0.75):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            # Point away from the body: whichever side of the ridge faces up
            nx, ny = -(y1 - y0), x1 - x0
            if ny > 0:
                nx, ny = -nx, -ny
            length = math.hypot(nx, ny) or 1
            tall = 6 - n * 0.7
            tip = (x + nx / length * tall - 1.5, y + ny / length * tall)
            draw.polygon([(x - 3, y + 1), tip, (x + 3, y)], fill=rgba(hide[3]))
            draw.line([((x + tip[0]) / 2, (y + tip[1]) / 2), tip], fill=rgba(bone_shade))
            draw.point(tip, fill=rgba(bone))

    # The pale chest and belly, banded like a crocodile's
    def chest(d):
        sx, sy = shoulder
        d.polygon([(sx + 4, sy + 1), (sx + 15, sy + 10), (sx + 10, sy + 25), (hip[0] + 18, hip[1] + 9),
                   (hip[0] + 6, hip[1] + 2), (sx - 4, sy + 12)], fill=255)
        # The throat, up the underside of the neck to the jaw
        hx, hy = head
        limb(d, [(sx + 10, sy + 8), (hx - 2, hy + 5)], (4, 3))
    chest_mask = layer(chest, belly, scales=False)
    cm = chest_mask.load()
    for x in range(size):
        for y in range(size):
            # Bands running across the belly, slanting with the body
            if cm[x, y] and y and cm[x, y - 1] and (y + x // 3) % 5 == 0:
                cell.putpixel((x, y), rgba(darker(cell.getpixel((x, y))[:3], 0.8)))

    # The near leg: a huge thigh, a backward knee, and a clawed foot
    def near_leg(d):
        # Thigh: a muscular wedge sloping forward to the knee
        limb(d, [(hip[0] + 1, hip[1] - 1), (hip[0] + 13, hip[1] + 14)], (10, 6))
        n = near_step
        limb(d, [(hip[0] + 13, hip[1] + 14), (hip[0] + 3 + n, 82), (hip[0] + 8 + n, 92), (hip[0] + 19 + n, 93)], (6, 4, 3, 3))
    layer(near_leg, hide, inner=True)
    draw = ImageDraw.Draw(cell)
    # The thigh's curve and the backward knee
    for fx, (x0, y) in (('far', (hip[0] + 8 + far_step, 94)), ('near', (hip[0] + 19 + near_step, 94))):
        for dx in (0, 5):
            color = bone if fx == 'near' else bone_shade
            draw.polygon([(x0 + dx - 1, y - 4), (x0 + dx + 5, y), (x0 + dx - 1, y)], fill=rgba(color))

    def draw_head():
        nonlocal draw
        # The head: a long, heavy skull with jaws that open when it attacks
        open_jaw = pose in ('lunge', 'roar')
        hx, hy = head

        def skull(d):
            d.ellipse((hx - 9, hy - 8, hx + 7, hy + 7), fill=255)
            d.polygon([(hx - 2, hy - 7), (hx + 16, hy - 3), (hx + 18, hy + 1), (hx + 2, hy + 3)], fill=255)
            jaw = 7 if open_jaw else 1
            d.polygon([(hx - 4, hy + 2), (hx + 14, hy + 2 + jaw), (hx + 13, hy + 5 + jaw), (hx - 6, hy + 7)], fill=255)
        layer(skull, hide, inner=True)
        draw = ImageDraw.Draw(cell)
        if open_jaw:
            draw.polygon([(hx + 1, hy + 3), (hx + 17, hy + 1), (hx + 14, hy + 8)], fill=rgba((96, 24, 32)))
            draw.polygon([(hx + 3, hy + 5), (hx + 12, hy + 7), (hx + 5, hy + 7)], fill=rgba((168, 60, 66)))     # tongue
            for x in range(hx + 4, hx + 17, 4):
                draw.line([(x, hy + 2), (x, hy + 4)], fill=rgba(bone))
                yl = hy + 3 + 7 * (x - hx) / 14
                draw.line([(x - 2, yl + 1), (x - 2, yl - 1)], fill=rgba(bone_shade))
        else:
            for x in range(hx + 3, hx + 16, 3):
                draw.point((x, hy + 3), fill=rgba(bone))
        # A glaring eye under a heavy brow, and a nostril
        draw.line([(hx - 3, hy - 5), (hx + 5, hy - 4)], fill=rgba(hide[3]), width=2)
        draw.rectangle((hx, hy - 3, hx + 3, hy - 1), fill=rgba((255, 204, 64)))
        draw.rectangle((hx + 2, hy - 3, hx + 2, hy - 1), fill=rgba((150, 24, 20)))
        draw.point((hx + 15, hy - 2), fill=rgba(hide[3]))
        # Two great horns sweeping back off the skull, then hooking forward
        horn = 0.85 if pose == 'roar' else 1.0
        for bx, by, angle, length, color, shadow in ((hx + 1, hy - 6, -1.75, 13, bone_shade, darker(bone_shade, 0.7)),
                                                     (hx - 6, hy - 5, -2.25, 18, bone, bone_shade)):
            claw(draw, (bx, by), angle, length * horn, color, shadow, width=2.0, curl=1.5)


    def draw_near_arm():
        nonlocal draw
        # The near arm: long, with three hooked claws as long as a man's forearm
        near_arm = {'stand': [(shoulder[0] + 4, shoulder[1] + 6), (74, 50), (84, 60)],
                    'lunge': [(shoulder[0] + 4, shoulder[1] + 6), (74, 60), (84, 64)],
                    'roar': [(shoulder[0] + 4, shoulder[1] + 6), (70, 56), (81, 53)],
                    'prowl': [(shoulder[0] + 4, shoulder[1] + 8), (78, 62), (86, 72)]}[pose]
        layer(lambda d: limb(d, near_arm, (8, 6, 4)), hide, inner=True)
        draw = ImageDraw.Draw(cell)
        # The elbow: a knob of bone and a crease where the forearm bends
        (sx0, sy0), (ex, ey), (wx, wy) = near_arm
        draw.ellipse((ex - 3, ey - 3, ex + 3, ey + 3), fill=rgba(hide[2]))
        draw.ellipse((ex - 2, ey - 3, ex + 1, ey), fill=rgba(hide[0]))
        fx, fy = (ex + wx) / 2, (ey + wy) / 2
        draw.line([(ex, ey - 4), (fx, fy - 4)], fill=rgba(hide[0]))       # light along the forearm
        draw.polygon([(wx - 3, wy - 2), (wx + 2, wy - 5), (wx + 3, wy - 1)], fill=rgba(bone_shade))   # a spur at the wrist
        for arm, color, shadow in ((far_arm, bone_shade, darker(bone_shade, 0.8)), (near_arm, bone, bone_shade)):
            (ex, ey), (wx, wy) = arm[-2], arm[-1]
            angle = math.atan2(wy - ey, wx - ex)
            for spread in (-0.45, 0, 0.45):
                claw(draw, (wx, wy), angle + spread, 13, color, shadow)


    # Prowling, the head hangs low in front of the arm
    if pose == 'prowl':
        draw_near_arm()
        draw_head()
    else:
        draw_head()
        draw_near_arm()

    # A little darker toward the feet, away from the sky
    px = cell.load()
    for y in range(78, size):
        for x in range(size):
            if px[x, y][3] and BAYER4[(y % 4) * 4 + x % 4] < (y - 78) * 0.8:
                px[x, y] = rgba(darker(px[x, y][:3], 0.85))

    # Nudge it all left, clear of the right edge, then outline it
    shifted = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    shifted.alpha_composite(cell.crop((2, 0, size, size)), (0, 0))
    cell = shifted
    hx, hy = head[0] - 2, head[1]
    outline(cell, (0, 0, size, size))

    # The eye again, on its own, to glow in the dark
    glow = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.rectangle((hx - 1, hy - 4, hx + 4, hy), fill=(120, 60, 10, 255))
    gdraw.rectangle((hx, hy - 3, hx + 3, hy - 1), fill=(255, 190, 60, 255))
    gdraw.point((hx + 1, hy - 2), fill=(255, 240, 170, 255))
    return cell, glow


def make_deathclaw():
    size = DEATHCLAW_SIZE
    image = Image.new('RGBA', (size, size * len(DEATHCLAW_POSES)), (0, 0, 0, 0))
    lights = Image.new('RGBA', image.size, (0, 0, 0, 0))
    for frame, pose in enumerate(DEATHCLAW_POSES):
        cell, glow = draw_deathclaw(pose)
        image.alpha_composite(cell, (0, frame * size))
        lights.alpha_composite(glow, (0, frame * size))
    image.save(os.path.join(IMG_OUT, 'deathclaw_hd.png'))
    lights.save(os.path.join(IMG_OUT, 'deathclaw_hd_lights.png'))


# ---- Mr. Handy: a chrome robot butler, for event pictures ------------------------------

HANDY_SIZE = 88
HANDY_POSES = ('hover', 'attack', 'broken', 'serve')
CHROME = ((252, 252, 246), (224, 228, 226), (192, 198, 200), (156, 162, 168), (120, 126, 134), (88, 92, 102), (60, 62, 72))
SKY_TINT = (176, 204, 222)
GROUND_TINT = (178, 150, 112)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def chrome_sphere(image, cx, cy, r, palette=CHROME, reflect=True, ry=None, bottom=None, mask=None):
    """A shiny metal ball: bright where it faces the light (up and left), a hard highlight,
    the sky reflected in its upper half and the warm desert in its lower half."""
    px = image.load()
    ry = ry or r
    light = (-0.55, -0.65, 0.52)
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        if bottom is not None and y > bottom:
            continue
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            nx, ny = (x + 0.5 - cx) / r, (y + 0.5 - cy) / ry
            if mask is not None and 0 <= x < image.width and 0 <= y < image.height:
                mask.putpixel((x, y), 255) if nx * nx + ny * ny <= 1 else None
            d = nx * nx + ny * ny
            if d > 1 or not (0 <= x < image.width and 0 <= y < image.height):
                continue
            nz = math.sqrt(1 - d)
            diffuse = max(0, nx * light[0] + ny * light[1] + nz * light[2])
            spec = max(0, (nx * light[0] + ny * light[1] + nz * light[2]) * 2 * nz - light[2]) ** 12
            level = diffuse * 0.8 + spec * 1.4 + 0.1
            # Dither between the palette's steps
            steps = len(palette) - 1
            pos = (1 - min(level, 1)) * steps
            index = int(pos)
            frac = pos - index
            # Mostly solid bands, dithered only close to each step, like polished metal
            if frac > 0.72 or (frac > 0.5 and BAYER4[(y % 4) * 4 + x % 4] < (frac - 0.5) * 70):
                index += 1
            color = palette[min(index, steps)]
            if reflect:
                if ny > 0.28 and d > 0.15:
                    color = mix(color, GROUND_TINT, 0.35)          # desert below
                elif ny < -0.1 and nx > -0.2:
                    color = mix(color, SKY_TINT, 0.22)             # sky above
                if 0.2 < ny < 0.28:
                    color = mix(color, (60, 58, 60), 0.45)         # the horizon line
            px[x, y] = rgba(color)


# Painted metal, a little green, as Mr. Handys are in the later games
HANDY_BODY = ((230, 234, 218), (202, 210, 194), (174, 184, 170), (146, 156, 146), (118, 126, 120), (88, 96, 94), (60, 66, 68))
HANDY_ARM = ((196, 202, 190), (152, 160, 152), (112, 120, 116), (74, 80, 80))
HANDY_CAP = ((236, 230, 204), (208, 200, 172), (174, 166, 140), (134, 128, 108), (100, 96, 84))


def draw_mr_handy(pose):
    size = HANDY_SIZE
    cell = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    glow = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    cx, cy = 44, 31                                 # the middle of the dome
    tilt = math.radians(-16) if pose == 'broken' else 0

    def at(dx, dy):
        """A point on the robot, relative to the dome's middle, turned with its tilt."""
        c, s_ = math.cos(tilt), math.sin(tilt)
        return (cx + dx * c - dy * s_, cy + dx * s_ + dy * c)

    arm_dark = tuple(darker(c, 0.72) for c in HANDY_ARM)

    def tube(points, radii, palette):
        mask = Image.new('L', (size, size), 0)
        limb(ImageDraw.Draw(mask), points, radii)
        cell.alpha_composite(shade_part(mask, palette, scales=False))

    def bolt(p, dark=False):
        d = ImageDraw.Draw(cell)
        x, y = p
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=rgba((40, 44, 46) if not dark else (30, 32, 34)))
        d.point((x - 1, y - 1), fill=rgba((150, 158, 152) if not dark else (100, 106, 102)))

    def arm(points, palette, dark=False):
        """A long jointed arm: straight bolted segments, a bolt at every joint."""
        for p0, p1 in zip(points, points[1:]):
            tube([p0, p1], (2.4, 2.1), palette)
        for p in points[1:-1]:
            bolt(p, dark)

    draw = ImageDraw.Draw(cell)

    # The middle arm, behind: a pincer hanging down and back
    middle = [at(-2, 16), at(-8, 26), at(-12, 36), at(-8, 44)]
    arm(middle, arm_dark, dark=True)
    px_, py_ = middle[-1]
    for side in (-1, 1):
        draw.line([(px_, py_), (px_ + side * 3, py_ + 4), (px_ + side * 1, py_ + 7)], fill=rgba(arm_dark[1]), width=2)

    # The thruster: a banded stem down the middle, and its flame
    top, foot = at(0, 16), at(0, 36)
    tube([top, foot], (3.2, 2.6), HANDY_ARM)
    for t in (0.3, 0.55, 0.8):
        x, y = top[0] + (foot[0] - top[0]) * t, top[1] + (foot[1] - top[1]) * t
        draw.line([(x - 3, y), (x + 3, y)], fill=rgba(HANDY_ARM[3]))
    fx, fy = foot
    draw.polygon([(fx - 3, fy - 1), (fx + 3, fy - 1), (fx + 4, fy + 3), (fx - 4, fy + 3)], fill=rgba(HANDY_BODY[5]))
    flame = {'hover': 10, 'attack': 11, 'broken': 4, 'serve': 9}[pose]
    for length, half, color in ((flame, 3.5, (236, 110, 40)), (flame * 0.7, 2.4, (255, 176, 60)), (flame * 0.4, 1.2, (255, 244, 190))):
        for g in (draw, gdraw):
            g.polygon([(fx - half, fy + 3), (fx + half, fy + 3), (fx + 0.5, fy + 3 + length)], fill=rgba(color))
    if pose == 'broken':
        for i in range(3):
            for g in (draw, gdraw):
                g.point((fx - 3 + i * 3, fy + 7 + (i % 2) * 2), fill=rgba((255, 170, 60)))

    # The left arm: the flamer, curling up with its nozzle out, or reaching forward to fire
    if pose == 'attack':
        left = [at(-9, 13), at(-12, 24), at(-2, 32), at(10, 32)]
        nozzle = (left[-1], (left[-1][0] + 10, left[-1][1] - 1))
    else:
        left = [at(-9, 13), at(-19, 21), at(-24, 32), at(-30, 34)]
        nozzle = (left[-1], (left[-1][0] - 3, left[-1][1] - 11))
    arm(left, HANDY_ARM)
    (n0x, n0y), (n1x, n1y) = nozzle
    def along(t):
        return (n0x + (n1x - n0x) * t, n0y + (n1y - n0y) * t)
    tube([along(0), along(1)], (2.0, 1.6), tuple(darker(c, 0.6) for c in HANDY_ARM))      # the dark barrel
    tube([along(0.05), along(0.5)], (2.6, 2.6), ((255, 236, 120), (236, 200, 50), (196, 150, 30), (150, 110, 24)))  # the fuel canister
    r0 = along(0.58)
    draw.ellipse((r0[0] - 2, r0[1] - 2, r0[0] + 2, r0[1] + 2), fill=rgba((190, 50, 40)))   # a red valve
    draw.point((r0[0] - 1, r0[1] - 1), fill=rgba((240, 110, 90)))
    if pose == 'attack':
        for length, half, color in ((13, 5, (214, 70, 36)), (9, 3.4, (250, 150, 50)), (5, 1.8, (255, 236, 170))):
            pts = [(n1x + 1, n1y - 1)]
            for i in range(1, 6):
                t = i / 5
                pts.append((n1x + 1 + length * t, n1y - half * math.sin(t * math.pi * 0.8) - t * 2))
            pts.append((n1x + 3 + length, n1y - 3))
            for i in range(5, 0, -1):
                t = i / 5
                pts.append((n1x + 1 + length * t, n1y + half * math.sin(t * math.pi * 0.8) * 0.8 - t * 2))
            for g in (draw, gdraw):
                g.polygon(pts, fill=rgba(color))
    else:
        for g in (draw, gdraw):
            g.point((n1x, n1y - 2), fill=rgba((120, 180, 255)))                       # pilot light

    # The right arm: the buzz saw, held out, raised to strike, hanging limp, or carrying a tray
    right = {'attack': [at(9, 13), at(20, 12), at(26, 2), at(28, -8)],
             'broken': [at(9, 13), at(16, 24), at(18, 34), at(20, 42)],
             'serve': [at(9, 13), at(18, 20), at(24, 12), at(30, 12)]}.get(pose, [at(9, 13), at(19, 21), at(24, 32), at(30, 30)])
    arm(right, HANDY_ARM)

    # The dome: an egg of painted metal, cut off at the bottom by a bolted collar
    body = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    chrome_sphere(body, cx, cy, 14, HANDY_BODY, reflect=False, ry=15, bottom=cy + 9)
    if tilt:
        body = body.rotate(math.degrees(-tilt), resample=Image.NEAREST, center=(cx, cy))
    cell.alpha_composite(body)
    draw = ImageDraw.Draw(cell)
    # A seam over the top, and the dark sensor panel on the front
    seam = [at(math.sin(a) * 4 - 1, -math.cos(a) * 15) for a in [i / 10 * 1.6 for i in range(11)]]
    draw.line(seam, fill=rgba(HANDY_BODY[4]))
    panel = [at(4, -9), at(9, -7), at(9, 7), at(4, 8)]
    draw.polygon(panel, fill=rgba((58, 66, 70)))
    draw.line([panel[0], panel[3]], fill=rgba(HANDY_BODY[2]))
    draw.line([at(6, -6), at(6, 4)], fill=rgba((96, 108, 112)))
    if pose == 'broken':
        # A dent with a scorched lip, and scratches through the paint
        dx_, dy_ = at(-6, 0)
        draw.arc((dx_ - 4, dy_ - 2, dx_ + 4, dy_ + 3), 190, 290, fill=rgba(HANDY_BODY[5]))
        draw.arc((dx_ - 4, dy_ - 2, dx_ + 4, dy_ + 3), 20, 100, fill=rgba(HANDY_BODY[1]))
        for x, y in ((dx_ + 3, dy_ - 2), (dx_ + 4, dy_ - 1), (dx_ - 2, dy_ + 4)):
            draw.point((x, y), fill=rgba((122, 88, 60)))                                        # rust
        for i in range(3):
            draw.line([at(-10 + i * 2, -8 + i), at(-3 + i * 2, -11 + i)], fill=rgba(HANDY_BODY[4]))
    # The collar: a wide band with a lit top edge and a ring of bolts
    ring = [at(-14, 8), at(14, 8), at(14, 12), at(-14, 12)]
    draw.polygon(ring, fill=rgba(HANDY_ARM[1]))
    draw.line([ring[0], ring[1]], fill=rgba(HANDY_ARM[0]))
    draw.line([ring[3], ring[2]], fill=rgba(HANDY_ARM[3]))
    for bx in range(-11, 13, 5):
        x, y = at(bx, 10)
        draw.rectangle((x - 1, y - 1, x, y), fill=rgba((40, 44, 46)))
    # Under the collar, a dark cone where the arms and thruster hang from
    draw.polygon([at(-10, 12), at(10, 12), at(5, 16), at(-5, 16)], fill=rgba(HANDY_BODY[6]))
    for p in (at(-9, 13), at(9, 13), at(0, 15)):
        bolt(p)

    # Three eyes in hooded pods: one on top, one out either side on a short stalk
    pods = [(at(0, -20), at(0, -14), 0), (at(-20, -12), at(-11, -9), -1), (at(20, -12), at(11, -9), 1)]
    for n, (pod, root, side) in enumerate(pods):
        bent = pose == 'broken' and n == 2
        if bent:
            pod = (pod[0] + 2, pod[1] + 6)
        tube([root, pod], (2.4, 2.0), HANDY_ARM)
        px_, py_ = pod
        # The hood: a rounded cap over the lens
        hood = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        chrome_sphere(hood, px_, py_ - 1, 6, HANDY_CAP, reflect=False, ry=5, bottom=int(py_ + 1))
        cell.alpha_composite(hood)
        draw = ImageDraw.Draw(cell)
        draw.line([(px_ - 6, py_ + 1), (px_ + 6, py_ + 1)], fill=rgba(HANDY_CAP[4]))
        # The lens, under the hood, looking ahead (a little to the right)
        lx, ly = px_ + 1 + side, py_ + 3
        lx, ly = int(lx), int(ly)
        draw.ellipse((lx - 4, ly - 3, lx + 3, ly + 4), fill=rgba((52, 56, 60)))             # the lens housing
        draw.ellipse((lx - 3, ly - 2, lx + 2, ly + 3), fill=rgba((150, 176, 186)))          # glass
        draw.rectangle((lx - 2, ly - 1, lx + 1, ly + 2), fill=rgba((110, 136, 150)))
        look = 1 if not bent else -2
        draw.rectangle((lx - 1 + look, ly, lx + look, ly + 1), fill=rgba((24, 26, 32)))   # the pupil
        draw.point((lx - 2, ly - 1), fill=rgba((250, 252, 255)))                           # a glint
        if pose == 'broken' and n == 0:
            draw.line([(lx - 2, ly - 2), (lx, ly), (lx - 1, ly + 2)], fill=rgba((50, 52, 58)))
            draw.line([(lx, ly), (lx + 2, ly - 1)], fill=rgba((80, 84, 90)))

    # What the right hand holds
    sx_, sy_ = right[-1]
    if pose == 'serve':
        draw.line([(sx_ - 6, sy_ - 1), (sx_ + 7, sy_ - 1)], fill=rgba(HANDY_BODY[1]), width=2)
        draw.line([(sx_ - 6, sy_), (sx_ + 7, sy_)], fill=rgba(HANDY_BODY[5]))
        gx = sx_ + 1
        draw.polygon([(gx - 3, sy_ - 9), (gx + 3, sy_ - 9), (gx, sy_ - 5)], fill=(200, 230, 240, 200))
        draw.line([(gx - 2, sy_ - 8), (gx + 2, sy_ - 8)], fill=rgba((230, 120, 70)))
        draw.line([(gx, sy_ - 5), (gx, sy_ - 2)], fill=(210, 230, 240, 255))
        draw.point((gx + 3, sy_ - 10), fill=rgba((120, 190, 60)))
    else:
        saw_r = 6.5
        for i in range(16):
            a = i / 16 * math.pi * 2 + (0.2 if pose == 'attack' else 0)
            draw.polygon([(sx_ + math.cos(a) * (saw_r - 1), sy_ + math.sin(a) * (saw_r - 1)),
                          (sx_ + math.cos(a + 0.2) * (saw_r + 1.6), sy_ + math.sin(a + 0.2) * (saw_r + 1.6)),
                          (sx_ + math.cos(a + 0.35) * (saw_r - 1), sy_ + math.sin(a + 0.35) * (saw_r - 1))], fill=rgba(HANDY_ARM[1]))
        chrome_sphere(cell, sx_, sy_, saw_r, ((240, 240, 236), (206, 210, 206), (170, 176, 174), (132, 138, 140)), reflect=False)
        draw = ImageDraw.Draw(cell)
        draw.ellipse((sx_ - 2, sy_ - 2, sx_ + 2, sy_ + 2), fill=rgba(HANDY_BODY[5]))
        draw.point((sx_, sy_), fill=rgba(HANDY_BODY[1]))
        if pose == 'attack':
            draw.arc((sx_ - saw_r - 2, sy_ - saw_r - 2, sx_ + saw_r + 2, sy_ + saw_r + 2), 200, 300, fill=rgba((255, 255, 240)))
            draw.arc((sx_ - saw_r - 2, sy_ - saw_r - 2, sx_ + saw_r + 2, sy_ + saw_r + 2), 20, 110, fill=rgba((255, 255, 240)))

    outline(cell, (0, 0, size, size))

    if pose == 'broken':
        for x, y in ((62, 19), (66, 15), (64, 23), (69, 20), (60, 14)):
            for g in (draw, gdraw):
                g.point((x, y), fill=(255, 230, 120, 255))
        for i, (x, y) in enumerate(((64, 13), (66, 8))):
            draw.ellipse((x - 2 - i, y - 2, x + 2 + i, y + 2), fill=(150, 146, 150, 140 - i * 40))
    return cell, glow


def make_mr_handy():
    size = HANDY_SIZE
    image = Image.new('RGBA', (size, size * len(HANDY_POSES)), (0, 0, 0, 0))
    lights = Image.new('RGBA', image.size, (0, 0, 0, 0))
    for frame, pose in enumerate(HANDY_POSES):
        cell, glow = draw_mr_handy(pose)
        image.alpha_composite(cell, (0, frame * size))
        lights.alpha_composite(glow, (0, frame * size))
    image.save(os.path.join(IMG_OUT, 'mrhandy_hd.png'))
    lights.save(os.path.join(IMG_OUT, 'mrhandy_hd_lights.png'))


# ---- The Securitron: a New Vegas police robot, for event pictures ---------------------

SECURITRON_W, SECURITRON_H = 88, 96
SECURITRON_POSES = ('stand', 'attack', 'wave')
TRON_BLUE = ((150, 180, 204), (104, 136, 166), (72, 98, 128), (46, 64, 90))
TRON_ARM = ((136, 110, 122), (100, 78, 92), (72, 54, 66), (48, 36, 46))


def draw_securitron(pose):
    w, h = SECURITRON_W, SECURITRON_H
    cell = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    cx = 44
    angry = pose == 'attack'

    def part(shape, palette):
        mask = Image.new('L', (w, h), 0)
        shape(ImageDraw.Draw(mask))
        cell.alpha_composite(shade_part(mask, palette, scales=False))

    def ribbed_arm(points, radius):
        """A long segmented arm: a tube with dark rings along it."""
        part(lambda d: limb(d, points, [radius] * len(points)), TRON_ARM)
        draw = ImageDraw.Draw(cell)
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            length = math.hypot(x1 - x0, y1 - y0)
            nx, ny = -(y1 - y0) / length, (x1 - x0) / length
            for t in [i / length for i in range(3, int(length), 3)]:
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                draw.line([(x - nx * radius, y - ny * radius), (x + nx * radius, y + ny * radius)], fill=rgba(TRON_ARM[3]))
        for x, y in points[1:-1]:
            draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=rgba((58, 60, 66)))              # elbow joints
            draw.point((x - 1, y - 1), fill=rgba((140, 144, 150)))

    def claw_hand(x, y, light):
        draw = ImageDraw.Draw(cell)
        draw.rectangle((x - 4, y - 4, x + 4, y + 2), fill=rgba((70, 86, 110)))                # the wrist
        draw.line([(x - 4, y - 4), (x + 4, y - 4)], fill=rgba(TRON_BLUE[0]))
        draw.point((x - 2, y - 1), fill=rgba(light))
        gdraw.point((x - 2, y - 1), fill=rgba(light))
        for dx, curl in ((-4, -1), (0, 0), (4, 1)):                                           # three fingers
            draw.line([(x + dx, y + 2), (x + dx + curl, y + 6), (x + dx, y + 9)], fill=rgba((60, 62, 70)), width=2)

    # The wheel and the column up to the head
    draw = ImageDraw.Draw(cell)
    wy = h - 12
    draw.ellipse((cx - 11, wy - 11, cx + 11, wy + 11), fill=rgba((40, 40, 44)))
    draw.ellipse((cx - 11, wy - 11, cx + 11, wy + 11), outline=rgba((70, 70, 76)))
    draw.arc((cx - 11, wy - 11, cx + 11, wy + 11), 200, 250, fill=rgba((120, 120, 124)))
    for i in range(0, 360, 30):                                                               # tread
        a = math.radians(i)
        draw.point((cx + math.cos(a) * 10, wy + math.sin(a) * 10), fill=rgba((24, 24, 28)))
    chrome_sphere(cell, cx, wy, 5, ((200, 204, 210), (150, 156, 164), (104, 110, 120), (70, 74, 84)), reflect=False)
    draw = ImageDraw.Draw(cell)
    draw.rectangle((cx - 12, wy - 3, cx - 9, wy + 3), fill=rgba((66, 82, 104)))               # the fork
    draw.rectangle((cx + 9, wy - 3, cx + 12, wy + 3), fill=rgba((52, 66, 86)))
    part(lambda d: d.rectangle((cx - 3, 44, cx + 3, wy - 4), fill=255), TRON_BLUE)            # the column
    part(lambda d: d.rounded_rectangle((cx - 12, 46, cx + 12, 54), 3, fill=255), TRON_BLUE)   # the chest
    draw = ImageDraw.Draw(cell)
    for x in (cx - 7, cx - 3, cx + 1, cx + 5):                                                # indicator lights
        color = ((230, 60, 50), (240, 200, 70), (80, 200, 100), (90, 160, 230))[(x // 4) % 4]
        draw.point((x, 50), fill=rgba(color))
        gdraw.point((x, 50), fill=rgba(color))

    # The arms, hanging down to claws, raised to fight, or one lifted in a wave
    left = {'stand': [(cx - 26, 30), (cx - 30, 50), (cx - 28, 70)],
            'attack': [(cx - 26, 30), (cx - 34, 22), (cx - 35, 14)],
            'wave': [(cx - 26, 30), (cx - 30, 50), (cx - 28, 70)]}[pose]
    right = {'stand': [(cx + 26, 30), (cx + 30, 50), (cx + 28, 70)],
             'attack': [(cx + 26, 30), (cx + 34, 22), (cx + 35, 14)],
             'wave': [(cx + 26, 30), (cx + 36, 20), (cx + 35, 13)]}[pose]
    for arm in (left, right):
        ribbed_arm(arm, 2.6)
        x, y = arm[-1]
        claw_hand(x, y + (0 if y > 40 else -6), (230, 60, 50) if arm is left else (90, 160, 230))

    # The head: a wide box with glass weapon pods at either end and a screen in the middle
    part(lambda d: d.rounded_rectangle((cx - 22, 18, cx + 22, 44), 4, fill=255), TRON_BLUE)
    for side in (-1, 1):
        px_ = cx + side * 28
        part(lambda d, px_=px_: d.rounded_rectangle((px_ - 8, 20, px_ + 8, 40), 3, fill=255), TRON_BLUE)
        draw = ImageDraw.Draw(cell)
        draw.rounded_rectangle((px_ - 5, 23, px_ + 5, 37), 2, fill=rgba((70, 110, 120)))       # the pod's glass
        draw.line([(px_ - 3, 25), (px_ + 1, 33)], fill=rgba((170, 214, 220)))
        draw.line([(px_ - 1, 25), (px_ + 3, 33)], fill=rgba((120, 170, 180)))
        if angry:
            draw.ellipse((px_ - 2, 29, px_ + 2, 33), fill=rgba((255, 150, 60)))               # weapons hot
            gdraw.ellipse((px_ - 3, 28, px_ + 3, 34), fill=(255, 150, 60, 255))
    draw = ImageDraw.Draw(cell)
    for x in range(cx - 20, cx + 21, 4):                                                     # vent slots
        draw.line([(x, 41), (x, 43)], fill=rgba(TRON_BLUE[3]))
    draw.line([(cx, 18), (cx, 8)], fill=rgba((80, 84, 92)))                                  # the antenna
    draw.ellipse((cx - 2, 5, cx + 2, 9), fill=rgba((230, 60, 50)))
    gdraw.ellipse((cx - 2, 5, cx + 2, 9), fill=(255, 90, 70, 255))

    # The screen, with a police face on it (red and scowling when it attacks)
    sx0, sy0, sx1, sy1 = cx - 11, 22, cx + 11, 40
    screen = (70, 190, 90) if not angry else (200, 60, 50)
    dark = (30, 90, 40) if not angry else (90, 20, 20)
    bright = (200, 255, 200) if not angry else (255, 200, 180)
    draw.rectangle((sx0 - 2, sy0 - 2, sx1 + 2, sy1 + 2), fill=rgba((34, 36, 40)))
    draw.rectangle((sx0, sy0, sx1, sy1), fill=rgba(screen))
    gdraw.rectangle((sx0, sy0, sx1, sy1), fill=rgba(screen))
    fx = cx
    draw.rectangle((fx - 6, 28, fx + 6, 38), fill=rgba(dark))                                # the face
    draw.polygon([(fx - 8, 28), (fx + 8, 28), (fx + 6, 24), (fx - 6, 24)], fill=rgba(dark))  # the cap
    draw.line([(fx - 8, 28), (fx + 8, 28)], fill=rgba(bright))
    draw.point((fx, 25), fill=rgba(bright))                                                  # the badge
    ey = 31
    if angry:
        draw.line([(fx - 5, ey - 1), (fx - 2, ey)], fill=rgba(bright))
        draw.line([(fx + 5, ey - 1), (fx + 2, ey)], fill=rgba(bright))
        draw.line([(fx - 3, 36), (fx + 3, 36)], fill=rgba(bright))
    else:
        draw.rectangle((fx - 4, ey, fx - 3, ey + 1), fill=rgba(bright))
        draw.rectangle((fx + 3, ey, fx + 4, ey + 1), fill=rgba(bright))
        draw.line([(fx - 3, 35), (fx - 1, 36), (fx + 1, 36), (fx + 3, 35)], fill=rgba(bright))
    for y in range(sy0, sy1 + 1, 2):                                                         # scanlines
        for x in range(sx0, sx1 + 1):
            r, g, b, a = cell.getpixel((x, y))
            cell.putpixel((x, y), (int(r * 0.82), int(g * 0.82), int(b * 0.82), a))
    draw.line([(sx0, sy0), (sx0 + 6, sy0)], fill=rgba((230, 255, 230) if not angry else (255, 220, 210)))  # glare

    outline(cell, (0, 0, w, h))
    return cell, glow


def make_securitron():
    w, h = SECURITRON_W, SECURITRON_H
    image = Image.new('RGBA', (w, h * len(SECURITRON_POSES)), (0, 0, 0, 0))
    lights = Image.new('RGBA', image.size, (0, 0, 0, 0))
    for frame, pose in enumerate(SECURITRON_POSES):
        cell, glow = draw_securitron(pose)
        image.alpha_composite(cell, (0, frame * h))
        lights.alpha_composite(glow, (0, frame * h))
    image.save(os.path.join(IMG_OUT, 'securitron_hd.png'))
    lights.save(os.path.join(IMG_OUT, 'securitron_hd_lights.png'))


# ---- Rim light --------------------------------------------------------------------------

def make_rims(name):
    """For each sheet, the edge pixels that catch a low light from the left, and from the
    right: the first pixel inside the outline on that side, and along the top."""
    sheet = Image.open(os.path.join(IMG_OUT, name + '.png')).convert('RGBA')
    px = sheet.load()
    width, height = sheet.size
    warm = (255, 204, 140, 255)

    def open_at(x, y):
        return not (0 <= x < width and 0 <= y < height) or px[x, y][3] in (0, OUTLINE_ALPHA) or px[x, y] == OUTLINE

    for side, dx in (('l', -1), ('r', 1)):
        rim = Image.new('RGBA', sheet.size, (0, 0, 0, 0))
        out = rim.load()
        for y in range(height):
            for x in range(width):
                if open_at(x, y):
                    continue
                if open_at(x + dx, y) or open_at(x + dx, y - 1) and open_at(x, y - 1):
                    out[x, y] = warm
        rim.save(os.path.join(IMG_OUT, f'{name}_rim_{side}.png'))


def make_brahmin_rims():
    """Rim light for the brahmin and their loads, worked out together: a load is drawn on
    the brahmin, so only edges open to the sky count, and the brahmin's back under the pack
    (the same for every load) never lights up."""
    body = Image.open(os.path.join(IMG_OUT, 'brahmin_hd.png')).convert('RGBA')
    loads = Image.open(os.path.join(IMG_OUT, 'brahmin_loads_hd.png')).convert('RGBA')
    bpx, lpx = body.load(), loads.load()
    w, frame_h = BRAHMIN_W, BRAHMIN_H
    warm = (255, 204, 140, 255)
    count = len(BRAHMIN_LOADS)

    def solid(p, x, y):
        return p[x, y][3] > 0 and p[x, y] != OUTLINE

    for side, dx in (('l', -1), ('r', 1)):
        body_rim = Image.new('RGBA', body.size, (0, 0, 0, 0))
        load_rim = Image.new('RGBA', loads.size, (0, 0, 0, 0))
        brp, lrp = body_rim.load(), load_rim.load()
        for frame in range(BRAHMIN_FRAMES * len(BRAHMIN_HIDES)):
            oy = frame * frame_h
            pose_frame = frame % BRAHMIN_FRAMES
            for y in range(frame_h):
                for x in range(w):
                    covered_by_all = all(loads.getpixel((x, (n * BRAHMIN_FRAMES + pose_frame) * frame_h + y))[3] for n in range(count))

                    def open_(p, px_, py_, load_oy=None):
                        if not (0 <= px_ < w and 0 <= py_ < frame_h):
                            return True
                        if bpx[px_, oy + py_][3] and bpx[px_, oy + py_] != OUTLINE:
                            return False
                        if load_oy is not None and lpx[px_, load_oy + py_][3] and lpx[px_, load_oy + py_] != OUTLINE:
                            return False
                        return True

                    # The brahmin itself: its outer edges, but not under the pack
                    if solid(bpx, x, oy + y) and not covered_by_all:
                        if open_(bpx, x + dx, y) or open_(bpx, x + dx, y - 1) and open_(bpx, x, y - 1):
                            brp[x, oy + y] = warm
                    # Each load (once, against the first hide): only edges with nothing behind them
                    if frame >= BRAHMIN_FRAMES:
                        continue
                    for n in range(count):
                        loy = (n * BRAHMIN_FRAMES + pose_frame) * frame_h
                        if not solid(lpx, x, loy + y):
                            continue
                        if open_(lpx, x + dx, y, loy) or open_(lpx, x + dx, y - 1, loy) and open_(lpx, x, y - 1, loy):
                            lrp[x, loy + y] = warm
        body_rim.save(os.path.join(IMG_OUT, f'brahmin_hd_rim_{side}.png'))
        load_rim.save(os.path.join(IMG_OUT, f'brahmin_loads_hd_rim_{side}.png'))


if __name__ == '__main__':
    os.makedirs(IMG_OUT, exist_ok=True)
    make_crew()
    make_extras()
    make_extras_sitting()
    make_wagon()
    make_rival_wagon()
    make_brahmin()
    make_brahmin_loads()
    make_fire()
    make_enemies()
    make_cover()
    make_creatures()
    make_sun_moon()
    make_deathclaw()
    make_mr_handy()
    make_securitron()
    for sheet in ('crew_hd', 'wagon_hd'):
        make_rims(sheet)
    make_brahmin_rims()
    print('Caravan art written to web/assets/img/')
