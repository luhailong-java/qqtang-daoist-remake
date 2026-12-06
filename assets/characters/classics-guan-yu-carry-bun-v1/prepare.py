"""Export and verify the original Guan Yu four-direction bun carry poses."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
WRITER = runpy.run_path(str(HELPER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
REGISTRATION = HERE / 'source-registration.json'
APPROVAL = HERE.parent / 'classics-preview-v1/approval-20261129.json'
STANDING = HERE.parent / 'classics-independent-battle-v1/guan-yu'
BUN = ROOT / 'assets/runtime/battle-props-20261112/bun.png'
COURT = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
DIRECTIONS = ('e', 'n', 'w', 's')
SIZE = 256
GROUND = (128, 224)
RESAMPLE = Image.Resampling.LANCZOS
TIMES = (180, 540, 180)


def fingerprint(path):
    return WRITER['identify'](path, path.read_bytes())


def source_record():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    approval = json.loads(APPROVAL.read_bytes())['approvedArtwork']
    approved_art = fingerprint(ROOT / approval['file'])
    if approved_art['sha256'] != approval['sha256']:
        raise ValueError('The approved original artwork has changed')
    references = [approved_art, *(fingerprint(STANDING / f'{direction}.png') for direction in DIRECTIONS),
                  fingerprint(BUN)]
    actual = [item['file'] if isinstance(item, dict) else item for item in receipt['references']]
    record = fingerprint(MASTER)
    if record['sha256'] != receipt['sha256'] or actual != [item['file'] for item in references]:
        raise ValueError('The source sheet or its image inputs differ from the generation receipt')
    if receipt['route'] == 'openai_images_api' and not (
            receipt['used_openai_api_key'] and receipt['model_requested'] == 'gpt-image-2.6-sunburst'
            and receipt['quality_requested'] == 'max' and receipt['background_requested'] == 'transparent'):
        raise ValueError('Unexpected generation settings')
    return {**record, 'approvalRecord': fingerprint(APPROVAL), 'generationRecord': fingerprint(RECEIPT),
            'prompt': fingerprint(HERE / 'prompt-v1.txt'), 'registration': fingerprint(REGISTRATION),
            'references': references}


def register(sheet, index, measurements, scale):
    direction = DIRECTIONS[index]
    cell_w, cell_h = sheet.width // 2, sheet.height // 2
    left, top = index % 2 * cell_w, index // 2 * cell_h
    region = (left, top, left + cell_w, top + cell_h)
    cell = sheet.crop(region)
    alpha = cell.getchannel('A').point(lambda n: n if n >= 12 else 0)
    ink = alpha.getbbox()
    if not ink or min(ink[0], ink[1], cell.width - ink[2], cell.height - ink[3]) < 12:
        raise ValueError(f'{direction} lacks transparent padding or has no painted figure')
    cell.putalpha(alpha)
    scaled = cell.resize((round(cell.width * scale), round(cell.height * scale)), RESAMPLE)
    offset = tuple(target - round(source * scale)
                   for target, source in zip(GROUND, measurements['sourceGroundPivotXY'], strict=True))
    sprite = Image.new('RGBA', (SIZE, SIZE))
    sprite.paste(scaled, offset)
    result = sprite.getchannel('A')
    if result.histogram()[20:] != scaled.getchannel('A').histogram()[20:]:
        raise ValueError(f'{direction} normalized pose clips meaningful ink')
    box = result.point(lambda n: 255 if n >= 20 else 0).getbbox()
    if not box or min(box[0], box[1], SIZE - box[2], SIZE - box[3]) < 8:
        raise ValueError(f'{direction} lacks transparent output margins')

    def location(point):
        return tuple(round(value * scale) + delta for value, delta in zip(point, offset, strict=True))

    def sample(point):
        x, y = point
        return result.crop((x - 2, y - 2, x + 3, y + 3)).getextrema()[1] >= 40

    boots = [location(point) for point in measurements['visibleBootPointsXY']]
    contact = measurements['visibleHandBunContactXY']
    on_screen_contact = location(contact) if contact is not None else None
    bun = location(measurements['visibleBunPointXY'])
    if not boots or any(not sample(point) or abs(point[1] - GROUND[1]) > 6 for point in boots):
        raise ValueError(f'{direction} observed boot soles moved away from the ground registration')
    if not sample(bun) or on_screen_contact is not None and not sample(on_screen_contact):
        raise ValueError(f'{direction} documented bun/hand point does not land on painted art')
    return sprite, {'sourceCellLTRB': region, 'sourceInkBoundsInCellLTRB': ink, 'outputInkBoundsLTRB': box,
                    'groundFootPivotTopLeftPx': GROUND, 'visibleBootPointsTopLeftPx': boots,
                    'visibleBunPointTopLeftPx': bun, 'visibleHandBunContactTopLeftPx': on_screen_contact,
                    'observation': measurements['observation']}


def animation(direction, standing, held, check):
    frames = (standing, held, standing)
    stream = BytesIO()
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], loop=1,
                   duration=TIMES, disposal=0, blend=0)
    raw = stream.getvalue()
    with Image.open(BytesIO(raw)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 1:
            raise ValueError(f'{direction} preview must show a single pose comparison')
        for index, (frame, duration) in enumerate(zip(frames, TIMES, strict=True)):
            decoded.seek(index)
            if decoded.info['duration'] != duration or decoded.tobytes() != frame.tobytes():
                raise ValueError(f'{direction} APNG differs in step {index + 1}')
    return {**WRITER['write'](HERE / f'{direction}-pose-preview.apng', raw, check),
            'durationMs': TIMES, 'order': ['standing', 'carry', 'standing']}


def preview(pairs):
    board = Image.new('RGBA', (1008, 277), '#22453a')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    labels.text((10, 110), '110 px', font=font, fill='#f7e7c9')
    labels.text((10, 218), '55 px', font=font, fill='#f7e7c9')
    with Image.open(COURT) as floor:
        terrain = floor.convert('RGBA').crop((1099, 578, 1279, 758))
    for index, ((standing, held), direction) in enumerate(zip(pairs, DIRECTIONS, strict=True)):
        x = 74 + 232 * index
        labels.text((x + 111, 13), direction.upper(), font=font, fill='#f7e7c9', anchor='mt')
        labels.text((x + 53, 35), 'Stand', font=font, fill='#f7e7c9', anchor='mt')
        labels.text((x + 166, 35), 'Carry', font=font, fill='#f7e7c9', anchor='mt')
        for size, y in ((110, 58), (55, 191)):
            for slot, sprite in enumerate((standing, held)):
                left = x + 53 + slot * 113 - size // 2
                board.alpha_composite(terrain.resize((size, size), RESAMPLE), (left, y))
                ground_y = y + round(size * GROUND[1] / SIZE)
                labels.line((left, ground_y, left + size - 1, ground_y), fill='#657d5a')
                board.alpha_composite(sprite.resize((size, size), RESAMPLE), (left, y))
    return board.convert('RGB')


def build(check):
    source = source_record()
    measurements = json.loads(REGISTRATION.read_bytes())
    atlas = Image.new('RGBA', (SIZE * 2, SIZE * 2))
    entries, pairs = [], []
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Expected four direction paintings with real alpha')
        for index, direction in enumerate(DIRECTIONS):
            held, details = register(sheet, index, measurements['directions'][direction], measurements['scale'])
            standing_path = STANDING / f'{direction}.png'
            with Image.open(standing_path) as image:
                if image.mode != 'RGBA' or image.size != held.size:
                    raise ValueError(f'{direction} original standing frame has unexpected dimensions or alpha')
                standing = image.copy()
            if held.tobytes() == standing.tobytes():
                raise ValueError(f'{direction} does not show a new carry pose')
            x, y = index % 2 * SIZE, index // 2 * SIZE
            atlas.paste(held, (x, y))
            pairs.append((standing, held))
            entries.append({**WRITER['png'](HERE / f'carry-{direction}.png', held, check), **details,
                            'direction': direction.upper(), 'standing': fingerprint(standing_path),
                            'atlasRectXYWH': (x, y, SIZE, SIZE),
                            'preview': animation(direction, standing, held, check)})
    if len({entry['sha256'] for entry in entries}) != 4:
        raise ValueError('Two directions have identical painted frames')
    atlas_path = HERE / 'carry-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as image:
        for entry, (_, held) in zip(entries, pairs, strict=True):
            x, y, width, height = entry['atlasRectXYWH']
            if image.crop((x, y, x + width, y + height)).tobytes() != held.tobytes():
                raise ValueError('Atlas crop differs from standalone pose')
    manifest = {'schemaVersion': 1, 'identity': 'guan-yu', 'state': 'carrying bun', 'selector': 'player.carrying',
                'anchorTopLeftPx': GROUND, 'anchorBottomLeftNormalized': (0.5, 0.125),
                'source': source, 'buildDependencies': [fingerprint(HELPER), fingerprint(APPROVAL)],
                'frames': entries, 'atlas': atlas_record, 'applicationLayeringVerified': False,
                'preview': {'contact': WRITER['png'](HERE / 'scale-preview.png', preview(pairs), check),
                            'seamInputs': [fingerprint(COURT)], 'spriteDisplaySizesPx': [110, 55]},
                'userVisualAccepted': False, 'runtimeVerified': False}
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('4 unique cardinal RGBA poses, grounded boot pixels, exact 512 × 512 atlas and four APNGs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
