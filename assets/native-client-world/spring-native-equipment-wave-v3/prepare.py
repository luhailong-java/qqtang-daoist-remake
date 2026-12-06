"""Register four original special pickups in their exact native draw sequence."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
PREVIOUS = runpy.run_path(str(HERE.parent / 'spring-native-equipment-wave-v2/prepare.py'))
FIRST = PREVIOUS['PREVIOUS']
H, CODEC, READER = (PREVIOUS[key] for key in ('H', 'CODEC', 'READER'))
ROOT = H['ROOT']
PINS, SOURCE_DATA, CATALOG = (PREVIOUS[key] for key in ('PINS', 'SOURCE_DATA', 'CATALOG'))
GEOMETRY = HERE / 'source-geometry.json'
PULSE = PREVIOUS['SHORT_PULSE']
# Body height above the native foot, glint anchor, light color, draw phases.
STYLE = {
    21: (37, 21, (165, 237, 158), PULSE),
    25: (34, 24, (255, 213, 176), PULSE),
    47: (45, 27, (255, 207, 131), (0, 2, 1, 0, 2, 1)),
    61: (37, 24, (255, 175, 101), PULSE),
}


def capture():
    data = {name: (SOURCE_DATA / name).read_bytes() for name in PINS}
    if {name: H['hash_bytes'](blob) for name, blob in data.items()} != PINS:
        raise ValueError('The archived pickup package no longer matches its pinned inputs')
    package = data['object.pkg']
    entries = {row['path'].replace('\\', '/').lower(): row
               for row in READER.parse_index(data['object.idx'], len(package))['entries']}
    art = {row['sceneId']: row for row in H['load'](CATALOG)['pieces']}
    groups = []
    for scene, (_, _, _, phases) in STYLE.items():
        entry = entries[f'object/item/item{scene}_stand.img']
        native_path = entry['path'].replace('\\', '/')
        raw, compressed = READER.unpack_resource(package, entry)
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        anchor = art[scene]
        if (meta['directions'] != 1 or meta['trailingByteLength'] or meta['frameCount'] != len(phases)
                or anchor['sourceAnimationFrameCount'] != len(phases)):
            raise ValueError(f'Unexpected native pickup animation: {native_path}')
        frames, headers, unique = [], [], {}
        end = 0
        for slot, phase in zip(meta['frames'], phases, strict=True):
            i = slot['index']
            if slot['empty'] or slot['pixelMode'] != 3:
                raise ValueError(f'Unsupported native pickup frame {scene}/{i}')
            if i == 0 and any(slot[key] != anchor['sourceFirstFrame'][key] for key in (
                    'width', 'height', 'frameOffset', 'encodedPixelSha256')):
                raise ValueError(f'The native first frame differs from the original art registration: {native_path}')
            start = slot['pixelDataOffset']
            headers.append({'offset': end, 'hex': raw[end:start].hex()})
            end = start + slot['pixelByteLength']
            visible = CODEC['decode_native_frame'](raw, slot)
            token = (visible.size, H['hash_bytes'](visible.tobytes()))
            frames.append({'index': i, 'nativeSize': list(visible.size), 'nativeOffset': slot['frameOffset'],
                           'sourceAlpha': H['coverage'](visible.getchannel('A')), 'lightPhase': phase,
                           'representative': unique.setdefault(token, i)})
        if end != len(raw):
            raise ValueError('Unexpected bytes after the final raster')
        groups.append({'sceneId': scene, 'nativePath': native_path, 'sourceSha256': H['hash_bytes'](raw),
                       'sourceCompressedSha256': compressed, 'sourceLength': len(raw),
                       'frames': frames, 'headers': headers,
                       'ownedArtwork': {key: anchor[key] for key in ('file', 'sha256', 'derivedFrom')},
                       'ownedArtworkRecord': H['evidence'](ROOT / (anchor['file'] + '.provenance.json'))})
    return {'schemaVersion': 1, 'sourcePackageSha256': PINS['object.pkg'],
            'sourceIndexSha256': PINS['object.idx'], 'items': groups}


def paint(master, scene, frame):
    width, height = frame['nativeSize']
    index, phase = frame['index'], frame['lightPhase']
    body_limit, spark_x, glow, _ = STYLE[scene]
    body_height = min(body_limit, height - 3)
    body_top = height - body_height
    body = master.resize((width, body_height), Image.Resampling.LANCZOS)
    if index in (3, 4):
        # The late float has a small leading tilt, with the weight at the bottom of the sprite.
        tilt = 0.9 if scene == 47 else 1.2
        body = body.transform(body.size, Image.Transform.AFFINE,
                              (1, -tilt / body_height, tilt, 0, 1, 0), Image.Resampling.BICUBIC)
    lit = PREVIOUS['light_phase'](body.convert('RGBA'), phase)
    picture = Image.new('RGBA', (width, height))
    picture.alpha_composite(lit, (0, body_top))
    if scene == 47:
        border = picture.getchannel('A').filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.55))
        border = border.point(lambda a: round(a * 0.11))
        halo = Image.new('RGBA', picture.size, glow)
        halo.putalpha(border)
        halo.alpha_composite(picture)
        picture = halo
    if scene == 21 and index == 6:
        # Preserve the distinct return flash of the lens with a second glint position.
        spark_x -= 3
    spark = PREVIOUS['glint'](picture.size, spark_x, body_top + 1, glow, phase)
    if scene == 47 and index == 3:
        # On the low pulse, only the faint rim reaches the top row in the source window.
        lowered = Image.new('RGBA', spark.size)
        lowered.alpha_composite(spark, (0, 1))
        spark = lowered
    spark.alpha_composite(picture)
    return spark


def convert(row, check):
    scene = row['sceneId']
    H['checked'](row['ownedArtworkRecord'])
    with Image.open(H['checked'](row['ownedArtwork'])) as image:
        if image.mode != 'RGBA' or image.size != tuple(4 * d for d in row['frames'][0]['nativeSize']):
            raise ValueError('Expected a registered original pickup in its 4× window')
        alpha_bounds = image.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
        master = image.crop(alpha_bounds).convert('RGBa')
    snapshot = bytearray(row['sourceLength'])
    for header in row['headers']:
        offset, data = header['offset'], bytes.fromhex(header['hex'])
        snapshot[offset:offset + len(data)] = data
    pictures = {}
    for frame in row['frames']:
        i, first = frame['index'], frame['representative']
        pictures[i] = paint(master, scene, frame) if i == first else pictures[first]
    encoded, _, decoded = CODEC['replace_frames'](bytes(snapshot), pictures)
    output = HERE / str(scene)
    dimg = H['persist'](output / Path(row['nativePath']).name, encoded, check)
    previews, stats, classes = [], [], {}
    for native, art in decoded:
        i = native['index']
        frame = row['frames'][i]
        fingerprint = (art.size, H['hash_bytes'](art.tobytes()))
        if (native['frameOffset'] != frame['nativeOffset'] or list(art.size) != frame['nativeSize']
                or classes.setdefault(fingerprint, i) != frame['representative']):
            raise ValueError(f'Native frame geometry or repetition changed at {scene}/{i}')
        try:
            coverage = FIRST['inspect_coverage'](frame['sourceAlpha'], art)
        except ValueError as error:
            raise ValueError(f'Item {scene}/{i}: {error}') from error
        previews.append({'index': i, **H['persist_png'](output / f'native-{i:02}.png', art, check)})
        stats.append({'index': i, 'actualAlpha': coverage, 'lightPhase': frame['lightPhase']})
    return {'sceneId': scene, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
            **dimg, 'frames': previews}, stats, decoded


def export(contract, check):
    preview = Image.new('RGBA', (588, 74 * len(contract['items'])), '#23403e')
    draw = ImageDraw.Draw(preview)
    items, reports = [], []
    for row, item in enumerate(contract['items']):
        registered, stats, frames = convert(item, check)
        y = 74 * row
        draw.text((10, y + 20), str(item['sceneId']), fill='#ffe9ab')
        for native, art in frames:
            left, top = native['frameOffset']
            preview.alpha_composite(art, (36 + 74 * native['index'] + left, y + top))
        items.append(registered)
        reports.append({'sceneId': item['sceneId'], 'frames': stats})
    contact = H['persist_png'](HERE / 'native-contact.png', preview.convert('RGB'), check)
    H['persist_json'](HERE / 'render-evidence.json', {'nativeScaleContact': contact, 'items': reports}, check)
    H['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'sourceGeometry': H['evidence'](GEOMETRY), 'items': items,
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
        H['persist_json'](GEOMETRY, capture(), GEOMETRY.exists())
    source = H['load'](GEOMETRY)
    if options.verify_source and capture() != source:
        raise ValueError('The archived native pickup geometry changed')
    export(source, options.check)
