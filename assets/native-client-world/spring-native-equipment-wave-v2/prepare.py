"""Rebuild the remaining basic pickups and two combat tools with native timing slots."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
PREVIOUS = runpy.run_path(str(HERE.parent / 'spring-native-equipment-wave-v1/prepare.py'))
H, CODEC, READER = (PREVIOUS[key] for key in ('H', 'CODEC', 'READER'))
ROOT = H['ROOT']
GEOMETRY = HERE / 'source-geometry.json'
PINS, SOURCE_DATA, CATALOG = (PREVIOUS[key] for key in ('PINS', 'SOURCE_DATA', 'CATALOG'))
SHORT_PULSE = (0, 1, 2, 1, 0, 1, 2)
STYLES = {
    # Natural body height cap, minimum rise above the body, glint X and glow RGB.
    3: (39, 3, 15, (255, 213, 132)),
    4: (45, 3, 27, (145, 238, 255)),
    7: (39, 2, 11, (243, 136, 203)),
    23: (39, 3, 30, (255, 206, 103)),
    28: (44, 3, 20, (244, 175, 123)),
}


def capture():
    inputs = {name: (SOURCE_DATA / name).read_bytes() for name in PINS}
    if {name: H['hash_bytes'](data) for name, data in inputs.items()} != PINS:
        raise ValueError('The archived pickup package no longer matches its pinned inputs')
    package = inputs['object.pkg']
    indexed = {row['path'].replace('\\', '/').lower(): row
               for row in READER.parse_index(inputs['object.idx'], len(package))['entries']}
    masters = {row['sceneId']: row for row in H['load'](CATALOG)['pieces']}
    items = []
    for scene in STYLES:
        path = f'object/item/item{scene}_stand.img'
        original, compressed_sha = READER.unpack_resource(package, indexed[path])
        info, _ = CODEC['inspect_native'](original, metadata_only=True)
        art = masters[scene]
        phases = (*SHORT_PULSE, 1) if scene == 7 else SHORT_PULSE
        if (info['directions'] != 1 or info['trailingByteLength']
                or info['frameCount'] != len(phases) or art['sourceAnimationFrameCount'] != len(phases)):
            raise ValueError(f'Unexpected draw sequence in {path}')
        headers, frames, classes = [], [], {}
        cursor = 0
        for slot, phase in zip(info['frames'], phases, strict=True):
            i = slot['index']
            if slot['empty'] or slot['pixelMode'] != 3:
                raise ValueError(f'Unsupported position {scene}/{i}')
            if i == 0 and any(slot[key] != art['sourceFirstFrame'][key] for key in (
                    'width', 'height', 'frameOffset', 'encodedPixelSha256')):
                raise ValueError(f'Original artwork registration differs for {path}')
            start = slot['pixelDataOffset']
            headers.append({'offset': cursor, 'hex': original[cursor:start].hex()})
            cursor = start + slot['pixelByteLength']
            decoded = CODEC['decode_native_frame'](original, slot)
            fingerprint = (decoded.size, H['hash_bytes'](decoded.tobytes()))
            frames.append({'index': i, 'nativeSize': list(decoded.size), 'nativeOffset': slot['frameOffset'],
                           'sourceAlpha': H['coverage'](decoded.getchannel('A')), 'lightPhase': phase,
                           'representative': classes.setdefault(fingerprint, i)})
        if cursor != len(original):
            raise ValueError(f'Unparsed native sequence trailer for {path}')
        items.append({'sceneId': scene, 'nativePath': path, 'sourceSha256': H['hash_bytes'](original),
                      'sourceCompressedSha256': compressed_sha, 'sourceLength': len(original),
                      'headers': headers, 'frames': frames,
                      'ownedArtwork': {key: art[key] for key in ('file', 'sha256', 'derivedFrom')},
                      'ownedArtworkRecord': H['evidence'](ROOT / (art['file'] + '.provenance.json'))})
    return {'schemaVersion': 1, 'sourcePackageSha256': PINS['object.pkg'],
            'sourceIndexSha256': PINS['object.idx'], 'items': items}


def light_phase(body, phase):
    offsets = ((0, 0, 0), (-16, 8, 8), (8, 13, 24))[phase]
    *rgb, alpha = body.split()
    rgb = [channel.point(lambda x: min(255, max(0, x + round(shift * min(x, 112) / 112))))
           for channel, shift in zip(rgb, offsets, strict=True)]
    return Image.merge('RGBA', (*rgb, alpha))


def glint(size, x, span, color, phase):
    # Keep the drifting motes separate from the silhouette of the item itself.
    scale = 4
    spark = Image.new('RGBA', tuple(scale * d for d in size))
    draw = ImageDraw.Draw(spark)
    center = scale * (x + (0, 1, -1)[phase])
    peak = 4
    edge = scale * span
    opacity = (104, 122, 158)[phase]
    shade = (*color, opacity)
    draw.ellipse((center - 3, peak - 4, center + 4, peak + 2), fill=shade)
    if edge >= 20:
        draw.ellipse((center + 3, edge - 9, center + 7, edge - 4), fill=(*color, opacity // 2))
    return spark.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')


def paint(master, scene, row):
    width, height = row['nativeSize']
    index, phase = (row[key] for key in ('index', 'lightPhase'))
    body_cap, rise, spark_x, glow = STYLES[scene]
    body_height = min(body_cap, height - rise)
    body_top = height - body_height
    body = master.resize((width, body_height), Image.Resampling.LANCZOS)
    if index in (3, 4) and scene != 7:
        # These native positions have a second silhouette within the same lighting cycle.
        body = body.transform(body.size, Image.Transform.AFFINE,
                              (1, -1.2 / body_height, 1.2, 0, 1, 0), Image.Resampling.BICUBIC)
    body = light_phase(body.convert('RGBA'), phase)
    picture = Image.new('RGBA', (width, height))
    picture.alpha_composite(body, (0, body_top))
    if scene == 7:
        halo = picture.getchannel('A').filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
        halo = halo.point(lambda a: round(a * 0.13))
        underlay = Image.new('RGBA', picture.size, glow)
        underlay.putalpha(halo)
        underlay.alpha_composite(picture)
        picture = underlay
    highlight = glint((width, height), spark_x, body_top + 1, glow, phase)
    highlight.alpha_composite(picture)
    return highlight


def bake(entry, check):
    original = bytearray(entry['sourceLength'])
    for row in entry['headers']:
        begin, header = row['offset'], bytes.fromhex(row['hex'])
        original[begin:begin + len(header)] = header
    H['checked'](entry['ownedArtworkRecord'])
    with Image.open(H['checked'](entry['ownedArtwork'])) as image:
        if image.mode != 'RGBA' or image.size != tuple(4 * pixel for pixel in entry['frames'][0]['nativeSize']):
            raise ValueError('Expected a registered 4× original pickup PNG')
        bounds = image.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
        master = image.crop(bounds).convert('RGBa')
    scene = entry['sceneId']
    pictures = {}
    for row in entry['frames']:
        index = row['index']
        first = row['representative']
        pictures[index] = paint(master, scene, row) if index == first else pictures[first]
    output, _, frames = CODEC['replace_frames'](bytes(original), pictures)
    directory = HERE / str(scene)
    record = H['persist'](directory / Path(entry['nativePath']).name, output, check)
    measurements, classes, png = [], {}, []
    for native, rendered in frames:
        index = native['index']
        row = entry['frames'][index]
        rgba = (rendered.size, H['hash_bytes'](rendered.tobytes()))
        if (classes.setdefault(rgba, index) != row['representative'] or native['frameOffset'] != row['nativeOffset']
                or list(rendered.size) != row['nativeSize']):
            raise ValueError(f'Native draw order, frame geometry or aliases changed for item {scene}/{index}')
        try:
            coverage = PREVIOUS['inspect_coverage'](row['sourceAlpha'], rendered)
        except ValueError as error:
            raise ValueError(f'Item {scene}/{index}: {error}') from error
        measurements.append({'index': index, 'actualAlpha': coverage, 'lightPhase': row['lightPhase']})
        png.append({'index': index, **H['persist_png'](directory / f'native-{index:02}.png', rendered, check)})
    return {'sceneId': scene, 'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'],
            **record, 'frames': png}, measurements, frames


def export(source, check):
    preview = Image.new('RGBA', (644, 74 * len(source['items'])), '#23403e')
    draw = ImageDraw.Draw(preview)
    items, measurements = [], []
    for row, entry in enumerate(source['items']):
        item, stats, frames = bake(entry, check)
        y = 74 * row
        draw.text((10, y + 20), str(item['sceneId']), fill='#ffe9ab')
        items.append(item)
        measurements.append({'sceneId': item['sceneId'], 'frames': stats})
        for native, picture in frames:
            x, offset_y = native['frameOffset']
            preview.alpha_composite(picture, (36 + 74 * native['index'] + x, y + offset_y))
    contact = H['persist_png'](HERE / 'native-contact.png', preview.convert('RGB'), check)
    H['persist_json'](HERE / 'render-evidence.json', {'nativeScaleContact': contact, 'items': measurements}, check)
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
    arguments = parser.parse_args()
    if arguments.capture:
        H['persist_json'](GEOMETRY, capture(), GEOMETRY.exists())
    data = H['load'](GEOMETRY)
    if arguments.verify_source and capture() != data:
        raise ValueError('The archived native pickup geometry changed')
    export(data, arguments.check)
