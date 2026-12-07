"""Build registered torso forge auras from original tapered Spring light ribbons."""

import argparse
import ast
from math import cos, sin, tau
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FORGE = runpy.run_path(str(HERE.parent/'spring-native-forge-bubble-bursts-v1/prepare.py'))
FIT,IO,CODEC,READER,STOCK,PREFIX = (FORGE[k] for k in ('FIT','IO','CODEC','READER','STOCK','PREFIX'))
SHARED, COLORS, EFFECT_DIR = (FORGE[k] for k in ('SHARED','COLORS','DIR'))
PULSE = 'assets/effects/spring-bubble-placement-pulse-v1/'
FALL = 'assets/effects/spring-sky-bubble-landing-v1/'
SOURCE = {
    'front ribbon': (PULSE+'02-pulse.png', (21,200,236,240)),
    'rear ribbon': (PULSE+'02-pulse.png', (21,159,236,201)),
    'west taper': (PULSE+'03-release.png', (12,173,120,230)),
    'east taper': (PULSE+'03-release.png', (139,173,246,230)),
    'piercing glint': (FALL+'01-cue.png', (201,155,217,174)),
    'seed glint': (FALL+'01-cue.png', (190,164,198,173)),
}
NAMES = {145:'single waist sweep',146:'two independent sweeps',147:'crossed ribbons',148:'three orbital ribbons',
         149:'three orbital ribbons with light grains',150:'registered dark companion plate'}
TINT = {'black':(0,0,0), 'white':(255,255,255), 'blue':(0,128,255), 'red':(255,128,0),
        'green':(0,255,128), 'purple':(128,0,255)}
RESAMPLE = Image.Resampling.LANCZOS


def recipes_for(form,dye):
    if form == 5 and dye not in ('black','white'):
        return ((150,-2,(255,255,255),1),(149,-1,TINT[dye],1))
    effect = 144+form
    standard = (effect,-1,TINT[dye],1)
    if form in (2,3,4) and dye in ('blue','purple'):
        return (standard,(effect,-1,TINT[dye],0.5 if dye=='purple' and form in (2,4) else 1))
    return (standard,)


def source_bindings(client):
    registration = 'config/avatarforge.ini'
    selector = 'QQTSection.dll'
    target = {EFFECT_DIR+f'body{form}_{dye}.eff':(dye,recipes_for(form,dye))
              for form in range(1,6) for dye in COLORS}
    complete = {}
    with ZipFile(FIT['ARCHIVE']) as archive:
        config,dll = (archive.read(PREFIX+path) for path in (registration,selector))
        forms = re.findall(rb'^form\.(?:6|7|8|9|10)\s*=\s*(body[1-5])\r?$',config,re.M)
        colors = re.findall(rb'^color\.[0-5]\s*=\s*([a-z]+)\r?$',config,re.M)
        body = re.search(rb'\[forgetype\.2\]\s*typename\s*=\s*body\s*(.*?)(?=\[forgetype\.3\])',config,re.S)
        equipment = [int(item) for row in re.findall(rb'item\.\d+\s*=\s*([0-9 ]+)', body[1] if body else b'')
                     for item in row.split()]
        call = b"ui_UpdateAvatarEffect(%d, %d, %d, %d,'%s')\0"
        route = b'object/avatareffect/effect/%s_%s.eff\0'
        if ([word.decode() for word in forms] != [f'body{i}' for i in range(1,6)]
                or tuple(word.decode() for word in colors)!=COLORS or len(set(equipment))!=401 or len(equipment)!=401
                or call not in dll or route not in dll):
            raise ValueError('Original body routing registration is different')
        if client and any((client/file).read_bytes()!=value for file,value in ((registration,config),(selector,dll))):
            raise ValueError('Target torso forge routing is different')
        for member in archive.namelist():
            if not (member.startswith(PREFIX) and member.endswith('.eff')):
                continue
            raw = archive.read(member)
            if not re.search(rb"['\"]magic(?:14[5-9]|150)['\"]",raw):
                continue
            path = member.removeprefix(PREFIX)
            if path not in target:
                raise ValueError('Unexpected original torso layer consumer '+path)
            dye,expected = target[path]
            version, tracks, ordering = ast.literal_eval(raw.decode('ascii'))
            if version!=9 or ordering!=[1,0] or len(tracks)!=len(expected):
                raise ValueError('Torso forge track count or order differs '+path)
            for (slot,keys),(ident,mode,tint,opacity) in zip(tracks,expected,strict=True):
                header=(ident,(f'magic{ident}',0,100,mode),(0,) if dye=='black' else (1,),(0,),1,(0,0))
                state=((0,0,0),(1,1),0,tint,opacity)
                if slot!=header or keys!=[[0,state],[1200,state]]:
                    raise ValueError('Torso forge tint, time or blend flags differ '+path)
            if client and (client/path).read_bytes()!=raw:
                raise ValueError('Target recipe has different bytes '+path)
            complete[path]={'sha256':IO['digest'](raw),'tracks':[{'slot':slot,'keys':keys} for slot,keys in tracks],
                            'ordering':ordering,'dye':dye}
    if complete.keys()!=target.keys():
        raise ValueError('Expected thirty torso forge recipes')
    return {'registration':{'file':registration,'sha256':IO['digest'](config),'eligibleBodyIds':equipment},
            'selector':{'file':selector,'sha256':IO['digest'](dll),'nameFormat':route[:-1].decode(),
                        'updateCall':call[:-1].decode()}, 'recipes':complete}


