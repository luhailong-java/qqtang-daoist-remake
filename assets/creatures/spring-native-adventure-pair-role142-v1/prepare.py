"""Build the snow and wind sparrows on the unchanged Role142 frame layout."""

import argparse
import json
from pathlib import Path
import re
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAPER = HERE.parent / 'spring-native-paper-bamboo-role127-v1'
FEATHER_REFERENCE = HERE.parent / 'spring-native-moth-and-toad-shared-role75-111-v1/30045/profile-master.png'
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-moss-civet-role128-v1/prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS = (
    SHARED[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS')
)
DONOR_ROLE = 142
DONOR_CLOTH = 18808
DESIGNS = ((30112, 164, 36401), (30113, 165, 36501))


def read_sheet(entity, action, check):
    stem = f'{entity}-{action}'
    source = HERE / f'{stem}.png'
    prompt = HERE / f'{stem}-prompt.txt'
    provider_file = (HERE / f'{stem}-tool-output.txt').read_text(encoding='ascii').strip()
    SHARED['require'](re.fullmatch(r'exec-[a-f0-9-]{36}\.png', provider_file), f'Missing provider receipt for {stem}')
    identity = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    if action == 'idle-clean':
        references = (HERE / f'{entity}-idle.png', identity, HERE / f'{entity}-walk.png')
    else:
        motion = PAPER / ('30080-half1.png' if action == 'walk' else '30080-idle.png')
        references = (identity, motion, FEATHER_REFERENCE)
    columns, rows = (4, 3) if action == 'walk' else (3, 1)
    with Image.open(source) as image:
        SHARED['require'](image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                          f'Expected true transparency for {stem}')
        cells = []
        for row in range(rows):
            for column in range(columns):
                left, top = image.width * column // columns, image.height * row // rows
                tile = image.crop((left, top, image.width * (column + 1) // columns,
                                   image.height * (row + 1) // rows))
                alpha = tile.getchannel('A')
                bounds = alpha.point(lambda opacity: 255 if opacity >= 72 else 0).getbbox()
                SHARED['require'](bounds and min(*bounds[:2], tile.width - bounds[2], tile.height - bounds[3]) >= 1,
                                  f'Incomplete silhouette in {stem} at row {row}, column {column}')
                cel = tile.crop(bounds)
                cel.putalpha(alpha.crop(bounds).point(lambda opacity: opacity if opacity >= 18 else 0))
                cells.append((cel, [left + bounds[0], top + bounds[1], left + bounds[2], top + bounds[3]]))
        shape = list(image.size)
    IO['json_write'](source.with_suffix('.png.generation.json'), {
        **IO['record'](source), 'provider': 'built-in image_gen', 'reportedModel': None,
        'reportedQuality': None, 'toolOutput': provider_file, 'transparentBackgroundRequested': True,
        'size': shape, 'prompt': IO['record'](prompt),
        'references': [IO['record'](path) for path in references],
    }, check)
    return cells


def idle(cels, _direction, phase, _extra_tilt):
    index = phase % 3
    atlas = 'idle-clean' if 'idle-clean' in cels else 'idle'
    cel, bounds = cels[atlas][index]
    return cel, {'atlas': atlas, 'cell': index, 'cropLTRB': bounds}


def walk(cels, direction, phase, _extra_tilt):
    # The four painted columns match native east, north, west, south order.
    index = phase % 3 * 4 + direction
    cel, bounds = cels['walk'][index]
    return cel, {'atlas': 'walk', 'cell': index, 'cropLTRB': bounds}


def compile_art(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    appearances, render = [], []
    for entity, role, cloth in DESIGNS:
        cels = {action: read_sheet(entity, action, check) for action in ('idle', 'walk')}
        if entity == 30113:
            cels['idle-clean'] = read_sheet(entity, 'idle-clean', check)
        banks, positions = {}, {}
        for action, select in (('stand', idle), ('walk', walk)):
            donor = f'object/cloth/cloth{DONOR_CLOTH}_{action}.img'
            original, _ = READER.unpack_resource(package, stock[donor])
            banks[action], positions[action] = SHARED['make_bank'](
                HERE / str(role), f'cloth{cloth}_{action}.img', (action, DONOR_CLOTH), original,
                cels, check, select, True,
            )
        maps = {str(mid): count for mid, npc, image, count, _ in audit['placements']
                if (npc, image) == (entity, DONOR_ROLE)}
        appearances.append({'npcId': entity, 'sourceImageId': DONOR_ROLE, 'privateImageId': role,
                            'privateCloth': cloth, 'maps': maps, 'frames': banks})
        render.append({'npcId': entity, 'privateImageId': role, 'sourceImageId': DONOR_ROLE,
                       'maps': maps, 'positions': positions})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': appearances}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'render': render}, check)
    banks, _, _, maps, rows = ADVENTURE['load'](manifest)
    print(f'{len(banks)} images, {sum(row["nonemptyPositions"] for row in rows)} visible slots, '
          f'{len(maps)} maps, {sum(sum(item["maps"].values()) for item in appearances)} placements')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    compile_art(parser.parse_args().check)
