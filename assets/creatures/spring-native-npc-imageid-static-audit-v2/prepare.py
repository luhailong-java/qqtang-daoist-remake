"""Check the fixed community sample's NPC ImageID lookup and offline probe evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile
import zlib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INPUTS = HERE.parent / 'spring-native-npc-binding-inputs-v1/art-inputs.json'
REPORT = HERE / 'static-audit.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
PREFIX = 'QQTang-Local/runtime/client-patched/'
CLIENT_SHA256 = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'
UPSTREAM = ('https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/'
            'internal/tooling/winlaunch/')
FIELDS = {'NPCID': (0x005E7A80, 4), 'ImageID': (0x005E7B17, 32)}
DECODER_PATH = 0x00892588
FAILURE = 0x005E7C28
ENCODED_SIZES = {1603: 1033, 1606: 627}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def report():
    inputs = INPUTS.read_bytes()
    maps = []
    for entry in json.loads(inputs)['identities']:
        map_id = entry['nativeMapId']
        if entry['nativeImageId'] is not None:
            raise ValueError('Input report has a newly confirmed native image ID')
        maps.append({'mapId': map_id, 'entityId': entry['gameplayEntityId'],
                     'archiveMember': PREFIX + entry['nativeBattlefieldConfig'],
                     'encodedSha256': entry['nativeBattlefieldConfigSha256'],
                     'encodedBytes': ENCODED_SIZES[map_id],
                     'declaredDecodedBytes': entry['clientExpectedDecodedConfigBytes'],
                     'nativeImageId': None})
    return {
        'schemaVersion': 1,
        'scope': 'Fixed v1.3.4 community sample, static metadata search',
        'inputs': {'file': INPUTS.relative_to(ROOT).as_posix(), 'sha256': sha(inputs)},
        'configFrames': {'battlefieldFiles': 49, 'experienceFiles': 1, 'leadingByte': '0xa2'},
        'standardDeflateProbe': {'variants': ['zlib', 'raw deflate', 'gzip'], 'offsetsInclusive': [0, 31],
                                 'singleByteXorInclusive': [0, 255], 'matchingStreams': 0},
        'requiredFields': {name: {'readerCallVa': f'{va:#010x}', 'recordByteOffset': offset}
                           for name, (va, offset) in FIELDS.items()},
        'failedFieldReadExitVa': f'{FAILURE:#010x}',
        'battlefieldParserEntryVa': f'{DECODER_PATH:#010x}',
        'publicDecoderEnvironment': 'Initialized 32-bit client process',
        'publicDecoderReferences': [UPSTREAM + name for name in
                                    ('client_file_decode_windows.go', 'client_resource_decode_windows.go')],
        'maps': maps,
    }


def pe_reader(image):
    pe = struct.unpack_from('<I', image, 0x3c)[0]
    if image[pe:pe + 4] != b'PE\x00\x00':
        raise ValueError('Pinned executable is not a PE image')
    section_count = struct.unpack_from('<H', image, pe + 6)[0]
    optional_size = struct.unpack_from('<H', image, pe + 20)[0]
    base = struct.unpack_from('<I', image, pe + 52)[0]
    table = pe + 24 + optional_size
    sections = [struct.unpack_from('<8s4I', image, table + i * 40) for i in range(section_count)]

    def read(va, size):
        for _, _, start, length, pointer in sections:
            delta = va - base - start
            if 0 <= delta <= length - size:
                return image[pointer + delta:pointer + delta + size]
        raise ValueError(f'Pinned address outside file sections: {va:#x}')

    return read


def verify_parser(image):
    read = pe_reader(image)
    for name, (address, offset) in FIELDS.items():
        operand = struct.unpack('<I', read(address - 4, 4))[0]
        call = read(address, 5)
        if read(operand, len(name) + 1) != name.encode() + b'\0' or call[0] != 0xe8:
            raise ValueError(f'Pinned field operand changed: {name}')
        if address + 5 + struct.unpack('<i', call[1:])[0] != 0x0059A83B:
            raise ValueError(f'Pinned integer-field parser changed: {name}')
        test_and_branch = read(address + 5, 8)
        if test_and_branch[:4] != b'\x85\xc0\x0f\x84' or (
                address + 13 + struct.unpack('<i', test_and_branch[4:])[0] != FAILURE):
            raise ValueError(f'Failed field lookup no longer exits the shared branch: {name}')
        store = {4: 0x005e7a95, 32: 0x005e7b29}[offset]
        if read(store, 3) != bytes((0x89, 0x46, offset)):
            raise ValueError(f'Pinned record field offset changed: {name}')
    loader_call = read(0x005e7348, 5)
    if loader_call[0] != 0xe8 or 0x005e734d + struct.unpack('<i', loader_call[1:])[0] != DECODER_PATH:
        raise ValueError('Pinned battlefield parse entry changed')
    if read(FAILURE, 2) != b'\x32\xdb' or read(0x005e7c3d, 2) != b'\x8a\xc3':
        raise ValueError('Pinned shared failure branch no longer returns zero')


def verify_source(path, expected):
    with ZipFile(path) as archive:
        members = [name for name in archive.namelist()
                   if re.fullmatch(re.escape(PREFIX) + r'config/(?:battlefield_map\d+|pvedata)\.dat', name)]
        if len(members) != 50 or PREFIX + 'config/pvedata.dat' not in members or any(
                archive.read(name)[:1] != b'\xa2' for name in members):
            raise ValueError('Pinned .dat family differs')
        image = archive.read(PREFIX + 'Client.exe')
        if sha(image) != CLIENT_SHA256:
            raise ValueError('Pinned executable hash differs')
        verify_parser(image)
        for row in expected['maps']:
            raw = archive.read(row['archiveMember'])
            if len(raw) != row['encodedBytes'] or sha(raw) != row['encodedSha256']:
                raise ValueError(f"Pinned map config differs: {row['mapId']}")
            decoded_size = row['declaredDecodedBytes']
            for key in range(256):
                payload = bytes(value ^ key for value in raw)
                for offset in range(32):
                    for wbits in (15, -15, 31):
                        decompressor = zlib.decompressobj(wbits)
                        try:
                            candidate = decompressor.decompress(payload[offset:], decoded_size + 1)
                        except zlib.error:
                            continue
                        if decompressor.eof and len(candidate) == decoded_size:
                            raise ValueError(f"New exact-length decode candidate for map {row['mapId']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--archive', type=Path, default=ARCHIVE)
    args = parser.parse_args()
    expected = report()
    rendered = (json.dumps(expected, ensure_ascii=False, indent=2) + '\n').encode()
    if args.verify_source or not args.check:
        verify_source(args.archive, expected)
    if args.check:
        if rendered != REPORT.read_bytes():
            raise ValueError('Static audit report differs from the inputs and pinned evidence')
    else:
        REPORT.write_bytes(rendered)
    print('Verified pinned NPC evidence. Actual ImageID values still require matching decoded NPCInfo records.')


if __name__ == '__main__':
    main()
