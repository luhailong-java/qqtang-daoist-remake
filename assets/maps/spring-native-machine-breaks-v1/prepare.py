"""Compile original damage animation for four registered machine props."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
UTIL, CODEC, READER, ORIGINAL = (FIT[name] for name in ('UTIL', 'CODEC', 'READER', 'ORIGINAL'))
write, write_png, write_json = (UTIL[name] for name in ('write', 'write_png', 'write_json'))
digest, package, record = UTIL['digest'], UTIL['package'], UTIL['record']
key, coverage = MAP['key'], MAP['coverage']
STILL = HERE.parent / 'spring-native-frequent-props-v1'
TRACKS = {
    13008: ('machine-blocks', (None, 0, 1)),
    13009: ('machine-blocks', (None, 3, 4, 5)),
    13010: ('machine-blocks', (None, 6, 7)),
    13067: ('jade-cart', (0, 1)),
}
ATLAS_LAYOUTS = {'machine-blocks': (3, 3), 'jade-cart': (2, 1)}


def get_artwork():
    artwork = {}
    for name, (columns, rows) in ATLAS_LAYOUTS.items():
        path = HERE / f'{name}-master.png'
        receipt = UTIL['read'](path.with_suffix('.png.generation.json'))
        if record(path)['sha256'] != receipt['sha256']:
            raise ValueError(f'Master bytes differ from generation receipt: {path.name}')
        with Image.open(path) as image:
            if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
                raise ValueError(f'Master does not have straight alpha: {path.name}')
            width, height = image.size
        artwork[name] = [(path, (x * width // columns, y * height // rows,
                                (x + 1) * width // columns, (y + 1) * height // rows))
                         for y in range(rows) for x in range(columns)]
    return artwork


def standing_pixels(ident, image, stand, stand_frame):
    baseline = CODEC['decode_native_frame'](stand, stand_frame)
    if baseline.size != image.size or baseline.tobytes() != image.tobytes():
        raise ValueError(f'Source damage opener does not match standing pixels: {ident}')
    path = STILL / str(ident) / 'native-00.png'
    with Image.open(path) as art:
        original = art.convert('RGBA')
    return original, {'source': record(path), 'reusedExactStandingPixels': True}


def compile_track(ident, spec, source_pack, entries, artwork, check):
    standing = key(spec['nativePath'])
    state = standing.replace('_stand.img', '_die.img')
    if state not in spec['otherSourceStates']:
        raise ValueError(f'Artwork state is not registered for this map element: {ident}')
    entry = entries[state]
    native_path = entry['path'].replace('\\', '/')
    payload, stream = READER.unpack_resource(source_pack, entry)
    meta, _ = CODEC['inspect_native'](payload, metadata_only=True)
    master, slots = TRACKS[ident]
    frames = meta['frames']
    if len(frames) != len(slots) or any(f['empty'] or f['pixelMode'] != 3 for f in frames):
        raise ValueError(f'Unexpected frame count or native pixel mode: {native_path}')
    stand, _ = READER.unpack_resource(source_pack, entries[standing])
    stand_meta, _ = CODEC['inspect_native'](stand, metadata_only=True)
    images, evidence = {}, []
    for frame, slot in zip(frames, slots, strict=True):
        native = CODEC['decode_native_frame'](payload, frame)
        if slot is None:
            image, provenance = standing_pixels(ident, native, stand, stand_meta['frames'][0])
        else:
            image, provenance = FIT['authored_window'](artwork[master][slot], native)
        images[frame['index']] = image
        evidence.append({**provenance, 'sourceAlpha': coverage(native.getchannel('A'))})
    binary, _, decoded = CODEC['replace_frames'](payload, images)
    previous_end = 0
    files, views = [], []
    for (frame, rgba), metrics in zip(decoded, evidence, strict=True):
        start = frame['pixelDataOffset']
        prior = frames[frame['index']]
        if binary[previous_end:start] != payload[previous_end:start] or frame['frameOffset'] != prior['frameOffset']:
            raise ValueError(f'Nonpixel frame bytes or offset differ: {native_path}')
        previous_end = start + frame['pixelByteLength']
        matte = coverage(rgba.getchannel('A'))
        for before, after in zip(metrics['sourceAlpha'], matte, strict=True):
            if (max(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)) > 1
                    or abs(after['pixels'] / before['pixels'] - 1) > .12):
                raise ValueError(f'Encoded alpha differs: {native_path} frame {frame["index"]}')
        preview = HERE / str(ident) / f'die-{frame["index"]:02d}.png'
        files.append({'index': frame['index'], **write_png(preview, rgba, check)})
        metrics.update(frame=frame['index'], frameOffset=frame['frameOffset'], readbackAlpha=matte)
        views.append(rgba)
    if binary[previous_end:] != payload[previous_end:] or len(binary) != len(payload):
        raise ValueError(f'Native trailer or packed length changed: {native_path}')
    common = {'nativePath': native_path, 'sourceSha256': digest(payload), 'sourcePacked': True, 'sourceLoose': False}
    item = {**common, **write(HERE / str(ident) / Path(native_path).name, binary, check), 'frames': files}
    contract = {**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': meta}
    return item, contract, {'elementId': ident, 'nativePath': native_path, 'frames': evidence}, views


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('machine-break-fixture-v1', 'machine-break-live-v1'),
                        default='machine-break-fixture-v1')
    args = parser.parse_args()
    mapping = {}
    for ident, spec, error in MAP['native_sources'](set(TRACKS), independently_registered=True):
        if error:
            raise ValueError(f'Map element {ident}: {error}')
        mapping[ident] = spec
    if args.verify_client_maps:
        MAP['verify_live_maps']({'items': list(mapping.values())}, args.verify_client_maps)
    stock, _, source_entries = package(ORIGINAL)
    by_path = {key(row['path']): row for row in source_entries}
    art = get_artwork()
    board = Image.new('RGBA', (608, 166 * len(TRACKS)), '#274237')
    label = ImageDraw.Draw(board)
    items, contracts, stats = [], [], []
    for row, ident in enumerate(TRACKS):
        item, source, stat, previews = compile_track(ident, mapping[ident], stock, by_path, art, args.check)
        items.append(item)
        contracts.append(source)
        stats.append(stat)
        for col, sprite in enumerate(previews):
            x, y = col * 148 + 9, row * 166
            label.text((x, y + 6), f'{ident} / {col + 1}', fill='#e8ddbb')
            review = sprite.resize((sprite.width * 2, sprite.height * 2), Image.Resampling.NEAREST)
            board.alpha_composite(review, (x + (139 - review.width) // 2, y + 164 - review.height))
    preview = write_png(HERE / 'native-contact.png', board, args.check)
    write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'review': preview, 'tracks': stats,
               'placementById': {str(ident): spec['mapUses'] for ident, spec in mapping.items()}}, args.check)
    pack, index, entries = package(args.base_data)
    actual = {key(row['path']): row for row in entries}
    for source in contracts:
        row = actual[key(source['nativePath'])]
        original, stream = READER.unpack_resource(pack, row)
        if (row, digest(original), stream) != (source['sourcePackageEntry'], source['sourceSha256'],
                                               source['sourceCompressedSha256']):
            raise ValueError(f'Proposed installation base modified the source slot: {source["nativePath"]}')
    folder = HERE / args.overlay
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': digest(pack)}, 'sourceIndex': {'sha256': digest(index)}, 'items': contracts}
    contract_record = write_json(folder / 'source-contract.json', contract, args.check)
    manifest_path = folder / 'manifest.json'
    write_json(manifest_path, {'schemaVersion': 1, 'purpose': 'Original machine prop destruction',
                               'sourceContract': contract_record, 'items': items}, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest_path, contract, args.check)
    print(f"Verified {len(items)} destruction resources and {sum(len(row['frames']) for row in items)} native frame slots.")


if __name__ == '__main__':
    main()
