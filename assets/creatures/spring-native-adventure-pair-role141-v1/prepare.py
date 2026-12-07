"""Encode the original hare and urchin using fixed Role141 geometry."""
import argparse
import json
from pathlib import Path
import re
import runpy

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TRIO = HERE.parent / 'spring-native-adventure-trio-role138-v1'
CRAB = HERE.parent / 'spring-native-crab-fish-role144-v1'
LOTUS = runpy.run_path(str(HERE.parent / 'spring-native-lotus-lantern-role126-v1/prepare.py'))
SHARED = LOTUS['SHARED']
ADVENTURE, FIT, IO, READER, STOCK, TOOLS, NATIVE = (
    SHARED[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'NATIVE')
)
DONOR_ROLE = 141
DONOR_CLOTH = 18807
APPEARANCES = ((30101, 178, 37801), (30102, 179, 37901))


def style_refs(entity):
    if entity == 30101:
        return {key: TRIO / '30111' / f'{key}.png' for key in ('idle', 'half1', 'half2')}
    return {'idle': CRAB / '30098-idle.png', 'half1': CRAB / '30098-motion.png',
            'half2': CRAB / '30098-motion.png'}


def read_sheet(entity, name, ref, check):
    hare = (entity, name) == (30101, 'half2')
    if not hare and name != 'exchange':
        return LOTUS['sheet'](entity, name, check, folder=HERE, reference=ref)
    stem = f'{entity}-{name}'
    source = HERE / f'{stem}.png'
    cels = []
    columns, rows = (4, 3) if hare else (2, 2)
    with Image.open(source) as image:
        SHARED['require'](image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                          f'Expected a true-alpha atlas for {stem}')
        if hare:
            SHARED['require'](image.size == (1448, 1086), 'Unexpected approved hare atlas')
        dimensions = list(image.size)
        cuts = [[image.height * row // rows for row in range(rows + 1)] for _ in range(columns)]
        if hare:
            cuts[3][2] = 722
        for row in range(rows):
            for column in range(columns):
                left, right = image.width * column // columns, image.width * (column + 1) // columns
                top, bottom = cuts[column][row:row + 2]
                tile = image.crop((left, top, right, bottom))
                alpha = tile.getchannel('A')
                bounds = alpha.point(lambda value: 255 if value >= 72 else 0).getbbox()
                SHARED['require'](bounds and min(*bounds[:2], tile.width - bounds[2], tile.height - bounds[3]) >= 1,
                                  f'Cropped {stem} in row {row}, column {column}')
                cel = tile.crop(bounds)
                cel.putalpha(alpha.crop(bounds).point(lambda value: value if value >= 18 else 0))
                cels.append((cel, [left + bounds[0], top + bounds[1], left + bounds[2], top + bounds[3]]))
    provider = (HERE / f'{stem}-tool-output.txt').read_text(encoding='ascii').strip()
    SHARED['require'](re.fullmatch(r'exec-[0-9a-f-]{36}\.png', provider), f'Missing original atlas output for {stem}')
    identity = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    references = [identity, ref] if hare else [identity, HERE / '30102-half1.png', HERE / '30102-half2.png']
    IO['json_write'](source.with_suffix('.png.generation.json'), {**IO['record'](source),
        'provider': 'built-in image_gen', 'reportedModel': None, 'reportedQuality': None,
        'toolOutput': provider, 'transparentBackgroundRequested': True, 'size': dimensions,
        'prompt': IO['record'](HERE / f'{stem}-prompt.txt'),
        'references': [IO['record'](item) for item in references],
    }, check)
    return cels


def pose(cels, atlas, index):
    image, bounds = cels[atlas][index]
    return image, {'atlas': atlas, 'cell': index, 'cropLTRB': bounds}


def idle(cels, _direction, phase, _tilt):
    return pose(cels, 'idle', phase)


def walk(cels, direction, phase, _tilt):
    if direction == 3 and phase == 0:
        return pose(cels, 'idle', 0)
    if 'exchange' in cels and direction in (1, 3) and phase in (4, 5):
        return pose(cels, 'exchange', (phase - 4) * 2 + direction // 2)
    return pose(cels, 'half1' if phase < 3 else 'half2', (phase % 3) * 4 + direction)


def donor_banks(stock, package):
    banks, images = {}, {}
    for action in ('stand', 'walk'):
        key = f'object/cloth/cloth{DONOR_CLOTH}_{action}.img'
        banks[action], _ = READER.unpack_resource(package, stock[key])
        shape, _ = NATIVE['inspect_native'](banks[action], metadata_only=True)
        SHARED['require'](shape['declaredCanvas'] == [120, 120], f'Unexpected Role141 native canvas: {key}')
        images[action] = [NATIVE['decode_native_frame'](banks[action], slot) for slot in shape['frames']]
    south = [i for i in range(6) if images['stand'][i].tobytes() == images['walk'][18 + i].tobytes()]
    mirrors = [i for i in range(6) if ImageOps.mirror(images['walk'][i]).tobytes() == images['walk'][12 + i].tobytes()]
    SHARED['require'](len(south) == len(mirrors) == 6, 'Fixed Role141 cross-bank pose relations changed')
    return banks, {'standMatchesSouthBankSlots': south, 'eastMirrorsWestSlots': mirrors}


def compile_art(check):
    catalog = json.loads(ADVENTURE['CATALOG'].read_bytes())
    stock_package, _, entries = FIT['package'](STOCK)
    original, relationships = donor_banks(TOOLS['entries_by_path'](entries), stock_package)
    plan, evidence = [], []
    for entity, role, cloth in APPEARANCES:
        refs = style_refs(entity)
        cels = {name: read_sheet(entity, name, refs[name], check)
                for name in ('idle', 'half1', 'half2')}
        if entity == 30102:
            cels['exchange'] = read_sheet(entity, 'exchange', None, check)
        frames, render = {}, {}
        for action, select in (('stand', idle), ('walk', walk)):
            frames[action], render[action] = SHARED['make_bank'](
                HERE / str(role), f'cloth{cloth}_{action}.img', (action, DONOR_CLOTH), original[action],
                cels, check, cel_for_slot=select, keep_proportions=True,
            )
        SHARED['require'](frames['stand']['frames'][0]['sha256'] == frames['walk']['frames'][18]['sha256'],
                          f'Stand and south walk do not share the neutral pose of {entity}')
        maps = {str(mid): locations for mid, npc, image, locations, _ in catalog['placements']
                if (npc, image) == (entity, DONOR_ROLE)}
        plan.append({'npcId': entity, 'sourceImageId': DONOR_ROLE, 'privateImageId': role,
                     'privateCloth': cloth, 'maps': maps, 'frames': frames})
        evidence.append({'npcId': entity, 'maps': maps, 'positions': render})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': plan}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'originalRelationships': relationships,
                                                   'render': evidence}, check)
    _, _, _, maps, rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} banks, {sum(row["nonemptyPositions"] for row in rows)} occupied positions, '
          f'{len(maps)} battlefields, {sum(sum(row["maps"].values()) for row in plan)} appearances')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    compile_art(parser.parse_args().check)
