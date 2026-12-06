"""Bind the original adventure cliff gates and snow shrub to their native standing slots."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
B = runpy.run_path(str(HERE.parent / 'spring-native-desert-opaque-borders-v1/prepare.py'))
G = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
M, ROOT, SOURCE, CODEC, READER = (B[key] for key in ('M', 'ROOT', 'SOURCE', 'CODEC', 'READER'))
CELL, JOIN_DEPTH = (B[key] for key in ('CELL', 'JOIN_DEPTH'))
GEOMETRY = HERE / 'source-geometry.json'
WALLS = (3121, 3122, 3120)
SHRUB = 2041
CLIFFS = 1124, 1130, 1137, 1140
NEIGHBORS = (*CLIFFS, 18027)
SUPPORT_MANIFESTS = (
    HERE.parent / 'spring-native-desert-opaque-borders-v1/manifest.json',
    HERE.parent / 'spring-native-production-ground-v1/manifest.json',
    ROOT / 'assets/native-client-maps/pve-v1/manifest.json',
)
MAX_OUTER_RGB_DELTA = 23


def supports(catalog):
    output = {}
    for path in SUPPORT_MANIFESTS:
        items = {G['key'](row['nativePath']): row for row in M['load'](path)['items']}
        for ident in (*NEIGHBORS, 2039):
            native = G['key'](catalog[ident]['candidatePath'])
            if native in items and str(ident) not in output:
                record = items[native]
                frame, = record['frames']
                output[str(ident)] = {'nativePath': record['nativePath'], 'installedSha256': record['sha256'],
                                 'frame': {key: frame[key] for key in ('file', 'sha256')}}
    if len(output) != len(NEIGHBORS) + 1:
        raise ValueError('An adjacent original artwork record is absent')
    return output


def layouts(archive, catalog):
    layouts = []
    contacts = Counter()
    targets = set(WALLS) | set(NEIGHBORS)
    for name in B['LAYOUT_NAMES']:
        path = B['LAYOUTS'] / (name + '.json')
        data = M['load'](path)
        width, height = (data['header'][axis] for axis in ('width', 'height'))
        cells, = [layer['values'] for layer in data['layers'] if layer['index'] == 1]
        native = f'map/{name}.map'
        sha = M['hash_bytes'](archive.read(B['PREFIX'] + native))
        if len(cells) != width * height or sha != data['source']['sha256']:
            raise ValueError(f'Incorrect original adventure layout: {name}')
        occupied = {}
        anchors = []
        for pos, ident in enumerate(cells):
            if ident not in targets and ident != SHRUB:
                continue
            x, y = pos % width, pos // width
            if ident in WALLS or ident == SHRUB:
                anchors.append([ident, x, y])
            fw, fh = catalog[ident]['footprintCells']
            if x + fw > width or y + fh > height:
                raise ValueError(f'Off-map anchor in {name}: {ident}')
            for dy in range(fh):
                for dx in range(fw):
                    expected = -ident if dx or dy else ident
                    xy = x + dx, y + dy
                    if xy in occupied or cells[xy[1] * width + xy[0]] != expected:
                        raise ValueError(f'Invalid original signed footprint in {name}: {ident}')
                    occupied[xy] = (ident, dx, dy)
        if sum(abs(item) in targets | {SHRUB} for item in cells) != len(occupied):
            raise ValueError(f'Orphaned signed footprint in {name}')
        strips = []
        for ident, x, y in anchors:
            if ident != WALLS[0]:
                continue
            if tuple(cells[y * width + x:y * width + x + 3]) != WALLS:
                raise ValueError(f'The original three-panel gate is fragmented in {name}')
            left = occupied[x - 1, y]
            right = occupied[x + 3, y]
            if left[0] not in NEIGHBORS or right[0] not in NEIGHBORS:
                raise ValueError(f'An original flank was not verified in {name}')
            strips.append({'anchor': [x, y], 'flanks': [list(left), list(right)]})
            for offset in (0, 1):
                for at in range(x - 1, x + 3):
                    a, b = occupied[at, y + offset], occupied[at + 1, y + offset]
                    contacts[('right', *a, *b)] += 1
        wall_count = sum(ident in WALLS for ident, _, _ in anchors)
        if wall_count != 3 * len(strips):
            raise ValueError(f'An original gate panel does not belong to a verified strip in {name}')
        layouts.append({'nativePath': native, 'sha256': sha, 'layout': M['evidence'](path),
                        'size': [width, height], 'anchors': anchors, 'strips': strips})
    return layouts, contacts


def native_record(catalog, ident, index, package, registry):
    row = catalog[ident]
    G['registry'](registry, ident)
    slot = index[row['packageEntry']['ordinal']]
    data, compressed = READER.unpack_resource(package, slot)
    info, _ = CODEC['inspect_native'](data, metadata_only=True)
    frame, = info['frames']
    pic = CODEC['decode_native_frame'](data, frame)
    expected = [side * CELL for side in row['footprintCells']]
    if (row['mapElemOffsetRaw'] != [0, 0] or frame['frameOffset'] != [0, 0]
            or slot['path'] != row['candidatePath'] or list(pic.size) != expected
            or pic.getchannel('A').getextrema() != (255, 255)
            or info['version'] != 65536 or info['directions'] != 1 or info['trailingByteLength']
            or frame['pixelMode'] != 3 or frame['pixelDataOffset'] != 68
            or M['hash_bytes'](data) != row['dimgSha256'] or compressed != row['compressedStreamSha256']):
        raise ValueError(f'Incorrect original cliff contract at {ident}')
    art = row['runtimeOriginalArt']
    return {'elementId': ident, 'nativePath': slot['path'].replace('\\', '/'),
            'sourceSha256': row['dimgSha256'], 'header': data[:68].hex(), 'length': len(data),
            'nativeSize': expected, 'nativeOffset': frame['frameOffset'], 'mapElementOffset': row['mapElemOffsetRaw'],
            'ownedPaint': {'file': art['file'], 'sha256': art['sha256']},
            'provenance': {'file': art['provenanceRecord'], 'sha256': art['provenanceSha256']}}, pic


def capture():
    catalog = G['catalog']()
    package = (SOURCE / 'object.pkg').read_bytes()
    index_bytes = (SOURCE / 'object.idx').read_bytes()
    index = READER.parse_index(index_bytes, len(package))['entries']
    with ZipFile(G['SOURCE_ARCHIVE']) as archive:
        registry = archive.read(M['ARCHIVE_MEMBER'])
        maps, edges = layouts(archive, catalog)
    items, stock = [], {}
    for ident in (*WALLS, *NEIGHBORS):
        row, pic = native_record(catalog, ident, index, package, registry)
        stock[ident] = pic.load()
        if ident in WALLS:
            usage = {Path(layout['nativePath']).name for layout in maps
                     if any(anchor[0] == ident for anchor in layout['anchors'])}
            if usage != {reference['file'] for reference in catalog[ident]['usedByMaps']}:
                raise ValueError(f'Gate placement coverage differs: {ident}')
            if row['nativeSize'] != [40, 80]:
                raise ValueError(f'Gate does not occupy one by two cells: {ident}')
            items.append(row)
    seams = []
    for edge, count in sorted(edges.items()):
        delta = rgb_delta(stock, edge)
        seams.append({'sections': list(edge), 'count': count, 'sourceRgbDeltaSum': delta})
    _, shrub, issue = next(G['native_sources']((SHRUB,)))
    if issue or {item['map'] for item in shrub['mapUses']} != {Path(row['nativePath']).name for row in maps}:
        raise ValueError(f'Unexpected shrub source registration: {issue}')
    return {'schemaVersion': 1, 'sourceIndexSha256': M['hash_bytes'](index_bytes),
            'registrySha256': M['hash_bytes'](registry), 'support': supports(catalog),
            'maps': maps, 'contacts': seams, 'items': items, 'shrub': shrub}


def rgb_delta(pixels, edge):
    return sum(sum(abs(m - n) for m, n in zip(pixels[a][x, y][:3], pixels[b][u, v][:3], strict=True))
               for (a, x, y, _, _), (b, u, v, _, _) in B['edge_pairs'](edge))


def join_external(tiles, fixed, contacts):
    references = defaultdict(list)
    for edge in contacts:
        for a, b in B['edge_pairs'](edge['sections']):
            if a[0] in fixed:
                a, b = b, a
            if b[0] in fixed:
                number, x, y, _, _ = b
                references[a].append(fixed[number].getpixel((x, y)))
    for (ident, x, y, dx, dy), colors in references.items():
        # One native gate tile serves several immutable flank drawings. Use the midpoint
        # of their color range so a frequent flank cannot dominate a rare placement.
        edge = tuple((min(channel) + max(channel) + 1) // 2 for channel in zip(*colors, strict=True))
        for distance in range(JOIN_DEPTH):
            u, v = x + dx * distance, y + dy * distance
            original = tiles[ident].getpixel((u, v))
            blend = tuple((a * distance + b * (JOIN_DEPTH - distance) + JOIN_DEPTH // 2) // JOIN_DEPTH
                          for a, b in zip(original, edge, strict=True))
            tiles[ident].putpixel((u, v), blend)


def shrub_art(row):
    M['checked'](row['originalProvenance'])
    with Image.open(M['checked'](row['originalArtwork'])) as owned:
        alpha = owned.getchannel('A')
        crop = alpha.point(lambda value: 255 if value >= 16 else 0).getbbox()
        width, height = row['nativeSize']
        paint = owned.crop(crop).convert('RGBa').resize((4 * width, 4 * height), Image.Resampling.LANCZOS)
    paint = paint.convert('RGBA')
    alpha = paint.getchannel('A')
    # Half a native pixel of foliage dilation restores the original peripheral coverage.
    strength = ImageFilter.MaxFilter(5)
    filled = Image.composite(paint.convert('RGB'), paint.convert('RGB').filter(strength),
                             alpha.point(lambda value: 255 if value >= 16 else 0)).convert('RGBA')
    filled.putalpha(alpha.filter(strength))
    return filled.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')


def encode(row, picture, check):
    ident = row['elementId']
    header = bytes.fromhex(row['header'])
    raw, _, [(frame, decoded)] = CODEC['replace_frames'](header + bytes(row['length'] - len(header)), {0: picture})
    if raw[:68] != header or len(raw) != row['length'] or frame['frameOffset'] != row['nativeOffset']:
        raise ValueError(f'Encoded cliff header, size or offset differs: {ident}')
    native = row['nativePath']
    target = HERE / str(ident)
    return {'elementId': ident, 'nativePath': native, 'sourceSha256': row['sourceSha256'],
            **M['persist'](target / Path(native).name, raw, check),
            'frames': [{'index': 0, **M['persist_png'](target / 'native-00.png', decoded, check)}]}, decoded


def preview(data, images, support):
    panel = Image.new('RGB', (640, 238), '#293d3b')
    labels = ImageDraw.Draw(panel)
    k = 0
    for layout in data['maps']:
        M['checked'](layout['layout'])
        for strip in layout['strips']:
            x, y = (k % 3) * 210 + 12, (k // 3) * 111 + 12
            labels.text((x, y), f'{Path(layout["nativePath"]).stem} {tuple(strip["anchor"])}', fill='#f4e8ce')
            for dx, (ident, tx, ty) in enumerate((strip['flanks'][0], *((ident, 0, 0) for ident in WALLS), strip['flanks'][1])):
                tile = (images | support)[ident].crop((tx * CELL, ty * CELL, (tx + 1) * CELL, (ty + 2) * CELL))
                panel.paste(tile.convert('RGB'), (x + dx * CELL, y + 18))
            k += 1
    x, y = 432, 125
    labels.text((x, y), '2041', fill='#f4e8ce')
    backdrop = Image.new('RGBA', (200, 80))
    for dy in range(0, backdrop.height, CELL):
        for dx in range(0, backdrop.width, CELL):
            backdrop.paste(support[2039], (dx, dy))
    for dx, dy in ((9, 32), (48, 12), (86, 33), (127, 20)):
        backdrop.alpha_composite(images[SHRUB], (dx, dy))
    panel.paste(backdrop.convert('RGB'), (x, y + 18))
    return panel


def export(data, check):
    fixed = {}
    for ident, record in data['support'].items():
        with Image.open(M['checked'](record['frame'])) as image:
            fixed[int(ident)] = image.copy()
    tiles = {row['elementId']: B['owned_tile'](row, fixed[2039]) for row in data['items']}
    internal = [edge['sections'] for edge in data['contacts'] if edge['sections'][1] in WALLS and edge['sections'][4] in WALLS]
    B['join_edges'](tiles, internal)
    join_external(tiles, fixed, data['contacts'])
    shrub = data['shrub']
    shrub_row = {**shrub, 'header': shrub['headerHex'], 'length': shrub['sourceLength']}
    tiles[SHRUB] = shrub_art(shrub)
    output, images = [], {}
    for row in (*data['items'], shrub_row):
        item, decoded = encode(row, tiles[row['elementId']], check)
        images[row['elementId']] = decoded
        output.append(item)
    measured = M['coverage'](images[SHRUB].getchannel('A'))
    shrub_diff = max(abs(a['pixels'] / b['pixels'] - 1) for a, b in zip(measured, shrub['sourceAlpha'], strict=True))
    if any(a['box'] != b['box'] for a, b in zip(measured, shrub['sourceAlpha'], strict=True)) or shrub_diff > .12:
        raise ValueError('Encoded snow shrub missed its original A8 or A32 window')
    if any(images[ident].getchannel('A').getextrema() != (255, 255) for ident in WALLS):
        raise ValueError('Encoded cliff gate is not opaque')
    report = []
    pixels = {ident: image.load() for ident, image in (images | fixed).items()}
    for edge in data['contacts']:
        delta = rgb_delta(pixels, edge['sections'])
        limit = 0 if edge['sections'] in internal else MAX_OUTER_RGB_DELTA * CELL * 3
        if delta > limit:
            raise ValueError(f'Visible edge discontinuity: {edge["sections"]} / {delta / (CELL * 3):.2f}')
        report.append({**edge, 'nativeRgbDeltaSum': delta, 'limit': limit})
    readback = M['persist_json'](HERE / 'native-seams.json', {'schemaVersion': 1,
        'shrubAlpha': measured, 'shrubMaximumRelativeAreaDifference': shrub_diff, 'seams': report}, check)
    contact = M['persist_png'](HERE / 'native-contact.png', preview(data, images, fixed), check)
    manifest = {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                'preview': contact, 'nativeSeams': readback, 'items': output}
    M['persist_json'](HERE / 'manifest.json', manifest, check)
    print(f'Verified four native frames, five exact gate placements, {sum(edge["count"] for edge in report)} wall contacts, '
          f'and {sum(item["count"] for item in shrub["mapUses"])} snow shrubs.')
    return manifest


def verify_client(client, geometry, manifest):
    B['verify_client'](client, geometry, manifest)
    package = (client / 'data/object.pkg').read_bytes()
    index_bytes = (client / 'data/object.idx').read_bytes()
    index = {G['key'](entry['path']): entry for entry in READER.parse_index(index_bytes, len(package))['entries']}
    for item in geometry['support'].values():
        name = item['nativePath']
        raw, _ = READER.unpack_resource(package, index[G['key'](name)])
        if (client / name).exists() or M['hash_bytes'](raw) != item['installedSha256']:
            raise ValueError(f'An adjacent authored standing image is not active: {name}')
    print('Verified live package hashes for all six authored standing supports.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(), args.check)
    data = M['load'](GEOMETRY)
    if args.verify_source and capture() != data:
        raise ValueError('Original adventure scenery evidence differs')
    output = export(data, args.check)
    if args.verify_client:
        verify_client(args.verify_client, data, output)
