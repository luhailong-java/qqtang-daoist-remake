"""Register frequently placed original map props directly at their native paths."""

import argparse
from collections import defaultdict
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
MATCH = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
UTIL = runpy.run_path(str(HERE.parent / 'spring-native-exploration-jade-tree-16110-v1/prepare.py'))
IDS = (5004, 5010, 5014, 5017, 6005, 10007, 12020, 12021, 13007, 13008, 13009,
       13010, 13022, 14049, 15004, 15010, 15017)
key, digest = MATCH['key'], MATCH['digest']
CODEC, READER = MATCH['CODEC'], MATCH['READER']
write, write_png, write_json = UTIL['write'], UTIL['write_png'], UTIL['write_json']


def build(check, client):
    source_package, _, source_entries = UTIL['package'](UTIL['ORIGINAL'])
    entries = {key(row['path']): row for row in source_entries}
    identical = defaultdict(list)
    for ident, row in MATCH['catalog']().items():
        if row.get('dimgSha256'):
            identical[row['dimgSha256']].append(ident)

    geometry, resource_contracts, items, registrations = [], [], [], []
    columns = 6
    row_height = 104
    board = Image.new('RGBA', (columns * 126, row_height * 3), '#2a4339')
    draw = ImageDraw.Draw(board)
    for slot, (ident, spec, error) in enumerate(MATCH['native_sources'](IDS, independently_registered=True)):
        if error:
            raise ValueError(f'{ident}: {error}')
        native_path = spec['nativePath']
        row = entries[key(native_path)]
        original, compressed_digest = READER.unpack_resource(source_package, row)
        metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
        replacement, decoded, stat = MATCH['render'](spec)
        stem = HERE / str(ident)
        item = {'nativePath': native_path, 'sourceSha256': spec['sourceSha256'], 'sourcePacked': True,
                'sourceLoose': False}
        resource_contracts.append({**item, 'sourcePackageEntry': row,
                                  'sourceCompressedSha256': compressed_digest, 'metadata': metadata})
        items.append({**item, 'elementId': ident, **write(stem / Path(native_path).name, replacement, check),
                     'frames': [{'index': 0, **write_png(stem / 'native-00.png', decoded, check)}]})
        geometry.append({**spec, 'elementIdsSharingOriginalBytes': sorted(identical[spec['sourceSha256']])})
        registrations.append(stat)
        x, y = slot % columns * 126, slot // columns * row_height
        draw.text((x + 8, y + 7), str(ident), fill='#f0deb1')
        tile = decoded.copy()
        tile.thumbnail((112, 77), Image.Resampling.LANCZOS)
        board.alpha_composite(tile, (x + (126 - tile.width) // 2, y + 98 - tile.height))

    layout = {'schemaVersion': 1, 'items': geometry}
    if client:
        MATCH['verify_live_maps'](layout, client)
    source_record = write_json(HERE / 'source-geometry.json', layout, check)
    registration_record = write_json(HERE / 'render-evidence.json', {'items': registrations}, check)
    preview = write_png(HERE / 'native-contact.png', board, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': source_record,
               'registration': registration_record, 'preview': preview, 'items': items}, check)
    return items, resource_contracts


def overlay(directory, base, items, resource_contracts, check):
    data, index, entries = UTIL['package'](base)
    by_path = {key(row['path']): row for row in entries}
    for source in resource_contracts:
        current = by_path[key(source['nativePath'])]
        original, compressed = READER.unpack_resource(data, current)
        if (current, digest(original), compressed) != (source['sourcePackageEntry'], source['sourceSha256'],
                                                       source['sourceCompressedSha256']):
            raise ValueError(f'Standing resource changed in the proposed base: {source["nativePath"]}')
    contract = {'schemaVersion': 1, 'sourcePackage': {'sha256': digest(data)},
                'sourceIndex': {'sha256': digest(index)}, 'sourceArchiveSha256': digest(UTIL['ARCHIVE'].read_bytes()),
                'items': resource_contracts}
    manifest = directory / 'manifest.json'
    proof = write_json(directory / 'source-contract.json', contract, check)
    write_json(manifest, {'schemaVersion': 1, 'purpose': 'Original frequently placed native map props',
                          'sourceContract': proof, 'items': items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=UTIL['ORIGINAL'])
    parser.add_argument('--overlay', choices=('frequent-props-fixture-v1', 'frequent-props-live-v1'),
                        default='frequent-props-fixture-v1')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    items, sources = build(args.check, args.verify_client_maps)
    manifest, contract = overlay(HERE / args.overlay, args.base_data, items, sources, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f'Verified {len(items)} original map props directly against their independent resource slots.')


if __name__ == '__main__':
    main()
