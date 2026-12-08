"""Paint the crest penguin's seed and grown poses for Pet25031."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE / 'bgra.py'))
BASE = BGRA['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'waddlingFootAndFeatherStudy': 'assets/characters/spring-native-cloud-duck-walk-v1/walk-master.png',
    'warmCrestAndNeckOrnament': 'assets/native-client-ui/extra-icons-v1/painted-cells/class-019.png',
}
SLATE = ('#254a56', '#6d9ba0', '#25424e')
WING = ('#365365', '#779399', '#354956')
CREAM = ('#dbc9af', '#fff5d9', '#92938e')
GOLD = ('#ac7548', '#f4c579', '#87564d')
RED = ('#ab5460', '#f49672', '#904c5e')
RUST = ('#a95466', '#e58c74', '#854659')
GREEN = ('#4e8073', '#a8b9a0', '#466b68')
STEP = (0, 13, 20, -4, -19, -11)
BOB = (0, -3, -5, 1, 4, 2)


def plume(pic, x, y, side, rear, adult, phase, moving):
    sway = STEP[phase]*.36 if moving else 0
    sign = -1 if rear else 1
    petals = [(-20, 8), (-37, -10), (-34, -27), (-11, -23), (0, -13), (7, -33), (25, -40),
              (27, -26), (18, -9), (35, -15), (48, -11), (36, 5), (13, 16)] if adult else [
              (-14, 7), (-24, -12), (-17, -21), (-2, -15), (2, -8), (19, -22), (26, -19),
              (22, -5), (9, 9)]
    shape = [(x + sign*dx + (dy*-sway/39), y + dy) for dx, dy in petals]
    shade(pic, shape, *RED, poly=True)
    d = ImageDraw.Draw(pic)
    accent = [(x - 9*sign, y + 7), (x + (3 if side else 8)*sign, y - 6), (x + 18*sign + sway*.5, y - 17)]
    d.line(accent, fill='#fdbc86', width=4, joint='curve')
    if adult and not rear:
        oval(pic, (x + 9*sign, y + 9), (28, 17), GOLD)
        oval(pic, (x + 11*sign, y + 7), (13, 10), GREEN)


def swimmer(pic, x, y, side, rear, adult, phase, moving):
    turn = STEP[phase]*.45 if moving else 0
    sign = -1 if rear else 1
    for side_sign in (-1, 1):
        if side and side_sign > 0:
            continue
        root = x + side_sign*(42 if side else 49)
        feather = [(4, -17), (20, -8), (29, 8), (39, 39), (21, 35), (9, 20), (-1, 10)]
        branch = [(root + side_sign*(dx + (dy * turn * sign / 40)), y + dy - side_sign*turn*.42) for dx, dy in feather]
        shade(pic, branch, *WING, poly=True)
        d = ImageDraw.Draw(pic)
        d.line([(root + side_sign*12, y - 6), (root + side_sign*(24 + turn*sign), y + 23)],
               fill='#a0aaa0' if adult else '#8eaaa5', width=4)


def neckerchief(pic, x, y, side, rear, adult, phase, moving):
    base = [(-41, -10), (-15, -7), (33, -17), (45, -10), (36, 5), (21, 11), (-13, 10), (-38, 5)]
    shade(pic, translated(base, x, y), *GREEN, poly=True)
    turn = STEP[phase]*.4 if moving else 0
    tail = [(-2, -4), (14, 0), (24 + turn, 18), (28 + turn, 31), (16 + turn, 26), (12 + turn, 32), (4, 18)]
    cx = x - 25 if side or rear else x + 8
    shade(pic, translated(tail, cx, y), *RUST, poly=True)
    if adult:
        oval(pic, (cx + 4, y + 3), (24, 19), GOLD)
        if not rear:
            oval(pic, (cx + 4, y + 2), (12, 11), GREEN)


def face(pic, x, y, side, rear, adult, phase, moving):
    oval(pic, (x, y), (112 if adult else 118, 93 if adult else 96), SLATE)
    d = ImageDraw.Draw(pic)
    if rear:
        d.arc((x - 33, y - 24, x + 28, y + 19), 207, 338, fill='#89aca8', width=4)
        d.arc((x - 13, y - 7, x + 18, y + 27), 27, 136, fill='#648a91', width=5)
        return
    fx = x + (23 if side else 0)
    if side:
        oval(pic, (fx - 2, y + 5), (65, 66), CREAM)
    else:
        oval(pic, (fx - 21, y + 3), (62, 63), CREAM)
        oval(pic, (fx + 21, y + 3), (62, 63), CREAM)
    for ex in ([fx + 6] if side else [fx - 21, fx + 21]):
        if phase == 4 and moving:
            d.arc((ex - 9, y - 8, ex + 9, y + 12), 199, 341, fill='#3d4655', width=4)
        else:
            d.ellipse((ex - 9, y - 11, ex + 9, y + 9), fill='#3c4050')
            d.ellipse((ex - 5, y - 9, ex, y - 4), fill='#fff5d4')
        d.ellipse((ex - 9, y + 11, ex + 8, y + 17), fill='#efbd91')
    if side:
        bill = [(5, -10), (23, -7), (45, 3), (27, 12), (8, 9), (0, 2)]
    else:
        bill = [(-16, -2), (0, -12), (17, -2), (12, 12), (0, 17), (-12, 12)]
    shade(pic, translated(bill, fx + (9 if side else 0), y + 11), *GOLD, poly=True)


def penguin(model, angle, phase, moving):
    pic = art()
    adult = model == 52
    side, rear = angle == 'east' or angle == 'west', angle == 'north'
    x = 119
    y = 155 + (BOB[phase] if moving else 0)
    step = STEP[phase] if moving else 0
    for sign in (-1, 1):
        toe = (x + sign*(16 if side else 30) + step*sign*(1 if side else .35),
               224 - max(0, step*sign)*.60)
        oval(pic, (toe[0] + (5 if side else 0), toe[1]), (42, 23), GOLD)
        d = ImageDraw.Draw(pic)
        d.arc((toe[0] - 12, toe[1] - 8, toe[0] + 15, toe[1] + 9), 210, 295, fill='#ffe0a0', width=4)
    oval(pic, (x, y), (116 if side else 125, 127 if adult else 115), SLATE)
    if not rear:
        oval(pic, (x + (20 if side else 0), y + 26), (75 if side else 93, 71), CREAM)
    swimmer(pic, x, y + 5, side, rear, adult, phase, moving)
    neckerchief(pic, x + (9 if side else 0), y - 14, side, rear, adult, phase, moving)
    hx, hy = x + (9 if side else 0), y - (54 if adult else 49)
    face(pic, hx, hy, side, rear, adult, phase, moving)
    plume(pic, hx - (6 if side else 0), hy - 41, side, rear, adult, phase, moving)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    directions = BGRA['DIRECTIONS']
    BGRA['build'](HERE, 'Crest penguin stages for Pet25031', ((25031,), 51, 52), penguin,
                  REFERENCES, parser.parse_args().check, layout={'stand': 4, 'walk': 24},
                  views={'stand': directions, 'walk': directions}, has_shadow=False)
