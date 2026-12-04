"""Export the authored east/west airborne poses and replay both stride cycles."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GROUND = (128, 224)
SIZE = 256
NAMES = ('e-air-a', 'e-air-b', 'w-air-a', 'w-air-b')
TIMING = (120, 80, 120, 80)


def describe(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def write(path, data, check):
    if check and path.read_bytes() != data:
        raise ValueError(f'Replay differs: {path.name}')
    if not check:
        path.write_bytes(data)
    return describe(path, data)


def png(path, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return write(path, stream.getvalue(), check)


def provenance(master):
    record = json.loads(master.with_name(master.name + '.generation.json').read_bytes())
    source = describe(master, master.read_bytes())
    if record['route'] != 'builtin' or source['sha256'] != record['sha256']:
        raise ValueError('Raw master differs from the preserved generation evidence')
    files = [record['prompt'], record['submission'], record['returnedMetadata'], *record['references']]
    for reference in files:
        path = ROOT / reference['file']
        if describe(path, path.read_bytes())['sha256'] != reference['sha256']:
            raise ValueError(f'Changed generation input: {reference["file"]}')
    return source, record['references']


def pose(image, box, data, scale):
    cropped = image.crop(box)
    alpha = cropped.getchannel('A').point(lambda value: value if value >= 8 else 0)
    visible = alpha.getbbox()
    if not visible or min(visible[0], visible[1], cropped.width-visible[2], cropped.height-visible[3]) < 4:
        raise ValueError(f'Visible silhouette reaches a source-cell boundary: {box}')
    x, y = data['boot']
    if not (0 <= x < cropped.width and 0 <= y < cropped.height):
        raise ValueError(f'Boot sample is outside its cell: {data}')
    if alpha.crop((x-7,y-6,x+8,y+5)).getextrema()[1] < 170:
        raise ValueError(f'Boot sample missed the visible shoe: {data}')
    cropped.putalpha(alpha)
    scaled = cropped.resize(tuple(round(n*scale) for n in cropped.size),Image.Resampling.LANCZOS)
    lowest = data['bootTargetY']
    origin = (GROUND[0]-round(data['hipAxisX']*scale), lowest-round(y*scale))
    rendered = Image.new('RGBA',(SIZE,SIZE))
    rendered.paste(scaled,origin)
    final = rendered.getchannel('A')
    if final.getextrema() != (0,255) or final.histogram()[8:]!=scaled.getchannel('A').histogram()[8:]:
        raise ValueError('The export cropped visible art or lost transparency')
    output_bounds = final.point(lambda v:255 if v>=16 else 0).getbbox()
    if not 160 <= output_bounds[3]-output_bounds[1] <= 182:
        raise ValueError(f'Pose scale inconsistent with the existing sprites: {output_bounds}')
    visible_boot = output_bounds[3] - 1
    if not 10 <= GROUND[1] - visible_boot <= 14:
        raise ValueError(f'Visible boots miss the required airborne clearance: {output_bounds}')
    return rendered, (origin[0]+round(x*scale),lowest), output_bounds


def thumb(sprite):
    frame=Image.new('RGBA',(128,133),'#22483d')
    raster=sprite.convert('RGBA')
    alpha=raster.getchannel('A').point(lambda value: value if value>=8 else 0)
    raster.putalpha(alpha)
    ImageDraw.Draw(frame).line((4,112,123,112),fill='#809184')
    frame.alpha_composite(raster.resize((128,128),Image.Resampling.LANCZOS))
    return frame.convert('RGB')


def gif(folder, name, frames, seq, check):
    buffer=BytesIO()
    frames[0].save(buffer,'GIF',save_all=True,append_images=frames[1:],loop=0,duration=TIMING)
    raw=buffer.getvalue()
    with Image.open(BytesIO(raw)) as dec:
        if dec.n_frames!=len(frames):
            raise ValueError(f'An animation frame was dropped: {name}')
        for i,delay in enumerate(TIMING):
            dec.seek(i)
            if dec.info['duration']!=delay:
                raise ValueError(f'Preview duration mismatch: {name}')
    return {**write(folder/name,raw,check),'order':seq,'previewDurationMs':TIMING}


def previews(folder, hero, normalized, check):
    panel=Image.new('RGB',(552,317),'#22483d')
    labels=ImageDraw.Draw(panel)
    font=ImageFont.load_default(size=11)
    inputs=[]
    loops=[]
    for row,direction in enumerate(('e','w')):
        previous=[]
        for old in (1,2):
            path=ROOT / f'assets/characters/classics-independent-run-v{old}' / hero / f'{direction}.png'
            raw=path.read_bytes()
            ref=describe(path,raw)
            inputs.append(ref)
            with Image.open(BytesIO(raw)) as source:
                previous.append((source.convert('RGBA'),ref['file']))
        groups=(previous[0],(normalized[row*2],f'{NAMES[row*2]}.png'),
                previous[1],(normalized[row*2+1],f'{NAMES[row*2+1]}.png'))
        frames=[thumb(sprite) for sprite,_ in groups]
        labels.text((25,row*151+45),direction.upper(),font=font,fill='#fbebc6',anchor='mm')
        for idx,(frame,caption) in enumerate(zip(frames,('Contact A','Air A','Contact B','Air B'),strict=True)):
            x=40+idx*128
            y=row*151
            panel.paste(frame,(x,y))
            labels.text((x+64,y+137),caption,font=font,fill='#fbebc6',anchor='mm')
        loops.append(gif(folder,f'{direction}-loop.gif',frames,[path for _,path in groups],check))
    return {'contact':png(folder/'run-cycle-preview.png',panel,check),'loops':loops,'seamInputs':inputs}


def export(folder,check):
    registration=json.loads((folder/'registration.json').read_bytes())
    hero=registration['identity']
    src=folder/'master-v1.png'
    source,refs=provenance(src)
    cut_top,cut_bottom,cut_y=registration['cutsTopXBottomXY']
    frames,figures,corrections=[],[],[]
    atlas=Image.new('RGBA',(SIZE*2,SIZE*2))
    with Image.open(src) as image:
        if image.mode!='RGBA':
            raise ValueError('A transparent RGBA master is required')
        rects=((0,0,cut_top,cut_y),(cut_top,0,image.width,cut_y),
               (0,cut_y,cut_bottom,image.height),(cut_bottom,cut_y,image.width,image.height))
        for idx,(name,box,coordinates) in enumerate(zip(NAMES,rects,registration['poses'],strict=True)):
            frame_source=source
            if 'override' in coordinates:
                repair=folder/coordinates['override']
                frame_source,repair_refs=provenance(repair)
                corrections.append({'frame':name,'source':frame_source,'imageInputs':repair_refs})
                with Image.open(repair) as replacement:
                    box=(0,0,*replacement.size)
                    sprite,boot,bounds=pose(replacement,box,coordinates,coordinates['scale'])
            else:
                sprite,boot,bounds=pose(image,box,coordinates,registration['scale'])
            figures.append(sprite)
            x,y=(idx%2)*SIZE,(idx//2)*SIZE
            atlas.paste(sprite,(x,y))
            png_record=png(folder/(name+'.png'),sprite,check)
            frames.append({**png_record,'id':name,'direction':name[0].upper(),'size':(SIZE,SIZE),
                           'atlasRectXYWH':(x,y,SIZE,SIZE),'sourceFile':frame_source['file'],
                           'sourceRectLTRB':box,'visibleLTRB':bounds,
                           'groundAnchorTopLeftPx':GROUND,'lowestBootSampleTopLeftPx':boot,
                           'bootLiftPx':GROUND[1]-boot[1],'visibleLiftPx':GROUND[1]-(bounds[3]-1),'contact':False})
    for i,sprite in enumerate(figures):
        x,y=frames[i]['atlasRectXYWH'][:2]
        if atlas.crop((x,y,x+SIZE,y+SIZE)).tobytes()!=sprite.tobytes():
            raise ValueError('Atlas re-slicing changed pixels')
    if len({x['sha256'] for x in frames})!=len(NAMES):
        raise ValueError('Some of the airborne frames contain identical sprite data')
    manifest={'schemaVersion':1,'identity':hero,'source':source,'imageInputs':refs,'correctedSources':corrections,
              'frames':frames,'groundAnchorTopLeftPx':GROUND,'pivotBottomLeftNormalized':(.5,.125),
              'atlas':{**png(folder/'run-air-atlas.png',atlas,check),'size':atlas.size},
              'preview':previews(folder,hero,figures,check),'userVisualAccepted':False,'liveTimingAssigned':False}
    write(folder/'manifest.json',(json.dumps(manifest,indent=2)+'\n').encode(),check)
    print(f'{hero}: 4 RGBA airborne poses, exact atlas slice replay, 2 four-phase cycles')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    export(HERE,parser.parse_args().check)


if __name__=='__main__':
    main()
