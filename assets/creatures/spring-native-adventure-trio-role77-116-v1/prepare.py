"""Prepare authored cloth17701 actions for the beetle, pine sprite and bat spirit."""

import argparse
import json
from pathlib import Path
import re
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
CREATURES = HERE.parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(CREATURES / 'spring-native-adventure-trio-role79-114-v1/prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS, require = (
    SHARED[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'require')
)
PLACEMENTS = [[1608, 30049, 77, 1, 0], [1611, 30059, 77, 1, 0],
              [1618, 30068, 116, 1, 0], [1619, 30068, 116, 3, 0]]
APPEARANCES = ((30049, 77, 17, 21701), (30059, 77, 38, 23801), (30068, 116, 39, 23901))
# Keep the original draft exports at 39. A deployed ImageID has to match donor 116 in width.
SUPPLEMENTAL_APPEARANCE = (30068, 116, 184, 38401)
SUPPLEMENTAL_ATLAS = '30068-walk'
DONORS = {
    'stand': ('366f2564b82e779c94b2bf5e408c71c1e650bb79a4e61673998148cfcc439ef2', (120, 120, 1, 6)),
    'walk': ('c037dce75b12581c3d6554c7673dd2708ab70c325da395491c6e353517f11f83', (120, 120, 4, 24)),
    'die': ('2febe3935cdb2dce5e1355ad50ca2753e7df3aba3511bf3ed73846e86de2b44c', (120, 192, 1, 9)),
}
GRIDS = {'idle': (3, 2), 'walk': (6, 3), 'ends': (3, 3), 'front-repair': (3, 1), 'walk-repair': (3, 3)}
ACTION_ATLASES = {'stand': 'idle', 'walk': 'walk', 'die': 'ends'}
CRAB = 'spring-native-crab-fish-role144-v1'
CHESTNUT = 'spring-native-adventure-pair-role82-v1'
TRIO = 'spring-native-adventure-trio-role79-114-v1'
MOTH = 'spring-native-moth-and-toad-shared-role75-111-v1/30045'
STYLE = {
    30049: {'idle': f'{CRAB}/30097-idle.png', 'walk': f'{CRAB}/30097-motion.png',
            'ends': f'{TRIO}/30051-ends.png'},
    30059: {'idle': f'{CHESTNUT}/30007-idle.png', 'walk': f'{CHESTNUT}/30007-walk.png',
            'ends': f'{TRIO}/30051-ends.png'},
    30068: {'idle': f'{MOTH}/frontal-master.png', 'walk': f'{MOTH}/native-contact.png',
            'ends': f'{TRIO}/30066-ends.png'},
}
ROW_CUTS = {(30059, 'walk'): [0, 318, 620, 971], (30068, 'ends'): [0, 450, 843, 1247]}
COL_CUTS = {(30059, 'walk'): [0, 298, 567, 831, 1092, 1354, 1620]}
# The supplied frontal and rear drawings contain contact cels out of cycle order.
PINE_WALK_ORDER = (0, 1, 2, 3, 4, 5, 6, 9, 7, 8, 10, 11, 12, 13, 16, 17, 14, 15)
# These fields were the verified project target for the artwork in this batch.
IMAGE_TARGET = {
    'model': 'gpt-image-2.6-sunburst', 'quality': 'max', 'builtin_product': 'ChatGPT Images 2.6',
    'verified_on': '2026-12-06',
    'sources': {'release': 'https://openai.com/index/introducing-images-2-6/',
                'model': 'https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst',
                'quality': 'https://developers.openai.com/api/docs/guides/image-generation#size-and-quality-options'},
}


