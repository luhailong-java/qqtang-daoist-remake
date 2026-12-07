"""Audit fixed adventure NPC placements and native image routes read-only."""

import argparse
from collections import Counter, defaultdict
from configparser import ConfigParser
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import runpy
from xml.etree import ElementTree
from zipfile import ZipFile
import zlib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA256 = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
SOURCE = 'https://github.com/Fireblossom/qqtang/blob/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/internal/game/mapdata/adventure_data.go'
FACTORY = ROOT / 'assets/creatures/spring-native-npc-world-route-audit-v1/world-route.json'
MAP_FILE = re.compile(r'config/battlefield_map(\d+)\.dat')
ROLE_FILE = re.compile(r'object/player/player(\d+)\.(ini|cfg)')


def digest(data):
    return sha256(data).hexdigest()


def read_ini(data):
    parser = ConfigParser(interpolation=None)
    parser.read_string(data.decode('gb18030'))
    return parser


def map_records(encoded, size):
    # Fixed release layout documented at the pinned format source.
    if not (2 < len(encoded) < 100_000 and 0 < size < 100_000):
        raise ValueError('Unexpected battlefield record extent')
    data = bytearray(encoded)
    data[-1] ^= data[0]
    for index in range(len(data) - 2, -1, -1):
        data[index] ^= data[index + 1]
    inflate = zlib.decompressobj()
    xml = inflate.decompress(data, size + 2)
    if not (len(xml) >= size and xml[size:] in (b'', b'\n') and inflate.eof
            and not inflate.unused_data and not inflate.unconsumed_tail):
        raise ValueError('Battlefield record does not match its declared extent')
    document = xml[:size].split(b'\0', 1)[0]
    if re.search(rb'<!DOCTYPE|<!ENTITY', document, re.I):
        raise ValueError('Unexpected external XML declaration')
    root = ElementTree.fromstring(document.decode('gbk'))
    for row in root.iter('NPCInfo'):
        yield int(row.attrib['NPCID']), int(row.attrib['ImageID']), int(row.attrib['IsBoss']) != 0


def role_recipes(config):
    for action in config.sections():
        if not re.fullmatch(r'[a-z]+', action):
            continue
        for part, index in config[action].items():
            if re.fullmatch(r'[a-z]+', part) and index.isascii() and index.isdecimal() and int(index):
                yield action, f'object/{part}/{part}{int(index)}_{action}.img'


def inspect_resource(data, metadata):
    info, _ = metadata(data, metadata_only=True)
    nonempty = [frame for frame in info['frames'] if not frame['empty']]
    shapes = {(frame['width'], frame['height'], tuple(frame['frameOffset']), frame['encodedPixelSha256'])
              for frame in nonempty}
    return {
        'sha256': digest(data), 'version': info['version'], 'canvas': info['declaredCanvas'],
        'directions': info['directions'], 'frames': info['frameCount'], 'uniqueNonemptyFrames': len(shapes),
        'emptyFrameIndices': [frame['index'] for frame in info['frames'] if frame['empty']],
        'pixelModes': sorted({frame['pixelMode'] for frame in nonempty}),
        'trailingBytes': info['trailingByteLength'],
    }


