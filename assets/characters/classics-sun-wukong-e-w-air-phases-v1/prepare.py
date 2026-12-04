"""Export and verify Sun Wukong's original left/right passing poses."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = HERE.parent / 'classics-sun-wukong-s-n-air-phases-v1' / 'prepare.py'
ART = runpy.run_path(str(SHARED))
SIZE = ART['SIZE']
GROUND = ART['GROUND']
NAMES = ('e-air-a', 'e-air-b', 'w-air-a', 'w-air-b')
RECTS_AND_MARKS = (
    ((0, 0, 678, 593), {'hipAxisX':320,'boot':(170,516),'bootTargetY':212}),
    ((678, 0, 1261, 593), {'hipAxisX':255,'boot':(282,510),'bootTargetY':211}),
    ((0, 593, 643, 1247), {'hipAxisX':349,'boot':(519,529),'bootTargetY':211}),
    ((643, 593, 1261, 1247), {'hipAxisX':307,'boot':(286,530),'bootTargetY':212}),
)


def preview(stills, check):
    panel = Image.new('RGB', (552, 317), '#22483d')
    labels = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=11)
    inputs, loops = [], []
    for row, direction in enumerate(('e', 'w')):
        contacts = []
        for version in (1, 2):
            path = ROOT / f'assets/characters/classics-independent-run-v{version}/sun-wukong/{direction}.png'
            raw = path.read_bytes()
            ref = ART['describe'](path, raw)
            inputs.append(ref)
            with Image.open(BytesIO(raw)) as image:
                contacts.append((image.convert('RGBA'), ref['file']))
        a, b = row*2, row*2+1
        sequence = (contacts[0], (stills[a], NAMES[a]+'.png'), contacts[1], (stills[b], NAMES[b]+'.png'))
        frames = [ART['thumb'](sprite) for sprite, _ in sequence]
        labels.text((25, row*151+45), direction.upper(), font=font, fill='#fbebc6', anchor='mm')
        for i, (frame, caption) in enumerate(zip(frames, ('Contact A','Air A','Contact B','Air B'), strict=True)):
            x,y = 40+i*128,row*151
            panel.paste(frame,(x,y))
            labels.text((x+64,y+137),caption,font=font,fill='#fbebc6',anchor='mm')
        loops.append(ART['gif'](HERE, direction+'-loop.gif', frames, [name for _,name in sequence], check))
    png = ART['png'](HERE/'run-cycle-preview.png', panel, check)
    return {'contact':png, 'loops':loops, 'seamInputs':inputs}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    check=parser.parse_args().check
    src=HERE/'master-v1.png'
    master, refs=ART['provenance'](src)
    atlas=Image.new('RGBA',(512,512))
    records, sprites=[],[]
    with Image.open(src) as original:
        if original.mode != 'RGBA' or original.size != (1261,1247):
            raise ValueError('The registered master canvas differs')
        for i,(name,(rect,marks)) in enumerate(zip(NAMES,RECTS_AND_MARKS,strict=True)):
            sprite,boot,bounds=ART['pose'](original,rect,marks,.365)
            sprites.append(sprite)
            x,y=i%2*SIZE,i//2*SIZE
            atlas.paste(sprite,(x,y))
            record=ART['png'](HERE/(name+'.png'),sprite,check)
            records.append({**record,'id':name,'direction':name[0].upper(),'size':sprite.size,'contact':False,
                            'atlasRectXYWH':(x,y,SIZE,SIZE),'sourceRectLTRB':rect,'visibleLTRB':bounds,
                            'groundAnchorTopLeftPx':GROUND,'lowestBootSampleTopLeftPx':boot,'bootLiftPx':GROUND[1]-boot[1]})
    for i,sprite in enumerate(sprites):
        x,y=records[i]['atlasRectXYWH'][:2]
        if atlas.crop((x,y,x+SIZE,y+SIZE)).tobytes()!=sprite.tobytes():
            raise ValueError('Lost pixels after re-slicing the atlas')
    if len({record['sha256'] for record in records})!=4:
        raise ValueError('Found duplicated airborne phases')
    if any(record['visibleLTRB'][3]>GROUND[1] for record in records):
        raise ValueError('Visible art reaches below the virtual ground')
    sheet=ART['png'](HERE/'run-air-atlas.png',atlas,check)
    manifest={'schemaVersion':1,'identity':'sun-wukong','source':master,'imageInputs':refs,
              'buildDependencies':[ART['describe'](SHARED,SHARED.read_bytes())],
              'frames':records,'groundAnchorTopLeftPx':GROUND,'pivotBottomLeftNormalized':(.5,.125),
              'atlas':{**sheet,'size':atlas.size},'preview':preview(sprites,check),
              'userVisualAccepted':False,'liveTimingAssigned':False}
    ART['write'](HERE/'manifest.json',(json.dumps(manifest,indent=2)+'\n').encode(),check)
    print('Sun Wukong E/W: 4 RGBA poses, clean air clearance, exact atlas re-slicing and 2 four-phase cycles')


if __name__ == '__main__':
    main()
