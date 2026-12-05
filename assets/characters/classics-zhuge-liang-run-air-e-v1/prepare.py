"""Prepare the two genuine airborne east poses and the four-phase run cycle."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN_DIR = ROOT / 'assets/characters/classics-zhuge-liang-run-v1'
MOTION_REFS = ROOT / 'assets/characters/classics-zhao-yun-e-w-air-phases-v1'
SIZE = 256
GROUND = (128, 224)
APNG_DURATION_MS = (90, 70, 90, 70)
PREVIEW_SIZES = (24, 40, 64)
LANCZOS = Image.Resampling.LANCZOS


def identify(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path.read_bytes()).hexdigest()}


def store(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return identify(path)


def store_png(path, image, check):
    out = BytesIO()
    image.save(out, 'PNG', optimize=True)
    return {**store(path, out.getvalue(), check), 'mode': image.mode, 'size': list(image.size)}


def read_raw(phase, version):
    raw = HERE / f'air-{phase}-master-{version}.png'
    receipt_file = raw.with_name(raw.name + '.generation.json')
    receipt = json.loads(receipt_file.read_bytes())
    original = identify(raw)
    if receipt['route'] != 'builtin' or receipt['sha256'] != original['sha256']:
        raise ValueError(f'Generation receipt differs from {raw.name}')
    endpoint_order = (1, 2) if phase == 'a' else (2, 1)
    refs = [*(RUN_DIR / f'run-e-{index:02}.png' for index in endpoint_order), MOTION_REFS / f'e-air-{phase}.png']
    if [entry['file'] for entry in receipt['references']][:3] != [path.relative_to(ROOT).as_posix() for path in refs]:
        raise ValueError('Unverified input ordering or incorrect direction reference')
    for item in (receipt['prompt'], receipt['submission'], receipt['returnedMetadata'], *receipt['references']):
        if identify(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed input, call or source file: {item["file"]}')
    with Image.open(raw) as original_image:
        if original_image.mode != 'RGBA' or original_image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('The raw image must have true RGBA')
        image = original_image.copy()
    return image, {**original, 'size': list(image.size), 'actualInputs': receipt['references'],
                   'receipt': identify(receipt_file)}


def transform_art(source, audit):
    alpha = source.getchannel('A').point(lambda value: value if value >= 8 else 0)
    bounds = alpha.getbbox()
    if bounds is None or min(bounds[0], bounds[1], source.width - bounds[2], source.height - bounds[3]) < 10:
        raise ValueError('Visible paint approaches a source border')
    source.putalpha(alpha)
    raw_anchor = audit['sourceGroundXY']
    scale = audit['sourceToFrameScale']

    def project(xy):
        return tuple(dst + round((src - origin) * scale)
                     for dst, src, origin in zip(GROUND, xy, raw_anchor, strict=True))

    start, stop = project(bounds[:2]), project(bounds[2:])
    if min(*start, SIZE - stop[0], SIZE - stop[1]) < 4:
        raise ValueError('Artwork approaches a sprite border')
    tile = source.crop(bounds).resize(tuple(b - a for a, b in zip(start, stop, strict=True)), LANCZOS)
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(tile, start)
    visible_alpha = frame.getchannel('A')
    if visible_alpha.getextrema() != (0, 255):
        raise ValueError('Sprite alpha range was lost')
    visible = visible_alpha.point(lambda value: value if value >= 24 else 0).getbbox()
    gap = GROUND[1] - (visible[3] - 1)
    if gap not in range(5, 15):
        raise ValueError(f'Foot clearance {gap} px is outside 5 to 14 px')
    landmarks = {}
    for name, xy in audit['sourceLandmarks'].items():
        if xy is None:
            landmarks[name] = None
            continue
        if alpha.getpixel(tuple(xy)) < 170:
            raise ValueError(f'Landmark is not within the painted region: {name} at {xy}')
        landmarks[name] = project(xy)
    for name in ('nearRightSole', 'farLeftSole'):
        point = landmarks[name]
        if point is not None and point[1] >= GROUND[1] - 4:
            raise ValueError(f'An airborne sole is too close to the floor: {name}')
    return frame, bounds, visible, gap, landmarks


def atlas_two(frames):
    atlas = Image.new('RGBA', (2 * SIZE, SIZE))
    for index, frame in enumerate(frames):
        atlas.paste(frame, (index * SIZE, 0))
    for index, frame in enumerate(frames):
        if atlas.crop((index * SIZE, 0, (index + 1) * SIZE, SIZE)).tobytes() != frame.tobytes():
            raise ValueError(f'Atlas does not reproduce pose {index}')
    return atlas


def make_preview(cycle):
    sheet = Image.new('RGBA', (490, 350), '#f8eed6')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=13)
    labels = ('Land 01', 'Air A', 'Land 02', 'Air B')
    for i, label in enumerate(labels):
        draw.text((116 + i * 99, 18), label, fill='#224333', anchor='mm', font=font)
    for size_row, size in enumerate(PREVIEW_SIZES):
        top = 33 + 103 * size_row
        draw.text((10, top + 53), f'{size} px', fill='#224333', anchor='lm', font=font)
        for i, frame in enumerate(cycle):
            x = 71 + 99 * i
            draw.rectangle((x, top, x + 90, top + 98), fill='#ece9d4' if i % 2 == 0 else '#d7e4cb')
            line_y = top + 74
            draw.line((x, line_y, x + 90, line_y), fill='#8ca88a')
            sheet.alpha_composite(frame.resize((size, size), LANCZOS),
                                  (x + 45 - size // 2, line_y - round(size * GROUND[1] / SIZE)))
    return sheet.convert('RGB')


def write_cycle(cycle, check):
    out = BytesIO()
    cycle[0].save(out, 'PNG', save_all=True, append_images=cycle[1:], duration=APNG_DURATION_MS,
                  disposal=[0] * len(cycle), blend=[0] * len(cycle), loop=0)
    data = out.getvalue()
    with Image.open(BytesIO(data)) as decoder:
        if decoder.n_frames != len(cycle) or decoder.info.get('loop') != 0:
            raise ValueError('The cycle did not retain all looping phases')
        for index, frame in enumerate(cycle):
            decoder.seek(index)
            if decoder.convert('RGBA').tobytes() != frame.tobytes():
                raise ValueError(f'Raster differs after APNG decoding in phase {index + 1}')
            if round(decoder.info['duration']) != APNG_DURATION_MS[index]:
                raise ValueError('The cycle lost the authored demonstration timing')
    return {**store(HERE / 'e-run-cycle.png', data, check),
            'format': 'APNG', 'size': [SIZE, SIZE], 'durationsMs': APNG_DURATION_MS,
            'phaseOrder': ['land-01', 'air-a', 'land-02', 'air-b'], 'loop': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    registration = HERE / 'registration.json'
    configuration = json.loads(registration.read_bytes())
    new_frames, frame_entries = [], []
    for index, phase in enumerate(('a', 'b')):
        audit = configuration[phase]
        source, proof = read_raw(phase, audit['masterVersion'])
        frame, bounds, visible, clearance, landmarks = transform_art(source, audit)
        new_frames.append(frame)
        frame_entries.append({**store_png(HERE / f'e-air-{phase}.png', frame, check),
                              'phase': f'air-{phase}', 'sourceImage': proof,
                              'sourceCropLTRB': bounds, 'sourceGroundXY': audit['sourceGroundXY'],
                              'sourceToFrameScale': audit['sourceToFrameScale'],
                              'visibleLTRBAtAlpha24': visible, 'airGapPxFromVisibleArt': clearance,
                              'visibleLandmarksTopLeftXY': landmarks,
                              'landmarkOffsetFromGroundXY': {k: [v[0] - GROUND[0], v[1] - GROUND[1]]
                                                             if v else None for k, v in landmarks.items()},
                              'appearanceReadback': audit['appearanceReadback'],
                              'atlasRectTopLeftXYWH': [index * SIZE, 0, SIZE, SIZE]})
    if new_frames[0].tobytes() == new_frames[1].tobytes():
        raise ValueError('Air A and B must be different original poses')
    atlas = store_png(HERE / 'e-air-atlas.png', atlas_two(new_frames), check)
    originals, seam_inputs = [], []
    for i in (1, 2):
        path = RUN_DIR / f'run-e-{i:02}.png'
        seam_inputs.append(identify(path))
        with Image.open(path) as pose:
            if pose.size != (SIZE, SIZE) or pose.mode != 'RGBA':
                raise ValueError(f'Unexpected endpoint geometry: {path}')
            originals.append(pose.copy())
    cycle = originals[0], new_frames[0], originals[1], new_frames[1]
    animation = write_cycle(cycle, check)
    preview = store_png(HERE / 'e-run-scale-preview.png', make_preview(cycle), check)
    manifest = {'schemaVersion': 1, 'identity': 'zhuge-liang', 'direction': 'e', 'state': 'run',
                'groundAnchorTopLeftPx': GROUND, 'pivotBottomLeftNormalized': [0.5, 0.125],
                'frames': frame_entries, 'atlas': atlas,
                'preview': {**preview, 'observationSizesPx': PREVIEW_SIZES, 'animation': animation,
                            'seamInputs': seam_inputs},
                'buildDependencies': [identify(Path(__file__).resolve()), identify(registration)],
                'externalToolDependencies': ['Python 3.10+', 'Pillow 10.1+'],
                'userVisualAccepted': False, 'liveTimingAssigned': False}
    store(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('Two transparent east air frames, atlas round-trip, foot clearance and pixel-identical APNG verified.')


if __name__ == '__main__':
    main()
