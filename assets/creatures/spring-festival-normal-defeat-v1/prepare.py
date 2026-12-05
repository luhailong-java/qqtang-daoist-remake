"""Export the normal lantern spirit's grounded one-shot defeat animation."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence, ImageStat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PATH = HERE.parent / 'spring-festival-normal-animation-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_PATH))
SIZE, GROUND = SHARED['SIZE'], SHARED['GROUND']
STAND = 'assets/creatures/spring-festival-v1/normal.png'
INPUTS = {
    STAND: '沿用团子体形、青玉冠珠、暖白灯芯、朱砂灯壳和脚底线',
    'assets/creatures/spring-festival-normal-hit-v1/hit-01.png': '借鉴缩身闭眼的脸、双掌及短足',
    'assets/creatures/spring-festival-normal-hit-v1/hit-02.png': '借鉴末击的歪身、抬足和受力关系',
}
PHASES = (
    ('defeat-01', 'Last-hit wobble', 85, 1.00),
    ('defeat-02', 'Draws inward', 110, 1.00),
    ('defeat-03', 'Eyes close', 155, 0.93),
    ('defeat-04', 'Glow fades', 275, 0.95),
)
MASTER = HERE / 'master-v1.png'
RESAMPLE = Image.Resampling.LANCZOS


def source_proof():
    read = SHARED['read_record']
    original = read(MASTER)
    sidecar = MASTER.with_name(MASTER.name + '.generation.json')
    record = json.loads(sidecar.read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != original['sha256']:
        raise ValueError('Source changed from the recorded tool output')
    for entry in (record['prompt'], record['submission'], record['returnedMetadata'], *record['references']):
        if read(ROOT / entry['file'])['sha256'] != entry['sha256']:
            raise ValueError(f'Source evidence changed: {entry["file"]}')
    submitted = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    if submitted['transparent_background'] is not True:
        raise ValueError('A transparent generation was expected')
    inputs = []
    for path, entry, (file, purpose) in zip(
            submitted['referenced_image_paths'], record['references'], INPUTS.items(), strict=True):
        if entry['file'] != file or not path.replace('\\', '/').endswith('/' + file):
            raise ValueError(f'Unexpected attached image: {path}')
        inputs.append({**entry, 'purpose': purpose, 'actualInputAbsolutePath': path})
    return {**original, 'generationRecord': read(sidecar), 'actualInputs': inputs}


def contact(frames, standing):
    strip = Image.new('RGBA', (817, 278), '#183a32')
    draw = ImageDraw.Draw(strip)
    draw.rectangle((0, 166, 816, 277), fill='#f3e0b4')
    font = ImageFont.load_default(size=13)
    labels = ('Standing reference', *(step[1] for step in PHASES))
    for number, (art, label) in enumerate(zip((standing, *frames), labels, strict=True)):
        x = 14+number*160
        draw.text((x, 10), label, fill='#f6e8c6', font=font)
        for side, top, line in ((122, 26, '#677f72'), (64, 183, '#ad9d77')):
            baseline = top + round(GROUND[1]*side/SIZE)
            draw.line((x, baseline, x+side, baseline), fill=line)
            strip.alpha_composite(art.resize((side, side), RESAMPLE), (x, top))
    return SHARED['encoded_png'](strip.convert('RGB'))


def one_shot(frames):
    timings = [phase[2] for phase in PHASES]
    buffer = BytesIO()
    frames[0].save(buffer, format='PNG', save_all=True, append_images=frames[1:], duration=timings,
                   loop=1, disposal=0, blend=0, optimize=True)
    raw = buffer.getvalue()
    with Image.open(BytesIO(raw)) as replay:
        if replay.n_frames != len(frames) or replay.info['loop'] != 1:
            raise ValueError('Defeat animation should show four frames once')
        for actual, frame, delay in zip(ImageSequence.Iterator(replay), frames, timings, strict=True):
            if actual.convert('RGBA').tobytes() != frame.tobytes() or actual.info['duration'] != delay:
                raise ValueError('Defeat APNG frame content or timing changed')
    return raw


def luma(frame):
    mask = frame.getchannel('A').point(lambda value: 255 if value >= 224 else 0)
    return round(ImageStat.Stat(frame.convert('L'), mask).mean[0], 2)


def build(check):
    save, png = SHARED['save'], SHARED['encoded_png']
    source = source_proof()
    with Image.open(MASTER) as raw:
        native = raw.size
        poses = list(SHARED['extract'](raw))
    with Image.open(ROOT / STAND) as raw_stand:
        stand = raw_stand.convert('RGBA')
    stand_bounds = stand.getchannel('A').getbbox()
    if stand.size != (SIZE, SIZE) or stand_bounds[3] != GROUND[1]:
        raise ValueError('Original lantern spirit does not match the shared ground line')
    scale = (GROUND[1] - stand_bounds[1]) / poses[0][0].height
    atlas = Image.new('RGBA', (2*SIZE, 2*SIZE))
    frames, entries = [], []
    for i, ((slug, label, time, adjustment), (art, source_box)) in enumerate(zip(PHASES, poses, strict=True)):
        figure, box = SHARED['place'](art, scale*adjustment)
        col, row = i % 2, i // 2
        w, h = native
        source_cell = (col*w//2, row*h//2, (col+1)*w//2, (row+1)*h//2)
        x, y = col*SIZE, row*SIZE
        atlas.paste(figure, (x, y))
        frames.append(figure)
        entry = save(HERE / f'{slug}.png', png(figure), check)
        entries.append({**entry, 'phase': label, 'previewDurationMs': time, 'sourceCellLTRB': source_cell,
                        'sourceBoundsLTRB': source_box, 'alphaBoundsLTRB': box, 'groundAnchorXY': GROUND,
                        'atlasRectXYWH': (x, y, SIZE, SIZE), 'sourceScale': scale*adjustment,
                        'opaqueMeanLuma': luma(figure)})
    if len({entry['sha256'] for entry in entries}) != len(PHASES):
        raise ValueError('Defeat sprites must be distinct')
    tops = [entry['alphaBoundsLTRB'][1] for entry in entries]
    if any(b <= a for a, b in zip(tops, tops[1:])):
        raise ValueError(f'Defeat height must become lower with each phase: {tops}')
    if entries[-1]['opaqueMeanLuma'] > entries[-2]['opaqueMeanLuma'] - 12:
        raise ValueError('Final pose does not read as a darker lantern')
    atlas_file = HERE / 'defeat-atlas.png'
    atlas_record = save(atlas_file, png(atlas), check)
    with Image.open(atlas_file) as decoded:
        for frame, item in zip(frames, entries, strict=True):
            x, y, w, h = item['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != frame.tobytes():
                raise ValueError('Encoded atlas slice differs from individual sprite')
    manifest = {
        'schemaVersion': 1, 'displayName': '团子灯灵', 'state': 'defeat', 'style': 'original Daoist chibi Spring Festival',
        'artUse': {'event': 'monster-defeated', 'boss': False, 'removeAfterPlayback': True},
        'canvasWH': (SIZE, SIZE), 'groundAnchorXY': GROUND, 'groundAnchorOrigin': 'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft': (GROUND[0]/SIZE, (SIZE-GROUND[1])/SIZE), 'source': source,
        'buildDependencies': [SHARED['read_record'](SHARED_PATH)], 'frames': entries,
        'atlas': {**atlas_record, 'size': (2*SIZE, 2*SIZE)},
        'preview': {'contact': save(HERE / 'defeat-contact.png', contact(frames, stand), check),
                    'animation': save(HERE / 'defeat-preview.apng', one_shot(frames), check),
                    'durationMs': sum(phase[2] for phase in PHASES), 'playCount': 1,
                    'seamInputs': [SHARED['read_record'](ROOT / STAND)]},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    save(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('4 grounded 384px RGBA phases, exact 768x768 atlas and 625 ms one-shot APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
