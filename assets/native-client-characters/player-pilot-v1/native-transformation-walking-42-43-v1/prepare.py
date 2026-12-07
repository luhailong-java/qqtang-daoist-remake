"""Install the authored short walk for temporary form 42 or 43 in a fixed native slot."""

import argparse
from io import BytesIO
from pathlib import Path
import runpy
from statistics import median

from PIL import Image, ImageDraw


HERE=Path(__file__).resolve().parent
STANDING=HERE.parent/'native-transformation-standing-second-v1'
SECOND=runpy.run_path(str(STANDING/'prepare.py'))
ROOT,UTIL,CODEC,READER,STOCK,key=(SECOND[k] for k in ('ROOT','UTIL','CODEC','READER','STOCK','key'))
WALK=runpy.run_path(str(ROOT/'assets/characters/spring-native-temporary-form-45-46-walking-v1/prepare.py'))
IO=WALK['IO']
REGISTER=WALK['STAND']['registered']
FACING,PHASES=(WALK[k] for k in ('FACING','PHASES'))
SHEETS=('first-steps.png','opposite-steps.png')
CONTRACT={
    42:{'body':14201,'standingMaster':'ink-fox-compact-master.png',
        'anchorsX':(57,51,42,51),'aimWidths':(45,49,44,49),'aimHeights':(56,46,56,55)},
    43:{'body':14301,'standingMaster':'lingzhi-compact-master.png',
        'anchorsX':(50,52,50,52),'aimWidths':(33,33,33,33),'aimHeights':(58,58,58,58)},
}


def owned_art(role,folder,spec):
    expected=[IO['record'](STANDING/spec['standingMaster']),IO['record'](STANDING/str(role)/'stand-03.png')]
    drawings,evidence={},{}
    for name in SHEETS:
        asset=folder/name
        prompt=asset.with_suffix('.prompt.txt')
        receipt=asset.with_suffix('.png.generation.json')
        metadata=IO['read'](receipt)
        chosen=IO['record'](asset)
        if (chosen!={k:metadata[k] for k in ('file','sha256')} or metadata['prompt']!=IO['record'](prompt)
                or metadata['submittedParameters']['transparent_background'] is not True
                or [{k:ref[k] for k in ('file','sha256')} for ref in metadata['references']][:2]!=expected):
            raise ValueError('Original transparent walk source and actual attached references differ '+name)
        with Image.open(asset) as atlas:
            if atlas.mode!='RGBA' or atlas.getchannel('A').getextrema()[0]!=0 or atlas.size!=(metadata['width'],metadata['height']):
                raise ValueError('Expected the original true-alpha walk sheet '+name)
            drawings[name]=atlas.copy()
        evidence[name]={'file':chosen,'generation':IO['record'](receipt),'prompt':IO['record'](prompt),
                        'references':metadata['references']}
    return drawings,evidence


def read_plan(folder,drawings):
    path=folder/'registration.json'
    plan=IO['read'](path)
    if ([(row['direction'],row['phase']) for row in plan['frames']]!=[(d,p) for d in FACING for p in PHASES]
            or len({(row['atlas'],*row['cell']) for row in plan['frames']})!=16):
        raise ValueError('Four independent phases are required in every native walk direction')
    entries=[(row,WALK['prep_pose'](drawings[row['atlas']],row)) for row in plan['frames']]
    return entries,IO['record'](path)


def standing_ground(role):
    evidence=IO['read'](STANDING/'art-evidence.json')
    chosen,=(row for row in evidence['tracks'] if row['avatarRoleId']==role)
    return [frame['groundY'] for frame in chosen['frames']]


def expanded_aperture(frames,poses,ground_points,nominal):
    # Calibrate the two independently painted sheets by anatomical body size, then
    # keep one shared scale within each direction's two-frame pair.
    widths,heights=[],[]
    limits_x,limits_y=[],[]
    for frame,pose,(ground_x,ground_y) in zip(frames,poses,ground_points,strict=True):
        crop, (rx,ry), proof=pose
        left,top,right,bottom=proof['poseBoxInCell']
        ox,oy=frame['frameOffset']
        x,y=ground_x-ox,ground_y-oy
        widths.append(right-left)
        heights.append(bottom-top)
        limits_x.extend(((x-.45)/max(1,rx-left),(frame['width']-x-.45)/max(1,right-rx)))
        limits_y.extend(((y-.48)/max(1,ry-top),(frame['height']-y+.18)/max(1,bottom-ry)))
    return min(nominal[0]/median(widths),*limits_x),min(nominal[1]/median(heights),*limits_y)


def previews(folder,decoded,footing,check):
    side_x,side_y=112,116
    poster=Image.new('RGB',(side_x*8,side_y*4),'#2f493e')
    poster.paste('#e4cf9f',(side_x*4,0,poster.width,poster.height))
    labels=ImageDraw.Draw(poster)
    phases=[Image.new('RGBA',(side_x*4,side_y),'#2f493e') for _ in range(4)]
    for (frame,image),feet in zip(decoded,footing,strict=True):
        i=frame['index']
        direction,phase=divmod(i,4)
        off_x,off_y=frame['frameOffset']
        x,y=phase*side_x,direction*side_y
        for gap,color in ((0,'#f4e6bb'),(side_x*4,'#2f3c30')):
            labels.text((x+gap+4,y+5),f'{FACING[direction]} / {phase+1}',fill=color)
            labels.line((x+gap+17,y+12+feet[1],x+gap+94,y+12+feet[1]),fill=color,width=1)
            poster.paste(image,(x+gap+off_x+6,y+12+off_y),image)
        phases[phase].alpha_composite(image,(direction*side_x+off_x+6,12+off_y))
        ImageDraw.Draw(phases[phase]).text((direction*side_x+5,5),FACING[direction],fill='#f4e6bb')
    buffer=BytesIO()
    phases[0].save(buffer,'PNG',save_all=True,append_images=phases[1:],duration=[120]*4,loop=0)
    return {'contact':IO['png_write'](folder/'native-contact.png',poster,check),
            'previewLoop':IO['write'](folder/'walk-preview.apng',buffer.getvalue(),check),'previewFrameMs':120}


