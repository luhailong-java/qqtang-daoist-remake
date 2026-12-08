"""Paint the Amber Blossom floating bud and its mature petal fan for Pet25045."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-frost-lantern-v1/ground_shadow.py'))
BASE = MOTION['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'blossomSpiritFaceAndRoundedFlowerEdges': 'assets/creatures/spring-native-lotus-lantern-role126-v1/30078-idle.png',
    'amberPetalsAndGreenSepals': 'assets/items/hats/cloud-roaming-a/35-golden-blossom-wreath.png',
}
PETAL = ('#b57442', '#f4c477', '#8d644b')
PALE = ('#e0a16c', '#ffe1a4', '#be8b55')
BACK = ('#946445', '#ce986d', '#835d4c')
EDGE = ('#b55e57', '#ec9a70', '#94554e')
FLESH = ('#d79375', '#ffdeb1', '#a57766')
LEAF = ('#669176', '#b2ca94', '#547965')
GOLD = ('#b1874f', '#efd18c', '#98714e')
WALNUT = ('#785244', '#b47751', '#654740')
PINK = ('#d69592', '#f3bdae', '#b67c79')
WING = (1, .83, .55, .56, .61, .88)
WAVE = (0, -10, -16, -3, 9, 11)
BOB = (0, -4, -6, -1, 3, 5)


def fan(pic, x, y, sign, phase, grown, rear, far):
    wing = WING[phase] if grown else .93*WING[phase]
    vertical = WAVE[phase] * sign

    def anchor(dx, dy):
        return x + sign*dx*wing, y + dy + vertical*dx/70

    branches = [(0, 9), (20, -27), (42, -54), (65, -61), (78 if grown else 67, -48),
                (73 if grown else 61, -26), (91 if grown else 75, -13), (81, 9), (65, 21),
                (45, 24), (36, 41), (19, 32), (-3, 24)]
    shell = [anchor(dx, dy) for dx, dy in branches]
    shade(pic, shell, *(BACK if far or rear else EDGE if grown else PETAL), poly=True)
    veins = [(7, 10), (20, -23), (43, -49), (61, -52), (70, -37), (55, -16), (29, 4), (14, 18)]
    shade(pic, [anchor(dx, dy) for dx, dy in veins], *(PETAL if rear else PALE), poly=True)
    d = ImageDraw.Draw(pic)
    for tips in (((11, 14), (36, -14), (65, -48)), ((20, 16), (45, 10), (75, -7))):
        d.line([anchor(dx, dy) for dx, dy in tips], fill='#f5d394' if not far else '#c79b71', width=5, joint='curve')
    if grown:
        base = [(0, 5), (14, -9), (36, -6), (44, 7), (25, 23), (9, 19)]
        shade(pic, [anchor(dx, dy) for dx, dy in base], *LEAF, poly=True)


def cap(pic, x, y, side, rear, grown, phase):
    bend = WAVE[phase]*.56
    leaves = [(-28, 8), (-29, -9), (-17, -28), (-9, -40 if grown else -29),
              (5 + bend, -44 if grown else -31), (23, -33), (33, -14), (31, 7), (8, 18)]
    shade(pic, translated(leaves, x, y), *(LEAF if rear else PETAL), poly=True)
    leaf = [(-8, 8), (-17, -7), (-14, -26), (-4 + bend, -38), (11, -21), (16, -8), (6, 8)]
    shade(pic, translated(leaf, x + (12 if side else 4), y - 1), *LEAF, poly=True)
    xs = (x - 8,) if side else (x - 19, x, x + 18)
    for i, px in enumerate(xs):
        oval(pic, (px, y + 6 - (4 if i == 1 else 0)), (22 if grown else 15, 18 if grown else 13), GOLD)
        if grown and i == 1:
            oval(pic, (px, y + 1), (12, 10), EDGE)


def portrait(pic, x, y, side, rear, grown, phase, moving):
    oval(pic, (x, y), (101 if side else 111, 96 if grown else 103), PETAL)
    d = ImageDraw.Draw(pic)
    if rear:
        ribs = [(-32, 7), (-32, -14), (-3, -30), (22, -27), (38, -10), (38, 14)]
        d.line(translated(ribs, x, y), fill='#f1c989', width=5, joint='curve')
        for sign in (-1, 1):
            d.arc((x + sign*16 - 18, y - 15, x + sign*16 + 18, y + 22), 21, 150, fill='#f3cc91', width=4)
        return
    fx = x + (17 if side else 0)
    oval(pic, (fx, y + 8), (76 if side else 86, 81 if grown else 84), FLESH)
    locks = [(-39, -6), (-35, -28), (-19, -42), (0, -45), (24, -38), (37, -22), (35, -11),
             (20, -19), (9, -11), (-5, -16), (-19, -7), (-31, -12)]
    shade(pic, translated(locks, fx - (5 if side else 0), y), *WALNUT, poly=True)
    for ex in ([fx + 11] if side else [fx - 22, fx + 22]):
        if phase == 4 and not moving:
            d.arc((ex - 9, y - 4, ex + 9, y + 14), 211, 333, fill='#744d54', width=4)
        else:
            d.ellipse((ex - 9, y - 8, ex + 9, y + 13), fill='#6b4848')
            d.ellipse((ex - 6, y + 3, ex + 6, y + 11), fill='#bc8b5c')
            d.ellipse((ex - 6, y - 5, ex, y - 1), fill='#fff5d5')
        oval(pic, (ex + (1 if side else 0), y + 17), (21, 13), PINK)
    mx = fx + (19 if side else 0)
    d.arc((mx - 10, y + 15, mx + 11, y + 32), 10, 162, fill='#ad695d', width=4)


def bloom(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    grown = model == 72
    swing = WAVE[phase]*(1 if moving else .67)
    y = 143 + (BOB[phase] if moving else phase - 2)
    x = 119
    if side:
        fan(pic, x - 13, y + 2, -1, phase, grown, rear, False)
        fan(pic, x - 1, y - 6, -1, (phase + 1) % 6, False, rear, True)
    else:
        fan(pic, x - 23, y + 4, -1, phase, grown, rear, rear)
        fan(pic, x + 22, y + 6, 1, phase, grown, rear, not rear)
    for sign in (-1, 1):
        toe = (x + sign*23 + swing*.22, y + 64 - max(0, swing*sign)*.4)
        outline_line(pic, [(x + sign*18, y + 27), toe], '#e6ba83', '#9c7360', 12)
        oval(pic, toe, (26, 18), EDGE if grown else PETAL)
    skirt = [(-31, -26), (22, -27), (35, -5), (45, 28), (28 + swing*.31, 46), (4, 42),
             (-16, 48), (-33, 35), (-48, 17)]
    shade(pic, translated(skirt, x, y), *(EDGE if grown else PETAL), poly=True)
    for shift in (-21, 1, 21):
        leaf = [(-11, -16), (1, -15), (13, -3), (15, 13), (6, 28), (-6, 27), (-15, 10)]
        shade(pic, translated(leaf, x + shift + swing*.2, y + 18), *(PALE if grown else GOLD), poly=True)
    for sign in (-1, 1):
        if rear or side and sign > 0:
            continue
        top = (x + sign*33, y - 13)
        palm = (top[0] + (20 if side else sign*11) + swing*.43, y + 12 - sign*swing*.3)
        outline_line(pic, [top, palm], '#e0b376', '#a2785e', 15)
        oval(pic, palm, (19, 17), FLESH)
    hx, hy = x + (23 if side else 0), y - (58 if grown else 53)
    portrait(pic, hx, hy, side, rear, grown, phase, moving)
    cap(pic, hx - (6 if side else 0), hy - 38, side, rear, grown, phase)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    MOTION['build'](HERE, 'Amber Blossom stages for Pet25045', ((25045,), 71, 72), bloom,
                    REFERENCES, parser.parse_args().check, flight=True)
