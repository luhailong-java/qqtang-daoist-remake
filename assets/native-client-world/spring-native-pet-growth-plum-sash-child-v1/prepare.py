"""Paint the Plum Sash child's two ground stages for Pet25050."""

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
    'rustHairJadeSashAndFestivalCostume': 'assets/items/petcards/icons/28043-red-ink-child-card.png',
    'plumPetalsAndWarmGoldStamens': 'assets/ui/spring-festival-v1/ornaments/plum-blossom.png',
}
HAIR = ('#65383a', '#ba7958', '#50333e')
INK = ('#66394c', '#ac6570', '#513449')
VERMILION = ('#a64957', '#ed8f76', '#884253')
SKIN = ('#d99c83', '#ffddb1', '#aa7669')
JADE = ('#487f6a', '#b6c18b', '#426b60')
IVORY = ('#bda486', '#fff0c6', '#9b846e')
PINK = ('#c87987', '#f8c2ac', '#a86c7c')
BRASS = ('#ad8050', '#edcf83', '#916e4c')
PACE = (0, 14, 21, -3, -19, -11)
BOB = (0, -3, -4, 0, 3, 4)


def plum(pic, x, y, size):
    for dx, dy in ((-1, 0), (-.45, -.81), (.49, -.87), (1, 0), (0, .74)):
        oval(pic, (x + dx*size, y + dy*size), (1.33*size, 1.27*size), PINK)
    oval(pic, (x, y), (size, size), BRASS)


def hair_and_cap(pic, x, y, side, rear, grown, phase, moving):
    n = PACE[phase]*.32
    oval(pic, (x - 21, y - 39), (47 if grown else 37, 35), HAIR)
    oval(pic, (x, y), (112 if side else 121, 92), HAIR)
    d = ImageDraw.Draw(pic)
    if rear:
        for dx in (-27, -2, 21):
            d.arc((x + dx - 22, y - 20, x + dx + 15, y + 28), 30, 152, fill='#c39267', width=4)
    else:
        fx = x + (18 if side else 0)
        oval(pic, (fx, y + 10), (77 if side else 88, 70), SKIN)
        fringe = [(-42, -14), (-35, -32), (-16, -45), (12, -43), (33, -33), (36, -18),
                  (25, -25), (19, -10), (2, -20), (-12, -8), (-23, -16), (-35, -11)]
        shade(pic, translated(fringe, fx - (6 if side else 0), y), *HAIR, poly=True)
        for ix in ([fx + 9] if side else [fx - 21, fx + 21]):
            if phase == 4 and not moving:
                d.arc((ix - 8, y - 5, ix + 8, y + 14), 224, 333, fill='#6b4851', width=4)
            else:
                d.ellipse((ix - 9, y - 4, ix + 9, y + 15), fill='#65444b')
                d.ellipse((ix - 6, y + 5, ix + 6, y + 13), fill='#b77d61')
                d.ellipse((ix - 6, y - 2, ix, y + 3), fill='#fff4d7')
            d.ellipse((ix - 10, y + 15, ix + 9, y + 22), fill='#e8a591')
        px = fx + (17 if side else 0)
        d.arc((px - 10, y + 14, px + 8, y + 27), 14, 157, fill='#a26569', width=4)
    if grown:
        cap = [(-40, 9), (-36, -13), (-23, -31), (-6, -49), (9 + n, -54), (17 + n, -27),
               (39, -12), (41, 8), (21, 17), (-31, 15)]
        shade(pic, translated(cap, x - (10 if side else 0), y - 35), *VERMILION, poly=True)
        d.line([(x - 37, y - 29), (x - 10, y - 24), (x + 25, y - 26)], fill='#e6c789', width=6)
        plum(pic, x + (16 if side else 0), y - 44, 10)
        ribbon = [(-6, -2), (9, -5), (14, 5), (22 + n, 26), (10 + n, 19), (4 + n, 28), (1, 12)]
        shade(pic, translated(ribbon, x - 35, y - 21), *JADE, poly=True)
    else:
        plum(pic, x - (31 if side else 30), y - 32, 7)


def dancer(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    grown = model == 82
    step = PACE[phase] if moving else 0
    sway = BOB[phase] if moving else phase - 2
    x, y = 120, 159 + sway
    for sign in (-1, 1):
        px = x + sign*(11 if side else 24)
        heel = (px + step*sign*(.84 if side else .30), 230 - max(0, step*sign)*.55)
        knee = (px - step*sign*.18, heel[1] - 19)
        outline_line(pic, [(px, y + 27), knee, heel], '#d1b989', '#7e6673', 15)
        oval(pic, (heel[0] + (3 if side else 0), heel[1]), (27, 14), INK)
    coat = [(-31, -32), (27, -26), (36, 4), (53 if grown else 43, 35), (37, 50), (12, 42),
            (-15, 49), (-43, 44), (-51 if grown else -43, 27)]
    shade(pic, translated(coat, x, y), *(INK if grown else VERMILION), poly=True)
    facing = [(-25, -12), (7, -22), (24, -11), (35, 23), (22, 39), (3, 32), (-20, 38), (-31, 28)]
    shade(pic, translated(facing, x, y), *(VERMILION if grown else IVORY), poly=True)
    belt = [(-38, 5), (-19, -6), (31, 4), (40, 14), (24, 20), (-26, 17)]
    shade(pic, translated(belt, x, y), *JADE, poly=True)
    if rear or not side:
        plum(pic, x - 1, y + 20, 10 if grown else 6)
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        shoulder = (x + 31*sign, y - 10)
        palm = (shoulder[0] + (25 if side else sign*15) + step*.41, y + 19 - step*sign*.44)
        outline_line(pic, [shoulder, palm], '#d9917b' if grown else '#f0cf9b', '#9b5d64', 22)
        oval(pic, palm, (20, 17), SKIN)
        if grown and not rear and sign < 0:
            tip = (palm[0] + 10 + step*.15, palm[1] + 19)
            outline_line(pic, [palm, tip], '#dabb79', '#997454', 5)
            plum(pic, tip[0], tip[1], 9)
    hx = x + (13 if side else 0)
    hair_and_cap(pic, hx, y - (54 if grown else 57), side, rear, grown, phase, moving)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    MOTION['build'](HERE, 'Plum Sash child stages for Pet25050', ((25050,), 81, 82), dancer,
                    REFERENCES, parser.parse_args().check, ground_rgb=(0, 0, 0))
