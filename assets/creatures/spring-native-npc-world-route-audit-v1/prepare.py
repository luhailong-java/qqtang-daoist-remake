"""Verify the static native NPC creation record and character graphics route."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STATIC = HERE.parent / 'spring-native-npc-imageid-static-audit-v2/prepare.py'
INPUTS = HERE.parent / 'spring-native-npc-binding-inputs-v1/art-inputs.json'
REPORT = HERE / 'world-route.json'

NPC_EVENT = 0x138C
RECORD_BYTES = 0x48
NPC_ID_OFFSET = 4
IMAGE_ID_OFFSET = 0x20
MAX_RECORDS = 100
TARGETS = {1603: 30005, 1606: 30014}
CFG_PATTERN = './object/player/player%d.cfg'
INI_PATTERN = './object/player/player%d.ini'

CALLS = (
    (0x6163BD, 0x5E80B9, 'Collect relevant battlefield NPC records'),
    (0x616425, 0x6200B0, 'Copy the complete record into the creation event'),
    (0x61644D, 0x87960B, 'Submit the creation event on the message path'),
    (0x616461, 0x5A2F4C, 'Add the creation event to the local message path'),
    (0x5FD051, 0x5CB43C, 'Construct the world actor from the event record'),
    (0x5CB477, 0x5BA4F2, 'Pass the low byte of ImageID to the world actor constructor'),
    (0x5AFF35, 0x5CB15C, 'Shared world actor initialization creates role display'),
    (0x5AB6DA, 0x5CB15C, 'Shared world actor appearance change creates role display'),
    (0x5CB186, 0x411577, 'Role display factory passes the role to the display constructor'),
    (0x424493, 0x4135CA, 'Display constructor passes the role byte to the role resolver'),
    (0x4536B1, 0x412FCB, 'Role resolver opens the corresponding role configuration'),
    (0x453920, 0x40C3D8, 'Unopened .cfg falls back to .ini'),
)
JUMPS = (
    (0x411577, 0x424460),
    (0x4135CA, 0x453690),
    (0x412FCB, 0x4538B0),
    (0x40C3D8, 0x453750),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def report():
    source = json.loads(INPUTS.read_bytes())
    by_map = {row['nativeMapId']: row for row in source['identities']}
    records = []
    for battlefield, npc in TARGETS.items():
        row = by_map[battlefield]
        if (row['gameplayEntityId'] != npc or row['nativeImageId'] is not None
                or row['nativeWorldResources']):
            raise ValueError('Frozen target evidence has changed')
        records.append({'mapId': battlefield, 'npcId': npc, 'imageId': None,
                        'matchedNativeActionPaths': [], 'sourceConfigSha256': row['nativeBattlefieldConfigSha256'],
                        'expectedExportBytes': row['clientExpectedDecodedConfigBytes']})
    return {'schemaVersion': 1, 'verifiedOn': '2026-12-06',
            'status': 'native-identity-field-and-role-resolver-confirmed-target-values-unresolved',
            'inputEvidence': evidence(INPUTS), 'fieldParserAudit': evidence(STATIC),
            'sourceClientSha256': '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74',
            'decodedClientEvent': {'id': NPC_EVENT, 'name': 'NPC creation notification',
                'bodyLayout': 'little-endian record count followed by complete consecutive records',
                'countBytes': 4, 'maximumRecordCount': MAX_RECORDS, 'recordBytes': RECORD_BYTES,
                'npcIdOffsetWithinRecord': NPC_ID_OFFSET, 'imageIdOffsetWithinRecord': IMAGE_ID_OFFSET,
                'mapIdIsExternalEvidence': True, 'doesNotSpecifyWireOrReplayContainerFraming': True},
            'npcActor': {'constructorVa': '0x005ba4f2', 'imageIdArgument': 'low byte of source field',
                         'appearanceOffset': '0x394', 'concreteInitializerDispatchVa': '0x005bc907',
                         'concreteInitializerHasProtectedControlFlow': True},
            'sharedRoleDisplayResolver': {'constructorVa': '0x00424460', 'roleResolverVa': '0x00453690',
                'primaryPath': CFG_PATTERN, 'fallbackPath': INI_PATTERN,
                'scope': 'shared world character display, before final per-layer action resource selection'},
            'qualifiedStaticCalls': [{'fromVa': f'{start:#010x}', 'toVa': f'{end:#010x}', 'purpose': reason}
                                     for start, end, reason in CALLS],
            'targets': records, 'clientExecuted': False}


def verify_client(raw, expected):
    if sha(raw) != expected['sourceClientSha256']:
        raise ValueError('Unexpected client binary version')
    source = runpy.run_path(str(STATIC))
    source['verify_parser'](raw)
    read = source['pe_reader'](raw)

    def match(address, data):
        if read(address, len(data)) != data:
            raise ValueError(f'Pinned static world evidence changed at {address:#010x}')

    def transfer(opcode, address, target):
        match(address, bytes((opcode,)) + struct.pack('<i', target-address-5))

    for start, end, _ in CALLS:
        transfer(0xE8, start, end)
    for start, end in JUMPS:
        transfer(0xE9, start, end)

    match(0x5E7388, b'\x6a\x48\x2b\xc1\x59\x99\xf7\xf9\x83\xf8\x64')
    match(0x61640B, b'\x89\xbd\x7c\xf4\xff\xff')
    match(0x616418, b'\x6a\x48\x03\xc6\x50\x8d\x84\x35\x80\xf4\xff\xff\x50')
    match(0x61642D, b'\x83\xc6\x48')
    match(0x616439, b'\xbe' + struct.pack('<I', NPC_EVENT))
    match(0x5A308D, b'\x81\xfb' + struct.pack('<I', NPC_EVENT))
    match(0x5FCFE3, b'\x81\x7d\x08' + struct.pack('<I', NPC_EVENT))
    match(0x5FD042, b'\x83\xc6\x40\x8d\x46\xc4\x50')
    match(0x5CB46A, b'\x8a\x46\x20')
    match(0x5BA5D4, b'\x8a\x45\x10\xc7\x06\x54\x1f\x7a\x00\x88\x86\x94\x03\x00\x00')
    match(0x5CB48F, b'\xff\x90\xdc\x00\x00\x00')
    match(0x7A1F54 + 0xDC, struct.pack('<I', 0x5BC907))
    match(0x5AFF26, b'\x0f\xb6\x86\x94\x03\x00\x00\x50')
    match(0x5AB6CB, b'\x0f\xb6\x86\x94\x03\x00\x00\x50')
    match(0x424489, b'\x8a\x45\x08\x50\x8b\x4d\xf0\x83\xc1\x04')
    match(0x45369F, b'\x8a\x4d\x08\x88\x48\x04')
    match(0x4538C2, b'\x33\xc9\x8a\x48\x04\x51\x68' + struct.pack('<I', 0x7995E0))
    match(0x453764, b'\x8a\x48\x04\x51\x68' + struct.pack('<I', 0x7995BC))
    match(0x7995E0, CFG_PATTERN.encode() + b'\0')
    match(0x7995BC, INI_PATTERN.encode() + b'\0')
    match(0x453914, b'\x83\xbd\xf8\xfe\xff\xff\x00\x75\x0a')


def image_from_decoded_body(payload, npc_id):
    if len(payload) < 4:
        raise ValueError('NPC event body needs a count')
    count, = struct.unpack_from('<I', payload)
    if not 0 < count <= MAX_RECORDS or len(payload) != 4 + count*RECORD_BYTES:
        raise ValueError('Expected exact decoded NPC creation body, with no transport or replay framing')
    matches = []
    for offset in range(4, len(payload), RECORD_BYTES):
        record_npc, = struct.unpack_from('<I', payload, offset + NPC_ID_OFFSET)
        if record_npc == npc_id:
            image_id, = struct.unpack_from('<I', payload, offset + IMAGE_ID_OFFSET)
            if not 0 < image_id < 2**31:
                raise ValueError('NPC ImageID lies outside the expected positive range')
            matches.append(image_id)
    return matches


def verify_event_parser():
    # A synthetic count and row distinguish offsets and test fail-closed length checks.
    fixture = bytearray(4+RECORD_BYTES)
    struct.pack_into('<I', fixture, 0, 1)
    struct.pack_into('<I', fixture, 4+NPC_ID_OFFSET, 82)
    struct.pack_into('<I', fixture, 4+IMAGE_ID_OFFSET, 47)
    if image_from_decoded_body(fixture, 82) != [47] or image_from_decoded_body(fixture, 81):
        raise ValueError('NPC event reader did not preserve field identities')
    try:
        image_from_decoded_body(fixture[:-1], 82)
    except ValueError:
        return
    raise ValueError('NPC event reader accepted a truncated record')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--verify-client', type=Path, help='Pinned local Client.exe or its containing directory')
    source.add_argument('--verify-archive', type=Path, help='Pinned local QQTang-Local v1.3.4 archive')
    args = parser.parse_args()
    expected = report()
    verify_event_parser()
    if args.verify_client:
        path = args.verify_client
        verify_client((path/'Client.exe' if path.is_dir() else path).read_bytes(), expected)
    if args.verify_archive:
        with ZipFile(args.verify_archive) as archive:
            verify_client(archive.read('QQTang-Local/runtime/client-patched/Client.exe'), expected)
    encoded = (json.dumps(expected, ensure_ascii=False, indent=2)+'\n').encode()
    if args.check:
        if REPORT.read_bytes() != encoded:
            raise ValueError('The portable native route report has diverged from its evidence')
    else:
        REPORT.write_bytes(encoded)
    print('Verified native NPC ImageID field, world creation event and role selection. Individual ImageID values remain unresolved.')


if __name__ == '__main__':
    main()
