"""Export and replay the ordinary lantern spirit's four contact-nudge poses."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PATH = HERE.parent / 'spring-festival-normal-animation-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_PATH))
SIZE, GROUND = SHARED['SIZE'], SHARED['GROUND']
MASTER = HERE / 'master-v1.png'
RESAMPLE = Image.Resampling.LANCZOS
STAND = 'assets/creatures/spring-festival-v1/normal.png'
INPUTS = {
    STAND: '延续团子灯灵微偏右的正视角、暖玉灯芯、朱砂灯壳、冠珠和短足',
    'assets/creatures/spring-festival-normal-animation-v1/walk-02.png': '参考小脚承重、另一侧髋部与脚步的关系',
    'assets/creatures/spring-festival-normal-hit-v1/hit-01.png': '参考灯团压低时的圆身弹性、壳纹和团手',
}
PHASES = (
    ('bump-01', 'Brace', 120, -8),
    ('bump-02', 'Forward nudge', 80, 19),
    ('bump-03', 'Retract', 95, 5),
    ('bump-04', 'Settle', 115, 0),
)


def proof():
    read = SHARED['read_record']
    original = read(MASTER)
    sidecar = MASTER.with_name(MASTER.name + '.generation.json')
    record = json.loads(sidecar.read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != original['sha256']:
        raise ValueError('Mother image changed from the tool output')
    for artifact in (record['prompt'], record['submission'], record['returnedMetadata'], *record['references']):
        if read(ROOT / artifact['file'])['sha256'] != artifact['sha256']:
            raise ValueError(f'Source or tool proof changed: {artifact["file"]}')
    params = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    if params['transparent_background'] is not True:
        raise ValueError('The art was not generated as transparent')
    evidence = []
    for path, item, (file, purpose) in zip(
            params['referenced_image_paths'], record['references'], INPUTS.items(), strict=True):
        if item['file'] != file or not path.replace('\\', '/').endswith('/' + file):
            raise ValueError(f'Unexpected submitted reference: {file}')
        evidence.append({**item, 'purpose': purpose, 'actualInputAbsolutePath': path})
    return {**original, 'generationRecord': read(sidecar), 'actualInputs': evidence}


def place(pose, scale, shift):
    centered, _ = SHARED['place'](pose, scale)
    result = Image.new('RGBA', centered.size)
    result.paste(centered, (shift, 0))
    alpha = result.getchannel('A')
    bounds = alpha.getbbox()
    opaque = alpha.point(lambda a: 255 if a >= 96 else 0).getbbox()
    if alpha.histogram() != centered.getchannel('A').histogram() or bounds[3] != GROUND[1]:
        raise ValueError('Nudge sway clipped pixels or changed the ground')
    if min(bounds[0], bounds[1], SIZE-bounds[2], SIZE-bounds[3]) < 8:
        raise ValueError('Nudge gets too close to the sprite edge')
    return result, bounds, opaque


def contact(standing, poses):
    sheet = Image.new('RGBA', (816, 268), '#193b32')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=13)
    draw.rectangle((0, 155, 815, 267), fill='#f3e0b4')
    labels = ('Standing reference', *(phase[1] for phase in PHASES))
    for idx, (art, label) in enumerate(zip((standing, *poses), labels, strict=True)):
        x = 14+idx*160
        draw.text((x, 10), label, fill='#f6e8c6', font=font)
        for size, y, color in ((122, 26, '#677f72'), (64, 172, '#b4a37c')):
            baseline = y+round(GROUND[1]*size/SIZE)
            draw.line((x, baseline, x+size, baseline), fill=color)
            sheet.alpha_composite(art.resize((size, size), RESAMPLE), (x, y))
    return SHARED['encoded_png'](sheet.convert('RGB'))


def motion(frames):
    delays = [phase[2] for phase in PHASES]
    stream = BytesIO()
    frames[0].save(stream, format='PNG', save_all=True, append_images=frames[1:], loop=1, duration=delays,
                   disposal=0, blend=0, optimize=True)
    content = stream.getvalue()
    with Image.open(BytesIO(content)) as replay:
        if replay.n_frames != len(frames) or replay.info['loop'] != 1:
            raise ValueError('The four phases must play once')
        for actual, expected, timing in zip(ImageSequence.Iterator(replay), frames, delays, strict=True):
            if actual.convert('RGBA').tobytes() != expected.tobytes() or actual.info['duration'] != timing:
                raise ValueError('Preview changed pixels or timing')
    return content


def assemble(check):
    source = proof()
    save, png = SHARED['save'], SHARED['encoded_png']
    with Image.open(MASTER) as original:
        w, h = original.size
        poses = list(SHARED['extract'](original))
    with Image.open(ROOT / STAND) as file:
        standing = file.convert('RGBA')
    ground_box = standing.getchannel('A').getbbox()
    if standing.size != (SIZE, SIZE) or ground_box[3] != GROUND[1]:
        raise ValueError('Changed lantern spirit resting guide')
    scale = (GROUND[1]-ground_box[1]) / poses[-1][0].height
    atlas = Image.new('RGBA', (2*SIZE, 2*SIZE))
    frames, exports = [], []
    for idx, ((slug, step, delay, shift), (art, source_box)) in enumerate(zip(PHASES, poses, strict=True)):
        frame, bounds, opaque = place(art, scale, shift)
        col, row = idx % 2, idx // 2
        cell = (col*w//2, row*h//2, (col+1)*w//2, (row+1)*h//2)
        x, y = col*SIZE, row*SIZE
        atlas.paste(frame, (x, y))
        frames.append(frame)
        exports.append({**save(HERE / f'{slug}.png', png(frame), check), 'phase': step,
                        'groundAnchorXY': GROUND, 'previewDurationMs': delay, 'visualSwayXPx': shift,
                        'alphaBoundsLTRB': bounds, 'alpha96BoundsLTRB': opaque, 'sourceCellLTRB': cell,
                        'sourceBoundsLTRB': source_box, 'atlasRectXYWH': (x, y, SIZE, SIZE)})
    if len({entry['sha256'] for entry in exports}) != len(PHASES):
        raise ValueError('Each nudge phase must be distinct')
    right_edges = [entry['alpha96BoundsLTRB'][2] for entry in exports]
    if right_edges[1] < max(right_edges[0], right_edges[2], right_edges[3])+12:
        raise ValueError('Forward nudge does not visibly extend beyond the other poses')
    atlas_path = HERE / 'bump-atlas.png'
    atlas_info = save(atlas_path, png(atlas), check)
    with Image.open(atlas_path) as decoded:
        for frame, entry in zip(frames, exports, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != frame.tobytes():
                raise ValueError('The atlas does not slice back to the individual PNGs')
    manifest = {
        'schemaVersion': 1, 'displayName': '团子灯灵', 'motion': 'contact-nudge',
        'view': 'front-slightly-screen-right', 'style': 'original Daoist chibi Spring Festival',
        'artUse': {'condition': 'existing close-range monster hit', 'boss': False, 'rootMovementFromAsset': False},
        'canvasWH': (SIZE, SIZE), 'groundAnchorXY': GROUND, 'groundAnchorOrigin': 'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft': (GROUND[0]/SIZE, (SIZE-GROUND[1])/SIZE), 'commonSourceScale': scale,
        'source': source, 'buildDependencies': [SHARED['read_record'](SHARED_PATH)], 'frames': exports,
        'atlas': {**atlas_info, 'size': (2*SIZE, 2*SIZE)},
        'preview': {'contact': save(HERE / 'bump-contact.png', contact(standing, frames), check),
                    'animation': save(HERE / 'bump-preview.apng', motion(frames), check),
                    'durationMs': sum(phase[2] for phase in PHASES), 'playCount': 1,
                    'seamInputs': [SHARED['read_record'](ROOT / STAND)]},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    save(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2)+'\n').encode(), check)
    print('4 grounded 384px RGBA phases, exact 768x768 atlas and 410 ms one-shot APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    assemble(parser.parse_args().check)
