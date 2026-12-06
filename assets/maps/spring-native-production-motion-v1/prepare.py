"""Register existing original animated map art inside the exact native frame windows."""

import argparse
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODEC = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
READER = CODEC['reader']
GEOMETRY = HERE / 'source-geometry.json'
SOURCE = ROOT / '.artifacts/reference-inputs'
ANIMATION = ROOT / 'assets/native-client-maps/selected-v1/manifest.json'
INDEX = ROOT / 'assets/maps/production-index.json'
VERIFIED_FLAG = ROOT / 'assets/maps/spring-native-tutorial-bomb-completion-v1/manifest.json'
ARCHIVE_MEMBER = 'QQTang-Local/runtime/client-patched/object/mapElem/mapElem.py'
CANDIDATES = (9007, 9008, 3050, 3051, 17054, 17052, 17077, 14107, 17136, 17048, 8018, 17019, 14010)
ALPHA_LUT = [(((a * 32 + 127) // 255) * 255 + 16) // 32 for a in range(256)]


def hash_bytes(data):
    return sha256(data).hexdigest()


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hash_bytes(path.read_bytes())}


def checked(record):
    path = (ROOT / record['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or evidence(path)['sha256'] != record['sha256']:
        raise ValueError(f'Art evidence differs: {record["file"]}')
    return path


def load(path):
    return json.loads(path.read_bytes())


def persist(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Rebuilt output differs at {path.relative_to(ROOT)}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hash_bytes(data)}


def persist_json(path, value, check):
    return persist(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode(), check)


def persist_png(path, picture, check):
    stream = BytesIO()
    picture.save(stream, 'PNG', optimize=True)
    return persist(path, stream.getvalue(), check)


def coverage(alpha):
    histogram = alpha.histogram()
    return [{'box': list(alpha.point(lambda a: 255 if a >= level else 0).getbbox() or ()),
             'pixels': sum(histogram[level:])} for level in (8, 32)]


def source_geometry(ids):
    index = (SOURCE / 'object.idx').read_bytes()
    package = (SOURCE / 'object.pkg').read_bytes()
    original = {x['path'].lower(): x for x in READER.parse_index(index, len(package))['entries']}
    layout = {x['elementId']: x for x in load(INDEX)['elements']}
    artwork = {x.get('elementId'): x for x in load(ANIMATION)['items']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        registry = archive.read(ARCHIVE_MEMBER)
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(parts[1::2], parts[2::2]))
    resources = []
    for element in ids:
        row, art = layout[element], artwork[element]
        legacy = original[row['candidatePath'].lower()]
        slot = classes[f'QQTMapElem{element}'.encode()]
        if (re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', slot) != [str(element).encode()]
                or art['nativePath'].replace('/', '\\').lower() != row['candidatePath'].lower()
                or not row['usedByMapCount'] or row['referenceOnly'] is not True):
            raise ValueError(f'Unverified map registry or path at element {element}')
        raw, compressed_sha = READER.unpack_resource(package, legacy)
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        shared = None
        if element == 14010:
            shared = next(row for row in load(VERIFIED_FLAG)['items']
                          if row['nativePath'].lower() == 'object/mapelem/bomb/elem10_stand.img')
            if shared['sourceSha256'] != hash_bytes(raw):
                raise ValueError('The second corner flag path no longer has the identical original stream')
        if (hash_bytes(raw) != art['sourceSha256'] or hash_bytes(raw) != row['dimgSha256']
                or compressed_sha != row['compressedStreamSha256']
                or meta['trailingByteLength'] or meta['version'] != 65536
                or len(meta['frames']) != len(art['frames'])):
            raise ValueError(f'The retained packed stream changed at element {element}')
        frames, headers, seen = [], [], {}
        cursor = 0
        for pos, owned in zip(meta['frames'], art['frames'], strict=True):
            if pos['pixelMode'] != 3 or pos['empty'] or owned['index'] != pos['index']:
                raise ValueError(f'Incomplete original art or unsupported frame at {element}')
            start = pos['pixelDataOffset']
            headers.append({'offset': cursor, 'hex': raw[cursor:start].hex()})
            cursor = start + pos['pixelByteLength']
            decoded = CODEC['decode_native_frame'](raw, pos)
            raster = hash_bytes(decoded.tobytes())
            alias_of = seen.get(raster)
            seen.setdefault(raster, pos['index'])
            frames.append({'index': pos['index'], 'nativeSize': [pos['width'], pos['height']],
                           'nativeOffset': pos['frameOffset'], 'sourceAlpha': coverage(decoded.getchannel('A')),
                           'aliasOf': alias_of, 'art': shared['frames'][pos['index']] if shared else owned['derivedFrom']})
        if cursor != len(raw):
            raise ValueError('Snapshot must contain only known non-pixel framing bytes')
        resources.append({'elementId': element, 'nativePath': art['nativePath'],
                          'sourceSha256': hash_bytes(raw), 'sourceLength': len(raw), 'headers': headers,
                          'registryImageId': element, 'mapElementOffset': row['mapElemOffsetRaw'],
                          'footprintCells': row['footprintCells'], 'usedByMaps': row['usedByMaps'],
                          'sourceVariants': [entry['path'].replace('\\', '/')
                                             for key, entry in original.items()
                                             if key.startswith(row['candidatePath'].lower().split('_stand.img')[0] + '_')],
                          'originalSequence': evidence(VERIFIED_FLAG) if shared else art['candidateLineage']['sequenceManifest'],
                          'sharedInstalledFlag': {key: shared[key] for key in ('file', 'sha256')} if shared else None,
                          'frames': frames})
    return {'schemaVersion': 1, 'registry': {'archiveMember': ARCHIVE_MEMBER, 'sha256': hash_bytes(registry)},
            'sourceIndexSha256': hash_bytes(index), 'items': resources}


def registration(source_image, shape):
    width, height = shape['nativeSize']
    if source_image.mode != 'RGBA' or source_image.size != (4 * width, 4 * height):
        raise ValueError('Expected separately authored 4× transparent source art')
    box = source_image.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
    if not box:
        raise ValueError('No visible original art')
    owned = source_image.crop(box).convert('RGBa')
    left, top, right, bottom = shape['sourceAlpha'][0]['box']
    best = None
    for dw, dh, dx, dy in product((0, -1, 1), repeat=4):
        w, h, x, y = right - left + dw, bottom - top + dh, left + dx, top + dy
        if not (w > 0 and h > 0 and 0 <= x <= width - w and 0 <= y <= height - h):
            continue
        sx, sy = (4 * w / owned.width, 4 * h / owned.height)
        if not (0.88 <= sx <= 1.12 and 0.88 <= sy <= 1.12 and 0.90 <= sx / sy <= 1.10):
            continue
        patch = owned.resize((w, h), Image.Resampling.LANCZOS).convert('RGBA')
        candidate = Image.new('RGBA', (width, height))
        candidate.paste(patch, (x, y))
        matte = coverage(candidate.getchannel('A').point(ALPHA_LUT))
        if not all(row['box'] for row in matte):
            continue
        edge = [abs(a - b) for src, new in zip(shape['sourceAlpha'], matte, strict=True)
                for a, b in zip(src['box'], new['box'], strict=True)]
        area = [abs(new['pixels'] / src['pixels'] - 1)
                for src, new in zip(shape['sourceAlpha'], matte, strict=True)]
        error = (max(edge), max(area), sum(edge), sum(abs(x) for x in (dw, dh, dx, dy)))
        if best is None or error < best[0]:
            best = (error, candidate, {'sourceCrop4xLTRB': box, 'targetNativeXYWH': [x, y, w, h]})
    if not best or best[0][0] > 1 or best[0][1] > 0.12:
        raise ValueError(f'Authored appearance needs correction at exact source slot {shape["index"]} '
                         f'(best boundary/area delta {best[0][:2] if best else None})')
    return best[1], best[2]


def render(entry):
    checked(entry['originalSequence'])
    container = bytearray(entry['sourceLength'])
    for header in entry['headers']:
        start = header['offset']
        data = bytes.fromhex(header['hex'])
        container[start:start + len(data)] = data
    original, _ = CODEC['inspect_native'](bytes(container), metadata_only=True)
    pictures, adjustments = {}, {}
    shared = entry['sharedInstalledFlag']
    if shared:
        payload = checked(shared).read_bytes()
        flag, _ = CODEC['inspect_native'](payload, metadata_only=True)
        if len(payload) != len(container) or any(
                payload[part['offset']:part['offset'] + len(bytes.fromhex(part['hex']))] != bytes.fromhex(part['hex'])
                for part in entry['headers']):
            raise ValueError('Verified original flag replacement no longer has the identical native framing')
        if flag['frameCount'] != original['frameCount']:
            raise ValueError('Verified flag frame count changed')
    for row, shape in zip(original['frames'], entry['frames'], strict=True):
        i = shape['index']
        if (row['index'], row['frameOffset'], [row['width'], row['height']]) != (
                i, shape['nativeOffset'], shape['nativeSize']):
            raise ValueError('The actual template and frozen frame are inconsistent')
        path = checked(shape['art'])
        alias = shape['aliasOf']
        if shared:
            picture = CODEC['decode_native_frame'](payload, flag['frames'][i])
            with Image.open(path) as expected:
                if (expected.mode, expected.size, expected.tobytes()) != (picture.mode, picture.size, picture.tobytes()):
                    raise ValueError('Verified flag preview differs from its stored pixels')
            pictures[i] = picture
            adjustments[i] = {'source': 'Identical original stream, reuse of the verified 7010 replacement'}
        elif alias is not None:
            if entry['frames'][alias]['art']['sha256'] != shape['art']['sha256']:
                raise ValueError('An original alias must reuse that same authored drawing')
            pictures[i], adjustments[i] = pictures[alias], adjustments[alias]
        else:
            with Image.open(path) as picture:
                pictures[i], adjustments[i] = registration(picture, shape)

    if shared:
        decoded = [(row, pictures[row['index']]) for row in flag['frames']]
    else:
        payload, _, decoded = CODEC['replace_frames'](bytes(container), pictures)
    originals, produced, metrics = {}, {}, []
    for row, picture in decoded:
        shape = entry['frames'][row['index']]
        actual = coverage(picture.getchannel('A'))
        for source_alpha, now in zip(shape['sourceAlpha'], actual, strict=True):
            if (max(abs(a - b) for a, b in zip(source_alpha['box'], now['box'], strict=True)) > 1
                    or abs(now['pixels'] / source_alpha['pixels'] - 1) > 0.12):
                raise ValueError('Actual stored alpha failed exact-window review')
        canonical = shape['aliasOf'] if shape['aliasOf'] is not None else shape['index']
        digest = hash_bytes(picture.tobytes())
        if originals.setdefault(canonical, digest) != digest or produced.setdefault(digest, canonical) != canonical:
            raise ValueError('Original raster aliases or distinct animation positions were lost')
        metrics.append({'index': shape['index'], 'sourceAlpha': shape['sourceAlpha'], 'nativeAlpha': actual,
                        'registration': adjustments[shape['index']]})
    return payload, decoded, metrics


def export(data, check):
    items, metrics = [], []
    review = Image.new('RGBA', (1050, 183 * len(data['items'])), '#253936')
    text = ImageDraw.Draw(review)
    for r, entry in enumerate(data['items']):
        native, decoded, quality = render(entry)
        element = entry['elementId']
        directory = HERE / str(element)
        art_path = persist(directory / Path(entry['nativePath']).name, native, check)
        text.text((16, r * 183 + 12), str(element), fill='#f2dcb7')
        frames = []
        for col, (row, picture) in enumerate(decoded):
            frames.append({'index': row['index'], **persist_png(directory / f'frame-{row["index"]:02d}.png',
                                                                  picture, check)})
            thumb = picture.copy()
            thumb.thumbnail((157, 154), Image.Resampling.LANCZOS)
            review.alpha_composite(thumb, (80 + col * 157 + (157 - thumb.width) // 2,
                                           r * 183 + 162 - thumb.height))
        items.append({'elementId': element, 'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'],
                      **art_path, 'frames': frames})
        metrics.append({'elementId': element, 'mapFiles': entry['usedByMaps'], 'frames': quality})
    contact = persist_png(HERE / 'native-contact.png', review.convert('RGB'), check)
    persist_json(HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': metrics, 'contact': contact}, check)
    persist_json(HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': evidence(GEOMETRY),
                  'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    print(f'{len(items)} map objects, {sum(len(x["frames"]) for x in items)} decoded native frames, '
          'signed geometry, covered bounds and frame aliases verified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--survey', action='store_true')
    parser.add_argument('--capture', nargs='+', type=int)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    args = parser.parse_args()
    if args.survey:
        for entry in source_geometry(CANDIDATES)['items']:
            try:
                _, _, evidence_rows = render(entry)
                print(entry['elementId'], 'ready', len(evidence_rows))
            except ValueError as error:
                print(entry['elementId'], 'held', error)
    else:
        if args.capture:
            persist_json(GEOMETRY, source_geometry(args.capture), GEOMETRY.exists())
        data = load(GEOMETRY)
        if args.verify_source and source_geometry([row['elementId'] for row in data['items']]) != data:
            raise ValueError('The recorded native geometry differs from the pinned archive')
        export(data, args.check)
