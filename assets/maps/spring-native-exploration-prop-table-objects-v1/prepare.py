"""Register three painted exploration objects in their native standing frames."""

import argparse
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
GROUP = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
MOTION = GROUP['MOTION']
ROOT, SOURCE, CODEC, READER = (MOTION[key] for key in ('ROOT', 'SOURCE', 'CODEC', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
TARGETS = (16207, 16216, 16222)
PROPERTY_PROOF = ROOT / 'references/qqtang-map-data/binary-properties-inspection.json'
PREFIX = GROUP['MAP_PREFIX'].removesuffix('map/')


def native_lookup(archive):
    pe = runpy.run_path(str(ROOT / 'assets/creatures/spring-native-npc-imageid-static-audit-v2/prepare.py'))
    executable = archive.read(PREFIX + 'Client.exe')
    checksum = MOTION['hash_bytes'](executable)
    if checksum != pe['CLIENT_SHA256']:
        raise ValueError('Pinned source client changed')
    read = pe['pe_reader'](executable)

    def pointer(address):
        return struct.unpack('<I', read(address, 4))[0]

    # The standing branch converts the numeric element into category 5, family, leaf, and action 1.
    encode = bytes.fromhex('8bc399b9e8030000f7f933c98ae88bc399bbe8030000f7fb8acac1e10881c901000005')
    family = 16
    action = 1
    tokens = (
        (pointer(0x4477A9 + 1), b'mapElem\0'),
        (pointer(0x447A16 + 1), b'elem\0'),
        (pointer(0x7DA050 + family * 8), b'exploration\0'),
        (pointer(0x7DA010 + action * 4), b'stand\0'),
        (pointer(0x447CE3), b'object\\%s\\%s\\%s%d_%s.img\0'),
    )
    formatter = pointer(0x447FAA + 4 * read(0x447FCE + 5 - 1, 1)[0])
    if (read(0x5A1850, len(encode)) != encode or formatter != 0x447CA1
            or any(read(address, len(token)) != token for address, token in tokens)):
        raise ValueError('Pinned map standing lookup changed')
    return {
        'archiveMember': PREFIX + 'Client.exe', 'sha256': checksum, 'elementToTypedIdVA': '0x005a1850',
        'formatterVA': f'{formatter:#010x}', 'category': 5, 'family': family, 'action': action,
        'pathTokens': [token.rstrip(b'\0').decode() for _, token in tokens],
    }


def capture():
    proof = MOTION['load'](PROPERTY_PROOF)
    records = {row['id']: row for row in proof['records']}
    catalog = GROUP['catalog']()
    index = (SOURCE / 'object.idx').read_bytes()
    package = (SOURCE / 'object.pkg').read_bytes()
    entries = READER.parse_index(index, len(package))['entries']
    property_member = PREFIX + 'object/mapElem/mapElem.prop'
    items = []
    with ZipFile(GROUP['SOURCE_ARCHIVE']) as archive:
        properties = archive.read(property_member)
        if (archive.read(PREFIX + 'data/object.idx') != index
                or MOTION['hash_bytes'](properties) != proof['sourceSha256']):
            raise ValueError('Pinned object index or property table changed')
        lookup = native_lookup(archive)
        category, family, action = (lookup[key] for key in ('category', 'family', 'action'))
        part, leaf_prefix, folder, state, pattern = lookup['pathTokens']
        for ident in TARGETS:
            item = catalog[ident]
            family_id, leaf = divmod(ident, 1000)
            if family_id != family or not 0 < leaf <= 0xff:
                raise ValueError(f'Exploration element is outside the verified route at {ident}')
            path = GROUP['key'](pattern % (part, folder, leaf_prefix, leaf, state))
            entry, = (entry for entry in entries if GROUP['key'](entry['path']) == path)
            if path != GROUP['key'](item['candidatePath']):
                raise ValueError(f'Exploration path conflicts with the production index at {ident}')
            record = records[ident]
            width, height = item['footprintCells']
            props = struct.pack('<IHHhhiII', ident, width, height, *item['mapElemOffsetRaw'],
                                record['lifeTimeRaw'], record['wordAtRecord16'], record['wordAtRecord20'])
            props += struct.pack(f'<{width * height}I', *item['gridAttr'])
            offset = record['recordOffset']
            if properties[offset:offset + record['recordBytes']] != props:
                raise ValueError(f'Pinned map properties disagree at {ident}')
            uses = []
            for use in item['usedByMaps']:
                name = use['file']
                metadata = MOTION['load'](GROUP['MAPS'] / Path(name).with_suffix('.json'))
                raw_map = archive.read(GROUP['MAP_PREFIX'] + name)
                checksum = MOTION['hash_bytes'](raw_map)
                width, height = (metadata['header'][axis] for axis in ('width', 'height'))
                layer = metadata['layers'][1]
                cells = list(struct.unpack_from(f'<{width * height}i', raw_map, layer['offset']))
                anchors = [[index % width, index // width] for index, value in enumerate(cells) if value == ident]
                if (checksum != metadata['source']['sha256'] or cells != layer['values']
                        or not anchors or -ident in cells
                        or any(ident in layer['values'] or -ident in layer['values']
                               for layer in metadata['layers'] if layer['index'] != 1)):
                    raise ValueError(f'Pinned layer placement disagrees at {ident} in {name}')
                uses.append({'map': name, 'layer': 1, 'sha256': checksum, 'anchorsXY': anchors})
            raw, compressed = READER.unpack_resource(package, entry)
            meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
            frame, = meta['frames']
            if (meta['version'], meta['directions'], meta['frameInfoSize'], meta['trailingByteLength'],
                frame['pixelMode'], frame['pixelDataOffset'], frame['empty']) != (65536, 1, 24, 0, 3, 68, False):
                raise ValueError(f'Unsupported native standing frame at {ident}')
            sha = MOTION['hash_bytes'](raw)
            if (sha, compressed) != (item['dimgSha256'], item['compressedStreamSha256']):
                raise ValueError(f'Packed standing source disagrees at {ident}')
            alpha = CODEC['decode_native_frame'](raw, frame).getchannel('A')
            if alpha.getextrema() != (0, 255):
                raise ValueError(f'Standing frame lacks the expected transparent window at {ident}')
            art = item['runtimeOriginalArt']
            typed = (category << 24) | (family << 16) | (leaf << 8) | action
            items.append({
                'elementId': ident, 'typedStandingImageId': f'{typed:#010x}',
                'nativePath': entry['path'].replace('\\', '/'), 'mapUses': uses,
                'sourceSha256': sha, 'sourceLength': len(raw), 'headerHex': raw[:68].hex(),
                'nativeOffset': frame['frameOffset'], 'nativeSize': list(alpha.size),
                'sourceAlpha': MOTION['coverage'](alpha), 'binaryPropertyRecord': record,
                'originalArtwork': {'file': art['file'], 'sha256': art['sha256']},
                'originalProvenance': {'file': art['provenanceRecord'], 'sha256': art['provenanceSha256']},
            })
    return {'schemaVersion': 1, 'propertyArchiveMember': property_member, 'propertySha256': proof['sourceSha256'],
            'staticImageLookup': lookup, 'items': items}


def export(geometry, check):
    if tuple(row['elementId'] for row in geometry['items']) != TARGETS:
        raise ValueError('Pinned exploration standing selection changed')
    items = []
    board = Image.new('RGB', (276, 108), '#334a46')
    labels = ImageDraw.Draw(board)
    for index, row in enumerate(geometry['items']):
        payload, picture, metrics = GROUP['render'](row)
        ident = row['elementId']
        target = HERE / str(ident)
        native = MOTION['persist'](target / Path(row['nativePath']).name, payload, check)
        preview = MOTION['persist_png'](target / 'native-00.png', picture, check)
        items.append({'elementId': ident, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
                      **native, 'frames': [{'index': 0, **preview}], 'decodedAlpha': metrics['decodedAlpha'],
                      'registration': metrics['registration']})
        labels.text((index * 92 + 5, 4), str(ident), fill='#f7ebcb')
        board.paste(picture, (index * 92 + (92 - picture.width) // 2, 102 - picture.height), picture)
    contact = MOTION['persist_png'](HERE / 'native-contact.png', board, check)
    MOTION['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'nativeStaticImageLookupVerified': True, 'nativeRuntimeVerified': False,
        'sourceGeometry': MOTION['evidence'](GEOMETRY), 'preview': contact, 'items': items,
    }, check)
    anchors = sum(len(use['anchorsXY']) for row in geometry['items'] for use in row['mapUses'])
    print(f'Verified {len(items)} exploration standing resources with {anchors} native anchors.')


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
        raise ValueError('Pinned exploration source proof changed')
    if options.verify_client_maps:
        GROUP['verify_live_maps'](geometry, options.verify_client_maps)
    export(geometry, options.check)
