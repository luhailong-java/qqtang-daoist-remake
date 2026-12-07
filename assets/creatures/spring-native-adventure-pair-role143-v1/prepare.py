"""Compile Role143's original mole and pangolin, preserving native frame relations."""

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
DESIGNS = ((30114,180,38001,'spring-native-adventure-trio-role139-v1/30096-alpha-repair.png'),
           (30115,181,38101,'spring-native-vine-snail-scroll-role130-v1/30086-motion.png'))
STOCK_SHA = {'stand':'e6236fdaf238ce37ff9b653e26c575ebcd549ccbb9fab77a93ce64fa2397c10c',
             'walk':'a95bda3fdc0e58826a31f196c7472baccedcb7061c3c70b7a9be499bca5b73f3'}
MIRROR = Image.Transpose.FLIP_LEFT_RIGHT


def compare_cycle(action, frames):
    data = [(image.size,image.tobytes()) for image in frames]
    mirror_keys = [(image.size,image.transpose(MIRROR).tobytes()) for image in frames]
    equal = {(i,j) for i,key in enumerate(data) for j in range(i+1,len(data)) if key==data[j]}
    repeat = {(i,i+3) for i in range(len(data)) if i%6<3}
    require(equal==repeat,f'{action}: native three-phase repetition changed')
    mirrored = {(i,j) for i,key in enumerate(mirror_keys) for j in range(i+1,len(data)) if key==data[j]}
    expected = {(i,j) for i in range(6) for j in range(12,18) if i%3==j%3} if action=='walk' else set()
    require(mirrored==expected,f'{action}: native east-west mirror relation changed')


def place_cycle(action, frames, cels):
    placed, painted = {}, {}
    for i,original in enumerate(frames):
        direction,tick = divmod(i,6)
        if tick>=3:
            placed[i] = placed[i-3]
            painted[i] = {'samePoseAs':i-3}
        elif action=='walk' and direction==2:
            placed[i] = placed[i-12].transpose(MIRROR)
            painted[i] = {'mirroredFrom':i-12}
        else:
            column = 3 if action=='stand' else (2 if direction==3 else direction)
            cell = 4*tick+column
            drawing,bounds = cels[cell]
            placed[i] = WORK['place_art'](drawing,original)
            painted[i] = {'atlas':'poses','cell':cell,'cropLTRB':bounds}
    return placed,painted


def compile_bank(folder, target, action, donor, cels, check):
    info,_ = NATIVE['inspect_native'](donor,metadata_only=True)
    width,height = info['declaredCanvas']
    slots = info['frames']
    require(IO['digest'](donor)==STOCK_SHA[action] and (width,height)==(100,100)
            and len(slots)==(6 if action=='stand' else 24)
            and all(not slot['empty'] and slot['pixelMode']==3 for slot in slots),
            f'{action}: fixed bank geometry changed')
    originals = [NATIVE['decode_native_frame'](donor,slot) for slot in slots]
    compare_cycle(action,originals)
    placed,provenance = place_cycle(action,originals,cels)
    packed,_,frames = NATIVE['replace_frames'](donor,placed)
    compare_cycle(action,[image for _,image in frames])
    contact = Image.new('RGBA',(width*6,height*info['directions']),'#263f35')
    labels = ImageDraw.Draw(contact)
    records, poses, cursor = [], [], 0
    for slot,image in frames:
        i = slot['index']
        start = slot['pixelDataOffset']
        require(packed[cursor:start]==donor[cursor:start] and image.size==originals[i].size,
                f'{action}/{i}: native frame metadata changed')
        cursor = start+slot['pixelByteLength']
        left,top,right,bottom = original_bounds = IO['alpha'](originals[i],8)['bounds']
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
    content = IO['write'](folder/target,packed,check)
    grid = IO['png_write'](folder/f'{action}-contact.png',contact,check)
    return {**content,'frames':records},{'donorSha256':STOCK_SHA[action],'grid':grid,'frames':poses}


def build(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    placements = [row for row in audit['placements'] if row[2]==143 or row[1] in (30114,30115)]
    require(placements==[[1646,30114,143,4,0],[1648,30115,143,2,0],[1649,30115,143,3,0]],
            'Fixed Role143 placements changed')
    package,_,entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    plans, attachments = [], []
    for npc,private,cloth,reference in DESIGNS:
        cels = ADAPTER['sheet'](npc,'poses',check,folder=HERE,grid=(4,3),reference=HERE.parent/reference)
        banks, poses = {}, {}
        for action in ('stand','walk'):
            key = f'object/cloth/cloth18809_{action}.img'
            donor,_ = READER.unpack_resource(package,stock[key])
            banks[action],poses[action] = compile_bank(HERE/str(private),f'cloth{cloth}_{action}.img',action,donor,cels,check)
        maps = {str(mid):count for mid,entity,_,count,_ in placements if npc==entity}
        plans.append({'npcId':npc,'sourceImageId':143,'privateImageId':private,'privateCloth':cloth,'maps':maps,'frames':banks})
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
