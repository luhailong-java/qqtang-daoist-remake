"""Register the Medusa shield's jade relief and circling mist on the native back mount."""

import argparse
from functools import lru_cache
from math import cos, sin, tau
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
MOTION = PROPS['MOTION']
BACK, CODEC, FIT, WORLD = (MOTION[k] for k in ('BACK', 'CODEC', 'FIT', 'WORLD'))
MASK = BACK['alpha_mask']
TRIM = BACK['BACK']['trim']


@lru_cache
def edge_falloff(width, height):
    return Image.frombytes('L', (width, height), bytes(
        min(255, round(255 * min(x, y, width - 1 - x, height - 1 - y) / 5))
        for y in range(height) for x in range(width)))


def haze(picture, box, phase, eddy, spread):
    width, height = picture.size
    x1, y1, x2, y2 = box
    rx, ry = (x2 - x1) / 2, (y2 - y1) / 2
    cx, cy = x1 + rx, y1 + ry
    field = Image.new('L', picture.size)
    strokes = ImageDraw.Draw(field)
    for strand in range(3):
        drift = (phase / 6 + strand / 3) * tau
        points = []
        for step in range(13):
            t = step / 12
            angle = drift + t * 1.38
            swell = .91 + t * .13
            x = round(cx + (rx - 4) * cos(angle) * swell)
            y = round(cy + (ry - 3) * sin(angle) * swell)
            points.append((x, y))
        strokes.line(points, fill=161 + strand * 18, width=spread, joint='curve')
        x, y = points[2]
        strokes.ellipse((x - 3, y - 2, x + 4, y + 3), fill=150)
    fog_alpha = field.filter(ImageFilter.GaussianBlur(spread * .42)).point(lambda a: round(a * eddy))
    fog_alpha = ImageChops.multiply(fog_alpha, edge_falloff(width, height))
    fog = Image.new('RGBA', (width, height), (30, 187, 120, 0))
    fog.putalpha(fog_alpha)
    edge = picture.getchannel('A').filter(ImageFilter.GaussianBlur(2.35))
    rim = Image.new('RGBA', picture.size, (105, 230, 123, 0))
    rim.putalpha(edge.point(lambda a: round(a * .62)))
    fog.alpha_composite(rim)
    fog.alpha_composite(picture)
    return fog


def face_clearance(candidate, target_masks, limits):
    alpha = candidate.getchannel('A')
    for level, reference in zip(FIT['THRESHOLDS'], target_masks):
        protected = Image.new('L', candidate.size)
        for _, threshold, face, _ in limits:
            if threshold == level:
                protected = ImageChops.lighter(protected, face)
        surface = ImageChops.subtract(protected, reference)
        transition = surface.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3.4))
        soft = ImageChops.lighter(surface, transition)
        alpha = ImageChops.darker(alpha, soft.point(
            lambda pixel: 255 - round((260 - level) * pixel / 255)))
    copy = candidate.copy()
    copy.putalpha(alpha)
    return copy


def choose_pose(art, source, row, item, direction, phase, limits, cache):
    normalized = ImageOps.mirror(source) if direction in (1, 2) else source
    attachment = MASK(normalized, 232).getbbox()
    region = MASK(normalized, 32).getbbox()
    if not attachment or not region:
        raise ValueError(f'Native shield has no visible plate at {row["index"]}')
    left, top, right, bottom = attachment
    targets = [MASK(source, threshold) for threshold in FIT['THRESHOLDS']]
    candidates = []
    for turn in (0, 13, -13, 24):
        key = ('turn', turn)
        if key not in cache:
            cache[key] = TRIM(art.rotate(turn, expand=True, resample=Image.Resampling.BICUBIC))
        panel = cache[key]
        for delta_x, delta_y in ((0, 0), (0, 2), (-2, 0), (2, 0), (0, -2), (0, 4)):
            for scale in (.90, 1, 1.10):
                plate_w = max(1, round((right - left) * scale))
                plate_h = max(1, round((bottom - top) * scale))
                x = left + (right - left - plate_w) // 2 + delta_x
                y = top + (bottom - top - plate_h) // 2 + delta_y
                plate = panel.convert('RGBa').resize((plate_w, plate_h), Image.Resampling.LANCZOS).convert('RGBA')
                layer = Image.new('RGBA', source.size)
                layer.alpha_composite(plate, (x, y))
                for eddy, breadth in ((1, 12), (1, 18), (1, 22), (.84, 25)):
                    candidate = haze(layer, region, phase, eddy, breadth)
                    if direction in (1, 2):
                        candidate = ImageOps.mirror(candidate)
                    score = FIT['evaluate'](candidate, targets, limits, 3)
                    if score is None:
                        candidate = face_clearance(candidate, targets, limits)
                        score = FIT['evaluate'](candidate, targets, limits, 3)
                    if score is not None:
                        candidates.append((score, candidate, {'projection': 'carved serpent shield and circling jade mist',
                                           'plateOffset': [x, y], 'plateSize': [plate_w, plate_h], 'angle': turn,
                                           'mistWidth': breadth, 'mistOpacity': eddy, 'phase': phase}))
    if not candidates:
        raise ValueError(f'Frame {row["index"]} exceeds original face occlusion')
    score, picture, facts = max(candidates, key=lambda option: option[0])
    if score < .48:
        raise ValueError(f'Frame {row["index"]} shield overlap {score:.3f} is under .48')
    return picture, facts


def render(raw, item, art, actors, depth):
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if metadata['version'] != 65536 or any(row['pixelMode'] != 3 for row in metadata['frames']):
        raise ValueError('Native Medusa shield RGB565 envelope changed')
    draw = MOTION['render']
    draw.__globals__['choose_pose'] = choose_pose
    result = draw(raw, item, art, actors, depth)
    if min(frame['alphaOverlap'] for frame in result[3]) < .48:
        raise ValueError('Decoded Medusa shield silhouette is below the overlap gate')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = MOTION['build']
    build.__globals__.update(HERE=HERE, render=render, __doc__=__doc__,
                             select=lambda base, db, icons: PROPS['select'](base, db, icons, (2286,)))
    result = build(args.from_readback, args.check)
    if len(result[3]) != 2:
        raise SystemExit('Medusa shield is pending review')
    if args.fixture:
        WORLD['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
