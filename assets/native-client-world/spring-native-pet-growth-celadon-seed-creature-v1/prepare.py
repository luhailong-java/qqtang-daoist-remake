"""Paint the spring bud and celadon seed carrier on Pet25056's native growth line."""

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
    'smallRoundedCeramicSilhouette': 'assets/native-client-world/spring-native-pet-growth-tea-mist-v1/27/walk/contact.png',
    'jadeFoliageAndWarmCarriedLantern': 'assets/native-client-world/spring-native-pet-growth-pine-lantern-v1/master.png',
}
CREAM = ('#c4ab95', '#fbecce', '#8f8284')
EAR = ('#c18483', '#f2b8a2', '#a57380')
LEAF = ('#54816f', '#b4c88c', '#456c65')
SLATE = ('#4d7482', '#9fc3b5', '#416678')
JADE = ('#568a82', '#bad0ae', '#477874')
GOLD = ('#ac7649', '#f2cf88', '#92694c')
INK = ('#536273', '#7a8b8d', '#455966')
PACE = (0, 13, 21, -3, -19, -10)
BOB = (0, -3, -6, 0, 3, 4)


def windows(cel, _has_shadow):
    opacity = cel.getchannel('A')
    mask = Image.new('L', cel.size)
    original = cel.load()
    body_alpha, dark_alpha = opacity.load(), mask.load()
    for y in range(cel.height):
        for x in range(cel.width):
            r, g, b, a = original[x, y]
            if r == g == b and ((r in (109, 152) and a == 179) or (r == 0 and a == 51)):
                dark_alpha[x, y] = 255
                body_alpha[x, y] = 0
    body, shadow = opacity.point(lambda value: 255 if value >= 120 else 0).getbbox(), mask.getbbox()
    if not body or not shadow or body[1] >= shadow[1]:
        raise ValueError('Expected separate body and ground-ink windows')
    return body, shadow


def leaf(pic, x, y, tilt, alternate):
    core = [(-5, 2), (1, -10), (13, -27), (35, -30), (48, -22), (36, -3), (16, 2)]
    sign = -1 if alternate else 1
    shade(pic, [(x + sign*a + tilt*b*.018, y + b) for a,b in core], *LEAF, poly=True)
    d = ImageDraw.Draw(pic)
    d.line([(x, y), (x + sign*15, y - 10), (x + sign*31, y - 20)], fill='#d7d3a3', width=4, joint='curve')


def seed_bag(pic, x, y, side, rear, gait):
    x += gait*.30
    bag = [(-37, 3), (-37, -22), (-24, -45), (3, -49), (28, -43), (41, -23), (40, -1),
           (28, 17), (6, 23), (-21, 17)]
    shade(pic, translated(bag, x, y), *GOLD, poly=True)
    d = ImageDraw.Draw(pic)
    for offset in (-14, 5, 22):
        d.arc((x + offset - 18, y - 38, x + offset + 13, y + 17), 82, 269, fill='#e1ad70', width=4)
    d.line([(x - 14, y - 36), (x - 22, y - 14), (x - 20, y + 17)], fill='#5a8a7c', width=7, joint='curve')
    if side or rear:
        leaf(pic, x + 3, y - 31, gait, False)


def snout(pic, x, y, side, rear, adult, phase, moving):
    fur = JADE if adult else CREAM
    for sign in (-1, 1):
        ex = x + sign*(25 if side else 35)
        tip = -45 - PACE[phase]*sign*.21 if adult else -24 - BOB[phase]*sign
        outer = [(-13, 9), (-16, -13), (-17, -31), (-3, tip), (14, -35 if adult else -19),
                 (19, -12), (19, 9)]
        shade(pic, translated(outer, ex, y - 22), *fur, poly=True)
        if not rear and adult:
            edge = [(-6, 1), (-7, -15), (0, tip + 11), (10, -18), (11, 0)]
            shade(pic, translated(edge, ex, y - 22), *EAR, poly=True)
    cheek = (94 if side else 110, 78 if adult else 81)
    oval(pic, (x, y), cheek, fur)
    d = ImageDraw.Draw(pic)
    if rear:
        d.arc((x - 28, y - 16, x + 23, y + 25), 18, 162, fill=fur[1], width=4)
        return
    fx = x + (19 if side else 0)
    oval(pic, (fx, y + 16), (66 if side else 88, 53), CREAM)
    for ex in ([fx + 10] if side else [fx - 23, fx + 23]):
        if phase == 4 and not moving:
            d.arc((ex - 9, y - 5, ex + 9, y + 14), 196, 342, fill=INK[0], width=4)
        else:
            oval(pic, (ex, y + 1), (19, 22), INK)
            d.ellipse((ex - 5, y - 6, ex, y - 1), fill='#fff1cf')
        d.ellipse((ex - 10, y + 13, ex + 7, y + 18), fill='#eca795')
    mx = fx + (19 if side else 0)
    d.ellipse((mx - 6, y + 13, mx + 7, y + 20), fill='#916a7a')
    d.arc((mx - 11, y + 12, mx + 12, y + 24), 16, 161, fill='#a87787', width=4)


def creature(model, angle, phase, moving):
    pic = art()
    adult = model == 94
    side, rear = angle in ('east', 'west'), angle == 'north'
    travel = PACE[phase] if moving else BOB[phase]
    x, y = (124 if side else 118), 159 + BOB[phase]*(1 if moving else .65)
    if adult and (side or rear):
        seed_bag(pic, x - (53 if side else -31), y + 11, side, rear, travel)
    for sign in (-1, 1):
        dx = x + sign*(21 if side else 29)
        toe = (dx + travel*sign*.56, 233 - max(0, travel*sign)*.46)
        oval(pic, toe, (34 if adult else 29, 21), SLATE if adult else CREAM)
    oval(pic, (x, y + 26), (118 if adult else 103, 92 if adult else 76), SLATE if adult else CREAM)
    if adult:
        belt = [(-45, -4), (-22, 0), (31, -14), (39, -6), (26, 12), (-19, 17), (-39, 10)]
        shade(pic, translated(belt, x, y + 7), *LEAF, poly=True)
        oval(pic, (x + (16 if side else 1), y + 14), (24, 18), GOLD)
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        root = (x + sign*35, y + 8)
        tip = (root[0] + (18 if side else sign*15) + travel*.40, y + 26 - travel*sign*.30)
        outline_line(pic, [root, tip], '#90b4aa' if adult else '#e3ccaf', '#6d8c93' if adult else '#9a8590', 15)
        oval(pic, tip, (23, 18), JADE if adult else CREAM)
    hx, hy = x + (18 if side else 0), y - (37 if adult else 30)
    snout(pic, hx, hy, side, rear, adult, phase, moving)
    if not adult:
        sx = hx - (9 if side else 5)
        end = (sx + travel*.46, hy - 68)
        outline_line(pic, [(sx, hy - 34), (sx - 7, hy - 58), end], '#a7bb83', '#5c8371', 7)
        leaf(pic, *end, travel, False)
        leaf(pic, *end, -travel, True)
    if adult and not (side or rear):
        seed_bag(pic, x + 42, y + 25, side, rear, travel)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    BGRA['bank'].__globals__['windows'] = windows
    dirs = BGRA['DIRECTIONS']
    BGRA['build'](HERE, 'Celadon Seed creature stages for Pet25056', ((25056,), 93, 94), creature,
                  REFERENCES, parser.parse_args().check, layout={'stand': 24, 'walk': 24},
                  views={'stand': dirs, 'walk': dirs}, has_shadow=True)
