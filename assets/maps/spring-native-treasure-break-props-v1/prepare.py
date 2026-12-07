"""Register original treasure break drawings in the pinned native DIMG windows."""

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
UTIL = runpy.run_path(str(HERE.parent / 'spring-native-exploration-jade-tree-16110-v1/prepare.py'))
COMMON = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
CODEC, READER = (UTIL[key] for key in ('CODEC', 'READER'))
ORIGINAL, ARCHIVE, MAPS = (UTIL[key] for key in ('ORIGINAL', 'ARCHIVE', 'MAPS'))
digest, package, read, record = (UTIL[key] for key in ('digest', 'package', 'read', 'record'))
write, write_json, write_png = (UTIL[key] for key in ('write', 'write_json', 'write_png'))
coverage = COMMON['coverage']
ATLAS = HERE / 'break-master.png'
FIXES = HERE / 'geometry-master.png'
JADE_CHUNKS = HERE / 'jade-separated.png'
JADE_STAND = HERE.parent / 'treasure/pieces/10008-treasure-v1.png'
COLS = [0, 406, 795, 1189, 1582, 1983]
VARIANTS = {
    10005: {'stand': [(FIXES, [0, 0, 570, 745])],
            'die': [(ATLAS, [COLS[i], 0, COLS[i + 1], 404]) for i in (1, 2)]
                 + [(FIXES, [570, 0, 1143, 745]), (FIXES, [0, 745, 570, 1376])]},
    10008: {'stand': [(JADE_STAND, [0, 0, 172, 212])],
            'die': [(ATLAS, [COLS[i], 404, COLS[i + 1], 793]) for i in (1, 2)]
                 + [(JADE_CHUNKS, [0, 0, 1254, 1254]), (FIXES, [570, 745, 1143, 1376])]},
}


def visible_alpha(img):
    return img.getchannel('A').point(lambda opacity: 255 if opacity >= 8 else 0)


def authored_window(source, native, *, additional_radii=(), soft_top_rows=0, alpha_gamma=1):
    picture, region = source
    with Image.open(picture) as sheet:
        crop = sheet.crop(region)
    original = coverage(native.getchannel('A'))
    left, top, right, bottom = original[0]['box']
    limit_x, limit_y = native.size
    best = None
    # Test slight registration changes and prefilter the export matte only.
    for kernel in (0, -1, 1, -2, 2, -4, 4, -6, 6, -9, 9, *additional_radii):
        layer = crop
        if kernel:
            layer = crop.copy()
            alpha = crop.getchannel('A')
            filter_type = ImageFilter.MinFilter if kernel < 0 else ImageFilter.MaxFilter
            layer.putalpha(alpha.filter(filter_type(abs(kernel) * 2 + 1)))
        native_box = visible_alpha(layer).getbbox()
        if native_box is None:
            continue
        clipped = layer.crop(native_box).convert('RGBa')
        for dw, dh, dx, dy in product((0, -1, 1), repeat=4):
            width, height = right - left + dw, bottom - top + dh
            x, y = left + dx, top + dy
            if not (0 <= x <= limit_x - width and 0 <= y <= limit_y - height):
                continue
            out = Image.new('RGBA', native.size)
            out.paste(clipped.resize((width, height), Image.Resampling.LANCZOS).convert('RGBA'), (x, y))
            if soft_top_rows or alpha_gamma != 1:
                alpha = out.getchannel('A').point(lambda a: round(255 * (a / 255) ** alpha_gamma))
                if soft_top_rows:
                    fringe = alpha.crop((0, 0, limit_x, soft_top_rows)).point(lambda a: min(a, 26))
                    alpha.paste(fringe, (0, 0))
                out.putalpha(alpha)
            encoded_alpha = out.getchannel('A').point(COMMON['ALPHA_LUT'])
            matte = coverage(encoded_alpha)
            if not all(value['box'] for value in matte):
                continue
            border = max(abs(a - b) for want, got in zip(original, matte, strict=True)
                         for a, b in zip(want['box'], got['box'], strict=True))
            error = max(abs(got['pixels'] / want['pixels'] - 1) for want, got in zip(original, matte, strict=True))
            if border <= 1 and error <= 0.12:
                registration = {'source': record(picture), 'sourceRegion': region,
                                'cropInRegion': native_box, 'matteFilterRadius': kernel,
                                'targetXYWH': [x, y, width, height]}
                if soft_top_rows:
                    registration['softTopRows'] = soft_top_rows
                if alpha_gamma != 1:
                    registration['alphaGamma'] = alpha_gamma
                return out, registration
            if best is None or (border, error) < best:
                best = border, error
    raise ValueError(f'Artwork fails native alpha/box for {picture.name} cell {region}: {best}')


