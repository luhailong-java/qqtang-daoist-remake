"""Register four original walk phases in each native direction of one temporary form."""

import argparse
from io import BytesIO
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
STAND = runpy.run_path(str(HERE.parent/'spring-native-temporary-form-45-46-standing-v1/prepare.py'))
FIT,IO,CODEC,READER,ROOT,SOURCE,SPECS,FACING = (STAND[key] for key in ('FIT','IO','CODEC','READER','ROOT','SOURCE','SPECS','FACING'))
PHASES = ('first passing','first contact','opposite passing','opposite contact')
MAX_STEP_GROUND_DELTA = 2


def read_artist_sources(folder, spec):
    plan_path=folder/'registration.json'
    plan=IO['read'](plan_path)
    known=[IO['record'](SOURCE/spec['folder']/filename) for filename in ('idle-four-directions-v1.png','master.png')]
    atlases={}
    for named in plan['atlases']:
        asset=folder/named
        receipt=asset.with_suffix('.png.generation.json')
        notes=IO['read'](receipt)
        measured=IO['record'](asset)
        if (notes['sha256']!=measured['sha256'] or notes['file']!=measured['file']
                or notes['prompt']!=IO['record'](folder/asset.with_suffix('.prompt.txt').name)
                or [{k:entry[k] for k in ('file','sha256')} for entry in notes['references']][:2]!=known
                or not notes['submittedParameters']['transparent_background']):
            raise ValueError('Walk atlas does not match the actual submission and attached stand/master files')
        with Image.open(asset) as image:
            if (image.mode!='RGBA' or image.size!=(notes['width'],notes['height'])
                    or image.getchannel('A').getextrema()[0]!=0):
                raise ValueError('Expected a real transparent walk sprite sheet')
            atlases[named]={'image':image.copy(),'source':measured,'generation':IO['record'](receipt),
                            'prompt':notes['prompt'],'references':notes['references']}
    return plan,atlases,IO['record'](plan_path)


def validate_order(plan):
    actual=[(frame['direction'],frame['phase']) for frame in plan['frames']]
    expected=[(direction,phase) for direction in FACING for phase in PHASES]
    if actual!=expected or len({(f['atlas'],*f['cell']) for f in plan['frames']})!=16:
        raise ValueError('The four directions need the four distinct native phases in the witnessed order')
    if set(plan['atlasScaleFactors'])!=set(plan['atlases']) or any(v<=0 for v in plan['atlasScaleFactors'].values()):
        raise ValueError('Each original art sheet needs its stable physical source scale')


