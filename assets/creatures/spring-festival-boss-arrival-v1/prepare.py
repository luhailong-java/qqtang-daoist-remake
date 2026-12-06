"""Export and verify the Spring Lantern Court boss's one-shot arrival."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WALK_SCRIPT = HERE.parent / 'spring-festival-boss-movement-v1' / 'prepare.py'
WALK = runpy.run_path(str(WALK_SCRIPT))
SIZE, GROUND = WALK['SIZE'], WALK['GROUND']
RESAMPLE = Image.Resampling.LANCZOS
MASTER = HERE / 'master-v1.png'
STAND = 'assets/creatures/spring-festival-v1/boss.png'
REFERENCES = (
    STAND,
    'assets/creatures/spring-festival-boss-movement-v1/walk-02.png',
    'assets/creatures/spring-festival-boss-bump-v1/bump-01.png',
)
FLOOR = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
PHASES = (
    ('arrival-01', 'Landing', 110),
    ('arrival-02', 'Rise', 110),
    ('arrival-03', 'Roar', 180),
    ('arrival-04', 'Settle', 140),
)


def save(name, data, check):
    path = HERE / name
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {name}')
    else:
        path.write_bytes(data)
    return WALK['fingerprint'](path, data)


def generation_source():
    sidecar = MASTER.with_name(MASTER.name + '.generation.json')
    record = json.loads(sidecar.read_bytes())
    master = WALK['read_entry'](MASTER)
    if record['route'] != 'builtin' or record['sha256'] != master['sha256']:
        raise ValueError('Master bytes do not match the built-in generation record')
    for entry in (record['prompt'], record['submission'], record['returnedMetadata'], *record['references']):
        if WALK['read_entry'](ROOT / entry['file'])['sha256'] != entry['sha256']:
            raise ValueError(f'Generation evidence changed: {entry["file"]}')
    submitted = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    prompt = (ROOT / record['prompt']['file']).read_text(encoding='utf8').rstrip('\n')
    if not submitted['transparent_background'] or submitted['prompt'] != prompt:
        raise ValueError('Submission differs from the recorded transparent prompt')
    for path, entry, expected in zip(submitted['referenced_image_paths'], record['references'], REFERENCES, strict=True):
        if path != entry['actualInputAbsolutePath'] or entry['file'] != expected or not path.endswith('/' + expected):
            raise ValueError(f'Unexpected submission attachment: {path}')
    return {'master': master, 'generationRecord': WALK['read_entry'](sidecar), 'actualInputs': record['references']}


def contact_sheet(frames, standing):
    sheet = Image.new('RGBA', (788, 333), '#183a32')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=13)
    small = ImageFont.load_default(size=11)
    with Image.open(FLOOR) as floor:
        cx, cy = floor.width // 2, floor.height // 2
        tile = floor.crop((cx - 145, cy - 90, cx + 145, cy + 90)).convert('RGBA')
        tile = tile.resize((136, 88), RESAMPLE)
    labels = ('Stand reference', *(label for _, label, _ in PHASES))
    for index, (art, label) in enumerate(zip((standing, *frames), labels, strict=True)):
        x = 19 + index * 153
        draw.text((x + 68, 12), label, fill='#f6e8c6', font=font, anchor='mt')
        ground = 31 + round(GROUND[1] * 122 / SIZE)
        draw.line((x + 7, ground, x + 129, ground), fill='#637f73')
        sheet.alpha_composite(art.resize((122, 122), RESAMPLE), (x + 7, 31))
        sheet.alpha_composite(tile, (x, 159))
        sheet.alpha_composite(art.resize((84, 84), RESAMPLE), (x + 26, 161))
        draw.text((x + 6, 284), '64 px', fill='#f6e8c6', font=small)
        sheet.alpha_composite(art.resize((64, 64), RESAMPLE), (x + 57, 256))
    return WALK['png'](sheet.convert('RGB'))


def replay(frames):
    durations = [ms for _, _, ms in PHASES]
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:],
                   duration=durations, loop=1, disposal=0, blend=0, optimize=True)
    raw = buffer.getvalue()
    with Image.open(BytesIO(raw)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info['loop'] != 1:
            raise ValueError('Preview must play its four poses once')
        for image, frame, ms in zip(ImageSequence.Iterator(decoded), frames, durations, strict=True):
            if image.convert('RGBA').tobytes() != frame.tobytes() or image.info['duration'] != ms:
                raise ValueError('Wrong APNG frame pixels or timing')
    return raw


def check_small_scale(frames, standing):
    sizes = {}
    for side in (64, 84):
        silhouettes = [image.resize((side, side), RESAMPLE).getchannel('A').point(
            lambda value: 255 if value >= 96 else 0) for image in (standing, *frames)]
        areas = [alpha.histogram()[255] for alpha in silhouettes]
        if any(not 0.74 <= area / areas[0] <= 1.22 for area in areas[1:]):
            raise ValueError(f'Arrival silhouette has shifted out of the adopted boss scale at {side} px: {areas}')
        if len({alpha.tobytes() for alpha in silhouettes[1:]}) != len(frames):
            raise ValueError(f'Arrival silhouettes no longer differ at {side} px')
        sizes[str(side)] = {'standVisiblePixels': areas[0], 'arrivalVisiblePixels': areas[1:]}
    return sizes


def build(check):
    source = generation_source()
    with Image.open(MASTER) as master:
        poses = list(WALK['extract'](master))
        master_width, master_height = master.size
    with Image.open(ROOT / STAND) as image:
        standing = image.convert('RGBA')
    box = standing.getchannel('A').getbbox()
    if standing.size != (SIZE, SIZE) or box[3] != GROUND[1]:
        raise ValueError('The reference standing sprite no longer matches the ground anchor')
    scale = min((box[3] - box[1]) / max(pose.height for pose, _ in poses),
                345 / max(pose.width for pose, _ in poses))
    center = WALK['core_x'](standing)
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    frames, entries = [], []
    for index, ((stem, phase, ms), (pose, source_bounds)) in enumerate(zip(PHASES, poses, strict=True)):
        frame, bounds = WALK['register'](pose, scale, center)
        col, row = index % 2, index // 2
        x, y = col * SIZE, row * SIZE
        atlas.paste(frame, (x, y))
        frames.append(frame)
        entries.append({**save(stem + '.png', WALK['png'](frame), check),
                        'phase': phase, 'previewDurationMs': ms, 'atlasRectXYWH': (x, y, SIZE, SIZE),
                        'sourceCellLTRB': (col * master_width // 2, row * master_height // 2,
                                           (col+1) * master_width // 2, (row+1) * master_height // 2),
                        'sourceBoundsLTRB': source_bounds, 'alphaBoundsLTRB': bounds, 'groundAnchorXY': GROUND,
                        'derivedFrom': source['master'], 'generationRecord': source['generationRecord'],
                        'operation': 'quadrant crop, low-alpha cleanup, uniform resample and anchor alignment'})
    atlas_bytes = WALK['png'](atlas)
    with Image.open(BytesIO(atlas_bytes)) as sheet:
        for frame, entry in zip(frames, entries, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if sheet.crop((x, y, x+w, y+h)).tobytes() != frame.tobytes():
                raise ValueError('The atlas does not reproduce its four sprites')
    size_checks = check_small_scale(frames, standing)
    contact = contact_sheet(frames, standing)
    duration = sum(ms for _, _, ms in PHASES)
    report = {
        'schemaVersion': 1, 'displayName': '盘龙铜灯兽', 'motion': 'wave-3-arrival',
        'candidateTrigger': {'event': 'wave', 'wave': 3, 'mapId': 'spring-lantern-court',
                             'mode': 'adventure', 'monsterId': 'wave-3-monster-1', 'boss': True},
        'view': 'front-three-quarter-facing-screen-left', 'rawGeneration': source,
        'buildDependencies': [WALK['read_entry'](path) for path in (WALK_SCRIPT, FLOOR)],
        'canvasWH': (SIZE, SIZE), 'alphaExtrema': (0, 255), 'groundAnchorXY': GROUND,
        'groundAnchorOrigin': 'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft': (GROUND[0] / SIZE, (SIZE - GROUND[1]) / SIZE),
        'previewPlaybackMode': 'one-shot', 'previewDurationMs': duration, 'sourceScale': scale,
        'sourceAlphaFloor': WALK['ALPHA_FLOOR'], 'smallScaleChecks': size_checks,
        'exports': entries, 'atlas': {**save('arrival-atlas.png', atlas_bytes, check), 'size': (2*SIZE, 2*SIZE)},
        'preview': save('arrival-contact.png', contact, check),
        'animatedPreview': save('arrival-preview.apng', replay(frames), check),
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    save('manifest.json', (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print(f'4 distinct 384x384 RGBA frames, y={GROUND[1]}, exact atlas, {duration} ms one-shot APNG, 64/84 px silhouettes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
