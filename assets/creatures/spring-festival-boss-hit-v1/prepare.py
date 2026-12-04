"""Export and verify four Spring Festival bronze lantern boss hit poses."""

import argparse
from hashlib import sha256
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
PHASES = (
    ('hit-01', 'Impact', 90, -3),
    ('hit-02', 'Recoil', 110, 7),
    ('hit-03', 'Settle', 110, 3),
    ('hit-04', 'Recover', 130, 0),
)
REFERENCES = {
    'assets/creatures/spring-festival-v1/boss.png': '固定首领左前三分之四视角、身量、配色及底线',
    'assets/creatures/spring-festival-boss-movement-v1/walk-01.png': '固定四爪轮廓、前爪支撑、场内比例及运动透视',
}


def describe(path, data=None):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path.read_bytes() if data is None else data).hexdigest()}


def save(name, data, check):
    path = HERE / name
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {name}')
    else:
        path.write_bytes(data)
    return describe(path, data)


def verified_images(source):
    proof = HERE / 'master-v1.png.generation.json'
    evidence = json.loads(proof.read_bytes())
    if evidence['route'] != 'builtin' or evidence['sha256'] != describe(source)['sha256']:
        raise ValueError('Original PNG differs from the generation record')
    for row in (evidence['prompt'], evidence['submission'], evidence['returnedMetadata'], *evidence['references']):
        if describe(ROOT / row['file'])['sha256'] != row['sha256']:
            raise ValueError(f'Changed image input or record: {row["file"]}')
    submitted = json.loads((ROOT / evidence['submission']['file']).read_bytes())['input']
    if not submitted['transparent_background']:
        raise ValueError('The submitted image request must require alpha')
    references = []
    for path, row, (expected, purpose) in zip(submitted['referenced_image_paths'], evidence['references'], REFERENCES.items(), strict=True):
        if row['file'] != expected or not path.replace('\\', '/').endswith('/' + expected):
            raise ValueError(f'Unexpected generation attachment: {path}')
        references.append({**row, 'actualInputAbsolutePath': path, 'purpose': purpose})
    return describe(proof), references


def previews(frames, standing):
    sheet = Image.new('RGBA', (784, 274), '#183a32')
    ink = ImageDraw.Draw(sheet)
    ink.rectangle((0, 161, 783, 273), fill='#f3e0b4')
    typeface = ImageFont.load_default(size=13)
    labels = ('Stand reference', *(row[1] for row in PHASES))
    for i, (art, label) in enumerate(zip((standing, *frames), labels, strict=True)):
        x = 13 + i * 153
        ink.text((x, 12), label, fill='#f6e8c6', font=typeface)
        for side, y, color in ((122, 30, '#637f73'), (64, 183, '#b3a47d')):
            line = y + round(GROUND[1] * side / SIZE)
            ink.line((x, line, x + side, line), fill=color)
            sheet.alpha_composite(art.resize((side, side), RESAMPLE), (x, y))
    animation = [frame.resize((160, 160), RESAMPLE) for frame in frames]
    durations = [row[2] for row in PHASES]
    stream = BytesIO()
    animation[0].save(stream, format='PNG', save_all=True, append_images=animation[1:],
                      duration=durations, loop=1, disposal=0, blend=0, optimize=True)
    raw = stream.getvalue()
    with Image.open(BytesIO(raw)) as image:
        if image.n_frames != len(animation) or image.info['loop'] != 1:
            raise ValueError('Hit preview must play its four poses once')
        for frame, expected, duration in zip(ImageSequence.Iterator(image), animation, durations, strict=True):
            if frame.convert('RGBA').tobytes() != expected.tobytes() or frame.info['duration'] != duration:
                raise ValueError('Wrong APNG frame pixels or preview timing')
    return WALK['png'](sheet.convert('RGB')), raw


def verify_atlas(data, frames, entries):
    with Image.open(BytesIO(data)) as atlas:
        for frame, entry in zip(frames, entries, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if atlas.crop((x, y, x + w, y + h)).tobytes() != frame.tobytes():
                raise ValueError('Atlas slice differs from the standalone art')


def build(check):
    source = HERE / 'master-v1.png'
    generation, references = verified_images(source)
    with Image.open(source) as image:
        poses = list(WALK['extract'](image))
    with Image.open(ROOT / references[0]['file']) as image:
        standing = image.convert('RGBA')
    if standing.size != (SIZE, SIZE) or standing.getchannel('A').getbbox()[3] != GROUND[1]:
        raise ValueError('Standing reference differs from the shared sprite contract')
    height = GROUND[1] - standing.getchannel('A').getbbox()[1]
    # Keep the recovery as tall as the standing reference and allow room for the forward brace.
    scale = min(height / poses[-1][0].height, 341 / max(pose.width for pose, _ in poses))
    center = WALK['core_x'](standing)
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    frames, exports = [], []
    for i, ((name, phase, duration, sway), (pose, source_box)) in enumerate(zip(PHASES, poses, strict=True)):
        frame, box = WALK['register'](pose, scale, center + sway)
        x, y = (i % 2) * SIZE, (i // 2) * SIZE
        atlas.paste(frame, (x, y))
        frames.append(frame)
        saved = save(name + '.png', WALK['png'](frame), check)
        exports.append({**saved, 'phase': phase, 'previewDurationMs': duration,
                        'atlasRectXYWH': (x, y, SIZE, SIZE), 'sourceBoundsLTRB': source_box,
                        'alphaBoundsLTRB': box, 'groundAnchorXY': GROUND, 'bodySwayPx': sway})
    if len({row['sha256'] for row in exports}) != len(PHASES):
        raise ValueError('Expected four distinct painted hit poses')
    atlas_data = WALK['png'](atlas)
    verify_atlas(atlas_data, frames, exports)
    contact, motion = previews(frames, standing)
    report = {
        'schemaVersion': 1, 'displayName': '盘龙铜灯兽', 'motion': 'hit-recovery',
        'view': 'front-three-quarter-facing-screen-left', 'sourceImage': describe(source),
        'generationRecord': generation, 'actualReferences': references, 'buildDependencies': [describe(WALK_SCRIPT)],
        'canvasWH': [SIZE, SIZE], 'alphaExtrema': [0, 255], 'sourceScale': scale, 'groundAnchorXY': GROUND,
        'groundAnchorOrigin': 'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft': [GROUND[0] / SIZE, (SIZE - GROUND[1]) / SIZE],
        'previewPlaybackMode': 'one-shot', 'previewDurationMs': sum(item[2] for item in PHASES), 'exports': exports,
        'atlas': {**save('hit-atlas.png', atlas_data, check), 'size': [2 * SIZE, 2 * SIZE]},
        'preview': save('hit-contact.png', contact, check), 'animatedPreview': save('hit-preview.apng', motion, check),
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    save('manifest.json', (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('4 distinct 384x384 RGBA boss hit poses, ground y=361, exact atlas and 440 ms one-shot APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
