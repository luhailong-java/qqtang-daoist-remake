"""Export Lin Chong's four push contact poses and inspect the original crate alongside them."""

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
STANDING = HERE.parent / 'classics-independent-battle-v1/lin-chong'
APPROVED = HERE.parent / 'classics-preview-v1/preview-three-heroes-v1.png'
CRATE = ROOT / 'assets/ui/spring-festival-v4/court-props/gift-crate.png'
SIZE = 256
ANCHOR = (128, 224)
RESAMPLE = Image.Resampling.LANCZOS
DIRECTIONS = ('e', 'n', 'w', 's')
REFERENCES = (APPROVED, *(STANDING / f'{key}.png' for key in DIRECTIONS), CRATE)
STEPS = {'e': (1, 0), 'n': (0, -1), 'w': (-1, 0), 's': (0, 1)}
CRATE_MARKS = {'e': (18, 144), 'n': (128, 217), 'w': (235, 144), 's': (128, 65)}
TIMES = (90, 170, 130)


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
    alpha = cell.getchannel('A').point(lambda value: value if value >= 13 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], edge - bounds[2], edge - bounds[3]) < 8:
        raise ValueError('Character silhouette touches the source-cell boundary')
    if not all(opaque_near(alpha, point) for point in (entry['palm'], entry['spearGrip'], *entry['boots'])):
        raise ValueError('Observed palm, spear grip, or boot mark is outside the visible character')
    cell.putalpha(alpha)
    scaled = cell.resize((round(edge * scale), round(edge * scale)), RESAMPLE)
    offset = tuple(target - round(origin * scale) for target, origin in zip(ANCHOR, entry['ground'], strict=True))
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(scaled, offset)
    out_alpha = frame.getchannel('A')
    visible = out_alpha.point(lambda value: 255 if value >= 24 else 0).getbbox()
    if (out_alpha.getextrema()[0] != 0 or out_alpha.histogram()[13:] != scaled.getchannel('A').histogram()[13:]
            or not visible or visible[3] not in range(221, 230) or not 151 <= visible[3] - visible[1] <= 202):
        raise ValueError(f'Clipped or inconsistent hero scale / ground contact: {visible}')
    palm = [round(value * scale) + shift for value, shift in zip(entry['palm'], offset, strict=True)]
    grip = [round(value * scale) + shift for value, shift in zip(entry['spearGrip'], offset, strict=True)]
    return frame, {'sourceRegionLTRB': region, 'sourceInkBoundsInRegionLTRB': bounds,
                   'sourceObserved': entry, 'framePalmTopLeftPx': palm, 'frameSpearGripTopLeftPx': grip,
                   'frameInkBoundsLTRB': visible}


def replay(path, still, pose, check):
    expected = (still, pose, still)
    buffer = BytesIO()
    still.save(buffer, 'PNG', save_all=True, append_images=expected[1:], loop=1,
               duration=TIMES, disposal=0, blend=0)
    payload = buffer.getvalue()
    with Image.open(BytesIO(payload)) as animation:
        if animation.n_frames != len(expected) or animation.info['loop'] != 1:
            raise ValueError('Expected three poses in a one-shot animation')
        for index, (frame, duration) in enumerate(zip(expected, TIMES, strict=True)):
            animation.seek(index)
            if animation.info['duration'] != duration or animation.tobytes() != frame.tobytes():
                raise ValueError(f'Playback differs: {path.name} #{index + 1}')
    return SHARED['write'](path, payload, check)


def point_at_scale(point, edge):
    return tuple(round(value * edge / SIZE) for value in point)


def physical_preview(actor, crate, palm, direction, tile, contact):
    width, height = 3 * tile, round(tile * 2.5)
    field = Image.new('RGBA', (width, height), '#e1dfbb')
    draw = ImageDraw.Draw(field)
    root = (round(width / 2), round(height * 0.64))
    origin = root[0] - tile // 2, root[1] - round(59 * tile / 64)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            left, top = origin[0] + x * tile, origin[1] + y * tile
            draw.rectangle((left, top, left + tile - 1, top + tile - 1),
                           outline='#c4c3a3', fill='#eae7cc' if (x+y) % 2 else '#e3dfbb')
    actor_edge = round(tile * 110 / 64)
    crate_offset = origin[0] + STEPS[direction][0] * tile, origin[1] + STEPS[direction][1] * tile
    actor_offset = tuple(value - delta for value, delta in zip(root, point_at_scale(ANCHOR, actor_edge), strict=True))
    actor_contact = tuple(value + delta for value, delta in zip(actor_offset, point_at_scale(palm, actor_edge), strict=True))
    crate_point = point_at_scale(CRATE_MARKS[direction], tile)
    if contact:
        crate_offset = tuple(value - delta for value, delta in zip(actor_contact, crate_point, strict=True))
    crate_render = crate.resize((tile, tile), RESAMPLE)
    actor_render = actor.resize((actor_edge, actor_edge), RESAMPLE)
    layers = ((crate_render, crate_offset), (actor_render, actor_offset))
    if direction == 's':
        layers = tuple(reversed(layers))
    for sprite, offset in layers:
        field.alpha_composite(sprite, offset)
    if contact:
        cx, cy = actor_contact
        draw.point((cx, cy), fill='#d4f7ef')
    return field


