"""Compile exact destruction slots for three tank props and three stone ornaments."""

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
TANK = runpy.run_path(str(HERE.parent / 'spring-native-tank-standing-continuation-v1/prepare.py'))
UTIL, CODEC, READER, ORIGINAL = (FIT[name] for name in ('UTIL', 'CODEC', 'READER', 'ORIGINAL'))
write, write_png, write_json = (UTIL[name] for name in ('write', 'write_png', 'write_json'))
digest, package, record = UTIL['digest'], UTIL['package'], UTIL['record']
key, coverage = MAP['key'], MAP['coverage']
ATLASES = {'tank': (2, 3), 'ornament': (3, 3), 'tank-cutout': (2, 3)}
TRACKS = {
    19038: ('tank', (None, 0, 1)),
    19043: ('tank', (None, 2, 3)),
    19033: ('tank', (None, 4, 5)),
    16102: ('ornament', (0, 1, 2)),
    3054: ('ornament', (None, 3, 4)),
    3055: ('ornament', (None, 6, 7)),
}
TANK_IDS = (19038, 19043, 19033)
REVISED = {(19038, 2): ('tank-cutout', 1), (19043, 2): ('tank-cutout', 3)}
FINE_MATTE_RADII = {(16102, 2): (-9,)}
SOFT_EDGES = {(19038, 2): ('left', 3), (19043, 2): ('bottom', 3)}
OPENING_DIR = MAP['ROOT'] / 'assets/native-client-maps/families-v1/decoded/object/mapElem/tank'
OPENING_IMAGES = {
    19038: OPENING_DIR / 'elem38_stand/frame-000.png',
    19043: OPENING_DIR / 'elem43_stand/frame-000.png',
    19033: HERE.parent / 'spring-native-tank-standing-continuation-v1/19033/native-00.png',
    3054: HERE.parent / 'spring-native-transparent-props-wave-v3/3054/native-00.png',
    3055: HERE.parent / 'spring-native-transparent-props-wave-v3/3055/native-00.png',
}


def tank_sources(pack_index, entries, catalog):
    properties_ref = UTIL['read'](TANK['PROPERTY_PROOF'])
    records = {row['id']: row for row in properties_ref['records']}
    uses = {ident: [] for ident in TANK_IDS}
    with ZipFile(MAP['SOURCE_ARCHIVE']) as archive:
        if archive.read(MAP['MAP_PREFIX'].removesuffix('map/') + 'data/object.idx') != pack_index:
            raise ValueError('Pinned packed index differs from reference')
        properties = archive.read(TANK['PROPERTY_MEMBER'])
        if digest(properties) != properties_ref['sourceSha256']:
            raise ValueError('Native property input differs from reference')
        executable = archive.read(TANK['CLIENT_MEMBER'])
        lookup = TANK['native_lookup'](executable)
        read = TANK['PE']['pe_reader'](executable)
        action_index = 6
        action_pointer, = struct.unpack('<I', read(int(lookup['actionTableVA'], 16) + action_index * 4, 4))
        if read(action_pointer, 4) != b'die\0':
            raise ValueError('Native tank destruction action table changed')

        for path in sorted(MAP['MAPS'].glob('tank*.json')):
            source = UTIL['read'](path)
            name = path.with_suffix('.map').name
            raw = archive.read(MAP['MAP_PREFIX'] + name)
            sha = digest(raw)
            if sha != source['source']['sha256']:
                raise ValueError(f'Tank map bytes changed: {name}')
            size = source['header']['width'] * source['header']['height']
            for layer in source['layers']:
                cells = list(struct.unpack_from(f'<{size}i', raw, layer['offset']))
                if cells != layer['values']:
                    raise ValueError(f'Tank layer bytes differ from indexed placement: {name}')
                counts = Counter(cells)
                for ident in TANK_IDS:
                    if counts[ident] or counts[-ident]:
                        if layer['index'] not in (0, 1) or not counts[ident]:
                            raise ValueError(f'Unexpected tank anchor layer: {ident} in {name}')
                        uses[ident].append({'map': name, 'layer': layer['index'], 'sha256': sha,
                                            'count': counts[ident], 'signed': counts[-ident]})

    result = {}
    for ident in TANK_IDS:
        row = catalog[ident]
        native = TANK['property_record'](properties, records[ident])
        family, leaf = divmod(ident, 1000)
        if family != lookup['familyIndex'] or not 0 < leaf <= 0xff or native['lifeTimeRaw'] != 1:
            raise ValueError(f'Tank element no longer identifies a destructible prop: {ident}')
        if ([native['widthCells'], native['heightCells']], native['offsetRaw'], native['gridAttrRaw']) != (
                row['footprintCells'], row['mapElemOffsetRaw'], row['gridAttr']):
            raise ValueError(f'Tank element registered footprint changed: {ident}')
        if {use['map'] for use in uses[ident]} != {use['file'] for use in row['usedByMaps']}:
            raise ValueError(f'Tank element map inventory changed: {ident}')
        standing = key(lookup['formatString'] % ('mapElem', 'tank', 'elem', leaf, 'stand'))
        destruction = key(lookup['formatString'] % ('mapElem', 'tank', 'elem', leaf, 'die'))
        if standing != key(row['candidatePath']) or standing not in entries or destruction not in entries:
            raise ValueError(f'Indexed tank source path changed: {ident}')
        typed_image = (5 << 24) | (family << 16) | (leaf << 8) | action_index
        result[ident] = {'nativePath': standing, 'otherSourceStates': [destruction], 'mapUses': uses[ident],
                         'typedDestructionImageId': f'{typed_image:#010x}', 'binaryPropertyRecord': native}
    return result, {**lookup, 'propertyArchiveMember': TANK['PROPERTY_MEMBER'],
                    'propertySha256': properties_ref['sourceSha256'], 'destructionActionIndex': action_index,
                    'destructionActionStringVA': f'{action_pointer:#010x}'}


