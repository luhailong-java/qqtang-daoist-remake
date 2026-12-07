"""Export the breathing aura and delayed moon flare shared by native recipes."""

import argparse
import ast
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
EVENTS = ROOT/'assets/effects/spring-player-event-motion-v1'
ALIASES = ('B0SS_xuli','gaiyazhizhong','heiweicao','xuli','zhuhebin','zuhe2','zuhebin')
LAYERS = {
    7: ((110,100),'respawn',(.25,.47,.7,1,1.16,1.39,1.64,.20,.42,.67,.97,1.25,1.45,1.73,2),
        ('#3b2823','#d3ab76'), (76,56,49)),
    79: ((107,117),'rescued',(0,1,1.52,2),('#635951','#fffbe9'),(113,103,91)),
}
KEYS = ('01-enter','02-peak','03-release')


def verified_consumers(client):
    forge = FORGE['lookup_bindings'](client)
    expected = {f'effect/{name}.eff':(7,) for name in ALIASES}
    for color in FORGE['COLORS']:
        expected[FORGE['DIR']+f'bomb4_{color}.eff'] = (7,)
        expected[FORGE['DIR']+f'bomb5_{color}.eff'] = (79,7)
    records = {}
    with ZipFile(FIT['ARCHIVE']) as archive:
        for member in archive.namelist():
            if not (member.startswith(PREFIX) and member.endswith('.eff')):
                continue
            raw = archive.read(member)
            if not re.search(rb"['\"]magic(7|79)['\"]",raw):
                continue
            native = member.removeprefix(PREFIX)
            version,tracks,order = ast.literal_eval(raw.decode('ascii'))
            subset = [(track,keys) for track,keys in tracks if track[1][0] in ('magic7','magic79')]
            if version!=9 or tuple(h[0] for h,_ in subset)!=expected.get(native):
                raise ValueError('Unexpected secondary effect consumer '+native)
            if client and (client/native).read_bytes()!=raw:
                raise ValueError('Current effect descriptor differs '+native)
            records[native] = {
                'path':native,'sha256':IO['digest'](raw),'drawOrder':order,
                'registration':'avatarforge.ini and QQTSection.dll' if native in forge['descriptors'] else 'archived shared alias',
                'tracks':[{'id':h[0],'intervalMs':h[1][2],'originalTrack':h,
                           'keys':keys} for h,keys in subset]}
    if set(records)!=set(expected):
        raise ValueError('Missing one or more secondary effect descriptor aliases')
    main_tracks = {
        path:desc['tracks'][0] for path,desc in forge['descriptors'].items()
        if path in records and desc['tracks'][0]['imageId']==167
    }
    return {'forgeSelector':forge['selector'],'forgeRegistration':forge['registration'],'descriptors':records,
            'overlapReviewMainTracks':main_tracks}


def load_owned(stem,palette):
    phase_sources = []
    for key in KEYS:
        path = EVENTS/f'{stem}-{key}.png'
        with Image.open(path) as source:
            if source.mode!='RGBA' or source.getchannel('A').getextrema()[0]!=0:
                raise ValueError('Owned event layer has no alpha '+str(path))
            alpha = source.getchannel('A')
            crop = alpha.point(lambda a:255 if a>=32 else 0).getbbox()
            ivory = ImageOps.colorize(source.convert('L'),*palette).convert('RGBA')
            ivory.putalpha(alpha)
        phase_sources.append((ivory.crop(crop),{'frame':IO['record'](path),'sourceCropLTRB':crop,'tintPalette':palette}))
    return phase_sources


def render(ident,index,sources,ref):
    _,_,phases,_,falloff = LAYERS[ident]
    phase = phases[index]
    left = int(phase)
    right = min(2,left+1)
    x0,y0,x1,y1 = IO['measure'](ref)['32']['bounds']
    size = (x1-x0,y1-y0)
    painted = [sources[i][0].convert('RGBa').resize(size,Image.Resampling.LANCZOS) for i in (left,right)]
    placed = Image.new('RGBA',ref.size)
    placed.paste(Image.blend(*painted,phase-left).convert('RGBA'),(x0,y0))
    fitted = SHARED['fit_opacity'](placed,ref.getchannel('A'),falloff,qi_hand=ident==7)
    return fitted, {'sourcePhases':[sources[i][1] for i in (left,right)],'phase':phase,'targetLTRB':[x0,y0,x1,y1]}


