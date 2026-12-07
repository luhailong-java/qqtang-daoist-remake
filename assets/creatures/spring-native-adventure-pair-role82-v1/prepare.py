"""Compile original Role82 stand, walk and defeat banks."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
SNAIL = HERE.parent/'spring-native-vine-snail-scroll-role130-v1'
APRICOT = HERE.parent/'spring-native-apricot-reed-serpent-role70-110-v1'
WORK = runpy.run_path(str(SNAIL/'prepare.py'))
ADAPTER, ADVENTURE, NATIVE, FIT, IO, READER, STOCK, TOOLS, require = (
    WORK[key] for key in ('ADAPTER','ADVENTURE','NATIVE','FIT','IO','READER','STOCK','TOOLS','require')
)
DESIGNS = ((30007,96,29601,{'walk':APRICOT/'30002-motion.png','idle':APRICOT/'30002-ends.png','ends':APRICOT/'30002-ends.png'}),
           (30010,97,29701,{'walk':SNAIL/'30086-motion.png','idle':SNAIL/'30086-front-idle.png','ends':APRICOT/'30003-ends.png'}))
STOCK_SHA = {'stand':'f5f1f4c3fe45224cb859f1eb7f0b79063bfe3e77b960524cc3c147bbcce33f1c',
             'walk':'ff9f168e3fa22b908bc23f051d03020c84892d030cd099fdc2bda8bf083e9880',
             'die':'da5d89f9d8e98d92ee150354e892db47599d74d85a1e9390e26c3d14a46dd374'}
WALK_PHASE = (0,1,2,0,3,4)
RETREAT_PHASE = (0,1,0,1,0,1,2,3,4,5,6,7)
MIRROR = Image.Transpose.FLIP_LEFT_RIGHT
SHAPES = {'stand':(1,6),'walk':(4,24),'die':(1,12)}
ROW_CUTS = {(30007,'walk'):(0,323,638,971),
            (30010,'walk'):(0,323,624,971),
            (30007,'ends'):(0,481,887)}


def check_relation(action, images):
    if action != 'die':
        WORK['compare_relations'](action,images)
        return
    pixels = [(image.size,image.tobytes()) for image in images]
    repeats = {(i,j) for i,key in enumerate(pixels) for j in range(i+1,len(pixels)) if key==pixels[j]}
    require(repeats=={(0,2),(0,4),(2,4),(1,3),(1,5),(3,5)},'Defeat opening hold changed')


def pick_cel(action, direction, tick, index, sheets):
    if action=='die':
        return 'ends',RETREAT_PHASE[index]
    if action=='stand':
        return 'idle',index
    if index in (10,11) and 'rear-repair' in sheets:
        return 'rear-repair',index-10
    row = 2 if direction==3 else direction
    return 'walk',row*5+WALK_PHASE[tick]


def place_cycle(action, original, sheets):
    placed, provenance = {}, {}
    for i,frame in enumerate(original):
        direction,tick = divmod(i,6)
        repeat = (i-2 if action=='die' and 2<=i<6 else
                  i-3 if action!='die' and tick==3 else None)
        if repeat is not None:
            placed[i] = placed[repeat]
            provenance[i] = {'samePoseAs':repeat}
        elif action=='walk' and direction==2:
            placed[i] = placed[i-12].transpose(MIRROR)
            provenance[i] = {'mirroredFrom':i-12}
        else:
            sheet,cell = pick_cel(action,direction,tick,i,sheets)
            art,bounds = sheets[sheet][cell]
            placed[i] = WORK['place_art'](art,frame)
            provenance[i] = {'atlas':sheet,'cell':cell,'cropLTRB':bounds}
    return placed,provenance


def compile_bank(folder, target, action, donor, sheets, check):
    info,_ = NATIVE['inspect_native'](donor,metadata_only=True)
    width,height = info['declaredCanvas']
    slots = info['frames']
    require(IO['digest'](donor)==STOCK_SHA[action] and (width,height)==(100,100)
            and (info['directions'],len(slots))==SHAPES[action]
            and all(not slot['empty'] and slot['pixelMode']==3 for slot in slots),
            f'{action}: fixed bank geometry changed')
    originals = [NATIVE['decode_native_frame'](donor,slot) for slot in slots]
    check_relation(action,originals)
    placed,provenance = place_cycle(action,originals,sheets)
    packed,_,frames = NATIVE['replace_frames'](donor,placed)
    check_relation(action,[image for _,image in frames])
    contact = Image.new('RGBA',(width*6,height*((len(slots)+5)//6)),'#263f35')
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


def slice_reviewed_sheet(npc, name, columns, cuts, reference, check):
    stem = f'{npc}-{name}'
    source = HERE/(stem+'.png')
    identity = HERE.parents[2]/f'assets/maps/exploration/creatures/{npc}-master-v1.png'
    cells = []
    with Image.open(source) as image:
        width,height = image.size
        require(image.mode=='RGBA' and image.getchannel('A').getextrema()[0]==0 and cuts[-1]==height,
                f'{stem}: reviewed atlas dimensions or transparent area changed')
        for row,(top,bottom) in enumerate(zip(cuts,cuts[1:])):
            for column in range(columns):
                left = width*column//columns
                tile = image.crop((left,top,width*(column+1)//columns,bottom))
                alpha = tile.getchannel('A')
                box = alpha.point(lambda a:255 if a>=72 else 0).getbbox()
                require(box and min(*box[:2],tile.width-box[2],tile.height-box[3])>=1,
                        f'{stem}: figure touches reviewed start/end boundary in cell {row},{column}')
                cel = tile.crop(box)
                cel.putalpha(alpha.crop(box).point(lambda a:a if a>=18 else 0))
                cells.append((cel,[left+box[0],top+box[1],left+box[2],top+box[3]]))
    IO['json_write'](source.with_suffix('.png.generation.json'),{
        **IO['record'](source),'provider':'built-in image_gen','reportedModel':None,'reportedQuality':None,
        'toolOutput':(HERE/(stem+'-tool-output.txt')).read_text(encoding='ascii').strip(),
        'transparentBackgroundRequested':True,'size':[width,height],'reviewedRowSeparators':list(cuts),
        'prompt':IO['record'](HERE/(stem+'-prompt.txt')),'references':[IO['record'](identity),IO['record'](reference)],
    },check)
    return cells


def load_sheets(npc, references, check):
    shapes = {'walk':(5,3),'idle':(3,2),'ends':(4,2)}
    sheets = {}
    for name,grid in shapes.items():
        if (npc,name) in ROW_CUTS:
            sheets[name] = slice_reviewed_sheet(npc,name,grid[0],ROW_CUTS[(npc,name)],references[name],check)
        else:
            sheets[name] = ADAPTER['sheet'](npc,name,check,folder=HERE,grid=grid,reference=references[name])
    sheets['rear-repair'] = ADAPTER['sheet'](npc,'rear-repair',check,folder=HERE,grid=(2,1),reference=HERE/f'{npc}-walk.png')
    return sheets


def build(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    placements = [row for row in audit['placements'] if row[2]==82 or row[1] in (30007,30010)]
    require(placements==[[1604,30007,82,8,0],[1605,30010,82,7,0]],'Fixed Role82 placements changed')
    package,_,entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    plans, attachments = [], []
    for npc,private,cloth,references in DESIGNS:
        cels = load_sheets(npc,references,check)
        banks, poses = {}, {}
        for action in ('stand','walk','die'):
            key = f'object/cloth/cloth18201_{action}.img'
            donor,_ = READER.unpack_resource(package,stock[key])
            banks[action],poses[action] = compile_bank(HERE/str(private),f'cloth{cloth}_{action}.img',action,donor,cels,check)
        maps = {str(mid):count for mid,entity,_,count,_ in placements if npc==entity}
        plans.append({'npcId':npc,'sourceImageId':82,'privateImageId':private,'privateCloth':cloth,'maps':maps,'frames':banks})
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
