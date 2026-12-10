#!/usr/bin/env python3
"""
Draws the crew for the phone version, in the game's newer style: blocky figures with blank
faces, built from big shapes of clothing, with no outlines. Each material has three flat
tones (a lit edge on the left, shade down the right), and the game's lighting does the rest.

    crew_hd.png     32x64 frames, drawn at half size. For each crew member in crew.js order,
                    11 frames: 0-7 walking (seen from the side), 8 standing (turned toward
                    the viewer), 9 sitting, 10 aiming a rifle
    crew_hd_rim_l.png, crew_hd_rim_r.png
                    the edges that catch a low light from each side

Each person is a set of numbers (their build and colors) and a few small functions that add
what makes them theirs: a hat, a beard, a pack, a scarf.

It also redraws the other people on the road in the same style: the human frames of
extras_hd.png, extras_sit_hd.png and enemies_hd.png. Those sheets are first drawn by
make_caravan_art.py (which still draws the power armor, the dog and the super mutant), so
run this after it.

Run it from the project folder:   python3 tools/make_crew_art.py
"""
import math
import os

from PIL import Image, ImageDraw

IMG_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'img')
W, H = 32, 64
FLOOR = 61                           # the row their boot soles stand on
FRAMES = 11
BOOTS = (52, 42, 40)


def tones(base):
    """A color's lit edge, itself, and its shade (shadows lean a little blue)."""
    lit = tuple(min(int(v * 1.2 + 10), 255) for v in base)
    shade = (int(base[0] * 0.68), int(base[1] * 0.68), int(base[2] * 0.76))
    return lit, base, shade


def darker(color, amount=0.78):
    return tuple(int(v * amount) for v in color)


