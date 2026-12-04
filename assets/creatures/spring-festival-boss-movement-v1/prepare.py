"""Export and verify the Spring Festival bronze lantern boss walk cycle."""

import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIZE = 384
GROUND = (192, 361)
ALPHA_FLOOR = 8
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('walk-01', 'First contact', 145),
    ('walk-02', 'Opposite lifts', 135),
    ('walk-03', 'Opposite contact', 145),
    ('walk-04', 'First lifts', 135),
)
REFERENCES = {
    'assets/creatures/spring-festival-v1/boss.png': '固定画面左前三分之四视角、站姿体量和地面线',
    'assets/creatures/spring-festival-v1/boss/master-v1.png': '保留盘龙五官、玉角、朱砂绢腹、铜爪、云纹和红绳灯钮的原画质感',
}


def fingerprint(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def read_entry(path):
    return fingerprint(path, path.read_bytes())


def write_art(name, data, check):
    path = HERE / name
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {name}')
    else:
        path.write_bytes(data)
    return fingerprint(path, data)


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return buffer.getvalue()


def master_info():
    source = HERE / 'master-v1.png'
    record = HERE / 'master-v1.png.generation.json'
    evidence = json.loads(record.read_bytes())
    if evidence['route'] != 'builtin' or evidence['sha256'] != read_entry(source)['sha256']:
        raise ValueError('Master does not match the recorded builtin generation')
    for entry in (evidence['prompt'], evidence['submission'], evidence['returnedMetadata'], *evidence['references']):
        if read_entry(ROOT / entry['file'])['sha256'] != entry['sha256']:
            raise ValueError(f'Changed source or evidence: {entry["file"]}')
    submitted = json.loads((ROOT / evidence['submission']['file']).read_bytes())['input']
    if not submitted['transparent_background']:
        raise ValueError('The master requires genuine alpha')
    refs = []
    for path, entry, (file, purpose) in zip(submitted['referenced_image_paths'], evidence['references'], REFERENCES.items(), strict=True):
        if not path.replace('\\', '/').endswith('/' + file) or entry['file'] != file:
            raise ValueError(f'Unexpected attachment: {file}')
        refs.append({**entry, 'actualInputAbsolutePath': path, 'purpose': purpose})
    return source, read_entry(record), refs


def extract(master):
    if master.mode != 'RGBA' or master.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Master must contain both transparent and opaque pixels')
    w, h = master.size
    for index in range(4):
        i, j = index % 2, index // 2
        rect = (i * w // 2, j * h // 2, (i + 1) * w // 2, (j + 1) * h // 2)
        cell = master.crop(rect)
        alpha = cell.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0)
        box = alpha.getbbox()
        if not box or min(box[0], box[1], cell.width - box[2], cell.height - box[3]) < 8:
            raise ValueError(f'Frame {index + 1} reaches its quadrant boundary')
        cell.putalpha(alpha)
        yield cell.crop(box), (box[0] + rect[0], box[1] + rect[1], box[2] + rect[0], box[3] + rect[1])


def core_x(sprite):
    alpha = sprite.getchannel('A').point(lambda value: 255 if value >= 96 else 0)
    box = alpha.getbbox()
    centers = []
    for portion in (.50, .575, .65):
        y = box[1] + round((box[3] - box[1] - 1) * portion)
        row = alpha.crop((0, y, alpha.width, y + 1)).getbbox()
        centers.append((row[0] + row[2]) / 2)
    return median(centers)


def register(crop, scale, center):
    resized = crop.resize((round(crop.width * scale), round(crop.height * scale)), RESAMPLE)
    x, y = round(center - core_x(resized)), GROUND[1] - resized.height
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(resized, (x, y))
    alpha = frame.getchannel('A')
    box = alpha.getbbox()
    opaque = alpha.point(lambda value: 255 if value >= 96 else 0).getbbox()
    margins = (box[0], box[1], SIZE - box[2], SIZE - box[3])
    if alpha.getextrema() != (0, 255) or min(margins) < 8:
        raise ValueError('Output is clipped or misses required alpha')
    if box[3] != GROUND[1] or opaque[3] < GROUND[1] - 2:
        raise ValueError('Visible support misses the original ground line')
    if abs(core_x(frame) - center) > 2:
        raise ValueError('Lantern body shifted on its shared anchor')
    return frame, box


def previews(frames, stand):
    sheet = Image.new('RGBA', (784, 274), '#183a32')
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((0, 161, 783, 273), fill='#f3e0b4')
    font = ImageFont.load_default(size=13)
    labels = ['Stand reference', *(label for _, label, _ in PHASES)]
    for index, (art, label) in enumerate(zip([stand, *frames], labels, strict=True)):
        x = 13 + 153 * index
        draw.text((x, 12), label, fill='#f6e8c6', font=font)
        for side, y, line in ((122, 30, '#637f73'), (64, 183, '#b3a47d')):
            ground = y + round(GROUND[1] * side / SIZE)
            draw.line((x, ground, x + side, ground), fill=line)
            sheet.alpha_composite(art.resize((side, side), RESAMPLE), (x, y))

    playback = [frame.resize((160, 160), RESAMPLE) for frame in frames]
    durations = [duration for _, _, duration in PHASES]
    buffer = io.BytesIO()
    playback[0].save(buffer, format='PNG', save_all=True, append_images=playback[1:],
                     duration=durations, loop=0, disposal=0, blend=0, optimize=True)
    data = buffer.getvalue()
    with Image.open(io.BytesIO(data)) as verify:
        if verify.n_frames != len(playback) or verify.info['loop'] != 0:
            raise ValueError('APNG must contain all four phases in a loop')
        for frame, expected, duration in zip(ImageSequence.Iterator(verify), playback, durations, strict=True):
            if frame.convert('RGBA').tobytes() != expected.tobytes() or frame.info['duration'] != duration:
                raise ValueError('APNG pixels or preview timing differ')
    return png(sheet.convert('RGB')), data


def build(check):
    source, generation, refs = master_info()
    with Image.open(source) as master:
        poses = list(extract(master))
    with Image.open(ROOT / refs[0]['file']) as original:
        stand = original.convert('RGBA')
    minimum, ceiling = stand.getchannel('A').getbbox()[1::2]
    if stand.size != (SIZE, SIZE) or ceiling != GROUND[1]:
        raise ValueError('Current standing art does not match the anchored 384 px contract')
    scale = (ceiling - minimum) / max(art.height for art, _ in poses)
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    frames = []
    exports = []
    for idx, ((name, phase, duration), (pose, crop)) in enumerate(zip(PHASES, poses, strict=True)):
        frame, box = register(pose, scale, core_x(stand))
        x, y = (idx % 2) * SIZE, (idx // 2) * SIZE
        atlas.paste(frame, (x, y))
        frames.append(frame)
        entry = write_art(name + '.png', png(frame), check)
        exports.append({**entry, 'phase': phase, 'previewDurationMs': duration, 'atlasRectXYWH': (x, y, SIZE, SIZE),
                        'sourceBoundsLTRB': crop, 'alphaBoundsLTRB': box, 'groundAnchorXY': GROUND})
    if len({entry['sha256'] for entry in exports}) != len(PHASES):
        raise ValueError('The gait has duplicate frames')
    atlas_bytes = png(atlas)
    with Image.open(io.BytesIO(atlas_bytes)) as decoded:
        for frame, entry in zip(frames, exports, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + w, y + h)).tobytes() != frame.tobytes():
                raise ValueError('Atlas crop does not exactly match its individual sprite')
    contact, motion = previews(frames, stand)
    report = {
        'schemaVersion': 1, 'displayName': '盘龙铜灯兽', 'motion': 'walk', 'view': 'front-three-quarter-facing-screen-left',
        'sourceImage': read_entry(source), 'generationRecord': generation, 'actualReferences': refs,
        'canvasWH': [SIZE, SIZE], 'groundAnchorXY': GROUND, 'groundAnchorOrigin': 'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft': [GROUND[0] / SIZE, (SIZE - GROUND[1]) / SIZE],
        'sourceScale': scale, 'sourceAlphaFloor': ALPHA_FLOOR, 'exports': exports,
        'atlas': {**write_art('walk-atlas.png', atlas_bytes, check), 'size': [2 * SIZE, 2 * SIZE]},
        'preview': write_art('walk-contact.png', contact, check), 'loopPreview': write_art('walk-preview.apng', motion, check),
        'previewCycleDurationMs': sum(duration for _, _, duration in PHASES),
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    write_art('manifest.json', (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('4 distinct 384x384 RGBA boss walk frames, ground y=361, exact atlas crop replay and 560 ms APNG loop')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
