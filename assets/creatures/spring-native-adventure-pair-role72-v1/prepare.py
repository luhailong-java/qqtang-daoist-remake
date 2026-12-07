"""Encode the original vine sovereign and reed puppet on the fixed Role72 donor."""
import argparse
import json
from pathlib import Path
import re
import runpy

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CREATURES = HERE.parent
IDENTITIES = ROOT / 'assets/maps/exploration/creatures'
SHARED = runpy.run_path(str(CREATURES / 'spring-native-moss-civet-role128-v1/prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS, NATIVE = (
    SHARED[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'NATIVE')
)
DONOR_ROLE = 72
DONOR_CLOTH = 17201
APPEARANCES = ((30009, 99, 29901, 1), (30056, 60, 26001, 0))
GRIDS = {'idle': (3, 2), 'half1': (4, 3), 'half2': (4, 3), 'die': (3, 2), 'east-exchange': (2, 1)}


def references(entity):
    if entity == 30009:
        gourd = CREATURES / 'spring-native-gourd-mushroom-role129-v1'
        return IDENTITIES / 'boss-extension/30009-master-v1.png', {
            'idle': gourd / '30084-idle.png', 'half1': gourd / '30084-motion.png',
            'half2': gourd / '30084-motion.png',
            'die': CREATURES / 'spring-native-jade-book-chest-role73-v1/retreat-master.png',
        }
    bamboo = CREATURES / 'spring-native-paper-bamboo-role127-v1'
    return IDENTITIES / '30056-master-v1.png', {
        'idle': bamboo / '30081-idle.png', 'half1': bamboo / '30081-half1.png',
        'half2': bamboo / '30081-half2.png',
        'die': CREATURES / 'spring-native-teacup-bronze-bell-role71-v1/bell-effects-master.png',
    }


def sheet(entity, action, refs, check):
    stem = f'{entity}-{action}'
    source = HERE / f'{stem}.png'
    prompt = HERE / f'{stem}-prompt.txt'
    provider_output = (HERE / f'{stem}-tool-output.txt').read_text(encoding='ascii').strip()
    SHARED['require'](re.fullmatch(r'exec-[0-9a-f-]{36}\.png', provider_output),
                      f'Missing image generator filename for {stem}')
    columns, rows = GRIDS[action]
    cels = []
    with Image.open(source) as image:
        SHARED['require'](image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                          f'Expected true alpha for {stem}')
        dimensions = list(image.size)
        for row in range(rows):
            for column in range(columns):
                left, right = image.width * column // columns, image.width * (column + 1) // columns
                top, bottom = image.height * row // rows, image.height * (row + 1) // rows
                tile = image.crop((left, top, right, bottom))
                alpha = tile.getchannel('A')
                bounds = alpha.point(lambda value: 255 if value >= 72 else 0).getbbox()
                SHARED['require'](bounds and min(*bounds[:2], tile.width-bounds[2], tile.height-bounds[3]) >= 1,
                                  f'Incomplete silhouette for {stem}, row {row}, column {column}')
                sprite = tile.crop(bounds)
                sprite.putalpha(alpha.crop(bounds).point(lambda value: value if value >= 18 else 0))
                cels.append((sprite, [left+bounds[0], top+bounds[1], left+bounds[2], top+bounds[3]]))
    IO['json_write'](source.with_suffix('.png.generation.json'), {
        **IO['record'](source), 'provider': 'built-in image_gen', 'reportedModel': None,
        'reportedQuality': None, 'toolOutput': provider_output, 'transparentBackgroundRequested': True,
        'size': dimensions, 'prompt': IO['record'](prompt),
        'references': [IO['record'](ref) for ref in refs],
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
    if 'east-exchange' in cels and direction == 0 and phase in (4, 5):
        return pose(cels, 'east-exchange', phase - 4)
    return pose(cels, 'half1' if phase < 3 else 'half2', (phase % 3) * 4 + direction)


def retreat(cels, _direction, phase, _tilt):
    return pose(cels, 'die', phase)


def donor_banks(stock, package):
    banks, decoded, geometry = {}, {}, {}
    for action, expected in (('stand', 6), ('walk', 24), ('die', 6)):
        key = f'object/cloth/cloth{DONOR_CLOTH}_{action}.img'
        banks[action], _ = READER.unpack_resource(package, stock[key])
        shape, _ = NATIVE['inspect_native'](banks[action], metadata_only=True)
        slots = shape['frames']
        SHARED['require'](shape['declaredCanvas'] == [100, 100] and len(slots) == expected
                          and all(not slot['empty'] and slot['pixelMode'] == 3 for slot in slots),
                          f'Unexpected fixed original geometry for {key}')
        geometry[action] = {'canvas': shape['declaredCanvas'], 'frames': [
            {'index': slot['index'], 'offset': slot['frameOffset'], 'width': slot['width'], 'height': slot['height']}
            for slot in slots
        ]}
        decoded[action] = [NATIVE['decode_native_frame'](banks[action], slot) for slot in slots]
    south = [index for index in range(6) if decoded['stand'][index].tobytes() == decoded['walk'][18 + index].tobytes()]
    sides = [index for index in range(6)
             if ImageOps.mirror(decoded['walk'][index]).tobytes() == decoded['walk'][12 + index].tobytes()]
    SHARED['require'](south == sides == list(range(6)), 'Fixed Role72 cross-bank relations changed')
    return banks, {'standMatchesSouthWalkSlots': south, 'eastMirrorsWestSlots': sides, 'geometry': geometry}


def compile_art(check):
    catalog = json.loads(ADVENTURE['CATALOG'].read_bytes())
    stock_package, _, entries = FIT['package'](STOCK)
    original, donor = donor_banks(TOOLS['entries_by_path'](entries), stock_package)
    plan, render = [], []
    for entity, role, cloth, bosses in APPEARANCES:
        identity, refs = references(entity)
        cels = {action: sheet(entity, action, [identity, ref], check) for action, ref in refs.items()}
        if entity == 30009:
            cels['east-exchange'] = sheet(entity, 'east-exchange',
                                         [identity, HERE / '30009-half1.png', HERE / '30009-half2.png'], check)
        banks, positions = {}, {}
        for action, select in (('stand', idle), ('walk', walk), ('die', retreat)):
            banks[action], positions[action] = SHARED['make_bank'](
                HERE / str(role), f'cloth{cloth}_{action}.img', (action, DONOR_CLOTH), original[action],
                cels, check, cel_for_slot=select, keep_proportions=True,
            )
        SHARED['require'](banks['stand']['frames'][0]['sha256'] == banks['walk']['frames'][18]['sha256'],
                          f'The neutral phase diverged between stand and south walk for {entity}')
        registrations = [(mid, count, flagged_bosses) for mid, npc, image, count, flagged_bosses in catalog['placements']
                         if (npc, image) == (entity, DONOR_ROLE)]
        SHARED['require'](sum(boss_count for _, _, boss_count in registrations) == bosses,
                          f'Fixed boss registration changed for entity {entity}')
        maps = {str(mid): count for mid, count, _ in registrations}
        plan.append({'npcId': entity, 'sourceImageId': DONOR_ROLE, 'privateImageId': role,
                     'privateCloth': cloth, 'maps': maps, 'frames': banks})
        render.append({'npcId': entity, 'maps': maps, 'fixedBossPlacements': bosses, 'positions': positions})
    path = HERE / 'appearance-manifest.json'
    IO['json_write'](path, {'nativeAdventureAppearanceVersion': 1, 'appearances': plan}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'originalRelationships': donor,
                                                   'render': render}, check)
    _, _, _, maps, rows = ADVENTURE['load'](path)
    print(f'{len(rows)} banks, {sum(row["nonemptyPositions"] for row in rows)} occupied positions, '
          f'{len(maps)} battlefields, {sum(sum(row["maps"].values()) for row in plan)} appearances')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    compile_art(parser.parse_args().check)
