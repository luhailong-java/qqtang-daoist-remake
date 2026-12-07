"""Build the jade cicada light used by the third registered wing forge form."""

import argparse
from math import cos, tau
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WINGS = runpy.run_path(str(HERE.parent/'spring-native-forge-crane-wing-aura-v1/prepare.py'))
FIT,IO,CODEC,READER,STOCK = (WINGS[key] for key in ('FIT','IO','CODEC','READER','STOCK'))
RANK = WINGS['SHARED']['fit_opacity']
NORMALIZE = WINGS['SHARED']['normalize_path']
COLORS = WINGS['FORGE']['COLORS']
EFFECTS = WINGS['EFFECTS']
SOURCE = ROOT/'assets/native-client-world/spring-native-jade-cicada-wings-v1'
OWNED = ROOT/'assets/items/wing-adornments/spirit-wings-a/133-jade-cicada-wings.png'
LAYERS = {
    162: ((100,107),'pair',('#302422','#986c4a'),(52,38,31)),
    163: ((97,104),'pair-tint',('#9a9288','#fffef6'),(145,143,134)),
    172: ((68,111),'profile',('#302422','#986c4a'),(52,38,31)),
    173: ((64,98),'profile-tint',('#9a9288','#fffef6'),(145,143,134)),
}


def sources(client):
    geometry = SOURCE/'source-geometry.json'
    proof = IO['read'](geometry)
    image = IO['record'](OWNED)
    if proof['inventoryArtwork']!=image:
        raise ValueError('Owned jade cicada image differs from the installed wing source record')
    manifest = SOURCE/'manifest.json'
    leaf, = [row for row in IO['read'](manifest)['items'] if row['nativePath']=='object/fpack/fpack15_stand.img']
    if leaf['sha256']==leaf['sourceSha256'] or (client and IO['digest']((client/leaf['nativePath']).read_bytes())!=leaf['sha256']):
        raise ValueError('The original adopted jade cicada source is absent from its native equipment slot')
    with Image.open(OWNED) as file:
        if file.mode!='RGBA':
            raise ValueError('Owned jade cicada does not have transparent wings')
        source_cell = (130,52,243,203)
        original = file.crop(source_cell)
    return original,{'ownedArt':image,'sourceCellLTRB':source_cell,'sourceGeometry':IO['record'](geometry),
                     'equippedArtManifest':IO['record'](manifest),'equippedArtSha256':leaf['sha256']}


def paint(ident,index,layer,size,asset):
    source,evidence = asset
    profile = layer.startswith('profile')
    # The lift reverses at mid-cycle. Both sides share the same right-facing
    # authored leaf and the native left descriptor supplies its mirroring.
    turn = -8+22*(1-cos(tau*index/12))/2
    frame = source.convert('RGBa').rotate(turn,Image.Resampling.BICUBIC,expand=True).convert('RGBA')
    boundary = frame.getchannel('A').point(lambda a:255 if a>=40 else 0).getbbox()
    frame = frame.crop(boundary)
    width,height = size
    if profile:
        picture = frame.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
    else:
        picture = Image.new('RGBA',size)
        span = max(1,round(width*.47))
        side = frame.convert('RGBa').resize((span,height),Image.Resampling.LANCZOS).convert('RGBA')
        picture.alpha_composite(ImageOps.mirror(side),(0,0))
        picture.alpha_composite(side,(width-span,0))
    return picture,{'source':evidence,'rightWingTurnDegrees':round(turn,6),'tightRotatedBoundsLTRB':boundary,
                    'pairedWings':not profile}


def frame_art(config,ident,index,original,source):
    _,layer,palette,fill = config['layers'][ident]
    metrics = IO['measure'](original)
    left,top,right,bottom = metrics['32']['bounds'] or metrics['8']['bounds']
    picture,detail = config['paint'](ident,index,layer,(right-left,bottom-top),source)
    if palette:
        neutral = ImageOps.colorize(picture.convert('L'),*palette).convert('RGBA')
        neutral.putalpha(picture.getchannel('A'))
        picture = neutral
    canvas = Image.new('RGBA',original.size)
    canvas.paste(picture,(left,top))
    masked = RANK(canvas,original.getchannel('A'),fill,qi_hand=True)
    return masked,{'apertureLTRB':[left,top,right,bottom],'tone':palette,**detail}


