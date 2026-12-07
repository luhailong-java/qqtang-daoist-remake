"""Pack the five original aura layers for registered cap forge recipes."""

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
SHARED = FORGE['SHARED']
FIT,IO,CODEC,READER,STOCK,PREFIX = (FORGE[k] for k in ('FIT','IO','CODEC','READER','STOCK','PREFIX'))
COLORS = FORGE['COLORS']
EFFECT_DIR = FORGE['DIR']
SKY = 'assets/effects/spring-sky-bubble-landing-v1/'
SOURCE = {
    'star': (SKY+'01-cue.png',(199,151,220,177)),
    'pearl': (SKY+'01-cue.png',(186,160,200,178)),
    'rice': (SKY+'02-descend.png',(120,15,145,76)),
    'wind-left': (SKY+'02-descend.png',(11,40,99,215)),
    'wind-right': (SKY+'02-descend.png',(164,40,246,215)),
    'crest': ('assets/effects/states/rescue-upper-cloud-arc/00.png',None),
    'crescent': ('assets/effects/spring-player-event-motion-v1/rescued-02-peak.png',(0,0,193,146)),
}
LAYERS = {
    151: ('orbiting-cap-pearls',(190,166), ('#302d2a','#9c907e'),(43,39,37)),
    152: ('tinted-cap-halo',(190,167),('#777572','#fffdf5'),(150,146,138)),
    153: ('broad-cap-curl',(164,143),('#7f7770','#fffaf0'),(133,129,123)),
    154: ('short-cap-star',(47,96),('#918984','#fffdf7'),(143,140,132)),
    155: ('long-cap-sweep',(79,112),('#aaa19a','#fffdf5'),(153,145,137)),
}


def expected_ids(form,dye):
    layered = dye in ('blue','green','purple')
    return {
        1: (154,), 2: (155,155) if layered else (155,),
        3: (155,154,155) if layered else (155,154), 4: (153,),
        5: (151,) if dye=='black' else (151,151) if dye=='white' else (151,152),
    }[form]


def consumers(client):
    selector = 'QQTSection.dll'
    registration = 'config/avatarforge.ini'
    expected = {EFFECT_DIR+f'cap{form}_{color}.eff':expected_ids(form,color)
                for form in range(1,6) for color in COLORS}
    descriptors = {}
    with ZipFile(FIT['ARCHIVE']) as archive:
        config, dll = (archive.read(PREFIX+path) for path in (registration,selector))
        forms = re.findall(rb'^form\.([1-5])\s*=\s*(cap[1-5])\r?$',config,re.M)
        colors = re.findall(rb'^color\.([0-5])\s*=\s*([a-z]+)\r?$',config,re.M)
        if (tuple(x.decode() for _,x in forms)!=tuple(f'cap{i}' for i in range(1,6))
            or tuple(x.decode() for _,x in colors)!=COLORS
            or b'object/avatareffect/effect/%s_%s.eff\0' not in dll
            or b'ui_UpdateAvatarEffect(%d, %d, %d, %d,\'%s\')\0' not in dll):
            raise ValueError('Cap forge setup differs from the expected active selector')
        if client:
            for path,original in ((registration,config),(selector,dll)):
                if (client/path).read_bytes()!=original:
                    raise ValueError('Native selector or its cap configuration differ')
        for member in archive.namelist():
            if not member.startswith(PREFIX) or not member.endswith('.eff'):
                continue
            raw = archive.read(member)
            if not re.search(rb"['\"]magic15[1-5]['\"]",raw):
                continue
            path = member.removeprefix(PREFIX)
            version,tracks,order = ast.literal_eval(raw.decode('ascii'))
            if (version!=9 or tuple(h[0] for h,_ in tracks)!=expected.get(path)
                or any(h[1][0]!=f'magic{h[0]}' or h[1][2]!=100 or [k[0] for k in keys]!=[0,1200]
                       for h,keys in tracks)):
                raise ValueError('Unexpected cap effect consumer '+path)
            if client and (client/path).read_bytes()!=raw:
                raise ValueError('Current cap recipe differs '+path)
            descriptors[path] = {'path':path,'sha256':IO['digest'](raw),'drawOrder':order,
                                 'tracks':[{'id':h[0],'originalTrack':h,'keys':keys} for h,keys in tracks]}
    if set(descriptors)!=set(expected):
        raise ValueError('The expected thirty cap forge recipes were not found')
    return {'registration':{'path':registration,'sha256':IO['digest'](config)},
            'selector':{'path':selector,'sha256':IO['digest'](dll)},'recipes':descriptors}


def read_parts():
    result = {}
    for name,(file,region) in SOURCE.items():
        path = ROOT/file
        with Image.open(path) as original:
            if original.mode!='RGBA' or original.getchannel('A').getextrema()[0]!=0:
                raise ValueError('Expected a transparent, owned effect '+file)
            bounds = region or (0,0,*original.size)
            source = original.crop(bounds)
            alpha = source.getchannel('A')
            contour = alpha.point(lambda a:255 if a>=40 else 0).getbbox()
            if not contour:
                raise ValueError('Source effect feature missing '+name)
        result[name] = (source.crop(contour),{'art':IO['record'](path),'sourceCellLTRB':bounds,'insetLTRB':contour})
    return result


