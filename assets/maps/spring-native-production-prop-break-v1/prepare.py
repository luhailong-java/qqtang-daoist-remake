"""Rebuild the original town pedestal and mine chest destruction sequences."""

import argparse
from contextlib import ExitStack
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
STANDING = HERE.parent / 'spring-native-production-static-props-v1'
S = runpy.run_path(str(STANDING / 'prepare.py'))
M, ROOT, CODEC, READER = (S[k] for k in ('M', 'ROOT', 'CODEC', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
ATLASES = {'pedestal-break': (0, 512, 1024), 'target-chest-break': (0, 472, 1024)}
LAYOUT = {
    3014: ('pedestal-break', 0, (0, 1)),
    3015: ('pedestal-break', 1, (0, 2)),
    3017: ('target-chest-break', 0, (0, 2)),
    4027: ('target-chest-break', 1, (0, 1, 2)),
}


def capture():
    package, index, indexed = S['indexed'](S['DATA'])
    stand = {row['elementId']: row for row in M['load'](STANDING / 'source-geometry.json')['items']}
    items = []
    for scene, (atlas, row, columns) in LAYOUT.items():
        prior = stand[scene]
        native_path = prior['pendingState']['nativePath']
        packed = indexed[S['normalized'](native_path)]
        raw, compressed = READER.unpack_resource(package, packed)
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (meta['directions'] != 1 or meta['trailingByteLength'] or meta['frameCount'] != len(columns)
                or M['hash_bytes'](raw) != prior['pendingState']['sourceSha256']):
            raise ValueError(f'Retained map destruction source differs on element {scene}')
        source_hashes, slots, headers = set(), [], []
        cursor = 0
        for native, column in zip(meta['frames'], columns, strict=True):
            start = native['pixelDataOffset']
            if start < cursor or native['empty'] or native['pixelMode'] != 3:
                raise ValueError(f'Unrecognized native destruction frame for {scene}')
            headers.append({'offset': cursor, 'hex': raw[cursor:start].hex()})
            cursor = start + native['pixelByteLength']
            raster = CODEC['decode_native_frame'](raw, native)
            source_hashes.add((raster.size, M['hash_bytes'](raster.tobytes())))
            slots.append({'index': native['index'], 'nativeSize': list(raster.size), 'nativeOffset': native['frameOffset'],
                          'sourceAlpha': M['coverage'](raster.getchannel('A')), 'atlasColumn': column})
        if cursor != len(raw) or len(source_hashes) != len(slots):
            raise ValueError(f'Source destruction aliases or trailer changed for {scene}')
        items.append({'elementId': scene, 'nativePath': native_path, 'sourceSha256': M['hash_bytes'](raw),
                      'compressedSourceSha256': compressed, 'sourceLength': len(raw), 'headers': headers,
                      'placementCount': sum(p['cells'] for p in prior['placementMaps']),
                      'mapCount': len(prior['placementMaps']), 'atlasName': atlas, 'atlasRow': row, 'frames': slots})
    return {'schemaVersion': 1, 'sourceIndexSha256': M['hash_bytes'](index), 'items': items,
            'generationRecords': {name: M['evidence'](HERE / f'{name}.png.generation.json') for name in ATLASES}}


def cell(im, atlas, row, column):
    start, end = ATLASES[atlas][row:row + 2]
    return im.crop((512 * column, start, 512 * (column + 1), end))


def crop_art(image):
    crop = image.getchannel('A').point(lambda a: 255 if a >= 16 else 0).getbbox()
    if not crop:
        raise ValueError('Expected a painted sprite cell')
    return image.crop(crop).convert('RGBa')


def pedestal(art, size, scene, frame):
    width, height = size
    full = crop_art(art)
    premultiplied = full.resize((full.width, height * 4), Image.Resampling.LANCZOS)
    body_width = width - 2
    top_width = 34 if (scene, frame) == (3014, 1) else body_width
    # The tile face draws inward where the edge chips away. Keep the heavy gold base straight.
    mesh = []
    for y in range(height * 4):
        progress = min(1.0, y / 100)
        rendered_width = round(4 * (top_width + (body_width - top_width) * progress))
        left = (4 * width - rendered_width) // 2
        mesh.append(((left, y, left + rendered_width, y + 1),
                     (0, y, 0, y + 1, premultiplied.width, y + 1, premultiplied.width, y)))
    resolved = premultiplied.transform((4 * width, 4 * height), Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
    if frame == 1 and scene in (3015, 3017):
        # Expose the missing porcelain corners along jagged paths. Keep the circular emblem round.
        cuts = {
            3015: (((0, 0), (13, 0), (12, 6), (9, 7), (7, 11), (5, 14), (0, 18)),
                   ((23, 0), (47, 0), (47, 23), (42, 18), (40, 16), (36, 14),
                    (37, 11), (32, 10), (33, 7), (26, 4))),
            3017: (((0, 0), (17, 0), (15, 3), (12, 3), (10, 7), (7, 8), (6, 12), (0, 14)),
                   ((38, 0), (47, 0), (47, 11), (44, 8), (43, 4), (39, 3))),
        }
        pen = ImageDraw.Draw(resolved)
        for chip in cuts[scene]:
            pen.polygon(tuple((4 * x, 4 * y) for x, y in chip), fill=(0, 0, 0, 0))
    native = resolved.resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    if frame == 1 and scene in (3015, 3017):
        native.putalpha(native.getchannel('A').point(lambda a: 0 if a < 12 else a))
    return native


def chest(art, preceding, size, frame):
    width, height = size
    body = crop_art(art)
    if frame != 2:
        return body.resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    base_height = height - 16
    output = Image.new('RGBA', size)
    output.alpha_composite(body.resize((width, base_height), Image.Resampling.LANCZOS).convert('RGBA'), (0, 16))
    # Two known pieces of the painted blue lid lift away while the chest base keeps its anchor.
    for window, native_size, offset in (((85, 23, 161, 98), (11, 8), (8, 0)),
                                        ((317, 19, 415, 113), (15, 11), (28, 7))):
        chip = preceding.crop(window)
        polygon = Image.new('L', chip.size)
        painter = ImageDraw.Draw(polygon)
        w, h = chip.size
        painter.polygon(((0, 0), (w - 1, 0), (w - 1, h * 3 // 5), (w * 3 // 4, h // 2),
                         (w * 2 // 3, h * 5 // 6), (w // 3, h - 1), (0, h * 2 // 3)), fill=255)
        clean = Image.new('RGBA', chip.size)
        clean.paste(chip, (0, 0), polygon)
        scaled = crop_art(clean).resize(native_size, Image.Resampling.LANCZOS).convert('RGBA')
        output.alpha_composite(scaled, offset)
    return output


def build(row, atlas, check):
    scene, atlas_name, atlas_row = (row[k] for k in ('elementId', 'atlasName', 'atlasRow'))
    stock = bytearray(row['sourceLength'])
    for span in row['headers']:
        offset, data = span['offset'], bytes.fromhex(span['hex'])
        stock[offset:offset + len(data)] = data
    images = {}
    for f in row['frames']:
        i, size = f['index'], tuple(f['nativeSize'])
        owned = cell(atlas, atlas_name, atlas_row, f['atlasColumn'])
        if scene == 4027:
            preceding = cell(atlas, atlas_name, atlas_row, 1)
            images[i] = chest(owned, preceding, size, i)
        else:
            images[i] = pedestal(owned, size, scene, i)
    dimg, _, decoded = CODEC['replace_frames'](bytes(stock), images)
    output = HERE / str(scene)
    container = M['persist'](output / Path(row['nativePath']).name, dimg, check)
    png, stats, seen = [], [], set()
    for slot, picture in decoded:
        i = slot['index']
        target = row['frames'][i]
        if slot['frameOffset'] != target['nativeOffset'] or list(picture.size) != target['nativeSize']:
            raise ValueError(f'Native destruction window differs for {scene}/{i}')
        observed = M['coverage'](picture.getchannel('A'))
        edge = max(abs(a - b) for old, new in zip(target['sourceAlpha'], observed, strict=True)
                   for a, b in zip(old['box'], new['box'], strict=True))
        area = max(abs(b['pixels'] / a['pixels'] - 1) for a, b in zip(target['sourceAlpha'], observed, strict=True))
        if edge > 1 or area > 0.12:
            raise ValueError(f'Destruction footprint differs for {scene}/{i}: {edge}px, {area:.2%}: {observed}')
        png.append({'index': i, **M['persist_png'](output / f'native-{i:02}.png', picture, check)})
        stats.append({'index': i, 'maxBoundsDeltaPx': edge, 'maxAreaDelta': round(area, 6), 'alpha': observed})
        seen.add((picture.size, M['hash_bytes'](picture.tobytes())))
    if len(seen) != len(decoded):
        raise ValueError(f'Distinct damage stages lost for {scene}')
    item = {'elementId': scene, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
            **container, 'frames': png}
    return item, stats, decoded


def export(source, check):
    board = Image.new('RGBA', (620, 312), '#243733')
    labels = ImageDraw.Draw(board)
    items, stats = [], []
    with ExitStack() as stack:
        atlas_images = {}
        for key, record in source['generationRecords'].items():
            receipt = M['load'](M['checked'](record))
            for entry in (receipt['prompt'], *receipt['inputs']):
                M['checked'](entry)
            im = stack.enter_context(Image.open(M['checked'](receipt['output'])))
            if im.mode != 'RGBA' or im.size != (1536, 1024) or im.getchannel('A').getextrema()[0] != 0:
                raise ValueError('Invalid transparent production atlas')
            atlas_images[key] = im
        for pos, row in enumerate(source['items']):
            item, evidence, frames = build(row, atlas_images[row['atlasName']], check)
            y = pos * 78 + 4
            labels.text((8, y), str(row['elementId']), fill='#ffe6ae')
            for slot, picture in frames:
                left, top = slot['frameOffset']
                x = 65 + 94 * slot['index']
                board.alpha_composite(picture, (x + left, y + top))
                labels.rectangle((x + 285, y, x + 352, y + 67), fill='#d9ccae')
                board.alpha_composite(picture, (x + 285 + left, y + top))
            items.append(item)
            stats.append({'elementId': row['elementId'], 'frames': evidence})
    contact = M['persist_png'](HERE / 'native-contact.png', board.convert('RGB'), check)
    M['persist_json'](HERE / 'render-evidence.json', {'contact': contact, 'items': stats}, check)
    M['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                      'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    print('Verified four original break sequences and nine distinct native frames.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(), GEOMETRY.exists())
    contract = M['load'](GEOMETRY)
    if args.verify_source and capture() != contract:
        raise ValueError('The recorded source break sequence differs')
    export(contract, args.check)
