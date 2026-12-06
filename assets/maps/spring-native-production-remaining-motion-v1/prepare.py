"""Bind original map art to three additional registered standing animations."""

import argparse
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
CODEC = MOTION['CODEC']
GEOMETRY = HERE / 'source-geometry.json'
BRAZIER_MANIFEST = HERE.parent / 'spring-native-treasure-brazier-v2/manifest.json'
BUN_MANIFEST = HERE.parent / 'spring-native-production-motion-v1/manifest.json'
ARROW_ART = HERE.parent / 'animation-continuation-20261112/17137'
TARGET_PATHS = {
    14031: 'object/mapElem/box/elem31_stand.img',
    17018: 'object/mapElem/common/elem18_stand.img',
    17137: 'object/mapElem/common/elem137_stand.img',
}
DONORS = {14031: (10006, BRAZIER_MANIFEST, [0, 17]), 17018: (8018, BUN_MANIFEST, [0, 0])}
ARROW_REGIONS = ((6, 10, 19, 33), (19, 10, 24, 33), (24, 10, 29, 33), (29, 10, 34, 33))


def source_frames(raw):
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (meta['trailingByteLength'] or meta['version'] != 65536 or meta['directions'] != 1
            or any(row['pixelMode'] != 3 or row['empty'] for row in meta['frames'])):
        raise ValueError('Expected only populated mode-3 positions in one direction')
    frames, headers, canonical = [], [], {}
    cursor = 0
    for slot in meta['frames']:
        start = slot['pixelDataOffset']
        headers.append({'offset': cursor, 'hex': raw[cursor:start].hex()})
        cursor = start + slot['pixelByteLength']
        image = CODEC['decode_native_frame'](raw, slot)
        digest = MOTION['hash_bytes'](image.tobytes())
        frames.append({
            'index': slot['index'], 'nativeSize': list(image.size), 'nativeOffset': slot['frameOffset'],
            'sourceAlpha': MOTION['coverage'](image.getchannel('A')),
            'sourceRgbaSha256': digest, 'aliasOf': canonical.get(digest),
        })
        canonical.setdefault(digest, slot['index'])
    if cursor != len(raw):
        raise ValueError('Source evidence must only contain non-pixel frame headers')
    return frames, headers


def capture_geometry():
    archive_source = MOTION['SOURCE']
    index = (archive_source / 'object.idx').read_bytes()
    package = (archive_source / 'object.pkg').read_bytes()
    packed = {row['path'].lower(): row for row in MOTION['READER'].parse_index(index, len(package))['entries']}
    layout = {row['elementId']: row for row in MOTION['load'](MOTION['INDEX'])['elements']}
    with ZipFile(archive_source / 'QQTang-Local-v1.3.4.zip') as archive:
        program = archive.read(MOTION['ARCHIVE_MEMBER'])
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', program)
    classes = dict(zip(parts[1::2], parts[2::2], strict=True))

    def archived(element):
        path = layout[element]['candidatePath'].lower()
        raw, stream_hash = MOTION['READER'].unpack_resource(package, packed[path])
        if (MOTION['hash_bytes'](raw) != layout[element]['dimgSha256']
                or stream_hash != layout[element]['compressedStreamSha256']):
            raise ValueError(f'Stored art differs from the archived map production index at {element}')
        return path, raw

    targets = []
    for element, native_path in TARGET_PATHS.items():
        path, raw = archived(element)
        definition = layout[element]
        slot = classes[definition['className'].encode()]
        image_ids = re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', slot)
        variants = [p for p in packed if p.startswith(path.removesuffix('_stand.img') + '_')]
        if (path != native_path.lower().replace('/', '\\') or image_ids != [str(element).encode()]
                or variants != [path] or definition['usedByMapCount'] != 0 or definition['usedByMaps']):
            raise ValueError(f'Source registry, standing path or placement count differs at {element}')
        frames, headers = source_frames(raw)
        row = {
            'elementId': element, 'nativePath': native_path, 'sourceSha256': MOTION['hash_bytes'](raw),
            'sourceLength': len(raw), 'mapElementOffset': definition['mapElemOffsetRaw'], 'retainedMapPlacements': 0,
            'frames': frames, 'headers': headers,
        }
        if element in DONORS:
            donor_id, donor_manifest, delta = DONORS[element]
            donor_path, donor_raw = archived(donor_id)
            donor_frames, _ = source_frames(donor_raw)
            for target, donor in zip(frames, donor_frames, strict=True):
                offset_delta = [x - y for x, y in zip(target['nativeOffset'], donor['nativeOffset'], strict=True)]
                if (target['nativeSize'] != donor['nativeSize'] or offset_delta != delta
                        or target['sourceRgbaSha256'] != donor['sourceRgbaSha256']):
                    raise ValueError(f'Archived frames are no longer pixel-equivalent at {element}')
            row['sourceReuse'] = {
                'donorElementId': donor_id, 'sourcePath': donor_path.replace('\\', '/'),
                'sourceSha256': MOTION['hash_bytes'](donor_raw), 'targetOffsetDelta': delta,
                'containerIdentical': raw == donor_raw, 'donorManifest': MOTION['evidence'](donor_manifest),
            }
        else:
            row['ownedArrow'] = {
                'generationReceipt': MOTION['evidence'](ARROW_ART / 'sequence-v1.png.generation.json'),
                'sequenceManifest': MOTION['evidence'](ARROW_ART / 'sequence.json'),
                'dim': MOTION['evidence'](ARROW_ART / 'frames-compatible-x4/frame-000.png'),
                'lit': MOTION['evidence'](ARROW_ART / 'frames-compatible-x4/frame-004.png'),
            }
        targets.append(row)
    return {'sourceIndexSha256': MOTION['hash_bytes'](index),
            'registrySha256': MOTION['hash_bytes'](program), 'items': targets}


