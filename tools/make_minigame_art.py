"""
Draws the placeholder art for the minigames (hunting and fights) straight into
web/assets/img/. Run it from the project folder:

    python tools/make_minigame_art.py

Once you replace any of these pictures with your own art, remove it from the
list at the bottom so this script doesn't draw over it.

Sheets (frames stacked top to bottom, everyone faces right; the game flips
them to face left):
    enemies.png    24x32 frames, 5 per enemy: run, run, aim, fire, down
    creatures.png  32x24 frames, 4 per creature: move, move, attack, dead
    cover.png      32x16 frames: two rocks and a wrecked car
    marks.png      16x16 frames: hit spark, miss puff, warning

It also writes three sounds to web/assets/audio/: hit, hurt, and click.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_placeholder_art import Canvas  # noqa: E402
from make_web_assets import save_png, IMG_OUT  # noqa: E402

# ---- People and mutants ------------------------------------------------------

ENEMY_PALETTE = [
    (40, 32, 32),       # 1 outline
    (224, 176, 136),    # 2 skin light
    (152, 104, 72),     # 3 skin dark
    (120, 84, 56),      # 4 leather
    (80, 56, 40),       # 5 leather dark
    (144, 144, 144),    # 6 metal
    (112, 136, 72),     # 7 viper green
    (184, 56, 40),      # 8 red
    (120, 152, 88),     # 9 mutant green
    (80, 104, 64),      # 10 mutant dark
    (136, 112, 80),     # 11 ghoul skin
    (72, 96, 136),      # 12 jumpsuit blue
    (224, 192, 80),     # 13 yellow
    (255, 240, 160),    # 14 muzzle flash
    (176, 152, 112),    # 15 rags
]

# (skin, top, bottom, hair color, head style, weapon), in the order fights.js uses
HUMANS = [
    (2, 4, 5, 8, 'mohawk', 'pistol'),       # 0 raider: leather, red mohawk
    (3, 7, 5, 7, 'hood', 'rifle'),          # 1 Viper: green hood and wraps
    (2, 15, 4, 5, 'bandana', 'pistol'),     # 2 Jackal: dusty rags, bandana
    (2, 5, 5, 8, 'spikes', 'rifle'),        # 3 Fiend: dark armor, red spikes
    (3, 12, 12, 13, 'cap', 'dynamite'),     # 4 Powder Ganger: prison blue, yellow cap
]

ENEMY_FRAMES = 5


def draw_weapon(canvas, weapon, x, y, flash):
    """A weapon held out to the right from the hand at (x, y)."""
    if weapon == 'pistol':
        canvas.rect(x, y - 1, x + 4, y - 1, 6)
        canvas.rect(x, y, x + 1, y + 1, 5)
        end = x + 5
    elif weapon == 'rifle':
        canvas.rect(x - 3, y - 1, x + 7, y - 1, 5)
        canvas.rect(x + 2, y - 2, x + 8, y - 2, 6)
        end = x + 9
    else:
        # A lit stick of dynamite held up to throw
        canvas.rect(x, y - 5, x + 1, y, 8)
        canvas.set(x + 1, y - 6, 13)
        canvas.set(x + 2, y - 7, 14)

        if flash:
            canvas.ellipse(x + 3, y - 7, 2, 2, 14)
        return

    if flash:
        canvas.rect(end, y - 3, end + 1, y + 1, 14)
        canvas.rect(end + 2, y - 2, end + 2, y, 13)
        canvas.set(end - 1, y - 2, 14)


def draw_head(canvas, cx, top, skin, hair, style):
    canvas.ellipse(cx, top + 4, 3, 3.2, skin)
    canvas.set(cx + 2, top + 4, 1)

    if style == 'mohawk':
        canvas.rect(cx - 1, top - 1, cx, top + 1, hair)
        canvas.set(cx - 2, top, hair)
    elif style == 'hood':
        canvas.rect(cx - 3, top, cx + 2, top + 1, hair)
        canvas.rect(cx - 3, top + 1, cx - 2, top + 7, hair)
        canvas.rect(cx, top + 6, cx + 3, top + 7, hair)
    elif style == 'bandana':
        canvas.rect(cx - 1, top + 5, cx + 3, top + 6, 8)
        canvas.rect(cx - 3, top, cx + 2, top + 1, hair)
    elif style == 'spikes':
        canvas.rect(cx - 3, top + 1, cx + 2, top + 1, 6)
        for spike in range(-2, 3, 2):
            canvas.set(cx + spike, top, hair)
            canvas.set(cx + spike, top - 1, hair)
    elif style == 'cap':
        canvas.rect(cx - 3, top, cx + 2, top + 1, hair)
        canvas.rect(cx + 2, top + 1, cx + 4, top + 1, hair)


def draw_human(canvas, oy, frame, look):
    skin, top, bottom, hair, style, weapon = look
    cx = 10

    if frame == 4:
        # Down: lying on the ground, weapon dropped
        canvas.rect(3, oy + 27, 17, oy + 29, top)
        canvas.rect(15, oy + 28, 21, oy + 29, bottom)
        canvas.ellipse(3, oy + 27, 2.5, 2.5, skin)
        canvas.rect(8, oy + 30, 12, oy + 30, 6)
        canvas.outline(1, 0, oy, 23, oy + 31)
        return

    running = frame < 2
    stride = (-2, 2)[frame] if running else 0
    by = oy + (1 if frame == 1 else 0)

    # Legs, body, belt
    canvas.line(cx - 1, oy + 20, cx - 1 + stride, oy + 28, bottom)
    canvas.line(cx, oy + 20, cx - stride, oy + 28, bottom)
    canvas.rect(cx - 2 + stride, oy + 29, cx + stride, oy + 29, 5)
    canvas.rect(cx - 1 - stride, oy + 29, cx + 1 - stride, oy + 29, 5)
    canvas.rect(cx - 3, by + 10, cx + 2, by + 20, top)
    canvas.rect(cx - 3, by + 18, cx + 2, by + 18, 5)

    if style == 'spikes':
        canvas.rect(cx - 4, by + 10, cx - 2, by + 11, 6)
        canvas.set(cx - 4, by + 9, 8)
    elif style == 'mohawk':
        canvas.rect(cx - 4, by + 10, cx - 2, by + 11, 5)
    elif weapon == 'dynamite':
        canvas.rect(cx - 3, by + 14, cx + 2, by + 14, 13)

    draw_head(canvas, cx, by + 2, skin, hair, style)

    if running:
        canvas.line(cx, by + 11, cx + stride, by + 17, skin)

        if weapon == 'rifle':
            canvas.line(cx - 4, by + 18, cx + 4, by + 9, 5)
        elif weapon == 'pistol':
            canvas.rect(cx + stride, by + 17, cx + 2 + stride, by + 17, 6)
    elif weapon == 'dynamite':
        # Arm raised to throw
        canvas.line(cx, by + 12, cx + 3, by + 9, skin)
        draw_weapon(canvas, weapon, cx + 3, by + 9, frame == 3)
    else:
        # Arms out, aiming
        canvas.line(cx, by + 12, cx + 5, by + 12, skin)
        canvas.line(cx - 1, by + 13, cx + 4, by + 13, top)
        draw_weapon(canvas, weapon, cx + 6, by + 12, frame == 3)

    canvas.outline(1, 0, oy, 23, oy + 31)


def draw_mutant(canvas, oy, frame):
    """A super mutant: huge, green, with a big rifle."""
    if frame == 4:
        canvas.rect(1, oy + 25, 19, oy + 29, 9)
        canvas.rect(15, oy + 26, 23, oy + 29, 4)
        canvas.ellipse(3, oy + 25, 3, 3, 9)
        canvas.outline(1, 0, oy, 23, oy + 31)
        return

    running = frame < 2
    stride = (-2, 2)[frame] if running else 0
    by = oy + (1 if frame == 1 else 0)

    canvas.rect(7 + stride, oy + 20, 10 + stride, oy + 29, 4)
    canvas.rect(12 - stride, oy + 20, 15 - stride, oy + 29, 4)
    canvas.ellipse(11, by + 13, 7, 7, 9)
    canvas.rect(5, by + 16, 17, by + 20, 10)
    canvas.rect(5, by + 19, 17, by + 19, 5)
    canvas.rect(4, by + 8, 7, by + 11, 6)
    canvas.ellipse(12, by + 4, 3.5, 3.5, 9)
    canvas.set(14, by + 4, 1)
    canvas.rect(12, by + 6, 14, by + 6, 10)

    if running:
        canvas.rect(15, by + 10, 17, by + 17, 9)
        canvas.line(8, by + 20, 20, by + 12, 5)
    else:
        canvas.rect(14, by + 11, 18, by + 13, 9)
        canvas.rect(12, by + 11, 22, by + 12, 5)
        canvas.rect(15, by + 10, 21, by + 10, 6)

        if frame == 3:
            canvas.rect(22, by + 9, 23, by + 14, 14)

    canvas.outline(1, 0, oy, 23, oy + 31)


def draw_ghoul(canvas, oy, frame):
    """A feral ghoul: thin, hunched, running with its arms out."""
    if frame == 4:
        canvas.rect(3, oy + 28, 17, oy + 29, 11)
        canvas.rect(14, oy + 28, 20, oy + 29, 15)
        canvas.ellipse(3, oy + 28, 2.5, 2, 11)
        canvas.outline(1, 0, oy, 23, oy + 31)
        return

    stride = (-3, 3, 0, 0)[frame]
    lunge = frame >= 2
    by = oy + 3 + (1 if frame == 1 else 0)

    canvas.line(9, oy + 21, 9 + stride, oy + 29, 11)
    canvas.line(10, oy + 21, 10 - stride, oy + 29, 11)
    canvas.rect(7, by + 10, 12, by + 18, 15)
    canvas.rect(7, by + 12, 8, by + 13, 3)
    canvas.ellipse(13, by + 7, 3, 3, 11)
    canvas.set(15, by + 7, 8)
    canvas.set(13, by + 5, 3)

    if lunge:
        canvas.line(11, by + 11, 18, by + 6, 11)
        canvas.line(11, by + 13, 19, by + 10, 11)
    else:
        canvas.line(11, by + 11, 17, by + 12 + stride // 2, 11)

    canvas.outline(1, 0, oy, 23, oy + 31)


def make_enemies():
    kinds = len(HUMANS) + 2
    canvas = Canvas(24, 32 * ENEMY_FRAMES * kinds, ENEMY_PALETTE)

    for kind in range(kinds):
        for frame in range(ENEMY_FRAMES):
            oy = (kind * ENEMY_FRAMES + frame) * 32

            if kind < len(HUMANS):
                draw_human(canvas, oy, frame, HUMANS[kind])
            elif kind == len(HUMANS):
                draw_mutant(canvas, oy, frame)
            else:
                draw_ghoul(canvas, oy, frame)

    save_png(canvas, 'enemies')


# ---- Wildlife -------------------------------------------------------------------

CREATURE_PALETTE = [
    (40, 32, 32),       # 1 outline
    (168, 176, 88),     # 2 gecko
    (112, 120, 56),     # 3 gecko dark
    (200, 144, 128),    # 4 mole rat
    (144, 96, 88),      # 5 mole rat dark
    (232, 216, 184),    # 6 teeth, light
    (184, 144, 96),     # 7 bighorner
    (128, 96, 64),      # 8 bighorner dark
    (152, 80, 48),      # 9 radscorpion
    (96, 52, 36),       # 10 radscorpion dark
    (56, 56, 88),       # 11 cazador body
    (224, 128, 48),     # 12 cazador orange
    (200, 208, 216),    # 13 wing
    (216, 48, 40),      # 14 eye red
    (96, 80, 64),       # 15 horn
]

CREATURE_FRAMES = 4


def dead(frame):
    return frame == 3


def draw_gecko(canvas, oy, frame):
    step = (1, -1, 0, 0)[frame]
    y = oy + (20 if dead(frame) else 14)

    if dead(frame):
        canvas.ellipse(15, y, 7, 2.5, 2)
        canvas.line(8, y, 2, y + 1, 3)
        canvas.ellipse(23, y, 3, 2, 2)
        canvas.rect(12, y - 3, 12, y - 2, 3)
        canvas.rect(17, y - 3, 17, y - 2, 3)
    else:
        canvas.line(9, y + 1, 1, y + 4 + step, 3)
        for x, phase in ((11, 1), (18, -1)):
            canvas.line(x, y + 2, x + step * phase * 2, y + 7, 3)
        canvas.ellipse(14, y, 6, 3, 2)
        canvas.rect(10, y - 2, 18, y - 2, 12)
        lift = -2 if frame == 2 else 0
        canvas.ellipse(22, y - 1 + lift, 3.5, 2.5, 2)
        canvas.set(23, y - 2 + lift, 14)

        if frame == 2:
            canvas.rect(24, y + lift, 26, y + lift, 6)

    canvas.outline(1, 0, oy, 31, oy + 23)


def draw_molerat(canvas, oy, frame):
    step = (1, -1, 0, 0)[frame]
    y = oy + 15

    if dead(frame):
        canvas.ellipse(15, y + 4, 8, 3, 4)
        canvas.rect(8, y + 6, 22, y + 6, 5)
        canvas.rect(23, y + 3, 24, y + 4, 6)
    else:
        canvas.line(7, y + 2, 2, y + 3, 5)
        for x, phase in ((10, 1), (19, -1)):
            canvas.line(x, y + 3, x + step * phase, y + 7, 5)
        canvas.ellipse(14, y, 8, 5, 4)
        canvas.ellipse(13, y + 2, 7, 3, 5)
        canvas.ellipse(22, y - 1, 3.5, 3, 4)
        canvas.set(23, y - 2, 1)
        bite = 1 if frame == 2 else 0
        canvas.rect(25, y, 25, y + 2 + bite, 6)
        canvas.rect(24, y, 24, y + 2 + bite, 6)

    canvas.outline(1, 0, oy, 31, oy + 23)


def draw_bighorner(canvas, oy, frame):
    step = (1, -1, 0, 0)[frame]
    y = oy + 11

    if dead(frame):
        canvas.ellipse(15, y + 8, 11, 4, 7)
        canvas.ellipse(25, y + 8, 3, 3, 8)
        canvas.ellipse(26, y + 5, 3, 3, 15)
    else:
        for x, phase, color in ((7, 1, 8), (11, -1, 7), (19, 1, 8), (22, -1, 7)):
            canvas.rect(x + step * phase, y + 5, x + 1 + step * phase, y + 12, color)
        canvas.ellipse(14, y + 2, 10, 5, 7)
        canvas.ellipse(13, y, 8, 3, 6)
        charge = 2 if frame == 2 else 0
        canvas.ellipse(24, y - 1 + charge, 3.5, 3, 8)
        canvas.ellipse(23, y - 4 + charge, 3.5, 3.5, 15)
        canvas.ellipse(23, y - 4 + charge, 1.5, 1.5, 8)
        canvas.set(26, y - 1 + charge, 1)

    canvas.outline(1, 0, oy, 31, oy + 23)


def draw_radscorpion(canvas, oy, frame):
    step = (1, -1, 0, 0)[frame]
    y = oy + 16

    if dead(frame):
        canvas.ellipse(15, y + 3, 8, 3, 10)
        canvas.line(7, y + 3, 2, y + 5, 10)
        canvas.ellipse(24, y + 3, 3, 2, 9)
    else:
        for x in (10, 13, 16, 19):
            canvas.line(x, y + 1, x - 2 + step * (1 if x % 2 else -1), y + 6, 10)
        canvas.ellipse(15, y, 7, 3, 9)
        # Tail curled over the back, striking forward to attack
        strike = frame == 2
        canvas.line(8, y - 1, 5, y - 6, 9)
        canvas.line(5, y - 6, 8, y - 11, 9)
        canvas.line(8, y - 11, 14 if strike else 12, y - 12 if strike else y - 10, 9)
        canvas.set(15 if strike else 13, y - 11 if strike else y - 9, 6)
        # Claws
        reach = 3 if strike else 0
        canvas.line(21, y, 25 + reach, y - 2, 10)
        canvas.ellipse(27 + reach, y - 2, 2.5, 1.5, 9)
        canvas.set(22, y - 1, 14)

    canvas.outline(1, 0, oy, 31, oy + 23)


def draw_cazador(canvas, oy, frame):
    y = oy + 11

    if dead(frame):
        canvas.ellipse(15, oy + 19, 6, 2.5, 11)
        canvas.ellipse(10, oy + 19, 3, 2, 12)
        canvas.rect(14, oy + 17, 20, oy + 17, 13)
    else:
        up = frame in (0, 2)
        canvas.ellipse(15, y - 5 if up else y + 3, 5, 3, 13)
        canvas.ellipse(8, y + 2, 5, 3.5, 12)
        canvas.rect(5, y + 1, 11, y + 1, 11)
        canvas.rect(5, y + 3, 11, y + 3, 11)
        canvas.ellipse(16, y, 4, 2.5, 11)
        canvas.ellipse(21, y - 1, 2.5, 2.5, 11)
        canvas.set(22, y - 2, 14)
        stinger = 3 if frame == 2 else 0
        canvas.line(3, y + 4, 1 + stinger, y + 7 + stinger, 11)
        for x in (14, 17):
            canvas.line(x, y + 2, x - 1, y + 5, 11)

    canvas.outline(1, 0, oy, 31, oy + 23)


CREATURES = [draw_gecko, draw_molerat, draw_bighorner, draw_radscorpion, draw_cazador]


def make_creatures():
    canvas = Canvas(32, 24 * CREATURE_FRAMES * len(CREATURES), CREATURE_PALETTE)

    for kind, draw in enumerate(CREATURES):
        for frame in range(CREATURE_FRAMES):
            draw(canvas, (kind * CREATURE_FRAMES + frame) * 24, frame)

    save_png(canvas, 'creatures')


# ---- Cover and marks ---------------------------------------------------------------

COVER_PALETTE = [
    (40, 32, 32),       # 1 outline
    (168, 136, 104),    # 2 rock light
    (136, 104, 80),     # 3 rock
    (96, 72, 56),       # 4 rock dark
    (152, 96, 64),      # 5 rust
    (112, 64, 48),      # 6 rust dark
    (72, 72, 80),       # 7 tire / window
    (208, 184, 136),    # 8 highlight
]


def make_cover():
    canvas = Canvas(32, 16 * 3, COVER_PALETTE)

    for index, (cx, rx) in enumerate(((16, 14), (15, 13))):
        oy = index * 16
        canvas.ellipse(cx, oy + 13, rx, 11, 3)
        canvas.ellipse(cx - 3, oy + 10, rx - 6, 6, 2)
        canvas.rect(1, oy + 13, 30, oy + 15, 4)
        canvas.line(cx + 4, oy + 5, cx + 7, oy + 12, 4)
        canvas.set(cx - 6, oy + 6, 8)

        # The rock's round bottom is buried: clear what spilled into the next frame
        canvas.rect(0, oy + 16, 31, oy + 31, 0)

    # A burned-out car
    oy = 32
    canvas.rect(1, oy + 7, 30, oy + 13, 5)
    canvas.rect(7, oy + 2, 23, oy + 7, 5)
    canvas.rect(9, oy + 3, 14, oy + 6, 7)
    canvas.rect(16, oy + 3, 21, oy + 6, 7)
    canvas.rect(1, oy + 11, 30, oy + 12, 6)
    canvas.ellipse(7, oy + 14, 3, 2, 7)
    canvas.ellipse(24, oy + 14, 3, 2, 7)
    canvas.outline(1)
    save_png(canvas, 'cover')


MARKS_PALETTE = [
    (40, 32, 32),       # 1 outline
    (255, 240, 160),    # 2 spark
    (240, 160, 64),     # 3 spark orange
    (200, 184, 152),    # 4 dust
    (150, 136, 112),    # 5 dust dark
    (232, 72, 56),      # 6 warning red
    (255, 255, 255),    # 7 white
]


def make_marks():
    canvas = Canvas(16, 16 * 3, MARKS_PALETTE)

    # Hit: a star-shaped spark
    for angle in range(8):
        a = angle * math.pi / 4
        length = 7 if angle % 2 == 0 else 4
        canvas.line(8, 8, round(8 + length * math.cos(a)), round(8 + length * math.sin(a)), 3)
    canvas.ellipse(8, 8, 2.5, 2.5, 2)

    # Miss: a puff of dust
    canvas.ellipse(6, 26, 4, 3, 4)
    canvas.ellipse(10, 25, 4, 4, 4)
    canvas.ellipse(8, 28, 5, 2, 5)

    # Warning: a red "!" in a diamond, over someone about to shoot
    for y in range(16):
        half = 7 - abs(7.5 - y)
        canvas.rect(round(8 - half), 32 + y, round(7 + half), 32 + y, 6)
    canvas.rect(7, 36, 8, 43, 7)
    canvas.rect(7, 45, 8, 46, 7)
    canvas.outline(1)
    save_png(canvas, 'marks')


# ---- Sounds ------------------------------------------------------------------------

def write_wav(name, samples, rate=16000):
    import wave
    path = os.path.join(IMG_OUT, '..', 'audio', name + '.wav')

    with wave.open(path, 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(1)
        out.setframerate(rate)
        out.writeframes(bytes(max(0, min(255, int(128 + sample * 127))) for sample in samples))


def make_sounds():
    import random
    noise = random.Random(7)
    rate = 16000

    # Hit: a short, low thump
    hit = []
    for i in range(int(rate * 0.12)):
        t = i / rate
        envelope = math.exp(-t * 40)
        hit.append(envelope * (0.7 * math.sin(2 * math.pi * (140 - 500 * t) * t) + 0.3 * (noise.random() * 2 - 1)))
    write_wav('hit', hit)

    # Hurt: a rough, falling growl
    hurt = []
    for i in range(int(rate * 0.3)):
        t = i / rate
        envelope = min(t * 30, 1) * math.exp(-t * 8)
        tone = 1 if math.sin(2 * math.pi * (220 - 300 * t) * t) > 0 else -1
        hurt.append(envelope * (0.5 * tone + 0.3 * (noise.random() * 2 - 1)))
    write_wav('hurt', hurt)

    # Click: an empty gun
    click = [(0.8 if i < 40 else 0) * (1 if (i // 4) % 2 else -1) * math.exp(-i / 60) for i in range(int(rate * 0.05))]
    write_wav('click', click)


if __name__ == '__main__':
    os.makedirs(IMG_OUT, exist_ok=True)
    make_enemies()
    make_creatures()
    make_cover()
    make_marks()
    make_sounds()
    print('Minigame art written to web/assets/img/')
