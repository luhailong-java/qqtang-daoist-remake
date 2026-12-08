"""Paint and register the cliff axe's jade cutting head and moving green current."""

import argparse
from math import cos, sin, tau
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
MOTION = PROPS['MOTION']
BACK, CODEC, FIT, WORLD = (MOTION[k] for k in ('BACK', 'CODEC', 'FIT', 'WORLD'))
MOUNTS = runpy.run_path(str(HERE.parent / 'spring-native-medusa-jade-shield-v1/prepare.py'))
SWORD = runpy.run_path(str(HERE.parent / 'spring-native-dragon-jade-sword-v1/prepare.py'))
screen = SWORD['screen_blade']
screen.__globals__.update(GUARD=(89, 72), TIP=(191, 184))


def current(axle, head, end, phase, reach, intensity):
    x, y = head
    swirl = Image.new('L', axle.size)
    brush = ImageDraw.Draw(swirl)
    brush.arc((x - reach - 5, y - reach, x + reach + 4, y + reach),
              5 + phase * 14, 315 + phase * 14, fill=255, width=max(2, reach // 4))
    trim = Image.new('RGBA', axle.size, (178, 239, 98, 0))
    trim.putalpha(ImageChops.multiply(swirl.filter(ImageFilter.GaussianBlur(reach * .29)),
                                    MOUNTS['edge_falloff'](*axle.size)).point(
        lambda value: round(value * intensity)))
    breeze = Image.new('L', axle.size)
    draw = ImageDraw.Draw(breeze)
    origin = (x, y + reach * .58)
    steps = []
    for j in range(18):
        t = j / 17
        steps.append((round(origin[0] + (end[0] - origin[0]) * t + sin(t * tau + phase) * reach * .36),
                      round(origin[1] + (end[1] - origin[1]) * t + cos(t * tau + phase) * reach * .24)))
    draw.line(steps, fill=230, width=max(2, reach // 3), joint='curve')
    wave = Image.new('RGBA', axle.size, (35, 201, 202, 0))
    wave.putalpha(ImageChops.multiply(breeze.filter(ImageFilter.GaussianBlur(reach * .31)),
                                    MOUNTS['edge_falloff'](*axle.size)).point(
        lambda value: round(value * intensity)))
    trim.alpha_composite(wave)
    trim.alpha_composite(axle)
    return trim


def choose_pose(art, source, row, item, direction, phase, limits, cache):
    side = direction % 2 == 0
    mirror = direction in (1, 2)
    offset_x, offset_y = row['frameOffset']
    width = source.width
    if direction == 1:
        grip_x, end_x = width - 1 - (72 - offset_x), width - 1 - (28 - offset_x)
    else:
        grip_x, end_x = (26 - offset_x, 48 - offset_x) if side else (27 - offset_x, 76 - offset_x)
    shaft_end = (end_x, 80 - offset_y)
    targets = [BACK['alpha_mask'](source, threshold) for threshold in FIT['THRESHOLDS']]
    best = None
    for nudge in (0, -2, 2, -4, 4, 6, 8):
        for lift in (0, -3, 3):
            head = (grip_x + nudge, 43 - offset_y + lift)
            for scale in ((.17, .21, .25, .29, .35) if side else (.29, .36, .43, .51)):
                key = (source.size, head, shaft_end, scale)
                if key not in cache:
                    sprite = screen(art, source.size, head, shaft_end, scale)
                    sprite.putalpha(ImageChops.multiply(sprite.getchannel('A'),
                                                       MOUNTS['edge_falloff'](*source.size)))
                    cache[key] = sprite
                for reach in ((14, 17, 20) if side else (19, 24, 27)):
                    for intensity in (.82, 1):
                        picture = current(cache[key], head, shaft_end, phase, reach, intensity)
                        if mirror:
                            picture = ImageOps.mirror(picture)
                        score = FIT['evaluate'](picture, targets, limits, 3)
                        if score is None:
                            picture = MOUNTS['face_clearance'](picture, targets, limits)
                            score = FIT['evaluate'](picture, targets, limits, 3)
                        if score is not None and (best is None or score > best[0]):
                            best = (score, picture, {'projection': 'double jade crescent, tapered haft and flowing light',
                                                    'head': list(head), 'end': list(shaft_end),
                                                    'widthScale': scale, 'vortexReach': reach,
                                                    'vortexBrightness': intensity, 'phase': phase})
    if best is None or best[0] < .48:
        raise ValueError(f'Axe frame {row["index"]}: overlap {best[0] if best else None} below gate')
    return best[1:]


def render(raw, item, art, actors, depth):
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if metadata['version'] != 65536 or any(row['pixelMode'] != 3 for row in metadata['frames']):
        raise ValueError('Native cliff axe RGB565 envelope changed')
    draw = MOTION['render']
    draw.__globals__['choose_pose'] = choose_pose
    result = draw(raw, item, art, actors, depth)
    if min(frame['alphaOverlap'] for frame in result[3]) < .48:
        raise ValueError('Decoded axe artwork is below the overlap gate')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = MOTION['build']
    build.__globals__.update(HERE=HERE, render=render, __doc__=__doc__,
                             select=lambda base, db, icons: PROPS['select'](base, db, icons, (2647,)))
    result = build(args.from_readback, args.check)
    if len(result[3]) != 2:
        raise SystemExit('Cliff axe is pending review')
    if args.fixture:
        WORLD['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