def preview(config,frames,recipes,check):
    here,mode = config['directory'],config['mode']
    stage = Image.new('RGB',(876,752),'#223e34')
    pen = ImageDraw.Draw(stage)
    for column,dye in enumerate(COLORS):
        pen.text((column*146+8,5),dye,fill='#f0e5bf')
    for row,(key,label) in enumerate((('','paired'),('_left','left mirrored'),('_right','right authored'))):
        top = 248*row+18
        for column,dye in enumerate(COLORS):
            x = 146*column
            route = recipes[EFFECTS+f'wing{mode}_{dye}{key}.eff']
            ident = route['nativeTrack'][0]
            _,(add,scale,_,rgb,fraction) = route['keys'][0]
            frame,sprite = frames[ident][4]
            r,g,b,a = sprite.split()
            channels = [channel.point(lambda value,k=k:round(value*k/255))
                        for channel,k in zip((r,g,b),rgb,strict=True)]
            finished = Image.merge('RGBA',(*channels,a.point(lambda value:round(value*fraction))))
            ox,oy = frame['frameOffset']
            if scale[0]<0:
                finished = ImageOps.mirror(finished)
                ox = -ox-finished.width
            board = Image.new('RGBA',(190,170))
            board.alpha_composite(finished,(round(95+ox+add[0]),round(160+oy+add[1])))
            scaled = board.resize((132,117),Image.Resampling.LANCZOS)
            pen.rectangle((x,top+117,x+145,top+237),fill='#baa87d')
            for y,fill in ((top,'#f0e5bf'),(top+117,'#405345')):
                stage.paste(scaled,(x+7,y),scaled)
                pen.text((x+8,y+4),label,fill=fill)
    contact = IO['png_write'](here/'native-review.png',stage,check)
    timeline = Image.new('RGB',(890,758),'#223e34')
    draw = ImageDraw.Draw(timeline)
    for row,(ident,positions) in enumerate(frames.items()):
        y = row*189
        draw.text((8,y+6),f'magic{ident:04d}',fill='#f1e7c1')
        for col,index in enumerate((0,3,6,9,11)):
            offsets,picture = positions[index]
            x = col*178
            ox,oy = offsets['frameOffset']
            timeline.paste(picture,(x+89+ox,y+157+oy),picture)
            draw.text((x+8,y+164),f'{index*100} ms',fill='#f1e7c1')
    return contact, IO['png_write'](here/'timeline-preview.png',timeline,check)


def build(config,client,check):
    mode,here = config['mode'],config['directory']
    registry = WINGS['consumers'](client)
    registry['outputMode'] = mode
    recipes = registry['modes'][mode]
    if set(config['layers'])!={entry['nativeTrack'][0] for entry in recipes.values()}:
        raise ValueError('The proposed wing scope does not fill the whole registered mode')
    origin = config['sources'](client)
    native,_,entries = FIT['package'](STOCK)
    packed = {NORMALIZE(row['path']):row for row in entries}
    items,sources,proof,reviews = [],[],[],{}
    for ident,(size,layer,_,_) in config['layers'].items():
        path = f'object/magic/magic{ident:04d}.img'
        if client and (client/path).exists():
            raise ValueError('Loose source masks the working wing slot '+path)
        entry = packed[path]
        raw,stream = READER.unpack_resource(native,entry)
        metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
        if (metadata['frameCount'],tuple(metadata['declaredCanvas']),metadata['directions'])!=(12,size,1):
            raise ValueError('Unexpected registered wing slot structure '+path)
        original,new,registration = {},{},{}
        for frame in metadata['frames']:
            if frame['pixelMode']!=3 or frame['empty']:
                raise ValueError('Unexpected empty frame or native pixel mode '+path)
            i = frame['index']
            original[i] = CODEC['decode_native_frame'](raw,frame)
            new[i],registration[i] = frame_art(config,ident,i,original[i],origin)
        binary,_,decoded = CODEC['replace_frames'](raw,new)
        if IO['framing'](raw,metadata['frames'])!=IO['framing'](binary,metadata['frames']):
            raise ValueError('Native resource frame geometry changed '+path)
        frames,witness = [],[]
        reviews[ident] = {}
        for frame,picture in decoded:
            i = frame['index']
            old = original[i]
            if (old.getchannel('A').histogram()!=picture.getchannel('A').histogram()
                or IO['measure'](old)!=IO['measure'](picture) or old.tobytes()==picture.tobytes()):
                raise ValueError(f'Failed A5/A8/A32 aggregate and authored art readback {ident}/{i}')
            file = IO['png_write'](here/'frames'/str(ident)/f'{i:02d}.png',picture,check)
            frames.append({'index':i,**file})
            witness.append({'index':i,'art':file,'nativeOffsetXY':frame['frameOffset'],
                            'A8andA32':IO['measure'](picture),**registration[i]})
            reviews[ident][i] = (frame,picture)
        if len({frame['sha256'] for frame in frames})!=12:
            raise ValueError('Unexpected repeated wing raster '+path)
        slot = {'nativePath':path,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
        items.append({**slot,**IO['write'](here/Path(path).name,binary,check),'frames':frames})
        sources.append({**slot,'sourcePackageEntry':entry,'sourceCompressedSha256':stream,'metadata':metadata})
        proof.append({'nativePath':path,'layer':layer,'frames':witness})
    review,timeline = preview(config,reviews,recipes,check)
    IO['json_write'](here/'art-evidence.json',{'schemaVersion':1,'binding':registry,'frames':proof,
                                             'nativeColorReview':review,'nativeTimeline':timeline},check)
    return items,sources


def run(config):
    overlay = f"forge-wing{config['mode']}"
    parser = argparse.ArgumentParser(description=config['label'])
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=(overlay+'-fixture-v1',overlay+'-live-v1'),default=overlay+'-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items,sources = build(config,args.verify_client,args.check)
    base,index,rows = FIT['package'](args.base_data)
    entries = {NORMALIZE(row['path']):row for row in rows}
    for source in sources:
        row = entries[source['nativePath']]
        raw,stream = READER.unpack_resource(base,row)
        if (row,IO['digest'](raw),stream)!=(source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError('Proposed basis modified the original effect slot '+source['nativePath'])
    folder = config['directory']/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':IO['digest'](base)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    ref = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':config['label'],'sourceContract':ref,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print(f"Verified wing form {config['mode']}, four layers, 48 drawable positions, 18 registered routes.")


if __name__=='__main__':
    run({'mode':3,'directory':HERE,'layers':LAYERS,'sources':sources,'paint':paint,
         'label':'Original jade cicada light for the third native forge wing form'})
