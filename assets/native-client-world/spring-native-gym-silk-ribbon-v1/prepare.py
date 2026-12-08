"""Render rose satin and gold embroidery on the six native ribbon swings."""

import argparse
from math import sin, tau
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
MOTION = PROPS['MOTION']
BACK, CODEC, FIT, WORLD = (MOTION[k] for k in ('BACK', 'CODEC', 'FIT', 'WORLD'))
MOUNTS = runpy.run_path(str(HERE.parent / 'spring-native-medusa-jade-shield-v1/prepare.py'))


def row_cross_sections(mask, y):
    sections = []
    for x in range(mask.width):
        if mask.getpixel((x, y)) == 0:
            continue
        if sections and x == sections[-1][1] + 1:
            sections[-1][1] = x
        else:
            sections.append([x, x])
    return sections


def silk_palette(master):
    """Extract the rose, magenta and warm-gold material colors from the approved card."""
    rose, gold = [], []
    channels = memoryview(master.tobytes())
    for r, g, b, a in zip(channels[0::4], channels[1::4], channels[2::4], channels[3::4]):
        if a < 165 or r < 145 or g > r - 12:
            continue
        if b > g + 17 and r > b + 14:
            rose.append((r, g, b))
        elif r > g > b + 25 and g > 135:
            gold.append((r, g, b))
    def average(values, fallback):
        return tuple(round(sum(channel) / len(values)) for channel in zip(*values)) if values else fallback
    return average(rose, (225, 112, 152)), average(gold, (248, 206, 126))


def tint(first, second, amount):
    return tuple(round(a + (b - a) * amount) for a, b in zip(first, second))


def render_satin(source, phase, width_scale, palette):
    factor = 4
    mask = BACK['alpha_mask'](source, 128)
    image = Image.new('RGBA', (source.width * factor, source.height * factor))
    brush = ImageDraw.Draw(image)
    rose, gold = palette
    shadow = tint(rose, (119, 38, 81), .52)
    silver = tint(gold, (255, 242, 224), .67)
    for y in range(source.height):
        for left, right in row_cross_sections(mask, y):
            middle = (left + right + 1) / 2
            broad = right - left + 1
            fold = .5 + .5 * sin((y / 28 + middle / 46 + phase / 12) * tau)
            thickness = max(1.0, broad * width_scale + (fold - .5) * .42)
            center = middle + .13 * sin((y / 11 + phase / 6) * tau)
            seam = round((center - thickness / 2) * factor)
            edge = round((center + thickness / 2) * factor) - 1
            start, end = y * factor, (y + 1) * factor - 1
            backing = tint(shadow, rose, .36 + .50 * fold)
            brush.rectangle((seam, start, max(seam, edge), end), fill=(*backing, 245))
            if thickness > 1.20:
                piping = tint(rose, gold, .48 + .42 * fold)
                brush.line((seam, start, seam, end), fill=(*piping, 232), width=1)
                brush.line((edge, start, edge, end), fill=(*piping, 231), width=1)
            if thickness > 2.40:
                rank = max(seam + 1, min(edge - 1, round(seam + (edge - seam) * (.35 + .28 * fold))))
                detail = tint(rose, silver, .30 + .36 * fold)
                brush.line((rank, start, rank, end), fill=(*detail, 237), width=2 if thickness > 4 else 1)
    return image.convert('RGBa').resize(source.size, Image.Resampling.LANCZOS).convert('RGBA')


def choose_pose(art, source, row, item, direction, phase, limits, cache):
    masks = [BACK['alpha_mask'](source, threshold) for threshold in FIT['THRESHOLDS']]
    if 'silk' not in cache:
        cache['silk'] = silk_palette(art)
    candidates = []
    for width_scale in (.90, 1.0, 1.10, 1.18):
        picture = render_satin(source, phase, width_scale, cache['silk'])
        score = FIT['evaluate'](picture, masks, limits, 3)
        if score is None:
            picture = MOUNTS['face_clearance'](picture, masks, limits)
            score = FIT['evaluate'](picture, masks, limits, 3)
        if score is not None:
            candidates.append((score, picture, width_scale))
    if not candidates:
        raise ValueError(f'Ribbon frame {row["index"]} exceeds the original face coverage')
    score, picture, width = max(candidates, key=lambda result: result[0])
    if score < .48:
        raise ValueError(f'Ribbon frame {row["index"]}: silhouette overlap {score:.3f}')
    return picture, {'projection': 'rose satin folds with gold piping and moving highlight',
                     'ribbonWidthScale': width, 'phase': phase}


def render(raw, item, art, actors, depth):
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if metadata['version'] != 65536 or any(row['pixelMode'] != 3 for row in metadata['frames']):
        raise ValueError('Native silk ribbon RGB565 envelope changed')
    draw = MOTION['render']
    draw.__globals__['choose_pose'] = choose_pose
    result = draw(raw, item, art, actors, depth)
    if min(frame['alphaOverlap'] for frame in result[3]) < .48:
        raise ValueError('Decoded ribbon silhouette is below the overlap gate')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = MOTION['build']
    build.__globals__.update(HERE=HERE, render=render, __doc__=__doc__,
                             select=lambda base, db, icons: PROPS['select'](base, db, icons, (3030,)))
    result = build(args.from_readback, args.check)
    if len(result[3]) != 2:
        raise SystemExit('Silk ribbon is pending review')
    if args.fixture:
        WORLD['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
