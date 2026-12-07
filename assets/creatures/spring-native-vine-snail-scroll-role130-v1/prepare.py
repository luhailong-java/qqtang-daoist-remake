"""Compile the vine shell and scroll spirits with their native stand and walk geometry."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
LOTUS = HERE.parent/'spring-native-lotus-lantern-role126-v1'
MUSHROOM = HERE.parent/'spring-native-gourd-mushroom-role129-v1'
ADAPTER = runpy.run_path(str(LOTUS/'prepare.py'))
ADVENTURE, NATIVE, FIT, IO, READER, STOCK, TOOLS, require = (
    ADAPTER['SHARED'][key] for key in ('ADVENTURE', 'NATIVE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'require')
)
DONOR = 130
CLOTH = 18705
DESIGNS = ((30086, 166, 36601, MUSHROOM, 30085, 'motion'), (30087, 167, 36701, LOTUS, 30079, 'half1'))
STOCK_SHA = {'stand': '54c422a2d7514f262396203a4164c77d1a37fca9c31d8937fa480fc45e0b7862',
             'walk': '9bbe2746352522200a8ff4fc4365d84ae5218c9213f5722bf450519885e3f607'}
UNIQUE_POSE = (0, 1, 2, 0, 3, 4)
SLOT_ALIASES = {'stand': [(0, 3)], 'walk': [(0, 3), (6, 9), (12, 15), (18, 21)]}
EAST_TO_WEST = [(index, index+12) for index in range(6)]
EXTRA_MIRRORS = [(0, 15), (3, 12)]


def compare_relations(action, frames):
    keys = [(image.size, image.tobytes()) for image in frames]
    aliases = [(index, other) for index, key in enumerate(keys) for other in range(index+1, len(keys)) if key == keys[other]]
    require(aliases == SLOT_ALIASES[action], f'{action}: original repeat slots changed')
    mirrors = []
    for index, image in enumerate(frames):
        mirrored = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()
        mirrors.extend((index, other) for other in range(index+1, len(keys)) if (image.size, mirrored) == keys[other])
    require(mirrors == (sorted(EAST_TO_WEST + EXTRA_MIRRORS) if action == 'walk' else []),
            f'{action}: original east-west mirror relations changed')


def load_cels(npc, ref_dir, ref_id, locomotion, check):
    sheets = {}
    for name, grid, ref in (('motion', (5, 3), locomotion), ('idle', (3, 2), 'idle')):
        sheets[name] = ADAPTER['sheet'](npc, name, check, folder=HERE, grid=grid, reference=ref_dir/f'{ref_id}-{ref}.png')
    if npc == 30086:
        sheets['front-idle'] = ADAPTER['sheet'](npc, 'front-idle', check, folder=HERE, grid=(3, 2),
                                              reference=HERE/'30086-motion.png')
    elif npc == 30087:
        sheets['east-repair'] = ADAPTER['sheet'](npc, 'east-repair', check, folder=HERE, grid=(2, 1),
                                               reference=HERE/'30087-motion.png')
    return sheets


def place_art(art, original):
    box = IO['alpha'](original, 8)['bounds']
    left, top, right, bottom = box
    sprite = ImageOps.contain(art.convert('RGBa'), (right-left, bottom-top), Image.Resampling.LANCZOS).convert('RGBA')
    placed = Image.new('RGBA', original.size)
    placed.paste(sprite, (left+(right-left-sprite.width)//2, bottom-sprite.height))
    return placed


def compile_bank(folder, name, action, donor, sheets, check):
    info, _ = NATIVE['inspect_native'](donor, metadata_only=True)
    slots = info['frames']
    require(IO['digest'](donor) == STOCK_SHA[action] and info['declaredCanvas'] == [100, 100]
            and info['directions'] == (1 if action == 'stand' else 4) and len(slots) == info['directions']*6
            and all(not slot['empty'] and slot['pixelMode'] == 3 for slot in slots),
            f'Fixed role130 native geometry changed for {action}')
    original = [NATIVE['decode_native_frame'](donor, slot) for slot in slots]
    compare_relations(action, original)
    poses, provenance = {}, {}
    aliases = {target: source for source, target in SLOT_ALIASES[action]}
    mirrored = {target: source for source, target in EAST_TO_WEST} if action == 'walk' else {}
    for i, image in enumerate(original):
        if i in aliases:
            poses[i] = poses[aliases[i]]
            provenance[i] = {'samePoseAs': aliases[i]}
        elif i in mirrored:
            poses[i] = poses[mirrored[i]].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            provenance[i] = {'mirroredFrom': mirrored[i]}
        else:
            if action == 'stand':
                sheet, cell = ('front-idle' if 'front-idle' in sheets else 'idle'), i
            elif i in (4, 5) and 'east-repair' in sheets:
                sheet, cell = 'east-repair', i-4
            else:
                direction, phase = divmod(i, 6)
                row = 2 if direction == 3 else direction
                sheet, cell = 'motion', 5*row + UNIQUE_POSE[phase]
            cel, crop = sheets[sheet][cell]
            poses[i] = place_art(cel, image)
            provenance[i] = {'atlas': sheet, 'cell': cell, 'cropLTRB': crop}
    packed, _, frames = NATIVE['replace_frames'](donor, poses)
    compare_relations(action, [image for _, image in frames])
    contact = Image.new('RGBA', (600, info['directions']*100), '#263f35')
    labels = ImageDraw.Draw(contact)
    reports, files = [], []
    cursor = 0
    for slot, image in frames:
        i = slot['index']
        start = slot['pixelDataOffset']
        require(donor[cursor:start] == packed[cursor:start] and original[i].size == image.size,
                f'Encoded geometry changed for {action}/{i}')
        cursor = start + slot['pixelByteLength']
        left, top, right, bottom = before = IO['alpha'](original[i], 8)['bounds']
        nl, nt, nr, nb = after = IO['alpha'](image, 32)['bounds']
        require(left <= nl < nr <= right and top <= nt < nb <= bottom and bottom-nb <= 2,
                f'Proportional sprite leaves its native window or its foot baseline for {action}/{i}')
        files.append({'index': i, **IO['png_write'](folder/action/f'{i:02}.png', image, check)})
        x, y = i%6*100, i//6*100
        dx, dy = slot['frameOffset']
        contact.alpha_composite(image, (x+dx, y+dy))
        labels.text((x+2, y+4), f'{action} {i:02}', fill='#ffefd5')
        reports.append({'index': i, 'offset': slot['frameOffset'], 'sourceBounds': before,
                        'paintedBounds': after, 'footerDifference': bottom-nb, **provenance[i]})
    require(cursor == len(donor) == len(packed), f'Exact original container length changed for {action}')
    image = IO['write'](folder/name, packed, check)
    grid = IO['png_write'](folder/f'{action}-contact.png', contact, check)
    return {**image, 'frames': files}, {'donorSha256': STOCK_SHA[action], 'grid': grid, 'art': reports}


def build(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    placements = [row for row in audit['placements'] if row[1] in (30086, 30087) or row[2] == DONOR]
    require(all(row[1] in (30086, 30087) and row[2] == DONOR for row in placements)
            and len(placements) == 10 and sum(row[3] for row in placements) == 16
            and [row[:3] for row in placements if row[4]] == [[1630, 30087, 130]],
            'The fixed role130 placements or single boss record differ')
    plans, render = [], []
    for npc, private, cloth, ref_dir, ref_id, locomotion in DESIGNS:
        sheets = load_cels(npc, ref_dir, ref_id, locomotion, check)
        banks, frames = {}, {}
        for action in ('stand', 'walk'):
            path = f'object/cloth/cloth{CLOTH}_{action}.img'
            original, _ = READER.unpack_resource(package, stock[path])
            banks[action], frames[action] = compile_bank(HERE/str(private), f'cloth{cloth}_{action}.img',
                                                        action, original, sheets, check)
        maps = {str(mid): count for mid, entity, _, count, _ in placements if entity == npc}
        plans.append({'npcId': npc, 'sourceImageId': DONOR, 'privateImageId': private,
                      'privateCloth': cloth, 'maps': maps, 'frames': banks})
        render.append({'npcId': npc, 'privateImageId': private, 'maps': maps, 'banks': frames})
    manifest = HERE/'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': plans}, check)
    IO['json_write'](HERE/'render-evidence.json', {'schemaVersion': 1, 'sourcePlacements': placements, 'render': render}, check)
    _, _, _, maps, rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} banks, {sum(row["nonemptyPositions"] for row in rows)} visible positions, {len(maps)} battlefields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