def contact_sheet(pics, crate):
    board = Image.new('RGBA', (828, 460), '#24473d')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for text, y in (('Character-only contact    /    110 px render', 9),
                    ('Marked palm against the original crate    /    64 px crate, alignment study', 149),
                    ('Original neighboring tiles    /    40 px grid context', 332)):
        draw.text((12, y), text, font=font, fill='#f5e5bd')
    for index, (direction, frame, palm) in enumerate(pics):
        left = 12 + 204 * index
        board.alpha_composite(frame.resize((110, 110), RESAMPLE), (left + 41, 29))
        draw.text((left + 182, 31), direction.upper(), font=font, fill='#f5e5bd')
        board.alpha_composite(physical_preview(frame, crate, palm, direction, 64, True), (left, 166))
        board.alpha_composite(physical_preview(frame, crate, palm, direction, 40, False), (left + 36, 351))
    return board.convert('RGB')


def build(check):
    placement = json.loads(REGISTRATION.read_text(encoding='utf-8'))
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = evidence(SOURCE)
    references = [evidence(path) for path in REFERENCES]
    if receipt['sha256'] != source['sha256'] or receipt['references'] != [ref['file'] for ref in references]:
        raise ValueError('Generator receipt differs from the original master or references')
    records, pics = [], []
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    with Image.open(SOURCE) as sheet, Image.open(CRATE) as crate:
        if sheet.mode != 'RGBA' or sheet.width != sheet.height or sheet.width % 2:
            raise ValueError('Expected transparent 2-by-2 figure sources')
        if crate.mode != 'RGBA' or crate.size != (SIZE, SIZE):
            raise ValueError('Crate preview dependency differs from its production geometry')
        for index, direction in enumerate(DIRECTIONS):
            if not opaque_near(crate.getchannel('A'), CRATE_MARKS[direction]):
                raise ValueError('Diagnostic crate point is outside its original art')
            frame, measurements = register(sheet, index, placement[direction], placement['scale'])
            direction_path = STANDING / f'{direction}.png'
            with Image.open(direction_path) as standing:
                if standing.mode != 'RGBA' or standing.size != frame.size or standing.tobytes() == frame.tobytes():
                    raise ValueError('Standing pose geometry differs, or was reused as the action pose')
                preview = replay(HERE / f'{direction}-push-preview.apng', standing, frame, check)
            x, y = index % 2 * SIZE, index // 2 * SIZE
            atlas.paste(frame, (x, y))
            records.append({**SHARED['png'](HERE / f'push-{direction}.png', frame, check), **measurements,
                            'direction': direction.upper(), 'atlasRectXYWH': (x, y, SIZE, SIZE),
                            'crateReferencePointTopLeftPx': CRATE_MARKS[direction],
                            'standing': evidence(direction_path), 'preview': preview})
            pics.append((direction, frame, measurements['framePalmTopLeftPx']))
        panel = SHARED['png'](HERE / 'push-contact-preview.png', contact_sheet(pics, crate), check)
    if len({row['sha256'] for row in records}) != len(DIRECTIONS):
        raise ValueError('Two directional push poses share the same pixels')
    atlas_path = HERE / 'push-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for entry, (_, frame, _) in zip(records, pics, strict=True):
            x, y, width, height = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + width, y + height)).tobytes() != frame.tobytes():
                raise ValueError('Four-direction atlas re-cut differs from standalone sprite')
    manifest = {'schemaVersion': 1, 'identity': 'lin-chong', 'gameEvent': 'box-pushed',
                'source': {**source, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
                           'references': references, 'registration': evidence(REGISTRATION)},
                'buildDependencies': [evidence(WRITER)], 'anchorTopLeftPx': ANCHOR,
                'anchorBottomLeftNormalized': (0.5, 0.125), 'frames': records, 'atlas': atlas_record,
                'contactPreview': panel, 'previewTimesMs': TIMES,
                'observedPoints': 'palm, spear grip, boots, and crate points for offline composition only',
                'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('4 distinct transparent push poses at (128,224), exact atlas and APNGs, 64/40px crate composites')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
