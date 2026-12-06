"""Export Sun Wukong's cardinal soccer contact frames and offline previews."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
SOURCE = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
REGISTRATION = HERE / 'registration.json'
STANDING = HERE.parent / 'classics-independent-battle-v1/sun-wukong'
APPROVAL = HERE.parent / 'classics-preview-v1/approval-20261129.json'
APPROVED = HERE.parent / 'classics-preview-v1/preview-three-heroes-v1.png'
BUBBLE = ROOT / 'assets/effects/bubbles/bomb-1/00.png'
TERRAIN = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
SIZE = 256
ANCHOR = (128, 224)
DIRECTIONS = ('e', 'n', 'w', 's')
VECTORS = {'e': (1, 0), 'n': (0, -1), 'w': (-1, 0), 's': (0, 1)}
REFERENCES = (APPROVED, *(STANDING / f'{key}.png' for key in DIRECTIONS), BUBBLE)
TIMES = (90, 130, 160)
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def opaque_near(alpha, point, radius=4):
    x, y = point
    if not (radius <= x < alpha.width - radius and radius <= y < alpha.height - radius):
        return False
    return alpha.crop((x - radius, y - radius, x + radius + 1, y + radius + 1)).getextrema()[1] >= 160


def register(sheet, index, entry, scale):
    col, row = index % 2, index // 2
    edge = sheet.width // 2
    region = (col * edge, row * edge, (col + 1) * edge, (row + 1) * edge)
    cell = sheet.crop(region)
    alpha = cell.getchannel('A').point(lambda value: value if value >= 14 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], edge - bounds[2], edge - bounds[3]) < 10:
        raise ValueError('The character silhouette reaches the source-cell boundary')
    observed = {key: entry[key] for key in ('supportBoot', 'kickBoot', 'staffGrip')}
    if not all(opaque_near(alpha, point) for point in observed.values() if point is not None):
        raise ValueError('A visible boot or staff-grip mark misses the painted character')
    cell.putalpha(alpha)
    scaled = cell.resize((round(edge * scale), round(edge * scale)), RESAMPLE)
    offset = tuple(target - round(origin * scale) for target, origin in zip(ANCHOR, entry['ground'], strict=True))
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(scaled, offset)
    out_alpha = frame.getchannel('A')
    visible = out_alpha.point(lambda value: 255 if value >= 24 else 0).getbbox()
    if (out_alpha.getextrema()[0] != 0 or out_alpha.histogram()[14:] != scaled.getchannel('A').histogram()[14:]
            or not visible or visible[3] not in range(220, 233) or not 144 <= visible[3] - visible[1] <= 203):
        raise ValueError(f'Clipped character or inconsistent ground contact: {visible}')
    marks = {
        name: [round(value * scale) + shift for value, shift in zip(point, offset, strict=True)] if point else None
        for name, point in observed.items()
    }
    if any(not opaque_near(out_alpha, point, 3) for point in marks.values() if point is not None):
        raise ValueError('A projected boot or grip missed the exported character')
    if marks['kickBoot'] is not None:
        dx, dy = VECTORS[DIRECTIONS[index]]
        kick_x, kick_y = marks['kickBoot']
        if dx and dx * (kick_x - marks['supportBoot'][0]) < 12:
            raise ValueError('Kicking boot has no visible separation in the facing direction')
        if dy < 0 and marks['supportBoot'][1] - kick_y < 6:
            raise ValueError('North kick must be foreshortened above the support boot')
    return frame, {'sourceRegionLTRB': region, 'sourceBoundsLTRB': bounds, 'sourceObserved': observed,
                   'frameInkBoundsLTRB': visible, 'frameObservedTopLeftPx': marks, 'scale': scale}


def replay(path, standing, pose, check):
    frames = (standing, pose, standing)
    buffer = BytesIO()
    standing.save(buffer, 'PNG', save_all=True, append_images=frames[1:], loop=1,
                  duration=TIMES, disposal=0, blend=0)
    payload = buffer.getvalue()
    with Image.open(BytesIO(payload)) as animation:
        if animation.n_frames != len(frames) or animation.info['loop'] != 1:
            raise ValueError('Expected three poses in a one-shot animation')
        for index, (frame, duration) in enumerate(zip(frames, TIMES, strict=True)):
            animation.seek(index)
            if animation.info['duration'] != duration or animation.tobytes() != frame.tobytes():
                raise ValueError(f'Playback differs: {path.name} #{index + 1}')
    return SHARED['write'](path, payload, check)


def point_at_scale(point, edge):
    return tuple(round(value * edge / SIZE) for value in point)


def context(actor, bubble, terrain, kick, direction, tile, visual_contact):
    width, height = 3 * tile, 3 * tile
    field = terrain.resize((width, height), RESAMPLE).convert('RGBA')
    actor_edge = round(tile * 110 / 64)
    root = (round(tile * 1.5), tile + round(tile * 59 / 64))
    actor_offset = tuple(value - delta for value, delta in zip(root, point_at_scale(ANCHOR, actor_edge), strict=True))
    dx, dy = VECTORS[direction]
    bubble_side = round(tile * 74 / 64)
    bubble_center = (round(tile * (1.5 + dx)), round(tile * (1.5 + dy)))
    if visual_contact and kick is not None:
        toe = tuple(value + delta for value, delta in zip(actor_offset, point_at_scale(kick, actor_edge), strict=True))
        radius = round(bubble_side * .38)
        bubble_center = (toe[0] + dx * radius, toe[1] + dy * radius)
    bubble_offset = tuple(value - bubble_side // 2 for value in bubble_center)
    layers = [(bubble.resize((bubble_side, bubble_side), RESAMPLE), bubble_offset),
              (actor.resize((actor_edge, actor_edge), RESAMPLE), actor_offset)]
    if direction == 's':
        layers.reverse()
    for sprite, offset in layers:
        field.alpha_composite(sprite, offset)
    return field


def contact_sheet(pics, bubble, terrain):
    board = Image.new('RGBA', (828, 478), '#24473d')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for label, y in (('Character-only contact   /   110 px render', 9),
                     ('Visual contact with independently drawn bubble   /   64 px grid', 134),
                     ('Original adjacent tile placement   /   40 px grid', 343)):
        draw.text((12, y), label, font=font, fill='#f5e5bd')
    for index, (direction, actor, kick) in enumerate(pics):
        left = 12 + 204 * index
        board.alpha_composite(actor.resize((110, 110), RESAMPLE), (left + 41, 24))
        draw.text((left + 176, 26), direction.upper(), font=font, fill='#f5e5bd')
        board.alpha_composite(context(actor, bubble, terrain, kick, direction, 64, True), (left, 150))
        board.alpha_composite(context(actor, bubble, terrain, kick, direction, 40, False), (left + 36, 358))
    return board.convert('RGB')


def build(check):
    placement = json.loads(REGISTRATION.read_text(encoding='utf-8'))
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    approval = json.loads(APPROVAL.read_text(encoding='utf-8-sig'))
    source = evidence(SOURCE)
    references = [evidence(path) for path in REFERENCES]
    if receipt['sha256'] != source['sha256'] or receipt['references'] != [ref['file'] for ref in references]:
        raise ValueError('Generator receipt differs from the original master or references')
    if (approval.get('styleAndThreeCharacterAppearancesAccepted') is not True
            or approval.get('approvedArtwork') != references[0]):
        raise ValueError('Character visual reference no longer matches the approved original art')
    records, pics = [], []
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    with Image.open(SOURCE) as sheet, Image.open(BUBBLE) as bubble, Image.open(TERRAIN) as floor:
        if sheet.mode != 'RGBA' or sheet.width != sheet.height or sheet.width % 2:
            raise ValueError('Expected transparent 2-by-2 figure sources')
        if bubble.mode != 'RGBA' or bubble.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Original ball preview lacks usable alpha')
        terrain = floor.crop((floor.width * 2 // 5, floor.height * 3 // 5,
                              floor.width * 3 // 5, floor.height * 4 // 5))
        for index, direction in enumerate(DIRECTIONS):
            frame, measurements = register(sheet, index, placement[direction], placement['scale'])
            standing_path = STANDING / f'{direction}.png'
            with Image.open(standing_path) as standing:
                if standing.mode != 'RGBA' or standing.size != frame.size or standing.tobytes() == frame.tobytes():
                    raise ValueError('Standing pose geometry differs, or was reused as the kick pose')
                preview = replay(HERE / f'{direction}-kick-preview.apng', standing, frame, check)
            x, y = index % 2 * SIZE, index // 2 * SIZE
            atlas.paste(frame, (x, y))
            records.append({**SHARED['png'](HERE / f'kick-{direction}.png', frame, check), **measurements,
                            'direction': direction.upper(), 'atlasRectXYWH': (x, y, SIZE, SIZE),
                            'movementVectorXY': VECTORS[direction], 'standing': evidence(standing_path),
                            'preview': preview})
            pics.append((direction, frame, measurements['frameObservedTopLeftPx']['kickBoot']))
        panel = SHARED['png'](HERE / 'kick-contact-preview.png', contact_sheet(pics, bubble, terrain), check)
    if len({row['sha256'] for row in records}) != len(DIRECTIONS):
        raise ValueError('Two directional kick poses share the same pixels')
    atlas_path = HERE / 'kick-poses-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for entry, (_, frame, _) in zip(records, pics, strict=True):
            x, y, width, height = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + width, y + height)).tobytes() != frame.tobytes():
                raise ValueError('Four-direction atlas re-cut differs from standalone sprite')
    manifest = {'schemaVersion': 1, 'identity': 'sun-wukong', 'gameEvent': 'bubble-kicked',
                'eventMode': 'soccer', 'directionField': ['dx', 'dy'],
                'source': {**source, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
                           'references': references, 'registration': evidence(REGISTRATION)},
                'buildDependencies': [evidence(WRITER), evidence(APPROVAL), evidence(TERRAIN)],
                'anchorTopLeftPx': ANCHOR, 'anchorBottomLeftNormalized': (0.5, 0.125),
                'frames': records, 'atlas': atlas_record, 'contactPreview': panel,
                'previewTimesMs': TIMES, 'observedPoints': 'Visible boot and staff-grip pixels for offline composition',
                'userVisualAccepted': False, 'runtimeVerified': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('4 distinct 256 px RGBA kick poses, grounded 128/224 anchor, exact atlas/APNGs and separate 64/40 px ball context')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
