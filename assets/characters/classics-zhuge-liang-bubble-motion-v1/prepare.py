"""Export the Spring Zhuge Liang bubble capture, hold and rescue frames."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(HELPER))
write, png, sha = (SHARED[key] for key in ('write', 'png', 'sha'))
STAND = HERE.parent / 'classics-zhuge-liang-stand-directions-v1' / 's.png'
SIZE = 256
GROUND = (128, 224)
BUBBLE = (128, 120)

# Each mark is measured within the original quadrant. Closed shells share a center.
# The split-shell mark is the bottom of the lower boot; the grounded marks are boot contacts.
SHEETS = {
    'capture': (
        ('enclose', (305,557), (128,223), 0.408),
        ('sealed', (295,312), BUBBLE, 0.408),
        ('lean-left', (297,287), BUBBLE, 0.408),
        ('lean-right', (294,289), BUBBLE, 0.408),
    ),
    'escape': (
        ('crack', (294,315), BUBBLE, 0.408),
        ('open', (272,521), (128,212), 0.399),
        ('land', (318,511), GROUND, 0.383),
        ('recovery', (277,512), GROUND, 0.383),
    ),
}

CLIPS = (
    ('bubble-capture', ('standing','enclose','sealed'), (100,115,125), 'once'),
    ('bubble-hold', ('sealed','lean-left','sealed','lean-right'), (180,165,180,165), 'loop'),
    ('bubble-escape', ('sealed','crack','open','land','recovery','standing'), (90,100,125,145,140,155), 'once'),
)


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def export_frame(cell, mark, pivot, scale):
    alpha = cell.getchannel('A').point(lambda value: value if value >= 16 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width-bounds[2], cell.height-bounds[3]) < 2:
        raise ValueError(f'Source quadrant touches its boundary: {bounds}')
    cell.putalpha(alpha)
    scaled = cell.resize(tuple(round(n*scale) for n in cell.size), Image.Resampling.LANCZOS)
    dx,dy = (dest-round(source*scale) for dest,source in zip(pivot,mark,strict=True))
    frame = Image.new('RGBA', (SIZE,SIZE))
    frame.paste(scaled, (dx,dy))
    new_alpha = frame.getchannel('A')
    if new_alpha.getextrema() != (0,255) or new_alpha.histogram()[16:] != scaled.getchannel('A').histogram()[16:]:
        raise ValueError('Registration cut off visible artwork or lost transparency')
    export_bounds = new_alpha.point(lambda value: 255 if value >= 24 else 0).getbbox()
    if min(export_bounds[0], export_bounds[1], SIZE-export_bounds[2], SIZE-export_bounds[3]) < 4:
        raise ValueError(f'Sprite touches the destination margin: {export_bounds}')
    return frame, bounds, export_bounds


def animation(frames, durations, loop):
    first,*rest = frames
    data = BytesIO()
    first.save(data, 'PNG', save_all=True, append_images=rest, duration=durations,
               loop=loop, disposal=0, blend=0, optimize=True)
    with Image.open(BytesIO(data.getvalue())) as preview:
        if preview.info['loop'] != loop:
            raise ValueError('The preview loop flag changed')
        for frame, actual, duration in zip(frames, ImageSequence.Iterator(preview), durations, strict=True):
            if frame.tobytes() != actual.tobytes() or actual.info['duration'] != duration:
                raise ValueError('The preview frame or duration differs')
    return data.getvalue()


def comparison(poses):
    frame_sizes = (108, 72)
    names = ('standing', 'enclose', 'sealed', 'lean-left', 'lean-right', 'crack', 'open', 'land', 'recovery')
    board = Image.new('RGBA', (116*len(names), 226), '#24483e')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    for column, phase in enumerate(names):
        left = column*116
        labels.text((left+58, 10), phase, fill='#f9e8c2', font=font, anchor='mt')
        for size, y in zip(frame_sizes, (28,146), strict=True):
            x = left+(116-size)//2
            if size == 72:
                labels.rectangle((x-3,y-3,x+size+3,y+size+3), fill='#eee1bd')
            floor = y+round(GROUND[1]/SIZE*size)
            labels.line((x-2,floor,x+size+2,floor), fill='#829a86')
            sprite = poses[phase].resize((size,size), Image.Resampling.LANCZOS)
            board.alpha_composite(sprite,(x,y))
    return board.convert('RGB')


def build(check):
    poses, records, sources, atlases = {}, {}, [], []
    for stage, registrations in SHEETS.items():
        master = HERE / f'{stage}-master-v1.png'
        source = evidence(master)
        refs = SHARED['validate_master'](master, source['sha256'])
        sources.append({**source, 'actualInputs': refs, 'receipt': evidence(master.with_suffix('.png.generation.json'))})
        atlas = Image.new('RGBA', (SIZE*4,SIZE))
        with Image.open(master) as sheet:
            if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema() != (0,255):
                raise ValueError(f'The source {stage} is not a transparent RGBA sheet')
            for i, (phase, mark, pivot, scale) in enumerate(registrations):
                col,row = i%2,i//2
                w,h = sheet.width,sheet.height
                region = (col*(w//2), row*(h//2), (col+1)*(w//2), (row+1)*(h//2))
                frame, bounds, result_bounds = export_frame(sheet.crop(region), mark, pivot, scale)
                path = write(HERE/f'{phase}.png',png(frame),check)
                atlas.paste(frame,(i*SIZE,0))
                records[phase] = {**path, 'phase': phase, 'sourceCellLTRB': region, 'sourceVisibleLTRB': bounds,
                                  'targetVisibleLTRB': result_bounds, 'sourcePivotXY': mark, 'framePivotXY': pivot,
                                  'sourceScale': scale, 'atlasRectXYWH': (i*SIZE,0,SIZE,SIZE)}
                poses[phase] = frame
        atlas_path = HERE/f'{stage}-atlas.png'
        atlases.append({'stage': stage, **write(atlas_path,png(atlas),check)})
        with Image.open(atlas_path) as decoded:
            for phase, *_ in registrations:
                x,y,w,h = records[phase]['atlasRectXYWH']
                if decoded.crop((x,y,x+w,y+h)).tobytes() != poses[phase].tobytes():
                    raise ValueError(f'Atlas differs from standalone pixels: {phase}')
    closed = [records[name]['targetVisibleLTRB'] for name in ('sealed','lean-left','lean-right','crack')]
    widths = [rect[2]-rect[0] for rect in closed]
    if max(widths)-min(widths) > 8 or max(rect[1] for rect in closed)-min(rect[1] for rect in closed) > 5:
        raise ValueError(f'The closed bubble changes diameter or center: {closed}')
    if any(abs(records[name]['targetVisibleLTRB'][3]-GROUND[1]) > 3 for name in ('land','recovery')):
        raise ValueError('Landing and recovery must contact the common floor')
    with Image.open(STAND) as stand:
        if stand.mode != 'RGBA' or stand.size != (SIZE,SIZE):
            raise ValueError('The neutral pose uses a different canvas')
        poses['standing'] = stand.copy()
    comparison_path = write(HERE/'sequence-contact.png',png(comparison(poses)),check)
    source_stand = evidence(STAND)
    clips = []
    for action, names, timing, replay in CLIPS:
        frames = [poses[name] for name in names]
        file = write(HERE/f'{action}-s.apng',animation(frames,timing,0 if replay=='loop' else 1),check)
        order = [source_stand['file'] if name=='standing' else records[name]['file'] for name in names]
        clips.append({**file, 'action': action, 'direction': 'S', 'frameTimesMs': timing, 'replay': replay,
                      'order': order, 'phases': names})
    report = {'schemaVersion': 1, 'identity': 'zhuge-liang', 'direction': 'S',
              'runtimeEvents': {'bubble-capture':'trapped','bubble-hold':'trappedUntil','bubble-escape':'rescued'},
              'canvasWH': (SIZE,SIZE), 'groundAnchorTopLeftPx': GROUND, 'anchorBottomLeftNormalized': (0.5,0.125),
              'closedBubbleCenterTopLeftPx': BUBBLE, 'equipmentAnchors': None,
              'userVisualAccepted': False, 'runtimeAdopted': False,
              'sources': sources, 'frames': list(records.values()), 'atlases': atlases,
              'preview': {'seamInputs': [source_stand], 'clips': clips, 'contact': comparison_path}}
    write(HERE/'manifest.json',(json.dumps(report,indent=2)+'\n').encode(),check)
    print(f'8 transparent Zhuge Liang frames, 2 exact atlases, 3 pixel-exact APNGs, closed bubble widths {widths}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
