"""Fit the stump and bronze tripod bosses to the fixed native cloth18706 action banks."""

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
ROLE = 131
APPEARANCES = (
    (30088, 200, 40001, TRIO / '30051'),
    (30089, 201, 40101, HERE.parent / 'spring-native-adventure-trio-role67-118-v1' / '30092'),
)
PLACEMENTS = [[1626, 30089, 131, 1, 1], [1627, 30088, 131, 1, 1],
              [1631, 30088, 131, 1, 1], [1631, 30089, 131, 1, 1],
              [1634, 30088, 131, 1, 1], [1635, 30089, 131, 1, 1]]
DONORS = {
    'stand': ('70b05bca47a1a78745f91ffd51c719ed80c784c0d79554601d9f4dfa7ade8780', (150, 129, 1, 6)),
    'walk': ('9d442d95d1889fb3f57f3cc30e85434fcb4ec6bcf4731d7845aa2c3fb8888cfc', (150, 132, 4, 24)),
}


def build(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    actors = {record[0] for record in APPEARANCES}
    placements = [row for row in audit['placements'] if row[2] == ROLE or row[1] in actors]
    require(placements == PLACEMENTS, 'Native stump or bronze tripod boss placements changed.')
    package, _, rows = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](rows)
    appearances, evidence = [], []
    for entity, image_id, cloth, reference in APPEARANCES:
        sheets = {
            name: WORK['ADAPTER']['sheet'](entity, name, check, folder=HERE, grid=grid,
                                           reference=reference.with_name(f'{reference.name}-{name}.png'))
            for name, grid in (('idle', (3, 2)), ('walk', (6, 3)))
        }
        banks, rendered = {}, {}
        for action, (sha256, shape) in DONORS.items():
            donor, _ = READER.unpack_resource(package, stock[f'object/cloth/cloth18706_{action}.img'])
            banks[action], rendered[action] = WORK['compile_bank'](
                HERE / str(image_id), f'cloth{cloth}_{action}.img', action, donor, sheets, check,
                donor_hash=sha256, donor_shape=shape,
            )
        maps = {str(map_id): count for map_id, npc, _, count, _ in placements if npc == entity}
        row = {'npcId': entity, 'sourceImageId': ROLE, 'privateImageId': image_id, 'privateCloth': cloth, 'maps': maps}
        appearances.append({**row, 'frames': banks})
        evidence.append({**row, 'render': rendered})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': appearances}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'sourcePlacements': placements,
                                                  'appearances': evidence}, check)
    _, _, _, maps, banks = ADVENTURE['load'](manifest)
    print(f'{len(banks)} banks, {sum(bank["nonemptyPositions"] for bank in banks)} positions, {len(maps)} battlefields.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
