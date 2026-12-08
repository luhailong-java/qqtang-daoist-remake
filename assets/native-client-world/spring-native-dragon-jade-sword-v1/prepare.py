"""Paint the Dragon's Voice sword's jade rim, steel blade and six ember phases."""

import argparse
from math import hypot, sin, tau
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
MOTION = PROPS['MOTION']
BACK, CODEC, FIT, WORLD = (MOTION[key] for key in ('BACK', 'CODEC', 'FIT', 'WORLD'))
GUARD, TIP = (103, 97), (201, 217)


def screen_blade(art, size, guard, tip, breadth):
    """Register the two blade landmarks and foreshorten across the blade axis."""
    sx, sy = TIP[0] - GUARD[0], TIP[1] - GUARD[1]
    tx, ty = tip[0] - guard[0], tip[1] - guard[1]
    source_length, target_length = hypot(sx, sy), hypot(tx, ty)
    sx, sy = sx / source_length, sy / source_length
    tx, ty = tx / target_length, ty / target_length
    along, cross = source_length / target_length, 1 / breadth
    xx, xy = sx * tx * along + sy * ty * cross, sx * ty * along - sy * tx * cross
    yx, yy = sy * tx * along - sx * ty * cross, sy * ty * along + sx * tx * cross
    transform = (xx, xy, GUARD[0] - xx * guard[0] - xy * guard[1],
                 yx, yy, GUARD[1] - yx * guard[0] - yy * guard[1])
    return art.convert('RGBa').transform(size, Image.Transform.AFFINE, transform,
                                        Image.Resampling.BICUBIC).convert('RGBA')


def tint_mask(mask, color, opacity):
    layer = Image.new('RGBA', mask.size, color)
    layer.putalpha(mask.point(lambda alpha: round(alpha * opacity)))
    return layer


def aura(sprite, guard, tip, beat, reach, warmth):
    size = sprite.size
    light = Image.new('L', size)
    draw = ImageDraw.Draw(light)
    draw.line((guard, tip), fill=230, width=reach)
    embers = tint_mask(light.filter(ImageFilter.GaussianBlur(reach * .40)), (166, 42, 56), .82 * warmth)
    embers.alpha_composite(tint_mask(light.filter(ImageFilter.GaussianBlur(reach * .19)), (250, 146, 33), .86 * warmth))
    jade = sprite.getchannel('A').crop((0, 0, size[0], max(1, guard[1] + 5)))
    jade = jade.filter(ImageFilter.GaussianBlur(1.75))
    glow = tint_mask(jade, (36, 186, 147), .72)
    embers.alpha_composite(glow, (0, 0))
    sparks = Image.new('RGBA', size)
    stroke = ImageDraw.Draw(sparks)
    dx, dy = tip[0] - guard[0], tip[1] - guard[1]
    amplitude = hypot(dx, dy)
    nx, ny = -dy / amplitude, dx / amplitude
    for step, offset in enumerate((.14, .29, .49, .68, .86)):
        travel = .08 + ((offset + beat / 15) % .86)
        drift = (3.5 + step * .7) * sin(tau * (beat / 6 + offset))
        x = round(guard[0] + dx * travel + nx * drift)
        y = round(guard[1] + dy * travel + ny * drift)
        tint = (255, 213, 96, 222) if step % 2 else (255, 145, 64, 185)
        stroke.line((x, y, x + round(nx * 2), y + round(ny * 2)), fill=tint)
        stroke.point((x, y), fill=(255, 242, 171, 240))
    embers.alpha_composite(sparks)
    embers.alpha_composite(sprite)
    return embers


def choose_pose(art, source, row, item, facing, beat, limits, cache):
    targets = [BACK['alpha_mask'](source, threshold) for threshold in FIT['THRESHOLDS']]
    mirror = facing in (1, 2)
    side = facing % 2 == 0
    # The native tip continues below the glow's brightest spot. The artwork is registered
    # on the steel itself, with the independently moving embers extending around it.
    end_y = (68, 68, 66, 66, 66, 70)[beat]
    guard = (20, 36) if side else (39, 35)
    tip = (34, end_y) if side else (63, end_y)
    size = source.size
    best = None
    for slide in (0, -2, 2, -4, 4):
        for raise_by in (0, 2, -2):
            lead = (guard[0] + slide, guard[1] + raise_by)
            tail = (tip[0] + slide, tip[1] + raise_by)
            for breadth in ((.21, .26, .31, .35) if side else (.34, .43, .51, .58)):
                key = (size, lead, tail, breadth)
                if key not in cache:
                    cache[key] = screen_blade(art, size, lead, tail, breadth)
                sprite = cache[key]
                for reach in (13, 17, 21):
                    for warmth in (1, .78):
                        candidate = aura(sprite, lead, tail, beat, reach, warmth)
                        if mirror:
                            candidate = ImageOps.mirror(candidate)
                        score = FIT['evaluate'](candidate, targets, limits, row['pixelMode'])
                        if score is None:
                            cleared = FIT['clear_face_edge'](candidate, limits, row['pixelMode'])
                            if cleared is None:
                                continue
                            score = FIT['evaluate'](cleared, targets, limits, row['pixelMode'])
                            if score is None:
                                continue
                            candidate = cleared
                        if best is None or score > best[0]:
                            best = (score, candidate, {'projection': 'jade loop, tapered blade and moving embers',
                                                      'bladeGuard': list(lead), 'bladeTip': list(tail),
                                                      'edgeForeshortening': breadth, 'mirrored': mirror,
                                                      'emberWidth': reach, 'emberOpacity': warmth, 'phase': beat})
    if best is None or best[0] < .48:
        raise ValueError(f'frame {row["index"]}: dragon sword silhouette {best[0] if best else None}')
    return best[1:]


def render(raw, item, art, actors, depth):
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if metadata['version'] != 65536 or any(row['pixelMode'] != 3 for row in metadata['frames']):
        raise ValueError('Native dragon sword RGB565 envelope changed')
    draw = MOTION['render']
    draw.__globals__['choose_pose'] = choose_pose
    output, metadata, frames, facts = draw(raw, item, art, actors, depth)
    if min(frame['alphaOverlap'] for frame in facts) < .48:
        raise ValueError('Encoded dragon sword silhouette falls below the overlap gate')
    return output, metadata, frames, facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = MOTION['build']
    build.__globals__.update(HERE=HERE, render=render, __doc__=__doc__,
                             select=lambda base, db, icons: PROPS['select'](base, db, icons, (2649,)))
    result = build(args.from_readback, args.check)
    if len(result[3]) != 2:
        raise SystemExit('Dragon sword remains pending review')
    if args.fixture:
        WORLD['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