def prep_pose(art, record):
    cell=record['cell']
    x,y=record['sourceGround']
    if not (0<=cell[0]<x<cell[2]<=art.width and 0<=cell[1]<y<=cell[3]<=art.height):
        raise ValueError('Art cell or the authored ground point lies outside the true sprite sheet')
    crop=art.crop(cell)
    alpha=crop.getchannel('A')
    matte=alpha.point(STAND['ALPHA_8'])
    bounds=matte.getbbox()
    if not bounds:
        raise ValueError('Walking pose has no visible art')
    center=((bounds[0]+bounds[2])//2,(bounds[1]+bounds[3])//2)
    if matte.getpixel(center)!=255:
        raise ValueError('Walking pose does not contain one complete original body')
    ImageDraw.floodfill(matte,center,127)
    counts=matte.histogram()
    if counts[127]<4000 or counts[255]>counts[127]*.006:
        raise ValueError('A designated walk cell contains an unrelated second component')
    # Keep the rendered original silhouette. Detached generated matte crumbs are
    # discarded before reducing the image to its roughly 45–70 pixel game size.
    clean=Image.frombytes('L',crop.size,bytes(a if bit==127 else 0
                          for a,bit in zip(alpha.tobytes(),matte.tobytes(),strict=True)))
    left,top,right,bottom=clean.getbbox()
    if min(left,top,crop.width-right,crop.height-bottom)<1:
        raise ValueError(f'The actual body crosses {record["atlas"]} {record["direction"]} {record["phase"]}')
    crop.putalpha(clean)
    return crop,(x-cell[0],y-cell[1]),{'cellLTRB':cell,'connectedPixels':counts[127],
           'discardedIsolatedPixels':counts[255],'poseBoxInCell':[left,top,right,bottom],'sourceFeetXY':[x,y]}


def motion_readback(decoded, ground_y):
    reviews=[]
    for i,direction in enumerate(FACING):
        legs=[]
        for frame,sprite in decoded[i*4:(i+1)*4]:
            authored=Image.new('RGBA',(100,100))
            authored.paste(sprite,tuple(frame['frameOffset']))
            foot=authored.crop((22,ground_y-18,79,ground_y+3))
            legs.append(foot)
        differences=[]
        for a,b in zip(legs,legs[1:]+legs[:1],strict=True):
            counter=sum(1 for px,qx in zip(a.get_flattened_data(),b.get_flattened_data(),strict=True)
                        if (px[3]>=32 or qx[3]>=32) and sum(abs(k-l) for k,l in zip(px,qx,strict=True))>=88)
            differences.append(counter)
        if min(differences)<11:
            raise ValueError(f'Insufficient decoded lower-body change for the {direction} walk loop: {differences}')
        reviews.append({'direction':direction,'sequentialLegRegionChanges':differences})
    return reviews


def write_previews(folder, decoded, role, ground_y, check):
    tile_w,tile_h=123,119
    base=Image.new('RGB',(tile_w*4*2,tile_h*4),'#284339')
    base.paste('#e4d1a4',(tile_w*4,0,base.width,base.height))
    draw=ImageDraw.Draw(base)
    animations=[Image.new('RGBA',(432,114),'#284339') for _ in range(4)]
    for (frame,sprite) in decoded:
        i=frame['index']
        row,col=divmod(i,4)
        x0,y0=col*tile_w,row*tile_h
        dx,dy=frame['frameOffset']
        for shift,ink in ((0,'#f4e6c2'),(tile_w*4,'#273834')):
            y_axis=y0+12+ground_y
            draw.line((x0+shift+24,y_axis,x0+shift+98,y_axis),fill=ink,width=1)
            draw.text((x0+shift+8,y0+4),f'{FACING[row]} / {col+1}',fill=ink)
            base.paste(sprite,(x0+shift+11+dx,y0+12+dy),sprite)
        animation=animations[col]
        animation.alpha_composite(sprite,(row*108+4+dx,9+dy))
        ImageDraw.Draw(animation).text((row*108+6,6),FACING[row],fill='#f4e6c2')
    blob=BytesIO()
    animations[0].save(blob,'PNG',save_all=True,append_images=animations[1:],duration=[120]*4,loop=0)
    return ({'contact':IO['png_write'](folder/'native-contact.png',base,check),
             'loop':IO['write'](folder/'walk-preview.apng',blob.getvalue(),check), 'loopPreviewDurationMs':120,
             'role':role})


def build(args):
    role=args.role
    spec=SPECS[role]
    folder=HERE/str(role)
    selectors,header_evidence=STAND['holders'](args.verify_client)
    fixed,_,original_rows=FIT['package'](FIT['ORIGINAL'])
    base,index,index_rows=FIT['package'](args.base_data)
    original,current=({row['path'].replace('\\','/').casefold():row for row in rows} for rows in (original_rows,index_rows))
    native=f'object/body/body{spec["body"]}_walk.img'
    stock,packed=READER.unpack_resource(fixed,original[native])
    if (original[native]!=current[native] or READER.unpack_resource(base,current[native])!=(stock,packed)
            or args.verify_client and (args.verify_client/native).exists()):
        raise ValueError('Walk slot is already changed or shadowed '+native)
    history,=[row for row in header_evidence[role]['actions'] if row['action']=='walk']
    if history['path']!=native or history['compressedSha256']!=packed or history['headerHex']!=stock[:40].hex():
        raise ValueError('Body walk fixed header no longer matches the original source evidence')
    meta,_=CODEC['inspect_native'](stock,metadata_only=True)
    frames=meta['frames']
    if (meta['version']!=65536 or meta['directions']!=4 or meta['declaredCanvas']!=[100,100]
            or len(frames)!=16 or meta['trailingByteLength'] or any(f['pixelMode']!=3 or f['empty'] for f in frames)):
        raise ValueError('The native walk needs its original sixteen active direction positions')
    plan,atlases,layout=read_artist_sources(folder,spec)
    validate_order(plan)
    surfaces={}
    notes=[]
    ground_x,ground_y=spec['targetGround']
    for frame,phase in zip(frames,plan['frames'],strict=True):
        index_=frame['index']
        picture=prep_pose(atlases[phase['atlas']]['image'],phase)
        foot_y=min(ground_y,frame['frameOffset'][1]+frame['height'])
        if ground_y-foot_y>MAX_STEP_GROUND_DELTA:
            raise ValueError('Source walk contact geometry moved outside two native pixels')
        ratio=plan['atlasScaleFactors'][phase['atlas']]
        scale=tuple(factor*ratio for factor in plan['scaleXY'])
        registered,trace=STAND['registered'](picture,frame,{'scale':scale,'targetGround':(ground_x,foot_y)})
        surfaces[index_]=registered
        notes.append({**phase,**trace,'registeredGroundPoint':[ground_x,foot_y],'actualScaleXY':scale})
    written,_,decoded=CODEC['replace_frames'](stock,surfaces)
    readback,_=CODEC['inspect_native'](written,metadata_only=True)
    if len(written)!=len(stock) or IO['framing'](written,readback['frames'])!=IO['framing'](stock,frames):
        raise ValueError('Native walk slot framing was altered')
    motion=motion_readback(decoded,ground_y)
    pngs=[]
    for (frame,sprite),record,after in zip(decoded,notes,readback['frames'],strict=True):
        i=frame['index']
        before=IO['measure'](CODEC['decode_native_frame'](stock,frame))
        visible=IO['measure'](sprite)
        bottom=visible['8']['bounds'][3]
        if (frame['encodedPixelSha256']==after['encodedPixelSha256']
                or abs(bottom+frame['frameOffset'][1]-record['registeredGroundPoint'][1])>2):
            raise ValueError(f'The registered raster or floor contact differs at {role}/{i}')
        node=IO['png_write'](folder/'frames'/f'{i:02d}-{record["direction"]}.png',sprite,args.check)
        record.update(index=i,nativeOffset=frame['frameOffset'],size=sprite.size,fixedVisibility=before,readbackVisibility=visible,png=node)
        pngs.append({'index':i,**node})
    if len({item['sha256'] for item in pngs})!=16:
        raise ValueError('The walk needs sixteen independent original frames')
    review=write_previews(folder,decoded,role,ground_y,args.check)
    IO['json_write'](folder/'walk-evidence.json',{'schemaVersion':1,'renderPlan':layout,'binding':selectors[role],
                    'nativePath':native,'commonScaleXY':plan['scaleXY'],'centerAxisX':ground_x,'standGroundY':ground_y,
                    'artSources':{k:{f:v for f,v in art.items() if f!='image'} for k,art in atlases.items()},
                    'frames':notes,'motion':motion,'review':review},args.check)
    item={'nativePath':native,'sourceSha256':IO['digest'](stock),'sourcePacked':True,'sourceLoose':False}
    output=IO['write'](folder/Path(native).name,written,args.check)
    directory=folder/(f'temp-{role}-walk-{args.overlay}-v1')
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](base)},'sourceIndex':{'sha256':IO['digest'](index)},
              'items':[{**item,'sourcePackageEntry':current[native],'sourceCompressedSha256':packed,'metadata':meta}]}
    pin=IO['json_write'](directory/'source-contract.json',contract,args.check)
    manifest=directory/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':f'Original temporary form {role} walk action',
                    'sourceContract':pin,'items':[{**item,**output,'frames':pngs}]},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print(f'Original body {role} walk: 16 unique poses in four verified direction windows.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role',type=int,required=True,choices=tuple(SPECS))
    parser.add_argument('--base-data',type=Path,default=FIT['ORIGINAL'])
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('fixture','live'),default='fixture')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    build(parser.parse_args())
