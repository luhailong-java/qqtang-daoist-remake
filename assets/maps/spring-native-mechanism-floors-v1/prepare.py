"""Preserve directional entrance and plate details in eight owned native floor tiles."""

import argparse
from collections import Counter
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
FLOOR = runpy.run_path(str(HERE.parent / 'spring-native-shared-floor-completion-v1/prepare.py'))
ROOT = MOTION['ROOT']
GEOMETRY = HERE / 'source-geometry.json'
TILES = {
    12006: ('Square marker', 9),
    12007: ('Triangle marker', 6),
    13003: ('Hazard strip', 9),
    13004: ('Pavement edge', 7),
    13005: ('Gate B', 5),
    13006: ('Gate A', 7),
    13047: ('Drain grate', 7),
    13048: ('Recessed hatch', 8),
}


def capture():
    package = (MOTION['SOURCE'] / 'object.pkg').read_bytes()
    index = (MOTION['SOURCE'] / 'object.idx').read_bytes()
    entries = MOTION['READER'].parse_index(index, len(package))['entries']
    production = MOTION['load'](MOTION['INDEX'])['elements']
    by_id = {entry['elementId']: entry for entry in production}
    aliases = Counter(row.get('dimgSha256') for row in production)
    maps = {key: [] for key in TILES}
    for path in sorted(FLOOR['MAPS'].glob('*.json')):
        for layer in MOTION['load'](path)['layers']:
            counts = Counter(layer['values'])
            for tile_id in TILES:
                if counts[-tile_id] or (counts[tile_id] and layer['index'] != 2):
                    raise ValueError(f'Unexpected placement for {tile_id} in {path.name}')
                if counts[tile_id]:
                    maps[tile_id].append({'file': path.stem + '.map', 'instances': counts[tile_id]})

    items = []
    for tile_id, (label, margin) in TILES.items():
        record = by_id[tile_id]
        slot = entries[record['packageEntry']['ordinal']]
        path = slot['path'].replace('\\', '/')
        raw, _ = MOTION['READER'].unpack_resource(package, slot)
        details, _ = MOTION['CODEC']['inspect_native'](raw, metadata_only=True)
        frame, = details['frames']
        old = MOTION['CODEC']['decode_native_frame'](raw, frame)
        source_sha = MOTION['hash_bytes'](raw)
        if (details['version'] != 65536 or details['directions'] != 1 or details['frameInfoSize'] != 24
                or details['declaredCanvas'] != [40, 40] or old.size != (40, 40)
                or frame['pixelMode'] != 3 or frame['frameOffset'] != [0, 0]
                or old.getchannel('A').getextrema() != (255, 255) or details['trailingByteLength']
                or source_sha != record['dimgSha256'] or aliases[source_sha] != 1
                or path != record['candidatePath'].replace('\\', '/')):
            raise ValueError(f'Unexpected native shape or registration for {tile_id}')
        if {r['file'] for r in maps[tile_id]} != {r['file'] for r in record['usedByMaps']}:
            raise ValueError(f'Terrain-layer use differs from the source index for {tile_id}')
        original = record['runtimeOriginalArt']
        artwork = {'file': original['file'], 'sha256': original['sha256']}
        provenance = {'file': original['provenanceRecord'], 'sha256': original['provenanceSha256']}
        if MOTION['load'](MOTION['checked'](provenance))['elementId'] != tile_id:
            raise ValueError(f'Owned artwork identity differs for {tile_id}')
        start = frame['pixelDataOffset']
        items.append({'elementId': tile_id, 'label': label, 'nativePath': path, 'sourceSha256': source_sha,
                      'headerHex': raw[:start].hex(), 'pixelByteLength': frame['pixelByteLength'],
                      'originalArtwork': artwork, 'originalProvenance': provenance,
                      'crop': [margin, margin, 160 - margin, 160 - margin], 'maps': maps[tile_id]})
    return {'schemaVersion': 1, 'sourceIndexSha256': MOTION['hash_bytes'](index), 'items': items}


def export(geometry, check):
    items = []
    preview = Image.new('RGB', (580, 284), '#203936')
    captions = ImageDraw.Draw(preview)
    for ordinal, entry in enumerate(geometry['items']):
        tile_id = entry['elementId']
        MOTION['checked'](entry['originalProvenance'])
        with Image.open(MOTION['checked'](entry['originalArtwork'])) as artwork:
            paint = artwork.crop(entry['crop'])
            if artwork.mode != 'RGBA' or artwork.size != (160, 160) or paint.getchannel('A').getextrema()[0] < 250:
                raise ValueError(f'Incomplete opaque authored tile {tile_id}')
            tile = paint.convert('RGB').resize((40, 40), Image.Resampling.LANCZOS).convert('RGBA')
        header = bytes.fromhex(entry['headerHex'])
        blank = header + bytes(entry['pixelByteLength'])
        data, _, [(frame, picture)] = MOTION['CODEC']['replace_frames'](blank, {0: tile})
        if data[:len(header)] != header or frame['frameOffset'] != [0, 0] or picture.getchannel('A').getextrema() != (255, 255):
            raise ValueError(f'Static native encoding differs for {tile_id}')
        folder = HERE / str(tile_id)
        image_file = MOTION['persist_png'](folder / 'native-00.png', picture, check)
        native_file = MOTION['persist'](folder / Path(entry['nativePath']).name, data, check)
        items.append({'elementId': tile_id, 'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'],
                      **native_file, 'frames': [{'index': 0, **image_file}]})
        x, y = (ordinal % 4) * 145 + 8, (ordinal // 4) * 142 + 8
        captions.text((x, y), f'{tile_id} {entry["label"]}', fill='#faf1ce')
        preview.paste(picture.resize((112, 112), Image.Resampling.NEAREST).convert('RGB'), (x, y + 17))
    sheet = MOTION['persist_png'](HERE / 'native-contact.png', preview, check)
    MOTION['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': MOTION['evidence'](GEOMETRY),
                           'preview': sheet, 'items': items, 'nativeRuntimeVerified': False,
                           'userVisualAccepted': False}, check)
    print(f'Verified {len(items)} original marked floor tiles in their exact original 40x40 positions.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', action='store_true')
    cli.add_argument('--verify-source', action='store_true')
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    if args.capture:
        MOTION['persist_json'](GEOMETRY, capture(), False)
    geometry = MOTION['load'](GEOMETRY)
    if args.verify_source and geometry != capture():
        raise ValueError('Pinned floor tile evidence changed')
    export(geometry, args.check)
