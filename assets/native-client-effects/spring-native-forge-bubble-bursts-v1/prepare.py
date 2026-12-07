"""Export the two original paint layers used by the five forged bubble styles."""

import argparse
import ast
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(HERE.parent/'spring-native-qi-and-scythe-v1/prepare.py'))
FIT,IO,CODEC,READER,STOCK,PREFIX = (SHARED[k] for k in ('FIT','IO','CODEC','READER','STOCK','PREFIX'))
DIR = 'object/avatareffect/effect/'
COLORS = ('white','black','blue','red','green','purple')
FORMS = {'bomb1':(180,), 'bomb2':(167,), 'bomb3':(167,), 'bomb4':(167,7), 'bomb5':(167,79,7)}
SLOTS = {
    167: (0, (96,72), (0,.38,.81,1.3,1.79,2.23,2.72,3)),
    180: (1, (34,33), (0,.36,.72,1,1.15,1.33,1.51,1.72,1.90,2,2.15,2.34,2.59,2.80,3,3,3,3)),
}
CLOUDFIRE = 'assets/effects/spring-cloudfire-burst-v1/'
RESPAWN = 'assets/effects/spring-player-event-motion-v1/'
SOURCE_PHASES = (
    tuple((CLOUDFIRE+name,None) for name in
          ('01-ignite.png','02-peak.png','03-disperse.png','04-embers.png')),
    ((RESPAWN+'respawn-02-peak.png',(104,17,158,66)),
     (RESPAWN+'respawn-01-enter.png',(28,111,106,201)),
     (RESPAWN+'respawn-03-release.png',(97,149,155,224)),
     (RESPAWN+'respawn-03-release.png',(103,150,146,185))),
)


def lookup_bindings(client):
    cfg_path, section_path = 'config/avatarforge.ini','QQTSection.dll'
    effect_files = {}
    with ZipFile(FIT['ARCHIVE']) as archive:
        source_ini = archive.read(PREFIX+cfg_path)
        builder = archive.read(PREFIX+section_path)
        if (b'object/avatareffect/effect/%s_%s.eff\0' not in builder
            or b'ui_UpdateAvatarEffect(%d, %d, %d, %d,\'%s\')\0' not in builder):
            raise ValueError('The game runtime does not expose the fixed forge effect selector')
        forms = re.findall(rb'^form\.(1[6-9]|20)\s*=\s*(bomb[1-5])\r?$',source_ini,re.M)
        colors = re.findall(rb'^color\.([0-5])\s*=\s*([a-z]+)\r?$',source_ini,re.M)
        if tuple(v.decode() for _,v in forms)!=tuple(FORMS) or tuple(v.decode() for _,v in colors)!=COLORS:
            raise ValueError('Unexpected native registration of forged bubble forms or dyes')
        for form,ids in FORMS.items():
            for dye in COLORS:
                path = DIR+f'{form}_{dye}.eff'
                raw = archive.read(PREFIX+path)
                version,tracks,draw = ast.literal_eval(raw.decode('ascii'))
                if (version!=9 or tuple(track[0] for track,_ in tracks)!=ids
                    or any(h[1][0]!=f'magic{h[0]}' for h,_ in tracks)):
                    raise ValueError('Registered forge descriptor binds different art '+path)
                if client and (client/path).read_bytes()!=raw:
                    raise ValueError('Native forge effect descriptor changed '+path)
                effect_files[path] = {'form':form,'dye':dye,'sha256':IO['digest'](raw),'drawOrder':draw,
                         'tracks':[{'imageId':track[0],'label':track[1][0],'intervalMs':track[1][2],
                                    'keys':keys} for track,keys in tracks]}
        if client:
            for name,raw in ((cfg_path,source_ini),(section_path,builder)):
                if (client/name).read_bytes()!=raw:
                    raise ValueError('Native forge selector or registration changed '+name)
        for member in archive.namelist():
            if member.startswith(PREFIX) and member.endswith('.eff') and member.removeprefix(PREFIX) not in effect_files:
                if re.search(rb"['\"]magic(167|180)['\"]",archive.read(member)):
                    raise ValueError('Unexpected shared consumer '+member)
    return {'registration':{'path':cfg_path,'sha256':IO['digest'](source_ini)},
            'selector':{'path':section_path,'sha256':IO['digest'](builder)},'descriptors':effect_files}


def crops():
    rows = []
    for definitions in SOURCE_PHASES:
        columns = []
        for name,region in definitions:
            path = ROOT/name
            with Image.open(path) as source:
                if source.mode!='RGBA' or source.getchannel('A').getextrema()[0]!=0:
                    raise ValueError('Expected a transparent owned frame '+name)
                cell = region or (0,0,*source.size)
                paint = source.crop(cell)
            matte = paint.getchannel('A')
            crop = matte.point(lambda a:255 if a>=32 else 0).getbbox()
            if not crop:
                raise ValueError('Owned forge shape is empty '+name)
            # Keep stroke luminance after a native red, blue, green, purple,
            # black or white multiplier. Saturated red from the source would
            # turn black in a blue dye even if its painted alpha were the same.
            ivory = ImageOps.colorize(paint.convert('L'), '#554e47','#fffdf7').convert('RGBA')
            ivory.putalpha(matte)
            columns.append((ivory.crop(crop),{'ownedArt':IO['record'](path),'sourceCellLTRB':cell,'cropInCellLTRB':crop}))
        rows.append(columns)
    return rows


