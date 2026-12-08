"""Build the native orbit, sunbeam and cloud-tail motions from licensed project paintings."""

import argparse
from math import cos, pi, sin
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-next-v1/prepare.py'))
ITEMS = {4536: 58, 4557: 64, 4562: 60, 4641: 65}
alpha_box, crop, resize = (BASE[name] for name in ('alpha_box', 'crop', 'resize'))


def sprite(paint, sample, angle=0):
    tile = crop(paint, sample)
    tile = tile.convert('RGBa').rotate(angle, resample=Image.Resampling.BICUBIC, expand=True).convert('RGBA')
    return tile.crop(tile.getchannel('A').getbbox())


def place(board, tile, xy, size):
    board.alpha_composite(resize(tile, size), tuple(round(value) for value in xy))


def coin_orbit(paint, phase, width, height, scale, turn):
    gold = ((15, 22, 40, 44), (31, 0, 56, 22), (72, 5, 89, 30),
            (26, 48, 52, 71), (55, 72, 78, 100))
    board = Image.new('RGBA', (width, height))
    radius_x, radius_y = width * .5, height * .5
    use = (0, 2, 4, 1, 3, 0, 4)
    for i, mark in enumerate(use):
        theta = 2 * pi * i / len(use) + phase * pi / 13 + turn
        tile = sprite(paint, gold[mark], angle=12 * sin(theta))
        size = max(4, round(width * scale * (.19 + .06 * sin(theta) ** 2))), max(5, round(height * scale * .18))
        x = (radius_x - size[0] / 2) * (1 + cos(theta))
        y = (radius_y - size[1] / 2) * (1 + sin(theta))
        place(board, tile, (x, y), size)
    return board


def sunlight(paint, phase, width, height, scale, turn):
    arcs = ((0, 10, 100, 33), (0, 33, 100, 63), (0, 67, 100, 89))
    board = Image.new('RGBA', (width, height))
    count = 2 if height < 47 else 3
    panel = min(height, max(12, round(height * scale * .63)))
    for i in range(count):
        tile = sprite(paint, arcs[(phase + i) % len(arcs)], angle=0 if turn == 0 else 3 * turn)
        y = round((height - panel) * i / (count - 1))
        place(board, tile, (0, y), (width, panel))
    return board


def twin_wisps(paint, phase, width, height, scale, turn):
    board = Image.new('RGBA', (width, height))
    top = sprite(paint, (35, 0, 100, 61), angle=8 * turn + (phase - 2) * 4)
    low = sprite(paint, (0, 41, 71, 100), angle=-8 * turn - (phase - 2) * 3)
    if width < height + 5:
        tile = top if phase % 2 else low
        place(board, tile, (0, 0), (width, height))
        return board
    narrow = max(10, round(width * .45 * scale))
    main_h = max(8, round(height * .74 * scale))
    second_h = max(7, round(height * .60 * scale))
    left, right = (low, top) if turn >= 0 else (top, low)
    phase_y = (0, .24, .54, 1, .75, .32)[phase]
    place(board, left, (0, (height - main_h) * phase_y), (narrow, main_h))
    place(board, right, (width - narrow, (height - second_h) * (1 - phase_y)), (narrow, second_h))
    return board


def jade_hoop(paint, phase, width, height, scale, turn):
    density = 3
    board = Image.new('RGBA', (width * density, height * density))
    draw = ImageDraw.Draw(board)
    rail = max(5, round(min(board.size) * .102 * scale))
    inset = rail * .66
    x = round(inset * turn)
    shadow = x, inset, board.width - 1 - abs(x), board.height - 1
    front = abs(x), 0, board.width - 1 - x, board.height - 1 - round(inset)
    draw.ellipse(shadow, outline='#806021', width=rail)
    draw.ellipse(shadow, outline='#51947b', width=max(1, rail // 3))
    draw.ellipse(front, outline='#90531d', width=rail)
    draw.ellipse(front, outline='#e6a84b', width=max(3, round(rail * .68)))
    draw.ellipse(front, outline='#ffdda2', width=max(1, rail // 4))
    jewel = sprite(paint, (2, 29, 31, 57))
    flower = sprite(paint, (53, 0, 73, 17))
    for i, theta in enumerate((.34, 1.88, 3.39, 5.09)):
        theta += phase * pi / 14
        size = max(6, round(rail * (1.45 if i % 2 else 1.9)))
        center = ((board.width - size) * (1 + cos(theta)) / 2,
                  (board.height - size) * (1 + sin(theta)) / 2)
        place(board, flower if i % 2 else jewel, center, (size, size))
    return resize(board, (width, height))


def fit_orbit(view, stock, phase, checks, mode, item):
    if mode != 8:
        raise ValueError('Orbit cels need the fixed BGRA layer.')
    art, direction = view
    art_by_item = {4536: jade_hoop, 4557: coin_orbit, 4562: sunlight, 4641: twin_wisps}
    painter = art_by_item[item]
    _, bounds, area = alpha_box(stock.getchannel('A'), 32)
    x, y, right, bottom = bounds
    reference_width, reference_height = right - x, bottom - y
    sizes = ((1, 1), (.96, 1), (1, .96), (.92, 1), (1, .92), (.94, .94))
    offsets = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, -1), (2, -1), (0, 2), (0, -2),
               (2, 2), (-2, 2), (2, -2), (-2, -2))
    heading = (0, .13, -.18, .26)[direction]
    for width_ratio, height_ratio in sizes:
        width, height = round(reference_width * width_ratio), round(reference_height * height_ratio)
        for scale in (1, 1.2, .80, 1.38, .65):
            for turn in (0, .73, -.73, .30, -.30, 1.20, -1.20):
                picture = painter(art, phase, width, height, scale, turn + heading)
                for dx, dy in offsets:
                    left = x + (reference_width - width) // 2 + dx
                    top = y + (reference_height - height) // 2 + dy
                    if min(left, top) < 0 or left + width > stock.width or top + height > stock.height:
                        continue
                    candidate = Image.new('RGBA', stock.size)
                    candidate.alpha_composite(picture, (left, top))
                    masks = {limit: alpha_box(candidate.getchannel('A'), limit) for limit in (32, 128)}
                    _, new_bounds, new_area = masks[32]
                    if not new_bounds or not .50 <= new_area / area <= 1.42:
                        continue
                    if max(abs(a - b) for a, b in zip(new_bounds, bounds, strict=True)) > 5:
                        continue
                    if all(BASE['WARDROBE']['overlap'](masks[limit][0], face) <= max_face
                           and (touch < 8 or BASE['WARDROBE']['overlap'](masks[limit][0], torso) >= max(2, round(touch * .29)))
                           for limit, face, torso, max_face, touch in checks):
                        return candidate, {
                            'insideNativeXYWH': [left, top, width, height], 'sourceOpacityWindow': bounds,
                            'opacityWindow': new_bounds, 'phase': phase, 'componentScale': scale,
                            'turn': turn + heading, 'drawnDirection': direction,
                        }
    raise ValueError('The original effect pieces do not fit the native occlusion envelope.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, local_fit=fit_orbit, __doc__=__doc__,
                             distinct_views=lambda item, picture: tuple((picture, i) for i in range(4)))
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No new effects passed.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