def record_source(entity, atlas, source, size, rows, columns, check):
    stem = source.stem
    original = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    style = HERE / f'{entity}-walk.png' if atlas in ('front-repair', 'walk-repair') else CREATURES / STYLE[entity][atlas]
    prompt = source.with_name(f'{stem}-prompt.txt')
    references = [{**IO['record'](original), 'purpose': '正式身份立绘'},
                  {**IO['record'](style), 'purpose': '动作画法和材质参考'}]
    if entity == 30068 and atlas in ('walk', 'walk-repair'):
        reference = HERE / ('30068-idle.png' if atlas == 'walk' else '30068-walk.png')
        references = [{**IO['record'](reference), 'purpose': '实际提交给生成工具的角色与动作参考'}]
        if atlas == 'walk':
            prompt = HERE / '30068-walk-built-in-prompt.txt'
    receipt = source.with_name(f'{stem}-tool-output.txt')
    tool_output = receipt.read_text(encoding='ascii').strip()
    require(re.fullmatch(r'exec-[a-f0-9-]{36}\.png', tool_output), f'Missing original image receipt for {stem}')
    timestamp = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)', source.read_bytes())
    require(timestamp is not None, f'Embedded creation time is missing in {stem}')
    IO['json_write'](source.with_suffix('.png.generation.json'), {
        **IO['record'](source), 'generatedAt': timestamp[1].decode('ascii'),
        'width': size[0], 'height': size[1], 'format': 'PNG',
        'tool': 'image_gen', 'route': 'builtin', 'configSnapshot': IMAGE_TARGET,
        'submittedParameters': {'model': None, 'quality': None, 'transparent_background': True},
        'actualModel': None, 'actualQuality': None,
        'unverifiedReason': '宿主管理，回执与嵌入凭据未披露具体发行版本或质量档位。',
        'toolOutput': tool_output,
        'evidence': {'receipt': IO['record'](receipt), 'generatedAt': 'PNG embedded C2PA c2pa.created field'},
        'prompt': IO['record'](prompt),
        'references': references,
        'reviewedRows': rows, 'reviewedColumns': columns,
    }, check)


