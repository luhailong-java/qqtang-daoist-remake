"""Export and replay the four grounded lantern-spirit walk frames."""

import argparse
import hashlib
import io
import json
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIZE = 384
GROUND = (192, 361)
ALPHA_FLOOR = 4
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('walk-01', 'Left contact', 120),
    ('walk-02', 'Right passes', 100),
    ('walk-03', 'Right contact', 120),
    ('walk-04', 'Left passes', 100),
)
REFERENCES = {
    'assets/creatures/spring-festival-v1/normal.png': '沿用原站姿的朝向、体积、画布和地面位置',
    'assets/creatures/spring-festival-v1/normal/master-v1.png': '保持团子灯灵的釉玉冠珠、朱砂绢壳与暖金纹饰',
}


def file_record(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def read_record(path):
    return file_record(path, path.read_bytes())


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs for {path.name}')
    else:
        path.write_bytes(data)
    return file_record(path, data)


def encoded_png(image):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return buffer.getvalue()


def master_evidence():
    master = HERE / 'master-v1.png'
    evidence_file = HERE / 'master-v1.png.generation.json'
    evidence = json.loads(evidence_file.read_bytes())
    source = read_record(master)
    if evidence['sha256'] != source['sha256'] or evidence['route'] != 'builtin':
        raise ValueError('The master must match its original generation record')
    for item in (evidence['prompt'], evidence['submission'], evidence['returnedMetadata'], *evidence['references']):
        if read_record(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed generation evidence: {item["file"]}')
    submission = json.loads((ROOT / evidence['submission']['file']).read_bytes())['input']
    actual = submission['referenced_image_paths']
    refs = []
    for (file, purpose), path, record in zip(REFERENCES.items(), actual, evidence['references'], strict=True):
        if not path.replace('\\', '/').endswith('/' + file) or record['file'] != file:
            raise ValueError(f'Wrong image attached for {file}')
        refs.append({**record, 'actualInputAbsolutePath': path, 'purpose': purpose})
    if not submission['transparent_background']:
        raise ValueError('Expected a transparent generation submission')
    return master, source, read_record(evidence_file), refs


def extract(master):
    if master.mode != 'RGBA' or master.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Expected a genuinely transparent RGBA master')
    width, height = master.size
    for index, (name, _, _) in enumerate(PHASES):
        column, row = index % 2, index // 2
        left, top, right, bottom = column * width // 2, row * height // 2, (column + 1) * width // 2, (row + 1) * height // 2
        cell = master.crop((left, top, right, bottom))
        alpha = cell.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0)
        bounds = alpha.getbbox()
        if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 6:
            raise ValueError(f'Unclear source cell edge for {name}')
        cell.putalpha(alpha)
        source_box = (left + bounds[0], top + bounds[1], left + bounds[2], top + bounds[3])
        yield cell.crop(bounds), source_box


def body_center(alpha):
    # Rows near the middle of the body avoid the crown, arms, and moving feet.
    opaque = alpha.point(lambda value: 255 if value >= 96 else 0)
    centers = []
    for percent in (43, 48, 53):
        y = round((opaque.height - 1) * percent / 100)
        row = opaque.crop((0, y, opaque.width, y + 1)).getbbox()
        if not row:
            raise ValueError('Unable to locate painted body center')
        centers.append((row[0] + row[2]) / 2)
    return median(centers)


def place(crop, scale):
    art = crop.resize((round(crop.width * scale), round(crop.height * scale)), RESAMPLE)
    x, y = round(GROUND[0] - body_center(art.getchannel('A'))), GROUND[1] - art.height
    canvas = Image.new('RGBA', (SIZE, SIZE))
    canvas.alpha_composite(art, (x, y))
    alpha = canvas.getchannel('A')
    bounds = alpha.getbbox()
    if alpha.getextrema() != (0, 255) or bounds[3] != GROUND[1]:
        raise ValueError('Frame alpha or the bottom-exclusive ground line changed')
    if min(bounds[0], bounds[1], SIZE - bounds[2], SIZE - bounds[3]) < 8:
        raise ValueError('Export art is too close to the frame edge')
    if alpha.point(lambda value: 255 if value >= 96 else 0).getbbox()[3] < GROUND[1] - 3:
        raise ValueError('Only a faint alpha fringe reaches the ground')
    return canvas, bounds


def contact_sheet(frames, stand):
    canvas = Image.new('RGBA', (784, 294), '#183a32')
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 170, 783, 293), fill='#f3e0b4')
    font = ImageFont.load_default(size=13)
    entries = [('Stand reference', stand), *[(label, frame) for (_, label, _), frame in zip(PHASES, frames, strict=True)]]
    for index, (label, sprite) in enumerate(entries):
        x = 12 + 154 * index
        draw.text((x, 14), label, fill='#f6e8c6', font=font)
        for side, y, color in ((122, 33, '#496359'), (64, 202, '#c9b48a')):
            line_y = y + round(side * GROUND[1] / SIZE)
            draw.line((x + 3, line_y, x + side - 3, line_y), fill=color)
            canvas.alpha_composite(sprite.resize((side, side), RESAMPLE), (x, y))
    return canvas.convert('RGB')


