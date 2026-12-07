"""Fit the original Jade Seal Spirit into the exclusive Role30 native actions."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SILK = runpy.run_path(str(HERE.parent/'spring-native-silk-doll-role28-v1/prepare.py'))
AUDIT, FIT, IO, NATIVE, READER, STOCK = (SILK[key] for key in ('AUDIT','FIT','IO','NATIVE','READER','ORIGINAL'))
ROLE, NPC, MAP = 30, 30035, 1601
ROLE_PATH = 'object/player/player30.ini'
MAP_PATH = 'config/battlefield_map1601.dat'
SHAPES = {'stand':(4,4),'walk':(4,24),'die':(1,9),'birth':(1,12)}
RETREAT_CANVAS = [85,142]
SOURCE_PATHS = {action:f'object/cloth/cloth13001_{action}.img' for action in SHAPES}
WALK_ROWS = (1,1,0,2,2,0)
WALK_TURNS = (0,-3,2,0,3,-2)
PHASE_CELS = {'birth':(0,0,1,1,1,2,2,3,3,3,3,3),'die':(4,4,5,5,6,6,6,7,7)}
BIRTH_TURNS = (-5,4,-4,-1,3,-2,3,-4,-2,1,3,0)
SOURCE = 'QQTang-Local/runtime/client-patched/'


def require(condition,message):
    if not condition:
        raise ValueError(message)


def routes(client):
    audit_path = HERE.parent/'spring-native-adventure-npc-placement-audit-v1/evidence.json'
    audit = AUDIT['capture']()
    require(audit_path.read_bytes()==AUDIT['serialize'](audit).encode(),'Fixed map audit differs')
    placed = [entry for entry in audit['placements'] if entry[1]==NPC or entry[2]==ROLE]
    require(placed==[[MAP,NPC,ROLE,1,0]],'Role30 is no longer private to NPC30035')
    binding = {entry['nativePath']:entry for entry in audit['resources'] if ROLE in entry['roles']}
    require(set(binding)==set(SOURCE_PATHS.values()) and all(
        k['roles']==[ROLE] and not k['otherIniRoles'] and k['archiveLocation']=='object.pkg'
        for k in binding.values()),'Another role shares a target bank or path')
    with ZipFile(FIT['ARCHIVE']) as archive:
        members = {name.removeprefix(SOURCE).casefold():name for name in archive.namelist() if name.startswith(SOURCE)}
        originals = {path:archive.read(members[path]) for path in (ROLE_PATH,MAP_PATH)}
    if client:
        require(all((client/path).read_bytes()==raw for path,raw in originals.items())
                and not (client/ROLE_PATH.replace('.ini','.cfg')).exists()
                and all(not (client/path).exists() for path in SOURCE_PATHS.values()),
                'Current map or role changed or has loose shadows')
    return binding, {'mapId':MAP,'npcId':NPC,'imageId':ROLE,'placed':1,'evidence':IO['record'](audit_path),
                     'componentSha256':{path:IO['digest'](data) for path,data in originals.items()},
                     'birthExplicitlySelected':False,'nativeTimingMs':None}


def atlas(name, rows, columns=4):
    file = HERE/f'{name}-master.png'
    notes = IO['record'](file.with_suffix('.png.generation.json'))
    generation = FIT['read'](file.with_suffix('.png.generation.json'))
    for entry in [generation,generation['prompt'],*generation['references']]:
        require(IO['digest']((HERE.parents[2]/entry['file']).read_bytes())==entry['sha256'],
                f'Art generation input changed: {entry["file"]}')
    cells = []
    with Image.open(file) as image:
        require(image.mode=='RGBA','Native art source is not transparent')
        for row in range(rows):
            for column in range(columns):
                x,y=image.width*column//columns,image.height*row//rows
                end_x,end_y=image.width*(column+1)//columns,image.height*(row+1)//rows
                cell = image.crop((x,y,end_x,end_y))
                visible = cell.getchannel('A').point(lambda a:255 if a>=54 else 0).getbbox()
                require(visible and min(*visible[:2],cell.width-visible[2],cell.height-visible[3])>=3,
                        f'Jade paint cel overlaps or is empty: {row}/{column} ({name})')
                tile=cell.crop(visible)
                tile.putalpha(tile.getchannel('A').point(lambda a:a if a>=18 else 0))
                cells.append((tile,[x+visible[0],y+visible[1],x+visible[2],y+visible[3]]))
    return cells,{'generationReceipt':notes,'source':IO['record'](file)}


def pose(collection, action, index):
    rotation = 0
    if action=='stand':
        name, key = 'movement', index
    elif action=='walk':
        direction, phase = divmod(index,6)
        name, key = 'movement',4*WALK_ROWS[phase]+direction
        if phase in (3,4) and direction in (0,2):
            name, key = 'opposite',direction//2
        rotation=WALK_TURNS[phase]*(1 if direction!=2 else -1)
    else:
        name,key = 'effects',PHASE_CELS[action][index]
        if action=='birth':
            rotation=BIRTH_TURNS[index]
        elif index in (1,3,5,8):
            rotation=(3 if index!=5 else -4)
    picture,crop=collection[name][key]
    if rotation:
        tilted=picture.rotate(rotation,expand=True,resample=Image.Resampling.BICUBIC)
        picture=tilted.crop(IO['alpha'](tilted,36)['bounds'])
    return picture,{'atlas':name,'cell':key,'cropLTRB':crop,'rotationDegrees':rotation}


def render(base_data, client, check):
    metadata_by_path, route = routes(client)
    baseline,_,original_rows = FIT['package'](STOCK)
    current,index,current_rows = FIT['package'](base_data)
    fixed,active = (SILK['entries_by_path'](rows) for rows in (original_rows,current_rows))
    movement, movement_pin = atlas('movement',3)
    effects, effects_pin = atlas('effects',2)
    opposite, opposite_pin = atlas('opposite',1,2)
    collection = {'movement':movement,'effects':effects,'opposite':opposite}
    items, sources, registration = [],[],[]
    board = Image.new('RGBA',(600,1100),'#274239')
    board.paste('#e7d8b7',(0,500,600,1100))
    labels = ImageDraw.Draw(board)
    screen_y=0
    for action,path in SOURCE_PATHS.items():
        row=fixed[path]
        raw,packed=READER.unpack_resource(baseline,row)
        require(active[path]==row and READER.unpack_resource(current,row)==(raw,packed),
                f'Current source already changes the Role30 stock resource: {path}')
        shape,_=NATIVE['inspect_native'](raw,metadata_only=True)
        require((shape['directions'],len(shape['frames']))==SHAPES[action]
                and shape['declaredCanvas']==(RETREAT_CANVAS if action=='die' else [100,100]) and not shape['trailingByteLength']
                and not any(frame['empty'] or frame['pixelMode']!=3 for frame in shape['frames'])
                and metadata_by_path[path]['sha256']==IO['digest'](raw),'Fixed action metadata differs')
        row_height = 158 if action=='die' else 100
        stock = [NATIVE['decode_native_frame'](raw,frame) for frame in shape['frames']]
        seen, drawn, notes = {},{},[]
        for i,image in enumerate(stock):
            key = (image.size,IO['digest'](image.tobytes()))
            canonical=seen.setdefault(key,i)
            if canonical==i:
                picture,trace=pose(collection,action,i)
                fitted=SILK['place_art'](picture,image)
                drawn[i]=SILK['alpha_budget'](fitted,image)
            else:
                drawn[i]=drawn[canonical]
                trace={'repeatedIndex':canonical}
            notes.append({'index':i,'nativeAlias':canonical,**trace})
        output,_,decoded=NATIVE['replace_frames'](raw,drawn)
        aliases,actual,cursor={},[],0
        for frame,surface in decoded:
            i=frame['index']
            start=frame['pixelDataOffset']
            expected=notes[i]['nativeAlias']
            require(aliases.setdefault((surface.size,IO['digest'](surface.tobytes())),i)==expected,
                    f'Original cell repeat or uniqueness differs at {path}/{i}')
            require(output[cursor:start]==raw[cursor:start] and
                    stock[i].getchannel('A').histogram()==surface.getchannel('A').histogram(),
                    f'Native frame envelope or alpha levels differ at {path}/{i}')
            for floor in (8,32):
                require(IO['alpha'](stock[i],floor)==IO['alpha'](surface,floor),
                        f'Native frame bounds differ at {path}/{i}')
            cursor=start+frame['pixelByteLength']
            png=IO['png_write'](HERE/action/f'{i:02}.png',surface,check)
            actual.append({'index':i,**png})
            notes[i].update(image=png,size=surface.size,offset=frame['frameOffset'])
            dx,dy=frame['frameOffset']
            x,y=i%6*100,screen_y+(i//6)*row_height
            board.alpha_composite(surface,(x+dx,y+dy))
            labels.text((x+4,y+4),f'{action} {i}',fill='#f5dfbb' if y<500 else '#2b453c')
        require(cursor==len(raw)==len(output),'Packed output length differs')
        screen_y+=((len(actual)+5)//6)*row_height
        base={'nativePath':path,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
        items.append({**base,**IO['write'](HERE/action/Path(path).name,output,check),'frames':actual})
        sources.append({**base,'metadata':shape,'sourcePackageEntry':row,'sourceCompressedSha256':packed})
        registration.append({'nativePath':path,'frames':notes})
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'binding':route,
        'atlases':{'movement':movement_pin,'effects':effects_pin,'opposite':opposite_pin},'actions':registration,
        'nativePreview':IO['png_write'](HERE/'native-contact.png',board.crop((0,0,600,screen_y)),check)},check)
    return items,sources,current,index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('jade-seal-role30-fixture-v1','jade-seal-role30-live-v1'),default='jade-seal-role30-fixture-v1')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    options=parser.parse_args()
    items,sources,package,index=render(options.base_data,options.verify_client,options.check)
    folder=HERE/options.overlay
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
        'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    node=IO['json_write'](folder/'source-contract.json',contract,options.check)
    manifest=folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original Jade Seal Spirit native states',
        'sourceContract':node,'items':items},options.check)
    if options.fixture:
        FIT['UTIL']['fixture'](options.base_data,manifest,contract,options.check)
    print('Jade Seal Spirit: four fixed native actions and 49 original frame positions verified.')


if __name__=='__main__':
    main()
