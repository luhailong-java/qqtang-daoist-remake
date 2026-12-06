"""Build original loose native map cards from verified standing map artwork."""

import argparse
from collections import defaultdict
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REFERENCE = ROOT / 'references/qqtang-map-data'
PRODUCTION = ROOT / 'assets/maps/production-index.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
BASE = ROOT / 'assets/maps/spring-native-standing-aliases-v1/installation-receipt.json'
GEOMETRY = HERE / 'source-geometry.json'
CODEC = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
MATTE = '#315650'
CELL = 40


def sha(data):
    return sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def record(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def checked(entry):
    path = (ROOT / entry['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or sha(path.read_bytes()) != entry['sha256']:
        raise ValueError(f'Pinned project file changed: {entry["file"]}')
    return path


def emit(path, payload, check):
    if check:
        if path.read_bytes() != payload:
            raise ValueError(f'Byte replay differs: {path.relative_to(ROOT)}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(payload)}


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def png_bytes(picture):
    buffer = BytesIO()
    picture.save(buffer, 'PNG', optimize=True)
    return buffer.getvalue()


def native_key(name):
    return name.replace('\\', '/').lower()


def source_archive():
    with ARCHIVE.open('rb') as stream:
        if file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('The pinned source archive differs')
    return ZipFile(ARCHIVE)


def art_registry():
    active = {}
    for batch in read(BASE)['batches']:
        manifest = checked(batch['manifest'])
        for item in read(manifest)['items']:
            active[native_key(item['nativePath'])] = (batch['manifest'], item)
    result = {}
    for item in read(PRODUCTION)['elements']:
        name = native_key(item['candidatePath'] or '')
        if not item.get('runtimeOriginalArt') or name not in active:
            continue
        manifest, installed = active[name]
        frame = next((f for f in installed['frames'] if f['index'] == item.get('selectedFrame', 0)), None)
        if frame is None or not item.get('selectedFrameSize') or not item.get('footprintCells'):
            continue
        if installed['sourceSha256'] != item.get('dimgSha256'):
            raise ValueError(f'Installed standing source differs from the production index: {name}')
        paint = {'file': frame['file'], 'sha256': frame['sha256']}
        checked(paint)
        result[item['elementId']] = {'elementId': item['elementId'], 'nativeStandingPath': installed['nativePath'],
                                    'originalStandingSha256': installed['sourceSha256'],
                                    'installedManifest': manifest, 'art': paint,
                                    'size': item['selectedFrameSize'], 'footprint': item['footprintCells'],
                                    'mapElemOffset': item['mapElemOffsetRaw'],
                                    'nativeFrameOffset': item['selectedFrameOffsetRaw']}
    return result, set(active)


def collect_commands(map_data, art):
    width, height = (map_data['header'][name] for name in ('width', 'height'))
    layers = {row['index']: row['values'] for row in map_data['layers']}
    if set(layers) != {0, 1, 2} or any(len(cells) != width * height for cells in layers.values()):
        raise ValueError('The three native map layers do not match the source header')
    anchors = []
    for layer, cells in sorted(layers.items()):
        for offset, ident in enumerate(cells):
            if ident <= 0:
                continue
            row = art[ident]
            x, y = offset % width, offset // width
            fw, fh = row['footprint']
            if x + fw > width or y + fh > height or min(fw, fh) < 1:
                raise ValueError(f'Footprint out of source layout: {ident}, {x}, {y}')
            anchors.append((layer, y + fh, x, y, ident))
    anchors.sort(key=lambda row: (0 if row[0] == 2 else 1, row[1], row[0], row[2]))
    return width, height, anchors


def render_board(map_data, art, decoded):
    width, height, anchors = collect_commands(map_data, art)
    board = Image.new('RGBA', (width * CELL, height * CELL))
    for layer, _, x, y, ident in anchors:
        row = art[ident]
        if ident not in decoded:
            with Image.open(checked(row['art'])) as image:
                if image.mode != 'RGBA' or list(image.size) != row['size']:
                    raise ValueError(f'Standing artwork native size or alpha channel changed: {ident}')
                decoded[ident] = image.copy()
        ox, oy = row['mapElemOffset']
        fx, fy = row['nativeFrameOffset']
        board.alpha_composite(decoded[ident], (x * CELL - ox + fx, y * CELL - oy + fy))
    if board.getchannel('A').getextrema() != (255, 255):
        raise ValueError('The original artwork does not cover the board without invented terrain')
    return board.convert('RGB')


def capture():
    catalog_path = REFERENCE / 'catalog.json'
    source_index = REFERENCE / 'index.json'
    catalog = read(catalog_path)
    map_index = {row['fileName']: row for row in read(source_index)['maps']}
    art, active = art_registry()
    selected, source_art, source_maps = [], {}, defaultdict(list)
    for row in catalog['entries']:
        if row['previewFileName']:
            source_maps[row['previewFileName'].lower()].append(row)
    rejected = []
    cache = {}
    with source_archive() as archive:
        registry = catalog['source']
        if sha(archive.read(registry['archiveEntry'])) != registry['sha256']:
            raise ValueError('Native room map selector source differs')
        entries = CODEC['reader'].parse_index(archive.read(PREFIX + 'data/object.idx'),
                                               archive.getinfo(PREFIX + 'data/object.pkg').file_size)['entries']
        packed_paths = {native_key(row['path']) for row in entries}
        names = set(archive.namelist())
        for thumbnail, choices in source_maps.items():
            maps = {row['mapFileName'] for row in choices}
            target = 'map/' + thumbnail
            if len(maps) != 1 or target in active or target in packed_paths or PREFIX + target not in names:
                continue
            if any(row['selectableFlag'] != 1 for row in choices):
                continue
            map_name, = maps
            if map_name[:-4] + '.img' != thumbnail or map_name not in map_index:
                continue
            evidence = map_index[map_name]
            source_path = REFERENCE / evidence['jsonFile']
            layout = read(source_path)
            if record(source_path)['sha256'] != evidence['exportedJsonSha256']:
                raise ValueError(f'Source map JSON differs: {map_name}')
            ids = {v for layer in layout['layers'] for v in layer['values'] if v > 0}
            if set(ids) - art.keys() or 0 in layout['layers'][2]['values']:
                continue
            native_map = 'map/' + map_name
            if sha(archive.read(PREFIX + native_map)) != layout['source']['sha256'] or layout['source']['sha256'] != evidence['sha256']:
                raise ValueError(f'Pinned native map evidence differs: {map_name}')
            original = archive.read(PREFIX + target)
            metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
            frame, = metadata['frames']
            if (metadata['version'] != 65536 or metadata['directions'] != 1 or metadata['trailingByteLength']
                    or frame['pixelMode'] != 3 or frame['pixelDataOffset'] != 68 or frame['frameOffset'] != [0, 0]
                    or frame['empty'] or not (128 <= frame['width'] <= 160 and 112 <= frame['height'] <= 136)
                    or len(original) != 68 + frame['width'] * frame['height'] * 3):
                rejected.append({'nativePath': target, 'reason': 'different stock native card framing'})
                continue
            old = CODEC['decode_native_frame'](original, frame)
            if old.getchannel('A').getextrema() != (255, 255):
                rejected.append({'nativePath': target, 'reason': 'stock card uses a transparent window'})
                continue
            try:
                render_board(layout, art, cache)
            except ValueError as error:
                rejected.append({'nativePath': target, 'reason': str(error)})
                continue
            source_art.update({ident: art[ident] for ident in ids})
            selected.append({'nativePath': target, 'sourceSha256': sha(original), 'headerHex': original[:68].hex(),
                             'metadata': metadata, 'nativeMap': native_map, 'mapSha256': evidence['sha256'],
                             'mapEvidence': record(source_path), 'standingElementIds': sorted(ids),
                             'selectorEntries': [{key: row[key] for key in ('id','family','mapFileName','previewFileName','selectableFlag')}
                                                 for row in choices]})
    selected.sort(key=lambda r: (r['selectorEntries'][0]['family'], r['selectorEntries'][0]['id']))
    if not selected:
        raise ValueError('No fully available native card was matched')
    return {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
            'nativeSelectorRegistry': {'archiveMember': registry['archiveEntry'], 'sha256': registry['sha256']},
            'actualOriginalArtReadback': record(BASE), 'standingArtwork': [source_art[i] for i in sorted(source_art)],
            'items': selected, 'rejectedAfterFramingOrLayoutGate': rejected}


def contact_sheets(images, check):
    results = []
    for offset in range(0, len(images), 24):
        subset = images[offset:offset+24]
        sheet = Image.new('RGB', (660, 151 * ((len(subset) + 3) // 4)), '#f0e7d3')
        labels = ImageDraw.Draw(sheet)
        for slot, (title, picture) in enumerate(subset):
            x, y = slot % 4 * 165 + 4, slot // 4 * 151 + 4
            labels.text((x, y), title, fill='#27453c')
            sheet.paste(picture, (x, y + 15))
        results.append(emit(HERE / f'contact-{offset//24+1}.png', png_bytes(sheet), check))
    return results


def export(geometry, check):
    art = {row['elementId']: row for row in geometry['standingArtwork']}
    resources, contracts, contact = [], [], []
    cache = {}
    for row in geometry['items']:
        native = row['nativePath']
        layout = read(checked(row['mapEvidence']))
        if row['mapSha256'] != layout['source']['sha256'] or row['standingElementIds'] != sorted({
                value for layer in layout['layers'] for value in layer['values'] if value > 0}):
            raise ValueError(f'Terrain geometry or artwork set changed: {native}')
        board = render_board(layout, art, cache)
        metadata = row['metadata']
        frame, = metadata['frames']
        dimensions = (frame['width'], frame['height'])
        picture = ImageOps.pad(board, dimensions, method=Image.Resampling.LANCZOS, color=MATTE).convert('RGBA')
        head = bytes.fromhex(row['headerHex'])
        blank = head + bytes(metadata['byteLength'] - len(head))
        original, _, [(shape, decoded)] = CODEC['replace_frames'](blank, {0: picture})
        if original[:68] != head or len(original) != metadata['byteLength'] or decoded.size != dimensions:
            raise ValueError(f'Native card shape or container changed: {native}')
        errors = [upper for _, upper in ImageChops.difference(picture, decoded).getextrema()]
        if max(errors[:3]) > 8 or errors[3] or decoded.getchannel('A').getextrema() != (255, 255):
            raise ValueError(f'Native map card RGB565 round-trip differs at {native}')
        common = {'nativePath': native, 'sourceSha256': row['sourceSha256'], 'sourcePacked': False, 'sourceLoose': True}
        art_file = emit(HERE / 'patch' / native, original, check)
        png = emit(HERE / 'decoded' / (Path(native).stem+'.png'), png_bytes(decoded), check)
        resources.append({**common, **art_file, 'frames': [{**png, 'index': shape['index']}],
                          'nativeMap': row['nativeMap'], 'standingElementIds': row['standingElementIds']})
        contracts.append({**common, 'metadata': metadata, 'sameStemMap': row['nativeMap'], 'sameStemMapSha256': row['mapSha256']})
        contact.append((Path(native).stem, decoded.convert('RGB')))
    sources = emit(HERE / 'source-contract.json', json_bytes({'schemaVersion':1, 'sourceArchiveSha256':ARCHIVE_SHA,
                  'selector':geometry['nativeSelectorRegistry'],'items':contracts}), check)
    manifest = {'schemaVersion': 1, 'purpose': 'Original room map cards reconstructed from authored standing art and source layout',
                'sourceContract': sources, 'sourceGeometry': record(GEOMETRY), 'contactSheets': contact_sheets(contact, check),
                'items': resources, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}
    emit(HERE / 'manifest.json', json_bytes(manifest), check)
    print(f'Verified {len(resources)} original selector cards from {len(art)} original standing sprite IDs.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.capture:
        emit(GEOMETRY, json_bytes(capture()), args.check)
    geometry = read(GEOMETRY)
    if args.verify_source and capture() != geometry:
        raise ValueError('Pinned room selector or standing artwork evidence changed')
    if args.verify_client:
        for row in geometry['items']:
            live_map = args.verify_client / row['nativeMap']
            live_card = args.verify_client / row['nativePath']
            if sha(live_map.read_bytes()) != row['mapSha256'] or sha(live_card.read_bytes()) != row['sourceSha256']:
                raise ValueError(f'Actual client map or original card bytes differ: {row["nativePath"]}')
        print(f'Verified {len(geometry["items"])} actual loose stock cards and their unchanged native map files.')
    export(geometry, args.check)
