"""Compile the original Paper Talisman and Bamboo Puppet on the Role127 donor."""

import argparse
from functools import partial
import json
from pathlib import Path
import re
import runpy

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOTUS = HERE.parent / 'spring-native-lotus-lantern-role126-v1'
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-moss-civet-role128-v1/prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS = (
    SHARED[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS')
)
DONOR_ROLE = 127
DONOR_CLOTH = 18702
DESIGNS = ((30080, 157, 35701), (30081, 158, 35801))
# Native order is east, north, west, south. The atlas stages west, north, east, south.
NATIVE_COLUMNS = (2, 1, 0, 3)


def read_sheet(entity, name, check):
    stem = f'{entity}-{name}'
    source = HERE / f'{stem}.png'
    prompt = HERE / f'{stem}-prompt.txt'
    provider_file = (HERE / f'{stem}-tool-output.txt').read_text(encoding='ascii').strip()
    SHARED['require'](re.fullmatch(r'exec-[a-f0-9-]{36}\.png', provider_file), f'Missing provider receipt for {stem}')
    identity = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    references = [identity, LOTUS / f'30078-{name}.png']
    if name == 'exchange':
        references = [identity, HERE / f'{entity}-half2.png', HERE / f'{entity}-half1.png']
    with Image.open(source) as image:
        SHARED['require'](image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                          f'Expected a true-alpha atlas for {stem}')
        columns, rows = {'idle': (3, 2), 'exchange': (2, 2)}.get(name, (4, 3))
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
        'references': [IO['record'](reference) for reference in references],
    }, check)
    return cells


def idle(cels, _direction, phase, _extra_tilt):
    cel, bounds = cels['idle'][phase]
    return cel, {'atlas': 'idle', 'cell': phase, 'cropLTRB': bounds}


def walk(entity, cels, direction, phase, _extra_tilt):
    name = 'half1' if phase < 3 else 'half2'
    index = phase % 3 * 4 + NATIVE_COLUMNS[direction]
    if entity == 30081 and phase in (4, 5) and direction in (1, 3):
        name = 'exchange'
        index = (phase - 4) * 2 + (direction == 3)
    cel, bounds = cels[name][index]
    # The paper body is symmetric. Its rear and front atlases repeated the lead foot.
    mirrored = entity == 30080 and name == 'half2' and direction in (1, 3)
    if mirrored:
        cel = ImageOps.mirror(cel)
    return cel, {'atlas': name, 'cell': index, 'cropLTRB': bounds, 'mirrored': mirrored}


def compile_art(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    appearances, render = [], []
    for entity, role, cloth in DESIGNS:
        cels = {name: read_sheet(entity, name, check) for name in ('half1', 'half2', 'idle')}
        if entity == 30081:
            cels['exchange'] = read_sheet(entity, 'exchange', check)
        banks, positions = {}, {}
        for action, select in (('stand', idle), ('walk', partial(walk, entity))):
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
