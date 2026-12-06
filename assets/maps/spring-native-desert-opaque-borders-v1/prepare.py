"""Build the original opaque cliff and path borders for two adventure maps."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, SOURCE, CODEC, READER = (M[key] for key in ('ROOT', 'SOURCE', 'CODEC', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
LAYOUTS = ROOT / 'references/qqtang-map-data/maps'
PREFIX = 'QQTang-Local/runtime/client-patched/'
FROST = HERE.parent / 'spring-native-production-ground-v1/2039/native-00.png'
LAYOUT_NAMES = ('pve02_8', 'pve03_8')
IDS = (1115, 1116, 1117, 1118, 1119, 1121, 1122, 1123, 1124, 1125, 1127,
       1128, 1129, 1130, 1133, 1135, 1136, 1137, 1138, 1140, 1141)
CELL = 40
JOIN_DEPTH = 4
SOURCE_JOIN_MAX = 16


def read_layouts(archive, catalog):
    maps = []
    contacts = Counter()
    for name in LAYOUT_NAMES:
        path = LAYOUTS / f'{name}.json'
        data = M['load'](path)
        width, height = (data['header'][axis] for axis in ('width', 'height'))
        layer, = (row['values'] for row in data['layers'] if row['index'] == 1)
        native_path, sha = f'map/{name}.map', data['source']['sha256']
        if len(layer) != width * height or M['hash_bytes'](archive.read(PREFIX + native_path)) != sha:
            raise ValueError(f'Source map geometry differs at {name}')
        anchors, occupied = [], {}
        for index, ident in enumerate(layer):
            if ident not in IDS:
                continue
            x, y = index % width, index // width
            fw, fh = catalog[ident]['footprintCells']
            if x + fw > width or y + fh > height:
                raise ValueError(f'Standing piece extends past {name}: {ident} at {x},{y}')
            for dy in range(fh):
                for dx in range(fw):
                    xx, yy = x + dx, y + dy
                    expected = -ident if dx or dy else ident
                    if layer[yy * width + xx] != expected or (xx, yy) in occupied:
                        raise ValueError(f'Invalid signed cell in {name}: {ident} at {xx},{yy}')
                    occupied[xx, yy] = (index, ident, dx, dy)
            anchors.append([ident, x, y])
        if sum(abs(ident) in IDS for ident in layer) != len(occupied):
            raise ValueError(f'Orphaned occupied terrain cell in {name}')
        for (x, y), (index, ident, dx, dy) in occupied.items():
            for side, neighbor in (('right', (x + 1, y)), ('down', (x, y + 1))):
                adjacent = occupied.get(neighbor)
                if adjacent and adjacent[0] != index:
                    contacts[side, ident, dx, dy, *adjacent[1:]] += 1
        maps.append({'nativePath': native_path, 'sha256': sha, 'layout': M['evidence'](path),
                     'size': [width, height], 'anchors': anchors, 'occupiedCellCount': len(occupied)})
    return maps, contacts


def edge_pairs(contact):
    side, left, lx, ly, right, rx, ry = contact
    for offset in range(CELL):
        if side == 'right':
            yield (left, (lx + 1) * CELL - 1, ly * CELL + offset, -1, 0), (right, rx * CELL, ry * CELL + offset, 1, 0)
        else:
            yield (left, lx * CELL + offset, (ly + 1) * CELL - 1, 0, -1), (right, rx * CELL + offset, ry * CELL, 0, 1)


def capture():
    catalog = {row['elementId']: row for row in M['load'](M['INDEX'])['elements']}
    package, index = ((SOURCE / f'object.{extension}').read_bytes() for extension in ('pkg', 'idx'))
    entries = READER.parse_index(index, len(package))['entries']
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        registry = archive.read(M['ARCHIVE_MEMBER'])
        maps, contacts = read_layouts(archive, catalog)
    classes = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(classes[1::2], classes[2::2], strict=True))
    items, stock = [], {}
    for ident in IDS:
        row = catalog[ident]
        slot = entries[row['packageEntry']['ordinal']]
        native = slot['path'].replace('\\', '/')
        raw, compressed = READER.unpack_resource(package, slot)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        frame, = metadata['frames']
        picture = CODEC['decode_native_frame'](raw, frame)
        size = [cell_count * CELL for cell_count in row['footprintCells']]
        uses = {item['nativePath'][4:] for item in maps if any(anchor[0] == ident for anchor in item['anchors'])}
        namespace = classes[f'QQTMapElem{ident}'.encode()]
        if (re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', namespace) != [str(ident).encode()]
                or not uses or uses != {item['file'] for item in row['usedByMaps']}
                or native != row['candidatePath'].replace('\\', '/')
                or row['mapElemOffsetRaw'] != [0, 0] or frame['frameOffset'] != [0, 0]
                or list(picture.size) != size or picture.getchannel('A').getextrema() != (255, 255)
                or metadata['version'] != 65536 or metadata['directions'] != 1
                or metadata['trailingByteLength'] or frame['pixelMode'] != 3 or frame['pixelDataOffset'] != 68
                or row['dimgSha256'] != M['hash_bytes'](raw) or row['compressedStreamSha256'] != compressed):
            raise ValueError(f'Standing terrain contract differs at {ident}')
        art = row['runtimeOriginalArt']
        stock[ident] = picture.load()
        items.append({'elementId': ident, 'nativePath': native, 'sourceSha256': row['dimgSha256'],
                      'header': raw[:68].hex(), 'length': len(raw), 'nativeSize': size,
                      'footprintCells': row['footprintCells'], 'mapElementOffset': row['mapElemOffsetRaw'],
                      'ownedPaint': {'file': art['file'], 'sha256': art['sha256']},
                      'provenance': {'file': art['provenanceRecord'], 'sha256': art['provenanceSha256']}})
    seams = []
    for edge, count in sorted(contacts.items()):
        delta = sum(sum(abs(m - n) for m, n in zip(stock[a][x, y][:3], stock[b][u, v][:3], strict=True))
                    for (a, x, y, _, _), (b, u, v, _, _) in edge_pairs(edge))
        seams.append({'sections': list(edge), 'count': count, 'sourceRgbDeltaSum': delta,
                      'joined': delta <= SOURCE_JOIN_MAX * CELL * 3})
    return {'schemaVersion': 1, 'sourceIndexSha256': M['hash_bytes'](index),
            'registry': {'archiveMember': M['ARCHIVE_MEMBER'], 'sha256': M['hash_bytes'](registry)},
            'opaqueFrostSupport': M['evidence'](FROST), 'maps': maps, 'contacts': seams, 'items': items}


def owned_tile(row, frost):
    M['checked'](row['provenance'])
    size = tuple(row['nativeSize'])
    with Image.open(M['checked'](row['ownedPaint'])) as original:
        if original.mode != 'RGBA' or original.size != (4 * size[0], 4 * size[1]):
            raise ValueError(f'Expected original 4× painting at {row["elementId"]}')
        paint = original.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    backing = Image.new('RGBA', size)
    for y in range(0, size[1], CELL):
        for x in range(0, size[0], CELL):
            backing.paste(frost, (x, y))
    backing.alpha_composite(paint)
    return backing


def join_edges(tiles, joins):
    neighbors = defaultdict(set)
    directions = defaultdict(set)
    for edge in joins:
        for a, b in edge_pairs(edge):
            directions[a[:3]].add(a[3:])
            directions[b[:3]].add(b[3:])
            neighbors[a[:3]].add(b[:3])
            neighbors[b[:3]].add(a[:3])
    pixels = {ident: picture.load() for ident, picture in tiles.items()}
    blends = defaultdict(list)
    visited = set()
    for start in sorted(neighbors):
        if start in visited:
            continue
        pending, component = [start], []
        visited.add(start)
        while pending:
            point = pending.pop()
            component.append(point)
            for neighbor in neighbors[point] - visited:
                pending.append(neighbor)
                visited.add(neighbor)
        swatches = [pixels[ident][x + dx, y + dy]
                    for ident, x, y in component for dx, dy in sorted(directions[ident, x, y])]
        count = len(swatches)
        color = tuple((sum(channel) + count // 2) // count for channel in zip(*swatches, strict=True))
        for ident, x, y in component:
            blends[ident, x, y].append((JOIN_DEPTH, color))
            for dx, dy in sorted(directions[ident, x, y]):
                for distance in range(1, JOIN_DEPTH):
                    target = (ident, x + dx * distance, y + dy * distance)
                    if target not in neighbors:
                        blends[target].append((JOIN_DEPTH - distance, color))
    for (ident, x, y), weights in blends.items():
        base = pixels[ident][x, y]
        amount = max(weight for weight, _ in weights)
        total = sum(weight for weight, _ in weights)
        pixels[ident][x, y] = tuple(
            (value * (JOIN_DEPTH - amount) * total
             + amount * sum(weight * color[i] for weight, color in weights) + JOIN_DEPTH * total // 2)
            // (JOIN_DEPTH * total) for i, value in enumerate(base))


def contact_sheet(tiles):
    strips = ((1115, 1119, 1122, 1124, 1125, 1127, 1129, 1130, 1133, 1140),
              (1116, 1117, 1118, 1121, 1123, 1138), (1128, 1137, 1135), (1136, 1141))
    margin, header = 16, 18
    width = max(sum(tiles[ident].width + margin for ident in strip) for strip in strips) + margin
    height = sum(max(tiles[ident].height for ident in strip) + header + margin for strip in strips) + margin
    preview = Image.new('RGB', (width, height), '#223638')
    labels = ImageDraw.Draw(preview)
    y = margin
    for strip in strips:
        x = margin
        for ident in strip:
            image = tiles[ident]
            labels.text((x, y), str(ident), fill='#f4ead4')
            preview.paste(image.convert('RGB'), (x, y + header))
            x += image.width + margin
        y += max(tiles[ident].height for ident in strip) + header + margin
    return preview


def map_preview(record, tiles, frost):
    M['checked'](record['layout'])
    width, height = (count * CELL for count in record['size'])
    preview = Image.new('RGB', (width, height))
    frost = frost.convert('RGB')
    for y in range(0, height, CELL):
        for x in range(0, width, CELL):
            preview.paste(frost, (x, y))
    for ident, x, y in record['anchors']:
        preview.paste(tiles[ident].convert('RGB'), (x * CELL, y * CELL))
    return preview


def export(data, check):
    with Image.open(M['checked'](data['opaqueFrostSupport'])) as image:
        frost = image.copy()
    if frost.mode != 'RGBA' or frost.size != (CELL, CELL) or frost.getchannel('A').getextrema() != (255, 255):
        raise ValueError('Expected opaque original frost support')
    tiles = {row['elementId']: owned_tile(row, frost) for row in data['items']}
    joins = [edge['sections'] for edge in data['contacts'] if edge['joined']]
    join_edges(tiles, joins)
    results, encoded = [], {}
    for row in data['items']:
        ident = row['elementId']
        header = bytes.fromhex(row['header'])
        template = header + bytes(row['length'] - len(header))
        result, _, [(_, decoded)] = CODEC['replace_frames'](template, {0: tiles[ident]})
        if (result[:68] != header or len(result) != row['length'] or list(decoded.size) != row['nativeSize']
                or decoded.getchannel('A').getextrema() != (255, 255)):
            raise ValueError(f'Encoded terrain contract differs at {ident}')
        native = row['nativePath']
        out = HERE / str(ident)
        img = M['persist'](out / Path(native).name, result, check)
        png = M['persist_png'](out / 'native-00.png', decoded, check)
        results.append({'elementId': ident, 'nativePath': native, 'sourceSha256': row['sourceSha256'],
                        **img, 'frames': [{'index': 0, **png}]})
        encoded[ident] = decoded
    pixels = {ident: image.load() for ident, image in encoded.items()}
    for edge in joins:
        if any(pixels[a][x, y] != pixels[b][u, v] for (a, x, y, _, _), (b, u, v, _, _) in edge_pairs(edge)):
            raise ValueError(f'Encoded edge no longer joins: {edge}')
    sheet = M['persist_png'](HERE / 'native-contact.png', contact_sheet(encoded), check)
    map_views = [M['persist_png'](HERE / f'{Path(row["nativePath"]).stem}-native.png',
                                  map_preview(row, encoded, frost), check) for row in data['maps']]
    manifest = {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                'preview': sheet, 'mapPreviews': map_views, 'items': results}
    M['persist_json'](HERE / 'manifest.json', manifest, check)
    print(f'Verified {len(results)} opaque original terrains, {sum(len(row["anchors"]) for row in data["maps"])} '
          f'signed anchors and {sum(row["count"] for row in data["contacts"])} real neighboring cell sections '
          f'({sum(row["count"] for row in data["contacts"] if row["joined"])} verified joins).')
    return manifest


def verify_client(path, data, manifest):
    for record in data['maps']:
        if M['hash_bytes']((path / record['nativePath']).read_bytes()) != record['sha256']:
            raise ValueError(f'Actual map differs: {record["nativePath"]}')
    package = (path / 'data/object.pkg').read_bytes()
    entries = READER.parse_index((path / 'data/object.idx').read_bytes(), len(package))['entries']
    entries = {entry['path'].replace('\\', '/').lower(): entry for entry in entries}
    for record in manifest['items']:
        name = record['nativePath']
        raw, _ = READER.unpack_resource(package, entries[name.lower()])
        if (path / name).exists() or M['hash_bytes'](raw) not in (record['sourceSha256'], record['sha256']):
            raise ValueError(f'Actual package ownership differs: {name}')
    print(f'Verified {len(manifest["items"])} stock or exact generated package entries with no loose shadow.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', action='store_true')
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--verify-source', action='store_true')
    cli.add_argument('--verify-client', type=Path)
    args = cli.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(), args.check)
    geometry = M['load'](GEOMETRY)
    if args.verify_source and capture() != geometry:
        raise ValueError('Pinned source geometry differs')
    manifest = export(geometry, args.check)
    if args.verify_client:
        verify_client(args.verify_client, geometry, manifest)
