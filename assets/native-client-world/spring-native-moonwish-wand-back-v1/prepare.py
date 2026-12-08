"""Paint the crescent-and-star Moonwish Wand into its two native mount banks."""

import argparse
import math
from pathlib import Path
import runpy
from statistics import median

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
STYLE = runpy.run_path(str(HERE.parent / 'spring-native-flame-blade-and-illusion-staff-v1/prepare.py'))
PROPS, MOTION, FIT, MASK, Sprite, segment = (
    STYLE[key] for key in ('PROPS', 'MOTION', 'FIT', 'MASK', 'Sprite', 'segment')
)
ITEM = 2386


def native_mount(source):
    opacity = MASK(source, 128)
    pixels = opacity.load()
    spans = [[x for x in range(source.width) if pixels[x, y]] for y in range(source.height)]
    _, top, _, bottom = opacity.getbbox()
    socket_y = top + 17
    crown_x = median(x for row in spans[top + 2:socket_y - 2] for x in row)
    shaft_rows = [(y, median(span)) for y, span in enumerate(spans)
                  if span and socket_y + 8 < y < bottom - 3]
    first, last = shaft_rows[0], shaft_rows[-1]
    slope = (last[1] - first[1]) / (last[0] - first[0])
    intercept = median(x - slope * y for y, x in shaft_rows)
    socket = (intercept + slope * socket_y, socket_y)
    end_x = intercept + slope * (bottom - 2)
    return (crown_x, top + 9), socket, (end_x, bottom - 2)


def cubic(start, control_a, control_b, end):
    values = []
    for step in range(1, 15):
        t = step / 14
        u = 1 - t
        values.append(tuple(u**3 * p + 3*u*u*t * q + 3*u*t*t * r + t**3 * s
                            for p, q, r, s in zip(start, control_a, control_b, end)))
    return values


def moon_outline(center, rx, ry, handedness):
    def point(x, y):
        return center[0] + handedness * rx * x, center[1] + ry * y

    angles = (math.radians(15 + step * 215 / 18) for step in range(19))
    outer = [point(math.cos(theta), math.sin(theta)) for theta in angles]
    inside = cubic(outer[-1], point(-.112, -1.05), point(-.99, 1.28), outer[0])
    return outer + inside, outer, point


def paint_crown(pen, center, radii, handedness, facing, beat):
    rx, ry = radii
    outline, outer, point = moon_outline(center, rx, ry, handedness)
    pen.polygon(outline, (122, 80, 48, 255))
    gold, _, _ = moon_outline((center[0], center[1] - .35), rx * .92, ry * .91, handedness)
    pen.polygon(gold, (226, 164, 77, 255))
    pen.line(outer[7:17], (255, 220, 145, 255), 1.00)
    pen.line((point(-.75, .49), point(-.51, .74), point(-.16, .79), point(.27, .67)),
             (252, 202, 111, 255), .82)
    star_x, star_y = point(.18, -.25)
    star_radius = min(4.1, .63 * ry)
    star = []
    for index in range(10):
        angle = math.tau * index / 10 - math.pi / 2 + .08 * math.sin(beat * math.tau / 6)
        ray = star_radius * (.44 if index % 2 else 1)
        star.append((star_x + math.cos(angle) * ray * (.74 if facing == 0 else .95),
                     star_y + math.sin(angle) * ray))
    pen.polygon(star, (156, 94, 43, 255))
    pen.polygon([(star_x + .77 * (x - star_x), star_y + .77 * (y - star_y))
                 for x, y in star], (255, 211, 83, 255))
    pen.line((star[0], (star_x, star_y), star[2]), (255, 244, 177, 255), .65)
    if facing == 1:
        pen.line((point(-.69, .35), point(-.52, .49), point(-.42, .35), point(-.49, .22)),
                 (255, 229, 155, 255), .63)
    else:
        pen.oval(point(-.54, .62), .8, .75, (255, 233, 155, 255))


def paint_handle(pen, socket, end, facing, beat, width):
    def point(t, offset=0):
        return segment(socket, end, t, offset)

    pen.line((point(-.045), point(1.007)), (42, 76, 70, 255), width)
    pen.line((point(.025, -.27), point(.958, -.27)), (91, 173, 153, 255), width * .59)
    pen.line((point(.09, -.51), point(.92, -.51)), (181, 232, 203, 255), .67)
    for t, length in ((.01, .064), (.937, .060)):
        pen.line((point(t), point(t + length)), (131, 76, 43, 255), width + 1.2)
        pen.line((point(t + .009, -.38), point(t + length - .006, -.38)),
                 (235, 176, 90, 255), width * .67)
    pen.oval(point(.053), 1.26, 1.23, (167, 72, 56, 255), (248, 161, 88, 255), .66)
    flutter = math.sin(beat * math.tau / 6)
    side = -1 if facing == 3 else 1
    knot_end = point(.159, side * (3.1 + flutter * .43))
    pen.line((point(.061), point(.100, side * 2.1), knot_end), (167, 89, 55, 242), 1.25)
    pen.polygon((knot_end, point(.205, side * (3.85 + flutter * .43)),
                 point(.214, side * (2.35 + flutter * .43)), point(.172, side * 2.41)),
                (238, 182, 94, 240))
    pen.line((point(.170, side * 2.81), point(.202, side * (3.02 + flutter * .43))),
             (255, 223, 140, 248), .57)