class Fig:
    """One frame being drawn."""

    def __init__(self):
        self.im = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    def shape(self, pts, color, split=None, flat=False, rect=False):
        """Fills a shape in three tones: its left edge lit, everything from `split` rightward
        in shade. flat: one tone only."""
        mask = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(mask)
        if rect:
            d.rectangle(pts, fill=255)
            xs = [pts[0], pts[2]]
        else:
            d.polygon([(round(x), round(y)) for x, y in pts], fill=255)
            xs = [p[0] for p in pts]
        if split is None:
            split = (min(xs) + max(xs)) / 2 + 2
        lit, base, shade = tones(color)
        px, mp = self.im.load(), mask.load()
        for y in range(H):
            row = [x for x in range(W) if mp[x, y]]
            for x in row:
                px[x, y] = (base if flat else lit if x == row[0] and len(row) > 2 else shade if x >= split else base) + (255,)

    def box(self, x0, y0, x1, y1, color, **how):
        self.shape((round(x0), round(y0), round(x1), round(y1)), color, rect=True, **how)

    def limb(self, a, b, width, color, **how):
        """A straight piece of arm or leg from a to b."""
        (ax, ay), (bx, by) = a, b
        length = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / length * width / 2, (bx - ax) / length * width / 2
        self.shape([(ax + nx, ay + ny), (ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny)], color, **how)

    def dot(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            self.im.putpixel((round(x), round(y)), tuple(color) + (255,))

    def clear(self, x, y):
        if 0 <= x < W and 0 <= y < H:
            self.im.putpixel((x, y), (0, 0, 0, 0))


# ---- The body, turned toward the viewer (standing) -------------------------------------

def front(f, s):
    cx = 15
    top, hw, hh = s['top'], s.get('hw', 8), s.get('hh', 9)
    sw, ww, lw, gap = s.get('sw', 13), s.get('ww', 10), s.get('lw', 4), s.get('gap', 2)
    neck = s.get('neck', 1)
    sh = top + hh + neck
    waist = s.get('waist', sh + 15)
    p = dict(cx=cx, sh=sh, waist=waist, top=top, hw=hw, hh=hh, sw=sw, ww=ww, view='front', dy=0)
    hx = cx - hw // 2 + s.get('turn', 1)
    p['head'] = (hx, top, hx + hw - 1, top + hh - 1)

    s.get('behind_front', lambda f, p: None)(f, p)

    for side in (-1, 1):
        x0 = cx + (gap // 2 if side > 0 else -gap // 2 - lw)
        inner = 1 if lw > 3 else 0                              # they narrow a little toward the ankle
        f.shape([(x0, waist), (x0 + lw - 1, waist), (x0 + lw - 1 - (inner if side < 0 else 0), FLOOR - 3), (x0 + (inner if side > 0 else 0), FLOOR - 3)],
                s['pants'], split=cx + 1 if side > 0 else 99)
        boot = s.get('boots', BOOTS)
        f.box(x0, FLOOR - 4, x0 + lw - 1, FLOOR - 3, darker(boot, 1.25), split=cx + 1 if side > 0 else 99)   # the boot's cuff
        f.box(x0 - (1 if side < 0 else 0), FLOOR - 2, x0 + lw - 1 + (1 if side > 0 else 0), FLOOR, boot, flat=True)
        f.dot(x0 - (1 if side < 0 else 0), FLOOR - 2, darker(boot, 1.5))
    f.shape([(cx - sw // 2, sh), (cx + sw - sw // 2, sh), (cx + ww - ww // 2, waist), (cx - ww // 2, waist)], s['shirt'], split=cx + 2)
    if s.get('hem'):
        hemw = s.get('hemw', ww + 4)
        f.shape([(cx - ww // 2, waist - 1), (cx + ww - ww // 2, waist - 1), (cx + hemw - hemw // 2, s['hem']), (cx - hemw // 2, s['hem'])],
                s.get('coat', s['shirt']), split=cx + 2)
        f.box(cx - hemw // 2 + 1, s['hem'], cx + hemw - hemw // 2 - 1, s['hem'], tones(s.get('coat', s['shirt']))[2], flat=True)   # the hem, turned under
    f.box(cx - hw // 2 + 2, sh, cx + hw // 2 - 1, sh, tones(s['shirt'])[2], flat=True)                     # the shadow under the chin
    if s.get('arms', True):
        reach = s.get('sleeve', waist - sh + 2)
        whole = waist - sh + 2
        for side in (-1, 1):
            x0 = cx - sw // 2 - 2 if side < 0 else cx + sw - sw // 2
            split = 99 if side < 0 else x0 + 1
            f.box(x0, sh + 1, x0 + 2, sh + reach, s.get('sleeves', s['shirt']), split=split)
            if reach < whole:
                f.box(x0, sh + reach + 1, x0 + 2, sh + whole, s['skin'], split=split)           # a bare forearm
            f.box(x0, sh + whole + 1, x0 + 2, sh + whole + 3, s['skin'], split=split)
            if reach >= whole:
                f.box(x0, sh + whole, x0 + 2, sh + whole, tones(s.get('sleeves', s['shirt']))[2], flat=True)     # a cuff
    f.box(cx - 1, sh - neck - 1, cx + 1, sh, tones(s['skin'])[2], flat=True)
    head(f, p, s)
    s.get('over_front', lambda f, p: None)(f, p)


def head(f, p, s):
    """A squarish head with its corners knocked off, and no face."""
    x0, y0, x1, y1 = p['head']
    f.box(x0, y0, x1, y1, s['skin'], split=x1 - 1)
    f.box(x0 + 1, y1, x1 - 1, y1, tones(s['skin'])[2], flat=True)                 # under the jaw
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        f.clear(x, y)


# ---- The body from the side (walking, sitting, aiming) ---------------------------------

def side(f, s, pose, phase=0.0):
    cx = 13
    top, hw, hh = s['top'], s.get('hw', 8), s.get('hh', 9)
    lw, neck = s.get('lw', 4), s.get('neck', 1)
    tw = s.get('tw', 8)                                    # how deep the chest is, seen side on
    sh = top + hh + neck
    waist = s.get('waist', sh + 15)
    leg = FLOOR - 2 - waist
    swing = math.sin(phase * 2 * math.pi) * 0.34 if pose == 'walk' else 0.1 if pose == 'aim' else 0
    # The body drops as the legs spread, so the foot on the ground stays on the ground
    dy = round(leg * (1 - math.cos(swing))) if pose == 'walk' else 8 if pose == 'sit' else 0
    sh, waist, top = sh + dy, waist + dy, top + dy
    tx0, tx1 = cx - tw // 2, cx + tw - tw // 2 - 1
    hx = cx - hw // 2 + 2
    p = dict(cx=cx, sh=sh, waist=waist, top=top, hw=hw, hh=hh, tx0=tx0, tx1=tx1, view='side', pose=pose, dy=dy,
             head=(hx, top, hx + hw - 1, top + hh - 1), swing=swing, phase=phase)
    hip = (cx, waist)
    pants, far_pants = s['pants'], darker(s['pants'])
    boots = s.get('boots', BOOTS)

    def draw_leg(angle, bend, color):
        if pose == 'sit':
            knee = (hip[0] + 10, waist + 1)
            ankle = (knee[0], FLOOR - 2)
        else:
            knee = (hip[0] + math.sin(angle) * leg / 2, hip[1] + math.cos(angle) * leg / 2)
            ankle = (knee[0] + math.sin(angle - bend) * leg / 2, knee[1] + math.cos(angle - bend) * leg / 2)
        f.limb((hip[0], hip[1] - 1), knee, lw, color)
        f.limb(knee, ankle, lw, color)
        ax, ay = round(ankle[0]), min(round(ankle[1]), FLOOR - 2)
        f.box(ax - lw // 2, ay - 2, ax + lw // 2, ay - 1, darker(boots, 1.25), flat=True)
        f.box(ax - lw // 2, ay, ax + lw // 2 + 2, ay + 2, boots, flat=True)
        f.dot(ax + lw // 2 + 2, ay, darker(boots, 1.5))
        return knee

    def draw_arm(angle, color, hand=True, to=None):
        reach = s.get('sleeve', waist - sh + 2)
        whole = waist - sh + 2
        start = (cx, sh + 2)
        end = to or (start[0] + math.sin(angle) * whole, start[1] + math.cos(angle) * whole)
        part = reach / whole
        mid = (start[0] + (end[0] - start[0]) * part, start[1] + (end[1] - start[1]) * part)
        f.limb(start, mid, 3, color, flat=color != s.get('sleeves', s['shirt']))
        if part < 1:
            f.limb(mid, end, 3, s['skin'])
        if hand:
            f.box(round(end[0]) - 1, round(end[1]), round(end[0]) + 1, round(end[1]) + 2, s['skin'], flat=True)
        return end

    lift = math.cos(phase * 2 * math.pi) if pose == 'walk' else 0     # which leg is swinging forward
    sleeves = s.get('sleeves', s['shirt'])

    s.get('behind_side', lambda f, p: None)(f, p)
    draw_leg(-swing, 0.7 * max(-lift, 0), far_pants)
    if pose == 'aim':
        draw_arm(0, darker(sleeves), to=(cx + 10, sh + 4))
    elif pose == 'walk':
        draw_arm(swing * 0.9, darker(sleeves))
    knee = draw_leg(swing, 0.7 * max(lift, 0), pants)

    f.box(tx0, sh, tx1, waist, s['shirt'], split=cx + 2)
    if s.get('hem'):
        coat = s.get('coat', s['shirt'])
        drop = s['hem'] + dy - waist
        if pose == 'sit':
            f.shape([(tx0, waist - 1), (tx1, waist - 3), (knee[0] + 2, waist - 2), (knee[0] + 2, waist + min(drop, 9)), (tx0 + 1, waist + 5)], coat, split=cx + 6)
        else:
            # (a long coat swings with the stride, but only so far)
            back = cx - abs(swing) * drop * 0.55 - tw / 2 - 1
            fore = cx + abs(swing) * drop * 0.55 + tw / 2 + 1
            f.shape([(tx0, waist - 1), (tx1, waist - 1), (fore, s['hem'] + dy), (back, s['hem'] + dy)], coat, split=cx + 3)
            f.box(back + 1, s['hem'] + dy, fore - 1, s['hem'] + dy, tones(coat)[2], flat=True)
    f.box(cx - 1, sh - neck - 1, cx + 1, sh, tones(s['skin'])[2], flat=True)
    head(f, p, s)
    s.get('over_side', lambda f, p: None)(f, p)

    if pose == 'aim':
        if not s.get('unarmed'):
            f.box(cx - 3, sh + 2, cx + 17, sh + 3, (66, 62, 66), flat=True)            # the rifle, up to the shoulder
            f.box(cx - 4, sh + 2, cx + 1, sh + 5, (112, 78, 50), flat=True)
        draw_arm(0, sleeves, to=(cx + 6, sh + 5) if not s.get('unarmed') else (cx + 10, sh + 1))
    elif pose == 'sit':
        draw_arm(0, sleeves, to=(cx + 7, waist - 2))
    else:
        draw_arm(-swing * 0.9, sleeves)


# ---- What makes each of them theirs ----------------------------------------------------

def hair_side(f, p, color, back=3, crown=2, down=0):
    """Hair seen from the side: over the crown and down the back of the head."""
    x0, y0, x1, y1 = p['head']
    f.box(x0, y0, x1 - 1, y0 + crown - 1, color, flat=True)
    f.box(x0, y0, x0 + back - 1, y1 - 1 + down, color, flat=True)
    f.clear(x0, y0)


def shine(f, x0, y, x1, color):
    """A streak of light across the top of someone's hair."""
    f.box(x0, y, x1, y, tones(color)[0], flat=True)


def pocket(f, x, y, color, w=2, h=2):
    f.box(x, y, x + w, y + h, darker(color, 0.84), flat=True)
    f.box(x, y, x + w, y, darker(color, 0.7), flat=True)


def belt(f, p, color=(64, 48, 40), buckle=(200, 172, 96)):
    if p['view'] == 'front':
        f.box(p['cx'] - p['ww'] // 2, p['waist'] - 1, p['cx'] + p['ww'] - p['ww'] // 2, p['waist'], color, flat=True)
        f.box(p['cx'], p['waist'] - 1, p['cx'] + 1, p['waist'], buckle, flat=True)
    else:
        f.box(p['tx0'], p['waist'] - 1, p['tx1'], p['waist'], color, flat=True)


def pack_side(f, p, color, height=16, depth=6, roll=None):
    f.box(p['tx0'] - depth, p['sh'] + 1, p['tx0'] - 1, p['sh'] + height, color, split=p['tx0'] - 2)
    if roll:
        f.box(p['tx0'] - depth - 1, p['sh'] - 3, p['tx0'] - 1, p['sh'], roll, split=p['tx0'] - 2)


def marlow():
    coat, trim, hat, vest = (150, 108, 70), (198, 162, 106), (118, 86, 58), (112, 60, 50)
    s = dict(top=8, skin=(214, 168, 130), shirt=coat, coat=coat, pants=(84, 72, 66), sw=14, ww=11, hem=51, hemw=16, tw=9)

    def hat_on(f, p):
        x0, y0, x1, y1 = p['head']
        wide = 5 if p['view'] == 'front' else 4
        f.box(x0 - wide, y0 + 1, x1 + wide + (2 if p['view'] == 'side' else 0), y0 + 2, darker(hat), flat=True)
        f.box(x0, y0 - 4, x1, y0, hat, split=x1 - 1)
        f.box(x0, y0, x1, y0, (60, 42, 34), flat=True)

    def behind_front(f, p):
        f.box(4, p['sh'] + 2, 8, p['sh'] + 18, (104, 100, 74))
        f.box(3, p['sh'] - 2, 9, p['sh'] + 1, (140, 124, 90))

    def over_front(f, p):
        cx, sh, waist = p['cx'], p['sh'], p['waist']
        f.box(cx - 1, sh + 1, cx + 2, waist - 2, vest, split=cx + 1)             # the duster hangs open on a red vest
        f.box(cx, waist, cx + 1, 51, darker(s['pants'], 0.9), flat=True)
        for y in range(sh + 1, 52):
            spread = 0 if y < waist else (y - waist) // 9
            f.dot(cx - 2 - spread, y, trim)
            f.dot(cx + 3 + spread, y, trim)
        belt(f, p)
        f.box(cx - 2, sh - 1, cx + 3, sh + 1, (170, 66, 54), split=cx + 2)       # neckerchief
        f.limb((cx - 6, waist + 2), (cx + 6, waist + 5), 2, (78, 56, 42), flat=True)         # a gun belt, slung low
        f.box(cx + 5, waist + 4, cx + 7, waist + 10, (70, 50, 40), split=cx + 7)              # and the holster
        f.dot(cx + 6, waist + 4, (170, 170, 176))
        for y in (sh + 5, sh + 9):
            f.dot(cx + 1, y, (210, 180, 110))                                                 # vest buttons
        hat_on(f, p)

    def behind_side(f, p):
        pack_side(f, p, (104, 100, 74), roll=(140, 124, 90))

    def over_side(f, p):
        f.box(p['tx1'], p['sh'] + 1, p['tx1'], p['waist'] - 2, vest, flat=True)
        f.box(p['tx1'] - 1, p['sh'], p['tx1'], p['sh'] + 1, (170, 66, 54), flat=True)
        if p['pose'] != 'sit':
            f.box(p['cx'] - 1, p['waist'] + 3, p['cx'] + 1, p['waist'] + 9, (70, 50, 40), split=p['cx'] + 1)   # the holster on his hip
            f.dot(p['cx'], p['waist'] + 3, (170, 170, 176))
        hair_side(f, p, (96, 70, 50), back=2, crown=1)
        hat_on(f, p)

    s.update(behind_front=behind_front, over_front=over_front, behind_side=behind_side, over_side=over_side)
    return s


def juno():
    hair, scarf = (40, 30, 30), (178, 62, 52)
    s = dict(top=10, skin=(168, 112, 78), shirt=(96, 120, 78), pants=(104, 92, 74), sw=11, ww=9, lw=3, tw=7, hw=8)

    def wraps(f, p):
        pass

    def behind_front(f, p):
        f.limb((6, p['sh'] - 4), (21, p['waist'] + 1), 2, (70, 66, 68), flat=True)       # rifle slung across her back
        f.box(5, p['sh'] - 6, 8, p['sh'] - 3, (112, 76, 48), flat=True)

    def over_front(f, p):
        cx, sh = p['cx'], p['sh']
        x0, y0, x1, y1 = p['head']
        belt(f, p, (70, 52, 40))
        f.box(x0, y0 - 1, x1, y0 + 1, hair, flat=True)
        shine(f, x0 + 1, y0 - 1, x0 + 3, hair)
        f.box(cx, sh + 3, cx + 1, p['waist'] - 2, (196, 176, 136), flat=True)                # the jacket open on a tan shirt
        f.box(cx - 5, p['waist'] + 1, cx - 3, p['waist'] + 4, (124, 96, 66), split=99)        # belt pouches
        f.box(cx + 3, p['waist'] + 1, cx + 5, p['waist'] + 4, (104, 80, 56), flat=True)
        for x in (cx - 4, cx + 1):
            f.box(x, p['waist'] + 9, x + 2, p['waist'] + 11, darker(s['pants'], 0.82), flat=True)   # patched knees
        f.box(x0, y0 + 1, x0, y1, hair, flat=True)
        f.shape([(x0, y1), (x0 - 2, y1 + 2), (x0 - 2, y1 + 9), (x0, y1 + 9), (x0 + 1, y1 + 3)], hair, flat=True)   # a tail over one shoulder
        f.box(x0 + 1, y0 + 2, x1, y0 + 2, (150, 170, 176), flat=True)                     # goggles pushed up
        f.box(cx - 5, sh - 1, cx + 5, sh + 2, scarf, split=cx + 2)                        # the red scarf, one end loose
        f.shape([(cx + 3, sh + 2), (cx + 6, sh + 2), (cx + 7, sh + 11), (cx + 5, sh + 11)], scarf, split=cx + 6)
        for x in (cx - 4, cx + 1):
            f.box(x, FLOOR - 9, x + 2, FLOOR - 3, (124, 112, 92), flat=True)              # wrapped shins

    def behind_side(f, p):
        f.limb((p['tx0'] - 3, p['sh'] - 5), (p['tx0'] + 1, p['waist'] + 7), 2, (70, 66, 68), flat=True)
        f.box(p['tx0'] - 4, p['sh'] - 7, p['tx0'] - 2, p['sh'] - 4, (112, 76, 48), flat=True)

    def over_side(f, p):
        x0, y0, x1, y1 = p['head']
        hair_side(f, p, hair, back=3, crown=2)
        sway = round(math.sin(p['phase'] * 2 * math.pi + 1) * 1.5) if p['pose'] == 'walk' else 0
        f.shape([(x0, y0 + 3), (x0 - 3, y0 + 5), (x0 - 4 - sway, y0 + 12), (x0 - 2 - sway, y0 + 12), (x0 + 1, y0 + 6)], hair, flat=True)   # her tail swings
        f.box(x0 + 3, y0 + 2, x1, y0 + 2, (150, 170, 176), flat=True)
        f.box(p['tx0'], p['sh'] - 1, p['tx1'] + 1, p['sh'] + 2, scarf, split=p['cx'] + 2)
        f.shape([(p['tx0'], p['sh']), (p['tx0'] - 4, p['sh'] + 3 + sway), (p['tx0'] - 5, p['sh'] + 8 + sway), (p['tx0'] - 2, p['sh'] + 6)], scarf, flat=True)
        belt(f, p, (70, 52, 40))
        f.box(p['cx'] - 1, p['waist'] + 1, p['cx'] + 1, p['waist'] + 4, (124, 96, 66), flat=True)      # a belt pouch

    s.update(behind_front=behind_front, over_front=over_front, behind_side=behind_side, over_side=over_side)
    return s


def tom():
    beard, brace = (124, 84, 54), (70, 52, 42)
    s = dict(top=8, skin=(212, 162, 118), shirt=(164, 68, 56), pants=(78, 84, 104), sw=17, ww=15, lw=6, gap=1, tw=12, hw=9, hh=9, sleeve=7, neck=0)

    def over_front(f, p):
        cx, sh, waist = p['cx'], p['sh'], p['waist']
        x0, y0, x1, y1 = p['head']
        f.shape([(cx - 8, sh + 6), (cx + 8, sh + 6), (cx + 9, waist - 1), (cx - 9, waist - 1)], s['shirt'], split=cx + 2)   # the belly
        belt(f, p)
        f.box(cx - 5, sh, cx - 4, waist - 1, brace, flat=True)
        f.box(cx + 4, sh, cx + 5, waist - 1, darker(brace), flat=True)
        f.box(cx - 2, sh, cx + 2, sh + 1, (214, 204, 184), flat=True)                           # an undershirt at the neck
        f.box(cx - 6, waist + 9, cx - 3, waist + 12, (104, 110, 130), flat=True)                # a patched knee
        f.shape([(x0, y0 + 4), (x1, y0 + 4), (x1, y1 + 2), (x1 - 2, y1 + 6), (x0 + 2, y1 + 6), (x0, y1 + 2)], beard, split=x1 - 1)   # a beard to the chest

    def over_side(f, p):
        x0, y0, x1, y1 = p['head']
        f.shape([(p['tx0'], p['sh'] + 5), (p['tx1'] + 2, p['sh'] + 6), (p['tx1'] + 2, p['waist'] - 1), (p['tx0'], p['waist'] - 1)], s['shirt'], split=p['cx'] + 3)
        belt(f, p)
        f.box(p['cx'] - 1, p['sh'], p['cx'], p['waist'] - 1, brace, flat=True)
        f.shape([(x0 + 3, y0 + 4), (x1, y0 + 4), (x1 + 1, y1 + 2), (x1 - 1, y1 + 6), (x0 + 4, y1 + 5)], beard, flat=True)

    s.update(over_front=over_front, over_side=over_side)
    return s


def ines():
    hair, coat, bag, cross = (30, 24, 26), (222, 214, 196), (150, 112, 72), (190, 54, 48)
    s = dict(top=10, skin=(128, 84, 60), shirt=coat, coat=coat, pants=(84, 80, 86), sw=11, ww=9, lw=3, hem=52, hemw=13, tw=7, hw=8)

    def over_front(f, p):
        cx, sh, waist = p['cx'], p['sh'], p['waist']
        x0, y0, x1, y1 = p['head']
        f.box(cx + 1, sh + 3, cx + 1, 52, (176, 168, 156), flat=True)                    # the coat's closed front
        f.box(cx - 2, sh, cx + 3, sh + 1, (120, 150, 150), split=cx + 2)                 # scrubs at the collar
        f.shape([(cx - 3, sh), (cx, sh + 5), (cx - 1, sh + 6), (cx - 4, sh + 2)], (190, 182, 168), flat=True)   # lapels
        f.shape([(cx + 4, sh), (cx + 1, sh + 5), (cx + 2, sh + 6), (cx + 5, sh + 2)], (168, 160, 150), flat=True)
        f.box(cx, sh + 2, cx + 1, sh + 4, (120, 150, 150), flat=True)
        pocket(f, cx - 4, waist + 5, coat, w=2, h=3)
        f.box(cx - 3, sh + 1, cx - 3, sh + 6, (70, 72, 80), flat=True)                           # a stethoscope round her neck
        f.dot(cx - 3, sh + 7, (170, 172, 180))
        shine(f, x0 + 1, y0 - 1, x0 + 3, hair)
        f.box(x0, y0 - 1, x1, y0 + 1, hair, flat=True)
        f.box(x0 + 2, y0 - 5, x1 - 2, y0 - 1, hair, split=x1 - 2)                        # hair up in a knot
        f.limb((cx - 4, sh + 1), (cx + 6, waist + 1), 1.4, (96, 70, 50), flat=True)      # satchel strap, the bag on her hip
        f.box(cx + 4, waist, cx + 11, waist + 7, bag, split=cx + 9)
        f.box(cx + 7, waist + 1, cx + 8, waist + 5, cross, flat=True)
        f.box(cx + 6, waist + 3, cx + 9, waist + 3, cross, flat=True)

    def over_side(f, p):
        x0, y0, x1, y1 = p['head']
        hair_side(f, p, hair, back=3, crown=2)
        f.box(x0 - 1, y0 - 3, x0 + 3, y0 + 1, hair, flat=True)
        f.limb((p['tx0'] + 1, p['sh'] + 1), (p['tx1'], p['waist']), 1.4, (96, 70, 50), flat=True)
        f.box(p['cx'] - 2, p['waist'] - 1, p['cx'] + 5, p['waist'] + 6, bag, split=p['cx'] + 3)
        f.box(p['cx'] + 1, p['waist'], p['cx'] + 2, p['waist'] + 4, cross, flat=True)
        f.box(p['cx'], p['waist'] + 2, p['cx'] + 3, p['waist'] + 2, cross, flat=True)

    s.update(over_front=over_front, over_side=over_side)
    return s


def rook():
    helm, pack, gun, wood = (110, 114, 102), (118, 108, 80), (66, 62, 64), (112, 76, 48)
    s = dict(top=9, skin=(204, 154, 112), shirt=(80, 102, 142), pants=(122, 110, 86), sw=14, ww=11, hem=41, hemw=12, tw=9)

    def helmet(f, p):
        x0, y0, x1, y1 = p['head']
        f.box(x0 - 2, y0 + 1, x1 + 2, y0 + 2, darker(helm), flat=True)
        f.box(x0, y0 - 2, x1, y0, helm, split=x1 - 1)
        f.clear(x0, y0 - 2)
        f.clear(x1, y0 - 2)

    def puttees(f, p):
        for x in (p['cx'] - 5, p['cx'] + 1):
            f.box(x, FLOOR - 9, x + 3, FLOOR - 3, (150, 140, 112), split=x + 2)

    def behind_front(f, p):
        f.box(5, p['top'] - 2, 6, p['waist'] + 8, gun, flat=True)                         # rifle upright behind the shoulder
        f.box(4, p['waist'] - 4, 7, p['waist'] + 6, wood, flat=True)
        f.box(22, p['sh'] + 2, 26, p['sh'] + 16, pack, split=25)

    def over_front(f, p):
        cx, sh, waist = p['cx'], p['sh'], p['waist']
        belt(f, p)
        f.box(cx - 4, sh + 1, cx - 3, waist - 2, darker(s['shirt'], 0.75), flat=True)     # webbing straps
        f.box(cx + 4, sh + 1, cx + 5, waist - 2, darker(s['shirt'], 0.65), flat=True)
        pocket(f, cx - 2, sh + 4, s['shirt'])
        pocket(f, cx + 1, sh + 4, darker(s['shirt'], 0.8))
        f.box(cx - 8, sh + 3, cx - 7, sh + 4, (214, 190, 110), flat=True)                       # a patch on the shoulder
        f.box(cx + 5, waist + 1, cx + 8, waist + 6, (96, 110, 84), split=cx + 7)                 # canteen
        f.box(cx + 6, waist, cx + 7, waist, (170, 170, 176), flat=True)
        puttees(f, p)
        helmet(f, p)

    def behind_side(f, p):
        pack_side(f, p, pack, height=14, depth=5, roll=(96, 110, 84))
        f.box(p['tx0'] - 2, p['top'] - 3, p['tx0'] - 1, p['waist'] + 6, gun, flat=True)

    def over_side(f, p):
        belt(f, p)
        f.box(p['cx'], p['sh'] + 1, p['cx'] + 1, p['waist'] - 2, darker(s['shirt'], 0.7), flat=True)
        f.box(p['cx'] - 2, p['waist'] + 1, p['cx'] + 1, p['waist'] + 6, (96, 110, 84), split=p['cx'])       # canteen
        f.box(p['cx'] + 2, p['sh'] + 4, p['cx'] + 3, p['sh'] + 5, (214, 190, 110), flat=True)              # shoulder patch
        hair_side(f, p, (60, 44, 36), back=2, crown=1)
        helmet(f, p)

    s.update(behind_front=behind_front, over_front=over_front, behind_side=behind_side, over_side=over_side)
    return s


def fenn():
    hood, cloak, pick, iron = (112, 104, 78), (132, 122, 90), (100, 74, 50), (96, 98, 104)
    s = dict(top=13, skin=(146, 134, 104), shirt=cloak, coat=cloak, pants=(92, 84, 70), sw=14, ww=13, hem=45, hemw=19, tw=10, hw=8, hh=8, neck=0, turn=2, arms=False)

    def hood_up(f, p):
        x0, y0, x1, y1 = p['head']
        if p['view'] == 'front':
            f.shape([(x0 - 3, y1 + 3), (x0 - 1, y0 - 2), (x1 + 1, y0 - 2), (x1 + 3, y1 + 3)], hood, split=x1)
            f.box(x0 + 1, y0 + 1, x1 - 1, y1 - 1, s['skin'], split=x1 - 1)
            f.dot(x0 + 2, y0 + 3, darker(s['skin'], 0.7))                                  # a ghoul's pitted skin
            f.dot(x1 - 2, y1 - 2, darker(s['skin'], 0.7))
        else:
            f.shape([(x0 - 2, y1 + 3), (x0 - 1, y0 - 2), (x1 - 1, y0 - 2), (x1 + 1, y0 + 1), (x1 - 2, y0 + 1), (x1 - 3, y1 + 2)], hood, split=x1 - 2)
            f.dot(x1 - 1, y0 + 4, darker(s['skin'], 0.7))

    def behind_front(f, p):
        f.limb((4, p['top'] - 4), (11, p['waist'] + 2), 2, pick, flat=True)                # a pickaxe over the shoulder
        f.shape([(0, p['top'] - 2), (2, p['top'] - 6), (9, p['top'] - 7), (9, p['top'] - 5), (4, p['top'] - 4), (2, p['top'] - 1)], iron, flat=True)

    def over_front(f, p):
        hood_up(f, p)
        f.box(25, p['sh'] + 6, 26, FLOOR, (108, 82, 56), flat=True)                        # leaning on a stick
        f.box(24, p['sh'] + 8, 27, p['sh'] + 10, s['skin'], flat=True)
        f.box(4, p['waist'], 9, p['waist'] + 6, iron, split=8)                             # a gold pan hung at his side
        for x in range(8, 24):
            if (x // 2) % 2 == 0:
                f.dot(x, 42, (156, 92, 70))                                               # a woven band near the hem
            f.dot(x, 40, darker(cloak, 0.8))
        f.box(12, p['sh'] + 10, 14, p['sh'] + 12, darker(cloak, 0.82), flat=True)                # a stitched patch

    def behind_side(f, p):
        pack_side(f, p, (116, 100, 72), height=15, depth=6)
        f.limb((p['tx0'] - 6, p['top'] - 5), (p['tx0'] - 1, p['waist'] + 2), 2, pick, flat=True)
        f.shape([(p['tx0'] - 10, p['top'] - 2), (p['tx0'] - 8, p['top'] - 6), (p['tx0'] - 2, p['top'] - 7), (p['tx0'] - 2, p['top'] - 5), (p['tx0'] - 6, p['top'] - 4)], iron, flat=True)

    def over_side(f, p):
        hood_up(f, p)
        f.box(p['tx0'] - 5, p['waist'] - 2, p['tx0'], p['waist'] + 4, iron, split=p['tx0'] - 1)

    s.update(behind_front=behind_front, over_front=over_front, behind_side=behind_side, over_side=over_side)
    return s


def dutch():
    hair, strap, red = (28, 24, 28), (150, 112, 62), (186, 62, 52)
    s = dict(top=10, skin=(194, 140, 102), shirt=(60, 56, 74), pants=(72, 88, 122), sw=12, ww=9, lw=3, tw=7)

    def mohawk(f, p):
        x0, y0, x1, y1 = p['head']
        if p['view'] == 'front':
            f.box(x0 + 3, y0 - 6, x1 - 3, y0, hair, flat=True)
            f.box(x0 + 2, y0 - 4, x1 - 2, y0 - 1, hair, flat=True)
        else:
            f.shape([(x0, y0 + 3), (x0 + 1, y0 - 3), (x0 + 3, y0 - 6), (x1 - 2, y0 - 5), (x1 - 1, y0), (x0 + 2, y0)], hair, flat=True)

    def dynamite(f, x, y):
        f.box(x, y, x + 5, y + 8, red, split=x + 4)
        f.box(x, y + 3, x + 5, y + 3, darker(red, 0.5), flat=True)
        f.box(x + 2, y - 3, x + 2, y - 1, (70, 60, 52), flat=True)
        f.dot(x + 2, y - 4, (255, 200, 90))

    def over_front(f, p):
        cx, sh, waist = p['cx'], p['sh'], p['waist']
        belt(f, p)
        f.box(cx - 6, sh - 1, cx - 4, sh + 1, (82, 78, 98), flat=True)                     # collar turned up
        f.box(cx + 4, sh - 1, cx + 6, sh + 1, (46, 44, 60), flat=True)
        f.box(cx, sh + 2, cx + 1, waist - 2, (150, 146, 150), flat=True)                        # the jacket open on a grey shirt
        for x in (cx - 4, cx + 1):
            f.box(x, FLOOR - 6, x + 2, FLOOR - 5, (150, 170, 204), flat=True)                    # jeans rolled at the ankle
        f.limb((cx - 4, sh + 1), (cx + 5, waist - 1), 2, strap, flat=True)                 # a bandolier of charges
        for i in range(4):
            f.box(cx - 3 + i * 2, sh + 2 + i * 3, cx - 3 + i * 2, sh + 3 + i * 3, red, flat=True)
        dynamite(f, cx + 5, waist + 1)
        mohawk(f, p)

    def over_side(f, p):
        belt(f, p)
        f.limb((p['tx0'] + 1, p['sh'] + 1), (p['tx1'], p['waist'] - 1), 2, strap, flat=True)
        for i in range(3):
            f.box(p['tx0'] + 2 + i * 2, p['sh'] + 3 + i * 4, p['tx0'] + 2 + i * 2, p['sh'] + 4 + i * 4, red, flat=True)
        dynamite(f, p['tx0'] - 5, p['waist'])
        mohawk(f, p)

    s.update(over_front=over_front, over_side=over_side)
    return s


def kasi():
    cap, apron, pan, pack = (130, 100, 68), (212, 202, 180), (88, 88, 98), (122, 112, 86)
    s = dict(top=15, skin=(150, 100, 72), shirt=(80, 110, 158), pants=(74, 96, 138), sw=11, ww=9, lw=3, tw=7, hw=8, hh=8, waist=39)

    def cap_on(f, p):
        x0, y0, x1, y1 = p['head']
        f.box(x0 - 1, y0 - 1, x1 + 1, y0 + 1, cap, split=x1 - 1)
        f.box(x1, y0 + 1, x1 + 3, y0 + 1, darker(cap), flat=True)                          # the peak
        if p['view'] == 'side':
            f.box(x0, y0 + 2, x0 + 1, y1 - 1, (36, 28, 28), flat=True)

    def behind_front(f, p):
        f.box(2, p['sh'] - 6, 11, p['sh'] + 3, darker(pan), flat=True)                     # the big skillet on her back
        f.box(3, p['sh'] - 5, 10, p['sh'] + 2, pan, split=8)
        f.box(6, p['sh'] + 4, 7, p['sh'] + 10, darker(pan), flat=True)
        f.box(21, p['sh'] + 2, 25, p['sh'] + 15, pack, split=24)

    def over_front(f, p):
        cx, sh, waist = p['cx'], p['sh'], p['waist']
        f.shape([(cx - 3, sh + 5), (cx + 4, sh + 5), (cx + 6, waist + 9), (cx - 5, waist + 9)], apron, split=cx + 2)   # a cook's apron
        f.box(cx - 5, waist - 1, cx + 5, waist - 1, darker(apron, 0.7), flat=True)
        f.box(cx - 2, sh - 1, cx + 3, sh + 1, (196, 150, 70), split=cx + 2)                    # a yellow neckerchief
        pocket(f, cx - 1, waist + 2, apron, w=3, h=3)
        for y in range(sh + 3, sh + 14, 3):
            f.box(cx - 8, y, cx - 6, y, tones(s['shirt'])[0], flat=True)                         # striped sleeves
            f.box(cx + 6, y, cx + 8, y, tones(s['shirt'])[2], flat=True)
        cap_on(f, p)

    def behind_side(f, p):
        pack_side(f, p, pack, height=15, depth=6)
        f.box(p['tx0'] - 9, p['sh'] - 5, p['tx0'] - 6, p['sh'] + 5, darker(pan), flat=True)     # the skillet, edge on
        f.box(p['tx0'] - 8, p['sh'] + 6, p['tx0'] - 7, p['sh'] + 11, darker(pan), flat=True)

    def over_side(f, p):
        f.shape([(p['cx'] + 1, p['sh'] + 5), (p['tx1'] + 1, p['sh'] + 5), (p['tx1'] + 2, p['waist'] + 8), (p['cx'], p['waist'] + 8)], apron, split=p['tx1'] + 1)
        f.box(p['tx0'], p['waist'] - 1, p['tx1'], p['waist'] - 1, darker(apron, 0.7), flat=True)
        f.box(p['tx0'] + 1, p['sh'] - 1, p['tx1'] + 1, p['sh'] + 1, (196, 150, 70), split=p['tx1'])           # her neckerchief
        cap_on(f, p)

    s.update(behind_front=behind_front, over_front=over_front, behind_side=behind_side, over_side=over_side)
    return s


def colm():
    hair, coat, book, paper = (176, 158, 140), (166, 52, 48), (100, 72, 50), (224, 214, 190)
    s = dict(top=4, skin=(230, 196, 170), shirt=coat, coat=coat, pants=(68, 56, 54), sw=11, ww=8, lw=3, hem=52, hemw=11, tw=6, hw=7, hh=10, neck=2, waist=33)

    def case(f, x, top):
        f.box(x, top, x + 1, top + 18, paper, flat=True)                                   # a map case over the shoulder
        f.box(x - 1, top + 6, x + 3, top + 16, darker(book, 1.15), split=x + 2)

    def over_front(f, p):
        cx, sh, waist = p['cx'], p['sh'], p['waist']
        x0, y0, x1, y1 = p['head']
        f.box(cx + 1, sh + 3, cx + 1, 52, darker(coat, 0.74), flat=True)
        belt(f, p)
        f.box(x0, y0 + 3, x0, y0 + 7, hair, flat=True)                                     # thin hair round a bald crown
        f.box(x1, y0 + 3, x1, y0 + 7, hair, flat=True)
        f.box(cx - 3, sh - 1, cx + 3, sh, paper, flat=True)                                # a clean collar
        for y in range(sh + 3, sh + 8, 2):
            f.dot(cx - 1, y, (226, 196, 110))                                                  # brass buttons
        for y in range(waist + 3, 50, 4):
            f.dot(cx - 1, y, (226, 196, 110))
        f.box(cx - 3, sh + 8, cx + 5, sh + 15, book, split=cx + 3)                         # a ledger hugged to his chest
        f.box(cx - 2, sh + 9, cx + 4, sh + 9, paper, flat=True)
        f.box(cx - 5, sh + 12, cx - 3, sh + 14, s['skin'], flat=True)
        f.box(cx + 4, sh + 12, cx + 6, sh + 14, darker(s['skin'], 0.85), flat=True)

    def behind_front(f, p):
        case(f, 5, p['sh'] - 4)

    def behind_side(f, p):
        case(f, p['tx0'] - 3, p['sh'] - 4)

    def over_side(f, p):
        x0, y0, x1, y1 = p['head']
        belt(f, p)
        f.box(x0, y0 + 3, x0 + 2, y1 - 1, hair, flat=True)
        f.box(p['tx0'], p['sh'] - 1, p['tx1'], p['sh'], paper, flat=True)
        if p['pose'] != 'aim':
            f.box(p['tx1'] - 1, p['sh'] + 8, p['tx1'] + 4, p['sh'] + 14, book, split=p['tx1'] + 3)   # the ledger under his arm
            f.box(p['tx1'], p['sh'] + 9, p['tx1'] + 3, p['sh'] + 9, paper, flat=True)

    s.update(behind_front=behind_front, over_front=over_front, behind_side=behind_side, over_side=over_side)
    return s


# In crew.js order
CREW = [marlow, juno, tom, ines, rook, fenn, dutch, kasi, colm]


def frame(spec, index):
    f = Fig()
    if index < 8:
        side(f, spec, 'walk', index / 8)
    elif index == 8:
        front(f, spec)
    else:
        side(f, spec, 'sit' if index == 9 else 'aim')
    return f.im


# ---- Everyone else on the road ---------------------------------------------------------
# Bystanders and bandits are put together from a list of parts instead of hand-written
# functions: a hat, hair, a beard, a pack, a strap, shoulder pads, a sash.

GUN, STOCK = (66, 62, 66), (112, 78, 50)


def kit(skin, shirt, pants, hat=None, hair=None, long_hair=False, beard=None, pack=None, strap=None, pads=None,
        sash=None, armband=None, bag=False, belted=True, rifle=False, mask=None, rags=False, **build):
    """A person made of parts. hat: ('brim' | 'helmet' | 'cap' | 'hood' | 'mohawk' | 'bandana' |
    'spikes', color). Everything else is a color, or True/False. build: the same numbers the
    crew use (top, sw, ww, hem, coat and so on)."""
    s = dict(top=9, skin=skin, shirt=shirt, pants=pants)
    s.update(build)

    def headgear(f, p):
        x0, y0, x1, y1 = p['head']
        facing = p['view'] == 'front'
        if hair:
            if facing:
                f.box(x0, y0 - 1, x1, y0 + 1, hair, flat=True)
                if long_hair:
                    f.box(x0 - 1, y0 + 1, x0, y1 + 4, hair, flat=True)
                    f.box(x1, y0 + 1, x1 + 1, y1 + 4, darker(hair), flat=True)
            else:
                hair_side(f, p, hair, back=3, crown=2, down=5 if long_hair else 0)
        if beard:
            if facing:
                f.shape([(x0, y0 + 5), (x1, y0 + 5), (x1, y1 + 1), (x1 - 2, y1 + 3), (x0 + 2, y1 + 3), (x0, y1 + 1)], beard, split=x1 - 1)
            else:
                f.shape([(x0 + 4, y0 + 5), (x1, y0 + 5), (x1 + 1, y1 + 1), (x1 - 1, y1 + 3), (x0 + 4, y1 + 2)], beard, flat=True)
        if mask:
            f.box(x0 + (1 if facing else 3), y0 + 5, x1, y1, mask, split=x1 - 1)
        if not hat:
            return
        kind, color = hat
        if kind == 'brim':
            f.box(x0 - 4, y0 + 1, x1 + (4 if facing else 5), y0 + 2, darker(color), flat=True)
            f.box(x0, y0 - 3, x1, y0, color, split=x1 - 1)
        elif kind == 'helmet':
            f.box(x0 - 2, y0 + 1, x1 + 2, y0 + 2, darker(color), flat=True)
            f.box(x0, y0 - 2, x1, y0, color, split=x1 - 1)
            f.clear(x0, y0 - 2)
            f.clear(x1, y0 - 2)
        elif kind == 'cap':
            f.box(x0 - 1, y0 - 1, x1 + 1, y0 + 1, color, split=x1 - 1)
            f.box(x1, y0 + 1, x1 + 3, y0 + 1, darker(color), flat=True)
        elif kind == 'bandana':
            f.box(x0, y0, x1, y0 + 2, color, split=x1 - 1)
            if not facing:
                f.box(x0 - 3, y0 + 2, x0, y0 + 3, darker(color), flat=True)
        elif kind == 'mohawk':
            if facing:
                f.box(x0 + 3, y0 - 5, x1 - 3, y0, color, flat=True)
            else:
                f.shape([(x0, y0 + 3), (x0 + 1, y0 - 3), (x0 + 3, y0 - 5), (x1 - 2, y0 - 4), (x1 - 1, y0), (x0 + 2, y0)], color, flat=True)
        elif kind == 'spikes':
            f.box(x0 - 1, y0 - 1, x1 + 1, y0 + 2, color, split=x1 - 1)
            for x in range(x0, x1 + 1, 3):
                f.box(x, y0 - 4, x, y0 - 2, tones(color)[0], flat=True)
        elif kind == 'hood':
            if facing:
                f.shape([(x0 - 3, y1 + 3), (x0 - 1, y0 - 2), (x1 + 1, y0 - 2), (x1 + 3, y1 + 3)], color, split=x1)
                f.box(x0 + 1, y0 + 2, x1 - 1, y1 - 1, skin, split=x1 - 1)
            else:
                f.shape([(x0 - 2, y1 + 3), (x0 - 1, y0 - 2), (x1 - 1, y0 - 2), (x1 + 1, y0 + 1), (x1 - 2, y0 + 1), (x1 - 3, y1 + 2)], color, split=x1 - 2)

    def behind_front(f, p):
        if rifle:
            f.limb((6, p['sh'] - 4), (24, p['waist'] + 6), 2, GUN, flat=True)
            f.box(5, p['sh'] - 6, 8, p['sh'] - 3, STOCK, flat=True)
        if pack:
            f.box(4, p['sh'] + 2, 8, p['sh'] + 16, pack)
            f.box(22, p['sh'] + 2, 26, p['sh'] + 16, pack, split=25)

    def over_front(f, p):
        cx, sh, waist = p['cx'], p['sh'], p['waist']
        sw = p['sw']
        if belted:
            belt(f, p)
        if sash:
            f.shape([(cx - sw // 2, sh), (cx - 1, sh), (cx + 5, waist + 4), (cx + 1, waist + 4)], sash, split=cx + 3)
        if strap:
            f.limb((cx - 4, sh + 1), (cx + 5, waist - 1), 2, strap, flat=True)
        if pads:
            f.box(cx - sw // 2 - 2, sh - 1, cx - sw // 2 + 2, sh + 2, pads, split=99)
            f.box(cx + sw - sw // 2 - 2, sh - 1, cx + sw - sw // 2 + 2, sh + 2, pads, split=cx + sw - sw // 2)
        if armband:
            f.box(cx - sw // 2 - 2, sh + 4, cx - sw // 2, sh + 6, armband, flat=True)
        if bag:
            f.limb((cx - 4, sh + 1), (cx + 6, waist + 1), 1.4, (96, 70, 50), flat=True)
            f.box(cx + 4, waist, cx + 10, waist + 6, (150, 112, 72), split=cx + 8)
        if rags:
            for x in range(cx - 5, cx + 6, 3):
                f.box(x, waist + 1, x + 1, waist + 3 + (x % 2) * 2, darker(shirt, 0.9), flat=True)
        headgear(f, p)

    def behind_side(f, p):
        if pack:
            pack_side(f, p, pack, height=14, depth=5)
        if rifle and p['pose'] != 'aim':
            f.limb((p['tx0'] - 3, p['sh'] - 5), (p['tx0'] + 1, p['waist'] + 7), 2, GUN, flat=True)
            f.box(p['tx0'] - 4, p['sh'] - 7, p['tx0'] - 2, p['sh'] - 4, STOCK, flat=True)

    def over_side(f, p):
        tx0, tx1, sh, waist = p['tx0'], p['tx1'], p['sh'], p['waist']
        if belted:
            belt(f, p)
        if sash:
            f.shape([(tx0, sh), (tx1, sh), (tx1 + 1, waist + 4), (tx1 - 3, waist + 4)], sash, split=tx1)
        if strap:
            f.limb((tx0 + 1, sh + 1), (tx1, waist - 1), 2, strap, flat=True)
        if pads:
            f.box(p['cx'] - 3, sh - 1, p['cx'] + 2, sh + 2, pads, split=p['cx'] + 1)
        if armband:
            f.box(p['cx'] - 1, sh + 5, p['cx'] + 1, sh + 7, armband, flat=True)
        if bag:
            f.box(p['cx'] - 2, waist - 1, p['cx'] + 4, waist + 5, (150, 112, 72), split=p['cx'] + 3)
        if rags:
            for x in range(tx0, tx1 + 1, 3):
                f.box(x, waist + 1, x + 1, waist + 3 + (x % 2) * 2, darker(shirt, 0.9), flat=True)
        headgear(f, p)

    s.update(behind_front=behind_front, over_front=over_front, behind_side=behind_side, over_side=over_side)
    return s


KHAKI, DENIM, LEATHER, RED = (148, 132, 96), (72, 88, 118), (120, 84, 56), (160, 46, 40)

# In the order of extras_hd.png. None: not a person in this style (the power armor and the
# dog keep the pictures make_caravan_art.py draws).
EXTRAS = [
    # a soldier: khaki, a steel helmet, a pack and a rifle
    kit((206, 154, 110), KHAKI, (120, 106, 80), hat=('helmet', (118, 116, 92)), pack=(118, 110, 80), rifle=True, sw=14, ww=11, hem=41, hemw=12, tw=9),
    # military police: a cap and an armband
    kit((160, 108, 76), KHAKI, (118, 104, 78), hat=('cap', (132, 114, 80)), armband=(214, 204, 180), sw=13, ww=10, hem=41, hemw=11),
    # a biker: black leather, long black hair, a bandolier
    kit((196, 140, 100), (58, 52, 54), DENIM, hair=(30, 26, 26), long_hair=True, strap=(150, 112, 62), pads=(40, 36, 38), sw=14, ww=10),
    # a legion soldier: red cloth over leather, a red bandana
    kit((214, 164, 120), LEATHER, (96, 70, 50), hat=('bandana', RED), sash=RED, pads=(96, 98, 104), sw=14, ww=11, hem=44, hemw=13, coat=RED),
    # a legion scout: a pale hood, dark leather, the same red
    kit((214, 164, 120), (62, 50, 44), (70, 56, 46), hat=('hood', (176, 160, 132)), sash=RED, sw=13, ww=10, hem=48, hemw=13, coat=(62, 50, 44)),
    None,
    # a doctor: a white coat and a bag
    kit((214, 164, 120), (226, 218, 200), (84, 80, 84), hair=(150, 110, 70), bag=True, belted=False, sw=11, ww=9, lw=3, hem=52, hemw=13, tw=7),
    # an old prospector: a yellow hard hat, a white beard, a big pack
    kit((206, 150, 106), (132, 96, 66), (96, 84, 70), hat=('helmet', (196, 164, 70)), beard=(200, 194, 180), pack=(118, 100, 72), sw=13, ww=11),
    # a caravan hand: the company's red duster and a wide hat
    kit((160, 108, 76), (158, 56, 46), (92, 80, 70), hat=('brim', (96, 70, 50)), sw=13, ww=10, hem=50, hemw=14, coat=(158, 56, 46)),
    # a wanderer: a long grey duster, a rifle slung
    kit((226, 176, 136), (112, 100, 84), (80, 72, 64), hair=(70, 54, 42), pack=(104, 96, 74), rifle=True, sw=13, ww=10, hem=50, hemw=14, coat=(112, 100, 84)),
    None,
]

# In the order of enemies_hd.png. None: the super mutant keeps its own picture.
ENEMIES = [
    # a raider: leather, a red mohawk, shoulder pads
    kit((222, 172, 130), LEATHER, (80, 62, 52), hat=('mohawk', (196, 56, 44)), pads=(96, 98, 104), strap=(70, 52, 40), sw=14, ww=10),
    # a viper: a green hood and wraps
    kit((160, 108, 76), (112, 136, 72), (90, 76, 60), hat=('hood', (96, 124, 68)), mask=(84, 104, 60), sw=12, ww=10, hem=43, hemw=13),
    # a jackal: dusty rags and a red bandana
    kit((214, 164, 120), (176, 152, 112), (118, 96, 72), hat=('bandana', (176, 56, 44)), strap=(96, 70, 50), rags=True, sw=12, ww=9, lw=3),
    # a fiend: dark scrap armor and a spiked helmet
    kit((206, 156, 116), (76, 60, 52), (64, 52, 46), hat=('spikes', (96, 92, 96)), pads=(110, 106, 110), sw=15, ww=11),
    # a convict: prison denim and a yellow cap
    kit((170, 116, 80), (76, 100, 140), (64, 84, 120), hat=('cap', (214, 180, 70)), sw=13, ww=10),
    None,
    # a feral ghoul: peeling skin and rags, no weapon
    kit((172, 150, 104), (88, 80, 70), (72, 66, 58), rags=True, belted=False, sw=12, ww=9, lw=3, top=12, turn=2, unarmed=True),
    # a biker
    kit((196, 140, 100), (58, 52, 54), DENIM, hair=(30, 26, 26), long_hair=True, strap=(150, 112, 62), pads=(40, 36, 38), sw=14, ww=10),
    # a legion soldier
    kit((214, 164, 120), LEATHER, (96, 70, 50), hat=('bandana', RED), sash=RED, pads=(96, 98, 104), sw=14, ww=11, hem=44, hemw=13, coat=RED),
]

CELL_W = 48                          # those sheets have wider frames; a person stands 8 in


def person_frame(spec, pose, phase=0.0):
    f = Fig()
    if pose == 'stand':
        front(f, spec)
    elif pose == 'down':
        side(f, spec, 'sit')
        lying = f.im.rotate(90, expand=True)                             # crumpled on their back, knees up
        cell = Image.new('RGBA', (CELL_W, H), (0, 0, 0, 0))
        box = lying.getbbox()
        cell.paste(lying.crop(box), (0, FLOOR + 1 - (box[3] - box[1])))
        return cell
    else:
        side(f, spec, pose if pose != 'fire' else 'aim', phase)
        if pose == 'fire' and not spec.get('unarmed'):
            for x, y, color in ((31, 0, (255, 236, 160)), (31, -1, (255, 196, 90)), (31, 1, (255, 196, 90)), (30, 0, (255, 250, 220))):
                top = spec['top'] + spec.get('hh', 9) + spec.get('neck', 1) + 2
                f.dot(x, top + y, color)
    cell = Image.new('RGBA', (CELL_W, H), (0, 0, 0, 0))
    cell.paste(f.im, (8, 0))
    return cell


def redraw(name, people, poses):
    """Replaces each person's frames in a sheet make_caravan_art.py drew, leaving the rest."""
    path = os.path.join(IMG_OUT, name + '.png')
    sheet = Image.open(path).convert('RGBA')
    for who, spec in enumerate(people):
        if spec is None:
            continue
        for index, (pose, phase) in enumerate(poses):
            y = (who * len(poses) + index) * H
            sheet.paste(person_frame(spec, pose, phase), (0, y))
    sheet.save(path)


def make_rims(sheet):
    """The edge pixels that catch a low light from the left, and from the right."""
    px = sheet.load()
    width, height = sheet.size

    def open_at(x, y):
        return not (0 <= x < width) or y < 0 or px[x, y][3] == 0

    for name, dx in (('l', -1), ('r', 1)):
        rim = Image.new('RGBA', sheet.size, (0, 0, 0, 0))
        out = rim.load()
        for y in range(height):
            for x in range(width):
                if not open_at(x, y) and (open_at(x + dx, y) or open_at(x + dx, y - 1) and open_at(x, y - 1)):
                    out[x, y] = (255, 204, 140, 255)
        rim.save(os.path.join(IMG_OUT, f'crew_hd_rim_{name}.png'))


def main():
    sheet = Image.new('RGBA', (W, H * FRAMES * len(CREW)), (0, 0, 0, 0))
    for who, build in enumerate(CREW):
        spec = build()
        for index in range(FRAMES):
            sheet.paste(frame(spec, index), (0, (who * FRAMES + index) * H))
    sheet.save(os.path.join(IMG_OUT, 'crew_hd.png'))
    make_rims(sheet)
    redraw('extras_hd', EXTRAS, (('walk', 0.25), ('walk', 0.75), ('stand', 0), ('aim', 0)))
    redraw('extras_sit_hd', EXTRAS, (('sit', 0),))
    redraw('enemies_hd', ENEMIES, (('walk', 0.25), ('walk', 0.75), ('aim', 0), ('fire', 0), ('down', 0)))
    print('Crew and people written to web/assets/img/')


if __name__ == '__main__':
    main()
