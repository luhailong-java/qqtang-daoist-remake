"""Build three separate originals for the native cloth17901 donor."""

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
MUSHROOM = HERE.parent/'spring-native-gourd-mushroom-role129-v1'
PANGOLIN = HERE.parent/'spring-native-adventure-pair-role143-v1'
OTTER = HERE.parent/'spring-native-adventure-trio-role139-v1'
CHESTNUT = HERE.parent/'spring-native-adventure-pair-role82-v1'
DESIGNS = (
    (30051,79,61,26101,{'walk':MUSHROOM/'30085-motion.png','idle':MUSHROOM/'30085-idle.png','ends':CHESTNUT/'30007-ends.png'}),
    (30057,79,62,26201,{'walk':PANGOLIN/'30115-poses.png','idle':PANGOLIN/'30115-poses.png','ends':CHESTNUT/'30010-ends.png'}),
    (30066,114,185,38501,{'walk':OTTER/'30095-poses.png','idle':OTTER/'30095-poses.png','ends':CHESTNUT/'30007-ends.png'}),
)
STOCK_SHA = {'stand':'63c2d18d6ec5fe3f7730499cb84635f352d35cfce6dd1000656694fd5a623a40',
             'walk':'7eede3a8d763a412a2daef905af4d6ac6025177cd02594a5cfdad6dc6ea9b693',
             'die':'4656659c1e75b3029a804ffc314f38ecb14711e26ced177425426d73b5526f6c'}
SHAPES = {'stand':(120,120,1,6),'walk':(120,120,4,24),'die':(120,192,1,9)}
MIRROR = Image.Transpose.FLIP_LEFT_RIGHT
ROW_CUTS = {(30057,'ends'):(0,260,510,724), (30066,'ends'):(0,450,840,1247)}


def check_relation(action, frames, duplicate_from):
    keys = [(image.size,image.tobytes()) for image in frames]
    first_position = {}
    repeats = {}
    for index, key in enumerate(keys):
        first = first_position.setdefault(key,index)
        if index != first:
            repeats[index] = first
    require(repeats==duplicate_from,f'{action}: exact pose repetition differs from the donor')
    reflected = [(image.size,image.transpose(MIRROR).tobytes()) for image in frames]
    mirrored = {(i,j) for i,key in enumerate(reflected) for j in range(i+1,len(frames)) if key==keys[j]}
    expected = set()
    if action=='walk':
        expected = {(east,west) for east in range(6) for west in range(12,18)
                    if duplicate_from.get(east,east) == duplicate_from.get(west,west)-12}
    require(mirrored==expected,f'{action}: unexpected native mirror relation')


def pick_cel(action, i):
    if action=='stand':
        return 'idle',i
    direction,tick = divmod(i,6)
    return 'walk',(2 if direction==3 else direction)*6+tick


def place_cycle(action, originals, sheets, duplicate_from, side_atlas_faces_west):
    frames,provenance = {}, {}
    retreat_poses = iter(range(len(originals)))
    for i,original in enumerate(originals):
        if i in duplicate_from:
            source = duplicate_from[i]
            frames[i] = frames[source]
            provenance[i] = {'reusedFrom':source}
        elif action=='walk' and 12<=i<18:
            frames[i] = frames[i-12].transpose(MIRROR)
            provenance[i] = {'mirroredFrom':i-12}
        else:
            if action=='walk' and 18<=i<21 and 'front-repair' in sheets:
                atlas,cell = 'front-repair',i-18
            elif action=='walk' and 3<=i<6 and 'east-repair' in sheets:
                atlas,cell = 'east-repair',i-3
            elif action=='die':
                atlas,cell = 'ends',next(retreat_poses)
            else:
                atlas,cell = pick_cel(action,i)
            art,bounds = sheets[atlas][cell]
            reverse_artwork = action=='walk' and i<6 and side_atlas_faces_west
            if reverse_artwork:
                art = art.transpose(MIRROR)
            frames[i] = WORK['place_art'](art,original)
            provenance[i] = {'atlas':atlas,'cell':cell,'cropLTRB':bounds}
            if reverse_artwork:
                provenance[i]['mirroredAtlasHorizontally'] = True
    return frames,provenance


