"""Compile original NPC action artwork for the remaining late expedition banks."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REF = HERE.parent / 'spring-native-adventure-trio-role79-114-v1'
WORK = runpy.run_path(str(REF / 'prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS, require = (
    WORK[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'require')
)


@dataclass(frozen=True)
class Actor:
    entity: int
    donor_role: int
    donor_cloth: int
    role: int
    cloth: int
    style_actor: int
    maps: dict[int, tuple[int, int]]
    master_version: int = 1


ACTORS = (
    Actor(30058, 81, 18101, 56, 25601, 30051, {1611: (1, 0)}),
    Actor(30067, 115, 18101, 208, 40801, 30066, {1618: (4, 0), 1619: (1, 0)}),
    Actor(30090, 132, 18707, 202, 40201, 30057, {1627: (1, 1), 1632: (1, 1), 1635: (1, 1)}),
    Actor(30091, 132, 18707, 203, 40301, 30066, {1627: (1, 1), 1632: (1, 1), 1636: (1, 1)}),
    Actor(30103, 135, 18801, 204, 40401, 30066, {1645: (1, 1)}),
    Actor(30104, 135, 18801, 205, 40501, 30051, {1650: (1, 1)}, master_version=2),
    Actor(30105, 136, 18802, 206, 40601, 30051, {1642: (1, 1)}),
    Actor(30106, 136, 18802, 207, 40701, 30066, {1648: (1, 1)}),
)

# The exact stock slot geometry, repeat indices, and decoded source hashes are fixed.
DONORS = {
    18101: {
        'stand': ('5900c2fd8d95c09dbcc3a491062f06b2547b929b98184ea19a782b071117ac72', (120, 120, 1, 6), {}),
        'walk': ('401a2bdc771100c7e8adfe55ebde68c20258c3763398ed5c2077ef6a82a681ad', (120, 120, 4, 24), {}),
        'die': ('f76b6155da360f42193cd011e9654c9c7c13e9545edb655acec1e9dc6ef6bfa0', (120, 192, 1, 9), {}),
    },
    18707: {
        'stand': ('7fc500af66474a005f4ac09b22a1394c31ae5420a64547e0494541e1cd0b7aaf', (112, 118, 1, 6), {3: 0}),
        'walk': ('8d2c614539604e79781c273d03839854b6dbdd70069712f34f01c027dbad6db6', (112, 123, 4, 24),
                 {9: 6, 21: 18}),
    },
    18801: {
        'stand': ('77a1da135506754155f24dc3ce15b07a6cfc8a72457d54171ea9d6b164235eda', (100, 100, 1, 6), {3: 0}),
        'walk': ('a89f6e6dba2cfcd9233ee60072f27c753c542f7ceb56798e7d72a84e956e413e', (106, 106, 4, 24),
                 {3: 0, 15: 12, 21: 18}),
    },
    18802: {
        'stand': ('cced363f0a47f836f1f1aac77ccf70c89d6763da26f39cc7acc7ab281ff98e51', (100, 100, 1, 6), {3: 0}),
        'walk': ('330be6106f7c5670e821fb170926e62494a6d03c44a106d41a7f8749f1b8623d', (106, 106, 4, 24),
                 {3: 0, 9: 6, 15: 12, 21: 18}),
    },
}
GRIDS = {'stand': ('idle', (3, 2)), 'walk': ('walk', (6, 3)), 'die': ('ends', (3, 3))}
ROW_CUTS = {
    (30058, 'ends'): (0, 390, 810, 1263),
    (30067, 'ends'): (0, 380, 770, 1216),
}


def identity_art(actor):
    return ROOT / 'assets/maps/exploration/creatures' / f'{actor.entity}-master-v{actor.master_version}.png'


def remove_porcelain_haze(cells):
    # Taper the original low-alpha wash where it meets the cel crop. Keep the opaque paint and echo core.
    for image, _ in cells:
        alpha = image.getchannel('A').point(lambda value: round(value * max(0, min(1, (value - 76) / 38))))
        image.putalpha(alpha)


def source_banks(actors):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    placements = sorted((map_id, a.entity, a.donor_role, count, bosses)
                        for a in actors for map_id, (count, bosses) in a.maps.items())
    entities = {a.entity for a in actors}
    require(sorted(tuple(row) for row in audit['placements'] if row[1] in entities) == placements,
            'Selected native expedition placements changed.')
    package, _, rows = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](rows)
    prefix = ADVENTURE['PREFIX']
    with ZipFile(ADVENTURE['STOCK_ARCHIVE']) as archive:
        loose = {name[len(prefix):].casefold() for name in archive.namelist() if name.startswith(prefix)}
    banks = {}
    native = WORK['NATIVE']
    for actor in actors:
        role_path = f'object/player/player{actor.role}'
        require(all(f'{role_path}.{ext}' not in loose and f'{role_path}.{ext}' not in stock for ext in ('ini', 'cfg')),
                f'Private role {actor.role} is already occupied in the fixed source.')
        require(identity_art(actor).is_file(), f'Missing original character master for {actor.entity}.')
        for action, (sha256, shape, aliases) in DONORS[actor.donor_cloth].items():
            stem = 'object/cloth/cloth'
            private = f'{stem}{actor.cloth}_{action}.img'
            require(private not in loose and private not in stock, f'Private animation already exists: {private}')
            original_path = f'{stem}{actor.donor_cloth}_{action}.img'
            raw, _ = READER.unpack_resource(package, stock[original_path])
            info, _ = native['inspect_native'](raw, metadata_only=True)
            actual_shape = (*info['declaredCanvas'], info['directions'], len(info['frames']))
            require(IO['digest'](raw) == sha256 and actual_shape == shape
                    and all(not slot['empty'] and slot['pixelMode'] == 3 for slot in info['frames']),
                    f'Fixed source animation differs: {original_path}')
            decoded = [native['decode_native_frame'](raw, slot) for slot in info['frames']]
            WORK['check_relation'](action, decoded, aliases)
            banks[actor.entity, action] = raw
    return placements, banks


def build(actors, check, audit_only):
    placements, originals = source_banks(actors)
    if audit_only:
        print(f'{len(actors)} actors and {sum(row[3] for row in placements)} placements passed the fixed-source audit.')
        return
    missing = [f'{a.entity}-{GRIDS[action][0]}.png' for a in actors for action in DONORS[a.donor_cloth]
               if not (HERE / f'{a.entity}-{GRIDS[action][0]}.png').is_file()]
    require(not missing, f'Original art required before installing: {", ".join(missing)}')
    replacements, evidence = [], []
    for actor in actors:
        sheets = {}
        for action in DONORS[actor.donor_cloth]:
            name, grid = GRIDS[action]
            sources = (identity_art(actor), REF / f'{actor.style_actor}-{name}.png')
            sheets[name] = WORK['ADAPTER']['sheet'](actor.entity, name, check, folder=HERE, grid=grid,
                                                   references=sources, row_cuts=ROW_CUTS.get((actor.entity, name)))
        if actor.entity == 30058:
            remove_porcelain_haze(sheets['ends'])
        banks, frames = {}, {}
        for action, (sha256, shape, aliases) in DONORS[actor.donor_cloth].items():
            banks[action], frames[action] = WORK['compile_bank'](
                HERE / str(actor.role), f'cloth{actor.cloth}_{action}.img', action,
                originals[actor.entity, action], sheets, check,
                donor_hash=sha256, donor_shape=shape, duplicate_from=aliases,
            )
        if actor.entity == 30058:
            frames['die']['sourceAlphaTaper'] = {'transparentThrough': 76, 'unmodifiedFrom': 114}
        maps = {str(map_id): count for map_id, (count, _) in actor.maps.items()}
        row = {'npcId': actor.entity, 'sourceImageId': actor.donor_role, 'privateImageId': actor.role,
               'privateCloth': actor.cloth, 'maps': maps}
        replacements.append({**row, 'frames': banks})
        evidence.append({**row, 'render': frames})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': replacements}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'sourcePlacements': placements,
                                                  'appearances': evidence}, check)
    _, _, _, maps, rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} banks, {sum(row["nonemptyPositions"] for row in rows)} visible positions, {len(maps)} maps.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--audit', action='store_true')
    args = parser.parse_args()
    build(ACTORS, args.check, args.audit)
