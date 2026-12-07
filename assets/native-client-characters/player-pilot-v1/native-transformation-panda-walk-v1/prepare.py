
"""Register the four walking directions of the original Jade Palm Bamboo Bear."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SECOND = runpy.run_path(str(HERE.parent/'native-transformation-standing-second-v1/prepare.py'))
FIRST, PROP, UTIL, ROOT, STOCK, CODEC, READER, key = (
    SECOND[name] for name in ('FIRST','PROP','UTIL','ROOT','STOCK','CODEC','READER','key')
)
package, digest, record, read, write, write_png, write_json = (
    UTIL[name] for name in ('package','digest','record','read','write','write_png','write_json')
)
NATIVE = 'object/body/body14401_walk.img'
STANDING = NATIVE.replace('_walk.img','_stand.img')
DIRECTIONS = ('right','back','left','front')
GROUND = dict(zip(DIRECTIONS,(83,82,83,82),strict=True))
PAIRS = {3:0,9:6,15:12}


def authored_sources():
    selection = read(HERE/'pose-selection.json')
    result = {}
    for direction in DIRECTIONS:
        row = selection[direction]
        source = HERE/f'{direction}-walk-master.png'
        generation = source.with_suffix('.png.generation.json')
        if record(source)['sha256']!=read(generation)['sha256'] or record(source)['sha256']!=row['sourceSha256']:
            raise ValueError('Approved native pose artwork has changed: '+direction)
        with Image.open(source) as image:
            matte = image.getchannel('A')
            if image.mode!='RGBA' or matte.getextrema()[0]!=0:
                raise ValueError('The six authored poses must share a clear transparent matte')
            total = sum(matte.histogram()[8:])
            boxes = row['cropBoxesOrderedAsGenerated']
            keep = sum(sum(matte.crop(box).histogram()[8:]) for box in boxes)
            if not 0 <= total-keep <= total*.001 or len(boxes)!=6:
                raise ValueError(f'Independent six-body alpha ownership changed: {direction}')
        result[direction] = (source,row,record(generation))
    return result


def standing_art(active):
    bundle = HERE.parent/'native-transformation-standing-second-v1/manifest.json'
    owned, = (r for r in read(bundle)['items'] if key(r['nativePath'])==STANDING)
    file = ROOT/owned['file']
    source = record(file)
    if source['sha256']!=owned['sha256']:
        raise ValueError('The already accepted bamboo bear standing poses changed')
    if active.resolve()!=STOCK.resolve():
        pkg,_,rows = package(active)
        row, = (item for item in rows if key(item['path'])==STANDING)
        if digest(READER.unpack_resource(pkg,row)[0])!=source['sha256']:
            raise ValueError('The offered pinned package does not contain the original authored bamboo bear stand')
    return source


def motion_validation(pose_info, decoded):
    decisions={}
    for group,direction in enumerate(DIRECTIONS):
        row=pose_info[direction][1]
        middle,last=(decoded[group*6+ind][1] for ind in (2,5))
        middle_crop,last_crop=(p.crop((0,p.height*2//3,p.width,p.height)) for p in (middle,last))
        if (middle_crop.size,middle_crop.tobytes())==(last_crop.size,last_crop.tobytes()):
            raise ValueError('Opposite contact poses have identical lower bodies: '+direction)
        if direction in ('front','back'):
            poses=[]
            for image in (middle,last):
                width,height=image.size
                feet=image.getchannel('A').point(lambda a:255 if a>=64 else 0)
                poses.append([feet.crop((x,0,r,height)).getbbox()[3]
                              for x,r in ((3,width//2),(width//2,width-3))])
            if poses[0][1]<=poses[0][0] or poses[1][0]<=poses[1][1]:
                raise ValueError('Front/back foot-contact phase did not reverse at native size: '+direction)
            decisions[direction]={'nativeBootBottomYCompared':poses,'nativeVisualReview':row['visualGait']}
        else:
            if any(half not in row['visualGait'] for half in ('firstStep','secondStep')):
                raise ValueError('The opposing near/far profile contacts require an observed result: '+direction)
            decisions[direction]={'nativeVisualReview':row['visualGait']}
    return decisions


def build(base_data,client,check):
    history, players, selector = SECOND['check_source'](client)
    lineage = standing_art(base_data)
    source_witness = next(row for row in history[44]['actions'] if row['action']=='walk')
    atlases = authored_sources()
    native_before, _, rows = package(STOCK)
    entry, = (row for row in rows if key(row['path'])==NATIVE)
    before, compressed = READER.unpack_resource(native_before,entry)
    if (entry,compressed,before[:40].hex())!=(source_witness['index'],source_witness['compressedSha256'],source_witness['headerHex']):
        raise ValueError('The actual native panda walk envelope has changed')
    if client and (client/NATIVE).exists():
        raise ValueError('The native walking resource has a conflicting loose path')
    md, _ = CODEC['inspect_native'](before,metadata_only=True)
    if (md['frameCount'],md['directions'],md['declaredCanvas'])!=(24,4,[100,100]):
        raise ValueError('Expected native 6 poses per direction')
    pictures,stock_refs,before_receipts,poses = {},{},{},[]
    for frame in md['frames']:
        if frame['empty'] or frame['pixelMode']!=3:
            raise ValueError('Expected nonempty mode3 body anchors')
        n = frame['index']
        heading,local=divmod(n,6)
        direction=DIRECTIONS[heading]
        path,selection,generation=atlases[direction]
        old=CODEC['decode_native_frame'](before,frame)
        stock_refs[n]=old
        region=(0,0,old.width,GROUND[direction]-frame['frameOffset'][1])
        contact=old.crop(region)
        if n in PAIRS:
            donor=PAIRS[n]
            if old.size!=stock_refs[donor].size or old.tobytes()!=stock_refs[donor].tobytes():
                raise ValueError('Known source duplicate diverged')
            pictures[n]=pictures[donor]
            trace={**poses[donor],'repeatsOriginalPose':donor}
        else:
            cell=selection['generatedCellsForNativeOrder'][local]
            box=selection['cropBoxesOrderedAsGenerated'][cell]
            if repair := selection.get('repairForGeneratedCell', {}).get(str(cell)):
                path=ROOT/repair['file']
                generation=record(path.with_suffix('.png.generation.json'))
                if record(path)['sha256']!=repair['sha256'] or read(ROOT/generation['file'])['sha256']!=repair['sha256']:
                    raise ValueError('The reviewed limb correction changed')
                with Image.open(path) as raw_repair:
                    cell_picture=raw_repair.crop(repair['cropBox'])
                alpha=cell_picture.getchannel('A')
                cell_picture.putalpha(alpha.point(lambda a: a if a>=repair['alphaFloor'] else 0))
                fitted_source=HERE/'right-walk-forepaw-repair-cell.png'
                crop_record=write_png(fitted_source,cell_picture,check)
                box=(0,0,*cell_picture.size)
                path=fitted_source
            art,trace=FIRST['register_pose'](path,box,contact)
            if repair:
                trace['repairAlphaNormalization']={'crop':repair['cropBox'],'alphaFloor':repair['alphaFloor'],
                                                   'derivedArt':crop_record,'originalSource':repair['file']}
            pictures[n]=Image.new('RGBA',old.size)
            pictures[n].paste(art,(0,0))
            trace.update(drawnAtlasCell=cell,sourceGeneration=generation)
        before_receipts[n]=FIRST['MAP']['coverage'](contact.getchannel('A'))
        poses.append({**trace,'index':n,'direction':direction,'worldGroundY':GROUND[direction],
                      'stockFullAperture':FIRST['MAP']['coverage'](old.getchannel('A'))})
    after, _, frames=CODEC['replace_frames'](before,pictures)
    output=Image.new('RGBA',(840,520),'#2c4337')
    legend=ImageDraw.Draw(output)
    exports, trail = [],0
    for (frame,picture),old in zip(frames,md['frames'],strict=True):
        n,offset=frame['index'],frame['pixelDataOffset']
        if (before[trail:offset]!=after[trail:offset] or old['frameOffset']!=frame['frameOffset']
                or (old['width'],old['height'])!=picture.size):
            raise ValueError(f'Native walk transform or nonpixel fields changed: {n}')
        trail=offset+frame['pixelByteLength']
        matte=FIRST['MAP']['coverage'](picture.getchannel('A'))
        edge,fill=FIRST['CART']['alpha_error'](before_receipts[n],picture.getchannel('A'))
        if (edge>1 or fill>.12 or frame['frameOffset'][1]+matte[0]['box'][3]!=poses[n]['worldGroundY']
                or picture.tobytes()==stock_refs[n].tobytes()):
            raise ValueError(f'Motion frame did not meet source geometry or ground reference: {n}')
        export=write_png(HERE/'frames'/f'walk-{n:02d}.png',picture,check)
        exports.append({'index':n,**export})
        poses[n].update(nativeOffset=frame['frameOffset'],visibleMatte=matte,groundCropSourceAlpha=before_receipts[n],
                        maximumEdgeDelta=edge,maximumCoverageDelta=fill,art=export)
        x,y=(n%6)*140,(n//6)*130
        dx,dy=frame['frameOffset']
        output.alpha_composite(picture,(x+20+dx,y+10+dy))
        legend.text((x+7,y+3),f'{poses[n]["direction"]} / {n%6}',fill='#f3e3bc')
    if after[trail:]!=before[trail:] or len(after)!=len(before) or len({r['sha256'] for r in exports})!=21:
        raise ValueError('Native alias structure or container trailer changed')
    movement=motion_validation(atlases,frames)
    review=write_png(HERE/'native-contact.png',output,check)
    scope={'nativePath':entry['path'].replace('\\','/'),'sourceSha256':digest(before),'sourcePacked':True,'sourceLoose':False}
    item={**scope,**write(HERE/Path(NATIVE).name,after,check),'frames':exports}
    evidence=write_json(HERE/'art-evidence.json',{'schemaVersion':1,'frames':poses,'player':players[44],
                        'selector':selector,'validatedWalkContacts':movement,'sourceIdentityStand':lineage,'contact':review},check)
    write_json(HERE/'manifest.json',{'schemaVersion':1,'evidence':evidence,'items':[item]},check)
    return [item],[{**scope,'sourcePackageEntry':entry,'sourceCompressedSha256':compressed,'metadata':md}]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base-data',type=Path,default=STOCK)
    p.add_argument('--verify-client',type=Path)
    p.add_argument('--overlay',choices=('panda-walk-fixture-v1','panda-walk-live-v1'),default='panda-walk-fixture-v1')
    p.add_argument('--check',action='store_true')
    p.add_argument('--fixture',action='store_true')
    options=p.parse_args()
    items,sources=build(options.base_data,options.verify_client,options.check)
    manifest,contract=PROP['overlay'](HERE/options.overlay,options.base_data,items,sources,options.check)
    if options.fixture:
        UTIL['fixture'](options.base_data,manifest,contract,options.check)
    print('Verified four original panda walk directions and 24 native pose positions.')


if __name__=='__main__':
    main()
