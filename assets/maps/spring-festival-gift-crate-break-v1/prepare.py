"""Export and verify the Spring court gift-crate destruction sprite strip."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPERS = ROOT / 'assets/characters/classics-hurt-directions-v1/prepare.py'
SHARED = runpy.run_path(str(HELPERS))
write, png, sha = (SHARED[key] for key in ('write', 'png', 'sha'))
MASTER = HERE / 'master-v1.png'
COURT = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
INTACT = ROOT / 'assets/ui/spring-festival-v4/court-props/gift-crate.png'
SIZE = 256
PIVOT = (128, 220)
SCALE = 0.378
PHASES = ('cracked', 'collapsed', 'debris')
TIMES = (100, 110, 140, 180, 90)


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def export_frame(source):
    alpha = source.getchannel('A').point(lambda value: value if value >= 8 else 0)
    bounds = alpha.point(lambda value: 255 if value >= 24 else 0).getbbox()
    if not bounds or min(bounds[0], bounds[1], source.width-bounds[2], source.height-bounds[3]) < 12:
        raise ValueError('Painted silhouette too close to frame boundary')
    source.putalpha(alpha)
    source_pivot = ((bounds[0]+bounds[2])//2, bounds[3])
    scaled = source.resize(tuple(round(n*SCALE) for n in source.size), Image.Resampling.LANCZOS)
    offset = tuple(dest-round(origin*SCALE) for dest, origin in zip(PIVOT, source_pivot, strict=True))
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(scaled, offset)
    target_alpha = frame.getchannel('A')
    if target_alpha.getextrema() != (0,255) or target_alpha.histogram()[8:] != scaled.getchannel('A').histogram()[8:]:
        raise ValueError('Transparent frame has clipped visible art')
    target_bounds = target_alpha.point(lambda value: 255 if value >= 24 else 0).getbbox()
    if abs(target_bounds[3]-PIVOT[1]) > 2:
        raise ValueError('Art baseline differs from the intact prop')
    return frame, {'sourceAlpha24LTRB': bounds, 'sourcePivotXY': source_pivot, 'exportAlpha24LTRB': target_bounds}


def timed_preview(frames):
    out = BytesIO()
    frames[0].save(out, 'PNG', save_all=True, append_images=frames[1:], duration=TIMES,
                   loop=1, blend=0, disposal=0, optimize=True)
    data = out.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.info['loop'] != 1:
            raise ValueError('Preview must play once')
        for actual, expected, duration in zip(ImageSequence.Iterator(decoded), frames, TIMES, strict=True):
            if actual.tobytes() != expected.tobytes() or actual.info['duration'] != duration:
                raise ValueError('Preview does not reproduce the exact PNG and duration')
    return data


def playfield_preview(court, frames):
    board = Image.new('RGBA', (414, 236), '#233e35')
    font = ImageFont.load_default(size=13)
    draw = ImageDraw.Draw(board)
    for col, name in enumerate(('Intact', *(phase.title() for phase in PHASES))):
        draw.text((82+90*col, 10), name, fill='#f8e7c2', font=font, anchor='mt')
    for row, size in enumerate((64, 48, 32)):
        top = 25+69*row
        draw.text((8, top+26), f'{size}px', fill='#f8e7c2', font=font)
        for col, frame in enumerate(frames):
            floor = court.crop((152, 376, 248, 472)).convert('RGBA').resize((82, 66), Image.Resampling.LANCZOS)
            plate_w, plate_h = floor.size
            floor.alpha_composite(frame.resize((size,size), Image.Resampling.LANCZOS),
                                  ((plate_w-size)//2, (plate_h-size)//2))
            board.alpha_composite(floor, (41+90*col, top))
    return board.convert('RGB')


def build(check):
    proof = evidence(MASTER)
    references = SHARED['validate_master'](MASTER, proof['sha256'])
    atlas = Image.new('RGBA', (len(PHASES)*SIZE, SIZE))
    frames, records = [], []
    with Image.open(MASTER) as strip, Image.open(INTACT) as original, Image.open(COURT) as scene:
        if strip.mode != 'RGBA' or strip.size != (2172, 724) or original.mode != 'RGBA' or original.size != (SIZE, SIZE):
            raise ValueError('Invalid master or intact sprite canvas')
        intact = original.copy()
        side = strip.height
        for i, phase in enumerate(PHASES):
            region = (i*side, 0, (i+1)*side, side)
            frame, marks = export_frame(strip.crop(region))
            frames.append(frame)
            atlas.paste(frame, (i*SIZE, 0))
            output = write(HERE / f'{phase}.png', png(frame), check)
            records.append({**output, **marks, 'phase': phase, 'sourceCellLTRB': region,
                            'atlasRectXYWH': (i*SIZE, 0, SIZE, SIZE)})
        comparison = write(HERE / 'court-scale-preview.png', png(playfield_preview(scene, (intact, *frames))), check)
    heights = [row['exportAlpha24LTRB'][3]-row['exportAlpha24LTRB'][1] for row in records]
    if not (140 <= heights[0] <= 174 and heights[0] > heights[1]+20 and heights[1] > heights[2]+25):
        raise ValueError(f'Destruction phase silhouettes are not distinct: {heights}')
    atlas_path = HERE / 'break-atlas.png'
    atlas_record = write(atlas_path, png(atlas), check)
    with Image.open(atlas_path) as decoded:
        for record, frame in zip(records, frames, strict=True):
            x,y,w,h = record['atlasRectXYWH']
            if decoded.crop((x,y,x+w,y+h)).tobytes() != frame.tobytes():
                raise ValueError('Atlas re-cut does not match the output pixels')
    transparent = Image.new('RGBA', (SIZE, SIZE))
    preview = write(HERE / 'break-preview.apng', timed_preview((intact, *frames, transparent)), check)
    manifest = {'schemaVersion': 1, 'event': 'box-broken', 'prop': 'spring-court-gift-crate',
                'canvasSize': (SIZE,SIZE), 'footprintTiles': (1,1), 'groundAnchorTopLeftPx': PIVOT,
                'anchorBottomLeftNormalized': (0.5, 0.140625), 'previewFrameTimesMs': TIMES,
                'source': proof, 'actualInputs': references, 'exportScale': SCALE,
                'dependencies': [evidence(HELPERS)], 'atlas': atlas_record, 'frames': records,
                'preview': {**preview, 'order': [evidence(INTACT), *(row['file'] for row in records), None]},
                'comparison': comparison, 'userVisualAccepted': False, 'runtimeAdopted': False}
    write(HERE / 'manifest.json', (json.dumps(manifest, indent=2)+'\n').encode(), check)
    print(f'3 transparent phases, exact atlas/APNG, visible heights {heights}, floor comparison at 32/48/64 px')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
