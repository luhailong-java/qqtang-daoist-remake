"""Export the first registered forge wing effect, including both profile routes."""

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
EFFECTS = FORGE['DIR']
SOURCE = ROOT/'assets/native-client-world/spring-native-crane-orchid-wings-v1/wings-loose-overlay-v1/manifest.json'
LAYERS = {
    158: ((98,83),'pair',('#352c27','#967c65'),(43,36,33),'red and green feather outline'),
    159: ((96,75),'pair',('#938c83','#fffcee'),(143,141,132),'paired tintable feather light'),
    168: ((60,76),'right',('#352c27','#967c65'),(43,36,33),'red and green profile feather outline'),
    169: ((56,73),'right',('#938c83','#fffcee'),(143,141,132),'tintable profile feather light'),
}
MODES = {1:(158,159,168,169),2:(160,161,170,171),3:(162,163,172,173),
         4:(164,165,174,175),5:(156,157,176,177)}
SOURCE_FRAME = {'pair':(4,5,6),'right':(10,9,8)}
TIMELINE = (0,.27,.64,1.10,1.72,1.92,1.63,1.27,.83,.51,.32,.12)
SUFFIX = {'':(1,1), '_left':(-1,1), '_right':(1,1)}


def consumers(client):
    config_path,selector_path = 'config/avatarforge.ini','QQTSection.dll'
    families = {mode:{} for mode in MODES}
    expected = {EFFECTS+f'wing{mode}_{color}{suffix}.eff':(mode,color,suffix)
                for mode in MODES for color in FORGE['COLORS'] for suffix in SUFFIX}
    all_ids = set().union(*map(set,MODES.values()))
    with ZipFile(FIT['ARCHIVE']) as archive:
        cfg,dll = (archive.read(PREFIX+path) for path in (config_path,selector_path))
        for mode in MODES:
            slot = 10+mode
            forms = re.compile(fr'^form\.{slot}\s*=\s*wing{mode}\r?$'.encode(),re.M)
            dirs = re.compile(fr'^form\.{slot}\.direction\s*=\s*3\r?$'.encode(),re.M)
            if not forms.search(cfg) or not dirs.search(cfg):
                raise ValueError('Native wing selector does not register the three routes')
        config_colors = re.findall(rb'^color\.([0-5])\s*=\s*([a-z]+)\r?$',cfg,re.M)
        route = EFFECTS.encode()+b'%s_%s.eff,'+EFFECTS.encode()+b'%s_%s_left.eff,'+EFFECTS.encode()+b'%s_%s_right.eff\0'
        if route not in dll or tuple(color.decode() for _,color in config_colors)!=FORGE['COLORS']:
            raise ValueError('Native wing path format or six colors changed')
        for member in archive.namelist():
            if not (member.startswith(PREFIX) and member.endswith('.eff')):
                continue
            raw = archive.read(member)
            ids = {int(x) for x in re.findall(rb"['\"]magic(\d+)['\"]",raw)}
            if not ids.intersection(all_ids):
                continue
            path = member.removeprefix(PREFIX)
            if path not in expected:
                raise ValueError('Unexpected shared wing consumer '+path)
            mode,dye,suffix = expected[path]
            version,tracks,order = ast.literal_eval(raw.decode('ascii'))
            (head,keys), = tracks
            valid_ids = MODES[mode][2:] if suffix else MODES[mode][:2]
            if (version!=9 or head[0] not in valid_ids or head[1][0]!=f'magic{head[0]}' or head[1][2]!=100
                or any(key[1][1]!=SUFFIX[suffix] for key in keys)):
                raise ValueError('Native wing frame timing, mirroring or role differs '+path)
            if mode==1:
                version_id = valid_ids[0] if dye in ('red','green') else valid_ids[1]
                if head[0]!=version_id or [key[0] for key in keys]!=[0,1200]:
                    raise ValueError('Wing one has a different color binding or frame timing '+path)
            if client and (client/path).read_bytes()!=raw:
                raise ValueError('Native wing effect changed '+path)
            families[mode][path] = {'path':path,'sha256':IO['digest'](raw),'nativePath':f'object/magic/magic{head[0]:04d}.img',
                                   'dye':dye,'suffix':suffix,'nativeTrack':head,'keys':keys,'drawOrder':order}
        if client:
            for path,raw in ((config_path,cfg),(selector_path,dll)):
                if (client/path).read_bytes()!=raw:
                    raise ValueError('Current native forge registry revision changed '+path)
    seen = sum(len(group) for group in families.values())
    if seen!=len(expected):
        raise ValueError(f'Expected {len(expected)} active wing recipes, found {seen}')
    return {'registration':{'path':config_path,'sha256':IO['digest'](cfg)},
            'selector':{'path':selector_path,'sha256':IO['digest'](dll)},'modes':families,'outputMode':1}