def build(check):
    original, index, rows = package(ORIGINAL)
    by_path = {entry['path'].lower(): entry for entry in rows}
    with ZipFile(ARCHIVE) as archive:
        registry = archive.read(UTIL['REGISTRY'])
    items, sources, metrics = [], [], []
    placement_counts = {element: [] for element in VARIANTS}
    for path in sorted(MAPS.glob('*.json')):
        for layer in read(path)['layers']:
            counts = Counter(layer['values'])
            for element in VARIANTS:
                if counts[element]:
                    placement_counts[element].append({'map': path.stem, 'layer': layer['index'], 'count': counts[element]})
    review = Image.new('RGBA', (645, 228), '#274237')
    label = ImageDraw.Draw(review)
    for group_index, (element, states) in enumerate(VARIANTS.items()):
        match = re.search(rb'(?m)^class QQTMapElem%d\b[^\r\n]*(.*?)(?=^class |\Z)' % element, registry, re.S | re.M)
        if not match or re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', match[1]) != [str(element).encode()]:
            raise ValueError(f'Native registry does not identify {element}')
        global_frame = 0
        for state, visual_inputs in states.items():
            path = f'object/mapElem/treasure/elem{element % 100}_{state}.img'
            source_row = by_path[path.replace('/', '\\').lower()]
            raw, compressed = READER.unpack_resource(original, source_row)
            meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
            frames = meta['frames']
            assert len(frames) == len(visual_inputs) and all(not f['empty'] and f['pixelMode'] == 3 for f in frames)
            pictures, provenance = {}, []
            for frame, visual in zip(frames, visual_inputs, strict=True):
                original_img = CODEC['decode_native_frame'](raw, frame)
                pic, source = authored_window(visual, original_img)
                pictures[frame['index']] = pic
                provenance.append({**source, 'beforeAlpha': coverage(original_img.getchannel('A'))})
            packed, _, decoded = CODEC['replace_frames'](raw, pictures)
            assert len(packed) == len(raw)
            start = 0
            exports = []
            for (frame, result), evidence in zip(decoded, provenance, strict=True):
                end = frame['pixelDataOffset']
                assert packed[start:end] == raw[start:end]
                assert frame['frameOffset'] == frames[frame['index']]['frameOffset']
                start = end + frame['pixelByteLength']
                matte = coverage(result.getchannel('A'))
                for before, after in zip(evidence['beforeAlpha'], matte, strict=True):
                    assert max(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)) <= 1
                    assert abs(after['pixels'] / before['pixels'] - 1) <= 0.12
                output = HERE / str(element) / f'{state}-{frame["index"]:02d}.png'
                exports.append({'index': frame['index'], **write_png(output, result, check)})
                metrics.append({'nativePath': path, 'frame': frame['index'], **evidence,
                                'nativeAlpha': matte, 'frameOffset': frame['frameOffset']})
                x, y = global_frame * 127 + 10, group_index * 114 + 14
                preview = result.resize((result.width * 2, result.height * 2), Image.Resampling.NEAREST)
                review.alpha_composite(preview, (x + (100 - preview.width) // 2, y + 91 - preview.height))
                label.text((x, y + 91), str(element) + ' ' + state + ' ' + str(frame['index']), fill='#eee6cf')
                global_frame += 1
            assert start == len(raw)
            payload = write(HERE / str(element) / Path(path).name, packed, check)
            common = {'nativePath': path, 'sourceSha256': digest(raw), 'sourcePacked': True, 'sourceLoose': False}
            items.append({**common, **payload, 'frames': exports})
            sources.append({**common, 'sourcePackageEntry': source_row, 'sourceCompressedSha256': compressed, 'metadata': meta})
    assert [sum(row['count'] for row in placement_counts[key]) for key in VARIANTS] == [1257, 770]
    write_png(HERE / 'native-contact.png', review, check)
    write_json(HERE / 'render-evidence.json', {'placements': placement_counts, 'metrics': metrics}, check)
    return items, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('treasure-fixture-overlay-v1', 'treasure-live-overlay-v1'),
                        default='treasure-fixture-overlay-v1')
    args = parser.parse_args()
    items, sources = build(args.check)
    pack, index, rows = package(args.base_data)
    by_path = {row['path'].lower(): row for row in rows}
    for source in sources:
        entry = by_path[source['nativePath'].replace('/', '\\').lower()]
        assert entry == source['sourcePackageEntry']
        payload, stream_sha = READER.unpack_resource(pack, entry)
        assert (digest(payload), stream_sha) == (source['sourceSha256'], source['sourceCompressedSha256'])
    out = HERE / args.overlay
    source_contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                       'sourcePackage': {'sha256': digest(pack)}, 'sourceIndex': {'sha256': digest(index)}, 'items': sources}
    contract = write_json(out / 'source-contract.json', source_contract, args.check)
    manifest = out / 'manifest.json'
    write_json(manifest, {'schemaVersion': 1, 'purpose': 'Original treasure map props 10005 and 10008',
                          'sourceContract': contract, 'items': items}, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, source_contract, args.check)
    print('Registered and checked 4 native treasure resources / 10 authored frame slots')


if __name__ == '__main__':
    main()
