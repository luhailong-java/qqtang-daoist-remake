"""Prepare transparent two-phase running sprites and visual checks for Zhuge Liang."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTIONS = ('e', 'n', 'w', 's')
NAMES = {'e': 'East / right', 'n': 'North / back', 'w': 'West / left', 's': 'South / front'}
SIZE = 256
FLOOR = (128, 224)
SCALE_CHECKS = (24, 40, 64)
PREVIEW_DURATION_MS = (110, 110)
LANCZOS = Image.Resampling.LANCZOS


def file_record(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path.read_bytes()).hexdigest()}


def save_bytes(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Regenerated file differs: {path.name}')
    else:
        path.write_bytes(data)
    return file_record(path)


def save_png(path, image, check):
    buffer = BytesIO()
    image.save(buffer, 'PNG', optimize=True)
    return {**save_bytes(path, buffer.getvalue(), check), 'size': list(image.size), 'mode': image.mode}


def expected_references(direction):
    return [f'assets/characters/classics-zhuge-liang-stand-directions-v1/{direction}.png',
            f'assets/characters/classics-independent-run-v2/zhao-yun/{direction}.png']


def load_sheet(direction, version, separate_phase=None):
    suffix = f'-{separate_phase:02}' if separate_phase else ''
    raw = HERE / f'{direction}{suffix}-master-{version}.png'
    proof_file = raw.with_name(raw.name + '.generation.json')
    proof = json.loads(proof_file.read_bytes())
    original = file_record(raw)
    if proof['route'] != 'builtin' or proof['sha256'] != original['sha256']:
        raise ValueError(f'Generation receipt differs from {raw.name}')
    if [item['file'] for item in proof['references']][:2] != expected_references(direction):
        raise ValueError(f'The first two inputs are not the actual matching direction references: {raw.name}')
    for item in (proof['prompt'], proof['submission'], proof['returnedMetadata'], *proof['references']):
        if file_record(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed reference or source: {item["file"]}')
    with Image.open(raw) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'{raw.name} must have true RGBA alpha')
        image.load()
    return image, {**original, 'size': proof['nativeSize'],
                   'receipt': file_record(proof_file), 'imageInputs': proof['references']}


def prepare_frame(image, cell, audit):
    patch = image.crop(cell)
    alpha = patch.getchannel('A').point(lambda value: value if value >= 8 else 0)
    bounds = alpha.getbbox()
    if bounds is None or min(bounds[0], bounds[1], patch.width - bounds[2], patch.height - bounds[3]) < 8:
        raise ValueError('Visible paint crosses the margin of a run pose cell')
    patch.putalpha(alpha)
    body_origin = audit['sourceGroundXY']
    scale = audit['sourceToExportScale']

    def convert(point):
        return tuple(target + round((source - origin) * scale)
                     for source, origin, target in zip(point, body_origin, FLOOR, strict=True))

    start = convert((bounds[0] + cell[0], bounds[1] + cell[1]))
    end = convert((bounds[2] + cell[0], bounds[3] + cell[1]))
    if min(*start, SIZE - end[0], SIZE - end[1]) < 4:
        raise ValueError(f'Artwork approaches the frame boundary: {start} to {end}')
    trimmed = patch.crop(bounds).resize((end[0] - start[0], end[1] - start[1]), LANCZOS)
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(trimmed, start)
    if frame.getchannel('A').getextrema() != (0, 255):
        raise ValueError('The export lost its alpha range')
    points = {}
    for name, source in audit['sourceLandmarks'].items():
        if source is None:
            points[name] = None
            continue
        if alpha.getpixel((source[0] - cell[0], source[1] - cell[1])) < 160:
            raise ValueError(f'{name} is not visibly within this pose: {source}')
        points[name] = convert(source)
    if abs(points['plantedSole'][1] - FLOOR[1]) > 6:
        raise ValueError(f'The planted boot is misaligned: {points["plantedSole"]}')
    if points['raisedSole'] and points['raisedSole'][1] > FLOOR[1] - 5:
        raise ValueError(f'The raised boot is indistinct from the planted one: {points["raisedSole"]}')
    return frame, points, [bounds[0] + cell[0], bounds[1] + cell[1], bounds[2] + cell[0], bounds[3] + cell[1]]


def make_atlas(frames):
    atlas = Image.new('RGBA', (2 * SIZE, 4 * SIZE))
    for index, image in enumerate(frames):
        atlas.paste(image, (index % 2 * SIZE, index // 2 * SIZE))
    for index, frame in enumerate(frames):
        x, y = index % 2 * SIZE, index // 2 * SIZE
        if atlas.crop((x, y, x + SIZE, y + SIZE)).tobytes() != frame.tobytes():
            raise ValueError(f'Atlas round-trip differs at frame {index}')
    return atlas


def make_comparison(groups):
    sheet = Image.new('RGBA', (598, 508), '#faefd7')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=13)
    for column, size in enumerate(SCALE_CHECKS):
        draw.text((173 + column * 166, 17), f'{size} px', fill='#234538', font=font, anchor='mm')
    for row, (direction, pair) in enumerate(groups.items()):
        top = 34 + row * 118
        draw.text((10, top + 55), NAMES[direction], fill='#234538', font=font, anchor='lm')
        stand_path = ROOT / expected_references(direction)[0]
        with Image.open(stand_path) as stand:
            if stand.size != (SIZE, SIZE):
                raise ValueError(f'Unexpected preview source size: {stand_path}')
            sprites = (stand.convert('RGBA'), *pair)
        for column, size in enumerate(SCALE_CHECKS):
            x = 90 + column * 166
            draw.rectangle((x, top, x + 159, top + 108), fill='#e8e7d3' if row % 2 else '#dce5d0')
            centers = (x + 27, x + 78, x + 132)
            line_y = top + 76
            draw.line((x, line_y, x + 159, line_y), fill='#8ca38c')
            for center, sprite, text in zip(centers, sprites, ('Stand', '01', '02'), strict=True):
                sheet.alpha_composite(sprite.resize((size, size), LANCZOS),
                                      (center - size // 2, line_y - round(size * FLOOR[1] / SIZE)))
                draw.text((center, top + 92), text, fill='#234538', font=font, anchor='mm')
    return sheet.convert('RGB')


def save_loop(direction, pair, check):
    motion = []
    for pose in pair:
        image = Image.new('RGBA', (SIZE, SIZE), '#dce5d0')
        ImageDraw.Draw(image).line((16, FLOOR[1], SIZE - 16, FLOOR[1]), fill='#8ca38c')
        image.alpha_composite(pose)
        motion.append(image.convert('RGB'))
    data = BytesIO()
    motion[0].save(data, 'GIF', save_all=True, append_images=motion[1:], loop=0,
                   duration=PREVIEW_DURATION_MS, disposal=2, optimize=False)
    with Image.open(BytesIO(data.getvalue())) as gif:
        if gif.n_frames != 2:
            raise ValueError(f'Lost the second phase during export: {direction}')
    return {**save_bytes(HERE / f'{direction}-run-loop.gif', data.getvalue(), check),
            'direction': direction, 'previewDurationMs': PREVIEW_DURATION_MS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    registration = HERE / 'registration.json'
    audits = json.loads(registration.read_bytes())
    groups, outputs = {}, []
    for row, direction in enumerate(DIRECTIONS):
        direction_config = audits[direction]
        groups[direction] = []
        raw, source = load_sheet(direction, direction_config['masterVersion'])
        cut = direction_config['splitX']
        for phase, audit in enumerate(direction_config['phases'], start=1):
            if 'separateMasterVersion' in audit:
                image, record = load_sheet(direction, audit['separateMasterVersion'], phase)
                cell = (0, 0, image.width, image.height)
            else:
                image, record = raw, source
                cell = (0, 0, cut, raw.height) if phase == 1 else (cut, 0, raw.width, raw.height)
            frame, points, bounds = prepare_frame(image, cell, audit)
            groups[direction].append(frame)
            export = save_png(HERE / f'run-{direction}-{phase:02}.png', frame, check)
            outputs.append({**export, 'direction': direction, 'phase': phase,
                            'leadBoot': audit['leadBoot'], 'stanceArtReadback': audit['stanceArtReadback'],
                            'sourceImage': record, 'sourceCellLTRB': cell, 'sourceVisibleLTRB': bounds,
                            'sourceGroundXY': audit['sourceGroundXY'], 'sourceToExportScale': audit['sourceToExportScale'],
                            'landmarksFrameTopLeftXY': points,
                            'landmarkOffsetsFromGroundXY': {name: [point[0] - FLOOR[0], point[1] - FLOOR[1]]
                                                           if point else None for name, point in points.items()},
                            'atlasRectTopLeftXYWH': [(phase - 1) * SIZE, row * SIZE, SIZE, SIZE],
                            'visibleLTRB': frame.getchannel('A').getbbox(), 'alphaExtrema': [0, 255]})
        if groups[direction][0].tobytes() == groups[direction][1].tobytes():
            raise ValueError(f'Expected two distinct run sprites: {direction}')
    atlas = save_png(HERE / 'run-atlas.png', make_atlas([frame for pair in groups.values() for frame in pair]), check)
    comparison = save_png(HERE / 'run-scale-preview.png', make_comparison(groups), check)
    loops = [save_loop(direction, pair, check) for direction, pair in groups.items()]
    manifest = {'schemaVersion': 1, 'identity': 'zhuge-liang', 'state': 'run',
                'groundAnchorTopLeftPx': FLOOR, 'pivotBottomLeftNormalized': [0.5, 0.125],
                'frames': outputs, 'atlas': atlas,
                'preview': {**comparison, 'observationSizesPx': SCALE_CHECKS, 'animations': loops,
                            'seamInputs': [file_record(ROOT / expected_references(direction)[0]) for direction in DIRECTIONS]},
                'buildDependencies': [file_record(Path(__file__).resolve()), file_record(registration)],
                'externalToolDependencies': ['Python 3.10+', 'Pillow 10.1+'],
                'userVisualAccepted': False, 'liveTimingAssigned': False}
    save_bytes(HERE / 'manifest.json', (json.dumps(manifest, indent=2, ensure_ascii=False) + '\n').encode(), check)
    print('Eight RGBA run poses, 8-cell atlas round-trip, source registration and 24/40/64 px comparison verified.')


if __name__ == '__main__':
    main()
