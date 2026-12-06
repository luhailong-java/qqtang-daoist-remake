"""Compile original water prop destruction at its existing map slots."""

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
ATLAS = {5003: (2, 2), 5004: (2, 2), 5014: (3, 1), 5029: (3, 1)}
PRACTICE = {15003: 5003, 15004: 5004}
TRACKS = (*ATLAS, *PRACTICE)
STANDING_MANIFESTS = (
    ROOT / 'assets/native-client-bundle/review-v1/manifest.json',
    HERE.parent / 'spring-native-frequent-props-v1/manifest.json',
    HERE.parent / 'spring-native-transparent-props-wave-v3/manifest.json',
)


def authored_cells():
    result, generation = {}, {}
    for ident, (columns, rows) in ATLAS.items():
        path = HERE / f'{ident}-master.png'
        receipt = path.with_suffix('.png.generation.json')
        if record(path)['sha256'] != read(receipt)['sha256']:
            raise ValueError(f'Generated master receipt differs for {ident}')
        with Image.open(path) as sheet:
            if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema() != (0, 255):
                raise ValueError(f'Transparent gutters and solid paint required for {ident}')
            width, height = sheet.size
        result[ident] = [(path, (x * width // columns, y * height // rows,
                                 (x + 1) * width // columns, (y + 1) * height // rows))
                         for y in range(rows) for x in range(columns)]
        generation[ident] = record(receipt)
    return result, generation


def verify_standing(path, installed, index, base):
    entry, _ = installed[path]
    artwork = ROOT / entry['file']
    if record(artwork)['sha256'] != entry['sha256']:
        raise ValueError(f'Approved native standing art changed: {path}')
    if base is not None:
        actual, _ = READER.unpack_resource(base, index[path])
        if digest(actual) != entry['sha256']:
            raise ValueError(f'Target package does not have the approved standing art: {path}')


def build(check, client, base_data):
    mappings = {}
    catalog = MAP['catalog']()
    for ident, spec, error in MAP['native_sources'](TRACKS, independently_registered=True):
        if error:
            raise ValueError(f'Map object {ident}: {error}')
        if catalog[ident]['lifeTime'] <= 0 or not any(use['count'] for use in spec['mapUses']):
            raise ValueError(f'Map object {ident} is not a breakable object used by a map')
        mappings[ident] = spec
    if client:
        MAP['verify_live_maps']({'items': list(mappings.values())}, client)
    stock, _, rows = package(ORIGINAL)
    original_index = {key(row['path']): row for row in rows}
    if base_data.resolve() == ORIGINAL.resolve():
        standing_pack, standing_index = None, {}
    else:
        standing_pack, _, base_rows = package(base_data)
        standing_index = {key(row['path']): row for row in base_rows}
    standing_paths = {key(spec['nativePath']) for spec in mappings.values()}
    installed = {key(entry['nativePath']): (entry, record(manifest))
                 for manifest in STANDING_MANIFESTS for entry in read(manifest)['items']
                 if key(entry['nativePath']) in standing_paths}
    for spec in mappings.values():
        verify_standing(key(spec['nativePath']), installed, standing_index, standing_pack)
    cells, generation = authored_cells()

    items, contracts, tracks, source_by_id = [], [], [], {}
    sheet = Image.new('RGBA', (528, 156 * len(TRACKS)), '#30473b')
    text = ImageDraw.Draw(sheet)
    for row_index, ident in enumerate(TRACKS):
        spec = mappings[ident]
        standing_path = key(spec['nativePath'])
        native_key = standing_path.removesuffix('_stand.img') + '_die.img'
        if native_key not in spec['otherSourceStates']:
            raise ValueError(f'No registered native destruction slot for {ident}')
        row = original_index[native_key]
        native_path = row['path'].replace('\\', '/')
        before_bytes, compressed_sha = READER.unpack_resource(stock, row)
        source_by_id[ident] = before_bytes
        atlas_id = PRACTICE.get(ident, ident)
        installed_stand, installed_manifest = installed[standing_path]
        if ident in PRACTICE:
            counterpart_stand = key(mappings[atlas_id]['nativePath'])
            originals_match = (READER.unpack_resource(stock, original_index[standing_path])[0]
                               == READER.unpack_resource(stock, original_index[counterpart_stand])[0])
            if (not originals_match or before_bytes != source_by_id[atlas_id]
                    or installed_stand['sha256'] != installed[counterpart_stand][0]['sha256']):
                raise ValueError(f'Original and installed art no longer support the practice alias {ident}')
        metadata, _ = CODEC['inspect_native'](before_bytes, metadata_only=True)
        frames = metadata['frames']
        if len(frames) != len(cells[atlas_id]) or any(frame['empty'] or frame['pixelMode'] != 3 for frame in frames):
            raise ValueError(f'Unexpected destruction envelope for {ident}')
        pixels, stats = {}, []
        for frame, source in zip(frames, cells[atlas_id], strict=True):
            stock_image = CODEC['decode_native_frame'](before_bytes, frame)
            extra_radii = (-14, 14, -20, 20, -26, 26)
            fitted, details = FIT['authored_window'](source, stock_image, additional_radii=extra_radii)
            pixels[frame['index']] = fitted
            stats.append({**details, 'stockAlpha': MAP['coverage'](stock_image.getchannel('A'))})
        output, _, decoded = CODEC['replace_frames'](before_bytes, pixels)
        images, last_end = [], 0
        for (frame, image), stat in zip(decoded, stats, strict=True):
            start, position = frame['pixelDataOffset'], frame['index']
            if (output[last_end:start] != before_bytes[last_end:start]
                    or frame['frameOffset'] != frames[position]['frameOffset']):
                raise ValueError(f'Native nonpixel frame bytes changed: {ident} frame {position}')
            last_end = start + frame['pixelByteLength']
            after_alpha = MAP['coverage'](image.getchannel('A'))
            for before, after in zip(stat['stockAlpha'], after_alpha, strict=True):
                if (abs(after['pixels'] / before['pixels'] - 1) > .12
                        or max(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)) > 1):
                    raise ValueError(f'Readback alpha outside native geometry budget for {ident} frame {position}')
            images.append({'index': position, **write_png(HERE / str(ident) / f'die-{position:02d}.png', image, check)})
            stat.update(index=position, nativeOffset=frame['frameOffset'], readbackAlpha=after_alpha)
            x, y = position * 132, row_index * 156
            tile = image.resize((image.width * 2, image.height * 2), Image.Resampling.NEAREST)
            sheet.alpha_composite(tile, (x + (132 - tile.width) // 2, y + 150 - tile.height))
            text.text((x + 8, y + 4), f'{ident} / {position + 1}', fill='#f3e8ca')
        if len(output) != len(before_bytes) or output[last_end:] != before_bytes[last_end:]:
            raise ValueError(f'Native trailer or packed length changed for {ident}')
        common = {'nativePath': native_path, 'sourceSha256': digest(before_bytes),
                  'sourcePacked': True, 'sourceLoose': False}
        payload = write(HERE / str(ident) / Path(native_key).name, output, check)
        items.append({**common, **payload, 'frames': images})
        contracts.append({**common, 'sourcePackageEntry': row, 'sourceCompressedSha256': compressed_sha,
                          'metadata': metadata})
        tracks.append({'elementId': ident, 'nativePath': native_path, 'creativeAsset': atlas_id,
                       'generation': generation[atlas_id], 'frames': stats, 'mapPlacements': spec['mapUses'],
                       'standing': {'manifest': installed_manifest, 'installedSha256': installed_stand['sha256']}})

    review = write_png(HERE / 'native-contact.png', sheet, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'review': review, 'tracks': tracks}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'purpose': 'Original water and practice destruction',
               'artEvidence': evidence, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('water-break-continuation-fixture-v1', 'water-break-continuation-live-v1'),
                        default='water-break-continuation-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps, args.base_data)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} native destruction sequences and {sum(len(track['frames']) for track in items)} slots.")


if __name__ == '__main__':
    main()