def layout(ident,index):
    angle = tau*index/12
    if ident in (151,152):
        orbit = [(angle+step*tau/3,.29,.33) for step in range(3)]
        if ident==151:
            return [('star' if i==0 else 'pearl',.5+rx*cos(a),.48+ry*sin(a),.095,.12,12*i+index*9)
                    for i,(a,rx,ry) in enumerate(orbit)]+[
                    ('rice',.5+.43*cos(angle+1.7),.5+.33*sin(angle+1.7),.055,.16,index*13)]
        # Separate tinted aura follows the same orbital phases as the neutral
        # glints. The wider owned wind strokes produce a soft second layer.
        return [('wind-left' if i%2==0 else 'wind-right',.5+rx*.69*cos(a),.49+ry*.69*sin(a),
                 .39,.77,index*9+(-33,54,15)[i]) for i,(a,rx,ry) in enumerate(orbit)]
    if ident==153:
        return [
            ('crescent',.52+.21*cos(angle),.32+.13*sin(angle),.34,.18,20+index*15),
            ('crest',.48-.23*cos(angle),.62-.17*sin(angle),.55,.22,-19+index*13),
            ('pearl',.50+.43*cos(angle+1.3),.55+.4*sin(angle+1.3),.10,.11,index*16)]
    if ident==154:
        return [
            ('star',.48+.11*cos(angle),.44+.09*sin(angle),.68,.76,6*index),
            ('pearl',.26,.72,.22,.22,0),('rice',.78,.26,.18,.32,30)]
    # The faint shared sweep travels up and past the cap flare. Its last
    # native position never exceeds the A32 threshold.
    return [
        ('wind-right',.55+.16*cos(angle),.50,.58,.88,-13+index*4),
        ('rice',.32+.13*sin(angle),.72,.13,.29,24+index*2)]


def render(ident,index,parts,original):
    _,_,palette,falloff = LAYERS[ident]
    alpha_stats = IO['measure'](original)
    bounds = alpha_stats['32']['bounds'] or alpha_stats['8']['bounds']
    left,top,right,bottom = bounds
    width,height = right-left,bottom-top
    field = Image.new('RGBA',(width,height))
    lineage = []
    for name,x,y,w,h,rotation in layout(ident,index):
        source,record = parts[name]
        luma = ImageOps.colorize(source.convert('L'),*palette).convert('RGBA')
        luma.putalpha(source.getchannel('A'))
        tile = luma.convert('RGBa').resize((max(1,round(w*width)),max(1,round(h*height))),Image.Resampling.LANCZOS)
        tile = tile.rotate(rotation,Image.Resampling.BICUBIC,expand=True).convert('RGBA')
        offset = (round(width*x-tile.width/2),round(height*y-tile.height/2))
        field.alpha_composite(tile,offset)
        lineage.append({**record,'piece':name,'insetPlacementXY':offset,'placementSize':tile.size,
                        'rotationDegrees':rotation,'palette':palette})
    canvas = Image.new('RGBA',original.size)
    canvas.paste(field,(left,top))
    fitted = SHARED['fit_opacity'](canvas,original.getchannel('A'),falloff,qi_hand=ident!=152)
    return fitted,{'visibleInlayLTRB':bounds,'ownedElements':lineage}


