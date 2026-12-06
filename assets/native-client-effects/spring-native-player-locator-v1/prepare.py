"""Build the jade local-player pointer and its independent pulsing gold light."""

import argparse
import ast
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parents[1] / 'maps/spring-native-production-motion-v1/prepare.py'))
CODEC = MOTION['CODEC']
GEOMETRY = HERE / 'source-geometry.json'
MASTER = HERE / 'master.png'
RECEIPT = HERE / 'master.png.generation.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EFFECT = 'effect/playerArrow.eff'
OUTER, INNER = 127, 128
REFERENCES = ['assets/maps/common/pieces/17137-jade-left-arrow-tile.png',
              'assets/ui/jade-parchment-v1/jade-primary.png']
LANCZOS = Image.Resampling.LANCZOS


def capture_source():
    source = MOTION['SOURCE']
    index = (source / 'object.idx').read_bytes()
    package = (source / 'object.pkg').read_bytes()
    packed = {entry['path'].lower(): entry for entry in MOTION['READER'].parse_index(index, len(package))['entries']}
    with ZipFile(source / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        effect = archive.read(PREFIX + EFFECT)
        pattern = rb"['\"]magic(127|128)['\"]"
        consumers = [name.removeprefix(PREFIX) for name in archive.namelist()
                     if name.startswith(PREFIX) and name.endswith('.eff') and re.search(pattern, archive.read(name))]
    version, tracks, _ = ast.literal_eval(effect.decode('ascii'))
    tracks_evidence = [{'resourceId': slot[0], 'trackKey': slot[1][0], 'configKeys': [[t, row[-1]] for t, row in keys]}
                       for slot, keys in tracks]
    if (version != 9 or EFFECT.encode() + b'\0' not in exe or consumers != [EFFECT]
            or [(row['resourceId'], row['trackKey']) for row in tracks_evidence] != [(INNER, 'magic128'), (OUTER, 'magic127')]
            or tracks_evidence[0]['configKeys'] != [[0, 1], [600, 1]]
            or tracks_evidence[1]['configKeys'] != [[0, 1], [300, 0], [600, 1]]):
        raise ValueError('The dedicated locator call target or layered opacity keys changed')
    resources = []
    for resource in (OUTER, INNER):
        native_path = f'object/magic/magic{resource:04d}.img'
        original, compressed = MOTION['READER'].unpack_resource(package, packed[native_path.replace('/', '\\')])
        template, _ = CODEC['inspect_native'](original, metadata_only=True)
        if (template['version'] != 65536 or template['frameCount'] != 6 or template['directions'] != 1
                or template['trailingByteLength'] or any(row['pixelMode'] != 3 or row['empty'] for row in template['frames'])):
            raise ValueError(f'Unsupported native player locator template for {resource}')
        source_frames, headers = [], []
        hashes = set()
        cursor = 0
        for frame in template['frames']:
            start = frame['pixelDataOffset']
            headers.append({'offset': cursor, 'hex': original[cursor:start].hex()})
            cursor = start + frame['pixelByteLength']
            image = CODEC['decode_native_frame'](original, frame)
            digest = MOTION['hash_bytes'](image.tobytes())
            hashes.add(digest)
            source_frames.append({'index': frame['index'], 'nativeSize': list(image.size),
                                  'nativeOffset': frame['frameOffset'],
                                  'sourceAlpha': MOTION['coverage'](image.getchannel('A')), 'sourceRgbaSha256': digest})
        if len(hashes) != template['frameCount'] or cursor != len(original):
            raise ValueError('Source locator needs independent packed positions and header-only framing')
        resources.append({'resourceId': resource, 'nativePath': native_path,
                          'sourceSha256': MOTION['hash_bytes'](original), 'sourceCompressedSha256': compressed,
                          'sourceLength': len(original), 'headers': headers, 'frames': source_frames})
    return {'sourceClientExeSha256': MOTION['hash_bytes'](exe), 'sourceIndexSha256': MOTION['hash_bytes'](index),
            'effect': {'nativePath': EFFECT, 'sha256': MOTION['hash_bytes'](effect), 'tracks': tracks_evidence},
            'items': resources}


def generation_evidence():
    data = MOTION['load'](RECEIPT)
    own = MOTION['evidence'](MASTER)
    if (data['sha256'] != own['sha256'] or data['bytes'] != MASTER.stat().st_size or data['output_path'] != own['file']
            or data['references'] != REFERENCES or data['ok'] is not True or data['used_openai_api_key'] is not True
            or data['model_requested'] != 'gpt-image-2.6-sunburst' or data['quality_requested'] != 'max'
            or data['background_requested'] != 'transparent'):
        raise ValueError('The actual locator master or its recorded generation inputs changed')
    return {'master': own, 'prompt': MOTION['evidence'](HERE / 'prompt-v1.txt'), 'receipt': MOTION['evidence'](RECEIPT),
            'references': [MOTION['evidence'](MOTION['ROOT'] / name) for name in REFERENCES]}


def separate():
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.size != (1536, 1024):
            raise ValueError('Expected a transparent two-cell locator atlas')
        parts = []
        for x in (0, 768):
            layer = sheet.crop((x, 0, x + 768, 1024))
            alpha = layer.getchannel('A').point([0 if a < 12 else a for a in range(256)])
            box = alpha.getbbox()
            if not box or min(box[0], box[1], 768 - box[2], 1024 - box[3]) < 12:
                raise ValueError('Each locator painting requires visible content and independent transparent gutters')
            layer.putalpha(alpha)
            parts.append(layer.crop(box).convert('RGBa'))
    return parts


def registered_inner(paint, position):
    width, height = position['nativeSize']
    image = paint.resize((width, height), LANCZOS).convert('RGBA')
    # Remove only the faint resize fringe. The original pointer needs a crisp silhouette at 18 pixels wide.
    image.putalpha(image.getchannel('A').point([0 if a < 42 else a for a in range(256)]))
    return image


def registered_outer(paint, position, arrow, arrow_position):
    width, height = position['nativeSize']
    full = paint.resize((width, height), LANCZOS).convert('RGBA')
    alpha = full.getchannel('A').filter(ImageFilter.GaussianBlur(0.56))
    light = Image.new('RGBA', (width, height), (230, 154, 52))
    light.putalpha(alpha.point([round(a * 23 / 255) for a in range(256)]))
    light.alpha_composite(paint.resize((width - 2, height - 2), LANCZOS).convert('RGBA'), (1, 1))
    offset = tuple(x - y for x, y in zip(arrow_position['nativeOffset'], position['nativeOffset'], strict=True))
    inset = Image.new('L', light.size)
    inset.paste(arrow.getchannel('A'), offset)
    inset = inset.filter(ImageFilter.GaussianBlur(0.55))
    reduced = bytes(a - round((mask / 255) * max(0, a - 92)) for a, mask in zip(
        light.getchannel('A').tobytes(), inset.tobytes(), strict=True
    ))
    light.putalpha(Image.frombytes('L', light.size, reduced))
    return light


def native_bytes(item, registered, check):
    header_only = bytearray(item['sourceLength'])
    for header in item['headers']:
        start, part = header['offset'], bytes.fromhex(header['hex'])
        header_only[start:start + len(part)] = part
    payload, _, decoded = CODEC['replace_frames'](bytes(header_only), registered)
    metrics, previews = [], []
    directory = HERE / str(item['resourceId'])
    distinct = set()
    for source, (stored, picture) in zip(item['frames'], decoded, strict=True):
        index = stored['index']
        offsets = stored['frameOffset']
        if (index, offsets, list(picture.size)) != (source['index'], source['nativeOffset'], source['nativeSize']):
            raise ValueError('A locator position changed its original native dimensions or signed pivot')
        now = MOTION['coverage'](picture.getchannel('A'))
        for old, new in zip(source['sourceAlpha'], now, strict=True):
            if (not new['box'] or max(abs(a - b) for a, b in zip(old['box'], new['box'], strict=True)) > 2
                    or abs(new['pixels'] / old['pixels'] - 1) > 0.12):
                raise ValueError(f'Native locator bounds or coverage differ at {item["resourceId"]}:{index}: {now}')
        distinct.add(MOTION['hash_bytes'](picture.tobytes()))
        previews.append({'index': index, **MOTION['persist_png'](directory / f'frame-{index}.png', picture, check)})
        metrics.append({'index': index, 'nativeOffset': offsets, 'sourceAlpha': source['sourceAlpha'], 'nativeAlpha': now})
    if len(distinct) != 6:
        raise ValueError('Original locator motion needs six independently positioned rasters')
    file = MOTION['persist'](directory / Path(item['nativePath']).name, payload, check)
    return {'resourceId': item['resourceId'], 'nativePath': item['nativePath'], 'sourceSha256': item['sourceSha256'],
            **file, 'frames': previews}, metrics, decoded


def export(geometry, check):
    generation = generation_evidence()
    arrow, light = separate()
    halo, pointer = geometry['items']
    cool = {row['index']: registered_inner(arrow, row) for row in pointer['frames']}
    warm = {row['index']: registered_outer(light, row, cool[row['index']], arrow_row)
            for row, arrow_row in zip(halo['frames'], pointer['frames'], strict=True)}
    outer, a_metrics, stored_outer = native_bytes(halo, warm, check)
    inner, b_metrics, stored_inner = native_bytes(pointer, cool, check)
    contact = Image.new('RGBA', (940, 504), '#263936')
    draw = ImageDraw.Draw(contact)
    for index, ((outer_row, outer_art), (inner_row, inner_art)) in enumerate(zip(stored_outer, stored_inner, strict=True)):
        x = 37 + index * 152
        for y, background in [(8, '#213c34'), (173, '#d7bc89'), (338, '#653728')]:
            card = Image.new('RGBA', (141, 156), background)
            anchor = (70, 121)
            outer_xy = tuple(a + b * 3 for a, b in zip(anchor, outer_row['frameOffset'], strict=True))
            inner_xy = tuple(a + b * 3 for a, b in zip(anchor, inner_row['frameOffset'], strict=True))
            card.alpha_composite(outer_art.resize((outer_art.width * 3, outer_art.height * 3), Image.Resampling.NEAREST), outer_xy)
            card.alpha_composite(inner_art.resize((inner_art.width * 3, inner_art.height * 3), Image.Resampling.NEAREST), inner_xy)
            contact.alpha_composite(card, (x, y))
            draw.text((x + 6, y + 139), str(index + 1), fill='#fff1d3' if y != 173 else '#211912')
    ref = MOTION['persist_png'](HERE / 'native-contact.png', contact.convert('RGB'), check)
    metrics = MOTION['persist_json'](HERE / 'render-evidence.json', {
        'items': [{'resourceId': OUTER, 'frames': a_metrics}, {'resourceId': INNER, 'frames': b_metrics}],
        'preview': ref,
    }, check)
    MOTION['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'sourceGeometry': MOTION['evidence'](GEOMETRY), 'generation': generation,
        'items': [outer, inner], 'renderEvidence': metrics, 'userVisualAccepted': False,
    }, check)
    print('Two original native player locator layers, 12 decoded source positions and signed anchors verified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    options = parser.parse_args()
    if options.capture:
        MOTION['persist_json'](GEOMETRY, capture_source(), GEOMETRY.exists())
    data = MOTION['load'](GEOMETRY)
    if options.verify_source and data != capture_source():
        raise ValueError('The original locator path, neighbors or registration changed')
    export(data, options.check)
