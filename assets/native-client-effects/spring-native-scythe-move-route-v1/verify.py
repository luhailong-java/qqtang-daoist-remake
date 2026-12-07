"""Verify the fixed scythe movement recipe resolution without opening the client."""

import argparse
import ast
from collections import Counter
from configparser import ConfigParser
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import struct
from xml.etree import ElementTree
from zipfile import ZipFile
import zlib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAP = runpy.run_path(str(ROOT / 'assets/creatures/spring-native-jar-map-binding-v1/binding.py'))
PE = runpy.run_path(str(ROOT / 'assets/native-client-characters/player-pilot-v1/classics-native-cloth-action-routing-v1/prepare.py'))
CODEC = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
ART = HERE.parent / 'spring-native-qi-and-scythe-v1/qi-and-scythe-live-v1/manifest.json'
PREFIX, ARCHIVE = MAP['PREFIX'], MAP['ARCHIVE']
PROP = 'config/errorPPP.ini'
CONFIG = 'config/GameCFG.ini'
MAP1606 = 'config/battlefield_map1606.dat'
NEUTRAL = 'effect/siwangliandao.eff'
SKILL_IDS = (21025, 21029)
STRINGS = (0x7F6CD0, 0x7F6CD8, 0x7F6CDC, 0x7F6CE4)
WINDOWS = {
    'moveAttributeReader': (0x5EAF7B, 0x117),
    'moveEnter': (0x5F8CEC, 0xA4),
    'moveUpdate': (0x5F8C14, 0xD8),
    'targetAndDirectionEndpoint': (0x5F913B, 0x6D),
    'moveEffectResolver': (0x5F91A8, 0x147),
    'effectLoader': (0x583FF0, 0xC5),
}


def digest(data):
    return sha256(data).hexdigest()


def xml(raw):
    text = raw.rstrip(b'\0').decode('gbk')
    if re.search(r'<!DOCTYPE|<!ENTITY', text, re.IGNORECASE):
        raise ValueError('Expected a standalone fixed game record')
    return ElementTree.fromstring(text)


def unpack_props(raw, declared):
    if not 2 < len(raw) < 100_000 or declared != 162_143:
        raise ValueError('Unexpected fixed property table size')
    stream = bytearray(raw)
    stream[-1] ^= stream[0]
    for index in range(len(stream) - 2, -1, -1):
        stream[index] ^= stream[index + 1]
    decoder = zlib.decompressobj()
    record = decoder.decompress(stream, declared + 1)
    if len(record) != declared or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError('Invalid compressed property table')
    return xml(record)


def imports(program, addresses):
    u32 = PE['u32']
    pe = u32(program, 60)
    base = u32(program, pe + 52)
    read = PE['pe_reader'](program)
    folder = base + u32(program, pe + 128)
    result = {}
    for slot in range(250):
        names, _, _, library, slots = struct.unpack('<5I', read(folder + slot * 20, 20))
        if not any((names, library, slots)):
            break
        for index in range(2000):
            original = u32(read(base + (names or slots) + index * 4, 4))
            if not original:
                break
            address = base + slots + index * 4
            if address not in addresses or original & 0x80000000:
                continue
            name = read(base + original + 2, 96).split(b'\0')[0]
            if name.startswith((b'?find_last_of@', b'?insert@')):
                result[address] = name.split(b'@', 1)[0][1:].decode('ascii')
    return result


def native_route(program):
    if digest(program) != PE['EXE_SHA']:
        raise ValueError('Active executable does not match the audited build')
    read = PE['pe_reader'](program)

    def string(address):
        return read(address, 24).split(b'\0')[0].decode('ascii')

    def call(address, instruction=0xe8):
        data = read(address, 5)
        if data[0] != instruction:
            raise ValueError(f'Changed native direct branch at {address:#x}')
        return address + 5 + struct.unpack_from('<i', data, 1)[0]

    suffixes = tuple(string(address) for address in STRINGS)
    if (suffixes != ('_RIGHT', '_UP', '_LEFT', '_DOWN') or string(0x798EB4) != '.'
            or string(0x7F6CC8) != 'effect\\' or string(0x7F6670) != 'AnimID'
            or read(0x5F91FB, 4) != bytes.fromhex('0fb64051')
            or read(0x5F920A, 2) != bytes.fromhex('752c')
            or read(0x5F918B, 2) != bytes.fromhex('750e')
            or read(0x5F9256, 6) != bytes.fromhex('ff1518218600')
            or read(0x5F926D, 6) != bytes.fromhex('ff1514218600')
            or call(0x5F8D67) != 0x5F91A8 or call(0x5F929B) != 0x405489
            or call(0x405489, 0xe9) != 0x583FF0
            or imports(program, (0x862114, 0x862118)) != {0x862114: 'insert', 0x862118: 'find_last_of'}):
        raise ValueError('Fixed movement effect renderer differs')
    return {'nativeClientSha256': digest(program), 'suffixByDirection': list(suffixes),
            'moveConfigProperty': 'AnimID', 'nativeLoaderPrefix': 'effect/',
            'defaultSuffix': '', 'untargetedNoncardinalEndpoint': 'start',
            'targetedNoncardinalSkillUseObserved': False,
            'instructionWindows': {label: {'address': hex(address), 'bytes': length,
                                           'sha256': digest(read(address, length))}
                                   for label, (address, length) in WINDOWS.items()}}


