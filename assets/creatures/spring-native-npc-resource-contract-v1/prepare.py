"""Verify the native NPC art lookup evidence for two original creature packs."""

import argparse
from configparser import ConfigParser
import hashlib
import json
from pathlib import Path
import struct
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CATALOG = ROOT / 'assets/maps/exploration/creatures/identity-mapping.json'
ARCHIVE_URL = 'https://github.com/kuuhaku1314/qqtang/releases/download/v1.3.4/QQTang-Local.zip'
NATIVE_PREFIX = 'QQTang-Local/runtime/client-patched/'
NATIVE_FILES = {
    'Client.exe': '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74',
    'config/battlefield_map1603.dat': 'b8a3cc5f8cf879e95c32f2ba79f6ff27a90e0f3cf887dfffcd090cccd98d705e',
    'config/battlefield_map1606.dat': 'dfcb16d0c193b7203a96c12ac22878b03d638788e71d384ec06122425b8e5834',
    'config/pvedata.dat': '5dd24202066ae9c9056868d020b5f94c8a9ee2666f69efbd6c65b29d79a64068',
    'map/pve03_8.map': '3afd4484fbbc051895c9f4d6eb934ad4e03164b0057ac022979c133b890f206c',
    'map/pve06_8.map': '13632d6b9008ddc1bc59c09e11631c14dc4bfc3a598c81bd5459e0a7c613deb1',
}
# Virtual addresses are valid for the pinned executable. Store data references
# and destinations as coordinates, without copying the binary or script contents.
REFERENCES = [
    ('config/battlefield_map%d.dat', 0x007F2F34, [0x005B62E0]),
    ('NPCID', 0x007F5F68, [0x005E7A7C]),
    ('ImageID', 0x007F5F4C, [0x005E7B13]),
    ('PVENPC_INFO', 0x0079D1F4, [0x004F0EAF]),
    ('m_iNPCID', 0x0079D204, [0x004F0E9C]),
    ('m_iImageID', 0x0079D210, [0x004F0E90]),
    ('config/pvedata.dat', 0x007F72D4, [0x0060301D]),
    ('PVEDATA', 0x007F72CC, [0x00603044]),
    ('point', 0x007F72C4, [0x00603084]),
]
PACKS = [
    (30005, 1603, 'pve03_8.map', 'spring-terracotta-jar-states-v1'),
    (30014, 1606, 'pve06_8.map', 'spring-cloudhorn-rhino-states-v1'),
]
MAP_CFG_SIZES = {1603: 14433, 1606: 5614}
STAT_OFFSETS = {'NPCID': 4, 'ImageID': 32}