def paint_trail(size, center, socket, end, facing, beat, width, bright):
    pen = Sprite(size)
    dx = 1 if facing == 3 else -1
    sway = math.sin(beat * math.tau / 6)
    route = [(center[0] + dx * distance,
              center[1] - 1.4 - 2.7 * math.sin(distance * .198 + sway) - .14 * distance)
             for distance in range(0, 34, 2)]
    pen.line(route, (215, 159, 73, bright), 2.15)
    pen.line((socket, end), (76, 167, 158, bright), width + 2.7)
    glow = pen.art.filter(ImageFilter.GaussianBlur(1.05 * STYLE['SCALE']))
    pen.art.paste(glow, (0, 0))
    for i, (x, y) in enumerate(route[3::4]):
        pen.oval((x, y + .7 * sway), .66, .45, (254, 202, 106, max(35, bright - 43 - i*12)))
    return pen


def paint_wand(source, direction, beat, geometry, crown_scale, width, shift, bright):
    center, socket, end = geometry
    x, y = center
    folded = direction == 0
    center = (x + shift[0], y + shift[1])
    radii = ((6.3 if folded else 10.0) * crown_scale, 9.1 * crown_scale)
    glow = paint_trail(source.size, center, socket, end, direction, beat, width, bright)
    hardware = Sprite(source.size)
    paint_handle(hardware, socket, end, direction, beat, width)
    paint_crown(hardware, center, radii, -1 if direction == 3 else 1, direction, beat)
    glow.art.alpha_composite(hardware.art)
    return glow.finish()


def fit_wand(art, source, row, item, direction, beat, limits, cache):
    masks = [MASK(source, level) for level in FIT['THRESHOLDS']]
    geometry = native_mount(source)
    cap = Image.new('L', source.size, 255)
    for _, level, face, _ in limits:
        outside_native_face = ImageChops.multiply(face, ImageChops.invert(MASK(source, level)))
        cap = ImageChops.darker(cap, outside_native_face.point(lambda value: level - 14 if value else 255))
    best = None
    for scale in (.89, 1, 1.10):
        for shift in ((0, .6), (-.7, 0), (.7, 0), (0, 1.5)):
            for factor, bright in ((.87, 114), (1, 139), (1.10, 160)):
                width = (2.15 if direction == 0 else 2.85) * factor
                picture = paint_wand(source, direction, beat, geometry, scale, width, shift, bright)
                picture.putalpha(ImageChops.darker(picture.getchannel('A'), cap))
                score = FIT['evaluate'](picture, masks, limits, row['pixelMode'])
                if score is not None and (best is None or score > best[0]):
                    best = score, picture, scale, shift, width, bright
    if best is None or best[0] < .48:
        raise ValueError(f'{item} frame {row["index"]}: painted mount overlap {best[0] if best else 0:.3f}')
    score, picture, scale, shift, width, bright = best
    return picture, {
        'projection': 'painted crescent, star, jade shaft, red knot and separate moving sparks',
        'view': 'edge' if direction == 0 else 'rear' if direction == 1 else 'front',
        'crownCenter': geometry[0], 'socket': geometry[1], 'handleEnd': geometry[2],
        'crownScale': scale, 'crownShift': shift, 'shaftWidth': width, 'trailAlpha': bright,
        'silhouetteScore': round(score, 4),
    }


def walk_preview(entries, check):
    entry, = (entry for entry in entries if entry['nativePath'].endswith('_walk.img'))
    binary = (MOTION['ROOT'] / entry['file']).read_bytes()
    codec = MOTION['CODEC']
    meta, _ = codec['inspect_native'](binary, metadata_only=True)
    sheet = Image.new('RGB', (612, 448), '#24393b')
    labels = ImageDraw.Draw(sheet)
    for row in meta['frames']:
        facing, phase = divmod(row['index'], 6)
        left, top = 102 * phase, 112 * facing
        labels.text((left + 4, top), f'{"ENWS"[facing]} {phase + 1}', fill='#f8eacd')
        labels.rectangle((left, top + 12, left + 99, top + 111), fill='#34534c')
        x, y = row['frameOffset']
        picture = codec['decode_native_frame'](binary, row)
        sheet.paste(picture, (left + x, top + 12 + y), picture)
    MOTION['IO']['png_write'](HERE / 'preview/walk.png', sheet, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    MOTION['render'].__globals__['choose_pose'] = fit_wand
    build = MOTION['build']
    build.__globals__.update(HERE=HERE, __doc__=__doc__,
                             select=lambda baseline, catalog, icons: PROPS['select'](
                                 baseline, catalog, icons, (ITEM,)))
    result = build(args.from_readback, args.check)
    if len(result[3]) != 2:
        raise SystemExit('The two native wand banks must pass together')
    walk_preview(result[3], args.check)
    if args.fixture:
        MOTION['WORLD']['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
