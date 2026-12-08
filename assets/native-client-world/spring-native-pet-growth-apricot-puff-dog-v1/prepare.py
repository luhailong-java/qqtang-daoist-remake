"""Paint the Apricot Puff dog's low and dressed ground stages for Pet25053."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent/'spring-native-pet-growth-jade-shoot-hare-v1/ink_ground.py'))
BASE = MOTION['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'neutralCaninePawsAndWalkingKeyPoses': 'assets/native-client-world/spring-native-catalog-pets-junior-second-v1/17/walk/contact.png',
    'creamAndApricotFurWithGoldOrnaments': 'assets/items/petcards/icons/28036-golden-dog-fortune-card.png',
}
CREAM = ('#c1a487', '#fcdfb0', '#9b786d')
APRICOT = ('#bf7961', '#f8ba8e', '#a17265')
FAR = ('#a78679', '#d7ab88', '#8e746b')
EAR = ('#a76567', '#e69c8b', '#935c5e')
MUZZLE = ('#d0aa8e', '#fff0cc', '#af8575')
LEAF = ('#547f74', '#aec59b', '#466e68')
GOLD = ('#ad7d4a', '#efd293', '#8f6e55')
PACE = (0, 15, 23, -4, -20, -11)
BOB = (0, -3, -5, 0, 2, 4)


def curls(pic, x, y, w, h, paint):
    oval(pic, (x, y), (w, h), paint)
    for dx, dy, sc in ((-.35, -.19, .40), (-.10, -.34, .41), (.20, -.26, .43),
                       (.36, .01, .37), (-.31, .18, .41), (.22, .22, .37)):
        oval(pic, (x + dx*w, y + dy*h), (sc*w, sc*h), paint)
    pen = ImageDraw.Draw(pic)
    for dx, dy in ((-.27, -.13), (.04, -.29), (.22, .02)):
        cx,cy = x + dx*w,y + dy*h
        pen.arc((cx - w*.13, cy - h*.19, cx + w*.12, cy + h*.12), 183, 329,
                fill=paint[1], width=4)


def legs(pic, x, y, side, far, grown, phase, moving):
    stride = PACE[phase] if moving else BOB[phase]
    ground = 218 if far else 233
    for sign in (-1, 1):
        offset = stride*sign*(1 if far else -1)
        root = (x + sign*(40 if side else 26), y)
        toe = (root[0] + offset*(.93 if side else .28), ground - max(0, offset)*.52)
        paw = FAR if far else CREAM
        outline_line(pic, [root, (root[0] - offset*.19, toe[1] - 22), toe], paw[1], paw[2], 15 if grown else 20)
        if grown:
            curls(pic, toe[0], toe[1] - 7, 30 if far else 33, 22, FAR if far else APRICOT)
        oval(pic, (toe[0] + (4 if side else 0), toe[1]), (28 if grown else 33, 16), paw)


def portrait(pic, x, y, side, rear, grown, phase, moving):
    pace = PACE[phase]*(.45 if moving else .17)
    pelt = APRICOT if grown else CREAM
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        ex = x + sign*(39 if not side else 40)
        tip = (ex + sign*(19 + pace*.52), y + (28 if grown else 15))
        outline_line(pic, [(ex, y - 9), (ex + sign*13, y + 6), tip], EAR[1], EAR[2], 23)
        curls(pic, tip[0], tip[1], 33 if grown else 27, 38 if grown else 24, pelt)
    curls(pic, x, y - 9, 96 if grown else 96, 79 if grown else 73, pelt)
    if rear:
        d = ImageDraw.Draw(pic)
        d.arc((x - 30, y - 23, x + 25, y + 24), 14, 162, fill='#f4d1a1', width=5)
        return
    fx = x + (24 if side else 0)
    oval(pic, (fx, y + 14), (70 if side else 87, 57), MUZZLE)
    d = ImageDraw.Draw(pic)
    for ex in ([fx + 4] if side else [fx - 24, fx + 22]):
        if phase == 4 and not moving:
            d.arc((ex - 10, y - 8, ex + 10, y + 9), 214, 340, fill='#67494e', width=4)
        else:
            d.ellipse((ex - 9, y - 7, ex + 9, y + 13), fill='#67484f')
            d.ellipse((ex - 5, y - 6, ex, y), fill='#fff4d4')
        d.ellipse((ex - 10, y + 13, ex + 6, y + 18), fill='#e9a293')
    mx = fx + (18 if side else 0)
    d.ellipse((mx - 9, y + 12, mx + 10, y + 24), fill='#825759')
    d.arc((mx - 14, y + 17, mx + 13, y + 34), 15, 158, fill='#ad7069', width=4)


def dog(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    grown = model == 88
    y = 159 + (BOB[phase] if moving else phase - 2)
    x = 107 if side else 120
    if side or rear:
        tx, ty = (x - 65, y - 26) if side else (x + 16, y + 4)
        tip = (tx + BOB[phase]*.78, ty - (25 if grown else 11))
        root = (x - 43 if side else x, y + 14)
        outline_line(pic, [root, (tx + 8, ty + 11), tip], CREAM[1], CREAM[2], 11)
        curls(pic, tip[0], tip[1], 36 if grown else 24, 36 if grown else 22, APRICOT if grown else CREAM)
    legs(pic, x, y + 19, side, True, grown, phase, moving)
    oval(pic, (x,y + 21), (130 if side else 93, 73 if grown else 64), CREAM)
    if grown:
        curls(pic, x - (29 if side else 0), y + 15, 63 if side else 74, 55, APRICOT)
    legs(pic, x + (8 if side else 0), y + 30, side, False, grown, phase, moving)
    hx, hy = (151 if side else 120), y - (47 if grown else 29)
    collar = [(-31, -8), (-9, -8), (23, -14), (32, -9), (29, 6), (9, 12), (-24, 9)]
    shade(pic, translated(collar, (hx + x)/2, y - 9), *LEAF, poly=True)
    if not rear:
        oval(pic, ((hx + x)/2 + (16 if side else 1), y + 6), (21 if grown else 14, 17 if grown else 13), GOLD)
    portrait(pic, hx, hy, side, rear, grown, phase, moving)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    MOTION['build'](HERE, 'Apricot Puff dog stages for Pet25053', ((25053,), 87, 88), dog,
                    REFERENCES, parser.parse_args().check, ground_rgb=(51, 51, 51))
