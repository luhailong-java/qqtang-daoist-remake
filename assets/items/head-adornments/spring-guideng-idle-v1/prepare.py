"""Export and replay the original Gui Deng Tong equipment idle study."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
APPROVED = HERE.parent / 'world/1539/frame-010-1539-phase10-fix-v2.png'
APPROVED_SHA = '0aed73ecbeeb079f2eaf3a9bad22c06cbb228ebed3b63805b1a3706c50fdf034'
REFERENCES = (
    APPROVED,
    HERE.parent / 'world/1539/frame-009-1539-e-v1.png',
    HERE.parent / 'references/world/1539/own-appearance-master-reference.png',
)
SIZE = (192, 128)
NATIVE = (164, 104)
BASE_ORIGIN = (14, 12)
BASELINE = 116
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('01-base', 'Approved still', 1180, None),
    ('02-smile', 'Small smile', 440, (0, 0)),
    ('03-blink', 'Blink', 100, (1, 0)),
    ('04-open', 'Eyes reopen', 280, (0, 1)),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def source_record():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    master = evidence(MASTER)
    references = [evidence(path) for path in REFERENCES]
    if references[0]['sha256'] != APPROVED_SHA:
        raise ValueError('Approved screen-facing art no longer matches its static approval')
    if receipt['sha256'] != master['sha256']:
        raise ValueError('Master art does not match the API receipt')
    if receipt['references'] != [record['file'] for record in references]:
        raise ValueError('Generation receipt does not bind the actual same-view image inputs')
    return {**master, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
            'references': references}


def authored_frame(source, slot):
    column, row = slot
    width, height = source.width // 2, source.height // 2
    x, y = column * width, row * height
    cell = (x, y, x + width, y + height)
    tile = source.crop(cell)
    alpha = tile.getchannel('A').point(lambda p: p if p >= 12 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], width - bounds[2], height - bounds[3]) < 12:
        raise ValueError('Missing or clipped authored accessory art')
    tile.putalpha(alpha)
    painted = tile.crop(bounds)
    scale = min(NATIVE[0] / painted.width, NATIVE[1] / painted.height)
    sprite = painted.resize((round(painted.width * scale), round(painted.height * scale)), RESAMPLE)
    frame = Image.new('RGBA', SIZE)
    frame.paste(sprite, ((SIZE[0] - sprite.width) // 2, BASELINE - sprite.height))
    return frame, {'sourceRegionLTRB': cell, 'nativeInkInRegionLTRB': bounds}


def measure(frame):
    alpha = frame.getchannel('A').point(lambda p: 255 if p >= 16 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], SIZE[0] - bounds[2], SIZE[1] - bounds[3]) < 6:
        raise ValueError('The padded animation canvas clips an accessory')
    left, top, right, bottom = bounds
    if right - left < 148 or bottom - top < 92:
        raise ValueError(f'Accessory frame shrank relative to the approved silhouette: {bounds}')
    hole = alpha.copy()
    ImageDraw.floodfill(hole, (0, 0), 128)
    ring_region = hole.crop((left + 32, top, right - 32, top + 27))
    ring_pixels = ring_region.histogram()[0]
    if ring_pixels < 8:
        raise ValueError(f'An enclosed hollow gold ring is missing: {bounds}')
    heart = frame.crop((SIZE[0] // 2 + 35, top + 31, right, bottom))
    red_pixels = 0
    for y in range(heart.height):
        for x in range(heart.width):
            r, g, b, a = heart.getpixel((x, y))
            red_pixels += a >= 90 and r >= 150 and r - g >= 65 and b < 125
    if red_pixels < 20:
        raise ValueError('The viewer-right heart arrowhead was lost')
    small = alpha.resize((48, 32), RESAMPLE)
    opaque = sum(small.histogram()[64:])
    if opaque < 170:
        raise ValueError('The head decoration disappears at logical scale')
    return {'visibleLTRBAtAlpha16': bounds, 'ringOpeningPixels': ring_pixels,
            'rightHeartRedPixels': red_pixels, 'logicalVisiblePixels': opaque}


def animation(frames, check):
    durations = [phase[2] for phase in PHASES]
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:], loop=0,
                   duration=durations, blend=0, disposal=0)
    packed = buffer.getvalue()
    with Image.open(BytesIO(packed)) as replay:
        if replay.n_frames != len(frames) or replay.info['loop'] != 0:
            raise ValueError('The preview does not expose its four equipment phases as a loop')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            replay.seek(index)
            if replay.tobytes() != frame.tobytes() or replay.info['duration'] != duration:
                raise ValueError(f'The preview changed pixels or timing in pose {index + 1}')
    return {**SHARED['write'](HERE / 'idle-preview.apng', packed, check),
            'previewDurationMs': sum(durations), 'previewLoop': True}


def scale_board(frames):
    board = Image.new('RGBA', (864, 370), '#28463d')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    labels.rectangle((0, 160, board.width - 1, board.height - 1), fill='#f0e0bb')
    for index, (phase, frame) in enumerate(zip(PHASES, frames, strict=True)):
        x = index * 216 + 108
        labels.text((x, 18), phase[1], font=font, anchor='mm', fill='#fff0cf')
        board.alpha_composite(frame, (x - 96, 30))
        board.alpha_composite(frame, (x - 96, 166))
        mini = frame.resize((48, 32), RESAMPLE)
        board.alpha_composite(mini, (x - 24, 318))
    labels.text((15, 354), 'Logical size (41 x 26 inside padded 48 x 32)', font=font, fill='#28463d')
    return board.convert('RGB')


def build(check):
    source = source_record()
    with Image.open(MASTER) as sheet, Image.open(APPROVED) as approved:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Authoring master must have a true transparent background')
        if approved.mode != 'RGBA' or approved.size != NATIVE:
            raise ValueError('Base pixels differ from the documented approved raster format')
        base = Image.new('RGBA', SIZE)
        base.paste(approved, BASE_ORIGIN)
        if base.crop((14, 12, 178, 116)).tobytes() != approved.tobytes():
            raise ValueError('Padding changed the approved base pixels')
        frames = [(base, {'sourceFrame': evidence(APPROVED), 'cropToApprovedXYWH': (*BASE_ORIGIN, *NATIVE)})]
        frames.extend(authored_frame(sheet, slot) for _, _, _, slot in PHASES[1:])
    atlas = Image.new('RGBA', (SIZE[0] * len(frames), SIZE[1]))
    records = []
    for index, ((name, _, duration, _), (frame, extra)) in enumerate(zip(PHASES, frames, strict=True)):
        x = SIZE[0] * index
        atlas.paste(frame, (x, 0))
        records.append({**SHARED['png'](HERE / f'{name}.png', frame, check), **extra, **measure(frame),
                        'previewDurationMs': duration, 'atlasRectXYWH': (x, 0, *SIZE)})
    if len({record['sha256'] for record in records}) != len(records):
        raise ValueError('The idle cycle must contain distinct drawn poses')
    atlas_path = HERE / 'idle-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for index, (frame, _) in enumerate(frames):
            x = SIZE[0] * index
            if decoded.crop((x, 0, x + SIZE[0], SIZE[1])).tobytes() != frame.tobytes():
                raise ValueError(f'Atlas changed idle pose {index + 1}')
    images = [frame for frame, _ in frames]
    manifest = {
        'schemaVersion': 1, 'itemId': 1539, 'visibleProjection': 'viewer-left wing and viewer-right bow',
        'previewImageBaselineY': BASELINE,
        'approvedStillEvidence': {'sourcePositions': [10, 16, 22], 'logicalSize': [41, 26], 'exportDensity': 4,
                                  'position10FrameOffsetRaw': [31, 10], 'approvalScope': 'static-export-raster'},
        'nativeTimingMs': None, 'nativeDirection': None, 'nativeLoop': None, 'runtimeHeadAttachment': None,
        'source': source, 'buildDependency': evidence(WRITER), 'frames': records,
        'atlas': atlas_record, 'preview': animation(images, check),
        'scalePreview': SHARED['png'](HERE / 'scale-preview.png', scale_board(images), check),
        'userVisualAccepted': False,
    }
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('Gui Deng Tong: 3 authored poses + exact approved base pixels, four-pose 2000 ms loop, '
          'stable ring openings and right-side heart, exact atlas and APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