def read_art():
    parts, evidence = {},{}
    for name,(file,crop) in SOURCE.items():
        path = ROOT/file
        with Image.open(path) as sheet:
            if sheet.mode!='RGBA':
                raise ValueError('Expected a project-owned transparent effect '+file)
            tile=sheet.crop(crop)
        alpha=tile.getchannel('A')
        box=alpha.point([255 if a>=16 else 0 for a in range(256)]).getbbox()
        if box is None:
            raise ValueError('No cutout light ribbon '+name)
        body=tile.crop(box)
        light=ImageOps.colorize(body.convert('L'),'#9b9c94','#fffdf8')
        light.putalpha(body.getchannel('A'))
        parts[name]=light.convert('RGBa')
        evidence[name]={'asset':IO['record'](path),'crop':crop,'boundsInCrop':box,
                        'sourceGeneration':IO['record'](path.parent/'master-v1.png.generation.json')}
    return parts,evidence


def layout(ident, index):
    angle=tau*index/12
    bow=cos(angle)
    pitch=sin(angle)
    if ident==145:
        art='front ribbon' if index in (0,1,2,9,10,11) else 'rear ribbon'
        return [(art,.50,.5,.98,.71,-7*pitch,1.0)]
    if ident==146:
        return [('front ribbon',.49,.62+.10*pitch,.98,.56,8*bow,.92),
                ('rear ribbon',.51,.37-.10*pitch,.95,.53,-8*bow,.78)]
    tilt = 27 if ident==147 else 31
    orbit = [('front ribbon',.49,.51+.1*bow,.93,.48,tilt+10*pitch,.96),
             ('rear ribbon',.51,.47-.1*bow,.92,.48,-tilt+10*pitch,.84)]
    if ident>=148:
        mid=.54+.062*bow
        orbit.extend([
            ('west taper',.28+.035*pitch,mid-.04,.54,.35,9*bow,.85),
            ('east taper',.73+.035*pitch,mid+.02,.51,.32,9*bow,.84),
        ])
    if ident==149:
        for j in range(11):
            a=j*tau/11+angle*.44
            x=.5+.43*cos(a)
            y=.58+.34*sin(1.5*a+j*.8)
            length=.074+.049*(.5+.5*sin(angle*1.5+j))
            orbit.append(('piercing glint' if j%2==0 else 'seed glint',x,y,length,length,11*j+5*index,.99))
    return orbit


