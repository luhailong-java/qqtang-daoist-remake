"""Paint the golden ring and cloud wisp attachment animations."""

import argparse
from math import cos, pi, sin
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ORBIT = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-orbits-v1/prepare.py'))
BASE = ORBIT['BASE']
ITEMS = {4562: 60, 4641: 65}


def sunlight(paint, phase, width, height, scale, turn):
    factor = 4
    board = Image.new('RGBA', (width * factor, height * factor))
    glow = Image.new('RGBA', board.size)
    halo = ImageDraw.Draw(glow)
    draw = ImageDraw.Draw(board)
    pulse = sin(phase * pi / 3)
    centers = (.22, .51, .79)
    for x in (.18, .82):
        halo.line([(board.width*x, 1), (board.width*(x+.035*pulse), board.height*.21),
                   (board.width*(x+.045*turn), board.height*.5), (board.width*x, board.height-2)],
                  fill=(254, 212, 128, 126), width=2 * factor)
    for index, share in enumerate(centers):
        y = board.height * (share + .024 * pulse)
        left = (index + 1) * .35 * factor
        right = board.width - left - 1
        thickness = max(2, round(min(board.size) * .025 * scale))
        arc_height = board.height * (.18 + .019 * cos(turn + index))
        box = (left, y - arc_height / 2, right, y + arc_height / 2)
        halo.ellipse(box, fill=(251, 210, 125, 59), outline=(242, 194, 87, 105), width=2 * thickness)
        draw.arc(box, 4, 176, fill='#f6c77b', width=thickness + 1)
        draw.arc(box, 183, 354, fill=(96, 147, 102, 181), width=thickness)
        for side in (-1, 1):
            x = board.width * (.5 + side * (.37 + .043 * sin(turn + index + pulse)))
            radius = max(3, thickness + round(2 * sin(phase + index)))
            draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill='#ffe6a5', outline='#c28138', width=2)
            draw.line(((x-radius*1.2, y), (x+radius*1.2, y)), fill='#fff1bb', width=1)
    panel = glow.filter(ImageFilter.GaussianBlur(.85 * factor))
    panel.alpha_composite(board)
    return ORBIT['resize'](panel, (width, height))


def twin_wisps(paint, phase, width, height, scale, turn):
    board = Image.new('RGBA', (width, height))
    wave = sin(phase * pi / 3 + turn)
    left = ORBIT['sprite'](paint, (0, 39, 72, 100), angle=7 * wave)
    right = ORBIT['sprite'](paint, (34, 0, 100, 65), angle=-7 * wave)
    if width <= height * 1.28:
        piece = left if turn >= 0 else right
        ORBIT['place'](board, piece, (0, 0), (width, height))
        return board
    ratio = max(.25, min(.41, .31 * scale))
    piece_width = max(5, round(width * ratio))
    tall = max(8, round(height * (.63 + .13 * abs(wave))))
    top = round((height - tall) * (.5 + .45 * wave))
    ORBIT['place'](board, left, (0, top), (piece_width, tall))
    ORBIT['place'](board, right, (width-piece_width, height-tall-top), (piece_width, tall))
    draw = ImageDraw.Draw(board)
    for x, y in ((max(2, round(width*.18 + 2*wave)), 1), (round(width*.84 - 2*wave), height-2)):
        draw.ellipse((x-1,y-1,x+1,y+1), fill=(132, 218, 195, 130), outline=(214, 251, 223, 160))
    return board


def fit_around_rider(view, stock, phase, checks, mode, item):
    if mode != 8:
        raise ValueError('This effect requires its registered BGRA drawing lane')
    paint, direction = view
    painter = sunlight if item == 4562 else twin_wisps
    old_alpha = stock.getchannel('A')
    _, bounds, original_area = ORBIT['alpha_box'](old_alpha, 32)
    left, top, right, bottom = bounds
    width, height = right-left, bottom-top
    clipped = Image.new('L', stock.size, 255)
    mount = Image.new('L', stock.size)
    for threshold, face, torso, _, touch in checks:
        source_support = old_alpha.point(lambda a: 255 if a >= threshold else 0)
        face_clearance = ImageChops.multiply(face, ImageChops.invert(source_support))
        clipped = ImageChops.darker(clipped, face_clearance.point(lambda value: threshold-1 if value else 255))
        if touch >= 8:
            mount = ImageChops.lighter(mount, ImageChops.multiply(source_support, torso))

    sizes = ((1, 1), (.96, .96), (1, .94))
    for width_scale, height_scale in sizes:
        span = round(width * width_scale), round(height * height_scale)
        for tilt in (0, -.3, .3, -.7, .7):
            turn = tilt + (0, .19, -.13, .31)[direction]
            for density in (1, 1.24, .83):
                position = left + (width-span[0])//2, top + (height-span[1])//2
                output = Image.new('RGBA', stock.size)
                output.alpha_composite(painter(paint, phase, *span, density, turn), position)
                for reflected in (0, 66, 137, 214):
                    candidate = output.copy()
                    if reflected:
                        # A soft reflection where a ring or wisp crosses the robe.
                        glow = Image.new('RGBA', stock.size, '#ffd68a' if item == 4562 else '#8edfc6')
                        glow.putalpha(mount.filter(ImageFilter.GaussianBlur(.85)).point(lambda a: a * reflected // 255))
                        candidate = Image.alpha_composite(glow, candidate)
                    candidate.putalpha(ImageChops.darker(candidate.getchannel('A'), clipped))
                    masks = {level: ORBIT['alpha_box'](candidate.getchannel('A'), level) for level in (32, 128)}
                    _, outline, area = masks[32]
                    if (not outline or not .50 <= area/original_area <= 1.42
                            or max(abs(a-b) for a, b in zip(outline, bounds, strict=True)) > 5):
                        continue
                    overlap = BASE['WARDROBE']['overlap']
                    if all(overlap(masks[level][0], face) <= limit
                           and (touch < 8 or overlap(masks[level][0], torso) >= max(2, round(touch*.29)))
                           for level, face, torso, limit, touch in checks):
                        return candidate, {'authoredEnvelope': outline, 'nativeEnvelope': bounds, 'phase': phase,
                                           'direction': direction, 'turn': turn, 'mountReflection': reflected}
    return ORBIT['fit_orbit'](view, stock, phase, checks, mode, item)


def effect_contact(item, photos, frames, _actors, _layer):
    board = Image.new('RGB', (6*106, 4*108), '#273a31')
    labels = ImageDraw.Draw(board)
    for index, (picture, frame) in enumerate(zip(photos, frames, strict=True)):
        direction, phase = divmod(index, 6)
        x, y = phase * 106, direction * 108
        tile = Image.new('RGBA', (100, 100), '#43644f')
        tile.alpha_composite(picture, tuple(frame['frameOffset']))
        board.paste(tile, (x+2, y+5))
        labels.text((x+3, y), f'{item} · {index:02}', fill='#ffedcc')
    return board


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    fit = ORBIT['fit_orbit']
    fit.__globals__.update(sunlight=sunlight, twin_wisps=twin_wisps)
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, local_fit=fit_around_rider, review=effect_contact, __doc__=__doc__,
                             distinct_views=lambda item, picture: tuple((picture, i) for i in range(4)))
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'Neither original surround effect passed the native placement checks.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
