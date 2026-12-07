"""Compose three independent original appearances on the fixed Role138 donor."""

import argparse
import json
from pathlib import Path
import re
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOTUS = HERE.parent / 'spring-native-lotus-lantern-role126-v1'
GOURD = HERE.parent / 'spring-native-gourd-mushroom-role129-v1'
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-moss-civet-role128-v1/prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS = (
    SHARED[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS')
)
DONOR_ROLE = 138
DONOR_CLOTH = 18804
DESIGNS = ((30109, 168, 36801, 2), (30110, 169, 36901, 1), (30111, 170, 37001, 1))
IDLE_REFERENCES = {
    30109: GOURD / '30084-idle.png',
    30110: LOTUS / '30078-idle.png',
    30111: GOURD / '30085-idle.png',
}


def read_sheet(entity, revision, action, check):
    folder = HERE / str(entity)
    source = folder / f'{action}.png'
    prompt = folder / f'{action}-prompt.txt'
    source_name = (folder / f'{action}-tool-output.txt').read_text(encoding='ascii').strip()
    SHARED['require'](re.fullmatch(r'exec-[0-9a-f-]{36}\.png', source_name), f'Missing output receipt: {source}')
    identity = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v{revision}.png'
    direction_reference = 30079 if entity == 30110 else 30078
    if action == 'side-repair':
        references = [identity, folder / 'half1.png', folder / 'half2.png']
    else:
        reference = IDLE_REFERENCES[entity] if action == 'idle' else LOTUS / f'{direction_reference}-{action}.png'
        references = [identity, reference]
    columns, rows = {'idle': (3, 2), 'side-repair': (2, 2)}.get(action, (4, 3))
    cels = []
    with Image.open(source) as image:
        SHARED['require'](image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                          f'Expected a true-alpha atlas: {source}')
        dimensions = list(image.size)
        for row in range(rows):
            cuts = [image.width * column // columns for column in range(columns + 1)]
            if entity == 30109 and action == 'half2':
                SHARED['require'](image.size == (1448, 1086), 'Unexpected size for the reviewed fox atlas')
                cuts[3] = (1085, 1086, 1083)[row]
            for column in range(columns):
                left, top = cuts[column], image.height * row // rows
                crop = image.crop((left, top, cuts[column + 1], image.height * (row + 1) // rows))
                alpha = crop.getchannel('A')
                bounds = alpha.point(lambda value: 255 if value >= 72 else 0).getbbox()
                SHARED['require'](bounds and min(*bounds[:2], crop.width - bounds[2], crop.height - bounds[3]) >= 1,
                                  f'Cropped silhouette for {entity} {action}, row {row}, column {column}')
                image_cel = crop.crop(bounds)
                image_cel.putalpha(alpha.crop(bounds).point(lambda value: value if value >= 18 else 0))
                cels.append((image_cel, [left + bounds[0], top + bounds[1], left + bounds[2], top + bounds[3]]))
    IO['json_write'](source.with_suffix('.png.generation.json'), {
        **IO['record'](source), 'provider': 'built-in image_gen', 'reportedModel': None,
        'reportedQuality': None, 'toolOutput': source_name, 'transparentBackgroundRequested': True,
        'size': dimensions, 'prompt': IO['record'](prompt),
        'references': [IO['record'](source) for source in references],
    }, check)
    return cels


def pick_idle(cels, _direction, phase, _tilt):
    art, bounds = cels['idle'][phase]
    return art, {'atlas': 'idle', 'cell': phase, 'cropLTRB': bounds}


def pick_walk(cels, direction, phase, _tilt):
    atlas = 'half1' if phase < 3 else 'half2'
    cell = (phase % 3) * 4 + direction
    if 'side-repair' in cels and direction in (0, 2) and phase in (4, 5):
        atlas = 'side-repair'
        cell = (phase - 4) * 2 + direction // 2
    art, bounds = cels[atlas][cell]
    return art, {'atlas': atlas, 'cell': cell, 'cropLTRB': bounds}


def compile_art(check):
    catalog = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    appearances, render = [], []
    for entity, role, cloth, revision in DESIGNS:
        cels = {action: read_sheet(entity, revision, action, check) for action in ('half1', 'half2', 'idle')}
        if entity == 30109:
            cels['side-repair'] = read_sheet(entity, revision, 'side-repair', check)
        banks, positions = {}, {}
        for action, select in (('stand', pick_idle), ('walk', pick_walk)):
            donor = f'object/cloth/cloth{DONOR_CLOTH}_{action}.img'
            original, _ = READER.unpack_resource(package, stock[donor])
            banks[action], positions[action] = SHARED['make_bank'](
                HERE / str(role), f'cloth{cloth}_{action}.img', (action, DONOR_CLOTH), original,
                cels, check, cel_for_slot=select, keep_proportions=True,
            )
        placements = {str(mid): count for mid, npc, image, count, _ in catalog['placements']
                      if (npc, image) == (entity, DONOR_ROLE)}
        appearances.append({'npcId': entity, 'sourceImageId': DONOR_ROLE, 'privateImageId': role,
                            'privateCloth': cloth, 'maps': placements, 'frames': banks})
        render.append({'npcId': entity, 'sourceImageId': DONOR_ROLE, 'privateImageId': role,
                       'maps': placements, 'positions': positions})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': appearances}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'render': render}, check)
    _, _, _, maps, rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} banks, {sum(row["nonemptyPositions"] for row in rows)} occupied positions, '
          f'{len(maps)} battlefields, {sum(sum(row["maps"].values()) for row in appearances)} appearances')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    compile_art(parser.parse_args().check)