def paint(ident,index,original,parts):
    alpha=original.getchannel('A')
    x0,y0,x1,y1=IO['measure'](original)['32']['bounds']
    width,height=x1-x0,y1-y0
    canvas=Image.new('RGBA',original.size)
    proof=[]
    for key,x,y,w,h,rotation,opacity in layout(ident,index):
        strip=parts[key].resize((max(1,round(w*width)),max(1,round(h*height))),RESAMPLE)
        sprite=strip.rotate(rotation,Image.Resampling.BICUBIC,expand=True).convert('RGBA')
        sprite.putalpha(sprite.getchannel('A').point([round(a*opacity) for a in range(256)]))
        left=x0+round(x*width-sprite.width/2)
        top=y0+round(y*height-sprite.height/2)
        canvas.alpha_composite(sprite,(left,top))
        proof.append({'sourcePart':key,'xywh':[left,top,*sprite.size],'rotation':rotation,'opacity':opacity})
    output=SHARED['fit_opacity'](canvas,alpha,(234,232,225),qi_hand=True)
    return output, {'sourceParts':proof,'nativeCoreWindow':[x0,y0,x1,y1]}


def dark_companion(authored,original):
    # The source supplies only average neutrals per opacity level. Coverage and placement
    # come directly from the same freshly composed paint used by the coloured companion.
    sums,counts=[[0,0,0] for _ in range(256)],[0]*256
    for rgb in original.get_flattened_data():
        a=rgb[3]
        counts[a]+=1
        for i,v in enumerate(rgb[:3]):
            sums[a][i]+=v
    grades=[tuple(round(v/max(1,counts[a])) for v in rgb) for a,rgb in enumerate(sums)]
    out=Image.new('RGBA',authored.size)
    out.putdata([(*grades[a],a) if a else (0,0,0,0) for a in authored.getchannel('A').tobytes()])
    return out


def average_palette(image):
    pixels=list(image.get_flattened_data())
    result={}
    for cutoff in (8,32,128):
        visible=[pixel[:3] for pixel in pixels if pixel[3]>=cutoff]
        result[cutoff]=[round(sum(channel)/len(channel),3) for channel in zip(*visible,strict=True)]
    return result