def artist_frames(client):
    leaf, = [x for x in IO['read'](SOURCE)['items'] if x['nativePath']=='object/fpack/fpack3_stand.img']
    if leaf['sha256']==leaf['sourceSha256']:
        raise ValueError('The registered feather pose source cannot be a legacy frame')
    if client and IO['digest']((client/leaf['nativePath']).read_bytes())!=leaf['sha256']:
        raise ValueError('Native installed crane pose differs from the owned resource')
    poses = {}
    for i in {i for frames in SOURCE_FRAME.values() for i in frames}:
        item, = [row for row in leaf['frames'] if row['index']==i]
        file = ROOT/item['file']
        source_record = IO['record'](file)
        if source_record['sha256']!=item['sha256']:
            raise ValueError('The committed crane frame differs from its installation record')
        with Image.open(file) as art:
            if art.mode!='RGBA':
                raise ValueError('Feather pose source lacks proper RGBA')
            contour = art.getchannel('A').point(lambda a:255 if a>=40 else 0).getbbox()
            hand = art.crop(contour)
        poses[i] = (hand,{'originalPosition':i,'ownedArt':source_record,'cropLTRB':contour})
    context = {'sourceManifest':IO['record'](SOURCE),'installedNativePath':leaf['nativePath'],
               'installedArtSha256':leaf['sha256']}
    return poses,context


def render(ident,index,poses,original):
    _,layer,palette,falloff,_ = LAYERS[ident]
    aperture = IO['measure'](original)
    left,top,right,bottom = aperture['32']['bounds'] or aperture['8']['bounds']
    size = right-left,bottom-top
    position = TIMELINE[index]
    low = int(position)
    high = min(2,low+1)
    paint,details = [],[]
    for i in (low,high):
        source,record = poses[SOURCE_FRAME[layer][i]]
        dyed = ImageOps.colorize(source.convert('L'),*palette).convert('RGBA')
        dyed.putalpha(source.getchannel('A'))
        paint.append(dyed.convert('RGBa').resize(size,Image.Resampling.LANCZOS))
        details.append(record)
    canvas = Image.new('RGBA',original.size)
    canvas.paste(Image.blend(*paint,position-low).convert('RGBA'),(left,top))
    fit = SHARED['fit_opacity'](canvas,original.getchannel('A'),falloff,qi_hand=True)
    return fit,{'insetLTRB':[left,top,right,bottom],'originalArtPhases':details,'timelinePhase':position,'tone':palette}


def make_review(frames,registry,check):
    review = Image.new('RGB',(876,607),'#2b483d')
    pen = ImageDraw.Draw(review)
    for column,dye in enumerate(FORGE['COLORS']):
        pen.text((column*146+9,8),dye,fill='#f0e6c4')
    for row,(suffix,label) in enumerate((('','paired'),('_left','left mirrored'),('_right','right authored'))):
        top = 202*row+24
        for column,dye in enumerate(FORGE['COLORS']):
            left = 146*column
            path = EFFECTS+f'wing1_{dye}{suffix}.eff'
            data = registry['modes'][1][path]
            frame,image = frames[data['nativeTrack'][0]][3]
            _,(shift,scale,_,rgb,opacity) = data['keys'][0]
            r,g,b,alpha = image.split()
            tint = [channel.point(lambda value,k=k:round(value*k/255)) for channel,k in zip((r,g,b),rgb,strict=True)]
            layer = Image.merge('RGBA',(*tint,alpha.point(lambda value:round(value*opacity))))
            x,y = frame['frameOffset']
            if scale[0]<0:
                layer = ImageOps.mirror(layer)
                x = -x-layer.width
            pen.rectangle((left,top+83,left+145,top+174),fill='#bdac87')
            for b0,ink in ((0,'#f0e2be'),(83,'#394b3f')):
                ox,oy = left+73+round(x+shift[0]),top+b0+87+round(y+shift[1])
                review.paste(layer,(ox,oy),layer)
                pen.text((left+8,top+b0+4),label,fill=ink)
    return IO['png_write'](HERE/'native-review.png',review,check)