def preview(decoded,bindings,check):
    contact = Image.new('RGB',(1152,1010),'#203a31')
    pen = ImageDraw.Draw(contact)
    for row,form in enumerate(range(1,6)):
        top = row*202
        pen.text((9,top+5),f'Cap {form} | sample 05 | original recipe dyes',fill='#f1e6c1')
        for col,dye in enumerate(COLORS):
            left = col*192
            path = EFFECT_DIR+f'cap{form}_{dye}.eff'
            pen.rectangle((left,top+108,left+191,top+201),fill='#b9a77f')
            pen.text((left+7,top+19),dye,fill='#f1e6c1')
            pen.text((left+7,top+110),dye,fill='#3f4b3e')
            icon = Image.new('RGBA',(192,160))
            for track in bindings['recipes'][path]['tracks']:
                frame,image = decoded[track['id']][5]
                _,((move_x,move_y,_),(scale_x,scale_y),heading,rgb,opacity) = track['keys'][0]
                r,g,b,a = image.split()
                tinted = [channel.point(lambda value,v=v:round(value*v/255))
                          for channel,v in zip((r,g,b),rgb,strict=True)]
                layer = Image.merge('RGBA',(*tinted,a.point(lambda value:round(value*opacity))))
                if (scale_x,scale_y)!=(1,1):
                    size = (max(1,round(layer.width*abs(scale_x))),max(1,round(layer.height*abs(scale_y))))
                    layer = layer.resize(size,Image.Resampling.LANCZOS)
                if heading:
                    layer = layer.rotate(heading,Image.Resampling.BICUBIC,expand=True)
                x,y = frame['frameOffset']
                icon.alpha_composite(layer,(round(96+x+move_x),round(151+y+move_y)))
            tile = icon.resize((90,75),Image.Resampling.LANCZOS)
            for y in (top+30,top+124):
                contact.paste(tile,(left+(192-tile.width)//2,y),tile)
    return IO['png_write'](HERE/'native-review.png',contact,check)


def timeline_preview(decoded,check):
    image = Image.new('RGB',(784,945),'#2b4438')
    pen = ImageDraw.Draw(image)
    for row,(ident,values) in enumerate(decoded.items()):
        y = row*189
        pen.text((6,y+7),f'magic{ident:04d}',fill='#f6e9bf')
        for column,index in enumerate((0,4,8,11)):
            _,frame = values[index]
            x = column*196
            image.paste(frame,(x+(196-frame.width)//2,y+19+(166-frame.height)//2),frame)
            pen.text((x+9,y+169),f'{index*100} ms',fill='#f6e9bf')
    return IO['png_write'](HERE/'timeline-preview.png',image,check)


def build(client,check):
    bindings = consumers(client)
    art = read_parts()
    package,_,entries = FIT['package'](STOCK)
    packed = {SHARED['normalize_path'](entry['path']):entry for entry in entries}
    outputs,sources,render_evidence,reviews = [],[],[],{}
    for ident,(label,size,palette,_) in LAYERS.items():
        native = f'object/magic/magic{ident:04d}.img'
        if client and (client/native).exists():
            raise ValueError('A loose file masks the cap aura '+native)
        entry = packed[native]
        raw,stream = READER.unpack_resource(package,entry)
        metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
        if (metadata['frameCount'],tuple(metadata['declaredCanvas']),metadata['directions'])!=(12,size,1):
            raise ValueError('Unexpected cap frame contract '+native)
        registration,original,painted = {},{},{}
        for frame in metadata['frames']:
            index = frame['index']
            if frame['empty'] or frame['pixelMode']!=3:
                raise ValueError('Expected an active RGB565/A5 cap aura slot')
            original[index] = CODEC['decode_native_frame'](raw,frame)
            painted[index],registration[index] = render(ident,index,art,original[index])
        binary,_,decode = CODEC['replace_frames'](raw,painted)
        if IO['framing'](raw,metadata['frames'])!=IO['framing'](binary,metadata['frames']):
            raise ValueError('Native cap framing changed')
        frames,proof = [],[]
        reviews[ident] = {}
        for frame,image in decode:
            index = frame['index']
            source = original[index]
            alpha = image.getchannel('A').histogram()
            if (alpha!=source.getchannel('A').histogram() or IO['measure'](image)!=IO['measure'](source)
                or image.tobytes()==source.tobytes()):
                raise ValueError(f'Cap alpha coverage or original art validation failed {ident}/{index}')
            asset = IO['png_write'](HERE/'frames'/str(ident)/f'{index:02d}.png',image,check)
            frames.append({'index':index,**asset})
            proof.append({'index':index,'art':asset,'nativeOffset':frame['frameOffset'],
                          'a8andA32':IO['measure'](image),'totalOpacity':sum(n*i for i,n in enumerate(alpha)),
                          **registration[index]})
            reviews[ident][index] = (frame,image)
        if len({entry['sha256'] for entry in frames})!=12:
            raise ValueError('The 12 independently drawn positions must stay distinct '+native)
        scope = {'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
        outputs.append({**scope,**IO['write'](HERE/Path(native).name,binary,check),'frames':frames})
        sources.append({**scope,'sourcePackageEntry':entry,'sourceCompressedSha256':stream,'metadata':metadata})
        render_evidence.append({'nativePath':native,'purpose':label,'palette':palette,'frames':proof})
    image = preview(reviews,bindings,check)
    timeline = timeline_preview(reviews,check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'ownedSourceComposition':True,'binding':bindings,
                                             'resources':render_evidence,'review':image,'timeline':timeline},check)
    return outputs,sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('forge-cap-fixture-v1','forge-cap-live-v1'),default='forge-cap-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items,sources = build(args.verify_client,args.check)
    pack,index,rows = FIT['package'](args.base_data)
    staged = {SHARED['normalize_path'](row['path']):row for row in rows}
    for source in sources:
        row = staged[source['nativePath']]
        raw,stream = READER.unpack_resource(pack,row)
        if (row,IO['digest'](raw),stream)!=(source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError('Proposed base altered cap resource '+source['nativePath'])
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':IO['digest'](pack)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    ref = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Spring cap forge aura layers',
                               'sourceContract':ref,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified five cap aura layers, 60 drawable frames, and 30 registered cap recipes.')


if __name__=='__main__':
    main()
