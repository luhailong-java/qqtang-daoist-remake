"""Fit original festival vehicles to native rider views and frame windows."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
CARTS = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-cart-cloud-v1/prepare.py'))
BASE = CARTS['BASE']
assemble = CARTS['rounded_pieces']
ITEMS = {
    1479: 10, 1543: 14, 1762: 17, 1944: 18, 2065: 21, 2066: 22, 2149: 23,
    2361: 25, 2509: 28, 2621: 29, 2775: 31, 2776: 32, 2777: 33, 2778: 34,
    2903: 36, 3644: 39, 3658: 41, 3825: 45, 4276: 51,
}
ROADSTERS = {1543, 2066, 2775, 2776, 2777, 2778}
ROUND_CABS = {1479, 1944, 2149, 2509}


def darker(tile, brightness):
    adjusted = ImageEnhance.Brightness(tile.convert('RGB')).enhance(brightness).convert('RGBA')
    adjusted.putalpha(tile.getchannel('A'))
    return adjusted


def racing(paint):
    left = ((0, 29, 30, 95), (4, 50, 29, 45), False, 8)
    right = ((70, 26, 100, 95), (73, 51, 25, 42), False, 8)
    side = assemble(paint, [
        ((18, 11, 80, 57), (11, 5, 49, 59), False, 11),
        ((45, 50, 87, 94), (27, 55, 69, 36), False, 12),
        left, right,
    ])
    rear = assemble(paint, [
        left, right,
        ((29, 12, 70, 54), (21, 9, 58, 53), True, 10),
        ((0, 0, 100, 30), (9, 42, 82, 27), True, 6),
        ((36, 46, 63, 76), (27, 59, 46, 31), True, 10),
    ])
    return side, darker(rear, .93)


def cute_car(paint):
    far_tire = ((0, 48, 30, 100), (9, 56, 24, 41), False, 10)
    close_tire = ((69, 43, 100, 100), (70, 57, 28, 40), False, 10)
    side = assemble(paint, [
        ((18, 0, 77, 78), (7, 3, 65, 79), False, 26),
        ((41, 27, 99, 93), (38, 32, 62, 62), False, 21),
        far_tire, close_tire,
    ])
    rear = assemble(paint, [
        far_tire, close_tire,
        ((23, 5, 78, 74), (18, 6, 64, 78), True, 28),
        ((12, 50, 37, 77), (20, 61, 31, 24), False, 12),
        ((65, 50, 95, 77), (49, 61, 31, 24), False, 12),
        ((26, 83, 76, 100), (19, 80, 63, 16), False, 6),
    ])
    return side, darker(rear, .91)


def wide_body(paint):
    hull = ((7, 51, 95, 100), (13, 45, 83, 55), False, 16)
    side = assemble(paint, [
        ((0, 0, 100, 84), (0, 3, 99, 88), False, 8),
        hull,
    ])
    rear = assemble(paint, [
        ((0, 25, 33, 99), (5, 17, 40, 82), False, 12),
        ((57, 27, 100, 99), (58, 10, 39, 84), True, 16),
        ((19, 43, 81, 97), (13, 29, 74, 70), True, 23),
        ((38, 28, 68, 60), (33, 35, 37, 34), False, 14),
    ])
    return side, darker(rear, .94)


def forward_and_rear(paint, sample, badge):
    front = assemble(paint, [
        ((0, 14, 33, 94), (4, 10, 35, 86), False, 15),
        ((66, 10, 100, 97), (63, 10, 34, 86), False, 15),
        (sample, (17, 8, 66, 88), False, 24),
        (badge, (38, 57, 23, 23), False, 10),
    ])
    rear = assemble(paint, [
        ((0, 29, 33, 94), (9, 26, 30, 69), True, 12),
        ((66, 26, 100, 97), (61, 23, 30, 72), True, 12),
        (sample, (15, 14, 71, 84), True, 27),
        (badge, (38, 64, 26, 23), True, 12),
    ])
    return front, darker(rear, .91)


def distinct_views(item, original):
    south = original
    if item in ROADSTERS:
        east, north = racing(original)
    elif item in ROUND_CABS:
        east, north = cute_car(original)
    elif item in (1762, 2621, 2903, 3644, 3658):
        east, north = wide_body(original)
    elif item == 2065:
        east = assemble(original, [
            ((27, 17, 80, 96), (17, 7, 81, 89), False, 31),
            ((0, 16, 35, 90), (1, 20, 32, 71), False, 14),
            ((63, 51, 100, 98), (59, 53, 32, 46), True, 11),
        ])
        north = assemble(original, [
            ((4, 12, 32, 92), (1, 10, 32, 87), False, 10),
            ((68, 24, 99, 98), (66, 11, 33, 87), False, 10),
            ((25, 60, 64, 89), (15, 28, 68, 68), True, 24),
            ((41, 81, 64, 99), (29, 76, 43, 23), False, 8),
        ])
    elif item == 2361:
        east = original
        south, north = forward_and_rear(original, (4, 46, 91, 100), (57, 56, 79, 79))
    elif item == 3825:
        east = original
        south, north = forward_and_rear(original, (19, 16, 74, 87), (33, 74, 64, 95))
    else:
        east = original
        south, north = forward_and_rear(original, (30, 17, 82, 79), (26, 73, 79, 97))
    return east, north, ImageOps.mirror(east), south


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, distinct_views=distinct_views, __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No new vehicles passed.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