def tint(image, rgb, opacity):
    r,g,b,a = image.split()
    channels = [channel.point(lambda value,factor=factor:round(value*factor/255))
                for channel,factor in zip((r,g,b),rgb,strict=True)]
    return Image.merge('RGBA',(*channels,a.point(lambda value:round(value*opacity))))


def transformed(picture,key,gain=1):
    _,(move,scale,heading,colors,opacity) = key
    size = (max(1,round(picture.width*scale[0])),max(1,round(picture.height*scale[1])))
    view = tint(picture,colors,opacity*gain).resize(size,Image.Resampling.LANCZOS)
    return (view.rotate(heading,Image.Resampling.BICUBIC,expand=True) if heading else view),move[:2]


def preview(frames,bindings,check):
    examples = (
        ('Boss charge, white', 'effect/B0SS_xuli.eff', 7,(0,3,7,11),(1,1,1,0)),
        ('Gaia seed, cyan', 'effect/gaiyazhizhong.eff', 7,(0,5,9,14),(0,1,1,0)),
        ('Black weed, emerald', 'effect/heiweicao.eff',7,(0,5,9,14),(0,1,1,0)),
        ('Forged bubble 4, warm red', FORGE['DIR']+'bomb4_red.eff',7,(0,4,8,14),(1,1,1,1)),
        ('Forged bubble 5, white delay', FORGE['DIR']+'bomb5_white.eff',79,(0,1,2,3),(1,1,1,1)),
        ('Forged bubble 5, blue delay', FORGE['DIR']+'bomb5_blue.eff',79,(0,1,2,3),(1,1,1,1)),
    )
    contact = Image.new('RGB',(976,1078),'#223931')
    pen = ImageDraw.Draw(contact)
    for row,(title,path,ident,positions,strength) in enumerate(examples):
        top = row*135
        pen.rectangle((488,top,975,top+133),fill='#b9a57e')
        track, = [track for track in bindings['descriptors'][path]['tracks'] if track['id']==ident]
        key = max(track['keys'],key=lambda key:key[1][-1])
        for x,fg in ((5,'#f5e4b5'),(493,'#38433e')):
            pen.text((x,top+5),title,fill=fg)
        for col,(idx,gain) in enumerate(zip(positions,strength,strict=True)):
            view,_ = transformed(frames[ident][idx],key,gain)
            x = col*121+(121-view.width)//2
            y = top+18+(113-view.height)//2
            for page in (0,488):
                contact.paste(view,(page+x,y),view)
    # Compare visible overlap with the already-authored primary burst using
    # representative frames and the archived tint/scale/rotation settings.
    main_base = HERE.parent/'spring-native-forge-bubble-bursts-v1'/'frames'/'167'
    for row,form in enumerate(('bomb4','bomb5')):
        top = 810+row*134
        pen.rectangle((488,top,975,top+132),fill='#b9a57e')
        for col,color in enumerate(('white','blue','red','green')):
            path = FORGE['DIR']+f'{form}_{color}.eff'
            main_key = bindings['overlapReviewMainTracks'][path]['keys'][0]
            with Image.open(main_base/'04.png') as source:
                result = [transformed(source.copy(),main_key)]
            for track in bindings['descriptors'][path]['tracks']:
                i = track['id']
                picture = frames[i][7 if i==7 else 1]
                result.append(transformed(picture,track['keys'][0]))
            stack = Image.new('RGBA',(121,112))
            for picture,(x,y) in result:
                stack.alpha_composite(picture,((121-picture.width)//2+x,(112-picture.height)//2+y))
            for page,fill in ((0,'#f5e4b5'),(488,'#38433e')):
                x = page+col*121
                contact.paste(stack,(x,top+19),stack)
                pen.text((x+5,top+5),f'{form} / {color}',fill=fill)
    return IO['png_write'](HERE/'native-review.png',contact,check)


def build(client,check):
    bindings = verified_consumers(client)
    data,_,entries = FIT['package'](STOCK)
    packed = {SHARED['normalize_path'](row['path']):row for row in entries}
    outputs,sources,effect_proof,decoded = [],[],[],{}
    for ident,(canvas,stem,phases,palette,_) in LAYERS.items():
        native = f'object/magic/magic{ident:04d}.img'
        if client and (client/native).exists():
            raise ValueError('Loose file masks an intended packed effect '+native)
        source_entry = packed[native]
        raw,stream = READER.unpack_resource(data,source_entry)
        metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
        if (metadata['frameCount'],tuple(metadata['declaredCanvas']),metadata['directions'])!=(len(phases),canvas,1):
            raise ValueError('Unexpected original slot count '+native)
        art = load_owned(stem,palette)
        reference,painted,registration = {},{},{}
        for frame in metadata['frames']:
            i = frame['index']
            if frame['pixelMode']!=3 or frame['empty']:
                raise ValueError('Expected drawable RGB565/A5 artwork')
            reference[i] = CODEC['decode_native_frame'](raw,frame)
            painted[i],registration[i] = render(ident,i,art,reference[i])
        binary,_,previews = CODEC['replace_frames'](raw,painted)
        if IO['framing'](raw,metadata['frames'])!=IO['framing'](binary,metadata['frames']):
            raise ValueError('Frame positions, canvas or native headers changed')
        frames,proof = [],[]
        decoded[ident] = {}
        for frame,image in previews:
            i = frame['index']
            before = reference[i]
            opacity = image.getchannel('A').histogram()
            if (opacity!=before.getchannel('A').histogram() or IO['measure'](image)!=IO['measure'](before)
                or before.tobytes()==image.tobytes()):
                raise ValueError(f'Failed exact alpha and original-art readback {ident}/{i}')
            output = IO['png_write'](HERE/'frames'/f'{ident:04d}'/f'{i:02d}.png',image,check)
            frames.append({'index':i,**output})
            proof.append({'index':i,'art':output,'originalAlphaWindows':IO['measure'](before),
                    'totalOpacity':sum(x*n for x,n in enumerate(opacity)),'offset':frame['frameOffset'],**registration[i]})
            decoded[ident][i] = image
        if len({frame['sha256'] for frame in frames})!=len(phases):
            raise ValueError('Unexpected duplicate phase '+native)
        scope = {'nativePath':native,'sourcePacked':True,'sourceLoose':False,'sourceSha256':IO['digest'](raw)}
        outputs.append({**scope,**IO['write'](HERE/Path(native).name,binary,check),'frames':frames})
        sources.append({**scope,'sourcePackageEntry':source_entry,'sourceCompressedSha256':stream,'metadata':metadata})
        effect_proof.append({'nativePath':native,'frames':proof})
    review = preview(decoded,bindings,check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'ownedArtAdapted':True,'bindings':bindings,
                  'resources':effect_proof,'review':review},check)
    return outputs,sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('forge-secondary-fixture-v1','forge-secondary-live-v1'),
                        default='forge-secondary-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items,sources = build(args.verify_client,args.check)
    package,index,entries = FIT['package'](args.base_data)
    packed = {SHARED['normalize_path'](e['path']):e for e in entries}
    for item in sources:
        entry = packed[item['nativePath']]
        raw,stream = READER.unpack_resource(package,entry)
        if (entry,IO['digest'](raw),stream)!=(item['sourcePackageEntry'],item['sourceSha256'],item['sourceCompressedSha256']):
            raise ValueError('The selected client baseline is outside the target slot contract '+item['nativePath'])
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    ref = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native breathing aura and delayed forge moon flare',
                               'sourceContract':ref,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified two original secondary layers, 19 native phases, 12 registered forge recipes and 7 extra aliases.')


if __name__=='__main__':
    main()
