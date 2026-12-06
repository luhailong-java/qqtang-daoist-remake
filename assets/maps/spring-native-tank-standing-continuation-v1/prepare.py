"""Build six painted tank-map standing frames against the pinned indexed candidates."""

import argparse
from pathlib import Path
import struct
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
GROUP = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
MOTION = GROUP['MOTION']
ROOT, SOURCE, CODEC, READER = (MOTION[key] for key in ('ROOT', 'SOURCE', 'CODEC', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
TARGETS = (19033, 19037, 19030, 19032, 19035, 19036)
PROPERTY_MEMBER = 'QQTang-Local/runtime/client-patched/object/mapElem/mapElem.prop'
PROPERTY_PROOF = ROOT / 'references/qqtang-map-data/binary-properties-inspection.json'
CLIENT_MEMBER = 'QQTang-Local/runtime/client-patched/Client.exe'
PE = runpy.run_path(str(ROOT / 'assets/creatures/spring-native-npc-imageid-static-audit-v2/prepare.py'))


def native_lookup(image):
    sha = MOTION['hash_bytes'](image)
    if sha != PE['CLIENT_SHA256']:
        raise ValueError('Pinned client executable changed')
    read = PE['pe_reader'](image)
    # The map reader encodes type 5, quotient, remainder, and standing action 1.
    # The formatter extracts those fields, then selects the matching path and tables.
    code = {
        0x5A1850: '8bc399b9e8030000f7f933c98ae88bc399bbe8030000f7fb8acac1e10881c901000005',
        0x42709E: '8b4508c1e80825ff000000',
        0x4270EE: '8b4508c1e81025ff000000',
        0x447A5C: '8b45088b04c550a07d00',
        0x448C79: '8b450883e07f',
        0x4476EC: '8b45088b048510a07d00',
        0x447CA1: ('8b450c50e8a698fbff83c404508b4d0c51e865a8fcff83c404508b550c52e866cdfbff83c40450'
                   '8b450c50e88b90fcff83c404508b4d0c51e8b437fcff83c4045068708e7900'),
    }
    for address, signature in code.items():
        expected = bytes.fromhex(signature)
        if read(address, len(expected)) != expected:
            raise ValueError(f'Pinned lookup instruction changed at {address:#010x}')

    def pointer(address):
        return struct.unpack('<I', read(address, 4))[0]

    type_branch = read(0x447FCE + (5 - 1), 1)[0]
    format_template = b'object\\%s\\%s\\%s%d_%s.img\0'
    tokens = {
        pointer(0x4477A9 + 1): b'mapElem\0',
        pointer(0x447A16 + 1): b'elem\0',
        pointer(0x7DA050 + 19 * 8): b'tank\0',
        pointer(0x7DA010 + 1 * 4): b'stand\0',
        0x798E70: format_template,
    }
    if (pointer(0x447FAA + type_branch * 4) != 0x447CA1
            or pointer(0x4478C9 + (5 - 1) * 4) != 0x4477A9
            or any(read(address, len(text)) != text for address, text in tokens.items())):
        raise ValueError('Pinned tank standing path tables changed')
    return {
        'archiveMember': CLIENT_MEMBER, 'sha256': sha, 'elementToTypedIdVA': '0x005a1850',
        'familyTableVA': '0x007da050', 'actionTableVA': '0x007da010', 'formatterVA': '0x00447ca1',
        'formatStringVA': '0x00798e70', 'formatString': format_template.rstrip(b'\0').decode(),
        'familyIndex': 19, 'actionIndex': 1,
    }


def property_record(raw, record):
    offset = record['recordOffset']
    ident, width, height, x, y, life, level, movement = struct.unpack_from('<IHHhhiII', raw, offset)
    attrs = list(struct.unpack_from(f'<{width * height}I', raw, offset + 24))
    if (ident, width, height, [x, y], life, level, movement, attrs) != (
        record['id'], record['widthCells'], record['heightCells'], record['offsetRaw'], record['lifeTimeRaw'],
        record['wordAtRecord16'], record['wordAtRecord20'], record['gridAttrRaw'],
    ):
        raise ValueError(f'Binary property record changed at {ident}')
    return record


def map_uses(archive, elements):
    uses = {ident: [] for ident in TARGETS}
    for path in sorted(GROUP['MAPS'].glob('tank*.json')):
        source = MOTION['load'](path)
        name = path.with_suffix('.map').name
        raw = archive.read(GROUP['MAP_PREFIX'] + name)
        sha = MOTION['hash_bytes'](raw)
        if sha != source['source']['sha256']:
            raise ValueError(f'Pinned placement data changed in {name}')
        width, height = (source['header'][axis] for axis in ('width', 'height'))
        for layer in source['layers']:
            cells = list(struct.unpack_from(f'<{width * height}i', raw, layer['offset']))
            if cells != layer['values']:
                raise ValueError(f'Layer data disagrees with the native bytes in {name}')
            for ident in TARGETS:
                anchors = [[index % width, index // width] for index, value in enumerate(cells) if value == ident]
                occupied = [[index % width, index // width] for index, value in enumerate(cells) if value == -ident]
                if anchors or occupied:
                    if layer['index'] not in (0, 1) or not anchors:
                        raise ValueError(f'Unexpected layer or missing placed anchor at {ident} in {name}')
                    uses[ident].append({'map': name, 'layer': layer['index'], 'sha256': sha,
                                       'anchorsXY': anchors, 'signedCellsXY': occupied})
    for ident, entries in uses.items():
        if {use['map'] for use in entries} != {use['file'] for use in elements[ident]['usedByMaps']}:
            raise ValueError(f'Tank-map placements differ from the inventory at {ident}')
    return uses


def capture():
    index = (SOURCE / 'object.idx').read_bytes()
    package = (SOURCE / 'object.pkg').read_bytes()
    archive_root = GROUP['MAP_PREFIX'].removesuffix('map/')
    entries = {GROUP['key'](row['path']): row for row in READER.parse_index(index, len(package))['entries']}
    proof = MOTION['load'](PROPERTY_PROOF)
    records = {row['id']: row for row in proof['records']}
    elements = GROUP['catalog']()
    with ZipFile(GROUP['SOURCE_ARCHIVE']) as archive:
        if archive.read(archive_root + 'data/object.idx') != index:
            raise ValueError('Pinned packed index differs from the reference archive')
        properties = archive.read(PROPERTY_MEMBER)
        if MOTION['hash_bytes'](properties) != proof['sourceSha256']:
            raise ValueError('The map property input changed')
        lookup = native_lookup(archive.read(CLIENT_MEMBER))
        uses = map_uses(archive, elements)
    items = []
    for ident in TARGETS:
        row = elements[ident]
        family, leaf = divmod(ident, 1000)
        if family != lookup['familyIndex'] or not 0 < leaf <= 0xff:
            raise ValueError(f'Tank element falls outside the pinned native lookup at {ident}')
        typed_id = (5 << 24) | (family << 16) | (leaf << 8) | lookup['actionIndex']
        path = GROUP['key'](lookup['formatString'] % ('mapElem', 'tank', 'elem', leaf, 'stand'))
        entry = entries[path]
        record = property_record(properties, records[ident])
        if (path, [record['widthCells'], record['heightCells']], record['offsetRaw'], record['gridAttrRaw']) != (
            GROUP['key'](row['candidatePath']), row['footprintCells'], row['mapElemOffsetRaw'], row['gridAttr'],
        ):
            raise ValueError(f'Tank packed path or property metadata changed at {ident}')
        raw, compressed = READER.unpack_resource(package, entry)
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        frame, = meta['frames']
        if (meta['version'], meta['directions'], meta['frameInfoSize'], meta['trailingByteLength'],
            frame['pixelMode'], frame['pixelDataOffset'], frame['empty']) != (65536, 1, 24, 0, 3, 68, False):
            raise ValueError(f'Tank standing frame has an unsupported envelope at {ident}')
        sha = MOTION['hash_bytes'](raw)
        if (sha, compressed) != (row['dimgSha256'], row['compressedStreamSha256']):
            raise ValueError(f'Tank packed contents changed at {ident}')
        source_alpha = CODEC['decode_native_frame'](raw, frame).getchannel('A')
        if source_alpha.getextrema() != (0, 255):
            raise ValueError(f'Tank standing frame must have both transparency and a solid surface at {ident}')
        art = row['runtimeOriginalArt']
        siblings = sorted(key for key in entries if key != path and key.startswith(path.removesuffix('stand.img')))
        items.append({
            'elementId': ident, 'typedStandingImageId': f'{typed_id:#010x}',
            'nativePath': entry['path'].replace('\\', '/'),
            'sourceSha256': sha, 'sourceLength': len(raw), 'headerHex': raw[:68].hex(),
            'nativeOffset': frame['frameOffset'], 'nativeSize': list(source_alpha.size),
            'sourceAlpha': MOTION['coverage'](source_alpha), 'mapUses': uses[ident],
            'mapElementOffset': record['offsetRaw'], 'binaryPropertyRecord': record, 'otherSourceStates': siblings,
            'originalArtwork': {'file': art['file'], 'sha256': art['sha256']},
            'originalProvenance': {'file': art['provenanceRecord'], 'sha256': art['provenanceSha256']},
        })
    return {'schemaVersion': 1, 'propertyArchiveMember': PROPERTY_MEMBER, 'propertySha256': proof['sourceSha256'],
            'staticImageLookup': lookup, 'items': items}


def export(geometry, check):
    if tuple(item['elementId'] for item in geometry['items']) != TARGETS:
        raise ValueError('Tank standing source selection changed')
    items = []
    board = Image.new('RGB', (448, 360), '#415347')
    labels = ImageDraw.Draw(board)
    for index, row in enumerate(geometry['items']):
        payload, picture, metrics = GROUP['render'](row)
        ident = row['elementId']
        target = HERE / str(ident)
        replacement = MOTION['persist'](target / Path(row['nativePath']).name, payload, check)
        preview = MOTION['persist_png'](target / 'native-00.png', picture, check)
        items.append({
            'elementId': ident, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
            **replacement, 'frames': [{'index': 0, **preview}],
            'decodedAlpha': metrics['decodedAlpha'], 'registration': metrics['registration'],
        })
        x, y = index % 3 * 148, index // 3 * 180
        labels.text((x + 10, y + 4), str(ident), fill='#f5e9c9')
        board.paste(picture, (x + (148 - picture.width) // 2, y + 176 - picture.height), picture)
    preview = MOTION['persist_png'](HERE / 'native-contact.png', board, check)
    MOTION['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'nativeStaticImageLookupVerified': True, 'nativeRuntimeVerified': False,
        'sourceGeometry': MOTION['evidence'](GEOMETRY), 'preview': preview, 'items': items,
    }, check)
    placements = sum(len(use['anchorsXY']) for row in geometry['items'] for use in row['mapUses'])
    print(f'Verified {len(items)} encoded tank-map standing candidates with {placements} native placed anchors.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    options = parser.parse_args()
    if options.capture:
        MOTION['persist_json'](GEOMETRY, capture(), options.check)
    geometry = MOTION['load'](GEOMETRY)
    if options.verify_source and capture() != geometry:
        raise ValueError('Pinned tank-map standing source evidence changed')
    if options.verify_client_maps:
        client = options.verify_client_maps
        if (native_lookup((client / 'Client.exe').read_bytes()) != geometry['staticImageLookup']
                or MOTION['hash_bytes']((client / 'object/mapElem/mapElem.prop').read_bytes())
                != geometry['propertySha256']):
            raise ValueError('Installed client lookup or property input differs from the pinned reference')
        GROUP['verify_live_maps'](geometry, client)
    export(geometry, options.check)
