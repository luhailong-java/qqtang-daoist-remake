"""Paint the curling-and-pouncing Dumpling Cat stages for Pet25035."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-plume-penguin-v1/bgra.py'))
BASE = BGRA['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'stripedFurJadeKnotAndCreamCheeks': 'assets/items/petcards/icons/28027-qingtuan-cat-three-talent-card.png',
}
CREAM = ('#cfbca7', '#fff3d8', '#8d817e')
FUR = ('#88858a', '#dad0bc', '#706a76')
STRIPE = ('#676371', '#a9a39b', '#66616e')
PINK = ('#d19492', '#f9c3af', '#ab7e85')
JADE = ('#407a68', '#a7c7a0', '#4c7b70')
GOLD = ('#a58454', '#f3cf88', '#8c7051')
STEP = (0, 10, 20, -1, -14, -8)
BOB = (0, -3, -7, 0, 3, 4)
WAVE_EAR = (0, 2, 4, -1, -4, -2)


def windows(stock):
    width = stock.width
    source_pixels = stock.get_flattened_data()
    colored = [(i % width, i // width) for i, (r, g, b, alpha) in enumerate(source_pixels)
               if alpha >= 136 and b >= r + 26 and g >= r + 20]
    breath = None
    body_alpha = stock.getchannel('A')
    if colored:
        xs, ys = zip(*colored, strict=True)
        breath = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
        body_alpha.paste(0, breath)
    body = body_alpha.point(lambda value: 255 if value >= 136 else 0).getbbox()
    if not body:
        raise ValueError('Dumpling Cat source has no visible body')
    mask = Image.new('L', stock.size)
    pixels = mask.load()
    source = stock.load()
    for y in range(max(0, body[3] - 12), stock.height):
        for x in range(stock.width):
            if source[x, y] == (0, 0, 0, 77):
                pixels[x, y] = 255
    return body, mask.getbbox(), breath


def project(artwork, stock, body, shadow):
    pic = BGRA['project'](artwork, stock, body, shadow)
    breath = windows(stock)[2]
    if breath:
        x, y, right, bottom = breath
        pen = ImageDraw.Draw(pic)
        if right - x >= 14:
            cx, cy = (x + right)//2, (y + bottom)//2
            pen.polygon([(cx, y), (cx + 2, cy - 2), (right - 1, cy), (cx + 2, cy + 2),
                         (cx, bottom - 1), (cx - 2, cy + 2), (x, cy), (cx - 2, cy - 2)], fill='#a8d7ca')
        else:
            pen.ellipse((x, y, right - 1, bottom - 1), fill='#a1cfc9', outline='#739999')
            pen.point((x + 1, y + 1), fill='#eff2d9')
    return pic


def native_bank(folder, model, action, raw, draw, check):
    native = BGRA['bank']
    native.__globals__['windows'] = lambda stock, _has_shadow: windows(stock)[:2]
    native.__globals__['project'] = project
    directions = BGRA['DIRECTIONS']
    row, contract, evidence = native(folder, model, action, raw, draw, check,
        layout={'stand': 24, 'walk': 24}, views={'stand': directions, 'walk': directions}, has_shadow=True)
    decode = BGRA['CODEC']['decode_native_frame']
    for position, metadata in zip(evidence['frames'], contract['metadata']['frames'], strict=True):
        position['sourceBreathWindow'] = windows(decode(raw, metadata))[2]
    return row, contract, evidence


def tread(pic, x, y, side, step, adult):
    for sign in (-1, 1):
        foot = (x + sign*(40 if side and adult else 24) + sign*step*.51, y - max(0, step*sign)*.55)
        oval(pic, foot, (31 if adult else 26, 24 if adult else 19), CREAM)
        pen = ImageDraw.Draw(pic)
        pen.line((foot[0] - 5, foot[1] - 1, foot[0] - 4, foot[1] + 6), fill='#b69c96', width=3)


def tail(pic, x, y, side, rear, adult, phase):
    if not side and not rear:
        return
    bend = STEP[phase]*.42
    trunk = (x - 53 if side else x + 10, y + 3)
    mid = (x - 77 - bend if side else x + 28 + bend, y - 16)
    tip = (x - (74 if adult else 63) - bend if side else x + bend, y - (46 if adult else 34))
    outline_line(pic, [trunk, mid, tip], '#b7aaad', '#766a78', 15 if adult else 11)
    oval(pic, tip, (20 if adult else 17, 21 if adult else 17), STRIPE)


def head(pic, x, y, side, rear, adult, resting, phase):
    for sign in (-1, 1):
        ex = x + sign*(30 if side else 41)
        high = -42 if adult else -33
        flick = WAVE_EAR[phase]*sign
        shape = [(-15, 10), (-14, -10), (1 + flick, high), (18 + flick, -30), (23, -4), (27, 11)]
        shade(pic, translated(shape, ex, y - 26), *FUR, poly=True)
        if not rear:
            inside = [(-9, 6), (-9, -7), (1 + flick, high + 10), (12 + flick, -20), (17, 2)]
            shade(pic, translated(inside, ex, y - 26), *PINK, poly=True)
    oval(pic, (x, y), (111 if side else 135, 91 if adult else 84), FUR)
    d = ImageDraw.Draw(pic)
    for i, off in enumerate((-30, -4, 23)):
        stripe = [(-11, 0), (-3, -12), (6, -16), (11, -13), (6, -5), (2, 8)]
        shade(pic, translated(stripe, x + off, y - 24 + (i % 2)*2), *STRIPE, poly=True)
    if rear:
        d.arc((x - 28, y - 6, x + 22, y + 28), 20, 150, fill='#bab2ae', width=5)
        return
    fx = x + (20 if side else 0)
    oval(pic, (fx, y + 12), (73 if side else 105, 65), CREAM)
    eyes = (fx + 11,) if side else (fx - 24, fx + 24)
    for ex in eyes:
        if resting or phase == 4:
            d.arc((ex - 12, y - 8, ex + 11, y + 14), 28, 152, fill='#665864', width=4)
        else:
            oval(pic, (ex, y + 1), (22, 24), JADE)
            d.ellipse((ex - 5, y - 5, ex + 5, y + 9), fill='#45464d')
            d.ellipse((ex - 4, y - 7, ex, y - 3), fill='#fff1d0')
        d.ellipse((ex - 12, y + 12, ex + 8, y + 18), fill='#efaf9f')
    mx = fx + (18 if side else 0)
    d.polygon([(mx - 6, y + 10), (mx + 6, y + 10), (mx, y + 17)], fill='#9a6774')
    d.arc((mx - 13, y + 13, mx + 1, y + 25), 2, 150, fill='#a3777e', width=4)
    d.arc((mx, y + 13, mx + 13, y + 25), 23, 170, fill='#a3777e', width=4)


def cat(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    adult = model == 60
    x = 104 if side else 120
    step = STEP[phase] if moving else 0
    lift = BOB[phase] if moving else phase - 2
    y = 143 + lift
    tail(pic, x, y, side, rear, adult, phase)
    bed = [(-63, -13), (-44, -43), (-17, -51), (21, -48), (50, -31), (64, -5), (61, 31),
           (35, 50), (-21, 49), (-51, 37), (-65, 17)]
    shape = [(x + (dx*(1.19 if side and adult else 1)), y + dy) for dx, dy in bed]
    shade(pic, shape, *CREAM, poly=True)
    for px in (-26, -8, 9):
        stripe = [(-7, -3), (-3, -17), (11, -24), (17, -17), (10, -10), (3, 4)]
        shade(pic, translated(stripe, x + px, y + (-17 if side else -6)), *STRIPE, poly=True)
    tread(pic, x + (23 if side else 0), y + 49, side, step, adult)
    hx = 143 if side else 120
    hy = y - 1 + (lift*.3 if moving else 0)
    head(pic, hx, hy, side, rear, adult, not moving, phase)
    if adult:
        leaf = [(-19, 0), (-5, -9), (10, -13), (23, -7), (17, 6), (2, 13), (-11, 11)]
        shade(pic, translated(leaf, hx + (12 if side else 0), hy + 42), *JADE, poly=True)
        if not rear:
            oval(pic, (hx + (15 if side else 0), hy + 46), (19, 19), GOLD)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    BASE['build'].__globals__['bank'] = native_bank
    BASE['build'](HERE, 'Dumpling Cat stages for Pet25035', ((25035,), 59, 60), cat, REFERENCES,
                  parser.parse_args().check)
