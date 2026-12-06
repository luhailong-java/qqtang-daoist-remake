"""Register reviewed original transparent map objects in their native standing windows."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, SOURCE, CODEC, READER = (MOTION[key] for key in ('ROOT', 'SOURCE', 'CODEC', 'READER'))
MAPS = ROOT / 'references/qqtang-map-data/maps'
GEOMETRY = HERE / 'source-geometry.json'
SOURCE_ARCHIVE = SOURCE / 'QQTang-Local-v1.3.4.zip'
MAP_PREFIX = 'QQTang-Local/runtime/client-patched/map/'
read = MOTION['load']
evidence = MOTION['evidence']
checked = MOTION['checked']
digest = MOTION['hash_bytes']
coverage = MOTION['coverage']


def key(path):
    return path.replace('\\', '/').lower()


def catalog():
    return {row['elementId']: row for row in read(MOTION['INDEX'])['elements']}


def registry(block, ident):
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', block)
    declarations = dict(zip(parts[1::2], parts[2::2], strict=True))
    body = declarations.get(f'QQTMapElem{ident}'.encode(), b'')
    if re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', body) != [str(ident).encode()]:
        raise ValueError('Map element does not select the declared native art family')


def native_sources(selected, *, independently_registered=False):
    index = (SOURCE / 'object.idx').read_bytes()
    package = (SOURCE / 'object.pkg').read_bytes()
    entries = {key(r['path']): r for r in READER.parse_index(index, len(package))['entries']}
    source_rows = catalog()
    aliases = Counter(row.get('dimgSha256') for row in source_rows.values())
    placements = defaultdict(list)
    selected = set(selected)
    with ZipFile(SOURCE_ARCHIVE) as archive:
        if archive.read(MAP_PREFIX.removesuffix('map/') + 'data/object.idx') != index:
            raise ValueError('Pinned native index differs from the source archive')
        registry_source = archive.read(MOTION['ARCHIVE_MEMBER'])
        for path in sorted(MAPS.glob('*.json')):
            data = read(path)
            related = []
            for layer in data['layers']:
                counts = Counter(layer['values'])
                for ident in selected & {abs(x) for x in counts}:
                    related.append((ident, layer['index'], counts[ident], counts[-ident]))
            if not related:
                continue
            source_name = path.stem + '.map'
            if digest(archive.read(MAP_PREFIX + source_name)) != data['source']['sha256']:
                raise ValueError(f'Map placement data differs from the pinned {source_name}')
            for ident, layer, count, signed in related:
                placements[ident].append({'map': source_name, 'layer': layer, 'count': count, 'signed': signed,
                                          'sha256': data['source']['sha256']})
    for ident in sorted(selected):
        try:
            row = source_rows[ident]
            registry(registry_source, ident)
            uses = placements[ident]
            if {use['map'] for use in uses} != {use['file'] for use in row['usedByMaps']}:
                raise ValueError('Placement files do not agree with the retained index')
            if not uses or any(use['layer'] not in (0, 1) for use in uses):
                raise ValueError('The object does not occupy a supported non-terrain layer')
            path = key(row['candidatePath'])
            entry = entries[path]
            if not path.endswith('_stand.img') or (not independently_registered and aliases[row.get('dimgSha256')] != 1):
                raise ValueError('Path is not a unique standing resource')
            raw, compressed = READER.unpack_resource(package, entry)
            meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
            frame, = meta['frames']
            if (meta['version'], meta['directions'], meta['frameInfoSize'], meta['trailingByteLength'],
                frame['pixelMode'], frame['pixelDataOffset'], frame['empty']) != (65536, 1, 24, 0, 3, 68, False):
                raise ValueError('Unsupported source envelope')
            if (digest(raw), compressed) != (row['dimgSha256'], row['compressedStreamSha256']):
                raise ValueError('Standing data differs from the pinned frame')
            decoded = CODEC['decode_native_frame'](raw, frame)
            opacity = decoded.getchannel('A')
            if opacity.getextrema() != (0, 255):
                raise ValueError('Opaque or degenerate layer source')
            art = row['runtimeOriginalArt']
            approval = {'file': art['provenanceRecord'], 'sha256': art['provenanceSha256']}
            checked(approval)
            master = {'file': art['file'], 'sha256': art['sha256']}
            checked(master)
            extra = sorted(p for p in entries if p != path and p.startswith(path.removesuffix('_stand.img') + '_'))
            item = {'elementId': ident, 'nativePath': entry['path'].replace('\\', '/'), 'sourceSha256': digest(raw),
                    'sourceLength': len(raw), 'headerHex': raw[:68].hex(), 'nativeOffset': frame['frameOffset'],
                    'nativeSize': list(decoded.size), 'sourceAlpha': coverage(opacity), 'mapUses': uses,
                    'mapElementOffset': row['mapElemOffsetRaw'], 'otherSourceStates': extra, 'originalArtwork': master,
                    'originalProvenance': approval}
            yield (ident, item, None)
        except (TypeError, KeyError, ValueError, FileNotFoundError) as error:
            yield (ident, None, str(error))


def render(source):
    header = bytes.fromhex(source['headerHex'])
    blank = header + bytes(source['sourceLength'] - len(header))
    checked(source['originalProvenance'])
    with Image.open(checked(source['originalArtwork'])) as art:
        registered, transform = MOTION['registration'](art, {'index': 0, **source})
    native, _, [(frame, decoded)] = CODEC['replace_frames'](blank, {0: registered})
    actual = coverage(decoded.getchannel('A'))
    for old, new in zip(source['sourceAlpha'], actual, strict=True):
        if (not new['box'] or max(abs(a - b) for a, b in zip(old['box'], new['box'], strict=True)) > 1
                or abs(new['pixels'] / old['pixels'] - 1) > 0.12):
            raise ValueError('Encoded original art differs in bounds or transparent coverage')
    if native[:len(header)] != header or frame['frameOffset'] != source['nativeOffset']:
        raise ValueError('DIMG framing changed')
    return native, decoded, {'elementId': source['elementId'], 'registration': transform, 'decodedAlpha': actual}


def capture(ids):
    objects = []
    for ident, row, error in native_sources(ids):
        if error:
            raise ValueError(f'{ident}: {error}')
        render(row)
        objects.append(row)
    return {'schemaVersion': 1, 'items': objects}


def export(geometry, check):
    items = []
    metrics = []
    items_count = len(geometry['items'])
    board = Image.new('RGB', (756, 138 * ((items_count + 5) // 6)), '#2b413b')
    text = ImageDraw.Draw(board)
    for i, row in enumerate(geometry['items']):
        payload, picture, stat = render(row)
        folder = HERE / str(row['elementId'])
        file = MOTION['persist'](folder / Path(row['nativePath']).name, payload, check)
        png = MOTION['persist_png'](folder / 'native-00.png', picture, check)
        items.append({'elementId': row['elementId'], 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
                      **file, 'frames': [{'index': 0, **png}]})
        metrics.append(stat)
        x, y = (i % 6) * 126, (i // 6) * 138
        text.text((x + 7, y + 5), str(row['elementId']), fill='#f5eac5')
        thumb = picture.copy()
        thumb.thumbnail((112, 109), Image.Resampling.LANCZOS)
        board.paste(thumb, (x + (126 - thumb.width) // 2, y + 130 - thumb.height), thumb)
    sheet = MOTION['persist_png'](HERE / 'native-contact.png', board, check)
    MOTION['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': evidence(GEOMETRY),
                           'preview': sheet, 'items': items, 'nativeRuntimeVerified': False,
                           'userVisualAccepted': False}, check)
    MOTION['persist_json'](HERE / 'render-evidence.json', {'items': metrics}, check)
    print(f'Verified {items_count} original map standing resources against exact native DIMG windows.')


def verify_live_maps(geometry, client):
    maps = {entry['map']: entry['sha256'] for item in geometry['items'] for entry in item['mapUses']}
    for name, sha in maps.items():
        if digest((client / 'map' / name).read_bytes()) != sha:
            raise ValueError(f'Actual map placement file changed: {name}')
    print(f'Verified {len(maps)} unchanged native map placement files.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', type=int, nargs='+')
    parser.add_argument('--scan', type=int, nargs='+')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    args = parser.parse_args()
    if args.scan:
        for ident, row, error in native_sources(args.scan):
            if not error:
                try:
                    render(row)
                except ValueError as mismatch:
                    error = str(mismatch)
            print(json.dumps({'elementId': ident, 'error': error}))
    else:
        if args.capture:
            MOTION['persist_json'](GEOMETRY, capture(args.capture), args.check)
        geometry = read(GEOMETRY)
        if args.verify_source and capture(x['elementId'] for x in geometry['items']) != geometry:
            raise ValueError('Original native geometry or map placements differ')
        if args.verify_client_maps:
            verify_live_maps(geometry, args.verify_client_maps)
        export(geometry, args.check)