def source_cells():
    cells, receipts = {}, []
    for name, (columns, rows) in ATLASES.items():
        path = HERE / f'{name}-master.png'
        receipt = path.with_suffix('.png.generation.json')
        if record(path)['sha256'] != UTIL['read'](receipt)['sha256']:
            raise ValueError(f'Master and generation evidence differ: {path.name}')
        with Image.open(path) as image:
            if image.mode != 'RGBA':
                raise ValueError(f'Master lacks straight-alpha RGBA: {path.name}')
            low, high = image.getchannel('A').getextrema()
            if low != 0 or high < 248:
                raise ValueError(f'Master needs clear gutters and near-opaque paint: {path.name}')
            width, height = image.size
        cells[name] = [(path, (x * width // columns, y * height // rows,
                               (x + 1) * width // columns, (y + 1) * height // rows))
                       for y in range(rows) for x in range(columns)]
        receipts.append(record(receipt))
    return cells, receipts


def stand_opening(ident, pack, entry, baseline):
    data, _ = READER.unpack_resource(pack, entry)
    metadata, _ = CODEC['inspect_native'](data, metadata_only=True)
    standing = CODEC['decode_native_frame'](data, metadata['frames'][0])
    if standing.size != baseline.size or standing.tobytes() != baseline.tobytes():
        raise ValueError(f'Destruction opener differs from its standing source for {ident}')
    path = OPENING_IMAGES[ident]
    with Image.open(path) as image:
        opening = image.convert('RGBA')
    if ident == 19038:
        # Match the two nearly equivalent A32 top anchors to within one native pixel.
        registered = Image.new('RGBA', opening.size)
        registered.paste(opening, (0, -1))
        return registered, {'source': record(path), 'standingRegistrationXY': [0, -1]}
    return opening, {'source': record(path), 'reusedExactStandingPixels': True}


def fragment_window(source, baseline, edge, soft_rows):
    """Fit the authored shards while retaining the source's low-alpha edge footprint."""
    path, region = source
    with Image.open(path) as atlas:
        crop = atlas.crop(region)
    expected = coverage(baseline.getchannel('A'))
    left, top, right, bottom = expected[0]['box']
    limit_x, limit_y = baseline.size
    for radius in (0, -1, -2, -3, 2, -4, 4, -6, 6, -9, 9, -14, 14, -18, 18, -24, 24, -31, 31):
        layer = crop.copy()
        opacity = layer.getchannel('A')
        if radius:
            filter_type = ImageFilter.MinFilter if radius < 0 else ImageFilter.MaxFilter
            opacity = opacity.filter(filter_type(abs(radius) * 2 + 1))
            layer.putalpha(opacity)
        bounds = opacity.point(lambda a: 255 if a >= 8 else 0).getbbox()
        if not bounds:
            continue
        layer = layer.crop(bounds).convert('RGBa')
        for dw, dh, dx, dy in product((0, -1, 1), repeat=4):
            width, height = right - left + dw, bottom - top + dh
            x, y = left + dx, top + dy
            if not (0 <= x <= limit_x - width and 0 <= y <= limit_y - height):
                continue
            image = Image.new('RGBA', baseline.size)
            image.paste(layer.resize((width, height), Image.Resampling.LANCZOS).convert('RGBA'), (x, y))
            extent = {'left': (0, 0, left + soft_rows, limit_y),
                      'bottom': (0, bottom - soft_rows, limit_x, limit_y)}[edge]
            opacity = image.getchannel('A')
            opacity.paste(opacity.crop(extent).point(lambda a: min(a, 24)), extent[:2])
            image.putalpha(opacity)
            actual = coverage(opacity.point(FIT['COMMON']['ALPHA_LUT']))
            if all(got['box'] and abs(got['pixels'] / want['pixels'] - 1) <= .12
                   and max(abs(a - b) for a, b in zip(want['box'], got['box'], strict=True)) <= 1
                   for want, got in zip(expected, actual, strict=True)):
                return image, {'source': record(path), 'sourceRegion': region, 'cropInRegion': bounds,
                               'matteFilterRadius': radius, 'targetXYWH': [x, y, width, height],
                               'edgeSoftening': [edge, soft_rows]}
    raise ValueError(f'Fragment drawing fails native edge geometry: {path.name} cell {region}')


def build(check, verified_client):
    cells, receipts = source_cells()
    pack, pack_index, rows = package(ORIGINAL)
    entries = {key(row['path']): row for row in rows}
    catalog = MAP['catalog']()
    specs, lookup = tank_sources(pack_index, entries, catalog)
    for ident, spec, error in MAP['native_sources'](set(TRACKS) - set(TANK_IDS), independently_registered=True):
        if error or catalog[ident]['lifeTime'] != 1:
            raise ValueError(f'Map object {ident} does not identify a destructible prop: {error}')
        specs[ident] = spec
    if verified_client:
        if (digest((verified_client / 'Client.exe').read_bytes()) != lookup['sha256']
                or digest((verified_client / 'object/mapElem/mapElem.prop').read_bytes()) != lookup['propertySha256']):
            raise ValueError('Client lookup or tank property table differs from the pinned archive')
        MAP['verify_live_maps']({'items': list(specs.values())}, verified_client)

    contact = Image.new('RGBA', (592, 160 * len(TRACKS)), '#294237')
    labels = ImageDraw.Draw(contact)
    patches, contracts, metrics = [], [], []
    for row, (ident, (atlas, slots)) in enumerate(TRACKS.items()):
        spec = specs[ident]
        stand_key = key(spec['nativePath'])
        state = stand_key.replace('_stand.img', '_die.img')
        if state not in spec['otherSourceStates']:
            raise ValueError(f'Destruction path is not registered for object {ident}')
        entry = entries[state]
        native_path = entry['path'].replace('\\', '/')
        data, stream = READER.unpack_resource(pack, entry)
        metadata, _ = CODEC['inspect_native'](data, metadata_only=True)
        frames = [f for f in metadata['frames'] if not f['empty']]
        empty_slots = [f['index'] for f in metadata['frames'] if f['empty']]
        if len(frames) != len(slots) or any(f['pixelMode'] != 3 for f in frames):
            raise ValueError(f'Unexpected native frame layout: {native_path}')
        if empty_slots != ([3] if ident in TANK_IDS else []):
            raise ValueError(f'Unexpected terminal empty slots: {native_path}')
        pictures, registration = {}, []
        for frame, slot in zip(frames, slots, strict=True):
            baseline = CODEC['decode_native_frame'](data, frame)
            if slot is None:
                image, source = stand_opening(ident, pack, entries[stand_key], baseline)
            else:
                drawing, region = REVISED.get((ident, frame['index']), (atlas, slot))
                sprite = cells[drawing][region]
                soft_edge = SOFT_EDGES.get((ident, frame['index']))
                if soft_edge:
                    image, source = fragment_window(sprite, baseline, *soft_edge)
                else:
                    radii = FINE_MATTE_RADII.get((ident, frame['index']), ())
                    image, source = FIT['authored_window'](sprite, baseline, additional_radii=radii)
            pictures[frame['index']] = image
            registration.append({**source, 'sourceAlpha': coverage(baseline.getchannel('A'))})

        binary, _, decoded = CODEC['replace_frames'](data, pictures)
        last = 0
        exported = []
        for (frame, rgba), evidence in zip(decoded, registration, strict=True):
            position, offset = frame['index'], frame['pixelDataOffset']
            if data[last:offset] != binary[last:offset] or frame['frameOffset'] != frames[position]['frameOffset']:
                raise ValueError(f'Nonpixel frame bytes or offset differ: {native_path}')
            last = offset + frame['pixelByteLength']
            alpha = coverage(rgba.getchannel('A'))
            for before, after in zip(evidence['sourceAlpha'], alpha, strict=True):
                if (max(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)) > 1
                        or abs(after['pixels'] / before['pixels'] - 1) > .12):
                    raise ValueError(f'Encoded alpha differs: {native_path} frame {position}')
            evidence.update(frame=position, frameOffset=frame['frameOffset'], readbackAlpha=alpha)
            png = write_png(HERE / str(ident) / f'die-{position:02d}.png', rgba, check)
            exported.append({'index': position, **png})
            x, y = position * 146 + 5, row * 160
            labels.text((x + 5, y + 7), f'{ident} / {position + 1}', fill='#e9dfb9')
            review = rgba.resize((rgba.width * 2, rgba.height * 2), Image.Resampling.NEAREST)
            contact.alpha_composite(review, (x + (140 - review.width) // 2, y + 157 - review.height))
        if len(data) != len(binary) or data[last:] != binary[last:]:
            raise ValueError(f'Native length or trailer differs: {native_path}')
        fields = {'nativePath': native_path, 'sourceSha256': digest(data), 'sourcePacked': True, 'sourceLoose': False}
        output = write(HERE / str(ident) / Path(native_path).name, binary, check)
        patches.append({**fields, **output, 'frames': exported})
        contracts.append({**fields, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream,
                          'metadata': metadata})
        metrics.append({'elementId': ident, 'nativePath': native_path, 'frames': registration,
                        'retainedEmptyNativeSlots': empty_slots})
    evidence = write_png(HERE / 'native-contact.png', contact, check)
    write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'review': evidence,
               'generationReceipts': receipts, 'tracks': metrics, 'staticTankImageLookup': lookup,
               'tankElements': [specs[ident] for ident in TANK_IDS],
               'placementById': {str(i): spec['mapUses'] for i, spec in specs.items()}}, check)
    return patches, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('tank-ornament-fixture-v1', 'tank-ornament-live-v1'),
                        default='tank-ornament-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps)
    pack, index, rows = package(args.base_data)
    entries = {key(row['path']): row for row in rows}
    for source in contracts:
        entry = entries[key(source['nativePath'])]
        original, stream = READER.unpack_resource(pack, entry)
        if (entry, digest(original), stream) != (source['sourcePackageEntry'], source['sourceSha256'],
                                                 source['sourceCompressedSha256']):
            raise ValueError(f'Base changed source slot: {source["nativePath"]}')
    folder = HERE / args.overlay
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': digest(pack)}, 'sourceIndex': {'sha256': digest(index)}, 'items': contracts}
    proof = write_json(folder / 'source-contract.json', contract, args.check)
    manifest = folder / 'manifest.json'
    write_json(manifest, {'schemaVersion': 1, 'purpose': 'Original tank and ornament destruction',
                          'sourceContract': proof, 'items': items}, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} destruction resources and {sum(len(i['frames']) for i in items)} visible native frames.")


if __name__ == '__main__':
    main()
