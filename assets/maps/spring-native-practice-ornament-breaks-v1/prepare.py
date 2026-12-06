"""Build bound native break tracks for practice, exploration and town props."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
PROP = runpy.run_path(str(HERE.parent / 'spring-native-frequent-props-v1/prepare.py'))
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP, UTIL, CODEC, READER, key = (PROP[name] for name in ('MATCH', 'UTIL', 'CODEC', 'READER', 'key'))
ROOT = MAP['ROOT']
digest, package, record, read = (UTIL[name] for name in ('digest', 'package', 'record', 'read'))
write, write_png, write_json = (UTIL[name] for name in ('write', 'write_png', 'write_json'))
ORIGINAL = UTIL['ORIGINAL']
ATLAS = {15020: (2, 2), 16103: (3, 1), 16106: (3, 1), 3056: (2, 1)}
TRACKS = (15002, *ATLAS)
DONOR = 'object/mapelem/water/elem2_die.img'
DONOR_MANIFEST = HERE.parent / 'spring-native-water-field-props-v1/water-seal-live-overlay-v1/manifest.json'
APPROVED = (
    ROOT / 'assets/native-client-bundle/review-v1/manifest.json',
    HERE.parent / 'spring-native-frequent-props-v1/manifest.json',
    HERE.parent / 'spring-native-transparent-props-wave-v3/manifest.json',
    HERE.parent / 'spring-native-town-pavilion-statue-v1/manifest.json',
    HERE.parent / 'spring-native-standing-aliases-v1/standing-aliases-overlay-v1/manifest.json',
    DONOR_MANIFEST,
)


def authored_cells():
    result, generation = {}, {}
    for ident, (columns, rows) in ATLAS.items():
        source = HERE / f'{ident}-master.png'
        proof = source.with_suffix('.png.generation.json')
        if record(source)['sha256'] != read(proof)['sha256']:
            raise ValueError(f'Master bytes no longer match generation receipt: {ident}')
        with Image.open(source) as sheet:
            if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema() != (0, 255):
                raise ValueError(f'No real transparent gutters in master: {ident}')
            width, height = sheet.size
        result[ident] = [(source, (x * width // columns, y * height // rows,
                                   (x + 1) * width // columns, (y + 1) * height // rows))
                         for y in range(rows) for x in range(columns)]
        generation[ident] = record(proof)
    return result, generation


def approved_art(paths, base_data):
    indexed = {key(item['nativePath']): (item, record(manifest))
               for manifest in APPROVED for item in read(manifest)['items'] if key(item['nativePath']) in paths}
    if base_data.resolve() != ORIGINAL.resolve():
        base, _, rows = package(base_data)
        index = {key(row['path']): row for row in rows}
    else:
        base = None
    approved = {}
    for path in paths:
        item, manifest = indexed[path]
        local = ROOT / item['file']
        original = local.read_bytes()
        if (digest(original) != item['sha256']
                or (base is not None and READER.unpack_resource(base, index[path])[0] != original)):
            raise ValueError(f'Active package lacks the approved prop art at {path}')
        approved[path] = (original, {'manifest': manifest, 'art': record(local)})
    return approved


def same_start(stand, active_stand, first, stock_pixels):
    baseline_info, _ = CODEC['inspect_native'](stand, metadata_only=True)
    baseline_frame, = baseline_info['frames']
    baseline = CODEC['decode_native_frame'](stand, baseline_frame)
    if (baseline_frame['frameOffset'] != first['frameOffset'] or baseline.size != stock_pixels.size
            or baseline.tobytes() != stock_pixels.tobytes()):
        raise ValueError('Original pavilion destruction start does not match its standing frame')
    image_info, _ = CODEC['inspect_native'](active_stand, metadata_only=True)
    image_frame, = image_info['frames']
    return CODEC['decode_native_frame'](active_stand, image_frame)


def draw_track(ident, before, source_frames, approved, atlas):
    fitted, trace = {}, []
    for frame in source_frames:
        pos = frame['index']
        old = CODEC['decode_native_frame'](before, frame)
        if ident == 3056 and pos == 0:
            stand_stock, stand_owned, stand_record = approved
            output = same_start(stand_stock, stand_owned, frame, old)
            details = {'exactStandingStart': stand_record}
        else:
            draw_index = pos - (1 if ident == 3056 else 0)
            radii = (-14, 14, -20, 20, -26, 26)
            output, details = FIT['authored_window'](atlas[draw_index], old, additional_radii=radii)
        fitted[pos] = output
        trace.append(details)
    result, _, _ = CODEC['replace_frames'](before, fitted)
    return result, trace


def build(check, client, base_data):
    catalog, mapping = MAP['catalog'](), {}
    for ident, spec, error in MAP['native_sources'](TRACKS, independently_registered=True):
        if error:
            raise ValueError(f'Map object {ident}: {error}')
        if catalog[ident]['lifeTime'] <= 0 or not any(p['count'] for p in spec['mapUses']):
            raise ValueError(f'Destruction lacks a positive lifetime or placed consumer: {ident}')
        mapping[ident] = spec
    if client:
        MAP['verify_live_maps']({'items': list(mapping.values())}, client)
    stock, _, rows = package(ORIGINAL)
    index = {key(row['path']): row for row in rows}
    authored_paths = {key(spec['nativePath']) for spec in mapping.values()} | {DONOR, DONOR.replace('_die.img', '_stand.img')}
    approved = approved_art(authored_paths, base_data)
    inputs, generation = authored_cells()
    board = Image.new('RGBA', (520, 151 * len(TRACKS)), '#304439')
    labels = ImageDraw.Draw(board)
    items, contracts, stats = [], [], []

    for line, ident in enumerate(TRACKS):
        spec = mapping[ident]
        stand_path = key(spec['nativePath'])
        die_path = stand_path.removesuffix('_stand.img') + '_die.img'
        if die_path not in spec['otherSourceStates']:
            raise ValueError(f'Artwork state is not a registered action for {ident}')
        row = index[die_path]
        stand_before, _ = READER.unpack_resource(stock, index[stand_path])
        before, compressed_sha = READER.unpack_resource(stock, row)
        metadata, _ = CODEC['inspect_native'](before, metadata_only=True)
        source_frames = metadata['frames']
        if any(frame['empty'] or frame['pixelMode'] != 3 for frame in source_frames):
            raise ValueError(f'Unexpected frame envelope for {ident}')
        if ident == 15002:
            donor_stand_path = DONOR.replace('_die.img', '_stand.img')
            donor_stand_before, _ = READER.unpack_resource(stock, index[donor_stand_path])
            donor_die_before, _ = READER.unpack_resource(stock, index[DONOR])
            if (before != donor_die_before or stand_before != donor_stand_before
                    or approved[stand_path][0] != approved[donor_stand_path][0]):
                raise ValueError('Practice alias no longer shares both original and approved water geometry')
            output, donor_record = approved[DONOR]
            trace = [{'reusedExactDestructionTrack': donor_record} for _ in source_frames]
        else:
            if len(source_frames) != len(inputs[ident]) + (1 if ident == 3056 else 0):
                raise ValueError(f'Master frame count does not match native action: {ident}')
            output, trace = draw_track(ident, before, source_frames,
                                       (stand_before, *approved[stand_path]), inputs[ident])

        result_info, _ = CODEC['inspect_native'](output, metadata_only=True)
        exports, previous = [], 0
        for native, result, fit in zip(source_frames, result_info['frames'], trace, strict=True):
            position, start = result['index'], result['pixelDataOffset']
            if (output[previous:start] != before[previous:start] or result['index'] != native['index']
                    or result['frameOffset'] != native['frameOffset']):
                raise ValueError(f'Native nonpixel data changed for {ident} frame {position}')
            previous = start + result['pixelByteLength']
            stock_pixels = CODEC['decode_native_frame'](before, native)
            actual = CODEC['decode_native_frame'](output, result)
            before_matte, after_matte = (MAP['coverage'](image.getchannel('A')) for image in (stock_pixels, actual))
            for prior, new in zip(before_matte, after_matte, strict=True):
                if (abs(new['pixels'] / prior['pixels'] - 1) > .12
                        or max(abs(a - b) for a, b in zip(prior['box'], new['box'], strict=True)) > 1):
                    raise ValueError(f'Readback geometry exceeds alpha budget for {ident} frame {position}')
            if ident == 3056 and position == 0:
                owned = approved[stand_path][0]
                owned_info, _ = CODEC['inspect_native'](owned, metadata_only=True)
                owned_pixels = CODEC['decode_native_frame'](owned, owned_info['frames'][0])
                if actual.tobytes() != owned_pixels.tobytes():
                    raise ValueError('The pavilion opener does not match the owned standing pixels')
            exports.append({'index': position, **write_png(HERE / str(ident) / f'die-{position:02d}.png', actual, check)})
            fit.update(index=position, nativeOffset=result['frameOffset'], stockArea=before_matte, readbackArea=after_matte)
            x, y = position * 130, line * 151
            tile = actual.resize((actual.width * 2, actual.height * 2), Image.Resampling.NEAREST)
            board.alpha_composite(tile, (x + (130 - tile.width) // 2, y + 144 - tile.height))
            labels.text((x + 7, y + 3), f'{ident} / {position + 1}', fill='#f2e5c6')
        if len(before) != len(output) or before[previous:] != output[previous:]:
            raise ValueError(f'Trailing native bytes or length changed for {ident}')
        common = {'nativePath': row['path'].replace('\\', '/'), 'sourceSha256': digest(before),
                  'sourcePacked': True, 'sourceLoose': False}
        payload = write(HERE / str(ident) / Path(die_path).name, output, check)
        items.append({**common, **payload, 'frames': exports})
        contracts.append({**common, 'sourcePackageEntry': row, 'sourceCompressedSha256': compressed_sha,
                          'metadata': metadata})
        stats.append({'elementId': ident, 'nativePath': common['nativePath'], 'frames': trace,
                      'generation': generation.get(ident), 'standing': approved[stand_path][1],
                      'placements': spec['mapUses']})

    review = write_png(HERE / 'native-contact.png', board, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'review': review, 'tracks': stats}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'purpose': 'Original practice and ornament break tracks',
               'artEvidence': evidence, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('practice-ornament-break-fixture-v1', 'practice-ornament-break-live-v1'),
                        default='practice-ornament-break-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps, args.base_data)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} native break tracks and {sum(len(track['frames']) for track in items)} frames.")


if __name__ == '__main__':
    main()
