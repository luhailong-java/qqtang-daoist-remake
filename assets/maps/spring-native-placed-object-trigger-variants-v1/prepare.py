"""Fit original alternate map sprites to the fixed native trigger banks."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PIPELINE = runpy.run_path(str(HERE.parent / 'spring-native-active-trigger-finish-v1/prepare.py'))
PROP, MAP, UTIL, RAIL, CODEC, READER, ROOT, ORIGINAL, key = (
    PIPELINE[name] for name in ('PROP', 'MAP', 'UTIL', 'RAIL', 'CODEC', 'READER', 'ROOT', 'ORIGINAL', 'key')
)
package, record, digest, read, write, write_png, write_json = (
    UTIL[name] for name in ('package', 'record', 'digest', 'read', 'write', 'write_png', 'write_json')
)
STAGES = {5021: ('coral', (0, 1, 2, 3)), 5034: ('ship', (0, 1, 2)), 19032: ('tent', (0, 1, 0))}
ATLAS = {'coral': (2, 2), 'ship': (3, 1), 'tent': (2, 1)}
STANDING = (
    'spring-native-standing-aliases-v1',
    'spring-native-standing-continuation-v3',
    'spring-native-standing-prop-fit-v1',
    'spring-native-tank-standing-continuation-v1',
)


def source_specs(elements):
    specs = {}
    for ident, spec, error in MAP['native_sources']([n for n in elements if n != 19032],
                                                     independently_registered=True):
        if error or not spec['mapUses']:
            raise ValueError(f'No fixed placement registration for {ident}: {error}')
        specs[ident] = spec
    if 19032 in elements:
        evidence = HERE.parent / 'spring-native-tank-standing-continuation-v1/source-geometry.json'
        spec, = [row for row in read(evidence)['items'] if row['elementId'] == 19032]
        if not spec['mapUses'] or spec['typedStandingImageId'] != '0x05132001':
            raise ValueError('Tank tent standing route changed')
        specs[19032] = {**spec, 'typedSource': record(evidence)}
    return specs


def registered_standing(base, index, name):
    arts = [row for folder in STANDING for row in read(HERE.parent / folder / 'manifest.json')['items']
            if key(row['nativePath']) == name]
    if not arts or len({row['sha256'] for row in arts}) != 1:
        raise ValueError(f'No unique verified standing artwork: {name}')
    row = arts[0]
    authored = (ROOT / row['file']).read_bytes()
    if digest(authored) != row['sha256'] or READER.unpack_resource(base, index[name])[0] != authored:
        raise ValueError(f'Authored standing bank differs from the verified client: {name}')
    metadata, _ = CODEC['inspect_native'](authored, metadata_only=True)
    return record(ROOT / row['file']), CODEC['decode_native_frame'](authored, metadata['frames'][0])


def build(elements, current, check):
    source_data, _, source_rows = package(ORIGINAL)
    active_data, _, active_rows = package(current)
    source_index, active_index = ({key(row['path']): row for row in rows}
                                   for rows in (source_rows, active_rows))
    specs = source_specs(elements)
    authored_poses = PIPELINE['authored_poses']
    authored_poses.__globals__.update(STAGES=STAGES, ATLAS=ATLAS)
    for element in elements:
        spec = specs[element]
        standing = key(spec['nativePath'])
        standing_art, standing_image = registered_standing(active_data, active_index, standing)
        target = standing.removesuffix('_stand.img') + '_trigger.img'
        if target not in spec['otherSourceStates']:
            raise ValueError(f'Missing trigger sibling: {element}')
        entry = source_index[target]
        original, compressed = READER.unpack_resource(source_data, entry)
        if READER.unpack_resource(active_data, active_index[target])[0] != original:
            raise ValueError(f'The verified client has a different trigger revision: {element}')
        metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
        original_frames = metadata['frames']
        if any(f['empty'] or f['pixelMode'] != 3 for f in original_frames):
            raise ValueError(f'Unexpected original trigger geometry: {element}')
        tag = STAGES[element][0]
        tiles, generation = RAIL['capture_masters'](HERE, {tag: ATLAS[tag]})
        payload, frame_notes = authored_poses(element, original, original_frames, tiles)
        decoded, _ = CODEC['inspect_native'](payload, metadata_only=True)
        if len(payload) != len(original):
            raise ValueError(f'Encoded length changed: {element}')
        out = HERE / str(element)
        board = Image.new('RGBA', (248 * (len(original_frames) + 1), 224), '#293d35')
        draw = ImageDraw.Draw(board)
        previews = []
        last = 0
        encoded_digests = set()
        for n, (frame, stock) in enumerate(zip(decoded['frames'], original_frames, strict=True)):
            start = frame['pixelDataOffset']
            if (frame['frameOffset'] != stock['frameOffset'] or payload[last:start] != original[last:start]):
                raise ValueError(f'Frame geometry changed: {element}/{n}')
            last = start + frame['pixelByteLength']
            image = CODEC['decode_native_frame'](payload, frame)
            edge, fill = PIPELINE['ALPHA_ERRORS'](frame_notes[n]['stockAlpha'], image.getchannel('A'))
            if edge > 1 or fill > .12:
                raise ValueError(f'Trigger readback alpha differs: {element}/{n} {edge=} {fill=}')
            if payload[start:last] == original[start:last]:
                raise ValueError(f'Original color bytes were not replaced: {element}/{n}')
            encoded_digests.add(digest(payload[start:last]))
            frame_notes[n].update(index=n, nativeOffset=frame['frameOffset'], maxEdgeDelta=edge, maxFillDelta=fill)
            previews.append({'index': n, **write_png(out / f'trigger-{n:02d}.png', image, check)})
            add_preview(board, draw, image, n + 1, f'{element} · {n:02d}')
        if payload[last:] != original[last:] or len(encoded_digests) != len(set(STAGES[element][1])):
            raise ValueError(f'Trailing bytes or distinct authored poses changed: {element}')
        add_preview(board, draw, standing_image, 0, 'Project standing sprite')
        preview = write_png(out / 'native-contact.png', board, check)
        common = {'nativePath': entry['path'].replace('\\', '/'), 'sourceSha256': digest(original),
                  'sourcePacked': True, 'sourceLoose': False}
        item = {**common, 'elementId': element, **write(out / Path(target).name, payload, check), 'frames': previews}
        contract = {**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': metadata}
        evidence = write_json(out / 'art-evidence.json', {'schemaVersion': 1, 'standingArtwork': standing_art,
                              'sourcePlacement': spec, 'contact': preview, 'generation': generation,
                              'frames': frame_notes, 'runtimeActivationVerified': False}, check)
        write_json(out / 'manifest.json', {'schemaVersion': 1, 'evidence': evidence, 'items': [item]}, check)
        yield out, item, contract


def add_preview(board, draw, image, cell, label):
    view = image.copy()
    view.thumbnail((224, 186), Image.Resampling.NEAREST)
    if view.width <= 112 and view.height <= 93:
        view = view.resize((view.width * 2, view.height * 2), Image.Resampling.NEAREST)
    board.alpha_composite(view, (cell * 248 + (248 - view.width) // 2, 211 - view.height))
    draw.text((cell * 248 + 10, 8), label, fill='#f9e9c4')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--standing-base', type=Path, required=True,
                     help='Read-only data directory containing the already accepted standing art')
    cli.add_argument('--id', type=int, choices=STAGES, action='append')
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    args = cli.parse_args()
    for directory, item, source in build(args.id or STAGES, args.standing_base, args.check):
        manifest, contract = PROP['overlay'](directory / 'fixed-trigger-overlay-v1', ORIGINAL,
                                              [item], [source], args.check)
        if args.fixture:
            UTIL['fixture'](ORIGINAL, manifest, contract, args.check)
        print(f"{item['elementId']}: verified {len(item['frames'])} original trigger frames")


if __name__ == '__main__':
    main()
