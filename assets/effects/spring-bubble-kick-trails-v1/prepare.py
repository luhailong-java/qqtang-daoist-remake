"""Export the four directional jade kick trails and verify their clear centers."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = HERE.parent/'spring-bubble-break-v1'/'prepare.py'
SHARED = runpy.run_path(str(WRITER))
MASTER = HERE/'master-v1.png'
BUBBLE = HERE.parent/'bubbles'/'bomb-1'/'00.png'
SLOTS = (('e', (1, 0)), ('n', (0, -1)), ('w', (-1, 0)), ('s', (0, 1)))
SIDE, CENTER, CLEAR, SCALE = 256, 128, 37, 0.34
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def source_record():
    provenance = MASTER.with_name(MASTER.name+'.generation.json')
    data = json.loads(provenance.read_bytes())
    if data['route'] != 'builtin' or evidence(MASTER)['sha256'] != data['sha256']:
        raise ValueError('The master does not match the original tool output')
    files = [data['prompt'], data['submission'], data['returnedMetadata'], *data['references']]
    for record in files:
        if evidence(ROOT/record['file'])['sha256'] != record['sha256']:
            raise ValueError('Changed original input: '+record['file'])
    expected = [BUBBLE, HERE.parent/'spring-sky-bubble-landing-v1'/'02-descend.png',
                HERE.parent/'spring-jade-shield-break-v1'/'03-scatter.png']
    if [row['file'] for row in data['references']] != [p.relative_to(ROOT).as_posix() for p in expected]:
        raise ValueError('The intended three recorded image references are required')
    return {**evidence(MASTER), 'generationRecord': evidence(provenance), 'actualInputs': data['references']}


def place_axis(size, speed):
    if speed == 1:
        return CENTER-(CLEAR+1)-size
    if speed == -1:
        return CENTER+CLEAR+1
    return CENTER-size//2


def crop_and_place(src, direction):
    alpha = src.getchannel('A').point(lambda pixel: pixel if pixel >= 12 else 0)
    box = alpha.getbbox()
    if not box or min(box[0], box[1], src.width-box[2], src.height-box[3]) < 18:
        raise ValueError(f'No uncut original painted trail: {direction}')
    src.putalpha(alpha)
    patch = src.crop(box)
    patch = patch.resize(tuple(round(n*SCALE) for n in patch.size), RESAMPLE)
    offset = tuple(place_axis(size, delta) for size, delta in zip(patch.size, direction, strict=True))
    frame = Image.new('RGBA', (SIDE, SIDE))
    frame.paste(patch, offset)
    a = frame.getchannel('A')
    if a.histogram()[12:] != patch.getchannel('A').histogram()[12:] or not a.getbbox():
        raise ValueError('The trail was clipped at the game canvas')
    if a.crop((CENTER-CLEAR, CENTER-CLEAR, CENTER+CLEAR+1, CENTER+CLEAR+1)).getextrema() != (0, 0):
        raise ValueError('A painted pixel obscures the empty bubble center')
    visible = a.resize((48, 48), RESAMPLE)
    pixels = sum(visible.histogram()[40:])
    if pixels < 45:
        raise ValueError('The effect is too faint in a 32-pixel game cell')
    return frame, {'sourcePaintedLTRB': box, 'visibleRectLTRB': a.getbbox(),
                   'placementOffset': offset, 'visibleAlphaIn48PxExtent': pixels}


def diagnostic(frames, bubble):
    board = Image.new('RGBA', (598, 296), '#23443c')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=12)
    labels.rectangle((0, 129, 597, 295), fill='#f6e8c6')
    for title,y in (('Trail only',60),('64px square',179),('32px square',258)):
        labels.text((10,y),title,font=font,fill='#fcf0cd' if y<129 else '#25443b')
    for idx, (name, frame) in enumerate(zip(('Right', 'Up', 'Left', 'Down'), frames, strict=True)):
        x=135+126*idx
        labels.text((x, 10), name, font=font, fill='#f9e9c4', anchor='mt')
        board.alpha_composite(frame.resize((108,108),RESAMPLE), (x-54, 20))
        for grid,y in ((64,183),(32,259)):
            side=round(grid*1.5)
            labels.rectangle((x-grid//2,y-grid//2,x+grid//2-1,y+grid//2-1),outline='#c6b18a')
            board.alpha_composite(frame.resize((side,side),RESAMPLE), (x-side//2,y-side//2))
            icon=bubble.resize((grid,grid),RESAMPLE)
            board.alpha_composite(icon,(x-grid//2,y-grid//2))
    return board.convert('RGB')


def build(check):
    source=source_record()
    atlas=Image.new('RGBA',(2*SIDE,2*SIDE))
    outputs, frames = [], []
    with Image.open(MASTER) as original:
        if original.mode != 'RGBA' or original.size != (1263,1245):
            raise ValueError('Unexpected original transparent canvas')
        for idx,(name,vector) in enumerate(SLOTS):
            col,row = idx%2,idx//2
            l,t = col*632,row*623
            cell = (l,t,min(l+632,original.width),min(t+623,original.height))
            sprite,metrics=crop_and_place(original.crop(cell),vector)
            x,y=col*SIDE,row*SIDE
            atlas.paste(sprite,(x,y))
            result=SHARED['png'](HERE/f'kick-{name}.png',sprite,check)
            outputs.append({**result,**metrics,'direction':name.upper(),'screenDeltaXY':vector,
                            'originalCellLTRB':cell,'atlasRectXYWH':(x,y,SIDE,SIDE)})
            frames.append(sprite)
    if len({o['sha256'] for o in outputs}) != len(SLOTS):
        raise ValueError('Two directions inadvertently reused the same pixels')
    atlas_path=HERE/'kick-trails-atlas.png'
    atlas_record=SHARED['png'](atlas_path,atlas,check)
    with Image.open(atlas_path) as decoded:
        for entry,sprite in zip(outputs,frames,strict=True):
            x,y,width,height=entry['atlasRectXYWH']
            if decoded.crop((x,y,x+width,y+height)).tobytes()!=sprite.tobytes():
                raise ValueError('Atlas re-cut differs from the standalone effect')
    with Image.open(BUBBLE) as bubble:
        board=SHARED['png'](HERE/'scale-preview.png',diagnostic(frames,bubble.convert('RGBA')),check)
    manifest={
        'schemaVersion':1,'event':'bubble-kicked','source':source,'bubbleCenterTopLeftPx':(CENTER,CENTER),
        'anchorBottomLeftNormalized':(0.5,0.5),'clearCenterHalfExtentPx':CLEAR,'sourceScale':SCALE,
        'buildDependencies':[evidence(WRITER)],'frames':outputs,'atlas':atlas_record,
        'preview':{'seamInputs':[evidence(BUBBLE)],'contact':board,'tileSizesPx':[64,32]},
        'userVisualAccepted':False,
    }
    SHARED['write'](HERE/'manifest.json',(json.dumps(manifest,indent=2)+'\n').encode(),check)
    print('4 independently painted RGBA kick trails, exact atlas, cleared center and 32 px context')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
