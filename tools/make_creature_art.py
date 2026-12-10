#!/usr/bin/env python3
"""
Draws the wildlife of the trail in the game's newer style: flat shapes, three tones, no
outlines. These are the animals you hunt and the ones that come at you.

    creatures_hd.png    64x48 frames, four per animal (moving, moving, attacking, dead),
                        all facing right, in this order:
                        0 a big desert lizard     1 a burrowing giant rat
                        2 a shaggy horned ram     3 a giant scorpion
                        4 a giant wasp

Run it from the project folder:   python3 tools/make_creature_art.py
"""
import math
import os

from PIL import Image

from make_crew_art import darker, tones
from make_wagon_art import IMG_OUT, Pad, sheet

W, H, GROUND = 64, 48, 46


def flipped_dead(image):
    """On its back, legs in the air."""
    turned = image.transpose(Image.FLIP_TOP_BOTTOM)
    box = turned.getbbox()
    out = Image.new('RGBA', image.size, (0, 0, 0, 0))
    out.paste(turned.crop(box), (box[0], GROUND + 1 - (box[3] - box[1])))
    return out


def lizard(step, attack=False):
    p = Pad(W, H)
    skin, belly, crest = (112, 150, 84), (188, 190, 120), (196, 110, 60)
    stride = (3, -3)[step] if not attack else 0
    rear = 4 if attack else 0                                         # rearing up to bite
    # tail, held out behind
    p.shape([(2, 34), (20, 30 - rear // 2), (22, 37 - rear // 2), (4, 37)], skin, split=14)
    for x, swing in ((24, -stride), (44, stride)):                    # far legs
        p.limb((x, 36 - rear // 2), (x + swing, GROUND - 2), 4, darker(skin, 0.7), flat=True)
    p.shape([(18, 27), (46, 24 - rear), (50, 30 - rear), (48, 38 - rear // 2), (20, 39)], skin, split=42)
    p.box(22, 36, 46, 38 - rear // 2, belly, flat=True)
    for x in range(22, 46, 5):                                        # a crest down its back
        p.shape([(x, 26 - rear * (x - 18) / 30), (x + 2, 21 - rear * (x - 18) / 30), (x + 4, 26 - rear * (x - 18) / 30)], crest, flat=True)
    for x, swing in ((22, stride), (42, -stride)):                    # near legs
        p.limb((x, 36 - rear // 2), (x + swing, GROUND - 2), 5, skin)
        p.box(x + swing - 2, GROUND - 1, x + swing + 4, GROUND, darker(skin, 0.6), flat=True)
    # neck and head
    hy = 18 - rear
    p.limb((47, 28 - rear), (52, hy + 6), 7, skin)
    p.box(48, hy, 61, hy + 8, skin, split=58)
    if attack:
        p.shape([(54, hy + 6), (63, hy + 4), (63, hy + 12), (54, hy + 10)], (150, 60, 60), flat=True)    # jaws wide
        for x in (57, 60):
            p.box(x, hy + 5, x, hy + 6, (240, 236, 220), flat=True)
    else:
        p.box(52, hy + 6, 62, hy + 8, belly, flat=True)
    p.box(55, hy + 2, 56, hy + 3, (250, 220, 90), flat=True)                                             # a yellow eye
    p.dot(56, hy + 3, (30, 30, 30))
    return p.im


def rat(step, attack=False):
    p = Pad(W, H)
    skin, pale = (178, 132, 122), (214, 176, 164)
    stride = (2, -2)[step] if not attack else 0
    lunge = 4 if attack else 0
    p.limb((6, 38), (0, 42), 2, pale, flat=True)                                                        # a bare tail
    for x, swing in ((16, -stride), (40 + lunge, stride)):
        p.limb((x, 38), (x + swing, GROUND - 1), 4, darker(skin, 0.7), flat=True)
    p.shape([(6, 32), (14, 24), (36, 22), (48 + lunge, 26), (50 + lunge, 38), (44, 42), (10, 42), (5, 38)], skin, split=40)
    for x in range(12, 40, 6):
        p.box(x, 26 + (x % 4), x + 2, 26 + (x % 4), darker(skin, 0.8), flat=True)                       # folds in its hide
    for x, swing in ((12, stride), (36 + lunge, -stride)):
        p.limb((x, 38), (x + swing, GROUND - 1), 5, skin)
        p.box(x + swing - 2, GROUND - 1, x + swing + 3, GROUND, (240, 230, 210), flat=True)             # digging claws
    hx = 46 + lunge
    p.shape([(hx, 24), (hx + 10, 26), (hx + 16, 32), (hx + 16, 37), (hx + 4, 40), (hx - 2, 34)], skin, split=hx + 12)
    p.box(hx + 14, 32, hx + 17, 35, (224, 150, 150), flat=True)                                         # a pink nose
    p.box(hx + 2, 21, hx + 6, 25, pale, flat=True)                                                      # an ear
    p.box(hx + 8, 29, hx + 9, 30, (30, 24, 24), flat=True)
    if attack:
        p.box(hx + 11, 37, hx + 16, 41, (130, 50, 54), flat=True)
    p.box(hx + 13, 36, hx + 14, 39, (246, 240, 220), flat=True)                                         # the long front teeth
    return p.im


def ram(step, attack=False):
    p = Pad(W, H)
    wool, hide, horn = (176, 150, 116), (122, 92, 70), (214, 200, 168)
    stride = (3, -3)[step] if not attack else 0
    duck = 5 if attack else 0                                                                           # head down to charge
    for x, swing in ((18, -stride), (42, stride)):
        p.limb((x, 32), (x + swing, GROUND - 2), 4, darker(hide, 0.7), flat=True)
    p.shape([(8, 14), (20, 8), (44, 8), (52, 14), (52, 30), (44, 34), (12, 34), (7, 28)], wool, split=42)
    for x in range(10, 50, 6):                                                                          # shaggy wool, in hanks
        p.box(x, 33, x + 3, 36 + (x % 5) // 2, darker(wool, 0.82), flat=True)
        p.box(x + 1, 14 + (x % 7), x + 2, 15 + (x % 7), darker(wool, 0.88), flat=True)
    p.box(4, 16, 8, 22, darker(wool, 0.8), flat=True)                                                   # a stub of a tail
    for x, swing in ((14, stride), (38, -stride)):
        p.limb((x, 32), (x + swing, GROUND - 2), 5, hide)
        p.box(x + swing - 2, GROUND - 1, x + swing + 3, GROUND, (50, 42, 44), flat=True)
    hy = 12 + duck
    p.box(48, hy, 60, hy + 14, hide, split=57)
    p.box(56, hy + 9, 62, hy + 14, darker(hide, 1.25), flat=True)                                       # muzzle
    p.box(54, hy + 5, 55, hy + 6, (30, 24, 24), flat=True)
    p.oval(42, hy - 6, 56, hy + 8, horn, split=52)                                                      # a great curled horn
    p.oval(46, hy - 2, 52, hy + 4, hide, flat=True)
    p.box(50, hy + 5, 53, hy + 9, horn, flat=True)
    return p.im


def scorpion(step, attack=False):
    p = Pad(W, H)
    shell, joint, sting = (150, 110, 70), (104, 74, 52), (214, 190, 90)
    lift = (0, 1)[step]
    for i, x in enumerate((20, 27, 34, 41)):                                                            # eight legs, four showing
        up = (i + step) % 2
        p.limb((x, 36), (x - 4, 31 - up), 2, joint, flat=True)
        p.limb((x - 4, 31 - up), (x - 7, GROUND - up * 2), 2, joint, flat=True)
        p.limb((x + 2, 38), (x + 7, GROUND - (1 - up) * 2), 2, shell, flat=True)
    p.shape([(14, 30), (22, 26), (44, 27), (50, 32), (46, 40), (18, 40)], shell, split=40)               # the body, in plates
    for x in (24, 31, 38):
        p.box(x, 27, x, 39, joint, flat=True)
    # the tail, arched up and over; struck forward when it attacks
    tail = [(16, 32), (8, 24), (8, 12), (16, 5), (26, 6)] if not attack else [(16, 32), (10, 22), (16, 10), (30, 6), (44, 12)]
    for a, b in zip(tail, tail[1:]):
        p.limb((a[0], a[1] - lift), (b[0], b[1] - lift), 5, shell)
        p.oval(b[0] - 3, b[1] - 3 - lift, b[0] + 3, b[1] + 3 - lift, joint, flat=True)
    tip = tail[-1]
    p.shape([(tip[0], tip[1] - 2 - lift), (tip[0] + 8, tip[1] + 3 - lift), (tip[0], tip[1] + 3 - lift)], sting, flat=True)
    # claws out in front
    for y, reach in ((30, 0), (36, 2)):
        open_ = 3 if attack else 1
        p.limb((48, y + 2), (56 + reach, y), 3, joint, flat=True)
        p.shape([(55 + reach, y - 3 - open_), (63, y - 2 - open_), (60, y)], shell, flat=True)
        p.shape([(55 + reach, y + 1), (63, y + 2 + open_), (58, y + 3)], shell, flat=True)
    p.box(47, 30, 48, 31, (30, 24, 24), flat=True)
    return p.im


def wasp(step, attack=False):
    p = Pad(W, H)
    amber, black, wing = (224, 150, 54), (50, 40, 44), (190, 214, 226)
    hover = (0, 8)[step] if not attack else 0                          # it bobs as it flies
    y = 14 + hover
    beat = step if not attack else 1
    # wings: up on one beat, down on the next
    for dx in (0, 6):
        if beat == 0:
            p.shape([(24 + dx, y + 4), (14 + dx, y - 12), (26 + dx, y - 13), (32 + dx, y + 3)], wing, split=28 + dx)
        else:
            p.shape([(24 + dx, y + 4), (8 + dx, y - 2), (12 + dx, y - 8), (32 + dx, y + 2)], wing, split=24 + dx)
    # the abdomen, striped, curling under to the sting
    p.shape([(2, y + 10), (10, y + 4), (26, y + 5), (26, y + 16), (12, y + 20), (4, y + 18)], amber, split=20)
    for x in (8, 14, 20):
        p.box(x, y + 6, x + 2, y + 18, black, flat=True)
    p.shape([(4, y + 18), (0, y + 24 if not attack else y + 28), (7, y + 19)], black, flat=True)
    p.oval(24, y + 2, 40, y + 16, black, split=36)                     # thorax
    for x in (28, 33, 38):                                             # legs dangling
        p.limb((x, y + 14), (x + 3, y + 24), 1.6, black, flat=True)
    p.oval(38, y + 1, 52, y + 14, amber, split=48)                     # head
    p.oval(44, y + 3, 51, y + 10, black, flat=True)                    # a great dark eye
    p.limb((46, y + 2), (52, y - 5), 1.4, black, flat=True)            # feelers
    p.box(48, y + 11, 52, y + 14 + (2 if attack else 0), (120, 60, 40), flat=True)
    return p.im


ANIMALS = (lizard, rat, ram, scorpion, wasp)


def main():
    frames = []
    for animal in ANIMALS:
        frames += [animal(0), animal(1), animal(0, attack=True), flipped_dead(animal(0))]
    sheet(frames).save(os.path.join(IMG_OUT, 'creatures_hd.png'))
    print('Wildlife written to web/assets/img/')


if __name__ == '__main__':
    main()
