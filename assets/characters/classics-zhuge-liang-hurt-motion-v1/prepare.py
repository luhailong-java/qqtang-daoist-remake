"""Export Zhuge Liang's cardinal impact and recovery key poses."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPORTER = HERE.parent / 'classics-hurt-directions-v1/prepare.py'
SHARED = runpy.run_path(str(EXPORTER))
STANDING = HERE.parent / 'classics-zhuge-liang-stand-directions-v1'
SIDE, ANCHOR = SHARED['SIZE'], SHARED['ANCHOR']
DIRECTIONS = ('e', 'n', 'w', 's')
PHASES = ('hurt', 'recover')
TIMES = (90, 90, 120, 160)
SCALE = 0.46
RESAMPLE = Image.Resampling.LANCZOS
ACTION_REFERENCE = {
    'hurt': HERE.parent / 'classics-hurt-directions-v1/guan-yu/hurt-e.png',
    'recover': HERE.parent / 'classics-guan-yu-hurt-recovery-v1/recover-e.png',
}


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](path.read_bytes())}


def source_record(phase, stand):
    master = HERE / f'{phase}-master-v1.png'
    receipt_path = master.with_name(master.name + '.generation.json')
    receipt = json.loads(receipt_path.read_text(encoding='utf-8-sig'))
    record = evidence(master)
    references = [*stand, evidence(ACTION_REFERENCE[phase])]
    if record['sha256'] != receipt['sha256'] or receipt['references'] != [ref['file'] for ref in references]:
        raise ValueError(f'Master or real references fail verification: {phase}')
    return master, {**record, 'references': references, 'receipt': evidence(receipt_path),
                    'prompt': evidence(HERE / f'{phase}-prompt-v1.txt')}


def animation(poses):
    buffer = BytesIO()
    poses[0].save(buffer, 'PNG', save_all=True, append_images=poses[1:],
                  duration=TIMES, loop=1, disposal=0, blend=0)
    payload = buffer.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(poses) or decoded.info.get('loop') != 1:
            raise ValueError('Offline playback must have four frames in a single pass')
        for index, (frame, milliseconds) in enumerate(zip(poses, TIMES, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info.get('duration') != milliseconds:
                raise ValueError(f'APNG changed the rendered frame at position {index}')
    return payload


def contact(rows):
    board = Image.new('RGBA', (700, 430), '#26473e')
    label = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for index, name in enumerate(('Stand', 'Impact', 'Recovery')):
        label.text((94 + 110 * index, 16), name, font=font, fill='#faebc9', anchor='mm')
    label.text((507, 16), '64 px comparison', font=font, fill='#faebc9', anchor='mm')
    for index, (direction, poses) in enumerate(zip(DIRECTIONS, rows, strict=True)):
        y = 24 + 100 * index
        label.text((16, y + 40), direction.upper(), font=font, fill='#faebc9')
        label.rectangle((368, y + 2, 699, y + 94), fill='#f1e3bd')
        for start, gap, size, height in ((94, 110, 91, y), (421, 86, 64, y + 14)):
            for phase, sprite in enumerate(poses[:3]):
                center = start + gap * phase
                left = center - size // 2
                base = height + round(size * ANCHOR[1] / SIDE)
                label.line((left, base, left + size - 1, base), fill='#8b9280')
                board.alpha_composite(sprite.resize((size, size), RESAMPLE), (left, height))
    return board.convert('RGB')


def build(check):
    write, png, normalize = SHARED['write'], SHARED['png'], SHARED['normalize']
    registration = json.loads((HERE / 'registration.json').read_bytes())
    stand = [evidence(STANDING / f'{direction}.png') for direction in DIRECTIONS]
    atlas = Image.new('RGBA', (SIDE * len(DIRECTIONS), SIDE * len(PHASES)))
    provenance, exports = [], []
    poses = {}
    for phase_index, phase in enumerate(PHASES):
        master, source = source_record(phase, stand)
        provenance.append(source)
        with Image.open(master) as image:
            if image.mode != 'RGBA' or image.width != image.height or image.width % 2:
                raise ValueError(f'Expected one 2-by-2 true-alpha atlas master for {phase}')
            cell_side = image.width // 2
            for index, direction in enumerate(DIRECTIONS):
                x, y = index % 2 * cell_side, index // 2 * cell_side
                rect = (x, y, x + cell_side, y + cell_side)
                spec = registration[phase][direction]
                root, foot = spec['rootXY'], spec['bootXY']
                sprite, source_bounds, export_bounds = normalize(image.crop(rect), root, foot, SCALE)
                if abs(export_bounds[3] - ANCHOR[1]) > 2 or min(export_bounds[0], export_bounds[1],
                                                                  SIDE - export_bounds[2]) < 10:
                    raise ValueError(f'Ground or canvas alignment failed for {phase}/{direction}')
                poses[phase, direction] = sprite
                ix, iy = index * SIDE, phase_index * SIDE
                atlas.paste(sprite, (ix, iy))
                exports.append({**write(HERE / f'{phase}-{direction}.png', png(sprite), check),
                                'direction': direction.upper(), 'phase': phase, 'sourceRegionLTRB': rect,
                                'sourceVisibleLTRB': source_bounds, 'sourceRootXY': root, 'sourceBootXY': foot,
                                'boundsLTRB': export_bounds, 'atlasRectXYWH': (ix, iy, SIDE, SIDE)})
    if len({row['sha256'] for row in exports}) != len(exports):
        raise ValueError('A visible pose was reused across directions or phases')
    atlas_path = HERE / 'hurt-motion-atlas.png'
    atlas_record = write(atlas_path, png(atlas), check)
    with Image.open(atlas_path) as decoded:
        for row in exports:
            x, y, w, h = row['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != poses[row['phase'], row['direction'].lower()].tobytes():
                raise ValueError('Atlas differs from a standalone RGBA pose')
    rows, replays = [], []
    for direction in DIRECTIONS:
        with Image.open(STANDING / f'{direction}.png') as stand_frame:
            if stand_frame.size != (SIDE, SIDE) or stand_frame.mode != 'RGBA':
                raise ValueError('Standing seam has changed canvas or mode')
            stack = (stand_frame.copy(), poses['hurt', direction], poses['recover', direction], stand_frame.copy())
        replays.append({**write(HERE / f'{direction}-hurt-preview.apng', animation(stack), check),
                        'direction': direction.upper(), 'frameTimesMs': TIMES})
        rows.append(stack)
    reference = {'schemaVersion': 1, 'identity': 'zhuge-liang', 'event': 'damage',
                 'groundAnchorTopLeftPx': ANCHOR, 'groundAnchorBottomLeftNormalized': (0.5, 0.125),
                 'scale': SCALE, 'sources': provenance, 'frames': exports, 'atlas': atlas_record,
                 'buildDependencies': [evidence(EXPORTER)], 'standingFrames': stand,
                 'offlineReplays': replays, 'userVisualAccepted': False,
                 'scalePreview': write(HERE / 'scale-preview.png', png(contact(rows)), check)}
    write(HERE / 'manifest.json', (json.dumps(reference, indent=2) + '\n').encode(), check)
    print('8 registered RGBA impact/recovery poses, 4 cardinal APNG replays, and exact 1024x512 re-slice')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
