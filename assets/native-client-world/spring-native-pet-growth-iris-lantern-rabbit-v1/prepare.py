"""Paint the upright Iris Lantern rabbit's stage poses for Pet25055."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE.parent/'spring-native-pet-growth-plume-penguin-v1/bgra.py'))
BASE = BGRA['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'whiteRabbitAndUprightEarSilhouette': 'assets/native-client-ui/extra-icons-v1/painted-cells/class-012.png',
    'petalCuffsAndCeremonialPaperShape': 'assets/native-client-world/spring-native-pet-growth-amber-blossom-v1/72/stand/contact.png',
}
PEARL = ('#b3a4b9', '#f8ead4', '#827e99')
IVORY = ('#c8b5ba', '#fff3da', '#a093a6')
PINK = ('#b77f9c', '#edb0ad', '#986b8c')
INK = ('#595876', '#827d9e', '#4d506b')
VIOLET = ('#645b96', '#b3a5c5', '#575482')
JADE = ('#59887b', '#b5ca9c', '#527678')
GOLD = ('#b28252', '#efd496', '#97754f')
LEAP = (0, 13, 22, -3, -18, -10)
BOB = (0, -5, -8, -3, 3, 4)


def windows(cel, _has_shadow):
    body = BASE['primary_bbox'](cel)
    mask = Image.new('L', cel.size)
    mask.putdata([255 if pixel == (0, 0, 0, 51) else 0 for pixel in cel.get_flattened_data()])
    shadow = mask.getbbox()
    if not body or not shadow or body[1] >= shadow[1]:
        raise ValueError('The fixed rabbit shadow is missing')
    return body, shadow


def ears(pic, x, y, side, rear, grown, phase):
    for sign in (-1, 1):
        ex = x + sign*(20 if side else 32)
        lift = -71 if grown else -62
        bend = LEAP[phase]*.46*sign
        contour = [(-12, 10), (-21, -13), (-20, lift + 19), (-8 + bend, lift + 5),
                   (6 + bend, lift), (18, -50), (20, -21), (13, 15)]
        shade(pic, [(ex + sign*a, y + b) for a,b in contour], *PEARL, poly=True)
        if not rear:
            pane = [(-7, 0), (-11, -16), (-8 + bend, lift + 18), (3 + bend, lift + 11),
                    (12, -43), (11, -17), (6, 3)]
            shade(pic, [(ex + sign*a, y + b) for a,b in pane], *PINK, poly=True)


def face(pic, x, y, side, rear, grown, phase, moving):
    ears(pic, x - (6 if side else 0), y - 33, side, rear, grown, phase)
    oval(pic, (x, y), (108 if side else 122, 88 if grown else 92), PEARL)
    d = ImageDraw.Draw(pic)
    if rear:
        d.arc((x - 34, y - 24, x + 32, y + 22), 18, 163, fill='#deced4', width=5)
    else:
        fx = x + (19 if side else 0)
        oval(pic, (fx, y + 9), (74 if side else 94, 61), IVORY)
        for px in ([fx + 10] if side else [fx - 25, fx + 25]):
            if phase == 4 and not moving:
                d.arc((px - 9, y - 7, px + 9, y + 15), 204, 341, fill=INK[0], width=4)
            else:
                oval(pic, (px, y + 1), (21 if grown else 22, 27), INK)
                d.ellipse((px - 7, y + 5, px + 6, y + 13), fill='#a98eaf')
                d.ellipse((px - 7, y - 8, px, y - 2), fill='#fff2d6')
            d.ellipse((px - 12, y + 13, px + 8, y + 19), fill='#edb1aa')
        nx = fx + (17 if side else 0)
        d.polygon([(nx - 6, y + 11), (nx + 6, y + 11), (nx + 1, y + 17)], fill='#985f85')
        d.arc((nx - 13, y + 14, nx + 11, y + 26), 15, 167, fill='#aa758c', width=4)
    if grown:
        band = [(-48, -10), (-31, -25), (-4, -33), (26, -32), (46, -17), (45, -3), (26, -12), (-29, -8)]
        shade(pic, translated(band, x, y - 9), *VIOLET, poly=True)
        petal = [(-13, -7), (-11, -19), (3, -32), (13, -20), (16, -7), (6, 2), (-6, 2)]
        shade(pic, translated(petal, x + (17 if side else 0), y - 39), *JADE, poly=True)
        oval(pic, (x + (17 if side else 0), y - 42), (17, 13), GOLD)


def tassel(pic, x, y, grown, rear, phase):
    drift = LEAP[phase]*.46
    cuff = [(-31, -5), (21, -11), (33, -6), (28, 10), (-25, 12)]
    shade(pic, translated(cuff, x, y), *(VIOLET if grown else JADE), poly=True)
    if grown:
        plume = [(-11, -3), (0, -7), (14, 3), (23 + drift, 24), (12 + drift, 22),
                 (7 + drift, 32), (-2, 17)]
        shade(pic, translated(plume, x - (7 if rear else 2), y + 7), *(JADE if rear else PINK), poly=True)
    if not rear:
        oval(pic, (x + 4, y + 5), (23 if grown else 14, 17 if grown else 12), GOLD)


def rabbit(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    grown = model == 92
    y = 162 + (BOB[phase] if moving else phase - 2)
    stride = LEAP[phase] if moving else BOB[phase]
    x = 120
    if side or rear:
        oval(pic, (x - 46 if side else x, y + 31), (35, 33), IVORY)
    for sign in (-1, 1):
        px = x + sign*(17 if side else 28)
        toe = (px + stride*sign*(.92 if side else .27), 235 - max(0,stride*sign)*.53)
        outline_line(pic, [(px, y + 23), (px + 4, toe[1] - 17), toe], '#d6c1cd', '#9990a7', 16)
        oval(pic, (toe[0] + (4 if side else 0), toe[1]), (39 if grown else 31, 19), IVORY)
    oval(pic, (x, y + 19), (81 if grown else 72, 86 if grown else 76), PEARL)
    if not rear:
        oval(pic, (x + (13 if side else 0), y + 34), (52, 52), IVORY)
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        palm = (x + sign*40 + (15 if side else 0) + stride*.43, y + 29 - stride*sign*.39)
        outline_line(pic, [(x + sign*32, y + 11), palm], '#ddcbd0', '#9b8da3', 15)
        oval(pic, palm, (25, 18), IVORY)
    tassel(pic, x + (5 if side else 0), y + 6, grown, rear, phase)
    face(pic, x + (12 if side else 0), y - (41 if grown else 37), side, rear, grown, phase, moving)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    BGRA['bank'].__globals__['windows'] = windows
    dirs = BGRA['DIRECTIONS']
    BGRA['build'](HERE, 'Iris Lantern rabbit stages for Pet25055', ((25055,), 91, 92), rabbit,
                  REFERENCES, parser.parse_args().check, layout={'stand': 24, 'walk': 24},
                  views={'stand': dirs, 'walk': dirs}, has_shadow=True)
