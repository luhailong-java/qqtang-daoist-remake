"""Normalize four original pickup cues and verify above-actor small-scale reads."""

import argparse
from io import BytesIO
from itertools import combinations
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = HERE.parent / 'spring-bubble-break-v1' / 'prepare.py'
WRITER = runpy.run_path(str(HELPER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
HERO = ROOT / 'assets/characters/classics-independent-battle-v1/lin-chong/s.png'
COURT = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
SIDE = 128
RESAMPLE = Image.Resampling.LANCZOS
ITEMS = (
    ('needle', 'Needle', 'assets/runtime/battle-props-20261112/needle.png'),
    ('capacity', 'Capacity', 'assets/items/battlefield/masters/1-small-capacity.png'),
    ('range', 'Range', 'assets/items/battlefield/masters/2-small-power.png'),
    ('speed', 'Speed', 'assets/items/battlefield/masters/3-speed-boot.png'),
)
POSES = ((55, 0, 0.78), (70, 2, 1.0), (90, 7, 0.55), (100, 10, 0.0))
CUE_WIDTHS = {64: 38, 32: 19}


def fingerprint(path):
    return WRITER['identify'](path, path.read_bytes())


def source_record():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = fingerprint(MASTER)
    references = [fingerprint(ROOT / file) for _, _, file in ITEMS]
    actual = [row['file'] if isinstance(row, dict) else row for row in receipt['references']]
    if receipt['sha256'] != source['sha256'] or actual != [item['file'] for item in references]:
        raise ValueError('Cue sheet or input images differ from the generation receipt')
    if receipt['route'] == 'openai_images_api' and not (
            receipt['used_openai_api_key'] and receipt['model_requested'] == 'gpt-image-2.6-sunburst'
            and receipt['quality_requested'] == 'max' and receipt['background_requested'] == 'transparent'):
        raise ValueError('Unexpected pickup cue generation settings')
    return {**source, 'generationRecord': fingerprint(RECEIPT),
            'prompt': fingerprint(HERE / 'prompt-v1.txt'), 'references': references}


def trim(sheet, index):
    cell_w, cell_h = sheet.width // 2, sheet.height // 2
    left, top = index % 2 * cell_w, index // 2 * cell_h
    region = (left, top, left + cell_w, top + cell_h)
    cell = sheet.crop(region)
    alpha = cell.getchannel('A').point(lambda n: n if n >= 12 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 27:
        raise ValueError(f'Missing cue or insufficient transparent padding in cell {index + 1}')
    cell.putalpha(alpha)
    patch = cell.crop(bounds)
    patch.thumbnail((112, 112), RESAMPLE)
    patch.putalpha(patch.getchannel('A').point(lambda n: n if n >= 8 else 0))
    sprite = Image.new('RGBA', (SIDE, SIDE))
    sprite.paste(patch, ((SIDE - patch.width) // 2, (SIDE - patch.height) // 2))
    if sprite.getchannel('A').getextrema()[0] != 0:
        raise ValueError(f'Cue {index + 1} needs true background transparency')
    return sprite, {'sourceRegionLTRB': region, 'sourceInkBoundsInRegionLTRB': bounds}


def load_context():
    with Image.open(HERO) as hero, Image.open(COURT) as floor:
        field = floor.convert('RGBA').crop((1099, 578, 1279, 758))
        return hero.convert('RGBA'), field


def layer_cue(sprite, hero, terrain, tile, rise=0, opacity=1):
    width, height = round(tile * 1.875), round(tile * 2.28125)
    base = terrain.resize((width, height), RESAMPLE)
    actor_size = round(tile * 110 / 64)
    avatar = hero.resize((actor_size, actor_size), RESAMPLE)
    actor_bounds = avatar.getchannel('A').getbbox()
    avatar_left = (width - actor_size) // 2
    avatar_top = height - actor_bounds[3] - round(tile * 0.10)
    cue_size = CUE_WIDTHS[tile]
    cue = sprite.resize((cue_size, cue_size), RESAMPLE)
    cue_alpha = cue.getchannel('A')
    cue_bounds = cue_alpha.getbbox()
    gap = max(2, tile // 16)
    cue_top = avatar_top + actor_bounds[1] - gap - cue_bounds[3] - rise
    cue_left = (width - cue_size) // 2
    if cue_top + cue_bounds[1] < 2:
        raise ValueError(f'Icon clips in the {tile}px tile preview')
    base.alpha_composite(avatar, (avatar_left, avatar_top))
    result = base.copy()
    cue.putalpha(cue_alpha.point(lambda n: round(n * opacity)))
    result.alpha_composite(cue, (cue_left, cue_top))
    r, g, b = ImageChops.difference(base.convert('RGB'), result.convert('RGB')).split()
    difference = ImageChops.lighter(ImageChops.lighter(r, g), b)
    if difference.crop((0, avatar_top + actor_bounds[1], width, height)).getbbox():
        raise ValueError('The cue obscures the character')
    return result, sum(difference.histogram()[10:])


def review(sprites, hero, terrain):
    board = Image.new('RGBA', (674, 352), '#244539')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for label, y in (('Cue only', 59), ('64 px tile', 165), ('32 px tile', 290)):
        draw.text((9, y), label, font=font, fill='#f8ebd2', anchor='lm')
    counts = {str(tile): [] for tile in CUE_WIDTHS}
    for column, ((_, label, _), sprite) in enumerate(zip(ITEMS, sprites, strict=True)):
        x = 154 + column * 142
        draw.text((x, 12), label, font=font, fill='#f8ebd2', anchor='mt')
        board.alpha_composite(sprite.resize((74, 74), RESAMPLE), (x - 37, 25))
        for tile, y in ((64, 178), (32, 303)):
            art, visible = layer_cue(sprite, hero, terrain, tile)
            counts[str(tile)].append(visible)
            board.alpha_composite(art, (x - art.width // 2, y - art.height // 2))
    if min(counts['32']) < 22:
        raise ValueError('At least one cue disappears above the character at 32 px')
    return board.convert('RGB'), counts


def animation(sprites, hero, terrain, check):
    frames = []
    for _, rise, opacity in POSES:
        board = Image.new('RGBA', (4 * 128, 174), '#244539')
        labels = ImageDraw.Draw(board)
        for index, ((_, label, _), sprite) in enumerate(zip(ITEMS, sprites, strict=True)):
            center = index * 128 + 64
            labels.text((center, 12), label, fill='#f8ebd2', anchor='mt')
            layer, _ = layer_cue(sprite, hero, terrain, 64, rise, opacity)
            board.alpha_composite(layer, (center - layer.width // 2, 25))
        frames.append(board.convert('RGB'))
    stream = BytesIO()
    durations = [row[0] for row in POSES]
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], loop=1,
                   duration=durations, disposal=0, blend=0)
    payload = stream.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 1:
            raise ValueError('Cue animation must play once')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.info['duration'] != duration or decoded.tobytes() != frame.tobytes():
                raise ValueError(f'Pickup preview differs in pose {index + 1}')
    return {**WRITER['write'](HERE / 'pickup-cues-preview.apng', payload, check),
            'previewPoseDurationMs': durations, 'riseAt64PxTile': [row[1] for row in POSES],
            'opacity': [row[2] for row in POSES], 'playCount': 1}


def build(check):
    source = source_record()
    atlas = Image.new('RGBA', (SIDE * len(ITEMS), SIDE))
    sprites, entries, silhouettes = [], [], []
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Expected a true-alpha image master')
        for index, (item, _, _) in enumerate(ITEMS):
            sprite, origin = trim(sheet, index)
            atlas.paste(sprite, (index * SIDE, 0))
            sprites.append(sprite)
            silhouette = sprite.resize((19, 19), RESAMPLE).getchannel('A').point(lambda n: 255 if n >= 48 else 0)
            silhouettes.append((item, silhouette))
            entries.append({**WRITER['png'](HERE / f'{item}.png', sprite, check), **origin,
                            'item': item, 'atlasRectXYWH': [index * SIDE, 0, SIDE, SIDE]})
    differences = {}
    for (a, first), (b, second) in combinations(silhouettes, 2):
        delta = ImageChops.difference(first, second).histogram()[255]
        if delta < 19:
            raise ValueError(f'Cue outlines are indistinguishable near 32px tile scale: {a}, {b}')
        differences[f'{a}/{b}'] = delta
    atlas_path = HERE / 'pickup-cues-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for entry, sprite in zip(entries, sprites, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + w, y + h)).tobytes() != sprite.tobytes():
                raise ValueError('Atlas crop differs from the standalone cue')
    hero, terrain = load_context()
    contact, counts = review(sprites, hero, terrain)
    manifest = {'schemaVersion': 1, 'event': 'pickup', 'discriminator': 'item',
                'placement': 'above the visible actor silhouette', 'centerTopLeftPx': [64, 64],
                'source': source, 'buildDependencies': [fingerprint(HELPER)], 'cues': entries, 'atlas': atlas_record,
                'preview': {'motion': animation(sprites, hero, terrain, check),
                            'contact': WRITER['png'](HERE / 'scale-preview.png', contact, check),
                            'seamInputs': [fingerprint(HERO), fingerprint(COURT)], 'cueWidthPxByTile': CUE_WIDTHS,
                            'visibleContextPixels': counts, 'pairwiseBinarySilhouetteDeltaAt19Px': differences},
                'userVisualAccepted': False, 'runtimeVerified': False}
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'4 unique non-occluding RGBA cues, exact atlas and one-shot APNG. '
          f'32 px tile cue pixels {counts["32"]}; minimum 19 px silhouette difference {min(differences.values())}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