def make_timeline(frames,check):
    review = Image.new('RGB',(590,485),'#233b32')
    pen = ImageDraw.Draw(review)
    for row,(ident,group) in enumerate(frames.items()):
        y = row*121
        pen.text((6,y+7),f'magic{ident:04d}',fill='#f4e6bc')
        for column,index in enumerate((0,3,6,9,11)):
            frame,image = group[index]
            x = column*118+59
            ox,oy = frame['frameOffset']
            review.paste(image,(x+ox,y+104+oy),image)
            pen.text((column*118+8,y+106),f'{index*100} ms',fill='#f4e6bc')
    return IO['png_write'](HERE/'timeline-preview.png',review,check)


def build(client,check):
    registry = consumers(client)
    art,source_art = artist_frames(client)
    pack,_,rows = FIT['package'](STOCK)
    entries = {SHARED['normalize_path'](entry['path']):entry for entry in rows}
    outputs,sources,witness,review = [],[],[],{}
    for ident,(canvas,_,_,_,purpose) in LAYERS.items():
        native = f'object/magic/magic{ident:04d}.img'
        if client and (client/native).exists():
            raise ValueError('Loose file masks the expected wing artwork '+native)
        entry = entries[native]
        raw,stream = READER.unpack_resource(pack,entry)
        metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
        if (metadata['frameCount'],tuple(metadata['declaredCanvas']),metadata['directions'])!=(12,canvas,1):
            raise ValueError('Unexpected declared wing positions or canvas '+native)
        pictures,baseline,inlay = {},{},{}
        for frame in metadata['frames']:
            i = frame['index']
            if frame['empty'] or frame['pixelMode']!=3:
                raise ValueError('Expected drawable native RGB565/A5 wing position')
            baseline[i] = CODEC['decode_native_frame'](raw,frame)
            pictures[i],inlay[i] = render(ident,i,art,baseline[i])
        binary,_,readback = CODEC['replace_frames'](raw,pictures)
        if IO['framing'](raw,metadata['frames'])!=IO['framing'](binary,metadata['frames']):
            raise ValueError('Native dimensions or signed wing anchors changed')
        frames,proof = [],[]
        review[ident] = {}
        for frame,original in readback:
            i = frame['index']
            before = baseline[i]
            if (before.getchannel('A').histogram()!=original.getchannel('A').histogram()
                or IO['measure'](before)!=IO['measure'](original) or before.tobytes()==original.tobytes()):
                raise ValueError(f'Native wing opacity or original paint mismatch {ident}/{i}')
            file = IO['png_write'](HERE/'frames'/str(ident)/f'{i:02d}.png',original,check)
            frames.append({'index':i,**file})
            proof.append({'index':i,'art':file,'offsetXY':frame['frameOffset'],
                          'originalAndReadbackA8A32':IO['measure'](original),**inlay[i]})
            review[ident][i] = (frame,original)
        if len({frame['sha256'] for frame in frames})!=12:
            raise ValueError('Unexpected repeated adjusted frame '+native)
        slot = {'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
        outputs.append({**slot,**IO['write'](HERE/Path(native).name,binary,check),'frames':frames})
        sources.append({**slot,'sourcePackageEntry':entry,'sourceCompressedSha256':stream,'metadata':metadata})
        witness.append({'resource':native,'purpose':purpose,'frames':proof})
    dyed = make_review(review,registry,check)
    timeline = make_timeline(review,check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'registration':registry,'ownedSource':source_art,
                 'resources':witness,'dyePreview':dyed,'timelinePreview':timeline},check)
    return outputs,sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('forge-wing1-fixture-v1','forge-wing1-live-v1'),default='forge-wing1-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items,sources = build(args.verify_client,args.check)
    pack,index,entries = FIT['package'](args.base_data)
    by_path = {SHARED['normalize_path'](entry['path']):entry for entry in entries}
    for source in sources:
        entry = by_path[source['nativePath']]
        raw,stream = READER.unpack_resource(pack,entry)
        if (entry,IO['digest'](raw),stream)!=(source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError('Proposed base changed a wing-one target '+source['nativePath'])
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':IO['digest'](pack)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    ref = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Spring crane wing forge effect one',
                               'sourceContract':ref,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified four wing-one original effects, 48 frame positions, and all 90 forge path registrations.')


if __name__=='__main__':
    main()
