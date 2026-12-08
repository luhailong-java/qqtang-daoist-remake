"""Paint Jade Night Bat's hovering and travelling wing beats on Pet25034."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
SHADOW = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-moon-harp-v1/shadowed_bgra.py'))
BASE = SHADOW['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'violetWingMembraneGoldEyesAndMoonNecklet': 'assets/items/petcards/icons/28046-jade-night-bat-card.png',
}
FUR = ('#404048', '#737781', '#393744')
DEEP = ('#454456', '#7c7381', '#3d3a48')
MEMBRANE = ('#5b465c', '#a47b94', '#3f3b4d')
FAR = ('#484455', '#72647c', '#403b50')
EAR = ('#955f71', '#dba5a3', '#755867')
CREAM = ('#ad9e90', '#eee2bf', '#887a76')
GOLD = ('#a8864f', '#f1d698', '#7e6852')
JADE = ('#4f826f', '#a6c59a', '#426957')
SPAN = (.92, .71, .55, .98, .98, .92)
LIFT = (-4, -16, 9, 12, -7, 7)
FLIGHT = (0, -6, -10, -3, 2, 4)


def membrane(pic, root, sign, reach, rise, adult, far):
    x, y = root
    wing = 91 if adult else 83

    def landmark(dx, dy):
        return (x + sign*dx*reach, y + dy + rise*(dx/wing))

    wrists = [(0, 6), (15, -19), (39, -40), (wing - 22, -42), (wing, -52),
              (wing - 8, -23), (wing - 2, 15), (wing - 30, 3), (wing - 35, 28),
              (wing - 55, 13), (wing - 60, 39), (20, 23), (6, 35)]
    shade(pic, [landmark(dx, dy) for dx, dy in wrists], *(FAR if far else MEMBRANE), poly=True)
    d = ImageDraw.Draw(pic)
    for k, (dx, dy) in enumerate(((wing, -52), (wing - 2, 15), (wing - 35, 28), (wing - 60, 39))):
        spring = [(0, 9), (34 if k < 2 else 22, -24 if k == 0 else -10), (dx, dy)]
        d.line([landmark(a, b) for a, b in spring], fill='#b6849b' if not far else '#8b758e', width=4, joint='curve')
    if adult and not far:
        for dx, dy in ((wing - 12, -33), (wing - 25, -5), (wing - 44, 8)):
            cx, cy = landmark(dx, dy)
            d.ellipse((cx - 3, cy - 2, cx + 2, cy + 2), fill='#d2b897')


def ears(pic, x, y, side, rear, adult, phase):
    for sign in (-1, 1):
        ex = x + sign*(29 if not side else 22) - (4 if side else 0)
        lift = FLIGHT[phase]*sign*.43
        outer = [(-7, 8), (-15, -12), (-13, -24), (4 + lift, -43 if adult else -34),
                 (18 + lift, -50 if adult else -37), (22, -24), (18, -8), (6, 12)]
        shade(pic, [(ex + sign*dx, y + dy) for dx, dy in outer], *FUR, poly=True)
        if not rear:
            inset = [(-5, 2), (-7, -11), (0, -24), (13 + lift, -38 if adult else -28),
                     (15, -21), (9, -6), (1, 2)]
            shade(pic, [(ex + sign*dx, y + dy) for dx, dy in inset], *EAR, poly=True)


def portrait(pic, x, y, side, rear, adult, phase, moving):
    ears(pic, x, y - 20, side, rear, adult, phase)
    oval(pic, (x, y), (89 if side else 98, 71 if adult else 76), FUR)
    tufts = [(-39, 4), (-49, 3), (-40, -8), (-29, -17), (-17, -26), (0, -22), (13, -30),
             (20, -18), (30, -22), (34, -10), (46, -3), (43, 10), (29, 13), (-24, 14)]
    shade(pic, translated(tufts, x, y - 12), *DEEP, poly=True)
    pen = ImageDraw.Draw(pic)
    if rear:
        pen.arc((x - 22, y - 14, x + 24, y + 19), 29, 149, fill='#99918b', width=4)
        return
    face = x + (16 if side else 0)
    for ex in ([face + 8] if side else [face - 21, face + 21]):
        if phase == 4 and not moving:
            pen.arc((ex - 10, y - 7, ex + 10, y + 15), 218, 343, fill='#e6c687', width=4)
        else:
            pen.ellipse((ex - 12, y - 9, ex + 12, y + 15), fill='#c4a374')
            pen.ellipse((ex - 9, y - 7, ex + 9, y + 11), fill='#473d53')
            pen.ellipse((ex - 7, y + 3, ex + 6, y + 12), fill='#f5c46a')
            pen.ellipse((ex - 6, y - 5, ex, y + 1), fill='#fff4ce')
    snout = face + (23 if side else 0)
    pen.ellipse((snout - 8, y + 9, snout + 8, y + 17), fill='#b68691')
    pen.arc((snout - 12, y + 11, snout + 11, y + 26), 15, 167, fill='#c68c93', width=4)
    if adult:
        pen.line((snout + 6, y + 17, snout + 3, y + 24), fill='#efddba', width=4)


def jewel(pic, x, y, adult, rear):
    tuft = [(-31, -11), (-14, -13), (0, -6), (17, -12), (32, -10), (21, 4), (12, 10),
            (1, 20), (-8, 11), (-20, 8)]
    shade(pic, translated(tuft, x, y), *CREAM, poly=True)
    if rear:
        return
    oval(pic, (x + 1, y + 3), (26 if adult else 19, 22 if adult else 18), GOLD)
    oval(pic, (x + 2, y + 2), (14 if adult else 10, 13 if adult else 9), JADE)
    ImageDraw.Draw(pic).arc((x - 4, y - 5, x + 10, y + 9), 190, 337, fill='#e4dfad', width=3)


def bat(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    adult = model == 58
    rise = FLIGHT[phase] if moving else FLIGHT[phase]*.47
    y = 122 + rise
    x = 118
    reach = SPAN[phase]
    lift = LIFT[phase] - (6 if moving else 0)
    if side:
        membrane(pic, (x + 27, y + 18), -1, reach*.71, lift - 9, adult, True)
    else:
        membrane(pic, (x - 23, y + 20), -1, reach, lift + 3, adult, rear)
        membrane(pic, (x + 23, y + 21), 1, reach*.97, lift - 3, adult, rear)
    tail = [(-17, -8), (-21, 7), (-13, 23), (0, 27), (14, 19), (23, 4), (17, -10)]
    shade(pic, translated(tail, x - (17 if side else 0), y + 44), *DEEP, poly=True)
    oval(pic, (x, y + 28), (62 if side else 75, 70 if adult else 66), FUR)
    if side:
        membrane(pic, (x - 3, y + 22), -1, reach*.93, lift, adult, False)
    portrait(pic, x + (19 if side else 0), y - 8, side, rear, adult, phase, moving)
    jewel(pic, x + (24 if side else 0), y + 27, adult, rear)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    SHADOW['build'](HERE, 'Jade Night Bat stages for Pet25034', ((25034,), 57, 58), bat,
                    REFERENCES, parser.parse_args().check, flight=True)
