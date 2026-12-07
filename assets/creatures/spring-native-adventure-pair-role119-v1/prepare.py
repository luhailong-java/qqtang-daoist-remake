"""Compile the spider and inkstone bosses for the native cloth17601 action shapes."""

import argparse
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
TRIO = HERE.parent / 'spring-native-adventure-trio-role79-114-v1'
WORK = runpy.run_path(str(TRIO / 'prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS, require = (
    WORK[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'require')
)
APPEARANCES = ((30071, 198, 39801, 30066), (30093, 199, 39901, 30051))
PLACEMENTS = [[1622, 30071, 119, 1, 1], [1636, 30093, 119, 1, 1]]
DONORS = {
    'stand': ('c84ddb76f5c4a00c0bd0486bffde21a73b84ac19c5e335a20baaa5853f302d88', (120, 120, 1, 6)),
    'walk': ('2e9f6ba54b2af99068d6ecdd7dc70d00b8db9c2ae0a273c96dd6fbb66fde8441', (120, 120, 4, 24)),
    'die': ('bd295dcfcc5b07f157f526df7370ddba199c6a90fd2aa8d68fafb1473d8b95a6', (120, 120, 1, 11)),
}
DIE_REPEATS = {3: 0, 4: 1, 5: 2}
GRIDS = {'idle': (3, 2), 'walk': (6, 3), 'ends': (4, 2)}


def prepare(check):
    catalog = json.loads(ADVENTURE['CATALOG'].read_bytes())
    actors = {row[0] for row in APPEARANCES}
    placements = [row for row in catalog['placements'] if row[2] == 119 or row[1] in actors]
    require(placements == PLACEMENTS, 'Native spider or inkstone boss placement changed.')
    package, _, rows = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](rows)
    appearances, evidence = [], []
    for entity, private_role, cloth, style_entity in APPEARANCES:
        sheets = {
            name: WORK['ADAPTER']['sheet'](entity, name, check, folder=HERE, grid=grid,
                                           reference=TRIO / f'{style_entity}-{name}.png')
            for name, grid in GRIDS.items()
        }
        banks, rendered = {}, {}
        for action, (sha256, shape) in DONORS.items():
            old_path = f'object/cloth/cloth17601_{action}.img'
            donor, _ = READER.unpack_resource(package, stock[old_path])
            repeats = DIE_REPEATS if action == 'die' else None
            banks[action], rendered[action] = WORK['compile_bank'](
                HERE / str(private_role), f'cloth{cloth}_{action}.img', action, donor, sheets, check,
                donor_hash=sha256, donor_shape=shape, duplicate_from=repeats, side_atlas_faces_west=True,
            )
        maps = {str(map_id): count for map_id, npc, _, count, _ in placements if npc == entity}
        row = {'npcId': entity, 'sourceImageId': 119, 'privateImageId': private_role,
               'privateCloth': cloth, 'maps': maps}
        appearances.append({**row, 'frames': banks})
        evidence.append({**row, 'render': rendered})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': appearances}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'sourcePlacements': placements,
                                                  'dieUsesNativeDuplicateFrom': DIE_REPEATS,
                                                  'appearances': evidence}, check)
    _, _, _, maps, banks = ADVENTURE['load'](manifest)
    print(f'{len(banks)} banks, {sum(bank["nonemptyPositions"] for bank in banks)} positions, {len(maps)} battlefields.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    prepare(parser.parse_args().check)
