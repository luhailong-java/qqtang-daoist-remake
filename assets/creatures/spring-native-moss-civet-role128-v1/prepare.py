"""Fit the approved Moss Jade and Sand-tail cels to their exact native donor banks."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = runpy.run_path(str(HERE.parent / 'spring-native-silk-doll-role28-v1/prepare.py'))
ADVENTURE = runpy.run_path(str(ROOT / 'scripts/native-adventure-appearance.py'))
FIT, IO, NATIVE, READER, STOCK = (TOOLS[key] for key in ('FIT', 'IO', 'NATIVE', 'READER', 'ORIGINAL'))
require = TOOLS['require']
LAYOUT = [(30082, 128, 150, 18703, 35001), (30083, 128, 151, 18703, 35101),
          (30083, 133, 152, 18708, 35201), (30083, 134, 153, 18709, 35301)]
ART_RUNS = {
    (30082, 'move'): 'exec-40d6ab5e-cf06-4717-87df-ba72240e357a.png',
    (30083, 'move'): 'exec-db2172c7-e16c-432b-8bf1-caa30324f690.png',
    (30082, 'repair'): 'exec-3ef53054-285d-4449-8876-338e2ed77c80.png',
    (30083, 'repair'): 'exec-8d61fded-7d57-4996-b2e7-2ac898589220.png',
}


def source_art(entity, name, check):
    atlas = HERE / f'{entity}-{name}.png'
    primary = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    reference = (HERE / f'{entity}-move.png') if name == 'repair' else (
        HERE.parent / 'spring-native-jade-seal-role30-v1/movement-master.png')
    prompt = HERE / f'{entity}-{name}-prompt.txt'
    with Image.open(atlas) as image:
        require(image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                f'Image provider did not deliver a true alpha atlas: {atlas.name}')
        cols, rows = (3, 2) if name == 'repair' else (4, 3)
        cuts = [image.height * i // rows for i in range(rows + 1)]
        if entity == 30082 and name == 'move':
            cuts = [0, 344, 710, 1086]
        cells = []
        for row in range(rows):
            for col in range(cols):
                left, top = image.width * col // cols, cuts[row]
                tile = image.crop((left, top, image.width * (col + 1) // cols, cuts[row + 1]))
                alpha = tile.getchannel('A')
                box = alpha.point(lambda value: 255 if value >= 72 else 0).getbbox()
                require(box and min(*box[:2], tile.width-box[2], tile.height-box[3]) >= 2,
                        f'Incomplete painted cel at {atlas.name}/{row}/{col}')
                cropped = tile.crop(box)
                cropped.putalpha(alpha.crop(box).point(lambda value: value if value >= 18 else 0))
                cells.append((cropped, [left + box[0], top + box[1], left + box[2], top + box[3]]))
        resolution = list(image.size)
    receipt = {**IO['record'](atlas), 'provider': 'built-in image_gen', 'reportedModel': None,
               'reportedQuality': None, 'transparentBackgroundRequested': True, 'dimensions': resolution,
               'toolOutput': ART_RUNS[entity, name], 'prompt': IO['record'](prompt),
               'references': [IO['record'](primary), IO['record'](reference)]}
    IO['json_write'](atlas.with_suffix('.png.generation.json'), receipt, check)
    return cells


def drawing(cels, direction, phase, extra_tilt):
    if direction == 3:
        tag = 'move'
        row = (0, 1, 2)[phase % 3]
        i = 4 * row + direction
    elif phase % 3 == 1:
        tag, i = 'move', 4 + direction
    else:
        tag, i = 'repair', direction + (3 if phase % 3 == 2 else 0)
    im, bounds = cels[tag][i]
    angle = 0
    if extra_tilt:
        # These donor slots contain a distinct stance-to-stride pose in each half-cycle.
        angle = 2 if direction in (0, 3) else -2
        im = im.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        im = im.crop(im.getchannel('A').getbbox())
    return im, {'source': tag, 'cell': i, 'cropLTRB': bounds, 'extraTiltDegrees': angle}


def make_bank(path, resource, key, source, art, check, cel_for_slot=drawing, keep_proportions=False):
    info, _ = NATIVE['inspect_native'](source, metadata_only=True)
    slots = info['frames']
    width, height = info['declaredCanvas']
    directions = info['directions']
    action, donor = key
    expected_slots = len(slots) if action == 'die' and directions == 1 else directions * 6
    require(0 < width <= 256 and 0 < height <= 256 and 1 <= expected_slots <= 24 and len(slots) == expected_slots and
            all(not slot['empty'] and slot['pixelMode'] == 3 for slot in slots),
            f'Unexpected native source shape: {resource}')
    output, evidence, originals = {}, [], {}
    contact = Image.new('RGBA', (6 * width, ((len(slots)+5)//6) * height), '#263f35')
    labels = ImageDraw.Draw(contact)
    for i, slot in enumerate(slots):
        old = NATIVE['decode_native_frame'](source, slot)
        identity = (tuple(slot['frameOffset']), old.size, IO['digest'](old.tobytes()))
        alias = originals.setdefault(identity, i)
        if i != alias:
            output[i] = output[alias]
            evidence.append({'index': i, 'samePoseAs': alias})
            continue
        direction = i // 6 if directions == 4 else 3
        phase = i if action == 'die' else i % 6
        extra_tilt = cel_for_slot is drawing and action == 'walk' and donor == 18708 and phase in (2, 5)
        if action == 'stand' and donor in (18708, 18709):
            phase = 0
        if cel_for_slot is drawing and action == 'walk' and donor == 18708:
            phase = (0, 1, 1, 0, 2, 2)[phase]
        im, cell = cel_for_slot(art, direction, phase, extra_tilt)
        if keep_proportions:
            left, top, right, bottom = IO['alpha'](old, 8)['bounds']
            positioned = ImageOps.contain(im.convert('RGBa'),(right-left,bottom-top),Image.Resampling.LANCZOS).convert('RGBA')
            output[i] = Image.new('RGBA', old.size)
            output[i].paste(positioned,(left+(right-left-positioned.width)//2,bottom-positioned.height))
        else:
            output[i] = TOOLS['place_art'](im, old)
        evidence.append({'index': i, **cell})
    packed, _, readback = NATIVE['replace_frames'](source, output)
    frames, seen = [], {}
    for slot, actual in readback:
        i = slot['index']
        old = NATIVE['decode_native_frame'](source, slot)
        old_bounds = IO['alpha'](old, 8)['bounds']
        new_bounds = IO['alpha'](actual, 32)['bounds']
        if keep_proportions:
            left, top, right, bottom = old_bounds
            nl, nt, nr, nb = new_bounds
            require(left <= nl < nr <= right and top <= nt < nb <= bottom and bottom-nb <= 2,
                    'Proportional sprite moved outside the native drawing area or step baseline')
        else:
            require(max(abs(a - b) for a, b in zip(old_bounds, new_bounds, strict=True)) <= 2,
                    'Painted silhouette leaves the fixed native support')
        evidence[i].update(sourceBounds=old_bounds, paintedBounds=new_bounds)
        dx, dy = slot['frameOffset']
        alias = seen.setdefault((dx, dy, actual.size, IO['digest'](actual.tobytes())), i)
        expected_alias = evidence[i].get('samePoseAs', i)
        require(alias == expected_alias, f'Native duplicate slot in {resource}/{i}: {alias}, expected {expected_alias}')
        frame_path = path / action / f'{i:02}.png'
        frames.append({'index': i, **IO['png_write'](frame_path, actual, check)})
        x, y = i % 6 * width, i // 6 * height
        contact.alpha_composite(actual, (x + dx, y + dy))
        labels.text((x + 2, y + 4), f'{action} {i:02}', fill='#ffefd5')
    img = IO['write'](path / resource, packed, check)
    grid = IO['png_write'](path / f'{action}-contact.png', contact, check)
    return {**img, 'frames': frames}, {'donorSha256': IO['digest'](source), 'grid': grid, 'art': evidence}


def prepare(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, source = FIT['package'](STOCK)
    indexed = TOOLS['entries_by_path'](source)
    art = {entity: {name: source_art(entity, name, check) for name in ('move', 'repair')} for entity in (30082, 30083)}
    appearances, proof = [], []
    for entity, donor, private, clothing, target in LAYOUT:
        target_dir = HERE / str(private)
        frame_records, positions = {}, {}
        for action in ('stand', 'walk'):
            donor_path = f'object/cloth/cloth{clothing}_{action}.img'
            original = READER.unpack_resource(package, indexed[donor_path])[0]
            frame_records[action], positions[action] = make_bank(target_dir, f'cloth{target}_{action}.img',
                                                                 (action, clothing), original, art[entity], check)
        maps = {str(mid): num for mid, npc, role, num, _ in audit['placements'] if (npc, role) == (entity, donor)}
        appearances.append({'npcId': entity, 'sourceImageId': donor, 'privateImageId': private,
                            'privateCloth': target, 'maps': maps, 'frames': frame_records})
        proof.append({'npcId': entity, 'oldRole': donor, 'newRole': private, 'maps': maps, 'paintedCells': positions})
    manifest = HERE / 'manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': appearances}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'verification': proof}, check)
    native = ADVENTURE['load'](manifest)
    print(f'{len(native[0])} action images, {len(native[3])} battlefields, '
          f'{sum(sum(item["maps"].values()) for item in appearances)} NPC placements')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    prepare(parser.parse_args().check)
