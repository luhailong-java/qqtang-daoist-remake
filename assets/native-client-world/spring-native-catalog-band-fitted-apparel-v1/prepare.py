"""Fit existing original robes and armors at their shoulder, waist and hem."""

import argparse
from bisect import bisect_right
from pathlib import Path
import runpy
from statistics import median

from PIL import Image


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-jerseys-motion-v1/prepare.py'))
GARMENT = BASE['GARMENT']
BANDS = (.16, .34, .55, .74, .90)


def alpha_profile(picture):
    alpha = picture.getchannel('A').point(lambda value: 255 if value >= 64 else 0)
    bounds = alpha.getbbox()
    if not bounds:
        raise ValueError('Empty garment view')
    field = alpha.crop(bounds)
    profile = []
    for band in BANDS:
        y = round((field.height - 1) * band)
        left, right = [], []
        radius = max(1, round(field.height * .055))
        for row in range(max(0, y - radius), min(field.height, y + radius + 1)):
            filled = field.crop((0, row, field.width, row + 1)).getbbox()
            if filled:
                left.append(filled[0] / field.width)
                right.append(filled[2] / field.width)
        profile.append((median(left), median(right)) if left else (0.0, 1.0))
    return bounds, profile


def between(values, position):
    upper = bisect_right(BANDS, position)
    if upper == 0:
        return values[0]
    if upper == len(BANDS):
        return values[-1]
    weight = (position - BANDS[upper - 1]) / (BANDS[upper] - BANDS[upper - 1])
    return values[upper - 1] * (1 - weight) + values[upper] * weight


def project(picture, original, lean, squash, item_id):
    image = GARMENT['registered'](picture, original, lean, squash, item_id)
    bounds, target = alpha_profile(original)
    out_bounds, present = alpha_profile(image)
    left, top, right, bottom = bounds
    width, height = right - left, bottom - top
    body = image.crop(out_bounds).convert('RGBa').resize((width * 3, height * 3), Image.Resampling.LANCZOS)
    width_curve, shift_curve = [], []
    for (old_l, old_r), (new_l, new_r) in zip(target, present, strict=True):
        match = (old_r - old_l) / max(.17, new_r - new_l)
        width_curve.append(min(1.38, max(.64, match)))
        shift_curve.append(max(-.18, min(.18, (old_l + old_r - new_l - new_r) / 2)))
    posed = Image.new('RGBa', body.size)
    for y in range(body.height):
        weight = y / max(1, body.height - 1)
        row_width = max(1, round(body.width * between(width_curve, weight)))
        offset = round((body.width - row_width) / 2 + body.width * between(shift_curve, weight))
        line = body.crop((0, y, body.width, y + 1)).resize((row_width, 1), Image.Resampling.BICUBIC)
        posed.paste(line, (offset, y))
    result = Image.new('RGBA', original.size)
    result.alpha_composite(posed.resize((width, height), Image.Resampling.LANCZOS).convert('RGBA'), (left, top))
    if not result.getchannel('A').getbbox():
        raise ValueError(f'{item_id}: garment projection erased the pose')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    GARMENT['slot_art'].__globals__['registered'] = project
    output = BASE['build'](args.check, True, True, args.from_readback, regions=True, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
