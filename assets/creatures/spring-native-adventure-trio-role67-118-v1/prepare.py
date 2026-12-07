"""Install three distinct original monsters through the native cloth16701 animation shape."""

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
APPEARANCES = ((30060, 67, 59, 25901, 30066), (30070, 118, 196, 39601, 30057),
               (30092, 118, 197, 39701, 30051))
PLACEMENTS = [[1611, 30060, 67, 1, 0], [1622, 30070, 118, 1, 1], [1632, 30092, 118, 1, 1]]
DONORS = {
    'stand': ('d61e96dd92f37ec638faacdc8f9b8896db7c90d333ff430f5b79695e7ccb1942', (120, 130, 1, 6)),
    'walk': ('ab3f4b65cc55eee3deb5f2de1d554150cff4bae62516801341a3014fdafd4e10', (120, 130, 4, 24)),
    'die': ('ec30ba1cfa67328657e56bf9b200bc0b35c2f707ba3bf3d684e57a2bab902547', (120, 192, 1, 9)),
}
GRIDS = {'idle': (3, 2), 'walk': (6, 3), 'ends': (3, 3)}
RETREAT_ROWS = {30060: (0, 380, 776, 1209), 30070: (0, 396, 791, 1209), 30092: (0, 400, 832, 1292)}


def load_sheets(entity, style_entity, check):
    adapter = WORK['ADAPTER']
    sheets = {}
    for name, grid in GRIDS.items():
        atlas = name
        reference = TRIO / f'{style_entity}-{name}.png'
        if name == 'ends' and entity == 30070:
            atlas, reference = 'ends-redraw', HERE / '30060-ends.png'
        row_cuts = RETREAT_ROWS.get(entity) if name == 'ends' else None
        sheets[name] = adapter['sheet'](entity, atlas, check, folder=HERE, grid=grid, reference=reference,
                                        row_cuts=row_cuts)
    return sheets


def prepare(check):
    catalog = json.loads(ADVENTURE['CATALOG'].read_bytes())
    actors = {row[0] for row in APPEARANCES}
    placements = [row for row in catalog['placements'] if row[2] in (67, 118) or row[1] in actors]
    require(placements == PLACEMENTS, 'Native appearance or boss placements changed.')
    package, _, rows = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](rows)
    appearances, evidence = [], []
    for entity, source_role, private_role, cloth, style_entity in APPEARANCES:
        sheets = load_sheets(entity, style_entity, check)
        banks, rendered = {}, {}
        for action, (sha256, shape) in DONORS.items():
            donor, _ = READER.unpack_resource(package, stock[f'object/cloth/cloth16701_{action}.img'])
            banks[action], rendered[action] = WORK['compile_bank'](
                HERE / str(private_role), f'cloth{cloth}_{action}.img', action, donor, sheets, check,
                donor_hash=sha256, donor_shape=shape, side_atlas_faces_west=entity in (30060, 30092),
            )
        maps = {str(map_id): count for map_id, npc, _, count, _ in placements if npc == entity}
        row = {'npcId': entity, 'sourceImageId': source_role, 'privateImageId': private_role,
               'privateCloth': cloth, 'maps': maps}
        appearances.append({**row, 'frames': banks})
        retreat = f'{entity}-ends-redraw.png' if entity == 30070 else f'{entity}-ends.png'
        evidence.append({**row, 'retreatArtwork': retreat, 'render': rendered})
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
