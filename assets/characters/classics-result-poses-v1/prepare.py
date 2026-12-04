"""Export the four transparent result poses per character and replay the review images."""

import argparse
import io
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'))
CAST = SHARED['CAST']
SIZE = SHARED['SIZE']
ANCHOR = SHARED['ANCHOR']
STATES = ('victory-01', 'victory-02', 'defeat-01', 'defeat-02')
SHOWCASE_MS = (260, 720)


def export(name, data, check):
    file = HERE / name
    if check and file.read_bytes() != data:
        raise ValueError(f'Replay changed: {name}')
    if not check:
        file.write_bytes(data)
    return {'file': file.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](data)}


def preview_strip(selected, headings):
    cell = 112
    image = Image.new('RGB', (114+cell*len(headings), 27+cell*len(selected)), '#23473c')
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=13)
    for n, heading in enumerate(headings):
        draw.text((114+n*cell+cell//2, 8), heading, fill='#f4e5c5', font=font, anchor='mt')
    for row, (hero, sprites) in enumerate(selected):
        top = 27 + row*cell
        draw.text((12, top+42), hero, fill='#f4e5c5', font=font)
        for n, sprite in enumerate(sprites):
            x, y = 114+n*cell+6, top+3
            image_side = 100
            thumb = sprite.resize((image_side, image_side), Image.Resampling.LANCZOS)
            baseline = y+round(image_side*ANCHOR[1]/SIZE)
            draw.line((x, baseline, x+image_side, baseline), fill='#748679')
            image.paste(thumb, (x, y), thumb.getchannel('A'))
    return image


def preview_gif(poses, first, heading):
    frames = [preview_strip([(hero, [sprites[index]]) for hero, sprites in poses], (heading,))
              for index in (first, first+1)]
    stream = io.BytesIO()
    frames[0].save(stream,'GIF',save_all=True,append_images=frames[1:],loop=0,duration=SHOWCASE_MS)
    return stream.getvalue()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    selected=json.loads((HERE/'registration.json').read_bytes())
    if not selected or set(selected).difference(CAST):
        raise ValueError('Unexpected result art cast')
    entries, poses = [], []
    for hero in (name for name in CAST if name in selected):
        setup=selected[hero]
        master=HERE/hero/'master-v1.png'
        references=SHARED['validate_master'](master,setup['sha256'])
        atlas=Image.new('RGBA',(2*SIZE,2*SIZE))
        frames, pictures=[], []
        with Image.open(master) as image:
            if image.mode!='RGBA' or min(image.size)<512:
                raise ValueError('Expected a full-resolution 2x2 RGBA master')
            for index,(id_,boot,alignment) in enumerate(zip(STATES,setup['bootXY'],setup['alignmentX'],strict=True)):
                i,j=index%2,index//2
                source=(i*image.width//2,j*image.height//2,(i+1)*image.width//2,(j+1)*image.height//2)
                sprite,bounds,shape=SHARED['normalize'](image.crop(source),(alignment,boot[1]),boot,setup['scale'])
                box=(i*SIZE,j*SIZE,SIZE,SIZE)
                atlas.paste(sprite,box[:2])
                pictures.append(sprite)
                frame=export(f'{hero}/{id_}.png',SHARED['png'](sprite),args.check)
                frames.append({**frame,'id':id_,'outcome':id_.split('-')[0],'order':index%2+1,'width':SIZE,'height':SIZE,
                               'anchorTopLeftPx':ANCHOR,'sheetRectTopLeftPx':box,'visibleTopLeftLTRB':shape,
                               'sourceRectLTRB':source,'sourceAlpha8BoxLTRB':bounds,'sourceBootXY':boot,'sourceAlignmentX':alignment})
        for frame in frames:
            x,y,w,h=frame['sheetRectTopLeftPx']
            if SHARED['sha'](SHARED['png'](atlas.crop((x,y,x+w,y+h))))!=frame['sha256']:
                raise ValueError('Result atlas does not slice back into exact frames')
        strip=export(f'{hero}/result-2x2.png',SHARED['png'](atlas),args.check)
        entries.append({'identity':hero,'master':{'file':master.relative_to(ROOT).as_posix(),'sha256':setup['sha256']},
                        'imageInputs':references,'atlas':{**strip,'width':512,'height':512},'frames':frames})
        poses.append((hero,pictures))

    preview=export('result-poses.png',SHARED['png'](preview_strip(poses,('Victory 01','Victory 02','Defeat 01','Defeat 02'))),args.check)
    animations=[export(f'{name}-preview.gif',preview_gif(poses,first,display),args.check)
                for first,name,display in ((0,'victory','Victory'),(2,'defeat','Defeat'))]
    manifest={'schemaVersion':1,'type':'result-poses','framesPerOutcome':2,'previewFrameMs':SHOWCASE_MS,'playbackDurationAssigned':False,
              'anchorTopLeftPx':ANCHOR,'anchorBottomLeftNormalized':[.5,.125],'characters':entries,'preview':preview,
              'animatedPreviews':animations,'visualAccepted':False}
    export('manifest.json',(json.dumps(manifest,indent=2)+'\n').encode(),args.check)
    print(f'{len(entries)*4} exact pose frames, {len(entries)} atlas round-trips, 2 preview loops')


if __name__=='__main__':
    main()
