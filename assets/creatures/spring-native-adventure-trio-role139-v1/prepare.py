"""Compile Role139 adventure sprites while preserving the native two-phase frame order."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
WORK = runpy.run_path(str(HERE.parent/'spring-native-vine-snail-scroll-role130-v1/prepare.py'))
ADAPTER, ADVENTURE, NATIVE, FIT, IO, READER, STOCK, TOOLS, require = (
    WORK[key] for key in ('ADAPTER','ADVENTURE','NATIVE','FIT','IO','READER','STOCK','TOOLS','require')
)
DONOR = 139
DESIGNS = ((30094,174,37401,'spring-native-crab-fish-role144-v1/30098-motion.png'),
           (30095,175,37501,'spring-native-moss-civet-role128-v1/30083-move.png'),
           (30096,176,37601,'spring-native-vine-snail-scroll-role130-v1/30086-motion.png'))
STOCK_SHA = {'stand':'ea99336ab43253bcfb4b4c9f569d240cb93b00e22b05c354ae29d21cc3b94f90',
             'walk':'50570a501ebf178ae559a9a1560f371eb3e12b76951b313d987198b3edce1d4f'}
MIRROR = Image.Transpose.FLIP_LEFT_RIGHT


def compare_cycle(action, frames):
    data = [(image.size,image.tobytes()) for image in frames]
    mirror_keys = [(image.size,image.transpose(MIRROR).tobytes()) for image in frames]
    equal = {(i,j) for i,key in enumerate(data) for j in range(i+1,len(data)) if key == data[j]}
    repeats = {(i,j) for i in range(len(data)) for j in range(i+1,len(data)) if i//6==j//6 and i%2==j%2}
    require(equal == repeats,f'{action}: native two-step repeat relation changed')
    mirrored = {(i,j) for i,key in enumerate(mirror_keys) for j in range(i+1,len(data)) if key == data[j]}
    expected = {(i,j) for i in range(6) for j in range(12,18) if i%2==j%2} if action=='walk' else set()
    require(mirrored == expected,f'{action}: native mirror relation changed')


def place_cycle(action, originals, cels, atlas):
    placed, provenance = {}, {}
    for i,old in enumerate(originals):
        direction,tick = divmod(i,6)
        if tick>=2:
            canonical = direction*6+tick%2
            placed[i] = placed[canonical]
            provenance[i] = {'samePoseAs':canonical}
        elif action=='walk' and direction==2:
            placed[i] = placed[i-12].transpose(MIRROR)
            provenance[i] = {'mirroredFrom':i-12}
        else:
            column = 3 if action=='stand' else (2 if direction==3 else direction)
            cell = tick*4+column
            drawing, bounds = cels[cell]
            placed[i] = WORK['place_art'](drawing,old)
            provenance[i] = {'atlas':atlas,'cell':cell,'cropLTRB':bounds}
    return placed, provenance


def compile_bank(folder, target, action, donor, cels, check, atlas='poses'):
    info,_ = NATIVE['inspect_native'](donor,metadata_only=True)
    width,height = info['declaredCanvas']
    slots = info['frames']
    require(IO['digest'](donor)==STOCK_SHA[action] and (width,height)==(100,100)
            and len(slots)==(6 if action=='stand' else 24)
            and all(not slot['empty'] and slot['pixelMode']==3 for slot in slots),
            f'{action}: fixed bank geometry changed')
    original = [NATIVE['decode_native_frame'](donor,slot) for slot in slots]
    compare_cycle(action,original)
    placed,provenance = place_cycle(action,original,cels,atlas)
    packed,_,frames = NATIVE['replace_frames'](donor,placed)
    compare_cycle(action,[image for _,image in frames])
    contact = Image.new('RGBA',(width*6,height*info['directions']),'#263f35')
    labels = ImageDraw.Draw(contact)
    records, poses, cursor = [], [], 0
    for slot,image in frames:
        i = slot['index']
        start = slot['pixelDataOffset']
        require(packed[cursor:start]==donor[cursor:start] and image.size==original[i].size,
                f'{action}/{i}: native frame metadata changed')
        cursor = start+slot['pixelByteLength']
        left,top,right,bottom = original_bounds = IO['alpha'](original[i],8)['bounds']
        x1,y1,x2,y2 = art_bounds = IO['alpha'](image,32)['bounds']
        require(left<=x1<x2<=right and top<=y1<y2<=bottom and bottom-y2<=2,
                f'{action}/{i}: art exceeded native support or foot baseline')
        records.append({'index':i,**IO['png_write'](folder/action/f'{i:02}.png',image,check)})
        poses.append({'index':i,'offset':slot['frameOffset'],'sourceBounds':original_bounds,
                      'paintedBounds':art_bounds,'footerDifference':bottom-y2,**provenance[i]})
        x,y = i%6*width,i//6*height
        dx,dy = slot['frameOffset']
        contact.alpha_composite(image,(x+dx,y+dy))
        labels.text((x+2,y+4),f'{action} {i:02}',fill='#ffefd5')
    require(cursor==len(packed)==len(donor),f'{action}: native container length changed')
    item = IO['write'](folder/target,packed,check)
    grid = IO['png_write'](folder/f'{action}-contact.png',contact,check)
    return {**item,'frames':records},{'donorSha256':STOCK_SHA[action],'grid':grid,'frames':poses}


def tapir_cells(reference, check):
    original = HERE/'30096-poses.png'
    identity = HERE.parents[2]/'assets/maps/exploration/creatures/30096-master-v1.png'
    with Image.open(original) as image:
        dimensions = list(image.size)
    IO['json_write'](original.with_suffix('.png.generation.json'),{
        **IO['record'](original),'provider':'built-in image_gen','reportedModel':None,'reportedQuality':None,
        'toolOutput':(HERE/'30096-poses-tool-output.txt').read_text(encoding='ascii').strip(),
        'transparentBackgroundRequested':True,'size':dimensions,'prompt':IO['record'](HERE/'30096-poses-prompt.txt'),
        'references':[IO['record'](identity),IO['record'](HERE.parent/reference)],
    },check)
    return read_tapir_cutout(original,identity,check)


def read_tapir_cutout(original, identity, check):
    cutout = HERE/'30096-alpha-repair.png'
    cells = []
    with Image.open(cutout) as image:
        require(image.mode=='RGBA' and image.getchannel('A').getextrema()[0]==0,'Tapir cutout has no zero-alpha area')
        width,height = image.size
        for row in range(2):
            for column in range(4):
                left,top = width*column//4,height*row//2
                tile = image.crop((left,top,width*(column+1)//4,height*(row+1)//2))
                alpha = tile.getchannel('A')
                box = alpha.point(lambda value:255 if value>=72 else 0).getbbox()
                require(box and min(*box[:2],tile.width-box[2],tile.height-box[3])>=1,
                        f'Incomplete tapir cutout in cell {row},{column}')
                placed = tile.crop(box)
                placed.putalpha(alpha.crop(box).point(lambda value:value if value>=18 else 0))
                cells.append((placed,[left+box[0],top+box[1],left+box[2],top+box[3]]))
    IO['json_write'](cutout.with_suffix('.png.generation.json'),{
        **IO['record'](cutout),'provider':'built-in image_gen','reportedModel':None,'reportedQuality':None,
        'toolOutput':(HERE/'30096-alpha-repair-tool-output.txt').read_text(encoding='ascii').strip(),
        'transparentBackgroundRequested':True,'size':[width,height],
        'prompt':IO['record'](HERE/'30096-alpha-repair-prompt.txt'),
        'references':[IO['record'](original),IO['record'](identity)],
    },check)
    return cells


def build(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    entities = {npc for npc,_,_,_ in DESIGNS}
    placements = [row for row in audit['placements'] if row[2]==DONOR or row[1] in entities]
    expected = [[1637,30094,139,3,0],[1637,30095,139,2,0],[1638,30095,139,4,0],[1646,30096,139,3,0]]
    require(placements==expected,'Fixed Role139 placements changed')
    package,_,entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    plans, attachments = [], []
    for npc,private,cloth,reference in DESIGNS:
        cels = tapir_cells(reference,check) if npc==30096 else ADAPTER['sheet'](
            npc,'poses',check,folder=HERE,grid=(4,2),reference=HERE.parent/reference)
        banks, poses = {}, {}
        for action in ('stand','walk'):
            key = f'object/cloth/cloth18805_{action}.img'
            donor,_ = READER.unpack_resource(package,stock[key])
            atlas = 'alpha-repair' if npc==30096 else 'poses'
            banks[action],poses[action] = compile_bank(HERE/str(private),f'cloth{cloth}_{action}.img',action,donor,cels,check,atlas)
        maps = {str(mid):count for mid,entity,_,count,_ in placements if npc==entity}
        plans.append({'npcId':npc,'sourceImageId':DONOR,'privateImageId':private,'privateCloth':cloth,'maps':maps,'frames':banks})
        attachments.append({'npcId':npc,'privateImageId':private,'maps':maps,'banks':poses})
    manifest = HERE/'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':plans},check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'sourcePlacements':placements,'render':attachments},check)
    _,_,_,maps,rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} banks, {sum(row["nonemptyPositions"] for row in rows)} native positions, {len(maps)} battlefields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
