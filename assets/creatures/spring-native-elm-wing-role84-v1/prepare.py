"""Prepare the Elm Wing Spirit's native hover, travel and retreat banks."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SILK = runpy.run_path(str(HERE.parent/'spring-native-silk-doll-role28-v1/prepare.py'))
AUDIT,FIT,IO,NATIVE,READER,STOCK = (SILK[key] for key in ('AUDIT','FIT','IO','NATIVE','READER','ORIGINAL'))
require = SILK['require']
ROLE_PATH = 'object/player/player84.ini'
MAP_PATH = 'config/battlefield_map1606.dat'
PREFIX = 'QQTang-Local/runtime/client-patched/'
BANKS = {'stand':(1,6),'walk':(4,24),'die':(1,6)}
WING_ROWS = (0,1,2,1,0,2)
WING_TURNS = (0,-2,-3,2,0,3)


def verify_route(client):
    evidence = HERE.parent/'spring-native-adventure-npc-placement-audit-v1/evidence.json'
    actual = AUDIT['capture']()
    require(evidence.read_bytes()==AUDIT['serialize'](actual).encode(),'Fixed adventure catalog differs')
    positions=[row for row in actual['placements'] if row[1]==30013 or row[2]==84]
    require(positions==[[1606,30013,84,5,0]],'Elm Wing Spirit does not have its exclusive five placements')
    resources={record['nativePath']:record for record in actual['resources'] if 84 in record['roles']}
    require(set(resources)=={f'object/cloth/cloth18401_{action}.img' for action in BANKS} and all(
        record['roles']==[84] and not record['otherIniRoles'] and record['archiveLocation']=='object.pkg'
        for record in resources.values()),'Another native entity shares an Elm Wing bank')
    with ZipFile(FIT['ARCHIVE']) as archive:
        members={name.removeprefix(PREFIX).casefold():name for name in archive.namelist() if name.startswith(PREFIX)}
        stock={path:archive.read(members[path]) for path in (ROLE_PATH,MAP_PATH)}
    if client:
        require(all((client/path).read_bytes()==data for path,data in stock.items())
            and not (client/ROLE_PATH.replace('.ini','.cfg')).exists()
            and all(not (client/path).exists() for path in resources),'Role84 or its original map binding differs')
    return resources,{'npcId':30013,'imageId':84,'mapId':1606,'locations':5,'audit':IO['record'](evidence),
        'sourceRoleSha256':IO['digest'](stock[ROLE_PATH]),'sourceMapSha256':IO['digest'](stock[MAP_PATH]),'runtimeTimingMs':None}


def open_cells(name,columns,rows):
    path=HERE/f'{name}-master.png'
    receipt=path.with_suffix('.png.generation.json')
    data=FIT['read'](receipt)
    for record in [data,data['prompt'],*data['references']]:
        require(IO['digest']((ROOT/record['file']).read_bytes())==record['sha256'],
            'Reviewed art input changed: '+record['file'])
    cells=[]
    with Image.open(path) as image:
        require(image.mode=='RGBA','Expected true transparent game art')
        if name=='movement':
            require(image.size==(1448,1086),'Unexpected dimensions for the approved wing atlas')
            cuts=(0,350,710,1086)
            cutoff=45
        else:
            cuts=tuple(image.height*i//rows for i in range(rows+1))
            cutoff=72
        for i in range(columns*rows):
            row,col=divmod(i,columns)
            left,top=col*image.width//columns,cuts[row]
            tile=image.crop((left,top,(col+1)*image.width//columns,cuts[row+1]))
            alpha=tile.getchannel('A')
            visible=alpha.point(lambda value:255 if value>=cutoff else 0).getbbox()
            require(visible is not None and min(*visible[:2],tile.width-visible[2],tile.height-visible[3])>=2,
                f'Original wing image cell clipped at {name} {i}')
            trimmed=tile.crop(visible)
            trimmed.putalpha(trimmed.getchannel('A').point(lambda value:value if value>=12 else 0))
            cells.append((trimmed,[left+visible[0],top+visible[1],left+visible[2],top+visible[3]]))
    return cells,{'png':IO['record'](path),'generation':IO['record'](receipt)}


def art_cel(motion,retreat,action,index):
    if action=='die':
        art,crop=retreat[index]
        return art,{'atlas':'retreat','cell':index,'cropLTRB':crop}
    facing,phase=divmod(index,6)
    if action=='stand':
        facing=3
    cell=WING_ROWS[phase]*4+facing
    art,crop=motion[cell]
    angle=WING_TURNS[phase]*(1 if facing!=2 else -1)
    if angle:
        tilted=art.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
        art=tilted.crop(IO['alpha'](tilted,32)['bounds'])
    return art,{'atlas':'movement','cell':cell,'cropLTRB':crop,'tiltDegrees':angle}


def render(args):
    registrations,route=verify_route(args.verify_client)
    package,index,rows=FIT['package'](args.base_data)
    baseline,_,old_rows=FIT['package'](STOCK)
    current,stock=(SILK['entries_by_path'](entries) for entries in (rows,old_rows))
    cells,move_receipt=open_cells('movement',4,3)
    endings,end_receipt=open_cells('retreat',3,2)
    items,sources,notes=[],[],[]
    review=Image.new('RGBA',(600,600),'#244338')
    review.paste('#e5d7b6',(0,500,600,600))
    labels=ImageDraw.Draw(review)
    top=0
    for action in BANKS:
        name=f'object/cloth/cloth18401_{action}.img'
        original=stock[name]
        payload,compressed=READER.unpack_resource(baseline,original)
        require(current[name]==original and READER.unpack_resource(package,original)==(payload,compressed)
                and IO['digest'](payload)==registrations[name]['sha256'],'Pinned Elm Wing bank differs: '+name)
        meta,_=NATIVE['inspect_native'](payload,metadata_only=True)
        require((meta['directions'],len(meta['frames']))==BANKS[action] and meta['declaredCanvas']==[100,100]
                and not meta['trailingByteLength'] and not any(frame['empty'] or frame['pixelMode']!=3 for frame in meta['frames']),
                'Elm Wing native layout differs: '+name)
        old=[NATIVE['decode_native_frame'](payload,frame) for frame in meta['frames']]
        originals,art,out_frames,cels={},{},[],[]
        for i,frame in enumerate(old):
            canonical=originals.setdefault((frame.size,IO['digest'](frame.tobytes())),i)
            if canonical==i:
                drawing,fit=art_cel(cells,endings,action,i)
                art[i]=SILK['alpha_budget'](SILK['place_art'](drawing,frame),frame)
            else:
                art[i]=art[canonical]
                fit={'repeatOf':canonical}
            cels.append({'index':i,'nativeAlias':canonical,**fit})
        replacement,_,readback=NATIVE['replace_frames'](payload,art)
        cursor,seen=0,{}
        for frame,image in readback:
            i=frame['index']
            start=frame['pixelDataOffset']
            require(seen.setdefault((image.size,IO['digest'](image.tobytes())),i)==cels[i]['nativeAlias']
                    and replacement[cursor:start]==payload[cursor:start]
                    and image.getchannel('A').histogram()==old[i].getchannel('A').histogram(),
                    f'Elm Wing alias, framing or alpha histogram changed: {action}/{i}')
            for threshold in (8,32):
                require(IO['alpha'](image,threshold)==IO['alpha'](old[i],threshold),
                    f'Elm Wing matte no longer fits original native frame: {action}/{i}')
            cursor=start+frame['pixelByteLength']
            file=IO['png_write'](HERE/action/f'{i:02}.png',image,args.check)
            out_frames.append({'index':i,**file})
            cels[i].update(image=file,offset=frame['frameOffset'],size=image.size)
            x,y=i%6*100,top+i//6*100
            dx,dy=frame['frameOffset']
            review.alpha_composite(image,(x+dx,y+dy))
            labels.text((x+3,y+4),f'{action} {i}',fill='#efdbb7' if y<500 else '#234639')
        require(cursor==len(payload)==len(replacement),'Elm Wing length changed')
        top+=((len(old)+5)//6)*100
        shared={'nativePath':name,'sourceSha256':IO['digest'](payload),'sourcePacked':True,'sourceLoose':False}
        items.append({**shared,**IO['write'](HERE/action/Path(name).name,replacement,args.check),'frames':out_frames})
        sources.append({**shared,'metadata':meta,'sourcePackageEntry':original,'sourceCompressedSha256':compressed})
        notes.append({'nativePath':name,'phases':cels})
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'binding':route,
        'masters':{'movement':move_receipt,'retreat':end_receipt},'frames':notes,
        'preview':IO['png_write'](HERE/'native-contact.png',review,args.check)},args.check)
    return items,sources,package,index


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('elm-wing-fixture-v1','elm-wing-live-v1'),default='elm-wing-fixture-v1')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    items,sources,package,index=render(args)
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    folder=HERE/args.overlay
    source=IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest=folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Elm Wing Spirit for 1606',
        'sourceContract':source,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Elm Wing Spirit: 3 original native banks and 36 verified frame positions.')


if __name__=='__main__':
    main()
