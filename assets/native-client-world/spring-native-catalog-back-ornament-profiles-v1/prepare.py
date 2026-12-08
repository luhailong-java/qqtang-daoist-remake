"""Mount original back ornaments in the native directional frame windows."""

import argparse
from math import atan2, degrees
from pathlib import Path
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-held-backpack-cels-v1/prepare.py'))
FIT, IO, SHARED, READER = (BASE[key] for key in ('FIT', 'IO', 'SHARED', 'READER'))
MASK = BASE['MASK']
LEVELS = BASE['LEVELS']
LONG = {
    91, 134, 135, 194, 198, 203, 259, 434, 458, 459, 1094, 1095, 1102, 1104, 1214, 1216, 1219, 1262,
    1362, 1549, 1994, 2105, 2106, 2107, 2109, 2110, 2111, 2237, 2285, 2289, 2381, 2382, 2383, 2386,
    2521, 2527, 2643, 2644, 2645, 2646, 2647, 2649, 2747, 3025, 3774, 3775, 3827, 3828, 3829, 3832,
    3998, 4112, 4146, 4162, 4164, 4273, 4292, 4341, 4355, 4509, 4510, 4511, 4648, 4702,
}
COMPACT = {1485, 1670, 1674, 1785, 1999, 2284, 2286, 2750, 2932, 3030, 3939, 3964,
           4163, 4166, 4293, 4354, 4436, 4649, 4699, 4703}


def select(readback, catalog, icons):
    current = {r['nativePath'].casefold(): r['installedSha256'] for r in IO['read'](readback)['resources']}
    with ZipFile(SHARED['ARCHIVE']) as source:
        index = source.read(SHARED['PREFIX'] + 'data/object.idx')
        package_size = source.getinfo(SHARED['PREFIX'] + 'data/object.pkg').file_size
        packed = {r['path'].replace('\\', '/').casefold() for r in READER.parse_index(index, package_size)['entries']}
    selected, other = [], []
    for item in sorted(LONG | COMPACT):
        row = catalog[item]
        resource = row['resource_id']
        icon = f'res/uiRes/icon/npack/npack{resource}.img'
        paths = [p for p in row['installed_files'] if p.startswith('object/npack/') and p.endswith('.img')]
        if row['category'] != 'npack' or current.get(icon.casefold()) != icons[icon]['sha256']:
            raise ValueError(f'{item}: verified original catalog painting differs')
        if any(path.casefold() in current for path in paths):
            continue
        if len(paths) != 2 or any(path.casefold() in packed for path in paths):
            other.append({'itemId': item, 'paths': paths})
            continue
        selected.append({'itemId': item, 'resourceId': resource, 'iconPath': icon,
                         'iconSha256': icons[icon]['sha256'], 'nativePaths': paths})
    return {'baseline': IO['record'](readback.resolve()), 'items': selected, 'separateStructure': other}


def principal_angle(mask):
    points = [(x, y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y))]
    if len(points) < 5:
        return 0.0
    middle_x = sum(x for x, _ in points) / len(points)
    middle_y = sum(y for _, y in points) / len(points)
    xx = sum((x-middle_x) ** 2 for x, _ in points)
    yy = sum((y-middle_y) ** 2 for _, y in points)
    xy = sum((x-middle_x) * (y-middle_y) for x, y in points)
    if max(xx, yy) == 0 or excentricity(xx, yy, xy) < .21:
        return 0.0
    return degrees(atan2(2 * xy, xx - yy)) / 2


def excentricity(xx, yy, xy):
    return ((xx-yy)**2 + 4*xy*xy) ** .5 / (xx+yy)


def choose(art, source, row, item, direction, beat, rules, cache):
    reference = [MASK(source, level) for level in LEVELS]
    rect = reference[0].getbbox()
    if not rect:
        return source.copy().point(lambda channel: 0), {'projection': 'empty phase'}
    origin = 'masterAxis'
    axis = cache.get(origin)
    if axis is None:
        axis = cache[origin] = principal_angle(MASK(art, 32))
    native_axis = principal_angle(reference[0])
    bearing = axis - native_axis if item in LONG else 0
    mirror = direction in (1, 2)
    if mirror:
        bearing = -axis - native_axis if item in LONG else 0
    # Evaluate whole original art around a single directional axis. The fixed
    # game's source pixels are used for coverage and the mount window.
    angles = (bearing, bearing - 12, bearing + 12, bearing - 26, bearing + 26,
              bearing + 180, bearing + 168, bearing + 192) if item in LONG else (0, -9, 9, -19, 19, 32, -32)
    heading_key = ('paintedHeading', direction)
    previous = cache.get(heading_key)
    mirrors = (mirror, not mirror) if previous is None else (previous['mirror'],)
    best = None
    for flipped in mirrors:
        correction = 0 if flipped == mirror else 2 * axis * (1 if flipped else -1)
        options = [round(turn + correction) for turn in angles]
        if previous is not None:
            rotated = previous['axisDegrees']
            options.extend((rotated, rotated - 6, rotated + 6, rotated - 17, rotated + 17))
        for angle in dict.fromkeys(options):
            if previous is not None and (
                angular_distance(angle, previous['axisDegrees']) > 28
                or angular_distance(angle, previous['firstAngle']) > 28
            ):
                continue
            key = angle, flipped
            if key not in cache:
                cache[key] = FIT['transform'](art, angle, flipped)
            oriented = cache[key]
            for amount, offset in ((1, (0, 0)), (.94, (0, 0)), (1, (1, 0)), (1, (-1, 0)),
                                   (1, (0, 1)), (1, (0, -1)), (1.03, (0, 0))):
                fitted = FIT['pose_window'](oriented, source.size, rect, 2.55, shift=offset, amount=amount)
                if fitted is None:
                    continue
                candidate = FIT['clear_face_edge'](fitted, rules, row['pixelMode'])
                if candidate is None:
                    continue
                score = FIT['evaluate'](candidate, reference, rules, row['pixelMode'])
                if score is not None and (best is None or score > best[0] + .004):
                    best = score, candidate, {'projection': 'whole painted shape', 'axisDegrees': angle,
                                             'mirror': flipped, 'sizeFactor': amount, 'mountShift': offset}
                if best is not None and best[0] >= .68:
                    break
            if best is not None and best[0] >= .68:
                break
        if best is not None and best[0] >= .68:
            break
    if best is None:
        raise ValueError(f"Frame {row['index']} needs an independent opening next to the actor's face")
    score, picture, pose = best
    if score < .40:
        raise ValueError(f"Frame {row['index']} needs a separately painted profile ({score:.3f})")
    cache[heading_key] = {**pose, 'firstAngle': pose['axisDegrees'] if previous is None else previous['firstAngle']}
    return picture, {**pose, 'silhouetteScore': round(score, 4)}


def angular_distance(left, right):
    return abs((left - right + 180) % 360 - 180)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    BASE['render'].__globals__['choose_pose'] = choose
    build = BASE['build']
    build.__globals__.update(HERE=HERE, select=select, __doc__=__doc__)
    output = build(args.from_readback, args.check)
    if not output[3]:
        parser.exit(1, 'No new backs passed.\n')
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
