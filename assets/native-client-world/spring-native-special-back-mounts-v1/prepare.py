"""Register the imperial sword and frost-crystal staff in their native attachment envelopes."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
MOTION = PROPS['MOTION']
BACK, CODEC, FIT, IO, WORLD = (MOTION[key] for key in ('BACK', 'CODEC', 'FIT', 'IO', 'WORLD'))
MASK = BACK['alpha_mask']
TRIM = BACK['BACK']['trim']
ITEMS = (134, 4702)
RESAMPLE = Image.Resampling.LANCZOS


def extract(art, predicate, retain=True):
    alpha = art.getchannel('A')
    cut = bytes(value if bool(predicate(i % art.width, i // art.width)) == retain else 0
                for i, value in enumerate(alpha.tobytes()))
    patch = art.copy()
    patch.putalpha(Image.frombytes('L', art.size, cut))
    return patch


def columns(mask, y, left, right):
    return [x for x in range(max(0, int(left)), min(mask.width, int(right) + 1))
            if mask.getpixel((x, y))]


def principal_strip(mask, y):
    islands = []
    for x in columns(mask, y, 0, mask.width):
        if not islands or islands[-1][-1] != x - 1:
            islands.append([])
        islands[-1].append(x)
    return max(islands, key=lambda span: (len(span), span[-1]), default=[])


def scan_mount(art, source, locate, y_start=0, y_stop=None):
    """Align pigment from separate painted parts to the measured cross-sections."""
    out = Image.new('RGBA', source.size)
    mask = MASK(source, 128)
    y_stop = source.height if y_stop is None else y_stop
    patch = TRIM(art).convert('RGBa').resize((24, y_stop - y_start), RESAMPLE)
    for y in range(y_start, y_stop):
        band = locate(mask, y)
        if not band:
            continue
        left, right = min(band), max(band) + 1
        strip = patch.crop((0, y - y_start, patch.width, y - y_start + 1))
        occupied = strip.getchannel('a').point(lambda alpha: 255 if alpha >= 65 else 0).getbbox()
        if occupied:
            color = strip.crop(occupied).resize((right - left, 1), RESAMPLE).convert('RGBA')
            out.alpha_composite(color, (left, y))
    return out


def sword(master, source, facing, phase):
    mirror = facing in (2, 3)
    guide = ImageOps.mirror(source) if mirror else source
    tassel = lambda x, y: x > .73 * master.width and y > .26 * master.height
    blade = TRIM(extract(master, tassel, False)).rotate(45, expand=True, resample=Image.Resampling.BICUBIC)
    ribbon = TRIM(extract(master, tassel))
    if facing % 2 == 0:
        result = scan_mount(blade, guide, principal_strip)
        # The knot lies in front of the edge-on blade. Only its copper fringe is visible past the grip.
        weave = scan_mount(ribbon, guide, lambda mask, y: columns(mask, y, 0, 1), 13, 36)
    else:
        result = scan_mount(blade, guide, lambda mask, y: columns(mask, y, 35 - y, 55 - y))
        weave = scan_mount(ribbon, guide, lambda mask, y: columns(mask, y, 56 - y, mask.width), 6, 36)
    result.alpha_composite(weave)
    if mirror:
        result = ImageOps.mirror(result)
    yield result, {'projection': 'sheathed blade and independent silk knot',
                   'view': 'edge' if facing % 2 == 0 else 'diagonal', 'phase': phase}


def frost(master, source, facing, phase):
    from_left = facing in (0, 1)
    guide = source if from_left else ImageOps.mirror(source)
    shaft_mask = lambda x, y: x < .48 * master.width and y > .45 * master.height and y - x > 19
    crown = ImageOps.mirror(TRIM(extract(master, shaft_mask, False)))
    shaft = TRIM(extract(master, shaft_mask)).rotate(45, expand=True, resample=Image.Resampling.BICUBIC)
    views = {angle: TRIM(crown.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC))
             for angle in (-18, 0, 18)}
    long = source.width > 40
    cut_height = source.height == 42
    start = 20 if long else 22
    d = guide.width
    def stem_band(mask, y):
        if long:
            # Rear view tips left just below the clasp, then swings past the shoulder.
            x = min(d - 1, round(18 + 1.23 * (y - 20)))
        else:
            x = min(d - 1, round(16 + .72 * (y - 22)))
        return columns(mask, y, x - 5, x + 6)
    haft = scan_mount(shaft, guide, stem_band, start, source.height - 2)
    for width in (27, 29, 31):
        for height in (27, 29, 31):
            for angle, bent in views.items():
                jewel = bent.convert('RGBa').resize((width, height), RESAMPLE).convert('RGBA')
                for left in (0, 1, 2):
                    for top in (0, 1, 2):
                        if left + width > d:
                            continue
                        layer = haft.copy()
                        cloud = Image.new('L', layer.size)
                        cloud.paste(jewel.getchannel('A'), (left, top))
                        cloud = cloud.filter(ImageFilter.GaussianBlur(.7)).point(lambda value: round(value * .44))
                        glow = Image.new('RGBA', layer.size, (138, 98, 235, 0))
                        glow.putalpha(cloud)
                        layer.alpha_composite(glow)
                        layer.alpha_composite(jewel, (left, top))
                        if not from_left:
                            layer = ImageOps.mirror(layer)
                        yield layer, {'projection': 'faceted crystal crown, separate jade haft and frost halo',
                                      'profile': 'rear' if long else 'short south' if cut_height else 'edge',
                                      'crownOffset': [left, top], 'crownSize': [width, height], 'crownAngle': angle,
                                      'phase': phase}


def native_links(rows, source, stride):
    groups, originals = {}, {}
    for row in rows:
        i = row['index']
        picture = source[i]
        prior = originals.setdefault((picture.size, picture.tobytes()), i)
        other = i - 2 * stride
        if prior != i:
            root, mirror, _ = groups[prior]
        elif 2 * stride <= i < 3 * stride and picture.size == source[other].size \
                and picture.tobytes() == ImageOps.mirror(source[other]).tobytes():
            root, mirror, _ = groups[other]
            mirror = not mirror
        else:
            root, mirror = i, False
        groups[i] = root, mirror, prior
    return groups


def render(raw, item, art, actors, depth):
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    rows = [row for row in metadata['frames'] if not row['empty']]
    structure = ([75, 52], 65536, (24,), 3) if item == 134 else ([100, 100], 65537, (4, 24), 8)
    canvas, version, counts, mode = structure
    if (metadata['declaredCanvas'] != canvas or metadata['version'] != version
            or metadata['directions'] != 4 or metadata['frameCount'] not in counts
            or metadata['frameCount'] != len(rows) or metadata['trailingByteLength']
            or any(row['pixelMode'] != mode for row in rows)):
        raise ValueError(f'{item}: original native attachment envelope changed')
    stride = metadata['frameCount'] // 4
    original = {row['index']: CODEC['decode_native_frame'](raw, row) for row in rows}
    links = native_links(rows, original, stride)
    limits = FIT['alpha_limits'](rows, original, stride, links, actors, depth)
    bank, registrations = {}, {}
    transform = sword if item == 134 else frost
    for row in rows:
        i = row['index']
        root, mirror, _ = links[i]
        if root != i:
            bank[i] = ImageOps.mirror(bank[root]) if mirror else bank[root]
            continue
        picture = original[i]
        target = [MASK(picture, threshold) for threshold in FIT['THRESHOLDS']]
        candidates = []
        for candidate, registration in transform(art, picture, *divmod(i, stride)):
            score = FIT['evaluate'](candidate, target, limits.get(i, ()), mode)
            if score is None:
                clear = FIT['clear_face_edge'](candidate, limits.get(i, ()), mode)
                if clear is not None:
                    score = FIT['evaluate'](clear, target, limits.get(i, ()), mode)
                    candidate, registration = clear, {**registration, 'faceEdgeTrim': True}
            if score is not None:
                candidates.append((score, candidate, registration))
        if not candidates:
            raise ValueError(f'{item} frame {i}: no candidate kept actor faces clear')
        score, bank[i], registrations[i] = max(candidates, key=lambda option: option[0])
        if score < .48:
            raise ValueError(f'{item} frame {i}: visible silhouette overlap {score:.3f} below .48')
    result, _, reread = CODEC['replace_frames'](raw, bank)
    after, _ = CODEC['inspect_native'](result, metadata_only=True)
    if IO['framing'](result, after['frames']) != IO['framing'](raw, rows):
        raise ValueError(f'{item}: original nonpixel bytes changed')
    frames, facts, aliases = {}, [], {}
    for row, picture in reread:
        i = row['index']
        root, mirror, repeat = links[i]
        if aliases.setdefault((picture.size, picture.tobytes()), i) != repeat:
            raise ValueError(f'{item} frame {i}: original exact cel reuse changed')
        if mirror and picture.tobytes() != ImageOps.mirror(frames[root]).tobytes():
            raise ValueError(f'{item} frame {i}: original east/west mirror changed')
        target = [MASK(original[i], threshold) for threshold in FIT['THRESHOLDS']]
        score = BACK['silhouette_score'](target, picture)
        if score < .48:
            raise ValueError(f'{item} frame {i}: decoded silhouette overlap {score:.3f} below .48')
        frames[i] = picture
        coverage = [{'actor': name, 'alpha': level, 'sourceMax': limit,
                     'outputOverlap': ImageChops.darker(MASK(frames[root], level), face).histogram()[255]}
                    for name, level, face, limit in limits.get(root, ())]
        if any(test['outputOverlap'] > test['sourceMax'] for test in coverage):
            raise ValueError(f'{item} frame {i}: decoded art introduced additional face overlap')
        facts.append({'index': i, 'offset': row['frameOffset'], 'originalReuse': repeat,
                      'mirrorOf': root if mirror else None, 'placement': registrations[root],
                      'alphaOverlap': round(score, 4), 'faceCoverage': coverage})
    return result, metadata, frames, facts


def walk_preview(items, check):
    sheet = Image.new('RGB', (736, 832), '#203040')
    labels = ImageDraw.Draw(sheet)
    for asset, entry in enumerate(row for row in items if row['nativePath'].endswith('_walk.img')):
        binary = (MOTION['ROOT'] / entry['file']).read_bytes()
        metadata, _ = CODEC['inspect_native'](binary, metadata_only=True)
        for row in metadata['frames']:
            direction, phase = divmod(row['index'], 6)
            sprite = CODEC['decode_native_frame'](binary, row)
            left, top = phase * 120 + 8, (asset * 4 + direction) * 104
            labels.rectangle((left, top + 14, left + 107, top + 102), fill='#283d40')
            labels.text((left, top), f'npack {entry["nativePath"].split("npack")[-1].split("_")[0]} '
                        f'{"ENWS"[direction]} {phase + 1}', fill='#f4ecd4')
            x, y = row['frameOffset']
            sheet.paste(sprite, (left + x, top + y), sprite)
    IO['png_write'](HERE / 'preview' / 'walk.png', sheet, check)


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
        raise SystemExit('One or more special mounts are pending review')
    walk_preview(result[3], args.check)
    if args.fixture:
        WORLD['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
