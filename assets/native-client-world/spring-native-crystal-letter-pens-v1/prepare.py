"""Mount the azure and rose crystal letter pens with their native drifting star phases."""

import argparse
from math import cos, hypot, sin, tau
from pathlib import Path
import runpy

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
MOTION = PROPS['MOTION']
BACK, CODEC, FIT, WORLD = (MOTION[k] for k in ('BACK', 'CODEC', 'FIT', 'WORLD'))
SWORD = runpy.run_path(str(HERE.parent / 'spring-native-special-back-mounts-v1/prepare.py'))
ITEMS = (4509, 4510)


def star_locator(guide):
    hard = np.asarray(guide.getchannel('A')) >= 128
    # Nine-pixel reference window locates each star, including overlapping phases.
    # Only the window centers are used when painting the replacement light.
    guide_rows = (
        '....#....', '...##....', '...#.#...', '###..####', '.#.....#.',
        '..#...#..', '..#.#.#..', '.###.##..', '.#....#..',
    )
    pattern = np.array([[c == '#' for c in line] for line in guide_rows])
    windows = np.lib.stride_tricks.sliding_window_view(hard, pattern.shape)
    best = []
    for cadence, view in enumerate((pattern, pattern[:, ::-1], pattern[::-1], pattern[::-1, ::-1])):
        inside = windows[..., view].sum(axis=-1) / view.sum()
        outside = windows[..., ~view].sum(axis=-1) / (~view).sum()
        for y, x in np.argwhere((inside >= .67) & (outside <= .30)):
            best.append((inside[y, x] - outside[y, x], int(x + 4), int(y + 4), cadence >= 2))
    centers = []
    for quality, x, y, inverted in sorted(best, reverse=True):
        if all(hypot(x - u, y - v) > 3.6 for u, v, _, _ in centers):
            centers.append((x, y, quality, inverted))
    return centers


def crystal(art, item, size, cap, nib, breadth):
    origin, endpoint = ((194, 21), (9, 179)) if item == 4509 else ((192, 21), (10, 192))
    sx, sy = endpoint[0] - origin[0], endpoint[1] - origin[1]
    tx, ty = nib[0] - cap[0], nib[1] - cap[1]
    source_length, target_length = hypot(sx, sy), hypot(tx, ty)
    sx, sy = sx / source_length, sy / source_length
    tx, ty = tx / target_length, ty / target_length
    along, cross = source_length / target_length, 1 / breadth
    xx, xy = sx * tx * along + sy * ty * cross, sx * ty * along - sy * tx * cross
    yx, yy = sy * tx * along - sx * ty * cross, sy * ty * along + sx * tx * cross
    matrix = (xx, xy, origin[0] - xx * cap[0] - xy * cap[1],
              yx, yy, origin[1] - yx * cap[0] - yy * cap[1])
    return art.convert('RGBa').transform(size, Image.Transform.AFFINE, matrix,
                                         Image.Resampling.BICUBIC).convert('RGBA')


def pen_piece(art, item):
    # A diagonal silhouette isolates the pen from the detached inventory-card decoration.
    return SWORD['extract'](art, lambda x, y: (x + .95 * y > (169 if item == 4509 else 150)
                                              and (y < .63 * art.height or x < .52 * art.width)
                                              and (x < .86 * art.width or y < .225 * art.height)))


def drifting_stars(guide, centers, item, phase, extent, stroke_width):
    factor = 3
    canvas = Image.new('RGBA', (guide.width * factor, guide.height * factor))
    draw = ImageDraw.Draw(canvas)
    hue = (81, 201, 244) if item == 4509 else (251, 98, 177)
    for index, (x, y, quality, inverted) in enumerate(centers):
        radius = extent + ((phase + index) % 3 - 1) * .28
        reach = round(radius * factor)
        x, y = x * factor, y * factor
        corners = []
        for edge in range(10):
            angle = tau * (edge / 10 + (.25 if inverted else -.25))
            long = reach if edge % 2 == 0 else .49 * reach
            corners.append((x + round(cos(angle) * long), y + round(sin(angle) * long)))
        draw.polygon(corners, fill=(*hue, round(34 + quality * 72)),
                     outline=(*hue, round(191 + quality * 58)), width=stroke_width)
        draw.point((x, y), fill=(242, 250, 255, 135))
    return canvas.convert('RGBa').resize(guide.size, Image.Resampling.LANCZOS).convert('RGBA')


