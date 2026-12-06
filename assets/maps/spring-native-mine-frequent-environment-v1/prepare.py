"""Prepare original single-cell rock seams used across the mine room maps."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
BORDERS = runpy.run_path(str(HERE.parent / 'spring-native-desert-opaque-borders-v1/prepare.py'))
M, ROOT, SOURCE, CODEC, READER, PREFIX, CELL, JOIN_DEPTH = (BORDERS[key] for key in (
    'M', 'ROOT', 'SOURCE', 'CODEC', 'READER', 'PREFIX', 'CELL', 'JOIN_DEPTH'))
GEOMETRY = HERE / 'source-geometry.json'
MAPS = ROOT / 'references/qqtang-map-data/maps'
FLOOR = HERE.parent / 'spring-native-shared-floor-completion-v1/4003/native-00.png'
MARGINS = {4013: 8, 4014: 8, 4015: 9, 4016: 8, 4017: 8, 4018: 6, 4019: 7,
           4020: 9, 4021: 9, 4022: 8, 4023: 7, 4024: 6, 4025: 5, 4026: 5}
ALIASES = {4017: 4014, 4023: 4019}
MAX_SOURCE_JOIN_DELTA = 16


def locate(archive, catalog):
    maps, uses, contacts = [], defaultdict(set), Counter()
    for path in sorted(MAPS.glob('*.json')):
        data = M['load'](path)
        layers = [layer for layer in data['layers'] if MARGINS.keys() & {abs(v) for v in layer['values']}]
        if not layers:
            continue
        layer, = layers
        cells = layer['values']
        width, height = (data['header'][axis] for axis in ('width', 'height'))
        name, sha = f'map/{path.stem}.map', data['source']['sha256']
        if (not path.stem.startswith('mine') or layer['index'] != 1 or len(cells) != width * height
                or any(-v in MARGINS for v in cells) or M['hash_bytes'](archive.read(PREFIX + name)) != sha):
            raise ValueError(f'Standing mine geometry differs in {path.name}')
        anchors = []
        for index, value in enumerate(cells):
            if value not in MARGINS:
                continue
            x, y = index % width, index // width
            anchors.append([value, x, y])
            uses[value].add(name[4:])
            for side, other in (('right', cells[index + 1] if x + 1 < width else 0),
                                ('down', cells[index + width] if y + 1 < height else 0)):
                if other in MARGINS:
                    contacts[side, value, other] += 1
        maps.append({'nativePath': name, 'sha256': sha, 'layout': M['evidence'](path),
                     'size': [width, height], 'anchors': anchors})
    for ident in MARGINS:
        expected = {item['file'] for item in catalog[ident]['usedByMaps']}
        if not expected or uses[ident] != expected:
            raise ValueError(f'Original mine map usage differs at {ident}')
    return maps, contacts


def sections(side, first, second):
    return (side, first, 0, 0, second, 0, 0)


def capture():
    catalog = {row['elementId']: row for row in M['load'](M['INDEX'])['elements']}
    package, index = ((SOURCE / f'object.{extension}').read_bytes() for extension in ('pkg', 'idx'))
    entries = READER.parse_index(index, len(package))['entries']
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        registry = archive.read(M['ARCHIVE_MEMBER'])
        maps, contacts = locate(archive, catalog)
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(parts[1::2], parts[2::2], strict=True))
    items, stock = [], {}
    for ident, margin in MARGINS.items():
        row = catalog[ident]
        slot = entries[row['packageEntry']['ordinal']]
        native = slot['path'].replace('\\', '/')
        raw, zipped = READER.unpack_resource(package, slot)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        frame, = metadata['frames']
        picture = CODEC['decode_native_frame'](raw, frame)
        art = row['runtimeOriginalArt']
        if (row['footprintCells'] != [1, 1] or row['mapElemOffsetRaw'] != [0, 0]
                or frame['frameOffset'] != [0, 0] or native != row['candidatePath'].replace('\\', '/')
                or metadata['version'] != 65536 or metadata['directions'] != 1 or metadata['trailingByteLength']
                or frame['pixelMode'] != 3 or frame['pixelDataOffset'] != 68 or picture.size != (CELL, CELL)
                or picture.getchannel('A').getextrema() != (255, 255) or row['dimgSha256'] != M['hash_bytes'](raw)
                or row['compressedStreamSha256'] != zipped
                or re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', classes[f'QQTMapElem{ident}'.encode()]) != [str(ident).encode()]):
            raise ValueError(f'Standing mine format differs at {ident}')
        alias = ALIASES.get(ident)
        if alias is not None and (catalog[alias]['dimgSha256'] != row['dimgSha256']
                                  or catalog[alias]['runtimeOriginalArt']['sha256'] != art['sha256']):
            raise ValueError(f'Source and painted image alias differs at {ident}')
        stock[ident] = picture.load()
        items.append({'elementId': ident, 'nativePath': native, 'sourceSha256': row['dimgSha256'],
                      'header': raw[:68].hex(), 'length': len(raw), 'aliasOf': alias, 'nativeSize': [CELL, CELL],
                      'footprintCells': [1, 1], 'mapElementOffset': [0, 0], 'cropMargin4x': margin,
                      'ownedPaint': {'file': art['file'], 'sha256': art['sha256']},
                      'provenance': {'file': art['provenanceRecord'], 'sha256': art['provenanceSha256']}})
    edges = []
    for (side, first, second), count in sorted(contacts.items()):
        pairs = BORDERS['edge_pairs'](sections(side, first, second))
        delta = sum(sum(abs(a - b) for a, b in zip(stock[i][x, y][:3], stock[j][u, v][:3], strict=True))
                    for (i, x, y, _, _), (j, u, v, _, _) in pairs)
        edges.append({'side': side, 'first': first, 'second': second, 'observed': count,
                      'sourceRgbDeltaSum': delta, 'join': delta <= MAX_SOURCE_JOIN_DELTA * CELL * 3})
    return {'schemaVersion': 1, 'sourceIndexSha256': M['hash_bytes'](index),
            'registry': {'archiveMember': M['ARCHIVE_MEMBER'], 'sha256': M['hash_bytes'](registry)},
            'opaqueMineFloor': M['evidence'](FLOOR), 'maps': maps, 'contacts': edges, 'items': items}


def render_art(row):
    M['checked'](row['provenance'])
    with Image.open(M['checked'](row['ownedPaint'])) as source:
        margin = row['cropMargin4x']
        full = 4 * CELL
        cropped = source.crop((margin, margin, full - margin, full - margin))
        if source.mode != 'RGBA' or source.size != (full, full) or cropped.getchannel('A').getextrema()[0] < 247:
            raise ValueError(f'Original rock painting has transparent edges at {row["elementId"]}')
        return cropped.convert('RGB').resize((CELL, CELL), Image.Resampling.LANCZOS).convert('RGBA')


def preview(data, tiles):
    reviewed = ('map/mine01_4.map', 'map/mine06_8.map')
    with Image.open(M['checked'](data['opaqueMineFloor'])) as floor:
        if floor.size != (CELL, CELL) or floor.getchannel('A').getextrema() != (255, 255):
            raise ValueError('Installed 4003 contextual floor contract differs')
        floor = floor.convert('RGB')
    maps = [record for record in data['maps'] if record['nativePath'] in reviewed]
    width = max(row['size'][0] for row in maps) * CELL
    height = max(row['size'][1] for row in maps) * CELL
    preview = Image.new('RGB', (2 * width + 48, height + 135), '#292d2e')
    labels = ImageDraw.Draw(preview)
    for ordinal, ident in enumerate(MARGINS):
        x = 16 + ordinal * (CELL + 12)
        labels.text((x, 8), str(ident), fill='#f0e2c1')
        preview.paste(tiles[ident].convert('RGB'), (x, 28))
    for ordinal, record in enumerate(maps):
        x0 = 16 + ordinal * (width + 16)
        labels.text((x0, 81), Path(record['nativePath']).stem, fill='#f0e2c1')
        w, h = record['size']
        for y in range(h):
            for x in range(w):
                preview.paste(floor, (x0 + x * CELL, 106 + y * CELL))
        for ident, x, y in record['anchors']:
            preview.paste(tiles[ident].convert('RGB'), (x0 + x * CELL, 106 + y * CELL))
    return preview


def export(data, check):
    arts = {row['elementId']: render_art(row) for row in data['items']}
    tiles = {ident: picture.copy() for ident, picture in arts.items() if ident not in ALIASES}
    for record in data['maps']:
        M['checked'](record['layout'])
    joins = [edge for edge in data['contacts'] if edge['join']]
    BORDERS['join_edges'](tiles, sorted({sections(edge['side'], ALIASES.get(edge['first'], edge['first']),
                                                 ALIASES.get(edge['second'], edge['second'])) for edge in joins}))
    encoded, results = {}, []
    for row in data['items']:
        ident = row['elementId']
        tile = tiles[row['aliasOf'] or ident]
        center = (JOIN_DEPTH, JOIN_DEPTH, CELL - JOIN_DEPTH, CELL - JOIN_DEPTH)
        if ImageChops.difference(tile.crop(center).convert('RGB'), arts[ident].crop(center).convert('RGB')).getbbox():
            raise ValueError(f'Rock border registration changed the center at {ident}')
        header = bytes.fromhex(row['header'])
        template = header + bytes(row['length'] - len(header))
        result, _, [(_, image)] = CODEC['replace_frames'](template, {0: tile})
        if result[:68] != header or len(result) != row['length'] or image.getchannel('A').getextrema() != (255, 255):
            raise ValueError(f'Opaque native geometry differs at {ident}')
        path = row['nativePath']
        out = HERE / str(ident)
        native = M['persist'](out / Path(path).name, result, check)
        png = M['persist_png'](out / 'native-00.png', image, check)
        if row['aliasOf'] and results[list(MARGINS).index(row['aliasOf'])]['sha256'] != native['sha256']:
            raise ValueError(f'Encoded mine image alias differs at {ident}')
        encoded[ident] = image
        results.append({'elementId': ident, 'nativePath': path, 'sourceSha256': row['sourceSha256'],
                        **native, 'frames': [{'index': 0, **png}]})
    pixels = {ident: image.load() for ident, image in encoded.items()}
    for edge in joins:
        section = sections(edge['side'], edge['first'], edge['second'])
        if any(pixels[i][x, y] != pixels[j][u, v] for (i, x, y, _, _), (j, u, v, _, _) in BORDERS['edge_pairs'](section)):
            raise ValueError(f'Native mine contact differs: {section}')
    review = M['persist_png'](HERE / 'native-contact.png', preview(data, encoded), check)
    manifest = {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY), 'preview': review, 'items': results}
    M['persist_json'](HERE / 'manifest.json', manifest, check)
    print(f'Verified {len(results)} mine stones in {len(data["maps"])} maps, '
          f'{sum(len(row["anchors"]) for row in data["maps"])} anchors and '
          f'{sum(edge["observed"] for edge in joins)}/{sum(edge["observed"] for edge in data["contacts"])} native joins.')
    return manifest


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
        raise ValueError('Pinned source mine geometry differs')
    manifest = export(geometry, args.check)
    if args.verify_client:
        BORDERS['verify_client'](args.verify_client, geometry, manifest)