def paint_frame(ident,index,tiles,reference):
    _,_,model = SLOTS[ident]
    phase = model[index%len(model)]
    low = int(phase)
    high = min(low+1,3)
    left,top,right,bottom = IO['measure'](reference)['32']['bounds']
    size = (right-left,bottom-top)
    tiles_large = [tiles[i][0].convert('RGBa').resize(size,Image.Resampling.LANCZOS) for i in (low,high)]
    center = Image.new('RGBA',reference.size)
    center.paste(Image.blend(*tiles_large,phase-low).convert('RGBA'),(left,top))
    fitted = SHARED['fit_opacity'](center,reference.getchannel('A'),(113,108,94),qi_hand=True)
    return fitted,{'phase':phase,'sourceTiles':[tiles[i][1] for i in (low,high)],'apertureLTRB':[left,top,right,bottom]}


def report(items,bindings,check):
    # Visually check the authored luminance after the six existing RGB dyes.
    output = Image.new('RGB',(720,834),'#2c4338')
    pen = ImageDraw.Draw(output)
    for row,dye in enumerate(COLORS):
        top = 139*row
        pen.text((10,top+7),dye,fill='#f1e6c9')
        for index,(ident,frames) in enumerate(items.items()):
            filename = f'bomb{1 if ident==180 else 3}_{dye}.eff'
            eff = bindings['descriptors'][DIR+filename]
            multiply = eff['tracks'][0]['keys'][0][1][3]
            for column,position in enumerate((1,3,5,7,11,15)):
                with Image.open(ROOT/frames[position]['file']) as original:
                    img = original.copy()
                channels = img.split()
                filtered = [channel.point(lambda value,c=c:value*c//255) for channel,c in zip(channels,multiply)]
                tinted = Image.merge('RGBA',(*filtered,channels[-1]))
                if ident==180:
                    tinted = tinted.resize((tinted.width*2,tinted.height*2),Image.Resampling.NEAREST)
                left = index*360+column*60+(60-tinted.width)//2
                output.paste(tinted,(left,top+67-tinted.height//2),tinted)
            pen.text((index*360+8,top+110),f'magic{ident:04d}',fill='#e8dac0')
    return IO['png_write'](HERE/'native-review.png',output,check)


def build(client,check):
    base,_,rows = FIT['package'](STOCK)
    packed = {SHARED['normalize_path'](row['path']):row for row in rows}
    bindings = lookup_bindings(client)
    tiles = crops()
    items,sources,witness,rendered = [],[],[],{}
    for ident,(row,canvas,phases) in SLOTS.items():
        native_path = f'object/magic/magic{ident:04d}.img'
        if client and (client/native_path).exists():
            raise ValueError('Unexpected loose file overrides the original forge resource')
        entry = packed[native_path]
        raw,stream = READER.unpack_resource(base,entry)
        metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
        count = len(phases)*(2 if ident==167 else 1)
        if (metadata['directions'],tuple(metadata['declaredCanvas']),metadata['frameCount'])!=(1,canvas,count):
            raise ValueError('Unexpected forge resource framing '+native_path)
        fitted,original,registration = {},{},{}
        for frame in metadata['frames']:
            i = frame['index']
            if frame['empty'] or frame['pixelMode']!=3:
                raise ValueError('Missing expected RGB565/A5 drawable for '+native_path)
            original[i] = CODEC['decode_native_frame'](raw,frame)
            fitted[i],registration[i] = paint_frame(ident,i,tiles[row],original[i])
        changed,_,previews = CODEC['replace_frames'](raw,fitted)
        if IO['framing'](raw,metadata['frames'])!=IO['framing'](changed,metadata['frames']):
            raise ValueError('The exact original frame geometry changed')
        records,frame_proof = [],[]
        for frame,picture in previews:
            i = frame['index']
            ref = original[i]
            if (picture.getchannel('A').histogram()!=ref.getchannel('A').histogram()
                or IO['measure'](picture)!=IO['measure'](ref) or picture.tobytes()==ref.tobytes()):
                raise ValueError(f'Original alpha validation failed {ident}/{i}')
            output = IO['png_write'](HERE/'frames'/str(ident)/f'{i:02d}.png',picture,check)
            records.append({'index':i,**output})
            frame_proof.append({'index':i,'art':output,'frameOffset':frame['frameOffset'],
                                'sourceAndReadbackAlphaA8A32':IO['measure'](picture),**registration[i]})
        if len({item['sha256'] for item in records})!=len(phases):
            raise ValueError('Unexpected duplicate or missing repeating phase')
        if ident==167 and any(a['sha256']!=b['sha256'] for a,b in zip(records[:8],records[8:],strict=True)):
            raise ValueError('The preexisting second cycle does not exactly repeat the first')
        scope = {'nativePath':native_path,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
        items.append({**scope,**IO['write'](HERE/Path(native_path).name,changed,check),'frames':records})
        sources.append({**scope,'sourcePackageEntry':entry,'sourceCompressedSha256':stream,'metadata':metadata})
        witness.append({'path':native_path,'nativePositions':count,'uniquePaintedPositions':len(phases),
                        'frames':frame_proof})
        rendered[ident] = records
    contact = report(rendered,bindings,check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'ownedSourceReuse':True,'bindings':bindings,
                                             'resources':witness,'sixDyeContact':contact},check)
    return items,sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('forge-bubble-fixture-v1','forge-bubble-live-v1'),default='forge-bubble-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items,sources = build(args.verify_client,args.check)
    data,index,entries = FIT['package'](args.base_data)
    packed = {SHARED['normalize_path'](e['path']):e for e in entries}
    for source in sources:
        slot = packed[source['nativePath']]
        raw,stream = READER.unpack_resource(data,slot)
        if (slot,IO['digest'](raw),stream)!=(source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError('Proposed base changed the stock forge slot '+source['nativePath'])
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':IO['digest'](data)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    source = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Spring forge bubble burst layers',
                               'sourceContract':source,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified two forged bubble layers, 34 native positions (26 unique), and 30 registered descriptors.')


if __name__=='__main__':
    main()
