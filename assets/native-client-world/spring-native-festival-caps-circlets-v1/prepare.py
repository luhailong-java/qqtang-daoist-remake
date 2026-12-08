"""Build original circlets, open hoods and visor backs for four native angles."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
CURVED = runpy.run_path(str(HERE.parent / 'spring-native-festival-caps-silhouettes-v1/prepare.py'))
PIPELINE, PROFILE = CURVED['PIPELINE'], CURVED['PROFILE']
ADJUST, CAP, MOUNT = (CURVED[key] for key in ('ADJUST', 'CAP', 'MOUNT'))
ITEMS = (309, 1191, 1358, 1634, 2138, 2139, 2339, 2478, 2483, 3617, 3618, 4089, 4125,
         4199, 4496, 4553, 4554, 4681)
VISUAL_HOLDS = {}


def shell_helmet(front, item):
    if item == 4089:
        side = PROFILE['finished'](front, [
            ((6, 2, 77, 97), (2, 2, 95, 96), False),
            ((73, 45, 100, 76), (67, 49, 100, 87), False),
        ])
        north = PROFILE['back_panel'](front, (42, 48, 56, 62), (7, 2, 93, 99), [
            ((3, 38, 26, 88), (5, 34, 25, 91), True),
            ((77, 39, 100, 89), (75, 34, 95, 91), True),
            ((22, 3, 80, 16), (14, 5, 88, 28), True),
        ])
        opening = Image.new('L', front.size)
        ImageDraw.Draw(opening).ellipse(ADJUST['rect']((28, 27, 70, 76)), fill=218)
        front.putalpha(ImageChops.subtract(front.getchannel('A'), opening.filter(ImageFilter.GaussianBlur(4))))
    else:
        side = PROFILE['finished'](front, [
            ((3, 1, 70, 92), (5, 2, 95, 91), False),
            ((73, 12, 100, 92), (52, 12, 91, 96), True),
        ])
        material = {309:(31, 38, 43, 48), 1191:(33, 43, 47, 53), 1358:(59, 20, 68, 32),
                    1634:(35, 15, 49, 24), 2139:(38, 11, 50, 22), 4125:(35, 22, 49, 33)}[item]
        north = PROFILE['back_panel'](front, material, (7, 18, 93, 94), [
            ((14, 2, 85, 27), (15, 1, 85, 36), True),
            ((2, 27, 27, 96), (3, 25, 28, 97), True),
            ((73, 27, 98, 96), (73, 25, 97, 97), True),
        ])
        if item == 1358:
            north = rounded_border(north, 17)
            side = rounded_border(side, 14)
    return side, north, 'Near trim projects around a new curved rear shell using the same primary material'


def rounded_border(picture, radius):
    mask = Image.new('L', picture.size)
    width, height = picture.size
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1),
                                          radius * min(width, height) // 100, fill=255)
    picture.putalpha(ImageChops.multiply(picture.getchannel('A'), mask.filter(ImageFilter.GaussianBlur(2))))
    return ADJUST['trim'](picture)


def open_hood(front, item):
    material = {2138:(36, 23, 43, 31), 2339:(32, 40, 43, 52), 2478:(32, 39, 48, 46),
                2483:(31, 45, 43, 56), 4496:(30, 17, 42, 27), 4681:(38, 13, 50, 27)}[item]
    ears = item in (2138, 2478, 2483, 4496)
    back_bounds = (7, 24 if ears else 7, 94, 97)
    north = PROFILE['back_panel'](front, material, back_bounds, [
        ((4, 0, 40, 41), (2, 0, 43, 41), True),
        ((59, 0, 95, 41), (58, 0, 99, 41), True),
        ((1, 51, 26, 99), (0, 49, 28, 99), True),
        ((74, 52, 99, 99), (71, 49, 99, 99), True),
    ])
    side = PROFILE['finished'](front, [
        ((3, 0, 70, 99), (4, 0, 96, 98), False),
        ((73, 28, 98, 90), (58, 35, 92, 90), True),
    ])
    if item == 2138:
        north = PROFILE['back_panel'](front, (26, 22, 37, 31), (6, 18, 94, 98), [
            ((1, 1, 23, 25), (0, 0, 28, 31), True),
            ((77, 1, 99, 26), (73, 0, 99, 31), True),
            ((0, 57, 13, 98), (6, 57, 19, 96), True),
            ((87, 57, 100, 98), (81, 57, 94, 96), True),
        ])
    if item == 4496:
        north = PROFILE['back_panel'](front, (36, 34, 46, 42), (5, 8, 97, 93), [
            ((23, 0, 57, 24), (18, 0, 65, 34), False),
            ((1, 57, 30, 97), (1, 51, 32, 93), True),
            ((25, 73, 70, 100), (26, 68, 83, 100), True),
        ])
        north = rounded_border(north, 21)
    return side, north, 'One near ear or drape and a structurally closed nape in the original textile'


def draped_headwrap(front, item):
    side = PROFILE['finished'](front, [
        ((1, 0, 78, 57), (2, 0, 98, 68), False),
        ((61, 20, 98, 98), (44, 24, 82, 98), False),
    ])
    if item == 4554:
        north = PROFILE['finished'](front, [
            ((1, 0, 99, 36), (0, 0, 100, 49), True),
            ((0, 30, 30, 100), (0, 33, 36, 98), True),
            ((68, 31, 100, 100), (64, 34, 100, 99), True),
        ])
        return side, north, 'Open flower wreath and two pale silk ties preserve the nape opening'
    top = (27, 15, 43, 27)
    north = PROFILE['back_panel'](front, top, (6, 9, 94, 67), [
        ((1, 42, 30, 96), (1, 42, 30, 99), True),
        ((69, 41, 98, 95), (70, 42, 99, 99), True),
        ((11, 0, 87, 18), (10, 2, 90, 26), True),
    ])
    return side, north, 'Headwrap side fold and unmarked rear with separate hanging fabric'


def airy_circlet(front, item):
    if item == 4553:
        side = PROFILE['finished'](front, [((2, 0, 69, 100), (2, 0, 93, 100), False)])
        north = PROFILE['finished'](front, [
            ((8, 0, 54, 94), (0, 0, 55, 97), True),
            ((47, 1, 94, 96), (47, 1, 100, 99), True),
        ])
        return side, north, 'Separate red plume edges tucked toward the nape'
    side = PROFILE['finished'](front, [
        ((5, 0, 57, 96), (5, 3, 80, 99), False),
        ((66, 45, 96, 87), (59, 47, 95, 91), True),
    ])
    north = PROFILE['finished'](front, [
        ((2, 0, 54, 84), (0, 3, 52, 86), True),
        ((49, 0, 98, 86), (47, 4, 99, 88), True),
        ((32, 67, 66, 95), (27, 70, 73, 98), True),
    ])
    return side, north, 'Independent folded wire ends and narrow rear joining bead'


def artwork(item, icon):
    views, evidence = CURVED['FOLLOW']['cap_art'](item, icon)
    front = CURVED['CLEARANCE']['prepared_source'](views[3])
    if item in (309,1191,1358,1634,2139,4089,4125):
        side, rear, detail = shell_helmet(front, item)
    elif item in (2138,2339,2478,2483,4496,4681):
        side, rear, detail = open_hood(front, item)
    elif item in (3617,3618,4554):
        side, rear, detail = draped_headwrap(front, item)
    else:
        side, rear, detail = airy_circlet(front, item)
    return [side, rear, ImageOps.mirror(side), front], {**evidence, 'authoredProjection': detail}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    result = PIPELINE['package'](HERE, ITEMS, VISUAL_HOLDS, artwork, MOUNT['register'], __doc__,
                                 args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No caps passed native geometry and overlap checks.\n')
    if args.fixture:
        CAP['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
