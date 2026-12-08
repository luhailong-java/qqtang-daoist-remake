"""Fit three original dragon views to the registered ear62 rider windows."""

import argparse
from itertools import product
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-next-v1/prepare.py'))


def source_art(item, icons, inventory):
    icon, evidence = BASE['own_art'](item, icons, inventory)
    evidence['originalThreeViews'] = BASE['IO']['record'](HERE / 'original-three-views.png')
    evidence['generation'] = BASE['IO']['record'](HERE / 'generation.json')
    return icon, evidence


def dragon_views(_item, _icon):
    with Image.open(HERE / 'original-three-views.png') as original:
        if original.mode != 'RGBA' or original.width % 3:
            raise ValueError('Expected three equally spaced transparent dragon views')
        width = original.width // 3
        right, rear, front = [original.crop((n * width, 0, (n + 1) * width, original.height))
                              for n in range(3)]
    return right, lift_wingtips(rear), ImageOps.mirror(right), front


def lift_wingtips(rear):
    wing = rear.crop(BASE['alpha_box'](rear.getchannel('A'), 32)[1]).convert('RGBa')
    width, height = wing.size
    padding = round(height * .62)
    full_height = height + padding
    columns = range(0, width, 8)
    mesh = []
    for left in columns:
        right = min(left + 8, width)
        left_shift = padding * (abs(2 * left / width - 1) ** 1.15 - 1)
        right_shift = padding * (abs(2 * right / width - 1) ** 1.15 - 1)
        mesh.append(((left, 0, right, full_height),
                     (left, left_shift, left, full_height + left_shift,
                      right, full_height + right_shift, right, right_shift)))
    return wing.transform((width, full_height), Image.Transform.MESH, mesh,
                          Image.Resampling.BICUBIC).convert('RGBA')


def fit_dragon(picture, stock, phase, checks, mode, _item):
    if mode != 8:
        raise ValueError('Expected native BGRA dragon pixels')
    source_alpha = stock.getchannel('A')
    bounds_at = BASE['alpha_box']
    _, bounds, area = bounds_at(source_alpha, 32)
    left, top, right, bottom = bounds
    limit = Image.new('L', stock.size, 255)
    for level, face, _, _, _ in checks:
        source_mask = bounds_at(source_alpha, level)[0]
        exposed = ImageChops.multiply(face, ImageChops.invert(source_mask))
        limit = ImageChops.darker(limit, exposed.point(lambda pixel: level - 12 if pixel else 255))

    angle = BASE['PHASE_ANGLE'][phase]
    pose = picture.convert('RGBa').rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    pose = pose.crop(bounds_at(pose.getchannel('a'), 32)[1]).convert('RGBA')
    overlap = BASE['WARDROBE']['overlap']
    for width_scale, height_scale, shift in product((1, .95, .90), (1, .95, .90, .85), (0, -2, 2, -4, 4)):
        width, height = right - left, bottom - top
        new_width, new_height = round(width * width_scale), round(height * height_scale)
        fitted = BASE['resize'](pose, (new_width, new_height))
        frame = Image.new('RGBA', stock.size)
        frame.alpha_composite(fitted, (left + (width - new_width) // 2, top + (height - new_height) // 2 + shift))
        frame.putalpha(ImageChops.darker(frame.getchannel('A'), limit))
        masks = {level: bounds_at(frame.getchannel('A'), level) for level in (32, 128)}
        _, box, visible = masks[32]
        if not box or not .50 <= visible / area <= 1.42 or max(abs(a - b) for a, b in zip(box, bounds)) > 5:
            continue
        if all(overlap(masks[level][0], face) <= face_maximum
               and (contact < 8 or overlap(masks[level][0], torso) >= max(2, round(contact * .29)))
               for level, face, torso, face_maximum, contact in checks):
            return frame, {'sourceOpacityWindow': bounds, 'opacityWindow': box, 'phaseRotation': angle}
    raise ValueError('The dragon does not fit without covering the rider')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS={4564: 62}, own_art=source_art,
                            distinct_views=dragon_views, local_fit=fit_dragon, __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if len(result[3]) != 2:
        parser.exit(1, 'The native dragon mount did not pass both rider banks.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)
