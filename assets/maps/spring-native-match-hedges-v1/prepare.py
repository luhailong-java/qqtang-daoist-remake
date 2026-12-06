"""Make the two original arena side borders match the installed competition backdrop."""

import argparse
from collections import Counter
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, SOURCE, CODEC, READER = (MOTION[key] for key in ('ROOT', 'SOURCE', 'CODEC', 'READER'))
PREFIX = 'QQTang-Local/runtime/client-patched/'
MAPS = ROOT / 'references/qqtang-map-data/maps'
GEOMETRY = HERE / 'source-geometry.json'
IDS = {11005: (0, 4), 11006: (14, 4)}
SUPPORT = {
    'grass': HERE.parent / 'spring-native-shared-floor-completion-v1/12001/native-00.png',
    'floor': HERE.parent / 'spring-native-match-ground-v1/11001/native-00.png',
    'gate': HERE.parent / 'spring-native-match-ground-v1/11004/native-00.png',
}


def capture():
    package = (SOURCE / 'object.pkg').read_bytes()
    index = (SOURCE / 'object.idx').read_bytes()
    entries = {e['path'].replace('\\', '/').lower(): e for e in READER.parse_index(index, len(package))['entries']}
    catalog = {row['elementId']: row for row in MOTION['load'](MOTION['INDEX'])['elements']}
    uses = {element: [] for element in IDS}
    items = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        registry = archive.read(MOTION['ARCHIVE_MEMBER'])
        parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
        classes = dict(zip(parts[1::2], parts[2::2], strict=True))
        for path in sorted(MAPS.glob('*.json')):
            game_map = MOTION['load'](path)
            width = game_map['header']['width']
            for layer in game_map['layers']:
                counts = Counter(layer['values'])
                for element, origin in IDS.items():
                    if not counts[element] and not counts[-element]:
                        continue
                    placed = [(i % width, i // width) for i, cell in enumerate(layer['values']) if cell == element]
                    expected_markers = 0 if path.stem == 'match19_6' else 8
                    if (layer['index'], width, placed, counts[-element]) != (1, 15, [origin], expected_markers):
                        raise ValueError(f'Unexpected native hedge composition at {path.name}')
                    name = f'map/{path.stem}.map'
                    source = game_map['source']['sha256']
                    if MOTION['hash_bytes'](archive.read(PREFIX + name)) != source:
                        raise ValueError(f'Map placement evidence drifted at {path.name}')
                    uses[element].append({'map': name, 'sha256': source, 'anchor': list(origin),
                                          'negativeCells': expected_markers})
        for element in IDS:
            entry = catalog[element]
            identifiers = re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', classes[f'QQTMapElem{element}'.encode()])
            if (identifiers != [str(element).encode()] or entry['footprintCells'] != [1, 9]
                    or entry['mapElemOffsetRaw'] != [0, 0] or len(uses[element]) != 25):
                raise ValueError('Competition side strip registry or placements changed')
            native = entry['candidatePath'].replace('\\', '/')
            raw, compressed = READER.unpack_resource(package, entries[native.lower()])
            meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
            frame, = meta['frames']
            original = CODEC['decode_native_frame'](raw, frame)
            if (original.size != (40, 360) or original.getchannel('A').getextrema() != (255, 255)
                    or meta['directions'] != 1 or frame['pixelMode'] != 3 or frame['frameOffset'] != [0, 0]
                    or meta['trailingByteLength'] or meta['version'] != 65536 or frame['pixelDataOffset'] != 68
                    or MOTION['hash_bytes'](raw) != entry['dimgSha256'] or compressed != entry['compressedStreamSha256']):
                raise ValueError(f'Unsupported pinned hedge resource {native}')
            art = entry['runtimeOriginalArt']
            own = {'file': art['file'], 'sha256': art['sha256']}
            provenance = {'file': art['provenanceRecord'], 'sha256': art['provenanceSha256']}
            items.append({'elementId': element, 'nativePath': native, 'sourceSha256': MOTION['hash_bytes'](raw),
                          'templateHeader': raw[:68].hex(), 'length': len(raw), 'authoredFrame': own,
                          'originalProvenance': provenance, 'maps': uses[element]})
    if uses[11005] and {row['map'] for row in uses[11005]} != {row['map'] for row in uses[11006]}:
        raise ValueError('Paired walls no longer share the same maps')
    return {'schemaVersion': 1, 'registry': MOTION['hash_bytes'](registry),
            'support': {name: MOTION['evidence'](path) for name, path in SUPPORT.items()}, 'items': items}


def open_owned(record):
    with Image.open(MOTION['checked'](record)) as image:
        if image.mode != 'RGBA':
            raise ValueError('Original painted art must retain its alpha channel')
        return image.copy()


def export(geometry, check):
    support = {name: open_owned(record) for name, record in geometry['support'].items()}
    grass = support['grass']
    if grass.size != (40, 40) or grass.getchannel('A').getextrema() != (255, 255):
        raise ValueError('Original installed grass plate differs')
    grass = Image.blend(grass, Image.new('RGBA', grass.size, '#325031'), 0.33)
    board = Image.new('RGBA', (600, 520))
    for x in range(0, 600, 40):
        for y in range(0, 520, 40):
            board.paste(grass, (x, y))
    board.alpha_composite(support['floor'], (41, 160))
    board.alpha_composite(support['gate'], (1, 0))
    items = []
    for row in geometry['items']:
        ident = row['elementId']
        MOTION['checked'](row['originalProvenance'])
        paint = open_owned(row['authoredFrame'])
        if paint.size != (160, 1440):
            raise ValueError('Original hedge strips must be painted at 4×')
        layer = paint.convert('RGBa').resize((40, 360), Image.Resampling.LANCZOS).convert('RGBA')
        base = Image.new('RGBA', layer.size)
        for y in range(0, 360, 40):
            base.paste(grass, (0, y))
        base.alpha_composite(layer)
        header = bytes.fromhex(row['templateHeader'])
        blank = header + bytes(row['length'] - len(header))
        payload, _, [(_, frame)] = CODEC['replace_frames'](blank, {0: base})
        if payload[:68] != header or frame.getchannel('A').getextrema() != (255, 255):
            raise ValueError('Opaque border framing changed at native scale')
        dest = HERE / str(ident)
        native = MOTION['persist'](dest / Path(row['nativePath']).name, payload, check)
        decoded = MOTION['persist_png'](dest / 'native-00.png', frame, check)
        items.append({'elementId': ident, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
                      **native, 'frames': [{'index': 0, **decoded}]})
        x, y = IDS[ident]
        board.alpha_composite(frame, (x * 40, y * 40))
    contact = MOTION['persist_png'](HERE / 'arena-native-contact.png', board.convert('RGB'), check)
    MOTION['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': MOTION['evidence'](GEOMETRY),
                           'items': items, 'preview': contact}, check)
    print('Verified both original competition borders and their 50 original arena anchors.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.capture:
        MOTION['persist_json'](GEOMETRY, capture(), args.check)
    data = MOTION['load'](GEOMETRY)
    if args.verify_source and capture() != data:
        raise ValueError('Source archive or original competition border evidence changed')
    if args.verify_client_maps:
        for row in data['items'][0]['maps']:
            if MOTION['hash_bytes']((args.verify_client_maps / row['map']).read_bytes()) != row['sha256']:
                raise ValueError(f'Actual map differs at {row["map"]}')
    export(data, args.check)