def reference(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def original_packs():
    identities = {row['entityId']: row for row in json.loads(CATALOG.read_bytes())['mappedIdentities']}
    entries = []
    for entity, map_id, map_file, pack in PACKS:
        identity = identities[entity]
        groups = identity['sourceMapGroups']
        if len(groups) != 1 or (groups[0]['mapId'], groups[0]['sourceMapFile']) != (map_id, map_file):
            raise ValueError(f'Gameplay mapping changed for {entity}')
        group = groups[0]['sourceGroupUnmodified']
        if group['boss_id'] != entity or sum(p['count'] for p in group['combat_profiles']) != group['boss_count']:
            raise ValueError(f'Gameplay group does not match {entity}')
        art_path = HERE.parent / pack / 'manifest.json'
        art = json.loads(art_path.read_bytes())
        if art.get('catalogEntityId', art.get('projectArtworkId')) != entity:
            raise ValueError(f'Original art manifest has the wrong identity for {entity}')
        states = []
        for frame in art['frames']:
            name = frame['file']
            data = reference(ROOT / name)
            if data['sha256'] != frame['sha256']:
                raise ValueError(f'Original state changed: {name}')
            states.append({'state': frame['state'], **data})
        if len(states) != 7 or len({frame['sha256'] for frame in states}) != 7:
            raise ValueError(f'Expected seven distinct authored poses for {entity}')
        entries.append({
            'gameplayEntityId': entity,
            'originalIdentity': identity['projectOriginalChineseIdentityName'],
            'nativeMapId': map_id,
            'nativeMapFile': f'map/{map_file}',
            'nativeBattlefieldConfig': f'config/battlefield_map{map_id}.dat',
            'clientExpectedDecodedConfigBytes': MAP_CFG_SIZES[map_id],
            'gameplayInstanceCount': group['boss_count'],
            'sourceCombatProfiles': group['combat_profiles'],
            'originalArt': reference(art_path),
            'originalPoses': states,
            'nativeImageId': None,
            'nativeResourcePaths': [],
            'nativeActionsDirectionsAndDurations': None,
            'runtimeVerified': False,
            'userVisualAccepted': False,
        })
    return entries


def validate_archive(path):
    with ZipFile(path) as archive:
        for name, digest in NATIVE_FILES.items():
            payload = archive.read(NATIVE_PREFIX + name)
            if hashlib.sha256(payload).hexdigest() != digest:
                raise ValueError(f'Unexpected pinned source bytes for {name}')
        config = ConfigParser(interpolation=None)
        config.read_string(archive.read(NATIVE_PREFIX + 'config/GameCFG.ini').decode('gbk'))
        for map_id, expected in MAP_CFG_SIZES.items():
            if config.getint(f'battlefield_map{map_id}', 'mapCfgSize') != expected:
                raise ValueError(f'Native XML size marker changed for map {map_id}')
        if config.getint('pvedata', 'pvedataCfgSize') != 2851:
            raise ValueError('The separate experience config size changed')
        image = archive.read(NATIVE_PREFIX + 'Client.exe')
    pe = struct.unpack_from('<I', image, 0x3C)[0]
    if image[pe:pe + 4] != b'PE\x00\x00':
        raise ValueError('The reference does not have the expected PE header')
    count = struct.unpack_from('<H', image, pe + 6)[0]
    optional_size = struct.unpack_from('<H', image, pe + 20)[0]
    image_base = struct.unpack_from('<I', image, pe + 52)[0]
    section_table = pe + 24 + optional_size
    sections = [struct.unpack_from('<8s4I', image, section_table + i * 40) for i in range(count)]

    def at(va, size):
        rva = va - image_base
        for _, _, section_va, raw_size, raw_offset in sections:
            offset = rva - section_va
            if 0 <= offset <= raw_size - size:
                return image[raw_offset + offset:raw_offset + offset + size]
        raise ValueError(f'Unmapped reference {va:#010x}')

    for label, literal_va, refs in REFERENCES:
        expected = label.encode('ascii') + b'\0'
        if at(literal_va, len(expected)) != expected:
            raise ValueError(f'Unexpected fixed-image literal for {label}')
        for address in refs:
            if at(address, 4) != struct.pack('<I', literal_va):
                raise ValueError(f'Reference no longer points at {label}')
    for address, offset in [(0x005E7A95, STAT_OFFSETS['NPCID']), (0x005E7B29, STAT_OFFSETS['ImageID'])]:
        if at(address, 3) != bytes((0x89, 0x46, offset)):
            raise ValueError(f'Unexpected NPC record field store at {address:#010x}')
    for address, target in [(0x005B6310, 0x005E71AF), (0x005B6325, 0x005E7320),
                            (0x005E7A80, 0x0059A83B), (0x005E7B17, 0x0059A83B)]:
        ins = at(address, 5)
        if ins[0] != 0xE8 or address + 5 + struct.unpack('<i', ins[1:])[0] != target:
            raise ValueError(f'Unexpected data-loading call at {address:#010x}')
    print('Pinned archive members, native map configuration sizes and executable references verified')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--archive', type=Path, help='Also validate evidence in the pinned local release archive')
    args = parser.parse_args()
    result = {
        'schemaVersion': 1,
        'scope': 'Native NPC art lookup schema and two priority original creature packs',
        'sourceArchive': ARCHIVE_URL,
        'nativeArchiveMembers': {NATIVE_PREFIX + name: digest for name, digest in NATIVE_FILES.items()},
        'gameplayCatalog': reference(CATALOG),
        'fixedClientLiteralOperands': [
            {'label': label, 'literalVa': f'{va:#010x}', 'referenceOperandVas': [f'{r:#010x}' for r in refs]}
            for label, va, refs in REFERENCES
        ],
        'battlefieldInitialization': {
            'mapIdLowerInclusive': 1600,
            'mapIdUpperExclusive': 1700,
            'formatter': 'config/battlefield_map%d.dat',
            'managerConstructorVa': '0x005e71af',
            'managerInitializeVa': '0x005e7320',
        },
        'npcRecordFields': {'container': 'NPCInfo', 'recordByteOffsets': STAT_OFFSETS},
        'separatePvEExperienceLookup': {'section': 'PVEDATA', 'field': 'point', 'decodedSizeBytes': 2851},
        'artPacks': original_packs(),
    }
    if args.archive:
        validate_archive(args.archive)
    raw = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
    target = HERE / 'manifest.json'
    if args.check:
        if target.read_bytes() != raw:
            raise ValueError('Original art or fixed reference contract differs')
    else:
        target.write_bytes(raw)
    print('Native NPC art lookup contract and 14 original pose hashes verified')


if __name__ == '__main__':
    main()
