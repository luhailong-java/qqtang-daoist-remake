"""Paint Rose Pinion's bud and grown fruit bodies for Pet25907."""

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
    'warmBlossomEdgesAndRoseColor': 'assets/ui/spring-festival-v1/ornaments/plum-blossom.png',
    'goldenLanternStructureAndEmberGlow': 'assets/items/profile-frames/elemental-medals/2399-lantern.png',
}
PLUM = ('#83465d', '#d6878f', '#684257')
ROSE = ('#a64e64', '#e99293', '#82445c')
SCARLET = ('#994e63', '#e6a091', '#864f61')
EDGE = ('#8f6f86', '#cdb1b7', '#74647b')
PETAL = ('#ca9298', '#ffe4c3', '#ae7b8c')
FAR = ('#986d84', '#cba7aa', '#795f73')
GOLD = ('#b1854d', '#f8d28d', '#936f55')
DIAMOND = ('#527e77', '#adc997', '#526f73')
BOB = (0, -4, -7, -2, 4, 5)
BEAT = (1, .83, .61, .68, .87, .95)
SWAY = (0, -11, -15, -3, 10, 14)


def windows(cel, _has_shadow):
    alpha = cel.getchannel('A')
    mask = Image.new('L', cel.size)
    native, body_pixels, shadow_pixels = cel.load(), alpha.load(), mask.load()
    for y in range(cel.height):
        for x in range(cel.width):
            r, g, b, a = native[x, y]
            if max(r,g,b)-min(r,g,b) <= 1 and r in (*range(106, 116), *range(149, 154)) and 176 <= a <= 181:
                body_pixels[x,y] = 0
                shadow_pixels[x,y] = 255
    body = alpha.point(lambda value: 255 if value >= 136 else 0).getbbox()
    shadow = mask.getbbox()
    if not body or not shadow or body[1] >= shadow[1]:
        raise ValueError('Expected separately visible native fruit and grey ground shadow')
    return body, shadow


def wings(pic, x, y, sign, phase, grown, near):
    scale = BEAT[phase]
    beat = SWAY[phase]*sign

    def bind(points):
        return [(x + sign*a*scale, y + b + beat*a/75) for a,b in points]

    branch = [(0, 6), (15, -10), (40, -38), (58, -43), (75 if grown else 61, -38),
              (79 if grown else 67, -27), (69, -10), (54, -9), (50, 9), (36, 21), (15, 21)]
    shade(pic, bind(branch), *(PETAL if near else FAR), poly=True)
    d = ImageDraw.Draw(pic)
    for ray in (((10, 13), (29, -15), (62, -33)), ((19, 15), (40, -2), (62, -16))):
        d.line(bind(ray), fill='#f4d1b6' if near else '#d4a4ad', width=4, joint='curve')
    if grown:
        second = [(3, 9), (18, 3), (44, 0), (59, 7), (55, 23), (38, 29), (17, 23)]
        shade(pic, bind(second), *EDGE, poly=True)


def diadem(pic, x, y, side, rear, grown, phase):
    sway = SWAY[phase]*.38
    fruit = [(-31, 8), (-38, -12), (-26, -24), (-9, -18), (-5 + sway, -41 if grown else -26),
             (14 + sway, -36 if grown else -24), (20, -18), (39, -12), (32, 9), (9, 15)]
    shade(pic, translated(fruit, x, y), *GOLD, poly=True)
    leaf = [(-10, 0), (-13, -17), (-8, -38), (2 + sway, -48 if grown else -33),
            (14, -40 if grown else -29), (19, -19), (11, 1)]
    shade(pic, translated(leaf, x + (16 if side else 3), y - 3), *DIAMOND, poly=True)
    oval(pic, (x + (8 if side else 0), y + 1), (25 if grown else 18, 19 if grown else 14), PLUM if rear else SCARLET)


def fruit(model, angle, phase, moving):
    pic = art()
    grown = model == 114
    side, rear = angle in ('east', 'west'), angle == 'north'
    step = BOB[phase]*(1 if moving else .55)
    x, y = (125 if side else 119), 149 + step
    if side:
        wings(pic, x - 25, y - 3, -1, phase, grown, False)
    else:
        wings(pic, x - 34, y + 4, -1, phase, grown, not rear)
        wings(pic, x + 29, y + 5, 1, phase, grown, rear)
    lower = [(-49, -6), (-58, -31), (-39, -54), (-18, -66), (21, -60), (52, -41),
             (58, -12), (45, 20), (29, 43), (4, 61 if grown else 51), (-21, 50), (-44, 30)]
    shade(pic, translated(lower, x, y), *(ROSE if grown else PLUM), poly=True)
    light = [(-43, -25), (-25, -46), (9, -53), (34, -37), (42, -9), (33, 14), (11, 27), (-18, 23), (-37, 9)]
    shade(pic, translated(light, x, y), *(SCARLET if grown else ROSE), poly=True)
    diadem(pic, x - (12 if side else 1), y - 49, side, rear, grown, phase)
    if side:
        wings(pic, x - 20, y + 15, -1, phase, grown, True)
    if not rear:
        fx = x + (27 if side else 0)
        d = ImageDraw.Draw(pic)
        for ex in ([fx + 7] if side else [fx - 25, fx + 25]):
            if phase == 4 and not moving:
                d.arc((ex - 10, y - 14, ex + 10, y + 12), 215, 345, fill='#713e58', width=4)
            else:
                d.ellipse((ex - 11, y - 11, ex + 11, y + 14), fill='#74485b')
                d.ellipse((ex - 7, y - 9, ex, y - 2), fill='#fff4d7')
                d.ellipse((ex - 6, y + 4, ex + 7, y + 12), fill='#b7758d')
            d.ellipse((ex - 12, y + 15, ex + 9, y + 20), fill='#f3aaa2')
        mx = fx + (15 if side else 0)
        d.arc((mx - 12, y + 12, mx + 10, y + 28), 11, 168, fill='#8d5569', width=4)
    if grown:
        for dx in (-24, 1, 24):
            plate = [(-8, -1), (1, -13), (10, -1), (9, 9), (-3, 13)]
            shade(pic, translated(plate, x + dx, y + 30 + abs(dx)*.12), *GOLD, poly=True)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    BGRA['bank'].__globals__['windows'] = windows
    dirs = BGRA['DIRECTIONS']
    BGRA['build'](HERE, 'Rose Pinion stages for Pet25907', ((25907,), 113, 114), fruit, REFERENCES,
                  parser.parse_args().check, layout={'stand': 24, 'walk': 24},
                  views={'stand': dirs, 'walk': dirs}, has_shadow=True)
