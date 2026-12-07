"""Inventory fixed exploration NPC identities, compiled role routes and DIMG resources."""

import argparse
from collections import Counter, defaultdict
from configparser import ConfigParser
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
MAP_BINDING = runpy.run_path(str(HERE.parent / 'spring-native-jar-map-binding-v1/binding.py'))
ROOT, ARCHIVE, PREFIX = (MAP_BINDING[key] for key in ('ROOT', 'ARCHIVE', 'PREFIX'))
EXE = runpy.run_path(str(ROOT / 'assets/native-client-characters/player-pilot-v1/classics-native-cloth-action-routing-v1/prepare.py'))
NATIVE = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
NPC_FILE = re.compile(r'config/battlefield_map(\d+)\.dat')
ROLE_FILE = re.compile(r'object/player/player(\d+)\.(ini|cfg)')
WORLD_FILE = re.compile(r'object/([a-z]+)/\1(\d+)_([a-z]+(?:_m)?)\.img')
OUTPUT = HERE / 'bindings.json'


def digest(data):
    return sha256(data).hexdigest()


def parse_ini(data, encoding='gb18030'):
    cfg = ConfigParser(interpolation=None)
    cfg.read_string(data.decode(encoding))
    return cfg


def map_stock(reader, entries):
    config = reader('config/gamecfg.ini')
    game_cfg = parse_ini(config, 'gbk')
    declared = {int(section.removeprefix('battlefield_map')): game_cfg.getint(section, 'mapCfgSize')
                for section in game_cfg.sections() if re.fullmatch(r'battlefield_map\d+', section)}
    actual = {int(match[1]): path for path in entries if (match := NPC_FILE.fullmatch(path))}
    if declared.keys() != actual.keys():
        raise ValueError('Declared battlefield table differs from the supplied maps')
    placements, maps, exceptions = Counter(), [], []
    for map_id, length in sorted(declared.items()):
        encoded = reader(actual[map_id])
        xml = MAP_BINDING['decode'](encoded, length)
        pairs = MAP_BINDING['rows'](xml)
        if any(image <= 0 or image > 255 for _, image in pairs):
            raise ValueError(f'ImageID outside the verified native low byte in map {map_id}')
        placements.update((map_id, npc, image) for npc, image in pairs)
        maps.append([map_id, len(pairs)])
        try:
            longer = MAP_BINDING['decode'](encoded, length + 1)
        except ValueError:
            continue
        if longer != xml + b'\n':
            raise ValueError(f'Unexpected map size exception in {map_id}')
        exceptions.append({'mapId': map_id, 'mapCfgSize': length, 'inflatedBytes': len(longer),
                           'discardedTailHex': '0a', 'encodedSha256': digest(encoded)})
    if [(entry['mapId'], entry['mapCfgSize'], entry['inflatedBytes']) for entry in exceptions] != [(1650, 2403, 2404)]:
        raise ValueError('Fixed map terminal-newline exception changed')
    return config, placements, maps, exceptions


def native_labels(program):
    EXE['check_binary'](program)
    read, u32 = EXE['pe_reader'](program), EXE['u32']

    def string(va):
        return read(va, 16).split(b'\0')[0].decode('ascii')

    if (read(0x453AAA, 2) != b'\x33\xc0' or read(0x425425, 3) != b'\x83\xe2\x7f'
            or read(0x798E54, 28).split(b'\0')[0] != rb'object\%s\%s%d_%s_m.img'):
        raise ValueError('Expected ordinary gating or optional native path format changed')
    layers = []
    for index in range(19):
        get_name = u32(read(0x4489FB + index * 4, 4))
        name = string(u32(read(get_name + 1, 4)))
        dispatch = u32(read(0x426BC1 + index * 4, 4))
        category = read(dispatch + 9, 1)[0]
        variant = read(0x447FCE + category - 1, 1)[0]
        kind_name = u32(read(0x4478C9 + (category - 1) * 4, 4))
        if string(u32(read(kind_name + 1, 4))) != name or u32(read(0x447FAA + variant * 4, 4)) != 0x447CFC:
            raise ValueError(f'Unverified typed layer path: {name}')
        layers.append(name)
    return tuple(layers)