def reuse_original(row):
    reuse = row['sourceReuse']
    manifest = MOTION['load'](MOTION['checked'](reuse['donorManifest']))
    donor = next(item for item in manifest['items'] if item['elementId'] == reuse['donorElementId'])
    if donor['sourceSha256'] != reuse['sourceSha256'] or donor['nativePath'].lower() != reuse['sourcePath']:
        raise ValueError('The selected replacement no longer binds to the pixel-equivalent donor')
    payload = MOTION['checked'](donor).read_bytes()
    info, _ = CODEC['inspect_native'](payload, metadata_only=True)
    pictures = {}
    for source, output, art in zip(row['frames'], info['frames'], donor['frames'], strict=True):
        image = CODEC['decode_native_frame'](payload, output)
        with Image.open(MOTION['checked'](art)) as preview:
            difference = [x - y for x, y in zip(source['nativeOffset'], output['frameOffset'], strict=True)]
            if (source['index'] != art['index'] or source['index'] != output['index']
                    or source['nativeSize'] != list(image.size) or preview.size != image.size
                    or preview.mode != image.mode or preview.tobytes() != image.tobytes()
                    or difference != reuse['targetOffsetDelta']):
                raise ValueError('Donor art differs from its verified frame preview or target registration')
        pictures[output['index']] = image
    return pictures, payload


def arrow_phases(row):
    originals = row['ownedArrow']
    MOTION['checked'](originals['generationReceipt'])
    MOTION['checked'](originals['sequenceManifest'])
    with Image.open(MOTION['checked'](originals['dim'])) as original:
        dim, _ = MOTION['registration'](original, row['frames'][0])
    with Image.open(MOTION['checked'](originals['lit'])) as original:
        lit, _ = MOTION['registration'](original, row['frames'][-1])
    current = dim.copy()
    pictures = {0: current.copy()}
    for index, box in enumerate(ARROW_REGIONS, start=1):
        lit_motif = lit.crop(box)
        dim_motif = dim.crop(box)
        # Use the bright paint only where the carved jade is visibly illuminated. Preserve the backing tile.
        green_dim = dim_motif.getchannel('G').tobytes()
        green_lit = lit_motif.getchannel('G').tobytes()
        mask = Image.frombytes('L', lit_motif.size, bytes(
            min(255, max(0, 17 * (bright - dark - 6)))
            for dark, bright in zip(green_dim, green_lit, strict=True)
        ))
        current.paste(lit_motif, box, mask)
        pictures[index] = current.copy()
    return pictures


