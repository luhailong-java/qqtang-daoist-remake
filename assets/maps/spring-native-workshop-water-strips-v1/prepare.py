"""Compose the original workshop waterways at the two exact native join points."""

import argparse
from pathlib import Path
import re
import runpy
from statistics import median_low
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, SOURCE, CODEC, READER = (M[name] for name in ('ROOT', 'SOURCE', 'CODEC', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
WATER_BASE = HERE.parent / 'spring-native-mine-practice-floor-v1/15001/native-00.png'
MAPS = ROOT / 'references/qqtang-map-data/maps'
WIDTHS = {13054: 600, 13079: 400}
PLACEMENTS = [(13054, 0), (13054, 600), (13079, 1200)]


def source_geometry():
    catalog = {row['elementId']: row for row in M['load'](M['INDEX'])['elements']}
    package = (SOURCE / 'object.pkg').read_bytes()
    index = (SOURCE / 'object.idx').read_bytes()
    entries = {row['path'].lower(): row for row in READER.parse_index(index, len(package))['entries']}
    maps, items = [], []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        if archive.read(PREFIX + 'data/object.idx') != index:
            raise ValueError('The native workshop source index changed')
        registry = archive.read(M['ARCHIVE_MEMBER'])
        parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
        classes = dict(zip(parts[1::2], parts[2::2], strict=True))
        for number in range(12, 16):
            stem = f'pve{number}_8'
            map_path = f'map/{stem}.map'
            raster = M['load'](MAPS / f'{stem}.json')
            sha = M['hash_bytes'](archive.read(PREFIX + map_path))
            if sha != raster['source']['sha256'] or raster['header']['width'] != 40:
                raise ValueError(f'The native map source differs: {map_path}')
            row = []
            for element, x in PLACEMENTS:
                row.extend([element] + [-element] * (WIDTHS[element] // 40 - 1))
            obstacle, = [layer['values'] for layer in raster['layers'] if layer['index'] == 1]
            remaining_cells = obstacle[40:] + [value for layer in raster['layers']
                                               if layer['index'] != 1 for value in layer['values']]
            if obstacle[:40] != row or any(abs(value) in WIDTHS for value in remaining_cells):
                raise ValueError(f'Workshop water positions or signed cells differ: {map_path}')
            maps.append({'nativePath': map_path, 'sourceSha256': sha, 'layer': 1,
                         'placements': [{'elementId': element, 'originPx': [x, 0]} for element, x in PLACEMENTS]})
        for element, width in WIDTHS.items():
            item = catalog[element]
            path = item['candidatePath'].replace('\\', '/')
            symbol = f'QQTMapElem{element}'.encode()
            source_ids = re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', classes[symbol])
            if (source_ids != [str(element).encode()] or item['footprintCells'] != [width // 40, 1]
                    or item['mapElemOffsetRaw'] != [0, 0]
                    or {m['file'] for m in item['usedByMaps']} != {m['nativePath'][4:] for m in maps}):
                raise ValueError(f'Workshop water registry or map assignment changed: {element}')
            raw, compressed = READER.unpack_resource(package, entries[item['candidatePath'].lower()])
            meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
            frame, = meta['frames']
            decoded = CODEC['decode_native_frame'](raw, frame)
            if (decoded.size != (width, 40) or meta['declaredCanvas'] != [width, 40]
                    or decoded.getchannel('A').getextrema() != (255, 255) or meta['directions'] != 1
                    or meta['version'] != 65536 or meta['frameInfoSize'] != 24 or meta['trailingByteLength']
                    or not meta['strictDeclaredStructureAccepted'] or frame['frameOffset'] != [0, 0]
                    or frame['pixelMode'] != 3 or frame['pixelDataOffset'] != 68
                    or M['hash_bytes'](raw) != item['dimgSha256'] or compressed != item['compressedStreamSha256']):
                raise ValueError(f'Unexpected workshop water image envelope: {path}')
            art = item['runtimeOriginalArt']
            items.append({'elementId': element, 'nativePath': path, 'sourceSha256': M['hash_bytes'](raw),
                          'nativeSize': [width, 40], 'nativeOffset': frame['frameOffset'],
                          'headerHex': raw[:68].hex(), 'sourceLength': len(raw),
                          'artwork': {'file': art['file'], 'sha256': art['sha256']},
                          'provenance': {'file': art['provenanceRecord'], 'sha256': art['provenanceSha256']}})
    return {'schemaVersion': 1, 'sourceIndexSha256': M['hash_bytes'](index),
            'mapRegistrySha256': M['hash_bytes'](registry), 'maps': maps,
            'matte': M['evidence'](WATER_BASE), 'items': items}


def prepare_paint(row):
    M['checked'](row['provenance'])
    width, height = row['nativeSize']
    with Image.open(M['checked'](row['artwork'])) as paint:
        if paint.mode != 'RGBA' or paint.size != (width * 4, height * 4):
            raise ValueError(f'The owned 4× foam strip changed: {row["elementId"]}')
        image = paint.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
    alpha = image.getchannel('A')
    if any(alpha.getpixel((x, y)) for x in (0, width - 1) for y in range(height)):
        raise ValueError('Foam artwork enters a native seam column')
    return image


def shared_matte(record, strips):
    with Image.open(M['checked'](record)) as image:
        if image.mode != 'RGBA' or image.size != (40, 40) or image.getchannel('A').getextrema() != (255, 255):
            raise ValueError('The original installed water tile differs')
        tile = image.copy()
    result = tile.copy()
    for y in range(tile.height):
        native_row = [tile.getpixel((x, y)) for x in range(tile.width)]
        # Use the same painted water colors around both joins. Preserve the tile texture in
        # the clear gutters and leave the visible foam artwork itself unchanged.
        paint = [strip.getpixel((x, y)) for strip in strips
                 for x in (*range(14, 30), *range(strip.width - 30, strip.width - 14))]
        weight = sum(pixel[3] for pixel in paint)
        if not weight:
            raise ValueError(f'Foam art provides no row palette at native y={y}')
        delta = [(sum(pixel[c] * pixel[3] for pixel in paint) + weight // 2) // weight
                 - median_low(pixel[c] for pixel in native_row) for c in range(3)]
        for x, pixel in enumerate(native_row):
            rgb = tuple(max(0, min(255, a + b)) for a, b in zip(pixel[:3], delta, strict=True))
            result.putpixel((x, y), (*rgb, 255))
    if result.crop((0, 0, 1, 40)).tobytes() != result.crop((39, 0, 40, 40)).tobytes():
        raise ValueError('The installed water matte must tile horizontally')
    return result


def export(data, check):
    strips = [prepare_paint(row) for row in data['items']]
    matte = shared_matte(data['matte'], strips)
    decoded, items = {}, []
    for row, paint in zip(data['items'], strips, strict=True):
        base = Image.new('RGBA', paint.size)
        for x in range(0, base.width, 40):
            base.paste(matte, (x, 0))
        base.alpha_composite(paint)
        header = bytes.fromhex(row['headerHex'])
        template = header + bytes(row['sourceLength'] - len(header))
        native, _, [(frame, picture)] = CODEC['replace_frames'](template, {0: base})
        if (native[:68] != header or len(native) != row['sourceLength'] or picture.size != paint.size
                or frame['frameOffset'] != row['nativeOffset'] or picture.getchannel('A').getextrema() != (255, 255)):
            raise ValueError(f'Native framing or matte opacity changed at {row["elementId"]}')
        element = row['elementId']
        decoded[element] = picture
        folder = HERE / str(element)
        output = M['persist'](folder / Path(row['nativePath']).name, native, check)
        raster = M['persist_png'](folder / 'native-00.png', picture, check)
        items.append({'elementId': element, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
                      **output, 'frames': [{'index': 0, **raster}]})
    board = Image.new('RGBA', (1600, 40))
    for element, x in PLACEMENTS:
        board.paste(decoded[element], (x, 0))
    seams = [x for _, x in PLACEMENTS[1:]]
    for seam in seams:
        if board.crop((seam - 1, 0, seam, 40)).tobytes() != board.crop((seam, 0, seam + 1, 40)).tobytes():
            raise ValueError(f'Native water decoding changed the vertical boundary at x={seam}')
    preview = M['persist_png'](HERE / 'workshop-water-native-contact.png', board.convert('RGB'), check)
    M['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                     'items': items, 'preview': preview, 'verifiedJoinPositions': seams}, check)
    print(f'Verified 2 workshop waterways, {len(data["maps"]) * len(PLACEMENTS)} native placements and '
          f'{len(data["maps"]) * len(seams)} decoded 40-pixel joins.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, source_geometry(), args.check)
    geometry = M['load'](GEOMETRY)
    if args.verify_source and source_geometry() != geometry:
        raise ValueError('Pinned source geometry changed')
    if args.verify_client_maps:
        for row in geometry['maps']:
            actual = args.verify_client_maps / row['nativePath']
            if M['hash_bytes'](actual.read_bytes()) != row['sourceSha256']:
                raise ValueError(f'Actual workshop map differs: {actual}')
    export(geometry, args.check)
