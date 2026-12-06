"""Compile original field destruction and leaf activation frames for the native atlas."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
UTIL, CODEC, READER, ORIGINAL = (FIT[name] for name in ('UTIL', 'CODEC', 'READER', 'ORIGINAL'))
write, write_png, write_json = (UTIL[name] for name in ('write', 'write_png', 'write_json'))
digest, package = UTIL['digest'], UTIL['package']
key, coverage = MAP['key'], MAP['coverage']
ATLASES = {'props-a': (3, 3), 'props-b': (4, 2), 'loose-finals': (2, 1)}
TRACKS = {
    (6003, 'die'): ('props-a', (0, 1, 2)),
    (6003, 'trigger'): ('props-b', (3, 7)),
    (6004, 'die'): ('props-a', (3, 4, 5)),
    (6005, 'die'): ('props-a', (6, 7, 8)),
    (6006, 'die'): ('props-b', (0, 1, 2)),
    (6012, 'die'): ('props-b', (4, 5, 6)),
}
FINISHES = {(6005, 2): ('loose-finals', 0), (6006, 2): ('loose-finals', 1)}


def cells():
    result = {}
    for name, (columns, rows) in ATLASES.items():
        source = HERE / f'{name}-master.png'
        receipt = UTIL['read'](source.with_suffix('.png.generation.json'))
        if UTIL['record'](source)['sha256'] != receipt['sha256']:
            raise ValueError(f'Generation receipt does not match {source.name}')
        with Image.open(source) as master:
            if master.mode != 'RGBA':
                raise ValueError(f'The master is not transparent: {source.name}')
            width, height = master.size
        bounds = [(column * width // columns, row * height // rows,
                   (column + 1) * width // columns, (row + 1) * height // rows)
                  for row in range(rows) for column in range(columns)]
        result[name] = [(source, region) for region in bounds]
    return result


def build(check, client):
    artwork = cells()
    original, _, entries = package(ORIGINAL)
    by_path = {key(row['path']): row for row in entries}
    related = []
    for ident, spec, error in MAP['native_sources']({item[0] for item in TRACKS}, independently_registered=True):
        if error:
            raise ValueError(f'Element {ident}: {error}')
        related.append(spec)
    if client:
        MAP['verify_live_maps']({'items': related}, client)

    items, sources, frame_metrics = [], [], []
    other_states = {row['elementId']: row['otherSourceStates'] for row in related}
    contact = Image.new('RGBA', (480, 135 * len(TRACKS)), '#294237')
    labels = ImageDraw.Draw(contact)
    for track_slot, ((ident, state), (atlas, source_slots)) in enumerate(TRACKS.items()):
        entry_path = f'object/mapelem/field/elem{ident % 100}_{state}.img'
        entry = by_path[entry_path]
        if entry_path not in other_states[ident]:
            raise ValueError(f'Map element {ident} does not have the specified state')
        native_path = entry['path'].replace('\\', '/')
        raw, compressed_digest = READER.unpack_resource(original, entry)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        native_frames = metadata['frames']
        if len(native_frames) != len(source_slots) or any(frame['empty'] or frame['pixelMode'] != 3 for frame in native_frames):
            raise ValueError(f'Unexpected native frame layout in {native_path}')
        views, placements = {}, []
        for frame, image_slot in zip(native_frames, source_slots, strict=True):
            baseline = CODEC['decode_native_frame'](raw, frame)
            corrected_atlas, corrected_slot = FINISHES.get((ident, frame['index']), (atlas, image_slot))
            image, registration = FIT['authored_window'](artwork[corrected_atlas][corrected_slot], baseline)
            views[frame['index']] = image
            placements.append({**registration, 'beforeAlpha': coverage(baseline.getchannel('A'))})
        binary, _, decoded = CODEC['replace_frames'](raw, views)
        if len(binary) != len(raw):
            raise ValueError(f'Encoded length changed in {native_path}')
        files = []
        previous_end = 0
        for position, ((frame, pixels), registration) in enumerate(zip(decoded, placements, strict=True)):
            offset = frame['pixelDataOffset']
            if (binary[previous_end:offset] != raw[previous_end:offset]
                    or frame['frameOffset'] != native_frames[position]['frameOffset']):
                raise ValueError(f'Native frame metadata changed in {native_path}')
            previous_end = offset + frame['pixelByteLength']
            alpha = coverage(pixels.getchannel('A'))
            if any(max(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)) > 1
                   or abs(after['pixels'] / before['pixels'] - 1) > .12
                   for before, after in zip(registration['beforeAlpha'], alpha, strict=True)):
                raise ValueError(f'Native alpha shifted in {native_path} frame {position}')
            preview = write_png(HERE / str(ident) / f'{state}-{position:02d}.png', pixels, check)
            files.append({'index': frame['index'], **preview})
            frame_metrics.append({'elementId': ident, 'nativePath': native_path, 'frame': frame['index'],
                                  **registration, 'actualAlpha': alpha, 'frameOffset': frame['frameOffset']})
            thumb = pixels.resize((pixels.width * 2, pixels.height * 2), Image.Resampling.NEAREST)
            x, y = 14 + position * 154, track_slot * 135
            contact.alpha_composite(thumb, (x + (108 - thumb.width) // 2, y + 123 - thumb.height))
            labels.text((x, y + 4), f'{ident} {state} {position}', fill='#f3e4bf')
        if binary[previous_end:] != raw[previous_end:]:
            raise ValueError(f'Native trailing data changed in {native_path}')
        common = {'nativePath': native_path, 'sourceSha256': digest(raw), 'sourcePacked': True, 'sourceLoose': False}
        items.append({**common, **write(HERE / str(ident) / Path(native_path).name, binary, check), 'frames': files})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed_digest,
                        'metadata': metadata})
    preview = write_png(HERE / 'native-contact.png', contact, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'frames': frame_metrics,
                         'placementById': {str(row['elementId']): row['mapUses'] for row in related},
                         'review': preview}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'alignment': evidence, 'items': items}, check)
    return items, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('field-break-fixture-v1', 'field-break-live-v1'),
                        default='field-break-fixture-v1')
    args = parser.parse_args()
    items, sources = build(args.check, args.verify_client_maps)
    data, index, rows = package(args.base_data)
    by_path = {key(row['path']): row for row in rows}
    for source in sources:
        row = by_path[key(source['nativePath'])]
        original, compressed = READER.unpack_resource(data, row)
        if (row, digest(original), compressed) != (source['sourcePackageEntry'], source['sourceSha256'],
                                                   source['sourceCompressedSha256']):
            raise ValueError(f'Native track changed in the specified base: {source["nativePath"]}')
    folder = HERE / args.overlay
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': digest(data)}, 'sourceIndex': {'sha256': digest(index)},
                'items': sources}
    contract_info = write_json(folder / 'source-contract.json', contract, args.check)
    manifest = folder / 'manifest.json'
    write_json(manifest, {'schemaVersion': 1, 'purpose': 'Original field destruction and leaf activation',
                         'sourceContract': contract_info, 'items': items}, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} prop sequences and {sum(len(row['frames']) for row in items)} frame slots.")


if __name__ == '__main__':
    main()