def loop(frames):
    preview = [frame.resize((160, 160), RESAMPLE) for frame in frames]
    durations = [row[2] for row in PHASES]
    buffer = io.BytesIO()
    preview[0].save(buffer, format='PNG', save_all=True, append_images=preview[1:],
                    duration=durations, loop=0, disposal=0, blend=0, optimize=True)
    data = buffer.getvalue()
    with Image.open(io.BytesIO(data)) as animation:
        for index, frame in enumerate(ImageSequence.Iterator(animation)):
            if frame.convert('RGBA').tobytes() != preview[index].tobytes() or frame.info['duration'] != durations[index]:
                raise ValueError(f'Wrong animation frame or timing at {index}')
        if animation.n_frames != len(PHASES) or animation.info['loop'] != 0:
            raise ValueError('The walk preview must contain all four unique looping frames')
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()

    master, source, generation, refs = master_evidence()
    with Image.open(master) as image:
        poses = list(extract(image))
    scale = min(1.0, 327 / max(art.height for art, _ in poses), 303 / max(art.width for art, _ in poses))
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    frames, exports = [], []
    for index, ((name, label, duration), (crop, source_box)) in enumerate(zip(PHASES, poses, strict=True)):
        image, art_box = place(crop, scale)
        atlas_xy = ((index % 2) * SIZE, (index // 2) * SIZE)
        atlas.paste(image, atlas_xy)
        exported = save(HERE / f'{name}.png', encoded_png(image), args.check)
        frames.append(image)
        exports.append({**exported, 'phase': label, 'durationMs': duration, 'atlasRectXYWH': [*atlas_xy, SIZE, SIZE],
                        'sourceBoundsLTRB': source_box, 'alphaBoundsLTRB': art_box, 'groundAnchorXY': GROUND})

    if len({row['sha256'] for row in exports}) != len(PHASES):
        raise ValueError('The walk phase images must be distinct')
    atlas_data = encoded_png(atlas)
    with Image.open(io.BytesIO(atlas_data)) as decoded:
        for frame, entry in zip(frames, exports, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + w, y + h)).tobytes() != frame.tobytes():
                raise ValueError('Atlas tile and frame disagree')

    with Image.open(ROOT / refs[0]['file']) as reference:
        sheet = encoded_png(contact_sheet(frames, reference.convert('RGBA')))
    manifest = {
        'schemaVersion': 1, 'displayName': '团子灯灵', 'motion': 'walk', 'view': 'front-three-quarter-facing-screen-right',
        'sourceImage': source, 'generationRecord': generation, 'actualReferences': refs,
        'canvasWH': [SIZE, SIZE], 'groundAnchorXY': GROUND, 'groundAnchorOrigin': 'top-left, bottom boundary exclusive',
        'normalizedPivotBottomLeft': [GROUND[0] / SIZE, (SIZE - GROUND[1]) / SIZE], 'alphaExtrema': [0, 255],
        'sourceScale': scale, 'exports': exports,
        'atlas': {**save(HERE / 'walk-atlas.png', atlas_data, args.check), 'size': [2 * SIZE, 2 * SIZE]},
        'preview': save(HERE / 'walk-contact.png', sheet, args.check),
        'loopPreview': save(HERE / 'walk-preview.apng', loop(frames), args.check),
        'suggestedCycleDurationMs': sum(row[2] for row in PHASES), 'userVisualAccepted': False,
        'runtimeVerified': False,
    }
    save(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.check)
    print('4 distinct 384x384 RGBA walk frames, shared baseline, exact atlas replay, and 440 ms animated preview')


if __name__ == '__main__':
    main()
