"""Register original town pedestals, snow figures and a mine chest in native standing slots."""

import argparse
from collections import Counter
import re
import runpy
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, DATA, CODEC, READER = (M[key] for key in ('ROOT', 'SOURCE', 'CODEC', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
PLACEMENT_MAPS = ROOT / 'references/qqtang-map-data/maps'
ARCHIVE_ROOT = 'QQTang-Local/runtime/client-patched/'
# Exact counts of source maps, their occupied cells, and the known additional native state.
SELECTION = {
    3014: (19, 335, 'die'),
    3015: (23, 541, 'die'),
    3017: (18, 214, 'die'),
    2004: (22, 45, 'trigger'),
    2005: (22, 43, 'trigger'),
    2011: (22, 44, 'trigger'),
    4027: (20, 381, 'die'),
}


def normalized(path):
    return path.replace('\\', '/').lower()


def indexed(data_folder):
    package = (data_folder / 'object.pkg').read_bytes()
    index = (data_folder / 'object.idx').read_bytes()
    rows = {normalized(entry['path']): entry for entry in READER.parse_index(index, len(package))['entries']}
    return package, index, rows


def placements(archive):
    uses = {scene: [] for scene in SELECTION}
    for path in sorted(PLACEMENT_MAPS.glob('*.json')):
        map_file = M['load'](path)
        for layer in map_file['layers']:
            counter = Counter(layer['values'])
            for element in uses:
                if counter[-element] or (counter[element] and layer['index'] != 1):
                    raise ValueError(f'Map placement meaning differs for {element} in {path.name}')
                if not counter[element]:
                    continue
                source_path = f'map/{path.stem}.map'
                sha = M['hash_bytes'](archive.read(ARCHIVE_ROOT + source_path))
                if sha != map_file['source']['sha256']:
                    raise ValueError(f'Retained map extraction differs from the pinned input: {source_path}')
                uses[element].append({'file': source_path, 'sha256': sha, 'layer': 1, 'cells': counter[element]})
    return uses


def capture():
    package, index, native = indexed(DATA)
    table = {row['elementId']: row for row in M['load'](M['INDEX'])['elements']}
    with ZipFile(DATA / 'QQTang-Local-v1.3.4.zip') as archive:
        if index != archive.read(ARCHIVE_ROOT + 'data/object.idx'):
            raise ValueError('Pinned package index differs from the archive')
        registry = archive.read(M['ARCHIVE_MEMBER'])
        uses = placements(archive)
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(parts[1::2], parts[2::2], strict=True))
    items = []
    for element, (map_count, cell_count, state) in SELECTION.items():
        row = table[element]
        role = classes[f'QQTMapElem{element}'.encode()]
        role_id = re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', role)
        role_offset = re.findall(rb'(?m)^\s*offset\s*=\s*\((-?\d+),\s*(-?\d+)\)', role)
        if (role_id != [str(element).encode()] or role_offset != [tuple(str(n).encode() for n in row['mapElemOffsetRaw'])]
                or row['footprintCells'] != [1, 1] or row['gridAttr'] != [0]):
            raise ValueError(f'Fixed map-element geometry changed: {element}')
        if (len(uses[element]) != map_count or sum(m['cells'] for m in uses[element]) != cell_count
                or row['usedByMapCount'] != map_count
                or {m['file'][4:] for m in uses[element]} != {m['file'] for m in row['usedByMaps']}):
            raise ValueError(f'Map usage differs from the declared scope: {element}')
        key = normalized(row['candidatePath'])
        prefix = key.removesuffix('_stand.img') + '_'
        extra = prefix + state + '.img'
        if {name for name in native if name.startswith(prefix)} != {key, extra}:
            raise ValueError(f'Unexpected draw states on map element {element}')
        entry = native[key]
        if [name for name, candidate in native.items() if candidate['packageOffset'] == entry['packageOffset']] != [key]:
            raise ValueError(f'Stand resource uses an unverified archive pointer alias: {key}')
        original, compressed = READER.unpack_resource(package, entry)
        info, _ = CODEC['inspect_native'](original, metadata_only=True)
        slot, = info['frames']
        if (not info['strictDeclaredStructureAccepted'] or info['directions'] != 1 or info['trailingByteLength']
                or slot['pixelMode'] != 3 or slot['empty'] or slot['frameOffset'] != [0, 0]
                or row['dimgSha256'] != M['hash_bytes'](original) or row['compressedStreamSha256'] != compressed):
            raise ValueError(f'DIMG framing differs on map element {element}')
        other_raw, _ = READER.unpack_resource(package, native[extra])
        other, _ = CODEC['inspect_native'](other_raw, metadata_only=True)
        decoded = CODEC['decode_native_frame'](original, slot)
        paint = row['runtimeOriginalArt']
        art = M['evidence'](ROOT / paint['file'])
        provenance = M['evidence'](ROOT / paint['provenanceRecord'])
        if (art['sha256'], provenance['sha256']) != (paint['sha256'], paint['provenanceSha256']):
            raise ValueError(f'Original map art provenance changed: {element}')
        generation = [M['evidence'](ROOT / name) for name in paint['generationRecords']]
        offset = slot['pixelDataOffset']
        items.append({'elementId': element, 'nativePath': entry['path'].replace('\\', '/'),
                      'nativeOffset': slot['frameOffset'], 'mapElementOffset': row['mapElemOffsetRaw'],
                      'sourceSha256': row['dimgSha256'], 'compressedSourceSha256': compressed,
                      'sourceLength': len(original), 'frameHeaderHex': original[:offset].hex(),
                      'nativeSize': list(decoded.size), 'sourceAlpha': M['coverage'](decoded.getchannel('A')),
                      'placementMaps': uses[element], 'originalArtwork': art, 'originalProvenance': provenance,
                      'generationRecords': generation, 'pendingState': {'nativePath': native[extra]['path'].replace('\\', '/'),
                          'sourceSha256': M['hash_bytes'](other_raw), 'declaredFrames': other['frameCount']}})
    return {'schemaVersion': 1, 'sourcePackageSha256': M['hash_bytes'](package), 'sourceIndexSha256': M['hash_bytes'](index),
            'registry': {'archiveMember': M['ARCHIVE_MEMBER'], 'sha256': M['hash_bytes'](registry)}, 'items': items}


def verify_client(source, client):
    data, _, indexed_entries = indexed(client / 'data')
    maps = {entry['file']: entry['sha256'] for item in source['items'] for entry in item['placementMaps']}
    for item in source['items']:
        for row in (item, item['pendingState']):
            path = row['nativePath']
            packed, _ = READER.unpack_resource(data, indexed_entries[normalized(path)])
            if M['hash_bytes'](packed) != row['sourceSha256'] or (client / path).exists():
                raise ValueError(f'Client art is already changed or shadowed: {path}')
    for relative, expected in maps.items():
        if M['hash_bytes']((client / relative).read_bytes()) != expected:
            raise ValueError(f'Installed placement map differs: {relative}')
    print(f'Checked all selected native source paths and {len(maps)} actual unmodified map files.')


def render(row, check):
    size = tuple(row['nativeSize'])
    inputs = (row['originalProvenance'], *row['generationRecords'])
    for entry in inputs:
        M['checked'](entry)
    with Image.open(M['checked'](row['originalArtwork'])) as source:
        if source.mode != 'RGBA' or source.size != tuple(4 * dim for dim in size):
            raise ValueError('Expected a 4× same-element authored RGBA still')
        crop = source.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
        art = source.crop(crop).convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    header = bytes.fromhex(row['frameHeaderHex'])
    snapshot = header + bytes(row['sourceLength'] - len(header))
    encoded, _, decoded = CODEC['replace_frames'](snapshot, {0: art})
    (slot, png), = decoded
    actual = M['coverage'](png.getchannel('A'))
    if slot['frameOffset'] != row['nativeOffset'] or encoded[:len(header)] != header:
        raise ValueError('The original native frame headers changed')
    edge, area = 0, 0.0
    for before, after in zip(row['sourceAlpha'], actual, strict=True):
        edge = max(edge, *(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)))
        area = max(area, abs(after['pixels'] / before['pixels'] - 1))
    if edge > 1 or area > 0.12:
        raise ValueError(f'Artwork does not fit native support on element {row["elementId"]}: {edge}px, {area:.2%}')
    folder = HERE / str(row['elementId'])
    dimg = M['persist'](folder / Path(row['nativePath']).name, encoded, check)
    image = M['persist_png'](folder / 'native-00.png', png, check)
    item = {'elementId': row['elementId'], 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
            **dimg, 'frames': [{'index': 0, **image}]}
    return item, {'crop4x': list(crop), 'alpha': actual, 'maxBoundsDeltaPx': edge, 'maxAreaDelta': round(area, 6)}, png


