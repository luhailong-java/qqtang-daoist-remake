"""Paint the Frost Civet's four-direction ground motion for Pet25051."""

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
    'civetFaceAndFourDirectionBodyWeight': 'assets/creatures/spring-native-moss-civet-role128-v1/30082-move.png',
    'ashFurBlazeAndJadeGreenEyes': 'assets/items/petcards/icons/28037-qingtuan-cat-fortune-card.png',
}
PELT = ('#6e829d', '#bacbd0', '#5b6c87')
RING = ('#51647f', '#8898aa', '#4e607b')
FAR = ('#697993', '#a7b6bf', '#5b697e')
CREAM = ('#b5b1b4', '#fff0d8', '#8d99a9')
EAR = ('#a97694', '#e9b0b3', '#84678c')
JADE = ('#558780', '#b3c69b', '#4c7776')
BRASS = ('#a98455', '#e7cb90', '#8c705c')
STANCE = (0, 13, 21, -4, -19, -10)
NOD = (0, -3, -5, 0, 2, 4)


def tail(pic, x, y, side, rear, grown, phase):
    if not side and not rear:
        return
    swing = STANCE[phase]*.36
    knots = [(x - 42, y + 8), (x - 62, y - 8), (x - 74 - swing, y - 33),
             (x - 69 - swing, y - (68 if grown else 46)), (x - 54, y - (81 if grown else 56))] if side else [
             (x, y + 26), (x + 14, y + 20), (x + 30 + swing, y - 2),
             (x + 39 + swing, y - 26), (x + 35, y - (49 if grown else 38))]
    outline_line(pic, knots, '#aebbc4', '#62708a', 20 if grown else 14)
    for i, (a, b) in enumerate(knots[1:]):
        if i % 2 == 0:
            oval(pic, (a, b), (19 if grown else 14, 21 if grown else 13), RING)
    oval(pic, knots[-1], (23 if grown else 16, 20 if grown else 15), CREAM)


def foot(pic, hip, drift, side, near, ground, grown):
    x, y = hip
    toe = (x + drift*(.86 if side else .26), ground - max(0, drift)*.47)
    knee = ((x + toe[0])/2 - (5 if side else 0), toe[1] - (22 if grown else 16))
    mat = PELT if near else FAR
    outline_line(pic, [hip, knee, toe], mat[1], mat[2], 13)
    oval(pic, (toe[0] + (4 if side else 0), toe[1]), (28 if grown else 24, 16), CREAM if near else FAR)
    ImageDraw.Draw(pic).line((toe[0] - 4, toe[1] - 1, toe[0] - 3, toe[1] + 5), fill='#9294a4', width=3)


def cat_face(pic, x, y, side, rear, grown, phase, moving):
    for sign in (-1, 1):
        ex = x + sign*(26 if side else 39)
        flex = STANCE[phase]*sign*.21
        tip = (1 + flex, -57 if grown else -38)
        form = [(-16, 10), (-15, -17), tip, (19, -32 if grown else -23), (24, -8), (28, 11)]
        shade(pic, translated(form, ex, y - 20), *PELT, poly=True)
        if grown:
            tufts = [(-7 + flex, -45), (0 + flex, -66), (5 + flex, -58),
                     (13 + flex, -60), (10 + flex, -43), (6, -37)]
            shade(pic, translated(tufts, ex, y - 20), *RING, poly=True)
        if not rear:
            inside = [(-9, 5), (-8, -13), (2 + flex, -39 if grown else -29), (12, -21), (14, 0)]
            shade(pic, translated(inside, ex, y - 20), *EAR, poly=True)
    oval(pic, (x, y), (107 if side else 115, 83 if grown else 90), PELT)
    d = ImageDraw.Draw(pic)
    for side_sign in (-1, 1):
        anchor = x + side_sign*18
        mark = [(-9, -8), (4, -13), (7, -1), (-2, 11), (-7, 7)]
        shade(pic, [(anchor + side_sign*a, y - 26 + b) for a,b in mark], *RING, poly=True)
    if rear:
        d.arc((x - 30, y - 15, x + 31, y + 27), 23, 151, fill='#a8b8c2', width=4)
        return
    fx = x + (21 if side else 0)
    oval(pic, (fx, y + 14), (70 if side else 93, 58), CREAM)
    for ex in ([fx + 10] if side else [fx - 22, fx + 23]):
        if phase == 4 and not moving:
            d.arc((ex - 9, y - 7, ex + 9, y + 14), 201, 345, fill='#56677c', width=4)
        else:
            oval(pic, (ex, y + 3), (19 if grown else 21, 21 if grown else 23), JADE)
            d.ellipse((ex - 5, y - 5, ex + 5, y + 10), fill='#485a70')
            d.ellipse((ex - 5, y - 4, ex, y), fill='#f7ead1')
        d.ellipse((ex - 11, y + 12, ex + 8, y + 18), fill='#d6a9ae')
    mx = fx + (17 if side else 0)
    d.polygon([(mx - 7, y + 10), (mx + 7, y + 10), (mx, y + 17)], fill='#926b85')
    d.arc((mx - 12, y + 13, mx + 11, y + 27), 17, 163, fill='#928097', width=4)


def civet(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    grown = model == 84
    drift = STANCE[phase] if moving else NOD[phase]
    y = 162 + (NOD[phase] if moving else phase - 2)
    x = 109 if side else 121
    tail(pic, x, y, side, rear, grown, phase)
    for sign in (-1, 1):
        fx = x + sign*(37 if side else 22)
        foot(pic, (fx, y + 15), drift*sign, side, False, 217, grown)
    oval(pic, (x, y + 10), (133 if side and grown else 115 if side else 93, 72 if grown else 65), PELT)
    for i, dx in enumerate((-34, -15, 5)):
        band = [(-8, -5), (-4, -16 - i), (7, -20), (9, -5), (4, 10), (-5, 2)]
        tx = x + (dx if side else dx + 14)
        shade(pic, translated(band, tx, y + (7 if rear else -10)), *RING, poly=True)
    for sign in (-1, 1):
        fx = x + sign*(44 if side else 25)
        foot(pic, (fx, y + 27), -drift*sign, side, True, 229, grown)
    hx = 154 if side else 121
    hy = y - (44 if grown else 34)
    cat_face(pic, hx, hy, side, rear, grown, phase, moving)
    if grown:
        tie = [(-34, -5), (-14, 2), (16, -7), (32, -9), (37, 4), (19, 10), (-8, 15), (-29, 10)]
        shade(pic, translated(tie, hx - (6 if side else 0), hy + 41), *JADE, poly=True)
        if not rear:
            oval(pic, (hx + (12 if side else 0), hy + 54), (20, 17), BRASS)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    MOTION['build'](HERE, 'Frost Civet stages for Pet25051', ((25051,), 83, 84), civet,
                    REFERENCES, parser.parse_args().check, ground_rgb=(0, 0, 0))
