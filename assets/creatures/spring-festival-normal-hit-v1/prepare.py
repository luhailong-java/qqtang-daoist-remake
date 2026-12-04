"""Slice and replay the painted hit reaction for the normal lantern spirit."""

import argparse
import io
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WALK = runpy.run_path(str(HERE.parent / 'spring-festival-normal-animation-v1' / 'prepare.py'))
SIZE, GROUND = WALK['SIZE'], WALK['GROUND']
save, record, png, place = (WALK[name] for name in ('save', 'read_record', 'encoded_png', 'place'))
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('hit-01', 'Impact', 85),
    ('hit-02', 'Recoil', 95),
    ('hit-03', 'Settle', 110),
    ('hit-04', 'Recover', 130),
)
REFERENCES = {
    'assets/creatures/spring-festival-v1/normal.png': '固定原角色、正面偏右站姿、脚底和体积',
    'assets/creatures/spring-festival-normal-animation-v1/walk-01.png': '固定同系列逐帧表情、色材和接地比例',
}


def source_records(master):
    proof = HERE / 'master-v1.png.generation.json'
    evidence = json.loads(proof.read_bytes())
    if evidence['sha256'] != record(master)['sha256'] or evidence['route'] != 'builtin':
        raise ValueError('The original hit reaction bytes differ from the generation record')
    for item in (evidence['prompt'], evidence['submission'], evidence['returnedMetadata'], *evidence['references']):
        if record(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed image input: {item["file"]}')
    submission = json.loads((ROOT / evidence['submission']['file']).read_bytes())['input']
    references = []
    for (file, role), path, item in zip(REFERENCES.items(), submission['referenced_image_paths'], evidence['references'], strict=True):
        if not path.replace('\\', '/').endswith('/' + file) or item['file'] != file:
            raise ValueError(f'Wrong generation attachment: {file}')
        references.append({**item, 'purpose': role, 'actualInputAbsolutePath': path})
    if not submission['transparent_background']:
        raise ValueError('Hit reaction generation requires actual transparency')
    return record(proof), references


def source_frames(master):
    with Image.open(master) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected a transparent RGBA hit master')
        for index, (name, _, _) in enumerate(PHASES):
            col, row = index % 2, index // 2
            left, top = col * image.width // 2, row * image.height // 2
            right, bottom = (col + 1) * image.width // 2, (row + 1) * image.height // 2
            cell = image.crop((left, top, right, bottom))
            alpha = cell.getchannel('A').point(lambda value: value if value >= WALK['ALPHA_FLOOR'] else 0)
            bounds = alpha.getbbox()
            if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 6:
                raise ValueError(f'Insufficient gutter in {name}')
            cell.putalpha(alpha)
            box = (left + bounds[0], top + bounds[1], left + bounds[2], top + bounds[3])
            yield cell.crop(bounds), box


def previews(frames):
    canvas = Image.new('RGBA', (640, 292), '#21443a')
    ink = ImageDraw.Draw(canvas)
    ink.rectangle((0, 171, 639, 291), fill='#f4e6c4')
    font = ImageFont.load_default(size=13)
    for index, ((_, label, _), frame) in enumerate(zip(PHASES, frames, strict=True)):
        x = 16 + 158 * index
        ink.text((x, 13), label, fill='#f5e7c6', font=font)
        for size, y, color in ((122, 32, '#4f6a5c'), (64, 203, '#ccb78d')):
            ground_y = y + round(size * GROUND[1] / SIZE)
            ink.line((x, ground_y, x + size, ground_y), fill=color)
            canvas.alpha_composite(frame.resize((size, size), RESAMPLE), (x, y))

    animation = [frame.resize((160, 160), RESAMPLE) for frame in frames]
    durations = [phase[2] for phase in PHASES]
    buffer = io.BytesIO()
    animation[0].save(buffer, format='PNG', save_all=True, append_images=animation[1:],
                      duration=durations, loop=1, disposal=0, blend=0, optimize=True)
    with Image.open(io.BytesIO(buffer.getvalue())) as readback:
        if readback.n_frames != len(PHASES) or readback.info['loop'] != 1:
            raise ValueError('Hit preview should show all four poses once')
        for index, frame in enumerate(ImageSequence.Iterator(readback)):
            if frame.info['duration'] != durations[index] or frame.convert('RGBA').tobytes() != animation[index].tobytes():
                raise ValueError(f'Wrong APNG timing or raster at frame {index}')
    return png(canvas.convert('RGB')), buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master = HERE / 'master-v1.png'
    provenance, references = source_records(master)
    source = list(source_frames(master))
    scale = min(1.0, 327 / max(crop.height for crop, _ in source), 308 / max(crop.width for crop, _ in source))
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    exports, frames = [], []
    for index, ((name, label, duration), (crop, source_box)) in enumerate(zip(PHASES, source, strict=True)):
        frame, art_box = place(crop, scale)
        x, y = index % 2 * SIZE, index // 2 * SIZE
        atlas.paste(frame, (x, y))
        frames.append(frame)
        exports.append({**save(HERE / f'{name}.png', png(frame), args.check), 'phase': label,
                        'alphaBoundsLTRB': art_box, 'sourceBoundsLTRB': source_box,
                        'atlasRectXYWH': [x, y, SIZE, SIZE], 'durationMs': duration, 'groundAnchorXY': GROUND})
    if len({entry['sha256'] for entry in exports}) != len(PHASES):
        raise ValueError('Expected distinct painted hit phases')
    atlas_data = png(atlas)
    with Image.open(io.BytesIO(atlas_data)) as decoded:
        for frame, data in zip(frames, exports, strict=True):
            x, y, w, h = data['atlasRectXYWH']
            if decoded.crop((x, y, x + w, y + h)).tobytes() != frame.tobytes():
                raise ValueError('The atlas slice does not recover the exact source frame')
    board, animation = previews(frames)
    manifest = {
        'schemaVersion': 1, 'displayName': '团子灯灵', 'motion': 'hit', 'sourceImage': record(master),
        'actualReferences': references, 'generationRecord': provenance, 'canvasWH': [SIZE, SIZE],
        'alphaExtrema': [0, 255], 'sourceScale': scale, 'groundAnchorXY': GROUND,
        'groundAnchorOrigin': 'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft': [GROUND[0] / SIZE, (SIZE - GROUND[1]) / SIZE],
        'sequenceDurationMs': sum(row[2] for row in PHASES), 'suggestedPlaybackMode': 'one-shot',
        'exports': exports, 'atlas': {**save(HERE / 'hit-atlas.png', atlas_data, args.check), 'size': [2 * SIZE, 2 * SIZE]},
        'preview': save(HERE / 'hit-contact.png', board, args.check),
        'animatedPreview': save(HERE / 'hit-preview.apng', animation, args.check),
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    save(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.check)
    print('4 distinct 384x384 RGBA hit frames, shared baseline, exact atlas replay, and 420 ms animated preview')


if __name__ == '__main__':
    main()
