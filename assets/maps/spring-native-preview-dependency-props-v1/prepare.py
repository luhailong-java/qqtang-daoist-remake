"""Compile the original red shrine used by the native town maps."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FREQUENT = runpy.run_path(str(HERE.parent / 'spring-native-frequent-props-v1/prepare.py'))
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP, UTIL, CODEC, READER = (FREQUENT[name] for name in ('MATCH', 'UTIL', 'CODEC', 'READER'))
write, write_png, write_json = (UTIL[name] for name in ('write', 'write_png', 'write_json'))
ACTIVE_ELEMENT = 3005
MASTER = HERE / 'props-master.png'


def build(check, client):
    receipt_path = MASTER.with_suffix('.png.generation.json')
    if UTIL['record'](MASTER)['sha256'] != UTIL['read'](receipt_path)['sha256']:
        raise ValueError('Master no longer matches its generation record')
    with Image.open(MASTER) as img:
        if img.mode != 'RGBA' or img.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected a transparent sprite atlas')
        width, height = img.size
    package, _, entries = UTIL['package'](UTIL['ORIGINAL'])
    by_path = {MAP['key'](entry['path']): entry for entry in entries}
    board = Image.new('RGBA', (205, 168), '#264638')
    text = ImageDraw.Draw(board)
    items, contracts, maps, geometry = [], [], [], []
    for ident, spec, error in MAP['native_sources']((ACTIVE_ELEMENT,), independently_registered=True):
        if error:
            raise ValueError(f'Element {ident}: {error}')
        native_path = spec['nativePath']
        row = by_path[MAP['key'](native_path)]
        raw, compressed = READER.unpack_resource(package, row)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        source_frame, = metadata['frames']
        reference = CODEC['decode_native_frame'](raw, source_frame)
        region = (0, 0, width // 3, height)
        output, registration = FIT['authored_window']((MASTER, region), reference)
        artifact, _, [(frame, pixels)] = CODEC['replace_frames'](raw, {0: output})
        edge = frame['pixelDataOffset']
        if raw[:edge] != artifact[:edge] or len(raw) != len(artifact) or frame['frameOffset'] != spec['nativeOffset']:
            raise ValueError(f'Frame metadata changed for element {ident}')
        alpha = MAP['coverage'](pixels.getchannel('A'))
        for previous, current in zip(spec['sourceAlpha'], alpha, strict=True):
            if (abs(current['pixels'] / previous['pixels'] - 1) > .12
                    or max(abs(v - w) for v, w in zip(previous['box'], current['box'], strict=True)) > 1):
                raise ValueError(f'Native visible bounds changed for element {ident}')
        folder = HERE / str(ident)
        common = {'nativePath': native_path, 'sourceSha256': spec['sourceSha256'], 'sourcePacked': True,
                  'sourceLoose': False}
        items.append({**common, 'elementId': ident, **write(folder / Path(native_path).name, artifact, check),
                      'frames': [{'index': 0, **write_png(folder / 'native-00.png', pixels, check)}]})
        contracts.append({**common, 'sourcePackageEntry': row, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        maps.append(spec)
        geometry.append({'elementId': ident, **registration, 'sourceAlpha': spec['sourceAlpha'], 'decodedAlpha': alpha,
                         'nativeOffset': spec['nativeOffset'], 'mapUses': spec['mapUses'],
                         'originalDesign': spec['originalArtwork']})
        text.text((11, 8), str(ident), fill='#f6dfab')
        zoom = 1 if pixels.width > 100 else 2
        thumb = pixels.resize((pixels.width * zoom, pixels.height * zoom), Image.Resampling.NEAREST)
        board.alpha_composite(thumb, ((205 - thumb.width) // 2, 163 - thumb.height))
    if client:
        MAP['verify_live_maps']({'items': maps}, client)
    review = write_png(HERE / 'native-contact.png', board, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'generation': UTIL['record'](receipt_path),
                          'review': review, 'resources': geometry}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'artEvidence': evidence, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=UTIL['ORIGINAL'])
    parser.add_argument('--overlay', choices=('picker-props-fixture-v1', 'picker-props-live-v1'),
                        default='picker-props-fixture-v1')
    args = parser.parse_args()
    items, sources = build(args.check, args.verify_client_maps)
    manifest, contract = FREQUENT['overlay'](HERE / args.overlay, args.base_data, items, sources, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print('Original red shrine matched to its native consumer slot.')


if __name__ == '__main__':
    main()