def capture():
    with ARCHIVE.open('rb') as stream:
        if file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA256:
            raise ValueError('Battlefield source archive changed')
    native = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
    reader = native['reader']
    with ZipFile(ARCHIVE) as archive:
        loose = {name[len(PREFIX):].casefold(): name for name in archive.namelist() if name.startswith(PREFIX)}
        index = archive.read(loose['data/object.idx'])
        package = archive.read(loose['data/object.pkg'])
        packed = {item['path'].replace('\\', '/').casefold(): item
                  for item in reader.parse_index(index, len(package))['entries']}
        paths = packed.keys() | loose.keys()

        def read(path):
            if path in packed and path in loose:
                raise ValueError(f'Ambiguous loose and packaged source: {path}')
            if path in packed:
                return reader.unpack_resource(package, packed[path])[0]
            return archive.read(loose[path])

        game_config = read('config/gamecfg.ini')
        sizes = read_ini(game_config)
        layout = {int(match[1]): name for name in paths if (match := MAP_FILE.fullmatch(name))}
        declared = {int(section.removeprefix('battlefield_map')) for section in sizes.sections()
                    if re.fullmatch(r'battlefield_map\d+', section) and sizes.has_option(section, 'mapCfgSize')}
        if declared != layout.keys():
            raise ValueError('Fixed declared battlefield table and file inventory differ')
        maps, places, boss_places = [], Counter(), Counter()
        for map_id, path in sorted(layout.items()):
            encoded = read(path)
            size = sizes.getint(f'battlefield_map{map_id}', 'mapCfgSize')
            rows = list(map_records(encoded, size))
            if any(image != (image & 0xff) for _, image, _ in rows):
                raise ValueError(f'Wide ImageID detected in map {map_id}; inspect native low-byte routing')
            places.update((map_id, npc, image) for npc, image, _ in rows)
            boss_places.update((map_id, npc, image) for npc, image, boss in rows if boss)
            maps.append({'mapId': map_id, 'sourceSha256': digest(encoded), 'declaredBytes': size,
                         'placements': len(rows), 'bossPlacements': sum(boss for _, _, boss in rows)})

        counts_by_image, counts_by_npc, bosses_by_image = Counter(), Counter(), Counter()
        by_image, by_npc = defaultdict(set), defaultdict(set)
        for (map_id, npc, image), count in places.items():
            counts_by_image[image] += count
            counts_by_npc[npc] += count
            bosses_by_image[image] += boss_places[map_id, npc, image]
            by_image[image].add(npc)
            by_npc[npc].add(image)

        recipes, primary_cfgs, ini_hashes = {}, {}, {}
        all_ini_consumers = defaultdict(set)
        for path in sorted(paths):
            if not (match := ROLE_FILE.fullmatch(path)):
                continue
            image, ext = int(match[1]), match[2]
            data = read(path)
            if ext == 'cfg':
                primary_cfgs[image] = digest(data)
                continue
            ini_hashes[image] = digest(data)
            recipes[image] = list(role_recipes(read_ini(data)))
            for _, resource in recipes[image]:
                all_ini_consumers[resource].add(image)
        if set(by_image) & primary_cfgs.keys() or set(by_image) - recipes.keys():
            raise ValueError('Placed ImageID has unexpected .cfg precedence or missing .ini')

        roles, recipe_use = [], defaultdict(list)
        present_use, filename_only = defaultdict(set), defaultdict(set)
        missing_by_action = Counter()
        for image in sorted(by_image):
            recipe = recipes[image]
            present = sorted(resource for _, resource in recipe if resource in paths)
            missing = sorted(resource for _, resource in recipe if resource not in paths)
            missing_by_action.update(action for action, resource in recipe if resource not in paths)
            roles.append({'imageId': image, 'npcIds': sorted(by_image[image]), 'placements': counts_by_image[image],
                          'bossPlacements': bosses_by_image[image], 'iniSha256': ini_hashes[image],
                          'presentRecipeResources': present, 'absentRecipeResources': missing})
            recipe_use[tuple(present)].append(image)
            for resource in present:
                present_use[resource].add(image)
            stems = {name.rsplit('_', 1)[0] for _, name in recipe}
            for path in paths:
                if path.endswith('.img') and path.rsplit('_', 1)[0] in stems and path not in present:
                    filename_only[path].add(image)
        if present_use.keys() & filename_only.keys():
            raise ValueError('A named resource is recipe-bound under one role and filename-only under another')

        resources, same_bytes = [], defaultdict(list)
        for path in sorted(present_use.keys() | filename_only.keys()):
            bound_roles = present_use.get(path, set())
            optional_roles = filename_only.get(path, set())
            data = read(path)
            details = inspect_resource(data, native['inspect_native'])
            roles_for_path = sorted(bound_roles | optional_roles)
            resource = {'nativePath': path, 'roles': roles_for_path,
                        'archiveLocation': 'object.pkg' if path in packed else 'loose',
                        'route': 'placed-role-ini' if bound_roles else 'same-layer-filename-only',
                        'placementsUnderBoundRoles': sum(counts_by_image[image] for image in bound_roles),
                        'bossPlacementsUnderBoundRoles': sum(bosses_by_image[image] for image in bound_roles),
                        'otherIniRoles': sorted(all_ini_consumers[path] - by_image.keys()), **details}
            resources.append(resource)
            same_bytes[details['sha256']].append(path)

    counts = (len(maps), sum(places.values()), len(by_npc), len(by_image),
              sum(map(len, by_npc.values())), len(recipe_use), len(present_use), len(filename_only))
    if counts != (49, 467, 97, 67, 104, 57, 146, 4):
        raise ValueError(f'Fixed placement and appearance counts changed: {counts}')
    return {
        'schemaVersion': 1,
        'source': {'archiveSha256': ARCHIVE_SHA256, 'configSha256': digest(game_config),
                   'packageSha256': digest(package), 'indexSha256': digest(index), 'mapFormat': SOURCE,
                   'worldRouteEvidence': FACTORY.relative_to(ROOT).as_posix(),
                   'worldRouteEvidenceSha256': digest(FACTORY.read_bytes())},
        'summary': dict(zip(('maps', 'placements', 'npcIds', 'imageIds', 'npcImagePairs',
                             'distinctPresentRecipeSets', 'presentRecipePaths', 'filenameOnlyPaths'), counts, strict=True)),
        'bossPlacements': sum(boss_places.values()),
        'maps': maps,
        'placementColumns': ['mapId', 'npcId', 'imageId', 'placements', 'bossPlacements'],
        'placements': [[*key, count, boss_places[key]] for key, count in sorted(places.items())],
        'npcImageVariants': [{'npcId': npc, 'imageIds': sorted(images), 'placements': counts_by_npc[npc]}
                             for npc, images in sorted(by_npc.items()) if len(images) > 1],
        'imageRoles': roles,
        'sharedImageIdGroups': [image for image, ids in sorted(by_image.items()) if len(ids) > 1],
        'sharedPresentRecipeSets': sorted(images for images in recipe_use.values() if len(images) > 1),
        'sameResourceBytes': sorted(group for group in same_bytes.values() if len(group) > 1),
        'resources': resources,
        'missingRecipeRoleLayerBindingsByAction': dict(sorted(missing_by_action.items())),
        'presentDistinctPathsByAction': dict(sorted(Counter(path.rsplit('_', 1)[1].removesuffix('.img')
                                                           for path in present_use).items())),
        'roleIniCountExamined': len(recipes),
        'primaryCfgsOutsidePlacedRoles': primary_cfgs,
        'untestedInRuntime': ['action triggers and timing', 'fallback for absent names', 'spawn filename dispatch',
                              'active installations and user visual approval'],
    }


def serialize(audit):
    entries = []
    for key, value in audit.items():
        if isinstance(value, list) and value:
            items = ',\n'.join('    ' + json.dumps(item, ensure_ascii=False, sort_keys=True) for item in value)
            entries.append(f'  "{key}": [\n{items}\n  ]')
        else:
            entries.append(f'  "{key}": ' + json.dumps(value, ensure_ascii=False, sort_keys=True))
    return '{\n' + ',\n'.join(entries) + '\n}\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify the checked-in evidence without writing')
    args = parser.parse_args()
    target = HERE / 'evidence.json'
    evidence = serialize(capture()).encode('utf-8')
    if args.check:
        if target.read_bytes() != evidence:
            raise ValueError('Fixed release evidence differs')
    else:
        target.write_bytes(evidence)
    print('Verified 49 maps, 467 placements, 97 NPC IDs, 67 image roles and 146 recipe-bound IMG files.')


if __name__ == '__main__':
    main()
