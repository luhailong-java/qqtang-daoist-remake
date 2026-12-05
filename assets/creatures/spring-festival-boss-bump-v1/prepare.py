"""Export and replay the bronze lantern beast's four close-contact poses."""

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
STAND = 'assets/creatures/spring-festival-v1/boss.png'
WALK_CONTACT = 'assets/creatures/spring-festival-boss-movement-v1/walk-01.png'
HIT_RECOIL = 'assets/creatures/spring-festival-boss-hit-v1/hit-02.png'
PHASES = (
    ('bump-01', 'Brace', 150, -11, 'master-v1.png', (0, 0, 887, 429)),
    ('bump-02', 'Forward shove', 90, -9, 'reach-master-v1.png', (0, 0, 1254, 1254)),
    ('bump-03', 'Withdraw', 100, -3, 'master-v1.png', (0, 429, 887, 887)),
    ('bump-04', 'Settle', 120, 0, 'master-v1.png', (887, 429, 1774, 887)),
)


def read_entry(path):
    return WALK['read_entry'](path)


def save(name, content, check):
    path = HERE / name
    if check and path.read_bytes() != content:
        raise ValueError(f'Replay differs: {name}')
    if not check:
        path.write_bytes(content)
    return WALK['fingerprint'](path, content)


def evidence(name, expected):
    master = HERE / name
    sidecar = HERE / (name + '.generation.json')
    source, record = read_entry(master), json.loads(sidecar.read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != source['sha256']:
        raise ValueError(f'Raw master differs from its generation record: {name}')
    for row in (record['prompt'], record['submission'], record['returnedMetadata'], *record['references']):
        if read_entry(ROOT / row['file'])['sha256'] != row['sha256']:
            raise ValueError(f'Changed generation evidence: {row["file"]}')
    submitted = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    if not submitted['transparent_background']:
        raise ValueError(f'Require transparent generation for {name}')
    inputs = []
    for path, row, file in zip(submitted['referenced_image_paths'], record['references'], expected, strict=True):
        if row['file'] != file or not path.replace('\\', '/').endswith('/' + file):
            raise ValueError(f'Incorrect image input for {name}: {path}')
        inputs.append({**row, 'actualInputAbsolutePath': path})
    return {'master': source, 'generationRecord': read_entry(sidecar), 'actualInputs': inputs}


def extract(name, rect):
    with Image.open(HERE / name) as source:
        if source.mode != 'RGBA' or source.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Master is missing genuine alpha: {name}')
        cell = source.crop(rect)
    alpha = cell.getchannel('A').point(lambda n: n if n >= WALK['ALPHA_FLOOR'] else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 8:
        raise ValueError(f'Painted outline touches the selected crop in {name}: {rect}')
    cell.putalpha(alpha)
    x, y = rect[:2]
    left, top, right, bottom = bounds
    return cell.crop(bounds), (left+x, top+y, right+x, bottom+y)


def previews(frames, standing):
    sheet = Image.new('RGBA', (784, 274), '#183a32')
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((0, 161, 783, 273), fill='#f3e0b4')
    font = ImageFont.load_default(size=13)
    labels = ('Stand reference', *(phase[1] for phase in PHASES))
    for i, (art, label) in enumerate(zip((standing, *frames), labels, strict=True)):
        x = 13 + i * 153
        draw.text((x, 12), label, fill='#f6e8c6', font=font)
        for side, y, color in ((122, 30, '#637f73'), (64, 183, '#b3a47d')):
            line = y + round(GROUND[1] * side / SIZE)
            draw.line((x, line, x + side, line), fill=color)
            sheet.alpha_composite(art.resize((side, side), RESAMPLE), (x, y))
    animation = [frame.resize((160, 160), RESAMPLE) for frame in frames]
    durations = [phase[2] for phase in PHASES]
    buffer = BytesIO()
    animation[0].save(buffer, 'PNG', save_all=True, append_images=animation[1:],
                      duration=durations, loop=1, disposal=0, blend=0, optimize=True)
    raw = buffer.getvalue()
    with Image.open(BytesIO(raw)) as image:
        if image.n_frames != len(animation) or image.info['loop'] != 1:
            raise ValueError('Preview must play the four poses once')
        for decoded, expected, duration in zip(ImageSequence.Iterator(image), animation, durations, strict=True):
            if decoded.convert('RGBA').tobytes() != expected.tobytes() or decoded.info['duration'] != duration:
                raise ValueError('Wrong APNG frame pixels or preview timing')
    return WALK['png'](sheet.convert('RGB')), raw


def build(check):
    generation = (
        evidence('master-v1.png', (STAND, WALK_CONTACT, HIT_RECOIL)),
        evidence('reach-master-v1.png', (STAND, WALK_CONTACT, (HERE/'master-v1.png').relative_to(ROOT).as_posix())),
    )
    with Image.open(ROOT / STAND) as image:
        standing = image.convert('RGBA')
    box = standing.getchannel('A').getbbox()
    if standing.size != (SIZE, SIZE) or box[3] != GROUND[1]:
        raise ValueError('The original bronze lantern boss standing frame was changed')
    source_poses = [extract(phase[4], phase[5]) for phase in PHASES]
    height = GROUND[1] - box[1]
    stand_scale = height / source_poses[-1][0].height
    scale = min(stand_scale, 351 / max(source_poses[i][0].width for i in (0, 2, 3)))
    center = WALK['core_x'](standing)
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    frames, exports = [], []
    for i, ((name, phase, ms, sway, source_name, rect), (pose, source_bounds)) in enumerate(zip(PHASES, source_poses, strict=True)):
        factor = min((height-22)/pose.height, 344/pose.width) if i == 1 else scale
        frame, bounds = WALK['register'](pose, factor, center + sway)
        x, y = (i % 2) * SIZE, (i // 2) * SIZE
        atlas.paste(frame, (x, y))
        frames.append(frame)
        exported = save(name + '.png', WALK['png'](frame), check)
        exports.append({**exported, 'phase':phase, 'previewDurationMs':ms, 'atlasRectXYWH':(x,y,SIZE,SIZE),
                        'sourceImage':read_entry(HERE/source_name), 'sourceCellLTRB':rect, 'sourceBoundsLTRB':source_bounds,
                        'alphaBoundsLTRB':bounds, 'groundAnchorXY':GROUND, 'sourceScale':factor, 'bodySwayPx':sway})
    if len({row['sha256'] for row in exports})!=len(PHASES):
        raise ValueError('Expected four distinct painted frames')
    atlas_bytes = WALK['png'](atlas)
    with Image.open(BytesIO(atlas_bytes)) as sheet:
        for frame, entry in zip(frames, exports, strict=True):
            x,y,w,h = entry['atlasRectXYWH']
            if sheet.crop((x,y,x+w,y+h)).tobytes() != frame.tobytes():
                raise ValueError('The encoded atlas does not reproduce its four transparent slices')
    contact, motion = previews(frames, standing)
    report = {
        'schemaVersion':1, 'displayName':'盘龙铜灯兽', 'motion':'contact-bump',
        'view':'front-three-quarter-facing-screen-left', 'rawGenerationRecords':generation,
        'buildDependencies':[read_entry(WALK_SCRIPT)], 'canvasWH':(SIZE,SIZE), 'alphaExtrema':(0,255),
        'groundAnchorXY':GROUND, 'groundAnchorOrigin':'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft':(GROUND[0]/SIZE,(SIZE-GROUND[1])/SIZE),
        'previewPlaybackMode':'one-shot', 'previewDurationMs':sum(phase[2] for phase in PHASES),
        'exports':exports, 'atlas':{**save('bump-atlas.png',atlas_bytes,check),'size':(2*SIZE,2*SIZE)},
        'preview':save('bump-contact.png',contact,check), 'animatedPreview':save('bump-preview.apng',motion,check),
        'userVisualAccepted':False, 'runtimeVerified':False,
    }
    save('manifest.json',(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode(),check)
    print('4 distinct boss bump frames, 384x384 genuine RGBA, baseline y=361, exact 768x768 atlas and 460 ms APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
