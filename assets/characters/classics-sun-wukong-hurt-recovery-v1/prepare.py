"""Export one grounded damage-recovery pose in each direction and replay the seams."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / 'classics-hurt-directions-v1'
SHARED = BASE / 'prepare.py'
TOOLS = runpy.run_path(str(SHARED))
SIZE = TOOLS['SIZE']
ANCHOR = TOOLS['ANCHOR']
DIRECTIONS = ('e','n','w','s')
PREVIEW_MS = (140,120,260)


def describe(path):
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':TOOLS['sha'](path.read_bytes())}


def store(folder,name,data,check):
    target=folder/name
    if check and target.read_bytes()!=data:
        raise ValueError(f'Offline replay changed {name}')
    if not check:
        target.write_bytes(data)
    return describe(target)


def gif_bytes(frames):
    stream=BytesIO()
    frames[0].save(stream,'GIF',save_all=True,append_images=frames[1:],loop=0,duration=PREVIEW_MS)
    raw=stream.getvalue()
    with Image.open(BytesIO(raw)) as gif:
        if gif.n_frames!=3:
            raise ValueError('A recovery preview lost its pose')
        for index,ms in enumerate(PREVIEW_MS):
            gif.seek(index)
            if gif.info['duration']!=ms:
                raise ValueError('Preview timing does not match the manifest')
    return raw


def sample(sprite):
    panel=Image.new('RGBA',(120,116),'#24493d')
    draw=ImageDraw.Draw(panel)
    draw.line((7,98,112,98),fill='#788b7d')
    art=sprite.convert('RGBA').resize((106,106),Image.Resampling.LANCZOS)
    alpha=art.getchannel('A').point(lambda value:value if value>=8 else 0)
    art.putalpha(alpha)
    panel.alpha_composite(art,(7,5))
    return panel.convert('RGB')


def previews(folder,hero,poses,check):
    grid=Image.new('RGB',(412,492),'#24493d')
    font=ImageFont.load_default(size=11)
    draw=ImageDraw.Draw(grid)
    for column,text in enumerate(('Hit','Recover','Stand')):
        draw.text((112+column*120,14),text,fill='#f7e8cc',font=font,anchor='mm')
    references,clips=[],[]
    for index,direction in enumerate(DIRECTIONS):
        start=BASE/hero/f'hurt-{direction}.png'
        end=HERE.parent/'classics-independent-battle-v1'/hero/f'{direction}.png'
        references.extend(describe(p) for p in (start,end))
        with Image.open(start) as recoil,Image.open(end) as idle:
            frames=[sample(recoil),sample(poses[index]),sample(idle)]
        top=28+index*116
        draw.text((25,top+52),direction.upper(),fill='#f7e8cc',font=font,anchor='mm')
        for n,img in enumerate(frames):
            grid.paste(img,(52+n*120,top))
        clips.append({**store(folder,f'{direction}-preview.gif',gif_bytes(frames),check),
                      'direction':direction.upper(),'previewDurationMs':PREVIEW_MS})
    board=store(folder,'hurt-recovery-preview.png',TOOLS['png'](grid),check)
    return {'contact':board,'animations':clips,'seamInputs':references}


def export(folder,check):
    guide=json.loads((folder/'registration.json').read_bytes())
    hero=guide['identity']
    source=folder/'master-v1.png'
    raw=describe(source)
    inputs=TOOLS['validate_master'](source,raw['sha256'])
    top_x,bottom_x,mid_y=guide['cutsTopXBottomXY']
    atlas=Image.new('RGBA',(2*SIZE,2*SIZE))
    poses,records=[],[]
    with Image.open(source) as sheet:
        if sheet.mode!='RGBA':
            raise ValueError('A transparent source atlas is required')
        boxes=((0,0,top_x,mid_y),(top_x,0,sheet.width,mid_y),
               (0,mid_y,bottom_x,sheet.height),(bottom_x,mid_y,sheet.width,sheet.height))
        for i,(direction,boot,axis,hand,box) in enumerate(zip(DIRECTIONS,guide['bootXY'],guide['axisX'],
                                                               guide['weaponGripXY'],boxes,strict=True)):
            cell=sheet.crop(box)
            scale=guide['scale']
            hx,hy=hand
            alpha=cell.getchannel('A').crop((hx-4,hy-4,hx+5,hy+5))
            if alpha.getextrema()[1]<190:
                raise ValueError('The marked weapon grip misses the painted silhouette')
            rendered,_,bounds=TOOLS['normalize'](cell,(axis,boot[1]),boot,scale)
            hand_at=(ANCHOR[0]+round(hx*scale)-round(axis*scale),ANCHOR[1]+round(hy*scale)-round(boot[1]*scale))
            poses.append(rendered)
            x,y=i%2*SIZE,i//2*SIZE
            atlas.paste(rendered,(x,y))
            frame=store(folder,f'recover-{direction}.png',TOOLS['png'](rendered),check)
            records.append({**frame,'direction':direction.upper(),'size':rendered.size,
                            'atlasRectXYWH':(x,y,SIZE,SIZE),'sourceRectLTRB':box,
                            'lowestBootSampleTopLeftPx':(ANCHOR[0]+round(boot[0]*scale)-round(axis*scale),ANCHOR[1]),
                            'weaponGripTopLeftPx':hand_at,
                            'groundAnchorTopLeftPx':ANCHOR,'visibleLTRB':bounds})
    for i,frame in enumerate(records):
        x,y=frame['atlasRectXYWH'][:2]
        if atlas.crop((x,y,x+SIZE,y+SIZE)).tobytes()!=poses[i].tobytes():
            raise ValueError('Atlas re-slice differs from the independent frame')
    if len({x['sha256'] for x in records})!=len(DIRECTIONS):
        raise ValueError('An exported recovery pose was duplicated')
    pack={'schemaVersion':1,'identity':hero,'source':raw,'imageInputs':inputs,
          'buildDependencies':[describe(SHARED)],'frames':records,
          'groundAnchorTopLeftPx':ANCHOR,'pivotBottomLeftNormalized':(.5,.125),
          'atlas':{**store(folder,'recovery-atlas.png',TOOLS['png'](atlas),check),'size':atlas.size},
          'preview':previews(folder,hero,poses,check),'userVisualAccepted':False,'liveTimingAssigned':False}
    store(folder,'manifest.json',(json.dumps(pack,indent=2)+'\n').encode(),check)
    print(f'{hero}: 4 grounded RGBA recovery poses, 4 atlas round-trips and 4 three-phase seams')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    export(HERE,parser.parse_args().check)


if __name__=='__main__':
    main()