def export(source, check):
    board = Image.new('RGBA', (760, 206), '#293d3a')
    labels = ImageDraw.Draw(board)
    items, measurements = [], []
    maps = set()
    for index, row in enumerate(source['items']):
        item, evidence, native = render(row, check)
        x, y = 6 + index % 4 * 190, 6 + index // 4 * 102
        labels.text((x, y), str(row['elementId']), fill='#ffe5ad')
        for column, background in ((0, '#efe4c9'), (1, '#1c2f36')):
            left = x + 91 * column
            labels.rectangle((left, y + 18, left + 82, y + 93), fill=background)
            board.alpha_composite(native, (left + (82 - native.width) // 2, y + 91 - native.height))
        items.append(item)
        measurements.append({'elementId': row['elementId'], **evidence})
        maps.update(entry['file'] for entry in row['placementMaps'])
    preview = M['persist_png'](HERE / 'native-contact.png', board.convert('RGB'), check)
    M['persist_json'](HERE / 'render-evidence.json', {'nativeScaleContact': preview, 'items': measurements}, check)
    M['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY), 'items': items,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    positions = sum(entry['cells'] for row in source['items'] for entry in row['placementMaps'])
    print(f'Verified {len(items)} original native standing images across {len(maps)} maps and {positions} placements.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(), GEOMETRY.exists())
    source = M['load'](GEOMETRY)
    if args.verify_source and capture() != source:
        raise ValueError('Pinned source geometry differs')
    if args.verify_client is not None:
        verify_client(source, args.verify_client.resolve(strict=True))
    export(source, args.check)