def build(args):
    role=args.role
    spec=CONTRACT[role]
    folder=HERE/str(role)
    historical,players,selector=SECOND['check_source'](args.verify_client)
    fixed,_,rows=UTIL['package'](STOCK)
    base,index,current_rows=UTIL['package'](args.base_data)
    original,current=({key(row['path']):row for row in items} for items in (rows,current_rows))
    path=f'object/body/body{spec["body"]}_walk.img'
    row=original[path]
    stock,packed=READER.unpack_resource(fixed,row)
    if (current[path]!=row or READER.unpack_resource(base,current[path])!=(stock,packed)
            or args.verify_client and (args.verify_client/path).exists()):
        raise ValueError('Exact native walk slot is masked or already replaced '+path)
    pin,=(data for data in historical[role]['actions'] if data['action']=='walk')
    if (pin['path'],pin['compressedSha256'],pin['headerHex'])!=(path,packed,stock[:40].hex()):
        raise ValueError('Walker fixed template and header proof disagree')
    metadata,_=CODEC['inspect_native'](stock,metadata_only=True)
    frames=metadata['frames']
    if (metadata['version']!=65536 or metadata['directions']!=4 or metadata['declaredCanvas']!=[100,100]
            or len(frames)!=16 or metadata['trailingByteLength'] or any(f['empty'] or f['pixelMode']!=3 for f in frames)):
        raise ValueError('Expected sixteen native body pixels arranged in four distinct direction ranges')
    standing=standing_ground(role)
    artwork,receipts=owned_art(role,folder,spec)
    parts,registration=read_plan(folder,artwork)
    ground=[]
    for i,frame in enumerate(frames):
        direction=i//4
        ground.append((spec['anchorsX'][direction],min(standing[direction],frame['frameOffset'][1]+frame['height'])))
    notes,assembled=[],{}
    for slot in range(0,16,2):
        direction=slot//4
        paired=parts[slot:slot+2]
        choices,poses=zip(*paired,strict=True)
        sizes=(spec['aimWidths'][direction],spec['aimHeights'][direction])
        scale=expanded_aperture(frames[slot:slot+2],poses,ground[slot:slot+2],sizes)
        if min(scale)<=0:
            raise ValueError('An original body origin does not fall inside its native frame')
        for i in range(slot,slot+2):
            original_order,pose=parts[i]
            assembled[i], compiled=REGISTER(pose,frames[i],{'scale':scale,'targetGround':ground[i]})
            notes.append({**original_order,**compiled,'targetGround':ground[i],'projectionXY':scale})
    payload,_,decoded=CODEC['replace_frames'](stock,assembled)
    verify,_=CODEC['inspect_native'](payload,metadata_only=True)
    if len(payload)!=len(stock) or IO['framing'](payload,verify['frames'])!=IO['framing'](stock,frames):
        raise ValueError('Original walk frame windows or container bytes changed')
    output=[]
    for (frame,image),after,note in zip(decoded,verify['frames'],notes,strict=True):
        i=frame['index']
        expected=IO['measure'](CODEC['decode_native_frame'](stock,frame))
        a=IO['measure'](image)
        if (after['encodedPixelSha256']==frame['encodedPixelSha256']
                or abs(a['8']['bounds'][3]+frame['frameOffset'][1]-ground[i][1])>2
                or a['32']['visiblePixels']<expected['32']['visiblePixels']*.57):
            raise ValueError(f'Original shape or stable contact is missing for {role} frame {i}')
        pointer=IO['png_write'](folder/'frames'/f'{i:02d}-{note["direction"]}.png',image,args.check)
        output.append({'index':i,**pointer})
        note.update({'index':i,'readback':pointer,'nativeOffset':frame['frameOffset'],
                     'nativeSize':image.size,'fixedVisibility':expected,'newVisibility':a})
    if len({pose['sha256'] for pose in output})!=16:
        raise ValueError('Walking needs independent authored poses at all sixteen frames')
    motion=WALK['motion_readback'](decoded,round(median(v[1] for v in ground)))
    images=previews(folder,decoded,ground,args.check)
    IO['json_write'](folder/'walk-evidence.json',{'schemaVersion':1,'playerRegistration':players[role],'nativeSelector':selector,
                     'originalPath':path,'sourceArtwork':receipts,'registration':registration,'frames':notes,
                     'motion':motion,'standingGroundY':standing,'review':images},args.check)
    props={'nativePath':path,'sourceSha256':IO['digest'](stock),'sourcePacked':True,'sourceLoose':False}
    file=IO['write'](folder/Path(path).name,payload,args.check)
    directory=folder/f'temp-{role}-walk-{args.overlay}-v1'
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](base)},'sourceIndex':{'sha256':IO['digest'](index)},
              'items':[{**props,'sourcePackageEntry':row,'sourceCompressedSha256':packed,'metadata':metadata}]}
    source=IO['json_write'](directory/'source-contract.json',contract,args.check)
    manifest=directory/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':f'Original temporary form {role} short walk',
                    'sourceContract':source,'items':[{**props,**file,'frames':output}]},args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data,manifest,contract,args.check)
    print(f'Original native temporary body {role} four-direction walk: 16 independent verified positions.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role',required=True,type=int,choices=tuple(CONTRACT))
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('fixture','live'),default='fixture')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args())
