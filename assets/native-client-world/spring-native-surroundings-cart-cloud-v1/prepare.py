"""Assemble original cart and cloud art as four-direction native wearables."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-next-v1/prepare.py'))
ITEMS = {
    1542: 13, 2163: 24, 2377: 26, 3653: 40, 3754: 43, 3905: 46,
    4321: 55, 4426: 56, 4536: 58, 4557: 64, 4562: 60, 4641: 65,
}
compose, crop, rowboat_bow, resize = (
    BASE[name] for name in ('composite', 'crop', 'rowboat_bow', 'resize'))


def rounded_pieces(paint, pieces):
    board = Image.new('RGBA', (300, 300))
    for sample, position, mirror, radius in pieces:
        x, y, width, height = (value * 3 for value in position)
        piece = crop(paint, sample)
        if mirror:
            piece = ImageOps.mirror(piece)
        piece = resize(piece, (width, height))
        if radius:
            mask = Image.new('L', piece.size)
            ImageDraw.Draw(mask).rounded_rectangle((2, 2, width - 3, height - 3), radius * 3, fill=255)
            piece.putalpha(ImageChops.multiply(piece.getchannel('A'), mask.filter(ImageFilter.GaussianBlur(2.1))))
        board.alpha_composite(piece, (x, y))
    return board.crop(board.getchannel('A').point(lambda alpha: 255 if alpha >= 34 else 0).getbbox())


def pig_cart(paint):
    far_wheel = ((0, 52, 24, 100), (9, 58, 24, 41), False, 6)
    near_wheel = ((76, 52, 100, 100), (65, 60, 26, 39), False, 6)
    lower_trim = ((26, 79, 75, 100), (19, 73, 62, 24), False, 8)
    roof = ((24, 0, 75, 37), (20, 5, 60, 35), False, 5)
    rear = rounded_pieces(paint, [
        far_wheel, near_wheel, lower_trim, roof,
        ((36, 31, 55, 48), (26, 26, 49, 62), False, 22),
        ((65, 62, 77, 80), (52, 47, 24, 35), True, 12),
        ((32, 87, 71, 99), (32, 72, 35, 16), True, 6),
        ((0, 28, 31, 48), (15, 35, 23, 20), False, 5),
        ((69, 27, 100, 47), (65, 34, 23, 21), False, 5),
    ])
    east = rounded_pieces(paint, [
        far_wheel, roof,
        ((21, 28, 77, 82), (29, 22, 63, 61), False, 25),
        ((46, 54, 72, 87), (63, 42, 35, 42), False, 15),
        ((0, 22, 36, 53), (19, 27, 41, 31), False, 9),
        lower_trim, near_wheel,
    ])
    return east, rear


def pumpkin_cart(paint):
    wheel = ((1, 55, 24, 92), (6, 60, 30, 36), False, 7)
    far_wheel = ((77, 43, 100, 96), (65, 58, 27, 38), True, 7)
    shell = ((20, 28, 80, 95), (19, 16, 69, 73), False, 25)
    east = rounded_pieces(paint, [far_wheel, shell, wheel,
        ((42, 0, 62, 31), (44, 0, 29, 32), False, 6)])
    rear = rounded_pieces(paint, [wheel, far_wheel,
        ((38, 46, 76, 96), (21, 19, 62, 73), True, 28),
        ((42, 0, 62, 31), (38, 0, 26, 34), True, 6)])
    return east, rear


def round_hull(paint, upper, bottom, trim):
    east = compose(paint, [
        (upper, (36, 2, 63, 77), False),
        (bottom, (0, 46, 100, 54), False),
        (trim, (61, 48, 30, 29), False),
    ])
    rear = compose(paint, [
        (upper, (28, 0, 44, 71), True),
        (bottom, (7, 43, 86, 57), True),
        (trim, (40, 53, 20, 34), True),
    ])
    return east, rear


def distinct_views(item, paint):
    south = paint
    if item == 1542:
        east, rear = pig_cart(paint)
    elif item == 2163:
        east, rear = pumpkin_cart(paint)
    elif item == 2377:
        # Use the outer white cloud curls to close the back of the face panel.
        east = rounded_pieces(paint, [
            ((1, 3, 65, 98), (0, 1, 70, 97), False, 8),
            ((51, 5, 99, 83), (45, 8, 54, 83), False, 19)])
        rear = rounded_pieces(paint, [
            ((1, 3, 48, 84), (0, 5, 62, 92), False, 15),
            ((73, 39, 100, 95), (46, 8, 54, 87), False, 23),
            ((0, 55, 51, 86), (27, 34, 52, 50), True, 22),
            ((29, 68, 62, 99), (33, 60, 36, 38), False, 12)])
    elif item == 3653:
        # Turn the complete clay rim as a unit so it stays continuous.
        east = resize(paint, (round(paint.width * .82), paint.height)).convert('RGBa').rotate(
            -4, expand=True, resample=Image.Resampling.BICUBIC).convert('RGBA')
        rear = rounded_pieces(paint, [
            ((0, 0, 100, 100), (5, 0, 90, 99), True, 0),
            ((10, 53, 28, 81), (31, 55, 38, 27), False, 10)])
    elif item == 3754:
        east = ImageOps.mirror(paint)
        rear, south = rowboat_bow(paint, True), rowboat_bow(paint, False)
    elif item == 3905:
        east, rear = round_hull(paint, (18, 0, 77, 71), (0, 46, 100, 100), (65, 53, 92, 91))
    elif item == 4321:
        east = compose(paint, [
            ((0, 0, 48, 87), (0, 0, 57, 93), False),
            ((31, 37, 85, 100), (41, 30, 59, 70), False)])
        rear = compose(paint, [
            ((0, 0, 34, 78), (3, 6, 36, 81), False),
            ((66, 0, 100, 79), (61, 6, 36, 81), False),
            ((28, 55, 74, 100), (19, 45, 62, 55), True)])
    elif item == 4426:
        east = compose(paint, [
            ((1, 0, 49, 74), (15, 0, 54, 70), False),
            ((47, 14, 100, 92), (44, 16, 56, 77), False),
            ((10, 59, 89, 100), (0, 55, 87, 45), False)])
        rear = compose(paint, [
            ((0, 36, 33, 96), (9, 6, 44, 80), True),
            ((66, 28, 100, 96), (50, 4, 44, 81), True),
            ((20, 64, 79, 100), (14, 48, 72, 52), True)])
    elif item in (4536, 4557, 4562):
        # Closed rings and moving coins have no labeled front face.
        east = resize(paint, (round(paint.width * .73), paint.height))
        rear = ImageOps.mirror(paint)
    else:
        top = (28, 0, 100, 59)
        low = (0, 39, 77, 100)
        east = compose(paint, [(top, (35, 0, 65, 60), False), (low, (0, 41, 65, 59), False)])
        rear = compose(paint, [(top, (0, 0, 61, 61), True), (low, (34, 40, 66, 60), True)])
    return east, rear, ImageOps.mirror(east), south


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    # Use the same immutable envelope and the full rider tests as the earlier batch.
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, distinct_views=distinct_views, __doc__=__doc__)
    manifest, receipt, stock, built = build(args.from_readback, args.check)
    if not built:
        parser.exit(1, 'No new mounted appearances passed.\n')
    if args.fixture:
        BASE['CAP']['exercise'](manifest, receipt, stock, built, args.check)


if __name__ == '__main__':
    main()