def compile_bank(folder, target, action, donor, sheets, check, *, donor_hash=None, donor_shape=None,
                 duplicate_from=None, side_atlas_faces_west=False):
    info,_ = NATIVE['inspect_native'](donor,metadata_only=True)
    width,height = info['declaredCanvas']
    slots = info['frames']
    sha256 = donor_hash if donor_hash is not None else STOCK_SHA[action]
    shape = donor_shape if donor_shape is not None else SHAPES[action]
    require(IO['digest'](donor)==sha256 and (width,height,info['directions'],len(slots))==shape
            and all(not slot['empty'] and slot['pixelMode']==3 for slot in slots),
            f'{action}: fixed bank geometry changed')
    originals = [NATIVE['decode_native_frame'](donor,slot) for slot in slots]
    duplicates = duplicate_from or {}
    check_relation(action,originals,duplicates)
    placed,provenance = place_cycle(action,originals,sheets,duplicates,side_atlas_faces_west)
    packed,_,frames = NATIVE['replace_frames'](donor,placed)
    check_relation(action,[image for _,image in frames],duplicates)
    columns = 3 if action=='die' else 6
    rows = (len(slots)+columns-1)//columns
    contact = Image.new('RGBA',(width*columns,height*rows),'#263f35')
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
        x,y = i%columns*width,i//columns*height
        dx,dy = slot['frameOffset']
        contact.alpha_composite(image,(x+dx,y+dy))
        labels.text((x+2,y+4),f'{action} {i:02}',fill='#ffefd5')
    require(cursor==len(packed)==len(donor),f'{action}: native container length changed')
    content = IO['write'](folder/target,packed,check)
    grid = IO['png_write'](folder/f'{action}-contact.png',contact,check)
    return {**content,'frames':records},{'donorSha256':sha256,'grid':grid,'frames':poses}


def reviewed_sheet(npc, name, columns, row_cuts, reference, check):
    stem = f'{npc}-{name}'
    source = HERE/(stem+'.png')
    identity = HERE.parents[2]/f'assets/maps/exploration/creatures/{npc}-master-v1.png'
    cells = []
    with Image.open(source) as image:
        width,height = image.size
        require(image.mode=='RGBA' and image.getchannel('A').getextrema()[0]==0 and row_cuts[-1]==height,
                f'{stem}: no transparent margin or reviewed rows have changed')
        for row,(top,bottom) in enumerate(zip(row_cuts,row_cuts[1:])):
            for column in range(columns):
                left = width*column//columns
                tile = image.crop((left,top,width*(column+1)//columns,bottom))
                alpha = tile.getchannel('A')
                box = alpha.point(lambda a:255 if a>=72 else 0).getbbox()
                require(box and min(*box[:2],tile.width-box[2],tile.height-box[3])>=1,
                        f'{stem}: figure overlaps reviewed boundary in cell {row},{column}')
                cel = tile.crop(box)
                cel.putalpha(alpha.crop(box).point(lambda a:a if a>=18 else 0))
                cells.append((cel,[left+box[0],top+box[1],left+box[2],top+box[3]]))
    IO['json_write'](source.with_suffix('.png.generation.json'),{
        **IO['record'](source),'provider':'built-in image_gen','reportedModel':None,'reportedQuality':None,
        'toolOutput':(HERE/(stem+'-tool-output.txt')).read_text(encoding='ascii').strip(),
        'transparentBackgroundRequested':True,'size':[width,height],'reviewedRowSeparators':list(row_cuts),
        'prompt':IO['record'](HERE/(stem+'-prompt.txt')),'references':[IO['record'](identity),IO['record'](reference)],
    },check)
    return cells


def load_sheets(npc, references, check):
    grids = {'walk':(6,3),'idle':(3,2),'ends':(3,3)}
    sheets = {}
    for name,grid in grids.items():
        if (npc,name) in ROW_CUTS:
            sheets[name] = reviewed_sheet(npc,name,grid[0],ROW_CUTS[(npc,name)],references[name],check)
        else:
            sheets[name] = ADAPTER['sheet'](npc,name,check,folder=HERE,grid=grid,reference=references[name])
    if npc==30051:
        sheets['front-repair'] = ADAPTER['sheet'](npc,'front-repair',check,folder=HERE,grid=(3,1),reference=HERE/'30051-walk.png')
    elif npc==30057:
        sheets['east-repair'] = ADAPTER['sheet'](npc,'east-repair',check,folder=HERE,grid=(3,1),reference=HERE/'30057-walk.png')
    return sheets


def build(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    placements = [row for row in audit['placements'] if row[2] in (79,114) or row[1] in (30051,30057,30066)]
    expected = [[1609,30051,79,1,1],[1611,30057,79,1,0],[1618,30066,114,1,0],[1619,30066,114,3,0]]
    require(placements==expected,'Fixed Role79/114 placements or boss tagging changed')
    package,_,entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    plans, attachments = [], []
    for npc,role,private,cloth,references in DESIGNS:
        sheets = load_sheets(npc,references,check)
        banks, poses = {}, {}
        for action in ('stand','walk','die'):
            key = f'object/cloth/cloth17901_{action}.img'
            donor,_ = READER.unpack_resource(package,stock[key])
            banks[action],poses[action] = compile_bank(HERE/str(private),f'cloth{cloth}_{action}.img',action,donor,sheets,check)
        maps = {str(mid):count for mid,entity,_,count,_ in placements if npc==entity}
        plans.append({'npcId':npc,'sourceImageId':role,'privateImageId':private,'privateCloth':cloth,'maps':maps,'frames':banks})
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
