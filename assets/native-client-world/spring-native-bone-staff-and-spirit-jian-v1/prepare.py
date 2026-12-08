"""Register the separately painted bone staff and spirit jian in their native back mounts."""

import argparse
from math import cos, hypot, pi, sin
from pathlib import Path
import runpy
from statistics import median

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-npack-folded-backs-v1/prepare.py'))
FIT, MASK, CONTOUR = BASE['FIT'], BASE['MASK'], BASE['HELD']['contoured_art']
ITEMS = (4164, 4511)
REGIONS = {
    4164: (
        ((0, 0), (361, 0), (361, 1023), (0, 1023)),
        ((361, 0), (927, 0), (927, 1023), (361, 1023)),
        ((927, 0), (1535, 0), (1535, 1023), (927, 1023)),
    ),
    4511: (
        ((0, 0), (540, 0), (402, 1023), (0, 1023)),
        ((540, 0), (1022, 0), (1022, 1023), (402, 1023)),
        ((1022, 0), (1535, 0), (1535, 1023), (1022, 1023)),
    ),
}


def separate(sheet, item):
    if sheet.mode != 'RGBA' or sheet.size != (1536, 1024):
        raise ValueError(f'{item}: the verified three-view master must be transparent')
    alpha = sheet.getchannel('A')
    strength = 14 if item == 4511 else 22
    normalized = alpha.point(lambda v: min(255, (v - strength) * 255 // (242 - strength)) if v >= strength else 0)
    views, windows = [], []
    for region in REGIONS[item]:
        allowed = Image.new('L', sheet.size)
        ImageDraw.Draw(allowed).polygon(region, fill=255)
        masked = ImageChops.multiply(allowed, normalized)
        guard = masked.point(lambda value: 255 if value >= 95 else 0).filter(ImageFilter.MaxFilter(9))
        clean = ImageChops.multiply(masked, guard)
        window = clean.getbbox()
        if window is None or clean.getextrema() != (0, 255):
            raise ValueError(f'{item}: an independently painted direction is empty or incomplete')
        piece = sheet.crop(window)
        piece.putalpha(clean.crop(window))
        piece.thumbnail((252, 252), Image.Resampling.LANCZOS)
        views.append(piece)
        windows.append(list(window))
    east, north, south = views
    return [east, north, ImageOps.mirror(east), south], windows


def face_cap(image, source, limits):
    alpha = image.getchannel('A')
    for _, threshold, face, _ in limits:
        allowed = MASK(source, threshold)
        exposed = ImageChops.multiply(face, ImageChops.invert(allowed))
        cap = exposed.point(lambda value: threshold - 12 if value else 255)
        alpha = ImageChops.darker(alpha, cap)
    image.putalpha(alpha)
    return image


def violet_halo(sprite, phase, reach, opacity):
    alpha = sprite.getchannel('A')
    material = alpha.filter(ImageFilter.MaxFilter(reach))
    color = (163 + (phase % 3) * 5, 106, 237)
    halo = Image.new('RGBA', sprite.size, color)
    halo.putalpha(material.filter(ImageFilter.GaussianBlur(.45)).point(lambda value: round(value * opacity)))
    halo.alpha_composite(sprite)
    return halo


def endpoints(image, threshold, upper=.10, lower=.94):
    alpha = MASK(image, threshold)
    _, top, _, bottom = alpha.getbbox()
    span = bottom - top - 1

    def at(fraction):
        y = top + round(span * fraction)
        sample = [x for sy in range(max(0, y - 1), min(image.height, y + 2))
                  for x in range(image.width) if alpha.getpixel((x, sy))]
        return median(sample), y

    return at(upper), at(lower)


def map_axis(sprite, size, source_axis, target_axis, breadth):
    (sx, sy), (ex, ey) = source_axis
    (tx, ty), (fx, fy) = target_axis
    source_length = hypot(ex - sx, ey - sy)
    target_length = hypot(fx - tx, fy - ty)
    u, v = (ex - sx) / source_length, (ey - sy) / source_length
    p, q = (fx - tx) / target_length, (fy - ty) / target_length
    along = source_length / target_length
    xx, xy = u*p*along + v*q/breadth, u*q*along - v*p/breadth
    yx, yy = v*p*along - u*q/breadth, v*q*along + u*p/breadth
    parameters = (xx, xy, sx - xx*tx - xy*ty, yx, yy, sy - yx*tx - yy*ty)
    return sprite.convert('RGBa').transform(size, Image.Transform.AFFINE, parameters,
                                           Image.Resampling.BICUBIC).convert('RGBA')


def line_coordinates(start, end, t, lateral=0):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = hypot(dx, dy)
    return round(start[0] + t*dx - lateral*dy/length), round(start[1] + t*dy + lateral*dx/length)


def drifting_glyph(size, axis, direction, phase, radius, alpha, position=.55):
    start, end = axis
    cx, cy = line_coordinates(start, end, position)
    layer = Image.new('RGBA', size)
    pen = ImageDraw.Draw(layer)
    ratio = .32 if direction in (0, 2) else .86
    time = (phase % 3) * pi / 12
    vertices = [(round(cx + ratio*radius*cos(time+i*pi/4)), round(cy + radius*sin(time+i*pi/4)))
                for i in range(8)]
    pen.line(vertices + vertices[:1], fill=(135, 199, 165, alpha), width=2, joint='curve')
    inner = [(round(cx + .72*(x - cx)), round(cy + .72*(y - cy))) for x, y in vertices]
    pen.line(inner + inner[:1], fill=(178, 223, 190, alpha), width=1, joint='curve')
    for index in (1, 3, 5, 7):
        x, y = vertices[index]
        pen.line((vertices[(index + 3) % 8], (x, y)), fill=(207, 237, 198, alpha), width=1)
    return layer


def travel_staff(cel, axis):
    (sx, sy), (ex, ey) = axis
    alpha = cel.getchannel('A')
    guard = Image.new('L', cel.size)
    mask = ImageDraw.Draw(guard)
    edge = round(cel.height * .32)
    mask.rectangle((0, 0, cel.width - 1, edge), fill=255)
    for y in range(edge + 1, cel.height):
        center = sx + (ex - sx) * (y - sy) / (ey - sy)
        width = max(cel.width * .070, cel.width * .29 - (y - edge) * .91)
        mask.line((round(center - width), y, round(center + width), y), fill=255)
    trimmed = cel.copy()
    trimmed.putalpha(ImageChops.multiply(alpha, guard.filter(ImageFilter.GaussianBlur(1.3))))
    return trimmed


def spirit_light(size, axis, phase, width, intensity):
    start, end = axis
    light = Image.new('L', size)
    pen = ImageDraw.Draw(light)
    phase_angle = (phase % 3) * pi / 4
    path = [line_coordinates(start, end, i / 14, width*.24*sin(i*pi/7 + phase_angle))
            for i in range(3, 15)]
    pen.line(path, fill=206, width=width, joint='curve')
    for sign in (-1, 1):
        ribbon = [line_coordinates(start, end, i / 14, sign*width*(.30 + .38*sin(i*pi/14)))
                  for i in range(4, 14)]
        pen.line(ribbon, fill=173, width=max(1, width//3), joint='curve')
    aura = Image.new('RGBA', size, (181, 130, 245, 0))
    aura.putalpha(light.filter(ImageFilter.GaussianBlur(1.25)).point(lambda a: round(a * intensity)))
    return aura


def anchored_fit(cel, source, row, item, direction, phase, target, limits):
    if item == 4511:
        authored_axis = endpoints(cel, 80, .08, .90)
        native_axis = endpoints(source, 216, .08, .93)
        visibility = sum(source.getchannel('A').histogram()[128:])
        fading = visibility < source.width * source.height * .15
        breadths = (.10, .17, .24, .34) if fading else (.20, .29, .40, .54)
    else:
        authored_axis = endpoints(cel, 112, .21, .94)
        native_axis = endpoints(source, 230, .22, .94)
        cel = travel_staff(cel, authored_axis)
        breadths = (.16, .24, .32, .43, .53)
    best = None
    shifts = ((0, 0, 0), (-2, 0, 0), (2, 0, 0), (0, -2, 0), (0, 2, 0),
              (0, 0, -2), (0, 0, 2), (-3, 2, 0), (3, -2, 0))
    if item == 4164:
        shifts += ((3, 0, 3), (5, 0, 4), (3, 0, 6), (6, 0, 7), (8, 0, 7), (-2, -1, 5))
    for top_dx, bottom_dx, dy in shifts:
        (tx, ty), (ex, ey) = native_axis
        axis = ((tx + top_dx, ty + dy), (ex + bottom_dx, ey + (dy if item == 4511 else 0)))
        for breadth in breadths:
            art = map_axis(cel, source.size, authored_axis, axis, breadth)
            if item == 4511:
                effects = ((7, .45, .55), (10, .53, .55), (13, .56, .55), (16, .57, .55), (20, .63, .55)) if fading else (
                    (12, .93, .55), (15, 1, .55), (19, 1, .55), (23, 1, .55), (27, 1, .55))
            else:
                effects = ((width, opacity, position) for width in (5, 9, 13, 17, 21, 25)
                           for opacity in (90, 154, 219) for position in (.52, .60))
            for width, intensity, position in effects:
                image = (spirit_light(source.size, axis, phase, width, intensity) if item == 4511
                         else drifting_glyph(source.size, axis, direction, phase, width, intensity, position))
                image.alpha_composite(art)
                image = face_cap(image, source, limits)
                score = FIT['evaluate'](image, target, limits, row['pixelMode'])
                if score is not None and (best is None or score > best[0]):
                    best = (score, image, {'mount': 'independent painted gear with an articulated effect',
                        'mountAxis': axis, 'foreshortening': breadth, 'effectWidth': width,
                        'effectOpacity': intensity, 'silhouetteScore': round(score, 4)})
    return best


def fit(cel, source, row, item, direction, phase, limits, cache):
    try:
        return BASE['fit'](cel, source, row, item, direction, phase, limits, cache)
    except ValueError:
        pass
    target = [MASK(source, level) for level in FIT['THRESHOLDS']]
    best = anchored_fit(cel, source, row, item, direction, phase, target, limits)
    if best is not None and best[0] >= .40:
        return best[1:]
    measure = BASE['PROFILES']['principal_angle']
    heading = round((measure(MASK(cel, 32)) - measure(target[0]) + 90) % 180 - 90)
    for degrees in dict.fromkeys((heading, heading - 10, heading + 10, 0, -20, 20, -35, 35, -50, 50)):
        for axis in ('column', 'row'):
            for strength in (.86, 1, 1.14, 1.29):
                shape = CONTOUR(cel, source, degrees, False, axis, True, strength)
                fx = ((3, .40), (5, .61), (7, .54), (9, .52), (11, .61)) if item == 4511 else ((1, 0),)
                for reach, opacity in fx:
                    result = violet_halo(shape, phase, reach, opacity) if opacity else shape.copy()
                    result = face_cap(result, source, limits)
                    score = FIT['evaluate'](result, target, limits, row['pixelMode'])
                    if score is not None and (best is None or score > best[0]):
                        best = (score, result, {'mount': 'painted material registered along the original mount',
                            'axis': axis, 'angle': degrees, 'crossSection': strength, 'haloWidth': reach,
                            'haloOpacity': opacity, 'silhouetteScore': round(score, 4)})
    if best is None or best[0] < .40:
        raise ValueError(f'Frame {row["index"]}: the registered painting needs a clearer profile ({best[0] if best else 0:.3f})')
    return best[1:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    options = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, FLEXIBLE=set(ITEMS), separate=separate, fit=fit, __doc__=__doc__)
    output = build(options.from_readback, options.check)
    if len(output[3]) != 2 * len(ITEMS):
        parser.exit(1, 'A painted ornament still needs placement review.\n')
    if options.fixture:
        BASE['WORLD']['exercise'](*output, options.check)


if __name__ == '__main__':
    main()
