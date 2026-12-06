"""Register the redrawn original jade wrench and cloud dagger in native idle frames."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
FIRST = runpy.run_path(str(HERE.parent / 'spring-native-equipment-wave-v1/prepare.py'))
H, CODEC, READER = (FIRST[key] for key in ('H', 'CODEC', 'READER'))
ROOT = H['ROOT']
PINS, SOURCE_DATA, CATALOG = (FIRST[key] for key in ('PINS', 'SOURCE_DATA', 'CATALOG'))
GEOMETRY = HERE / 'source-geometry.json'
ITEMS = (24, 27)
PHASES = (0, 1, 2, 1, 0, 1, 2)


def capture():
    source = {name: (SOURCE_DATA / name).read_bytes() for name in PINS}
    if {name: H['hash_bytes'](blob) for name, blob in source.items()} != PINS:
        raise ValueError('Archived pickup package no longer matches the pinned input')
    package = source['object.pkg']
    entries = {row['path'].replace('\\', '/').lower(): row
               for row in READER.parse_index(source['object.idx'], len(package))['entries']}
    art = {row['sceneId']: row for row in H['load'](CATALOG)['pieces']}
    result = []
    for scene in ITEMS:
        path = f'object/item/item{scene}_stand.img'
        raw, compressed = READER.unpack_resource(package, entries[path])
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if meta['directions'] != 1 or meta['trailingByteLength'] or meta['frameCount'] != len(PHASES):
            raise ValueError(f'Unexpected native pickup sequence {scene}')
        headers, frames, seen = [], [], {}
        end = 0
        for frame, phase in zip(meta['frames'], PHASES, strict=True):
            i = frame['index']
            if frame['empty'] or frame['pixelMode'] != 3:
                raise ValueError(f'Unexpected native draw mode at {scene}/{i}')
            if i == 0 and any(frame[key] != art[scene]['sourceFirstFrame'][key] for key in (
                    'width', 'height', 'frameOffset', 'encodedPixelSha256')):
                raise ValueError('Native frame differs from the original character-art reference record')
            start = frame['pixelDataOffset']
            headers.append({'offset': end, 'hex': raw[end:start].hex()})
            end = start + frame['pixelByteLength']
            image = CODEC['decode_native_frame'](raw, frame)
            key = (image.size, H['hash_bytes'](image.tobytes()))
            frames.append({'index': i, 'nativeSize': list(image.size), 'nativeOffset': frame['frameOffset'],
                           'sourceAlpha': H['coverage'](image.getchannel('A')), 'lightPhase': phase,
                           'representative': seen.setdefault(key, i)})
        if end != len(raw):
            raise ValueError('Unexpected source trailer')
        result.append({'sceneId': scene, 'nativePath': path, 'sourceSha256': H['hash_bytes'](raw),
                       'sourceCompressedSha256': compressed, 'sourceLength': len(raw),
                       'headers': headers, 'frames': frames,
                       'generationRecord': H['evidence'](HERE / f'{scene}-master.png.generation.json')})
    return {'schemaVersion': 1, 'sourcePackageSha256': PINS['object.pkg'],
            'sourceIndexSha256': PINS['object.idx'], 'items': result}


def paint(master, scene, frame):
    width, height = frame['nativeSize']
    i, phase = frame['index'], frame['lightPhase']
    picture = Image.new('RGBA', (width, height))
    # Keep one horizontal pixel of room for the faint authored metal edge.
    body_width = width - 1
    if scene == 24 and i == 4:
        body_width -= 1
    if scene == 27 and i in (3, 4):
        body_width += 1
    body = master.resize((body_width, height), Image.Resampling.LANCZOS)
    if i in (3, 4, 5):
        tilt = -0.75 if i == 5 else 0.9
        body = body.transform(body.size, Image.Transform.AFFINE,
                              (1, -tilt / height, tilt, 0, 1, 0), Image.Resampling.BICUBIC)
    red, green, blue, alpha = body.convert('RGBA').split()
    shifts = ((0, 0, 0), (-15, 9, 10), (8, 12, 24))[phase]
    rgb = [channel.point(lambda v: min(255, max(0, v + round(shift * min(112, v) / 112))))
           for channel, shift in zip((red, green, blue), shifts, strict=True)]
    picture.alpha_composite(Image.merge('RGBA', (*rgb, alpha)), ((width - body_width) // 2, 0))
    if scene == 24:
        # A soft jade edge supports the heavier tool at native size, with clear open jaws.
        alpha = picture.getchannel('A').filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.55))
        halo = Image.new('RGBA', picture.size, ((112, 204, 167), (130, 227, 182), (167, 244, 216))[phase])
        strength = 0.14 if i in (3, 4, 5) else 0.21
        halo.putalpha(alpha.point(lambda a: round(a * strength)))
        halo.alpha_composite(picture)
        picture = halo
    return picture


def convert(row, check):
    scene = row['sceneId']
    receipt = H['load'](H['checked'](row['generationRecord']))
    H['checked'](receipt['prompt'])
    if len(receipt['inputs']) != 1:
        raise ValueError('Expected one pinned original artwork reference')
    H['checked'](receipt['inputs'][0])
    with Image.open(H['checked'](receipt['output'])) as generated:
        if generated.mode != 'RGBA' or generated.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Generated RGBA needs painted content and a transparent background')
        crop = generated.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
        master = generated.crop(crop).convert('RGBa')
    snapshot = bytearray(row['sourceLength'])
    for span in row['headers']:
        offset, data = span['offset'], bytes.fromhex(span['hex'])
        snapshot[offset:offset + len(data)] = data
    pictures = {}
    for frame in row['frames']:
        i, first = frame['index'], frame['representative']
        pictures[i] = paint(master, scene, frame) if i == first else pictures[first]
    encoded, _, decoded = CODEC['replace_frames'](bytes(snapshot), pictures)
    output = HERE / str(scene)
    container = H['persist'](output / Path(row['nativePath']).name, encoded, check)
    previews, stats, seen = [], [], {}
    for native, rendered in decoded:
        i = native['index']
        frame = row['frames'][i]
        key = (rendered.size, H['hash_bytes'](rendered.tobytes()))
        if (native['frameOffset'] != frame['nativeOffset'] or list(rendered.size) != frame['nativeSize']
                or seen.setdefault(key, i) != frame['representative']):
            raise ValueError(f'Native placement or repetition changed in item {scene}/{i}')
        try:
            coverage = FIRST['inspect_coverage'](frame['sourceAlpha'], rendered)
        except ValueError as error:
            raise ValueError(f'Item {scene}/{i}: {error}') from error
        stats.append({'index': i, 'actualAlpha': coverage, 'lightPhase': frame['lightPhase']})
        previews.append({'index': i, **H['persist_png'](output / f'native-{i:02}.png', rendered, check)})
    return {'sceneId': scene, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
            **container, 'frames': previews}, stats, decoded


def export(source, check):
    preview = Image.new('RGBA', (570, 144), '#23403e')
    draw = ImageDraw.Draw(preview)
    items, measurements = [], []
    for row, entry in enumerate(source['items']):
        item, stats, decoded = convert(entry, check)
        y = 72 * row
        draw.text((10, y + 20), str(entry['sceneId']), fill='#ffe9ab')
        for native, art in decoded:
            x, offset = native['frameOffset']
            preview.alpha_composite(art, (36 + 74 * native['index'] + x, y + offset))
        items.append(item)
        measurements.append({'sceneId': entry['sceneId'], 'frames': stats})
    contact = H['persist_png'](HERE / 'native-contact.png', preview.convert('RGB'), check)
    H['persist_json'](HERE / 'render-evidence.json', {'nativeScaleContact': contact, 'items': measurements}, check)
    H['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'sourceGeometry': H['evidence'](GEOMETRY), 'items': items,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    print(f'Verified {len(items)} original redrawn pickups and {sum(len(item["frames"]) for item in items)} native positions.')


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
