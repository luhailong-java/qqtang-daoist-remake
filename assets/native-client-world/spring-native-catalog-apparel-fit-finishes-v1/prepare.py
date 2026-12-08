"""Finish small silhouette offsets in original festive garment cels."""

import argparse
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
REFIT = runpy.run_path(str(HERE.parent / 'spring-native-catalog-band-fitted-apparel-v1/prepare.py'))
BASE, GARMENT = REFIT['BASE'], REFIT['GARMENT']
MOTION = BASE['MOTION']
OFFSETS = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, 1), (1, 1), (-1, -1), (1, -1),
           (-2, 0), (2, 0), (0, 2), (0, -2))
SCALES = ((1, 1), (.94, 1), (1, .94), (.91, .98), (.97, 1.05), (1.05, .97), (.96, .96))


def align(artwork, original, lean, squash, item_id):
    projected = REFIT['project'](artwork, original, lean, squash, item_id)
    reference = [MOTION['alpha_mask'](original, threshold) for threshold in (32, 128)]
    best_score = MOTION['silhouette_score'](reference, projected)
    if best_score >= .60:
        return projected
    image_box = projected.getchannel('A').getbbox()
    if not image_box:
        raise ValueError(f'{item_id}: no usable garment projection')
    x0, y0, x1, y1 = image_box
    colors = projected.crop(image_box).convert('RGBa')
    best = projected
    for sx, sy in SCALES:
        width, height = max(1, round(colors.width * sx)), max(1, round(colors.height * sy))
        picture = colors.resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
        for dx, dy in OFFSETS:
            x, y = (x0 + x1 - width) // 2 + dx, y1 - height + dy
            if min(x, y) < 0 or x + width > original.width or y + height > original.height:
                continue
            tile = Image.new('RGBA', original.size)
            tile.alpha_composite(picture, (x, y))
            score = MOTION['silhouette_score'](reference, tile)
            if score > best_score:
                best, best_score = tile, score
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    GARMENT['slot_art'].__globals__['registered'] = align
    output = BASE['build'](args.check, True, True, args.from_readback, regions=True, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
