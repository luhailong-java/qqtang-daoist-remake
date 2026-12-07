"""Bind the original clock child to its exclusive native stand and walk graphics."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACKAGE = runpy.run_path(str(ROOT/'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
ART = runpy.run_path(str(ROOT/'assets/native-client-world/spring-native-crane-orchid-wings-v1/prepare.py'))
IO, CODEC = ART['MOTION'], ART['CODEC']
STOCK, PREFIX = PACKAGE['ORIGINAL'], ART['ARCHIVE_PREFIX']
ROLE = 'object/player/player103.ini'
TARGETS = [f'object/cloth/cloth18504_{action}.img' for action in ('stand','walk')]
ALIAS = [*range(12),*range(6,12),*range(6,12)]
MASTER = HERE/'master.png'


def receive_cels():
    receipt = IO['load'](MASTER.with_suffix('.png.generation.json'))
    for entry in [receipt,receipt['prompt'],*receipt['references']]:
        IO['checked'](entry)
    with Image.open(MASTER) as image:
        if image.mode!='RGBA' or image.width/image.height<1.35:
            raise ValueError('The six original 3×2 cells require a transparent landscape atlas')
        for row in range(2):
            for column in range(3):
                bounds = (image.width*column//3,image.height*row//2,
                          image.width*(column+1)//3,image.height*(row+1)//2)
                cell = image.crop(bounds)
                visible = cell.getchannel('A').point(lambda value:255 if value>=40 else 0).getbbox()
                if not visible or min(*visible[:2],cell.width-visible[2],cell.height-visible[3])<3:
                    raise ValueError(f'Original clock cel overlaps the atlas boundary: {row}/{column}')
                pose = cell.crop(visible)
                pose.putalpha(pose.getchannel('A').point(lambda alpha:alpha if alpha>=12 else 0))
                yield pose,[visible[0]+bounds[0],visible[1]+bounds[1],visible[2]+bounds[0],visible[3]+bounds[1]]


def pin_routes(client):
    with ZipFile(PACKAGE['ARCHIVE']) as archive:
        members = {name.removeprefix(PREFIX).casefold():name for name in archive.namelist() if name.startswith(PREFIX)}
        role = archive.read(members[ROLE])
        reserved = [name for name in members if name.startswith('object/player/player') and name.endswith('.ini')
                    and b'cloth=18504' in archive.read(members[name])]
        map_record = archive.read(members['config/battlefield_map1614.dat'])
        if (reserved!=[ROLE] or role.count(b'cloth=18504')!=8
                or ROLE.removesuffix('.ini')+'.cfg' in members):
            raise ValueError('Clock child no longer owns the original clothing ID exclusively')
    if client:
        if ((client/ROLE).read_bytes()!=role or (client/(ROLE.removesuffix('.ini')+'.cfg')).exists()
                or any((client/path).exists() for path in TARGETS)):
            raise ValueError('Active clock role or overlay shadowing differs from the fixed source')
    return {'mapId':1614,'npcId':30041,'imageId':103,'clothId':18504,'sourceMapSha256':IO['hash_bytes'](map_record),
            'confirmedMapPlacements':10,'roleFile':ROLE,'roleFileSha256':IO['hash_bytes'](role),'fixedTimingMs':None}


def native_pair(base_data):
    stock,_,stock_rows = PACKAGE['package'](STOCK)
    package,index,rows = PACKAGE['package'](base_data)
    matcher = lambda entries: {row['path'].replace(chr(92),'/').casefold():row for row in entries}
    originals,installed = matcher(stock_rows),matcher(rows)
    records = []
    for path in TARGETS:
        row = originals[path]
        raw,compressed = IO['READER'].unpack_resource(stock,row)
        if installed[path]!=row or IO['READER'].unpack_resource(package,row)!=(raw,compressed):
            raise ValueError('Packed source clock pose no longer matches the original envelope: '+path)
        metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
        records.append((path, metadata, raw, row, compressed))
    if records[0][2]!=records[1][2]:
        raise ValueError('The pinned stand and walk payloads differ')
    return records,package,index


def pack_cels(records, check):
    _,metadata,raw,_,_ = records[0]
    frames = metadata['frames']
    if (len(frames)!=24 or metadata['directions']!=4 or metadata['declaredCanvas']!=[100,100]
            or metadata['trailingByteLength'] or not metadata['strictDeclaredStructureAccepted']):
        raise ValueError('Unexpected original clock child animation format')
    old = [CODEC['decode_native_frame'](raw,frame) for frame in frames]
    for i in range(6):
        if old[i].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=old[i+6].tobytes():
            raise ValueError('The original clock child direction reflection has changed')
    old_hashes = {}
    for image, frame in zip(old,frames,strict=True):
        i = frame['index']
        if (frame['empty'] or frame['pixelMode']!=3
                or old_hashes.setdefault(IO['hash_bytes'](image.tobytes()),i)!=ALIAS[i]):
            raise ValueError('The clock child native nonempty or alias contract has changed')
    artwork, fitting = {}, []
    for index,(cel,bounds) in enumerate(receive_cels()):
        spec = {'index':index,'size':old[index].size,'alpha':IO['coverage'](old[index].getchannel('A'))}
        art,details = ART['fit'](cel,spec,1)
        artwork[index] = art
        artwork[index+6] = art.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        fitting.append({'phase':index,'sourceCropLTRB':bounds,**details})
    binary,_,decoded = CODEC['replace_frames'](raw,{i:artwork[base] for i,base in enumerate(ALIAS)})
    board = Image.new('RGBA',(624,416),'#274239')
    labels = ImageDraw.Draw(board)
    result,native,decoded_hashes = [],[],{}
    cursor = 0
    for frame,image in decoded:
        i = frame['index']
        start = frame['pixelDataOffset']
        before,after = (IO['coverage'](item.getchannel('A')) for item in (old[i],image))
        if (binary[cursor:start]!=raw[cursor:start] or list(image.size)!=list(old[i].size)
                or decoded_hashes.setdefault(IO['hash_bytes'](image.tobytes()),i)!=ALIAS[i]):
            raise ValueError(f'New clock child frame offset, size or native alias changed at {i}')
        cursor = start+frame['pixelByteLength']
        for baseline, drawn in zip(before,after,strict=True):
            if (max(abs(x-y) for x,y in zip(baseline['box'],drawn['box'],strict=True))>1
                    or abs(drawn['pixels']/baseline['pixels']-1)>.12):
                raise ValueError(f'New clock child exceeded native matte tolerance at {i}')
        picture = IO['persist_png'](HERE/'frames'/f'{i:02}.png',image,check)
        result.append({'index':i,**picture})
        native.append({'index':i,'offset':frame['frameOffset'],'size':image.size,'alpha':after,
                       'nativeAlias':ALIAS[i]})
        dx,dy=frame['frameOffset']
        x,y=i%6*104,i//6*104
        board.alpha_composite(image,(x+dx,y+dy))
        labels.text((x+4,y+4),str(i),fill='#f9e6c0')
    if cursor!=len(raw) or len(binary)!=len(raw):
        raise ValueError('Unexpected trailing data in the authored clock child bytes')
    return IO['persist'](HERE/'clock.img',binary,check),result,{
        'preview':IO['persist_png'](HERE/'native-contact.png',board,check),'artFit':fitting,'frameGeometry':native}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('bell-child-fixture-v1','bell-child-live-v1'),default='bell-child-fixture-v1')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    binding = pin_routes(args.verify_client)
    records,package,index = native_pair(args.base_data)
    art,frames,report = pack_cels(records,args.check)
    IO['persist_json'](HERE/'art-evidence.json',{'schemaVersion':1,'binding':binding,
        'master':IO['evidence'](MASTER),**report},args.check)
    items,source = [],[]
    for name,meta,raw,row,compressed in records:
        entry = {'nativePath':name,'sourcePacked':True,'sourceLoose':False,'sourceSha256':IO['hash_bytes'](raw)}
        items.append({**entry,**art,'frames':frames})
        source.append({**entry,'sourcePackageEntry':row,'sourceCompressedSha256':compressed,'metadata':meta})
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['load'](ART['CATALOG'])['sourceArchiveSha256'],
        'sourcePackage':{'sha256':IO['hash_bytes'](package)},'sourceIndex':{'sha256':IO['hash_bytes'](index)},'items':source}
    node = IO['persist_json'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['persist_json'](manifest,{'schemaVersion':1,'purpose':'Original native clock child appearance and motion',
        'sourceContract':node,'items':items},args.check)
    if args.fixture:
        PACKAGE['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Clock child: two native paths, 48 nonempty positions and the original 12 image classes verified.')


if __name__ == '__main__':
    main()
