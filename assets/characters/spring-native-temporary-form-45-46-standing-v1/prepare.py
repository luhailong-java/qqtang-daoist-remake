"""Register Cloud Lantern Spirit and Golden Gourd Sage to their native stand slots."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIT = runpy.run_path(str(ROOT/'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = runpy.run_path(str(ROOT/'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC, READER = FIT['CODEC'], FIT['READER']
SOURCE = HERE.parent/'motion-generated/transformations'
LEGACY = SOURCE/'native-body-direction-evidence.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
FACING = ('right','back','left','front')
SPECS = {
    45: {'folder':'avatar-45-cloud-lantern-spirit','body':14501,'seam':636,'gap':(628,646),
         'scale':(.112,.117),'targetGround':(50,86),
         'feet':{'right':(955,628),'back':(323,623),'left':(903,1234),'front':(314,1233)}},
    46: {'folder':'avatar-46-golden-gourd-sage','body':14601,'seam':645,'gap':(643,647),
         'scale':(.106,.0759),'targetGround':(50,77),
         'feet':{'right':(946,642),'back':(398,635),'left':(894,1241),'front':(374,1234)}},
}
SAMPLES = 4
ALPHA_8 = [255 if a>=8 else 0 for a in range(256)]


def descriptor(data):
    parser=ConfigParser(interpolation=None)
    parser.read_string(data.decode('utf-8-sig'))
    return {section:dict(parser[section]) for section in parser.sections()}


def holders(client):
    evidence={row['avatarRoleId']:row for row in IO['read'](LEGACY)['resources']}
    records={}
    with ZipFile(FIT['ARCHIVE']) as archive:
        exe=archive.read(PREFIX+'Client.exe')
        if b'../object/body/body\0' not in exe:
            raise ValueError('Fixed executable no longer identifies its body folder prefix')
        claimed={spec['body']:set() for spec in SPECS.values()}
        for member in archive.namelist():
            relative=member.removeprefix(PREFIX)
            if not member.startswith(PREFIX) or not re.fullmatch(r'object/player/Player[0-9]+\.ini',relative,re.I):
                continue
            raw=archive.read(member)
            for value in re.findall(rb'(?im)^\s*body\s*=\s*(\d+)\s*$',raw):
                body=int(value)
                if body in claimed:
                    claimed[body].add(relative)
        for avatar,spec in SPECS.items():
            name=f'object/player/Player{avatar}.ini'
            raw=archive.read(PREFIX+name)
            ini=descriptor(raw)
            expected={state:{'body':str(spec['body']),'leg':'1'} for state in ('stand','walk')}
            if claimed[spec['body']]!={name} or ini!=expected or evidence[avatar]['nativePlayerIni']['source']['sha256']!=IO['digest'](raw):
                raise ValueError('Body resource is not bound exclusively to '+name)
            if client and (client/name).read_bytes()!=raw:
                raise ValueError('Active native appearance configuration differs '+name)
            records[avatar]={'playerIni':name,'sha256':IO['digest'](raw),'soleIniSelector':True,'sections':ini,
                             'declaredDirectionOrder':list(FACING),
                             'directionEvidence':'Visual inspection of the packed stand rasters in their declared 100px body canvas.'}
    return records, evidence


def isolate(master, cell, foot):
    crop=master.crop(cell)
    alpha=crop.getchannel('A')
    matte=alpha.point(ALPHA_8)
    useful=matte.getbbox()
    if useful is None or min(useful[0],useful[1],crop.width-useful[2],crop.height-useful[3])<1:
        raise ValueError('An original pose meets the boundary of its independently measured cell')
    center=((useful[0]+useful[2])//2,(useful[1]+useful[3])//2)
    if matte.getpixel(center)!=255:
        raise ValueError('The authored pose has no painted core at its registration point')
    ImageDraw.floodfill(matte,center,127)
    h=matte.histogram()
    if h[255]>max(16,.001*h[127]):
        raise ValueError('A side contains a second unrelated silhouette')
    alpha=Image.frombytes('L',alpha.size,bytes(a if owner==127 else 0
                      for a,owner in zip(alpha.tobytes(),matte.tobytes(),strict=True)))
    crop.putalpha(alpha)
    return crop,(foot[0]-cell[0],foot[1]-cell[1]),{'cellLTRB':cell,'connectedPixels':h[127],'discardedIsolatedPixels':h[255],
                                        'poseBoxInCell':alpha.getbbox(),'sourceFeetXY':foot}


def owned_poses(spec):
    file=SOURCE/spec['folder']/'idle-four-directions-v1.png'
    genfile=file.with_suffix('.png.generation.json')
    generations=IO['read'](genfile)
    parent=IO['record'](file)
    if {'file':generations['file'],'sha256':generations['sha256']}!=parent:
        raise ValueError('Owned artwork differs from its historical generation receipt')
    pieces={}
    with Image.open(file) as atlas:
        if atlas.mode!='RGBA' or atlas.size!=(1254,1254):
            raise ValueError('Expected the two-row original painted transparent pose sheet')
        start,stop=spec['gap']
        solid=atlas.getchannel('A').point(ALPHA_8)
        if solid.crop((0,start,atlas.width,stop)).getbbox() or solid.crop((626,0,628,atlas.height)).getbbox():
            raise ValueError('Original direction artwork now crosses its verified transparent gutters')
        y=spec['seam']
        regions={'back':(0,0,627,y),'right':(627,0,1254,y),'front':(0,y,627,1254),'left':(627,y,1254,1254)}
        for name,region in regions.items():
            pieces[name]=isolate(atlas,region,spec['feet'][name])
    return pieces,{'atlas':parent,'receipt':IO['record'](genfile),'horizontalGapAtA8':list(spec['gap']),
                    'verticalPassAtA8':[626,628],'atlasOrder':['back','right','front','left']}


def registered(pose,frame,settings):
    art,root,source=pose
    sx,sy=settings['scale']
    dx,dy=frame['frameOffset']
    tx,ty=settings['targetGround']
    target=(tx-dx,ty-dy)
    width,height=frame['width'],frame['height']
    l,t,r,b=art.getchannel('A').getbbox()
    projected=((l-root[0])*sx+target[0],(t-root[1])*sy+target[1],
               (r-root[0])*sx+target[0],(b-root[1])*sy+target[1])
    error=max(0,-projected[0],-projected[1],projected[2]-width,projected[3]-height)
    if error>.30:
        raise ValueError(f'Placed artwork exceeds its native drawable frame: {projected} vs {width} x {height}')
    affine=(1/(sx*SAMPLES),0,root[0]-target[0]/sx,0,1/(sy*SAMPLES),root[1]-target[1]/sy)
    high=art.convert('RGBa').transform((width*SAMPLES,height*SAMPLES),Image.Transform.AFFINE,affine,
                                     resample=Image.Resampling.BICUBIC)
    composed=high.resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
    return composed,{**source,'targetOriginInFrame':target,'estimatedPaintLTRB':projected}


def create_previews(decoded,check):
    canvas=Image.new('RGB',(820,306),'#314c40')
    canvas.paste('#eadbbd',(410,0,820,306))
    draw=ImageDraw.Draw(canvas)
    enlarged=Image.new('RGB',(812,404),'#314c40')
    titles=ImageDraw.Draw(enlarged)
    for i, (avatar,frames) in enumerate(decoded.items()):
        y=i*153
        for j,(frame,image) in enumerate(frames):
            x=j*102
            dx,dy=frame['frameOffset']
            for shift in (0,410):
                ink='#fff2cd' if shift==0 else '#243d34'
                draw.text((x+shift+8,y+8),f'{avatar} / {FACING[j]}',fill=ink)
                root_y=y+26+SPECS[avatar]['targetGround'][1]
                draw.line((x+shift+16,root_y,x+shift+82,root_y),fill=ink,width=1)
                canvas.paste(image,(x+shift+dx,y+26+dy),image)
                title_y=y+128
                draw.text((x+shift+11,title_y),'1x / 100 px',fill=ink)
            scaled=image.resize((image.width*2,image.height*2),Image.Resampling.NEAREST)
            row_y=i*202
            enlarged.paste(scaled,(x*2+dx*2,row_y+dy*2),scaled)
            titles.text((x*2+10,row_y+4),f'{avatar} / {FACING[j]} / 2x',fill='#fff2d3')
    return IO['png_write'](HERE/'stand-native-contact.png',canvas,check),IO['png_write'](HERE/'stand-pixel-review.png',enlarged,check)


def build(args):
    selectors,header_evidence=holders(args.verify_client)
    fixed,_,original_rows=FIT['package'](FIT['ORIGINAL'])
    active,idx,current_rows=FIT['package'](args.base_data)
    original,current=({row['path'].replace('\\','/').casefold():row for row in rows} for rows in (original_rows,current_rows))
    assets,contracts,notes,decoded=[],[],[],{}
    for role,spec in SPECS.items():
        key=f'object/body/body{spec["body"]}'
        native=key+'_stand.img'
        walking=key+'_walk.img'
        row=original[native]
        src,packed=READER.unpack_resource(fixed,row)
        if (current[native]!=row or READER.unpack_resource(active,current[native])!=(src,packed)
                or args.verify_client and (args.verify_client/native).exists()):
            raise ValueError('The stand slot is already replaced or has a loose mask '+native)
        walk,walk_stream=READER.unpack_resource(fixed,original[walking])
        _, with_header=header_evidence[role]['actions']
        if with_header['path']!=walking or with_header['compressedSha256']!=walk_stream:
            raise ValueError('Original walking proof differs')
        metadata,_=CODEC['inspect_native'](src,metadata_only=True)
        frames=metadata['frames']
        if (metadata['version']!=65536 or metadata['declaredCanvas']!=[100,100] or metadata['directions']!=4
                or metadata['trailingByteLength'] or len(frames)!=4 or any(f['empty'] or f['pixelMode']!=3 for f in frames)):
            raise ValueError('The original stand template no longer has four active positions '+native)
        stand_header,_=header_evidence[role]['actions']
        if stand_header['compressedSha256']!=packed or stand_header['headerHex']!=src[:40].hex():
            raise ValueError('The packed stand source differs from its direction evidence')
        art,source_info=owned_poses(spec)
        pictures,placement={},[]
        for name,frame in zip(FACING,frames,strict=True):
            image,measure=registered(art[name],frame,spec)
            pictures[frame['index']]=image
            placement.append({'direction':name,**measure})
        binary,_,decoded[role]=CODEC['replace_frames'](src,pictures)
        actual,_=CODEC['inspect_native'](binary,metadata_only=True)
        if len(binary)!=len(src) or IO['framing'](binary,actual['frames'])!=IO['framing'](src,frames):
            raise ValueError('Native stand non-pixel framing was altered')
        pngs=[]
        for (before,image),after,measure in zip(decoded[role],actual['frames'],placement,strict=True):
            index=before['index']
            new_alpha=IO['measure'](image)
            old_alpha=IO['measure'](CODEC['decode_native_frame'](src,before))
            top,bottom=new_alpha['8']['bounds'][1::2]
            world_y=spec['targetGround'][1]
            if abs(bottom+before['frameOffset'][1]-world_y)>2 or bottom-top<35 or before['encodedPixelSha256']==after['encodedPixelSha256']:
                raise ValueError(f'Native registered stand visibility or feet drifted {role}/{index}')
            file=IO['png_write'](HERE/'frames'/str(role)/f'{index:02d}-{measure["direction"]}.png',image,args.check)
            measure.update(index=index,nativeOffset=before['frameOffset'],size=image.size,png=file,
                           fixedVisibility=old_alpha,readbackVisibility=new_alpha)
            pngs.append({'index':index,**file})
        if len({record['sha256'] for record in pngs})!=4:
            raise ValueError('Every native direction needs its corresponding independent original art')
        scope={'nativePath':native,'sourceSha256':IO['digest'](src),'sourcePacked':True,'sourceLoose':False}
        file=IO['write'](HERE/Path(native).name,binary,args.check)
        assets.append({**scope,**file,'frames':pngs})
        contracts.append({**scope,'sourcePackageEntry':row,'sourceCompressedSha256':packed,'metadata':metadata})
        notes.append({'avatar':role,'nativePath':native,'binding':selectors[role], 'sourceArt':source_info,
                      'commonScaleXY':spec['scale'],'commonGroundPoint':spec['targetGround'],'frames':placement,
                      'untouchedWalk':{'file':walking,'fixedSourceSha256':IO['digest'](walk),'originalFrameCount':16}})
    contact,zoom=create_previews(decoded,args.check)
    IO['json_write'](HERE/'stand-evidence.json',{'schemaVersion':1,'resources':notes,'review':contact,
                     'pixelReview':zoom,'sourceEvidence':IO['record'](LEGACY)},args.check)
    directory=HERE/args.overlay
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](active)},'sourceIndex':{'sha256':IO['digest'](idx)},'items':contracts}
    pin=IO['json_write'](directory/'source-contract.json',contract,args.check)
    manifest=directory/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original 45–46 temporary form stand poses','sourceContract':pin,
                     'items':assets},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Two exclusive replacement stand slots verified with eight distinct registered directions.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=FIT['ORIGINAL'])
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--overlay',choices=('temp-45-46-stand-fixture-v1','temp-45-46-stand-live-v1'),default='temp-45-46-stand-fixture-v1')
    build(parser.parse_args())