def load_atlas(entity, atlas, check):
    source = HERE / f'{entity}-{atlas}.png'
    cols, rows = GRIDS[atlas]
    cels = []
    with Image.open(source) as image:
        width, height = image.size
        repaired_alpha = entity == 30068 and atlas == 'walk-repair'
        require(image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] < (200 if repaired_alpha else 1),
                f'Invalid alpha in {source.name}')
        row_cuts = ROW_CUTS.get((entity, atlas), [height * i // rows for i in range(rows + 1)])
        col_cuts = COL_CUTS.get((entity, atlas), [width * i // cols for i in range(cols + 1)])
        require(len(row_cuts) == rows + 1 and row_cuts[0] == 0 and row_cuts[-1] == height
                and len(col_cuts) == cols + 1 and col_cuts[0] == 0 and col_cuts[-1] == width,
                f'Reviewed atlas geometry changed in {source.name}')
        for top, bottom in zip(row_cuts, row_cuts[1:]):
            for left, right in zip(col_cuts, col_cuts[1:]):
                tile = image.crop((left, top, right, bottom))
                alpha = tile.getchannel('A')
                if repaired_alpha:
                    # The supplied pose atlas has a low-alpha field outside the isolated foreground.
                    alpha = alpha.point(lambda value: max(0,min(255,round((value-199)*255/48))))
                box = alpha.point(lambda value: 255 if value >= 72 else 0).getbbox()
                require(box and min(*box[:2], tile.width - box[2], tile.height - box[3]) >= 1,
                        f'{source.name}: overlapping or empty figure at atlas cell {len(cels)}')
                art = tile.crop(box)
                art.putalpha(alpha.crop(box).point(lambda value: value if value >= 18 else 0))
                cels.append((art, [left + box[0], top + box[1], left + box[2], top + box[3]]))
    record_source(entity, atlas, source, (width, height), row_cuts, col_cuts, check)
    return cels


def load_action(entity, action, check):
    atlas = ACTION_ATLASES[action]
    cels = load_atlas(entity, atlas, check)
    order = PINE_WALK_ORDER if entity == 30059 and action == 'walk' else list(range(len(cels)))
    origins = [(atlas, cell) for cell in order]
    arranged = [cels[index] for index in order]
    if entity == 30049 and action == 'walk':
        repair = load_atlas(entity, 'front-repair', check)
        arranged[15:18] = repair
        origins[15:18] = [('front-repair', index) for index in range(3)]
    if entity == 30068 and action == 'walk':
        repair = load_atlas(entity, 'walk-repair', check)
        for row in range(3):
            start = row * 6 + 3
            arranged[start:start+3] = repair[row*3:row*3+3]
            origins[start:start+3] = [('walk-repair', row*3+column) for column in range(3)]
    return {atlas: arranged}, origins


def prepare(check, *, supplemental=False):
    output = HERE
    targets = APPEARANCES
    if supplemental:
        output = HERE / 'supplemental'
        targets = (SUPPLEMENTAL_APPEARANCE,)
        required = [atlas + suffix for atlas in (SUPPLEMENTAL_ATLAS, SUPPLEMENTAL_ATLAS + '-repair')
                    for suffix in ('.png', '-tool-output.txt')]
        required += [SUPPLEMENTAL_ATLAS + '-built-in-prompt.txt', SUPPLEMENTAL_ATLAS + '-repair-prompt.txt']
        missing = [name for name in required if not (HERE / name).is_file()]
        if missing:
            raise SystemExit('Missing supplemental artwork or provenance: ' + ', '.join(missing))
    catalog = json.loads(ADVENTURE['CATALOG'].read_bytes())
    actors = {actor[0] for actor in APPEARANCES}
    placements = [row for row in catalog['placements'] if row[2] in (77, 116) or row[1] in actors]
    require(placements == PLACEMENTS, 'Native adventure placements changed.')
    package, _, rows = FIT['package'](STOCK)
    stocks = TOOLS['entries_by_path'](rows)
    appearances, reviewed = [], []
    for entity, role, private, cloth in targets:
        maps = {str(map_id): count for map_id, npc, _, count, _ in placements if npc == entity}
        config = {'npcId': entity, 'sourceImageId': role, 'privateImageId': private,
                  'privateCloth': cloth, 'maps': maps}
        banks, rendered, missing = {}, {}, []
        for action, (sha256, shape) in DONORS.items():
            atlas = ACTION_ATLASES[action]
            added = f'{entity}-{atlas}' == SUPPLEMENTAL_ATLAS
            if not supplemental and added:
                missing.append(SUPPLEMENTAL_ATLAS + '.png')
                continue
            cels, origins = load_action(entity, action, check or (supplemental and not added))
            donor, _ = READER.unpack_resource(package, stocks[f'object/cloth/cloth17701_{action}.img'])
            banks[action], rendered[action] = SHARED['compile_bank'](
                output / str(private), f'cloth{cloth}_{action}.img', action, donor, cels, check,
                donor_hash=sha256, donor_shape=shape,
            )
            for frame in rendered[action]['frames']:
                if 'cell' in frame:
                    frame['atlas'], frame['cell'] = origins[frame['cell']]
        if not missing:
            appearances.append({**config, 'frames': banks})
        reviewed.append({**config, 'banks': rendered, 'missingAtlas': missing})
    manifest = output / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': appearances}, check)
    target_ids = {record[0] for record in targets}
    source_placements = [row for row in placements if row[1] in target_ids]
    IO['json_write'](output / 'render-evidence.json', {'schemaVersion': 1, 'sourcePlacements': source_placements,
                                                    'appearances': reviewed}, check)
    _, _, _, maps, banks = ADVENTURE['load'](manifest)
    print(f'{len(banks)} banks, {sum(bank["nonemptyPositions"] for bank in banks)} placed positions, {len(maps)} battlefields.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--supplemental', action='store_true',
                        help='build the bat spirit in a separate appearance manifest')
    args = parser.parse_args()
    prepare(args.check, supplemental=args.supplemental)
