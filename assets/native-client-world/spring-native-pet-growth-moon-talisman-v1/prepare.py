"""Paint the floating Moon Talisman stages and the grown form's in-frame rabbit."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
NATIVE = runpy.run_path(str(HERE / 'native.py'))
BASE = NATIVE['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'silverHairIndigoScarfAndGoldMoon': 'assets/items/petcards/icons/28022-own-moon-shadow-card.png',
    'whiteRabbitEarRootAndPawStudy': 'assets/native-client-world/spring-native-pet100-silk-rabbit-v1/walk/contact.png',
}
HAIR = ('#9a92aa', '#efe7e0', '#6d6686')
PLUM = ('#5a4a82', '#a899be', '#4a466a')
NAVY = ('#34466a', '#728eac', '#354966')
SKIN = ('#d29885', '#ffdcb8', '#a57977')
GOLD = ('#af8353', '#f6d598', '#8a6c60')
PORCELAIN = ('#c3b1c1', '#fff4da', '#a493aa')
JADE = ('#5f8e88', '#b5cfb5', '#526f74')
PINK = ('#ce91a2', '#f9c8bb', '#a77992')
WAVE = (0, 12, 17, -4, -16, -10)
BOB = (0, -3, -6, 0, 3, 4)


def crescent(pic, x, y, size):
    crescent_path = [(-17, -10), (-12, -22), (3, -26), (15, -21), (4, -18), (-1, -8),
                     (4, 2), (13, 5), (19, 2), (13, 14), (1, 17), (-12, 10)]
    shade(pic, [(x + dx*size, y + dy*size) for dx, dy in crescent_path], *GOLD, poly=True)


def cloak(pic, x, y, side, rear, adult, phase, moving):
    travel = WAVE[phase]*(1 if moving else .48)
    outer = [(-28, -26), (27, -26), (41, -2), (50, 24), (57 + travel*.52, 46),
             (32, 39), (13, 58 if adult else 49), (0, 41), (-21, 49), (-46, 37), (-55, 45), (-46, 10)]
    shade(pic, translated(outer, x, y), *NAVY, poly=True)
    inside = [(-22, -10), (15, -16), (28, 4), (19, 34), (7, 44), (-19, 32), (-30, 16)]
    shade(pic, translated(inside, x, y), *(PLUM if rear else PORCELAIN), poly=True)
    d = ImageDraw.Draw(pic)
    d.line([(x - 32, y + 18), (x - 12, y + 34), (x + 5, y + 43), (x + 27, y + 27)],
           fill='#ddc397', width=5, joint='curve')
    trailing = [(-7, 0), (2, -10), (19, -13), (34 + travel, -1), (20 + travel, 3), (38 + travel, 15), (21, 15), (5, 9)]
    anchor = x - (32 if side or rear else 11)
    shade(pic, translated(trailing, anchor, y + (14 if side else 19)), *PLUM, poly=True)
    if adult:
        crescent(pic, x - 3, y + 12, .70)


def silver_face(pic, x, y, side, rear, adult, phase, moving):
    drift = WAVE[phase]*.31 if moving else BOB[phase]
    oval(pic, (x, y + 4), (108 if adult else 116, 98), HAIR)
    lock = [(-27, -11), (9, -17), (21, 6), (22, 27), (17 + drift, 45), (7 + drift, 59),
            (-5 + drift, 49), (-10 + drift, 38), (-33, 25)]
    for sign in (-1, 1):
        px = x + sign*(34 if not side else 28)
        shade(pic, [(px + sign*dx, y + dy) for dx, dy in lock], *HAIR, poly=True)
    if not rear:
        fx = x + (17 if side else 0)
        oval(pic, (fx, y + 10), (77 if side else 87, 75), SKIN)
        bangs = [(-40, -11), (-35, -31), (-18, -44), (5, -47), (29, -39), (35, -21),
                 (26, -29), (20, -12), (7, -21), (-10, -9), (-23, -18), (-37, -6)]
        shade(pic, translated(bangs, fx - (6 if side else 0), y), *HAIR, poly=True)
        d = ImageDraw.Draw(pic)
        for ex in ([fx + 12] if side else [fx - 22, fx + 22]):
            if phase == 4 and not moving:
                d.arc((ex - 9, y - 4, ex + 9, y + 14), 201, 341, fill='#604867', width=4)
            else:
                d.ellipse((ex - 10, y - 5, ex + 10, y + 16), fill='#5a456b')
                d.ellipse((ex - 6, y + 5, ex + 7, y + 14), fill='#a587bd')
                d.ellipse((ex - 6, y - 3, ex, y + 3), fill='#fff2d7')
            d.ellipse((ex - 10, y + 16, ex + 8, y + 22), fill='#e4a198')
        mx = fx + (18 if side else 0)
        d.arc((mx - 9, y + 15, mx + 8, y + 29), 15, 160, fill='#ac7481', width=4)
    else:
        pen = ImageDraw.Draw(pic)
        for dx in (-15, 7, 29):
            pen.arc((x + dx - 18, y - 9, x + dx + 8, y + 44), 35, 154, fill='#d3c6cf', width=5)
    crown_x = x - (22 if side else 0)
    shear = drift*.33
    pin = [(-12, 5), (-34, -1), (-49, -20), (-34 + shear, -40), (-15, -39), (2, -20), (21, -40),
           (37, -35), (45, -16), (30, -2), (8, 8)]
    shade(pic, translated(pin, crown_x, y - (38 if adult else 31)), *PLUM, poly=True)
    crescent(pic, crown_x + (1 if rear else -5), y - 39, .87 if adult else .63)
    if adult:
        for px in (-32, 29):
            oval(pic, (crown_x + px, y - 61), (14, 15), JADE)


def talisman(model, angle, phase, moving):
    pic = art()
    waiting = art() if model == 62 else None
    side, rear = angle in ('east', 'west'), angle == 'north'
    adult = model == 62
    drift = WAVE[phase] if moving else WAVE[phase]*.54
    y = 144 + (BOB[phase] if moving else phase - 2)
    for sign in (-1, 1):
        knee = (120 + sign*(21 if side else 26), y + 32)
        toe = (knee[0] + 5 + drift*sign*.34, y + 53 - max(0, drift*sign)*.33)
        outline_line(pic, [knee, toe], '#e7d1aa', '#827587', 14)
        oval(pic, toe, (28, 17), JADE if adult else GOLD)
    cloak(pic, 118, y, side, rear, adult, phase, moving)
    hx = 130 if side else 118
    silver_face(pic, hx, y - 63, side, rear, adult, phase, moving)
    for sign in (-1, 1):
        if rear or side and sign > 0:
            continue
        shoulder = (117 + sign*31, y - 11)
        palm = (shoulder[0] + (34 if side else sign*15) + drift*.45, y + 11 - drift*sign*.25)
        outline_line(pic, [shoulder, (shoulder[0] + sign*11, y + 2), palm], '#8fa7be', '#625876', 20)
        oval(pic, palm, (21, 18), SKIN)
        if sign == -1:
            tip = (palm[0] + 18, palm[1] + 18)
            outline_line(pic, [palm, (palm[0] + 12, palm[1] + 10), tip], '#e1c584', '#997251', 5)
            crescent(pic, tip[0], tip[1] + 6, .40)
    if waiting is not None:
        rabbit(waiting, side, rear, phase, moving)
    if angle == 'west':
        return ImageOps.mirror(pic), ImageOps.mirror(waiting) if waiting is not None else None
    return pic, waiting


def rabbit(pic, side, rear, phase, moving):
    leap = WAVE[phase] if moving else WAVE[phase]*.54
    x, y = (123 if side else 118), 135 + BOB[phase]
    for sign in (-1, 1):
        ex = x + sign*(25 if side else 35)
        tip = (ex + sign*24 + leap*.35, y - 89 + sign*leap*.18)
        root = (ex, y - 19)
        outline_line(pic, [root, (ex + sign*13, y - 48), tip], '#fff1d7', '#a791ab', 26)
        oval(pic, (tip[0] - sign*4, tip[1] + 15), (18, 46), PINK)
    oval(pic, (x - (34 if side else 0), y + 48), (103, 88), PORCELAIN)
    for sign in (-1, 1):
        foot = (x + sign*31 + sign*leap*.34, y + 81 - max(0, leap*sign)*.30)
        oval(pic, foot, (38, 27), PORCELAIN)
    oval(pic, (x + (16 if side else 0), y + 4), (122, 92), PORCELAIN)
    if rear:
        oval(pic, (x, y + 59), (40, 34), PINK)
        oval(pic, (x, y + 54), (30, 26), PORCELAIN)
    else:
        d = ImageDraw.Draw(pic)
        for ex in ([x + 35] if side else [x - 26, x + 26]):
            d.ellipse((ex - 8, y - 8, ex + 8, y + 12), fill='#60566d')
            d.ellipse((ex - 6, y - 6, ex, y - 1), fill='#ffefd7')
            d.ellipse((ex - 11, y + 16, ex + 10, y + 23), fill='#dfacb6')
        px = x + (45 if side else 0)
        d.ellipse((px - 7, y + 11, px + 8, y + 22), fill='#ae768d')
        crescent(pic, x - (1 if side else 0), y + 44, .49)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    NATIVE['build'](HERE, talisman, REFERENCES, parser.parse_args().check)