def role_data(reader, entries, layers):
    roles = defaultdict(dict)
    for path in sorted(entries):
        match = ROLE_FILE.fullmatch(path)
        if match:
            raw = reader(path)
            roles[int(match[1])][match[2]] = (digest(raw), raw)
    actions = EXE['ACTIONS']
    for ident, sources in sorted(roles.items()):
        ini = parse_ini(sources['ini'][1]) if 'ini' in sources else None
        if 'cfg' in sources:
            raw = sources['cfg'][1]
            if len(raw) != 19 * 7 * 4:
                raise ValueError(f'Unrecognized binary role configuration: {ident}')
            rows = struct.unpack('<133i', raw)
            policy = 'cfg'
        elif ini is not None:
            rows = tuple(ini.getint(action, layer, fallback=0) for layer in layers for action in actions)
            policy = 'ini'
        else:
            raise ValueError(f'Missing role configuration: {ident}')
        config = {kind: pair[0] for kind, pair in sources.items()}
        values = {layer: dict(zip(actions, rows[index * 7:index * 7 + 7], strict=True))
                  for index, layer in enumerate(layers)}
        yield ident, config, policy, values, ini


def path_for(layer, bank, action):
    return f'object/{layer}/{layer}{bank}_{action}.img'


def frame_meta(data):
    info, _ = NATIVE['inspect_native'](data, metadata_only=True)
    if not data.startswith(b'QQF\x1aDIMG'):
        raise ValueError('Expected a DIMG sequence')
    for frame in info['frames']:
        if not frame['empty']:
            NATIVE['decode_native_frame'](data, frame)
    return info['directions'], info['frameCount'], sum(not frame['empty'] for frame in info['frames'])


def analyze(placements, role_records, entries, reader, packed):
    role_ids = {image for _, _, image in placements}
    npc_ids = defaultdict(set)
    map_ids = defaultdict(set)
    counts = Counter()
    for (map_id, npc, image), occurrences in placements.items():
        npc_ids[image].add(npc)
        map_ids[image].add(map_id)
        counts[image] += occurrences

    active_paths, active_banks = defaultdict(set), defaultdict(set)
    records, logical, ordinary = [], defaultdict(set), []
    extra_names = defaultdict(set)
    for ident, config, chosen, values, ini in role_records:
        if ident in role_ids:
            records.append([ident, config.get('ini'), config.get('cfg'), chosen, counts[ident],
                            sorted(npc_ids[ident]), sorted(map_ids[ident])])
        for layer, gates in values.items():
            owned_bank = gates['stand']
            if owned_bank > 0:
                native_bank = owned_bank & 0xffff
                active_banks[layer, native_bank].add(ident)
            for action, gate in gates.items():
                if gate <= 0:
                    continue
                intended = path_for(layer, gate, action)
                candidate = path_for(layer, native_bank, action) if owned_bank > 0 else None
                if candidate is not None:
                    active_paths[candidate].add(ident)
                if ident in role_ids:
                    logical[intended].add(ident)
                    ordinary.append([ident, layer, action, gate, owned_bank, intended, candidate,
                                     bool(candidate and candidate in entries)])
        if ident in role_ids and ini is not None:
            for action in ini.sections():
                if action in EXE['ACTIONS']:
                    continue
                for layer, value in ini[action].items():
                    if layer in values and value.isascii() and value.isdecimal() and int(value):
                        extra_names[path_for(layer, int(value), action)].add(ident)
    if {row[0] for row in records} != role_ids:
        raise ValueError('At least one placed role has no stock INI or CFG')

    resources = []
    for native in sorted(entries):
        parsed = WORLD_FILE.fullmatch(native)
        if not parsed:
            continue
        layer, bank, action = parsed[1], int(parsed[2]), parsed[3]
        ordinary_roles = active_paths.get(native, set())
        family_roles = active_banks.get((layer, bank), set()) if not ordinary_roles else set()
        optional_gray = active_paths.get(native.replace('_m.img', '.img'), set()) if action.endswith('_m') else set()
        literal_roles = logical.get(native, set()) | extra_names.get(native, set())
        roles = (ordinary_roles | optional_gray | family_roles | literal_roles) & role_ids
        if not roles:
            continue
        raw = reader(native)
        try:
            directions, frames, nonempty = frame_meta(raw)
            inspected = 'decoded'
        except ValueError:
            directions = frames = nonempty = None
            inspected = 'unsupported'
        if ordinary_roles & role_ids:
            state = 'ordinary-bank'
        elif optional_gray & role_ids:
            state = 'gray-name-for-ordinary-bank'
        elif literal_roles:
            state = 'literal-config-only'
        else:
            state = 'same-bank-filename-only'
        other_roles = (ordinary_roles | optional_gray | family_roles | literal_roles) - roles
        resources.append([native, 'packed' if native in packed else 'loose', state, digest(raw), directions,
                          frames, nonempty, inspected, sorted(roles), len(other_roles), sorted(other_roles)])
    return records, ordinary, extra_names, resources