def placed_skills(archive, config):
    occurrences = Counter()
    for section in config.sections():
        match = re.fullmatch(r'battlefield_map(\d+)', section)
        if not match:
            continue
        map_data = archive.read(PREFIX + 'config/' + section + '.dat')
        root = xml(MAP['decode'](map_data, config.getint(section, 'mapCfgSize')))
        for group in root.iter('NPCs'):
            for npc in group:
                identity = npc.find('NPCInfo')
                skills = npc.find('NPCSkillInfo')
                if identity is None or skills is None:
                    continue
                for skill in skills:
                    ident = skill.get('SkiLLID')
                    if ident in ('21025', '21029'):
                        fields = (int(match[1]), int(identity.get('NPCID')), int(identity.get('ImageID')),
                                  int(ident), int(skill.get('SkillTrigger')))
                        occurrences[fields] += 1
    if occurrences != {(1606, 30013, 84, 21025, 1): 5, (1606, 30014, 85, 21029, 1): 1}:
        raise ValueError('Pinned NPC movement skill registrations changed')
    return [[*row, count] for row, count in sorted(occurrences.items())]


def name_index(raw, length):
    records = CODEC['reader'].parse_index(raw, length)['entries']
    return {item['path'].replace('\\', '/').casefold(): item for item in records}


def capture():
    with ZipFile(ARCHIVE) as source:
        scope = native_route(source.read(PREFIX + 'Client.exe'))
        config_raw = source.read(PREFIX + CONFIG)
        config = ConfigParser(interpolation=None)
        config.read_string(config_raw.decode('gbk'))
        props_raw = source.read(PREFIX + PROP)
        declared = config.getint('prop', 'propCfgSize')
        props = unpack_props(props_raw, declared)
        skills = []
        for ident, distance in zip(SKILL_IDS, (10, 5), strict=True):
            item, = props.findall(f'ID{ident}')
            movement = item.find('MoveState')
            fields = {key: int(movement.get(key)) for key in ('MoveType', 'MoveSpeed', 'MaxMoveDistance')}
            if movement.get('AnimID') != 'siwangliandao.eff' or list(fields.values()) != [0, 300, distance]:
                raise ValueError('Fixed scythe movement registration changed')
            skills.append({'skillId': ident, 'registeredBaseName': movement.get('AnimID'), **fields})
        idx = name_index(source.read(PREFIX + 'data/object.idx'), source.getinfo(PREFIX + 'data/object.pkg').file_size)
        if PREFIX + NEUTRAL in source.namelist() or NEUTRAL in idx:
            raise ValueError('An original unsuffixed scythe resource was discovered')
        recipe_records = []
        for direction, suffix in enumerate(scope['suffixByDirection']):
            path = NEUTRAL.removesuffix('.eff') + suffix + '.eff'
            data = source.read(PREFIX + path)
            ver, tracks, order = ast.literal_eval(data.decode('ascii'))
            rows = [[track[0], track[1][2], stamps[-1][0]] for track, stamps in tracks]
            if ver != 9 or [row[0] for row in rows] != [93, 96 if direction % 2 == 0 else 97] or any(row[-1] != 740 for row in rows):
                raise ValueError('Fixed directional recipe art or timing changed')
            recipe_records.append({'direction': direction, 'nativePath': path, 'sha256': digest(data),
                                   'recipeVersion': ver, 'drawOrder': order, 'tracks': rows})
        placements = placed_skills(source, config)
        map1606_sha = digest(source.read(PREFIX + MAP1606))
    art = json.loads(ART.read_bytes())
    expected = {f'object/magic/magic{slot:04d}.img' for slot in (93, 96, 97)}
    arts = {row['nativePath']: row['sha256'] for row in art['items'] if row['nativePath'] in expected}
    if arts.keys() != expected:
        raise ValueError('Original project scythe art references changed')
    return {'schemaVersion': 1, 'propFile': PROP, 'propFileSha256': digest(props_raw), 'propXmlBytes': declared,
            'gameConfigSha256': digest(config_raw), 'skills': skills,
            'map1606Sha256': map1606_sha,
            'placementColumns': ['mapId', 'npcId', 'imageId', 'skillId', 'skillTrigger', 'placements'],
            'placements': placements, 'route': scope, 'neutralPath': NEUTRAL, 'stockNeutralFilePresent': False,
            'trackColumns': ['magicImageId', 'imageFrameIntervalMs', 'lastAuthoredTimelineKeyMs'],
            'directionalRecipes': recipe_records, 'approvedPackedOriginalArtSha256': arts,
            'nativeRuntimeVerified': False}


def verify_client(client, data):
    paths = {PROP: data['propFileSha256'], CONFIG: data['gameConfigSha256'], MAP1606: data['map1606Sha256'],
             'Client.exe': data['route']['nativeClientSha256']}
    paths.update((recipe['nativePath'], recipe['sha256']) for recipe in data['directionalRecipes'])
    for path, sha in paths.items():
        if digest((client / path).read_bytes()) != sha:
            raise ValueError(f'Active reference differs: {path}')
    package = (client / 'data/object.pkg').read_bytes()
    index = name_index((client / 'data/object.idx').read_bytes(), len(package))
    if (client / NEUTRAL).exists() or NEUTRAL in index:
        raise ValueError('The active client already contains an unsuffixed variant')
    for path, sha in data['approvedPackedOriginalArtSha256'].items():
        decoded, _ = CODEC['reader'].unpack_resource(package, index[path])
        if digest(decoded) != sha or (client / path).exists():
            raise ValueError(f'Active original scythe art differs: {path}')


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--check', action='store_true')
    arg.add_argument('--verify-client', type=Path)
    args = arg.parse_args()
    data = capture()
    if args.verify_client:
        verify_client(args.verify_client, data)
    destination = HERE / 'route-evidence.json'
    expected = (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode()
    if args.check:
        if destination.read_bytes() != expected:
            raise ValueError('Stock scythe movement route differs')
    else:
        destination.write_bytes(expected)
    print('Verified six map placements, two MoveState registrations and four concrete movement recipes.')


if __name__ == '__main__':
    main()
