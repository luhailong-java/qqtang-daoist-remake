"""Export Zhuge Liang's four grounded bubble-cast poses and replay their seams."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPORTER = HERE.parent/'classics-hurt-directions-v1'/'prepare.py'
SHARED = runpy.run_path(str(EXPORTER))
STANDING = HERE.parent/'classics-zhuge-liang-stand-directions-v1'
MASTER = HERE/'master-v1.png'
SIZE, GROUND = SHARED['SIZE'], SHARED['ANCHOR']
SCALE = 0.336
TIMES = (100, 160, 160)
REGISTRATION = (
    ('e', (300, 545), (226, 533), (478, 403), (268, 388)),
    ('n', (292, 544), (194, 529), (443, 390), (176, 374)),
    ('w', (344, 537), (240, 521), (174, 402), (360, 386)),
    ('s', (291, 535), (187, 521), (141, 416), (382, 375)),
)


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](path.read_bytes())}


def register(cell, anchor, boot, palm, fan):
    original_alpha = cell.getchannel('A')
    if any(original_alpha.getpixel(point) < 192 for point in (boot, palm, fan)):
        raise ValueError('A registered point misses the original visible hand or boot')
    frame, source_bounds, bounds = SHARED['normalize'](cell, anchor, boot, SCALE)
    if not 222 <= bounds[3] <= 225 or not 63 <= bounds[1] <= 69:
        raise ValueError('The cast must remain lightly crouched on the shared ground')
    offset = tuple(final-round(original*SCALE) for final,original in zip(GROUND,anchor,strict=True))
    marks = [tuple(axis+round(n*SCALE) for axis,n in zip(offset,point,strict=True))
             for point in (boot,palm,fan)]
    return frame, {'sourceAlpha8LTRB': source_bounds, 'exportAlpha16LTRB': bounds, 'sourceBaseXY': anchor,
                   'sourceBootPalmFanXY': [boot,palm,fan], 'groundBootTopLeftPx': marks[0],
                   'visiblePalmTopLeftPx': marks[1], 'visibleFanGripTopLeftPx': marks[2]}


def motion(stand, painted):
    frames = (stand, painted, stand)
    buffer = BytesIO()
    stand.save(buffer, 'PNG', save_all=True, append_images=frames[1:], duration=TIMES,
               loop=1, blend=0, disposal=0, optimize=True)
    data = buffer.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.info['loop'] != 1:
            raise ValueError('The cast preview should play once')
        for actual, frame, milliseconds in zip(ImageSequence.Iterator(decoded), frames, TIMES, strict=True):
            if frame.tobytes() != actual.tobytes() or actual.info['duration'] != milliseconds:
                raise ValueError('The source pose or preview timing changed in the one-shot animation')
    return data


def montage(pairs):
    board = Image.new('RGBA', (600, 249), '#25473e')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    for i, (direction,original,cast) in enumerate(pairs):
        x = i*150
        draw.text((x+75,225), direction.upper(), font=font, fill='#fae8bd', anchor='mt')
        for sprite, side, y in ((original,88,11),(cast,112,97)):
            left = x+(150-side)//2
            baseline = y+round(side*GROUND[1]/SIZE)
            draw.line((left-2,baseline,left+side+2,baseline), fill='#7e9689')
            board.alpha_composite(sprite.resize((side,side),Image.Resampling.LANCZOS), (left,y))
    return board.convert('RGB')


def build(check):
    write,png = SHARED['write'],SHARED['png']
    files = [STANDING/f'{direction}.png' for direction,*_ in REGISTRATION]
    inputs = [evidence(file) for file in files]
    native = json.loads(MASTER.with_name(MASTER.name+'.generation.json').read_bytes())
    if SHARED['validate_master'](MASTER,native['sha256']) != inputs:
        raise ValueError('Expected the exact four already-shipped standing sprites as actual input')
    atlas = Image.new('RGBA', (2*SIZE,2*SIZE))
    frames, previews, pictures = [], [], []
    with Image.open(MASTER) as master:
        if master.mode != 'RGBA' or master.size != (1254,1254):
            raise ValueError('The original transparent sheet is not the 1254-pixel square master')
        for i, ((direction,anchor,boot,palm,fan),standing) in enumerate(zip(REGISTRATION,files,strict=True)):
            left,top = i%2*627,i//2*627
            region = (left,top,left+627,top+627)
            frame, marks = register(master.crop(region),anchor,boot,palm,fan)
            with Image.open(standing) as last:
                if last.mode != 'RGBA' or last.size != (SIZE,SIZE):
                    raise ValueError('Previous standing art does not match the battle canvas')
                neutral = last.copy()
            if neutral.tobytes() == frame.tobytes():
                raise ValueError('The cast pose must contain distinct new artwork')
            x,y=i%2*SIZE,i//2*SIZE
            atlas.paste(frame,(x,y))
            entry = write(HERE/f'place-{direction}.png',png(frame),check)
            frames.append({**entry,**marks,'direction':direction.upper(),'sourceCellLTRB':region,
                           'atlasRectXYWH':(x,y,SIZE,SIZE)})
            clip = write(HERE/f'{direction}-place-preview.apng',motion(neutral,frame),check)
            previews.append({**clip,'order':[inputs[i],entry,inputs[i]]})
            pictures.append((direction,neutral,frame))
    atlas_path = HERE/'place-atlas.png'
    sheet = write(atlas_path,png(atlas),check)
    with Image.open(atlas_path) as decoded:
        for record,picture in zip(frames,pictures,strict=True):
            x,y,width,height = record['atlasRectXYWH']
            if decoded.crop((x,y,x+width,y+height)).tobytes() != picture[2].tobytes():
                raise ValueError('Atlas pixels differ after re-cutting')
    manifest = {
        'schemaVersion':1, 'identity':'zhuge-liang', 'event':'bubble-placed',
        'groundAnchorTopLeftPx':GROUND,'anchorBottomLeftNormalized':(0.5,0.125),
        'source':evidence(MASTER),'actualInputs':inputs,'sourceScale':SCALE,
        'buildDependencies':[evidence(EXPORTER)],'frames':frames,'atlas':{**sheet,'size':atlas.size},
        'preview':{'seamInputs':inputs,'frameTimesMs':TIMES,'clips':previews,
                   'contact':write(HERE/'place-contact.png',png(montage(pictures)),check)},
        'userVisualAccepted':False,
    }
    write(HERE/'manifest.json',(json.dumps(manifest,indent=2)+'\n').encode(),check)
    print('4 independent RGBA cast directions, visible palm and fan points, exact atlas and three-phase previews')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