def capture():
    with ARCHIVE.open('rb') as stream:
        actual_archive_sha = file_digest(stream, 'sha256').hexdigest()
    if actual_archive_sha != MAP_BINDING['ARCHIVE_SHA']:
        raise ValueError('Unexpected fixed stock archive')
    with ZipFile(ARCHIVE) as archive:
        loose = {name[len(PREFIX):].casefold(): name for name in archive.namelist() if name.startswith(PREFIX)}
        pkg = archive.read(loose['data/object.pkg'])
        idx = archive.read(loose['data/object.idx'])
        inspector = NATIVE['reader']
        packed = {row['path'].replace('\\', '/').casefold(): row
                  for row in inspector.parse_index(idx, len(pkg))['entries']}
        entries = loose.keys() | packed.keys()

        def read(path):
            if path in packed and path in loose:
                raise ValueError(f'Ambiguous loose and packed source: {path}')
            return (inspector.unpack_resource(pkg, packed[path])[0] if path in packed else archive.read(loose[path]))

        program = read('client.exe')
        layers = native_labels(program)
        game_config, placements, maps, exceptions = map_stock(read, entries)
        all_roles = list(role_data(read, entries, layers))
        roles, bindings, literal, assets = analyze(placements, all_roles, entries, read, packed)
    stock_totals = (len(maps), sum(placements.values()), len({npc for _, npc, _ in placements}), len(roles))
    if stock_totals != (49, 467, 97, 67):
        raise ValueError(f'Fixed exploration inventory changed: {stock_totals}')
    return {
        'schemaVersion': 1,
        'scope': 'Pinned stock exploration only. Installed art and gameplay reachability are outside this inventory.',
        'source': {'archiveSha256': actual_archive_sha, 'nativeClientSha256': digest(program),
                   'gameCfgSha256': digest(game_config), 'packageIndexSha256': digest(idx),
                   'mapFormat': MAP_BINDING['SOURCE']},
        'summary': dict(zip(('maps', 'placements', 'npcIds', 'imageIds'), stock_totals, strict=True)) | {
            'distinctNpcImagePairs': len({(npc, image) for _, npc, image in placements}),
            'stockRoleConfigsExamined': len(all_roles),
            'sharedImageIds': sum(len(row[5]) > 1 for row in roles),
            'ordinaryActionGates': len(bindings),
            'ordinaryExistingPathCount': len({row[6] for row in bindings if row[7]}),
            'ordinaryMissingPathCount': len({row[6] for row in bindings if not row[7] and row[6]}),
            'ordinaryPathsSharedBetweenPlacedRoles': sum(row[2] == 'ordinary-bank' and len(row[8]) > 1 for row in assets),
            'ordinaryPathsWithOtherStockRoles': sum(row[2] == 'ordinary-bank' and row[9] > 0 for row in assets),
            'resourceKinds': dict(sorted(Counter(row[2] for row in assets).items())),
        },
        'mapLengthExceptions': exceptions,
        'mapsColumns': ['mapId', 'placements'], 'maps': maps,
        'placementColumns': ['mapId', 'NPCID', 'ImageID', 'occurrences'],
        'placements': [[*key, count] for key, count in sorted(placements.items())],
        'roleColumns': ['imageId', 'playerIniSha256', 'playerCfgSha256', 'selectedConfig', 'occurrences',
                        'npcIds', 'mapIds'], 'roles': roles,
        'cfgOutsidePlacedRoles': {str(ident): config['cfg'] for ident, config, _, _, _ in all_roles
                                  if ident not in {role[0] for role in roles} and 'cfg' in config},
        'bindingColumns': ['imageId', 'layer', 'action', 'positiveGate', 'standBank', 'literalGatePath',
                           'ordinaryBankPath', 'stockPathExists'],
        'bindings': bindings,
        'nonOrdinaryIniNamesColumns': ['literalIniPath', 'roleIds', 'stockPathExists'],
        'nonOrdinaryIniNames': [[path, sorted(roles), path in entries] for path, roles in sorted(literal.items())],
        'resourceColumns': ['nativePath', 'location', 'routeEvidence', 'sha256', 'directions',
                            'positions', 'nonemptyPositions', 'decoded', 'placedRoleIds',
                            'otherStockRoleCount', 'otherStockRoleIds'],
        'resources': assets,
    }


def serialize(data):
    fields = []
    for name, value in data.items():
        prefix = f'  "{name}": '
        if isinstance(value, list) and value:
            fields.append(prefix + '[\n' + ',\n'.join('    ' + json.dumps(row, ensure_ascii=False) for row in value) + '\n  ]')
        else:
            fields.append(prefix + json.dumps(value, ensure_ascii=False))
    return ('{\n' + ',\n'.join(fields) + '\n}\n').encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = capture()
    output = serialize(result)
    if args.check:
        if OUTPUT.read_bytes() != output:
            raise ValueError('Exploration binding inventory differs')
    else:
        OUTPUT.write_bytes(output)
    print(json.dumps(result['summary'], ensure_ascii=False))


if __name__ == '__main__':
    main()
