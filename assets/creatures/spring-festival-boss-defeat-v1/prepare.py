"""Export the bronze dragon lantern's one-shot defeat animation."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PATH = HERE.parent / 'spring-festival-boss-movement-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_PATH))
SIZE, GROUND = SHARED['SIZE'], SHARED['GROUND']
STAND = 'assets/creatures/spring-festival-v1/boss.png'
INPUTS = {
    STAND: '锁定左前三分之四视向、整身铜灯兽设计和原地面锚点',
    'assets/creatures/spring-festival-boss-hit-v1/hit-01.png': '低伏时的铜爪支撑、龙面和绢腹遮挡',
    'assets/creatures/spring-festival-boss-hit-v1/hit-02.png': '临终一击的后坐、近爪抬起和尾部轮廓',
}
PHASES = (
    ('defeat-01', 'Final recoil', 95, 0),
    ('defeat-02', 'Buckling', 115, -2),
    ('defeat-03', 'Settling', 155, -5),
    ('defeat-04', 'Lights out', 290, -6),
)
MASTER = HERE / 'master-v1.png'
RESAMPLE = Image.Resampling.LANCZOS


def source_proof():
    source = SHARED['read_entry'](MASTER)
    sidecar = MASTER.with_name(MASTER.name + '.generation.json')
    record = json.loads(sidecar.read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != source['sha256']:
        raise ValueError('Source does not match the tool output record')
    for entry in (record['prompt'], record['submission'], record['returnedMetadata'], *record['references']):
        if SHARED['read_entry'](ROOT / entry['file'])['sha256'] != entry['sha256']:
            raise ValueError(f'Generation evidence changed: {entry["file"]}')
    submitted = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    if submitted['transparent_background'] is not True:
        raise ValueError('The image tool was not called in transparent mode')
    inputs = []
    for path, entry, (file, purpose) in zip(
            submitted['referenced_image_paths'], record['references'], INPUTS.items(), strict=True):
        if entry['file'] != file or not path.replace('\\', '/').endswith('/' + file):
            raise ValueError(f'Unexpected submitted image: {path}')
        inputs.append({**entry, 'purpose': purpose, 'actualInputAbsolutePath': path})
    return {**source, 'generationRecord': SHARED['read_entry'](sidecar), 'actualInputs': inputs}


def write(name, content, check):
    path = HERE / name
    if check and path.read_bytes() != content:
        raise ValueError(f'Replay differs: {name}')
    if not check:
        path.write_bytes(content)
    return SHARED['fingerprint'](path, content)


def contact(frames, standing):
    strip = Image.new('RGBA', (844, 292), '#193b32')
    draw = ImageDraw.Draw(strip)
    draw.rectangle((0, 167, 843, 291), fill='#f3e0b4')
    font = ImageFont.load_default(size=14)
    labels = ('Standing reference', *(phase[1] for phase in PHASES))
    for index, (art, label) in enumerate(zip((standing, *frames), labels, strict=True)):
        x = 14 + index * 166
        draw.text((x, 10), label, fill='#f6e8c6', font=font)
        for side, y, line in ((129, 28, '#637f73'), (64, 192, '#b3a47d')):
            ground_y = y + round(GROUND[1] * side / SIZE)
            draw.line((x, ground_y, x + side, ground_y), fill=line)
            strip.alpha_composite(art.resize((side, side), RESAMPLE), (x, y))
    return SHARED['png'](strip.convert('RGB'))


def animate(frames):
    timings = [phase[2] for phase in PHASES]
    data = BytesIO()
    frames[0].save(data, format='PNG', save_all=True, append_images=frames[1:], duration=timings,
                   loop=1, disposal=0, blend=0, optimize=True)
    with Image.open(BytesIO(data.getvalue())) as decoded:
        if decoded.n_frames != len(frames) or decoded.info['loop'] != 1:
            raise ValueError('Defeat animation must play four phases once')
        for frame, expected, delay in zip(ImageSequence.Iterator(decoded), frames, timings, strict=True):
            if frame.convert('RGBA').tobytes() != expected.tobytes() or frame.info['duration'] != delay:
                raise ValueError('Defeat preview changed a frame or the timing')
    return data.getvalue()


def assemble(check):
    source = source_proof()
    with Image.open(MASTER) as image:
        poses = list(SHARED['extract'](image))
        width, height = image.size
    with Image.open(ROOT / STAND) as original:
        standing = original.convert('RGBA')
    stand_bounds = standing.getchannel('A').getbbox()
    if standing.size != (SIZE, SIZE) or stand_bounds[3] != GROUND[1]:
        raise ValueError('Changed standing art ground contract')
    maximum_height = stand_bounds[3] - stand_bounds[1]
    scale = min(maximum_height / poses[0][0].height, 344 / max(pose.width for pose, _ in poses))
    core = SHARED['core_x'](standing)
    frames, entries = [], []
    atlas = Image.new('RGBA', (2*SIZE, 2*SIZE))
    for index, ((slug, label, delay, offset), (pose, source_box)) in enumerate(zip(PHASES, poses, strict=True)):
        sprite, bounds = SHARED['register'](pose, scale, core + offset)
        col, row = index % 2, index // 2
        source_cell = (col*width//2, row*height//2, (col+1)*width//2, (row+1)*height//2)
        x, y = col*SIZE, row*SIZE
        atlas.paste(sprite, (x, y))
        frames.append(sprite)
        entry = write(slug + '.png', SHARED['png'](sprite), check)
        entries.append({**entry, 'phase': label, 'previewDurationMs': delay, 'atlasRectXYWH': (x, y, SIZE, SIZE),
                        'sourceCellLTRB': source_cell, 'sourceBoundsLTRB': source_box, 'alphaBoundsLTRB': bounds,
                        'groundAnchorXY': GROUND, 'visualOffsetXPx': offset})
    if len({entry['sha256'] for entry in entries}) != len(PHASES):
        raise ValueError('Four defeat frames must be distinct')
    tops = [entry['alphaBoundsLTRB'][1] for entry in entries]
    if any(next_top <= top for top, next_top in zip(tops, tops[1:])):
        raise ValueError('The defeat silhouette must settle lower in each phase')
    raw_atlas = SHARED['png'](atlas)
    with Image.open(BytesIO(raw_atlas)) as image:
        for frame, entry in zip(frames, entries, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if image.crop((x, y, x+w, y+h)).tobytes() != frame.tobytes():
                raise ValueError('A defeat slice did not match the individual export')
    strip = write('defeat-contact.png', contact(frames, standing), check)
    motion = write('defeat-preview.apng', animate(frames), check)
    manifest = {
        'schemaVersion': 1, 'displayName': '盘龙铜灯兽', 'motion': 'defeat', 'view': 'front-three-quarter-facing-screen-left',
        'style': 'original Daoist chibi Spring Festival', 'canvasWH': (SIZE, SIZE),
        'groundAnchorXY': GROUND, 'groundAnchorOrigin': 'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft': (GROUND[0]/SIZE, (SIZE-GROUND[1])/SIZE), 'commonSourceScale': scale,
        'artUse': {'event': 'monster-defeated', 'boss': True, 'removeAfterPlayback': True},
        'source': source, 'buildDependencies': [SHARED['read_entry'](SHARED_PATH)],
        'exports': entries, 'atlas': {**write('defeat-atlas.png', raw_atlas, check), 'size': (2*SIZE, 2*SIZE)},
        'preview': {'contact': strip, 'animation': motion, 'playCount': 1,
                    'durationMs': sum(phase[2] for phase in PHASES), 'seamInputs': [SHARED['read_entry'](ROOT / STAND)]},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    write('manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('4 distinct grounded defeat frames, 384x384 RGBA, exact 768x768 atlas and 655 ms one-shot APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    assemble(parser.parse_args().check)
