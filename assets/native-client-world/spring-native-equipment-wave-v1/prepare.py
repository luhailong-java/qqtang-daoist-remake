"""Build custom pickup pulses in the exact native frame order and windows."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
H = runpy.run_path(str(ROOT / 'assets/maps/spring-native-production-motion-v1/prepare.py'))
CODEC = H['CODEC']
READER = CODEC['reader']
SOURCE = HERE / 'source-geometry.json'
CATALOG = ROOT / 'assets/items/battlefield/art.json'
SOURCE_DATA = ROOT / '.artifacts/reference-inputs'
PINS = {
    'object.pkg': '3f5a8dfe0f629bd8bbd02ea81226f69be968e1e4c5d737ac78439a7221c1188a',
    'object.idx': '7f26487ceef121ab4352fab8d26051ddb88c8db8fc591c4ac4f267ac5c6e355e',
}
PHASES = {
    1: (0, 1, 2, 1, 0, 1, 2, 1),
    2: (0, 1, 2, 1, 0, 1, 2),
    5: (0, 1, 2, 1, 0, 2),
    6: (0, 1, 2, 1, 0, 1, 2, 1),
    8: (0, 1, 2, 1, 0, 1, 2, 1),
}
LIGHT = {
    'cyan': (((0, 0, 0), (36, 192, 228)), ((-17, 7, 11), (48, 222, 225)),
             ((8, 12, 27), (133, 242, 255))),
    'amber': (((0, 0, 0), (251, 136, 64)), ((-14, 7, 7), (243, 177, 93)),
              ((15, 13, 22), (255, 215, 143))),
    'ruby': (((0, 0, 0), (230, 75, 29)), ((9, -9, -5), (255, 108, 40)),
             ((15, 5, 21), (255, 152, 102))),
}


def capture():
    files = {name: (SOURCE_DATA / name).read_bytes() for name in PINS}
    if {name: H['hash_bytes'](data) for name, data in files.items()} != PINS:
        raise ValueError('The archived client object package differs from the pinned source')
    package = files['object.pkg']
    by_path = {row['path'].replace('\\', '/').lower(): row
               for row in READER.parse_index(files['object.idx'], len(package))['entries']}
    pieces = {row['sceneId']: row for row in H['load'](CATALOG)['pieces']}
    items = []
    for scene, phases in PHASES.items():
        path = f'object/item/item{scene}_stand.img'
        raw, compressed_sha = READER.unpack_resource(package, by_path[path])
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        master = pieces[scene]
        if (master['sourceAnimationFrameCount'] != len(phases) or meta['frameCount'] != len(phases)
                or meta['directions'] != 1 or meta['trailingByteLength']):
            raise ValueError(f'Unexpected native pickup animation structure: {path}')
        headers, frames, groups = [], [], {}
        cursor = 0
        for slot, phase in zip(meta['frames'], phases, strict=True):
            if slot['empty'] or slot['pixelMode'] != 3:
                raise ValueError(f'Unexpected pixel type or empty native position: {path}')
            if slot['index'] == 0 and any(slot[key] != master['sourceFirstFrame'][key] for key in (
                    'width', 'height', 'frameOffset', 'encodedPixelSha256')):
                raise ValueError(f'Owned art provenance does not match the first native frame: {path}')
            start = slot['pixelDataOffset']
            headers.append({'offset': cursor, 'hex': raw[cursor:start].hex()})
            cursor = start + slot['pixelByteLength']
            picture = CODEC['decode_native_frame'](raw, slot)
            alpha = picture.getchannel('A')
            fingerprint = (picture.size, H['hash_bytes'](picture.tobytes()))
            representative = groups.setdefault(fingerprint, slot['index'])
            frames.append({'index': slot['index'], 'nativeSize': list(picture.size),
                           'nativeOffset': slot['frameOffset'], 'sourceAlpha': H['coverage'](alpha),
                           'phase': phase, 'representative': representative})
        if cursor != len(raw):
            raise ValueError(f'Unexpected bytes after the last pickup frame: {path}')
        items.append({'sceneId': scene, 'nativePath': path, 'sourceSha256': H['hash_bytes'](raw),
                      'sourceCompressedSha256': compressed_sha, 'sourceLength': len(raw),
                      'declaredCanvas': meta['declaredCanvas'], 'headers': headers, 'frames': frames,
                      'ownedArtwork': {key: master[key] for key in ('file', 'sha256', 'derivedFrom')},
                      'ownedArtworkRecord': H['evidence'](ROOT / (master['file'] + '.provenance.json'))})
    return {'schemaVersion': 1, 'sourcePackageSha256': PINS['object.pkg'],
            'sourceIndexSha256': PINS['object.idx'], 'items': items}


def place_art(master, scene, row):
    width, height = row['nativeSize']
    index = row['index']
    body_width, body_height = width, height
    left = top = glow_radius = 0
    family = 'cyan' if scene in (1, 2, 6) else 'amber'
    if scene == 1:
        # Keep the icon border crisp and add the extra footprint as a soft cyan aura.
        body_width, body_height = width - 2, height - 2
        left, top, glow_radius = 1, 1, 2
    elif scene == 2:
        # Bottle remains bottom-aligned throughout its short lift.
        body_width, body_height = width - 2, height - 2
        left = top = 1
    elif scene == 5:
        # The narrow profile rotates the question mark in place, with a warm edge highlight.
        family = 'ruby'
        body_width, body_height = width - 2, height - 2
        left, top = 1, 1
        glow_radius = 2 if width == 19 else 1
    elif scene == 6:
        # The 42nd row in the two lowest positions has only faint source coverage.
        body_height = 41

    body = master.resize((body_width, body_height), Image.Resampling.LANCZOS)
    if scene == 2 and index in (3, 4):
        # Let the top lean slightly at the apex while the wide bottle base holds its anchor.
        body = body.transform(body.size, Image.Transform.AFFINE,
                              (1, -1.4 / body_height, 1.4, 0, 1, 0), Image.Resampling.BICUBIC)
    body = body.convert('RGBA')
    shifts, aura = LIGHT[family][row['phase']]
    if any(shifts):
        red, green, blue, alpha = body.split()
        channels = [channel.point(lambda x: min(255, max(0, x + round(shift * min(x, 112) / 112))))
                    for channel, shift in zip((red, green, blue), shifts, strict=True)]
        body = Image.merge('RGBA', (*channels, alpha))
    picture = Image.new('RGBA', (width, height))
    picture.alpha_composite(body, (left, top))
    if glow_radius:
        # The pulse uses only the original painting's alpha, with a soft falloff beyond its outline.
        alpha = picture.getchannel('A').filter(ImageFilter.MaxFilter(2 * glow_radius + 1))
        alpha = alpha.filter(ImageFilter.GaussianBlur(0.55)).point(lambda x: round(x * 0.19))
        glow = Image.new('RGBA', picture.size, aura)
        glow.putalpha(alpha)
        glow.alpha_composite(picture)
        return glow
    return picture


def inspect_coverage(expected, picture):
    coverage = H['coverage'](picture.getchannel('A'))
    for source, actual in zip(expected, coverage, strict=True):
        edge = max(abs(a - b) for a, b in zip(source['box'], actual['box'], strict=True))
        area = abs(actual['pixels'] / source['pixels'] - 1)
        if edge > 1 or area > 0.12:
            raise ValueError(f'Own art differs from native footprint: edge {edge}px, area {area:.2%}')
    return coverage


def build(entry, check):
    scene = entry['sceneId']
    original = bytearray(entry['sourceLength'])
    for span in entry['headers']:
        offset, header = span['offset'], bytes.fromhex(span['hex'])
        original[offset:offset + len(header)] = header
    H['checked'](entry['ownedArtworkRecord'])
    with Image.open(H['checked'](entry['ownedArtwork'])) as art:
        if art.mode != 'RGBA' or art.size != tuple(4 * dim for dim in entry['frames'][0]['nativeSize']):
            raise ValueError(f'Original item {scene} must be registered against its 4× art')
        crop = art.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
        master = art.crop(crop).convert('RGBa')
    pictures = {}
    for row in entry['frames']:
        index, representative = row['index'], row['representative']
        pictures[index] = (place_art(master, scene, row) if index == representative
                           else pictures[representative])
    output, _, decoded = CODEC['replace_frames'](bytes(original), pictures)
    directory = HERE / str(scene)
    dimg = H['persist'](directory / Path(entry['nativePath']).name, output, check)
    frames, measurements, groups = [], [], {}
    for native, picture in decoded:
        index = native['index']
        row = entry['frames'][index]
        if ([native['width'], native['height']], native['frameOffset']) != (row['nativeSize'], row['nativeOffset']):
            raise ValueError(f'Native frame window changed in {scene}/{index}')
        token = (picture.size, H['hash_bytes'](picture.tobytes()))
        if groups.setdefault(token, index) != row['representative']:
            raise ValueError(f'Native repeated phase order changed in {scene}/{index}')
        try:
            coverage = inspect_coverage(row['sourceAlpha'], picture)
        except ValueError as e:
            raise ValueError(f'Item {scene}, frame {index}: {e}') from e
        frames.append({'index': index, **H['persist_png'](directory / f'native-{index:02}.png', picture, check)})
        measurements.append({'index': index, 'originalArtworkAlpha': coverage, 'lightPhase': row['phase'],
                             'nativeOffset': row['nativeOffset'], 'representative': row['representative']})
    item = {'sceneId': scene, 'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'],
            **dimg, 'frames': frames}
    return item, measurements, decoded


def export(source, check):
    items, evidence = [], []
    preview = Image.new('RGBA', (644, 70 * len(source['items'])), '#23403e')
    draw = ImageDraw.Draw(preview)
    for row, entry in enumerate(source['items']):
        item, measurements, decoded = build(entry, check)
        items.append(item)
        evidence.append({'sceneId': item['sceneId'], 'frames': measurements})
        canvas_y = 70 * row
        draw.text((10, canvas_y + 20), str(item['sceneId']), fill='#ffe9ab')
        for native, art in decoded:
            x, y = native['frameOffset']
            cell = 36 + native['index'] * 74
            preview.alpha_composite(art, (cell + x, canvas_y + y))
    contact = H['persist_png'](HERE / 'native-contact.png', preview.convert('RGB'), check)
    H['persist_json'](HERE / 'render-evidence.json', {'nativeScaleContact': contact, 'items': evidence}, check)
    H['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'sourceGeometry': H['evidence'](SOURCE), 'items': items,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    print(f'Verified {len(items)} original pickups and {sum(len(item["frames"]) for item in items)} native positions.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--check', action='store_true')
    options = parser.parse_args()
    if options.capture:
        H['persist_json'](SOURCE, capture(), SOURCE.exists())
    source = H['load'](SOURCE)
    if options.verify_source and capture() != source:
        raise ValueError('The archived native pickup geometry changed')
    export(source, options.check)
