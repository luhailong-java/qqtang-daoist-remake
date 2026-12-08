"""Paint the Hazel Squirrel's low scurry and upright step for Pet25047."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-jade-shoot-hare-v1/ink_ground.py'))
BASE = MOTION['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'curledChesnutPaletteAndJadeKnot': 'assets/items/hats/cloud-masquerade-g/84-chestnut-cloud-coil-cap.png',
    'hazelnutShellContourAndWarmShade': 'assets/items/food/icons/26010-hazelnut-chocolate.png',
}
AMBER = ('#a15d40', '#e9a969', '#754937')
FAR = ('#925840', '#cd8d5c', '#744737')
STRIPE = ('#86503e', '#cb8d5d', '#754733')
CREAM = ('#d0a47b', '#ffe3b0', '#aa805c')
EAR = ('#bc856b', '#f0b494', '#a16c58')
GOLD = ('#ad7c4d', '#ebc889', '#8c6347')
JADE = ('#50807a', '#afc494', '#4f7066')
FACE = ('#67483e', '#ac7254', '#694940')
STEP = (0, 13, 23, 1, -20, -11)
BOB = (0, -3, -5, 0, 3, 4)


def brush(pic, x, y, side, rear, grown, phase, moving):
    sway = STEP[phase]*(.48 if moving else .28)
    if not side and not rear:
        x += 41
    if side and not grown:
        tail = [(0, 14), (-24, 8), (-46, -6), (-71 - sway, -20), (-84 - sway, -32),
                (-73 - sway, -39), (-50, -39), (-29, -24), (-12, -4), (9, 0)]
    else:
        tail = [(1, 24), (-15, 15), (-28, -7), (-47, -42), (-47 - sway, -70),
                (-35 - sway, -90), (-13 - sway, -103), (13, -97), (29, -77), (27, -57),
                (9, -51), (-10, -53), (-21, -46), (-11, -31), (10, -3)]
        if not grown:
            tail = [(dx*.79, dy*.64) for dx, dy in tail]
    material = STRIPE if rear else AMBER
    shade(pic, translated(tail, x, y), *material, poly=True)
    d = ImageDraw.Draw(pic)
    if side and not grown:
        strokes = [(-71, -30), (-52, -29), (-29, -16), (-13, -4)]
    else:
        strokes = [(-29, -57), (-16, -75), (8, -80), (14, -66)] if grown else [(-26, -41), (-13, -49), (8, -49)]
    d.line(translated(strokes, x - sway*.31, y), fill='#f2c189', width=5, joint='curve')


def ears_and_face(pic, x, y, side, rear, grown, phase, moving):
    for sign in (-1, 1):
        ex = x + sign*(26 if side else 39)
        nudge = STEP[phase]*.19*sign
        shape = [(-18, 6), (-13, -17), (-3, -28), (4 + nudge, -44 if grown else -32),
                 (20, -34 if grown else -26), (24, -13), (22, 9)]
        shade(pic, translated(shape, ex, y - 26), *AMBER, poly=True)
        if not rear:
            inset = [(-5, -2), (-3, -16), (6 + nudge, -33 if grown else -24), (15, -20), (16, -4)]
            shade(pic, translated(inset, ex, y - 26), *EAR, poly=True)
    oval(pic, (x, y), (104 if side else 121, 89 if grown else 95), AMBER)
    if rear:
        pen = ImageDraw.Draw(pic)
        pen.arc((x - 30, y - 25, x + 31, y + 15), 23, 162, fill='#e1a36c', width=5)
        return
    fx = x + (24 if side else 0)
    fox = [(0, -6), (25, -15), (41, 7), (35, 27), (13, 38), (-14, 30), (-34, 17), (-37, 3), (-21, -12)]
    shade(pic, translated(fox, fx, y + 5), *CREAM, poly=True)
    for ex in ([fx + 7] if side else [fx - 24, fx + 24]):
        d = ImageDraw.Draw(pic)
        if phase == 4 and not moving:
            d.arc((ex - 10, y - 7, ex + 10, y + 12), 195, 340, fill=FACE[0], width=4)
        else:
            oval(pic, (ex, y + 1), (20, 22), FACE)
            d.ellipse((ex - 6, y - 6, ex, y - 1), fill='#fff3d1')
        d.ellipse((ex - 10, y + 15, ex + 8, y + 21), fill='#e7ac8c')
    px = fx + (22 if side else 0)
    d = ImageDraw.Draw(pic)
    d.ellipse((px - 8, y + 9, px + 8, y + 19), fill='#81564b')
    d.arc((px - 12, y + 12, px + 11, y + 26), 8, 160, fill='#b27b62', width=4)


def nut_purse(pic, x, y, stroke):
    tie = [(-22, -25), (-7, -17), (3, -7), (10 + stroke, 8)]
    outline_line(pic, translated(tie, x, y), '#c6ca96', '#668376', 7)
    oval(pic, (x + 12 + stroke, y + 17), (47, 42), GOLD)
    oval(pic, (x + 12 + stroke, y + 9), (49, 22), STRIPE)
    outline_line(pic, [(x + 12 + stroke, y + 3), (x + 17 + stroke, y - 9)], '#d7b576', '#8c6346', 6)
    ImageDraw.Draw(pic).arc((x + 1 + stroke, y + 13, x + 28 + stroke, y + 30), 22, 163, fill='#f1cb8c', width=4)


def scurry(pic, x, y, side, stride):
    oval(pic, (x - (10 if side else 0), y + 13), (118 if side else 87, 66), AMBER)
    for sign in (-1, 1):
        for front in (-1, 1) if side else (1,):
            pace = stride*sign*front
            origin = x + (front*31 + sign*8 if side else sign*25)
            toe = (origin + pace*.66, y + 47 - max(0, pace)*.47 + 4*(sign == 1))
            outline_line(pic, [(origin, y + 23), toe], '#dca16f', '#9f6f54', 13)
            oval(pic, toe, (25, 17), CREAM if sign > 0 else FAR)


def upright(pic, x, y, side, rear, stride):
    for sign in (-1, 1):
        toe = (x + sign*(15 if side else 28) + stride*sign*(.86 if side else .26),
               y + 56 - max(0, stride*sign)*.55)
        outline_line(pic, [(x + sign*20, y + 27), (x + sign*23, toe[1] - 17), toe], '#cf905e', '#875641', 15)
        oval(pic, toe, (30, 17), CREAM)
    oval(pic, (x, y + 15), (98 if side else 104, 89), AMBER)
    if not rear:
        oval(pic, (x + (16 if side else 0), y + 19), (67, 71), CREAM)
    band = [(-37, -9), (-21, -13), (14, -8), (38, -14), (42, 0), (27, 11), (-10, 16), (-33, 11)]
    shade(pic, translated(band, x, y), *JADE, poly=True)
    if not rear:
        nut_purse(pic, x + (14 if side else 5), y + 18, stride*.21)
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        shoulder = (x + sign*32, y + 7)
        paw = (shoulder[0] + (25 if side else sign*18) + stride*.49, y + 25 - stride*sign*.33)
        outline_line(pic, [shoulder, paw], '#da9c69', '#986446', 15)
        oval(pic, paw, (22, 18), CREAM)


def squirrel(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    grown = model == 76
    y = (155 if grown else 159) + (BOB[phase] if moving else phase - 2)
    stride = STEP[phase] if moving else BOB[phase]
    x = (119 if grown else 109) if side else 119
    tail_x = x - ((33 if grown else 12) if side else 0)
    brush(pic, tail_x, y + 17, side, rear, grown, phase, moving)
    if grown:
        upright(pic, x, y, side, rear, stride)
    else:
        scurry(pic, x, y, side, stride)
    hx = x + ((13 if grown else 44) if side else 0)
    hy = y - (63 if grown else 26)
    ears_and_face(pic, hx, hy, side, rear, grown, phase, moving)
    if not grown and not rear:
        oval(pic, (hx + (8 if side else 0), y + 17), (23, 16), JADE)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    MOTION['build'](HERE, 'Hazel Squirrel stages for Pet25047', ((25047,), 75, 76), squirrel,
                    REFERENCES, parser.parse_args().check, ground_rgb=(51, 51, 51))