def build_reviews(decoded,bindings,check):
    sw,sh=133,140
    board=Image.new('RGB',(sw*len(COLORS),sh*5*2),'#223b32')
    board.paste('#dec59a',(0,sh*5,board.width,board.height))
    draw=ImageDraw.Draw(board)
    for ix, form in enumerate(range(1,6)):
        for column,dye in enumerate(COLORS):
            recipe=bindings['recipes'][EFFECT_DIR+f'body{form}_{dye}.eff']
            for y in (ix*sh,(5+ix)*sh):
                x=column*sw
                draw.text((x+5,y+7),f'body {form} / {dye}', fill='#fff1d0' if y<sh*5 else '#242e28')
                for descriptor in recipe['tracks']:
                    ident=descriptor['slot'][0]
                    frame,icon=decoded[ident][5]
                    tint,opacity=descriptor['keys'][0][1][-2:]
                    rgb=icon.convert('RGB').point([round(v*c/255) for c in tint for v in range(256)])
                    alpha=icon.getchannel('A').point([round(v*opacity) for v in range(256)])
                    x0,y0=frame['frameOffset']
                    board.paste(rgb,(x+sw//2+x0,y+106+y0),alpha)
    timeline=Image.new('RGB',(780,630),'#233c32')
    draw=ImageDraw.Draw(timeline)
    for row,(ident,frames) in enumerate(decoded.items()):
        for column,index in enumerate((0,2,4,6,8,11)):
            frame,sprite=frames[index]
            x,y=column*130,row*105
            draw.text((x+4,y+4),f'{ident} / {index*100} ms',fill='#f7e6bd')
            timeline.paste(sprite,(x+65+frame['frameOffset'][0],y+93+frame['frameOffset'][1]),sprite)
    return (IO['png_write'](HERE/'native-review.png',board,check),
            IO['png_write'](HERE/'timeline-preview.png',timeline,check))


def build(args):
    bindings=source_bindings(args.verify_client)
    pieces,provenance=read_art()
    base,index,official_index=FIT['package'](args.base_data)
    stock,_,reference_index=FIT['package'](STOCK)
    original,current=({row['path'].replace('\\','/').casefold():row for row in rows}
                      for rows in (reference_index,official_index))
    output,contracts,records,decoded,old_149=[],[],[],{},[]
    for ident,purpose in NAMES.items():
        native=f'object/magic/magic{ident:04d}.img'
        row=original[native]
        raw,compressed=READER.unpack_resource(stock,row)
        if (row!=current[native] or READER.unpack_resource(base,current[native])!=(raw,compressed)
                or args.verify_client and (args.verify_client/native).exists()):
            raise ValueError('The intended body resource no longer occupies the source slot '+native)
        container,_=CODEC['inspect_native'](raw,metadata_only=True)
        frames=container['frames']
        if (len(frames)!=12 or container['directions']!=1 or container['version']!=65536
                or container['trailingByteLength'] or any(f['empty'] or f['pixelMode']!=3 for f in frames)):
            raise ValueError('The source body frame structure changed '+native)
        poses,records_by_frame,old={},[],[]
        for frame in frames:
            i=frame['index']
            source=CODEC['decode_native_frame'](raw,frame)
            old.append(source)
            if ident==149:
                old_149.append(source.getchannel('A').tobytes())
            if ident==150:
                prior,visible=decoded[149][i]
                if old_149[i]!=source.getchannel('A').tobytes() or prior['frameOffset']!=frame['frameOffset']:
                    raise ValueError('The two native companion plates lost their original exact co-registration')
                poses[i]=dark_companion(visible,source)
                records_by_frame.append({'sharedAlphaFrom':f'frames/149/{i:02d}.png'})
            else:
                poses[i],proof=paint(ident,i,source,pieces)
                records_by_frame.append(proof)
        binary,_,frames_decoded=CODEC['replace_frames'](raw,poses)
        encoded,_=CODEC['inspect_native'](binary,metadata_only=True)
        if len(binary)!=len(raw) or IO['framing'](binary,encoded['frames'])!=IO['framing'](raw,frames):
            raise ValueError('Native body container non-pixel bytes changed')
        decoded[ident]=frames_decoded
        pngs=[]
        for prior,tpl, (frame,image),after,proof in zip(old,frames,frames_decoded,encoded['frames'],records_by_frame,strict=True):
            i=frame['index']
            alpha=image.getchannel('A')
            if (alpha.histogram()!=prior.getchannel('A').histogram() or IO['measure'](image)!=IO['measure'](prior)
                    or after['encodedPixelSha256']==tpl['encodedPixelSha256']
                    or ident==150 and alpha.tobytes()!=decoded[149][i][1].getchannel('A').tobytes()):
                raise ValueError(f'Native visibility, content or companion plate changed {ident}/{i}')
            asset=IO['png_write'](HERE/'frames'/str(ident)/f'{i:02d}.png',image,args.check)
            pngs.append({'index':i,**asset})
            proof.update({'index':i,'size':image.size,'signedNativeOrigin':frame['frameOffset'],
                          'pixelArt':asset,'a8andA32':IO['measure'](image),'alphaHistogram':alpha.histogram()})
            if ident == 150:
                input_palette, output_palette = average_palette(prior), average_palette(image)
                if any(abs(a-b)>5 for level in input_palette for a,b in zip(input_palette[level],output_palette[level],strict=True)):
                    raise ValueError(f'Torso dark companion brightness changed 150/{i}')
                proof.update({'sourcePaletteByOpacity':input_palette,'outputPaletteByOpacity':output_palette})
        if len({row['sha256'] for row in pngs})!=12:
            raise ValueError('Every torso position needs independent art '+native)
        record={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
        output.append({**record,**IO['write'](HERE/Path(native).name,binary,args.check),'frames':pngs})
        contracts.append({**record,'sourcePackageEntry':row,'sourceCompressedSha256':compressed,'metadata':container})
        records.append({'nativePath':native,'purpose':purpose,'frames':records_by_frame})
    review,timeline=build_reviews(decoded,bindings,args.check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'sourceArt':provenance,'binding':bindings,
                     'resources':records,'review':review,'timeline':timeline},args.check)
    folder=HERE/args.overlay
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](base)},'sourceIndex':{'sha256':IO['digest'](index)},'items':contracts}
    source=IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest=folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Spring torso forge auras',
                    'sourceContract':source,'items':output},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Six body aura layers, 72 source positions and all 30 tint recipes verified.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('forge-body-fixture-v1','forge-body-live-v1'),default='forge-body-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    build(parser.parse_args())