def registered_barrel(art, guide, cap, nib, tilt):
    upright = art.rotate(tilt, expand=True, resample=Image.Resampling.BICUBIC)
    top = max(0, cap[1] - 7)
    span = nib[1] - top

    def core(mask, y):
        t = (y - cap[1]) / (nib[1] - cap[1])
        axis = cap[0] + (nib[0] - cap[0]) * t
        segments = []
        for x in SWORD['columns'](mask, y, axis - 10, axis + 10):
            if not segments or segments[-1][-1] != x - 1:
                segments.append([])
            segments[-1].append(x)
        def nearness(segment):
            middle = (segment[0] + segment[-1]) / 2
            return len(segment) - abs(middle - axis) * .75
        return max(segments, key=nearness, default=[]) if span > 0 else []

    return SWORD['scan_mount'](upright, guide, core, top, nib[1] + 1)


def cover_with_face_edge(candidate, targets, limits):
    alpha = candidate.getchannel('A')
    for level, reference in zip(FIT['THRESHOLDS'], targets):
        protected = Image.new('L', candidate.size)
        for _, threshold, face, _ in limits:
            if threshold == level:
                protected = ImageChops.lighter(protected, face)
        surface = ImageChops.subtract(protected, reference)
        alpha = ImageChops.darker(alpha, ImageOps.invert(surface).point(
            lambda pixel: 255 if pixel else level - 1))
    candidate.putalpha(alpha)
    return candidate


def choose_pose(art, source, row, item, direction, phase, limits, cache):
    targets = [BACK['alpha_mask'](source, n) for n in FIT['THRESHOLDS']]
    alpha = np.asarray(source.getchannel('A'))
    y = int(np.flatnonzero(np.any(alpha >= 128, axis=1))[-1])
    nib_x = float(np.median(np.flatnonzero(alpha[y] >= 128)))
    mirror = nib_x >= source.width / 2
    guide = ImageOps.mirror(source) if mirror else source
    side = source.width == 42
    cap = (29, source.height - 30) if side else (45, source.height - 28)
    nib = (round(source.width - 1 - nib_x if mirror else nib_x), y)
    artwork = pen_piece(art, item)
    candidates = []
    fitted = {}
    centers = star_locator(guide)
    if not centers:
        raise ValueError(f'Frame {row["index"]} has an unregistered star phase')
    for radius, stroke_width in ((3.5, 5), (4.0, 5), (4.6, 5), (5.2, 5), (4.8, 7), (5.4, 7)):
        lights = drifting_stars(guide, centers, item, phase, radius, stroke_width)
        for cap_x in (0, -2, 2, 4):
            for cap_y in (0, -2, -4, 2):
                start = (cap[0] + cap_x, cap[1] + cap_y)
                for tip_x in (0, 2, -2):
                    finish = (nib[0] + tip_x, nib[1])
                    for width in (.21, .27, .33, .39, 42, 48, 54):
                        key = (item, source.size, start, finish, width)
                        if width >= 1:
                            if key not in fitted:
                                fitted[key] = registered_barrel(artwork, guide, start, finish, width)
                            sprite = fitted[key]
                        elif key not in cache:
                            cache[key] = crystal(artwork, item, source.size, start, finish, width)
                            sprite = cache[key]
                        else:
                            sprite = cache[key]
                        result = lights.copy()
                        result.alpha_composite(sprite)
                        if mirror:
                            result = ImageOps.mirror(result)
                        score = FIT['evaluate'](result, targets, limits, 8)
                        if score is None:
                            result = cover_with_face_edge(result, targets, limits)
                            score = FIT['evaluate'](result, targets, limits, 8)
                        if score is not None:
                            candidates.append((score, result,
                                               {'projection': 'crystal barrel and separate drifting star sparks',
                                                'cap': list(start), 'nib': list(finish), 'breadth': width,
                                                'starRadius': radius, 'starStroke': stroke_width,
                                                'starCount': len(centers), 'mirrored': mirror, 'phase': phase}))
    if not candidates or max(q for q, *_ in candidates) < .48:
        raise ValueError(f'frame {row["index"]} fell below the pen overlap gate: '
                         f'{max((q for q, *_ in candidates), default=0):.3f}')
    _, result, report = max(candidates, key=lambda trial: trial[0])
    return result, report


def render(raw, item, art, actors, depth):
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if metadata['version'] != 65537 or any(row['pixelMode'] != 8 for row in metadata['frames']):
        raise ValueError('Native crystal pen BGRA envelope changed')
    draw = MOTION['render']
    draw.__globals__['choose_pose'] = choose_pose
    result = draw(raw, item, art, actors, depth)
    if min(frame['alphaOverlap'] for frame in result[3]) < .48:
        raise ValueError('Decoded crystal pen silhouette is below the overlap gate')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = MOTION['build']
    build.__globals__.update(HERE=HERE, render=render, __doc__=__doc__,
                             select=lambda base, db, icons: PROPS['select'](base, db, icons, ITEMS))
    result = build(args.from_readback, args.check)
    if len(result[3]) != 2 * len(ITEMS):
        raise SystemExit('One or more original letter pens remain pending review')
    if args.fixture:
        WORLD['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
