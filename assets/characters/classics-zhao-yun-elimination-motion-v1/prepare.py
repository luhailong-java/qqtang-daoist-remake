"""Export Zhao Yun's four elimination in-betweens and check their three-pose seams."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PATH = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_PATH))
STANDING = HERE.parent / 'classics-independent-battle-v1' / 'zhao-yun'
ENDING = HERE.parent / 'classics-zhao-yun-eliminated-v1'
SIZE, PIVOT = SHARED['SIZE'], SHARED['ANCHOR']
SCALE = 0.282
PREVIEW_MS = (90, 125, 260)
RESAMPLE = Image.Resampling.LANCZOS
PROOF_POINTS = ('spearGrip', 'spearButt', 'plantedBoot', 'rearToe')
SOURCES = (('master-v1.png', ('e', 'n')), ('master-ws-v1.png', ('w', 's')))
REGISTRATION = {
    'e': ((509, 755), ((354, 473), (360, 750), (594, 744), (321, 736))),
    'n': ((407, 751), ((554, 488), (553, 749), (452, 743), (300, 747))),
    'w': ((491, 737), ((356, 496), (362, 732), (459, 730), (594, 724))),
    's': ((448, 737), ((299, 495), (300, 732), (520, 731), (390, 727))),
}
SEMANTICS = ('E / Screen right', 'N / Back', 'W / Screen left', 'S / Front')


def hash_entry(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](path.read_bytes())}


def inputs(direction):
    return STANDING / f'{direction}.png', ENDING / f'eliminated-{direction}.png'


def proof_for(master, directions):
    sidecar = master.with_name(master.name + '.generation.json')
    record = json.loads(sidecar.read_bytes())
    ordered = [hash_entry(path) for direction in directions for path in inputs(direction)]
    refs = SHARED['validate_master'](master, record['sha256'])
    params = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    if refs != ordered or params['transparent_background'] is not True:
        raise ValueError(f'Wrong reference pairs or transparency: {master}')
    actual = []
    for path, item in zip(params['referenced_image_paths'], ordered, strict=True):
        if not path.replace('\\', '/').endswith('/' + item['file']):
            raise ValueError(f'Wrong submitted path: {path}')
        actual.append({**item, 'actualInputAbsolutePath': path})
    return {**hash_entry(master), 'generationRecord': hash_entry(sidecar), 'actualInputs': actual}


def read_sprite(path):
    with Image.open(path) as image:
        if image.mode != 'RGBA' or image.size != (SIZE, SIZE) or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Unexpected endpoint sprite format: {path}')
        return image.copy()


def register(raw, rect, direction):
    align, samples = REGISTRATION[direction]
    sprite, bounds, visible = SHARED['normalize'](raw.crop(rect), align, (samples[1][0], align[1]), SCALE)
    offset = tuple(target - round(swatch * SCALE) for target, swatch in zip(PIVOT, align, strict=True))
    locations = {name: tuple(base + round(value * SCALE) for base, value in zip(offset, source, strict=True))
                 for name, source in zip(PROOF_POINTS, samples, strict=True)}
    alpha = sprite.getchannel('A')
    for name, (x, y) in locations.items():
        if alpha.crop((x-2, y-2, x+3, y+3)).getextrema()[1] < 192:
            raise ValueError(f'{direction} missing visible art at sampled {name}: {(x, y)}')
    grounded = (locations['spearButt'], locations['plantedBoot'])
    if visible[3] != PIVOT[1] or any(not PIVOT[1]-4 <= y < PIVOT[1] for _, y in grounded):
        raise ValueError(f'{direction} changed floor registration: {visible}, {grounded}')
    return sprite, {'sourceCellLTRB': rect, 'sourceAlpha8BoundsLTRB': bounds, 'sourceAlignmentXY': align,
                    'sourceToFrameOffsetXY': offset, 'alpha16BoundsLTRB': visible, 'anchorTopLeftPx': PIVOT,
                    'artSamplePointsTopLeftXY': locations,
                    'artSampleOffsetsFromAnchorXY': {name: (x-PIVOT[0], y-PIVOT[1])
                                                     for name, (x, y) in locations.items()}}


def animation(frames):
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:], duration=PREVIEW_MS,
                   loop=1, disposal=0, blend=0, optimize=True)
    payload = buffer.getvalue()
    with Image.open(BytesIO(payload)) as replay:
        if replay.n_frames != len(frames) or replay.info['loop'] != 1:
            raise ValueError('Expected a one-shot three-pose animation')
        for actual, expected, duration in zip(ImageSequence.Iterator(replay), frames, PREVIEW_MS, strict=True):
            if actual.convert('RGBA').tobytes() != expected.tobytes() or actual.info['duration'] != duration:
                raise ValueError('Three-pose replay changed exact pixels or durations')
    return payload


def comparison(rows):
    board = Image.new('RGBA', (586, 582), '#25473b')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for col, label in enumerate(('Existing standing', 'New in-between', 'Existing kneel')):
        draw.text((159+150*col, 9), label, anchor='mt', fill='#f5e7c2', font=font)
    side = 130
    for index, (direction, row) in enumerate(zip(SEMANTICS, rows, strict=True)):
        y = 25+136*index
        draw.text((9, y+69), direction, fill='#f5e7c2', font=font)
        for col, frame in enumerate(row):
            x = 94+150*col
            line = y+round(PIVOT[1]*side/SIZE)
            draw.line((x, line, x+side, line), fill='#6f8b7c')
            board.alpha_composite(frame.resize((side, side), RESAMPLE), (x, y))
    return SHARED['png'](board.convert('RGB'))


def point_preview(frames, entries):
    board = Image.new('RGBA', (842, 264), '#27483c')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    colors = ('#7effea', '#ffe197', '#ffa164', '#d5a0ff')
    for idx, (direction, art, entry) in enumerate(zip(SEMANTICS, frames, entries, strict=True)):
        x, y, side = 10 + idx*208, 23, 200
        draw.text((x+50, 6), direction, fill='#f6e8c6', font=font)
        line = y + round(PIVOT[1]*side/SIZE)
        draw.line((x, line, x+side, line), fill='#a7b8ac')
        board.alpha_composite(art.resize((side, side), RESAMPLE), (x, y))
        for color, point in zip(colors, entry['artSamplePointsTopLeftXY'].values(), strict=True):
            px, py = (start + round(axis*side/SIZE) for start, axis in zip((x, y), point, strict=True))
            draw.ellipse((px-3, py-3, px+3, py+3), fill=color, outline='#1b2928')
    labels = ('Spear grip', 'Spear butt', 'Planted boot', 'Rear toe')
    for index, (label, color) in enumerate(zip(labels, colors, strict=True)):
        x = 20 + index*208
        draw.ellipse((x, 237, x+7, 244), fill=color)
        draw.text((x+13, 232), label, fill='#f6e8c6', font=font)
    return SHARED['png'](board.convert('RGB'))


def build(check):
    write, png = SHARED['write'], SHARED['png']
    atlas = Image.new('RGBA', (512, 512))
    source_records, frames, rows, entries, clips, seams = [], [], [], [], [], []
    for master_name, directions in SOURCES:
        master = HERE / master_name
        provenance = proof_for(master, directions)
        source_records.append(provenance)
        with Image.open(master) as raw:
            if raw.mode != 'RGBA' or raw.size != (1774, 887) or raw.getchannel('A').getextrema() != (0, 255):
                raise ValueError('The original image must be a transparent 2x1 sheet')
            for source_index, direction in enumerate(directions):
                index = len(frames)
                endpoints = inputs(direction)
                ends = [hash_entry(path) for path in endpoints]
                seams.extend(ends)
                x = source_index * 887
                frame, registration = register(raw, (x, 0, x+887, 887), direction)
                frames.append(frame)
                row = (read_sprite(endpoints[0]), frame, read_sprite(endpoints[1]))
                rows.append(row)
                if len({art.tobytes() for art in row}) != len(row):
                    raise ValueError(f'Middle pose duplicates an existing endpoint for {direction}')
                x, y = index % 2 * SIZE, index // 2 * SIZE
                atlas.paste(frame, (x, y))
                middle = write(HERE / f'eliminate-mid-{direction}.png', png(frame), check)
                entries.append({**middle, 'direction': direction.upper(), 'atlasRectXYWH': (x, y, SIZE, SIZE),
                                'sourceImage': provenance['file'], **registration})
                clip = write(HERE / f'eliminate-{direction}-preview.apng', animation(row), check)
                clips.append({**clip, 'direction': direction.upper(), 'orderedFrames': (ends[0], middle, ends[1])})
    atlas_path = HERE / 'elimination-mid-2x2.png'
    atlas_info = write(atlas_path, png(atlas), check)
    with Image.open(atlas_path) as decoded:
        for frame, item in zip(frames, entries, strict=True):
            x, y, w, h = item['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != frame.tobytes():
                raise ValueError('Decoded atlas slice disagrees with the individual PNG')
    if len({item['sha256'] for item in entries}) != len(frames):
        raise ValueError('The four directional in-betweens must be distinct')
    manifest = {
        'schemaVersion': 1, 'identity': 'zhao-yun', 'state': 'eliminated', 'phase': 'bracing-in-between',
        'sources': source_records, 'buildDependencies': [hash_entry(SHARED_PATH)], 'canvasWH': (SIZE, SIZE),
        'sourceScale': SCALE, 'anchorTopLeftPx': PIVOT, 'anchorBottomLeftNormalized': (.5, .125), 'frames': entries,
        'atlas': {**atlas_info, 'size': (512, 512)},
        'preview': {'durationPerFrameMs': PREVIEW_MS, 'playCount': 1, 'seamInputs': seams, 'clips': clips,
                    'contact': write(HERE / 'three-phase-contact.png', comparison(rows), check),
                    'pointPreview': write(HERE / 'support-points.png', point_preview(frames, entries), check)},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    write(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('4 directional 256px RGBA in-betweens, grounded support coordinates, exact 512px atlas and 4 three-phase APNGs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