def verify_arrow(decoded):
    for index, ((_, before), (_, after)) in enumerate(zip(decoded[:-1], decoded[1:], strict=True)):
        box = ARROW_REGIONS[index]
        if before.getchannel('A').tobytes() != after.getchannel('A').tobytes():
            raise ValueError('The jade lighting phases changed the tile silhouette')
        previous = before.crop(box).getchannel('G').tobytes()
        latest = after.crop(box).getchannel('G').tobytes()
        if sum(int(b) - int(a) for a, b in zip(previous, latest, strict=True)) / len(previous) < 22:
            raise ValueError(f'Jade signal {index} does not visibly light up')
        redrawn = before.copy()
        redrawn.paste(after.crop(box), box)
        if redrawn.tobytes() != after.tobytes():
            raise ValueError(f'Jade signal {index} changed pixels beyond its own inlay')


def export_resource(row, check):
    template = bytearray(row['sourceLength'])
    for header in row['headers']:
        start, data = header['offset'], bytes.fromhex(header['hex'])
        template[start:start + len(data)] = data
    reuse = row.get('sourceReuse')
    pictures, donor = reuse_original(row) if reuse else (arrow_phases(row), None)
    native, _, decoded = CODEC['replace_frames'](bytes(template), pictures)
    if reuse and reuse['containerIdentical'] and native != donor:
        raise ValueError('The complete-stream alias failed byte-for-byte original art reuse')
    metrics, aliases, hashes, frames = [], {}, {}, []
    directory = HERE / str(row['elementId'])
    for (stored, image), expected in zip(decoded, row['frames'], strict=True):
        index = stored['index']
        if (index, list(image.size), stored['frameOffset']) != (
                expected['index'], expected['nativeSize'], expected['nativeOffset']):
            raise ValueError('Target frame registration differs after encoding')
        if reuse and image.tobytes() != pictures[index].tobytes():
            raise ValueError('Native encoding changed the pixel-equivalent donor art')
        coverage = MOTION['coverage'](image.getchannel('A'))
        for old, new in zip(expected['sourceAlpha'], coverage, strict=True):
            if (max(abs(a - b) for a, b in zip(old['box'], new['box'], strict=True)) > 1
                    or abs(new['pixels'] / old['pixels'] - 1) > 0.12):
                raise ValueError(f'Native frame coverage differs at {row["elementId"]}:{index}')
        alias = expected['aliasOf'] if expected['aliasOf'] is not None else index
        digest = MOTION['hash_bytes'](image.tobytes())
        if aliases.setdefault(alias, digest) != digest or hashes.setdefault(digest, alias) != alias:
            raise ValueError('Decoded package lost a source raster alias or distinct original pose')
        frames.append({'index': index, **MOTION['persist_png'](directory / f'frame-{index:02d}.png', image, check)})
        metrics.append({'index': index, 'nativeOffset': stored['frameOffset'], 'nativeAlpha': coverage})
    if not reuse:
        verify_arrow(decoded)
    output = MOTION['persist'](directory / Path(row['nativePath']).name, native, check)
    resource = {'elementId': row['elementId'], 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
                **output, 'frames': frames}
    return resource, metrics, decoded


def export(data, check):
    items, metrics = [], []
    contact = Image.new('RGBA', (812, 132 * len(data['items'])), '#253936')
    draw = ImageDraw.Draw(contact)
    for line, row in enumerate(data['items']):
        item, frame_metrics, decoded = export_resource(row, check)
        items.append(item)
        metrics.append({'elementId': item['elementId'], 'frames': frame_metrics})
        draw.text((10, line * 132 + 100), str(row['elementId']), fill='#f3ddb8')
        for i, (_, pic) in enumerate(decoded):
            scaled = pic.resize((2 * pic.width, 2 * pic.height), Image.Resampling.NEAREST)
            contact.alpha_composite(scaled, (98 + i * 132, (line + 1) * 132 - scaled.height - 5))
    preview = MOTION['persist_png'](HERE / 'native-contact.png', contact.convert('RGB'), check)
    evidence = MOTION['persist_json'](HERE / 'render-evidence.json', {'items': metrics, 'preview': preview}, check)
    MOTION['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': MOTION['evidence'](GEOMETRY),
                          'renderEvidence': evidence, 'items': items, 'userVisualAccepted': False}, check)
    print('Verified 3 registered standing paths with 14 decoded frame positions and preserved source offsets.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    options = parser.parse_args()
    if options.capture:
        MOTION['persist_json'](GEOMETRY, capture_geometry(), GEOMETRY.exists())
    source = MOTION['load'](GEOMETRY)
    if options.verify_source and source != capture_geometry():
        raise ValueError('Frozen archive and original art evidence no longer match')
    export(source, options.check)
