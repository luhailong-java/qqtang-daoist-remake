"""Assemble the two independent guardian appearances for the native cloth17801 views."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
TRIO = HERE.parent / 'spring-native-adventure-trio-role79-114-v1'
WORK = runpy.run_path(str(TRIO / 'prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS, require = (
    WORK[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'require')
)
PLACEMENTS = [[1610, 30055, 78, 1, 1], [1620, 30069, 117, 1, 1]]
APPEARANCES = ((30055, 78, 37, 23701, 30066), (30069, 117, 189, 38901, 30051))
DONORS = {
    'stand': ('5d67cd51ed9ed5c8288fe21801796569e38ee34b0a18e2e18257d21767d73280', (120, 120, 1, 6)),
    'walk': ('302d13bc10998979b999cb2e289a2c9a9d6fbf8159b8840b6e090cf5265684de', (120, 120, 4, 24)),
}


def load_sheets(entity, style_entity, check):
    adapter = WORK['ADAPTER']
    walk = adapter['sheet'](entity, 'walk', check, folder=HERE, grid=(6, 3),
                            reference=TRIO / f'{style_entity}-walk.png')
    idle_style = TRIO / f'{style_entity}-idle.png'
    if entity == 30069:
        original = HERE / '30069-idle.png'
        identity = HERE.parents[2] / 'assets/maps/exploration/creatures/30069-master-v1.png'
        with Image.open(original) as image:
            adapter['record_generation'](original, image.size, (identity, idle_style), check)
        idle = adapter['sheet'](entity, 'idle-alpha', check, folder=HERE, grid=(3, 2),
                                references=(original, identity, HERE / '30055-idle.png'))
    else:
        idle = adapter['sheet'](entity, 'idle', check, folder=HERE, grid=(3, 2), reference=idle_style)
    return {'walk': walk, 'idle': idle}


def prepare(check):
    catalog = json.loads(ADVENTURE['CATALOG'].read_bytes())
    placements = [row for row in catalog['placements'] if row[2] in (78, 117) or row[1] in (30055, 30069)]
    require(placements == PLACEMENTS, 'Native guardian placements or boss flags changed.')
    package, _, rows = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](rows)
    appearances, evidence = [], []
    for entity, source_role, private_role, cloth, style_entity in APPEARANCES:
        sheets = load_sheets(entity, style_entity, check)
        banks, rendered = {}, {}
        for action, (sha256, shape) in DONORS.items():
            path = f'object/cloth/cloth17801_{action}.img'
            donor, _ = READER.unpack_resource(package, stock[path])
            banks[action], rendered[action] = WORK['compile_bank'](
                HERE / str(private_role), f'cloth{cloth}_{action}.img', action, donor, sheets, check,
                donor_hash=sha256, donor_shape=shape, side_atlas_faces_west=True,
            )
        maps = {str(map_id): count for map_id, npc, _, count, _ in placements if npc == entity}
        row = {'npcId': entity, 'sourceImageId': source_role, 'privateImageId': private_role,
               'privateCloth': cloth, 'maps': maps}
        appearances.append({**row, 'frames': banks})
        idle_file = '30069-idle-alpha.png' if entity == 30069 else f'{entity}-idle.png'
        evidence.append({**row, 'artwork': {'idle': idle_file, 'walk': f'{entity}-walk.png'},
                         'render': rendered})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': appearances}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'sourcePlacements': placements,
                                                   'appearances': evidence}, check)
    _, _, _, maps, banks = ADVENTURE['load'](manifest)
    print(f'{len(banks)} banks, {sum(bank["nonemptyPositions"] for bank in banks)} positions, {len(maps)} battlefields.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    prepare(parser.parse_args().check)
