"""Export and verify Guan Yu's four original battle elimination stances."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTIONS = ('e', 'n', 'w', 's')
DIRECTION_NAMES = {'e': 'East / right', 'n': 'North / back', 'w': 'West / left', 's': 'South / front'}
SIZE = 256
GROUND = (128, 224)
LANCZOS = Image.Resampling.LANCZOS


def info(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path.read_bytes()).hexdigest()}


def store(path, content, check):
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(content)
    return info(path)


def store_png(path, image, check):
    out = BytesIO()
    image.save(out, 'PNG', optimize=True)
    return {**store(path, out.getvalue(), check), 'size': list(image.size), 'mode': image.mode}


def references(direction):
    return (f'assets/characters/classics-independent-battle-v1/guan-yu/{direction}.png',
            f'assets/characters/classics-hurt-directions-v1/guan-yu/hurt-{direction}.png')


def load_source(direction, version):
    raw = HERE / f'{direction}-master-{version}.png'
    proof_path = raw.with_name(raw.name + '.generation.json')
    proof = json.loads(proof_path.read_bytes())
    raw_info = info(raw)
    if proof['route'] != 'builtin' or proof['sha256'] != raw_info['sha256']:
        raise ValueError(f'Generation receipt differs from {raw.name}')
    inputs = proof['references']
    if [item['file'] for item in inputs] != list(references(direction)):
        raise ValueError(f'Expected the two matching direction inputs for {raw.name}')
    for item in (proof['prompt'], proof['submission'], proof['returnedMetadata'], *inputs):
        if info(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed generation input or evidence: {item["file"]}')
    return raw, {**raw_info, 'proof': info(proof_path), 'nativeSize': proof['nativeSize'], 'imageInputs': inputs}


def normalise(master, audit):
    origin = audit['sourceGroundXY']
    scale = audit['sourceToExportScale']
    with Image.open(master) as source:
        if source.mode != 'RGBA' or source.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Expected straight RGBA with clear and opaque pixels: {master.name}')
        image = source.copy()
    alpha = image.getchannel('A').point(lambda value: value if value >= 8 else 0)
    image.putalpha(alpha)
    left, top, right, bottom = bounds = alpha.getbbox()
    if min(left, top, image.width - right, image.height - bottom) < 12:
        raise ValueError(f'Source approaches the raw image edge: {master.name}')

    def transform(point):
        return tuple(dst + round((src - start) * scale) for src, start, dst in zip(point, origin, GROUND, strict=True))

    start = transform((left, top))
    edge = transform((right, bottom))
    if min(*start, SIZE - edge[0], SIZE - edge[1]) < 4:
        raise ValueError(f'Registration clips the frame: {master.name}, {start}, {edge}')
    frame = Image.new('RGBA', (SIZE, SIZE))
    tile = image.crop(bounds).resize(tuple(b - a for a, b in zip(start, edge, strict=True)), LANCZOS)
    frame.paste(tile, start)
    if frame.getchannel('A').getextrema() != (0, 255):
        raise ValueError(f'Lost alpha range in {master.name}')
    visible_landmarks = {}
    for kind, point in audit['sourceLandmarks'].items():
        if point is None:
            visible_landmarks[kind] = None
        else:
            if alpha.getpixel(tuple(point)) < 160:
                raise ValueError(f'{master.name} {kind} is not on visible art: {point}')
            visible_landmarks[kind] = transform(point)
    if abs(visible_landmarks['supportBoot'][1] - GROUND[1]) > 15:
        raise ValueError(f'Support boot is above the contact zone: {master.name}')
    return frame, bounds, visible_landmarks


def load_preview_inputs(direction):
    for name in references(direction):
        with Image.open(ROOT / name) as source:
            if source.size != (SIZE, SIZE):
                raise ValueError(f'Unexpected comparison geometry: {name}')
            yield source.convert('RGBA')


def atlas_and_verify(frames):
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    for i, frame in enumerate(frames):
        x, y = (i % 2) * SIZE, (i // 2) * SIZE
        atlas.paste(frame, (x, y))
    for i, frame in enumerate(frames):
        x, y = (i % 2) * SIZE, (i // 2) * SIZE
        cell = atlas.crop((x, y, x + SIZE, y + SIZE))
        if cell.tobytes() != frame.tobytes():
            raise ValueError(f'Atlas round-trip differs for {DIRECTIONS[i]}')
    return atlas


def make_preview(frames):
    plate = Image.new('RGBA', (552, 692), '#f9ecd2')
    draw = ImageDraw.Draw(plate)
    font = ImageFont.load_default(size=13)
    for column, text in enumerate(('Existing stance', 'Existing hurt', 'New elimination')):
        draw.text((157 + 152 * column, 20), text, fill='#24483b', font=font, anchor='mm')
    for row, (direction, new) in enumerate(zip(DIRECTIONS, frames, strict=True)):
        top = 33 + row * 164
        draw.text((12, top + 80), DIRECTION_NAMES[direction], fill='#24483b', font=font, anchor='lm')
        for column, sprite in enumerate((*load_preview_inputs(direction), new)):
            x = 86 + column * 152
            draw.rectangle((x, top, x + 141, top + 151), fill='#e6e2cf' if column < 2 else '#d5e3ca')
            draw.line((x, top + 123, x + 141, top + 123), fill='#9caf8b', width=1)
            plate.alpha_composite(sprite.resize((140, 140), LANCZOS), (x + 1, top))
    return plate.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    audit_path = HERE / 'registration.json'
    audits = json.loads(audit_path.read_bytes())
    frames, outputs = [], []
    for index, direction in enumerate(DIRECTIONS):
        audit = audits[direction]
        raw, source = load_source(direction, audit['masterVersion'])
        frame, crop, landmarks = normalise(raw, audit)
        frames.append(frame)
        item = store_png(HERE / f'eliminated-{direction}.png', frame, check)
        outputs.append({**item, 'direction': direction, 'directionMeaning': DIRECTION_NAMES[direction],
                        'state': 'eliminated', 'sourceImage': source, 'sourceCropLTRB': crop,
                        'sourceGroundXY': audit['sourceGroundXY'], 'sourceToExportScale': audit['sourceToExportScale'],
                        'atlasRectTopLeftXYWH': [(index % 2) * SIZE, (index // 2) * SIZE, SIZE, SIZE],
                        'contentLTRB': frame.getchannel('A').getbbox(), 'alphaExtrema': [0, 255],
                        'visibleLandmarksTopLeftXY': landmarks, 'appearanceReadback': audit['appearanceReadback']})
    atlas = store_png(HERE / 'eliminated-atlas.png', atlas_and_verify(frames), check)
    preview = store_png(HERE / 'directions-preview.png', make_preview(frames), check)
    seam_inputs = [info(ROOT / path) for direction in DIRECTIONS for path in references(direction)]
    payload = {'schemaVersion': 1, 'identity': 'guan-yu', 'state': 'eliminated', 'groundAnchorTopLeftPx': GROUND,
               'pivotBottomLeftNormalized': [0.5, 0.125], 'registration': info(audit_path),
               'atlas': atlas, 'frames': outputs, 'preview': {**preview, 'seamInputs': seam_inputs},
               'userVisualAccepted': False, 'liveTimingAssigned': False}
    store(HERE / 'manifest.json', (json.dumps(payload, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('Four 256 x 256 RGBA stances, 512 x 512 atlas round-trip, registration, sources, and direction preview passed.')


if __name__ == '__main__':
    main()
