"""Installable original Lu Zhishen defeat frames for the two verified ordinary action paths."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter


HERE=Path(__file__).resolve().parent
LOCOMOTION=runpy.run_path(str(HERE.parent/'classics-lu-zhishen-native-locomotion-v1/prepare.py'))
ROOT, SOURCE, READER, CODEC, M, WING=(LOCOMOTION[name] for name in ('ROOT','SOURCE','READER','CODEC','M','WING'))
GEOMETRY=HERE/'source-geometry.json'
ART=HERE/'defeat-master.png'
PROMPT=HERE/'defeat-prompt.txt'
PROVENANCE=HERE/'defeat-master.png.generation.json'
ROUTING=HERE.parent/'classics-native-cloth-action-routing-v1/routing-evidence.json'
PATHS=['object/cloth/cloth11101_die.img','object/cloth/cloth11101_lose.img']
REFERENCES=(LOCOMOTION['REFERENCE'],LOCOMOTION['MASTER'])


def capture():
    tables=M['load'](ROUTING)
    role,=[row for row in tables['items'] if row['roleId']==11]
    routed=role['enabledSlots']
    if not set(PATHS)<={slot['nativePath'] for slot in routed}:
        raise ValueError('Both authored resources must be native enabled Role11 action routes')
    package=(SOURCE/'object.pkg').read_bytes()
    entries={LOCOMOTION['path_key'](r['path']):r for r in READER.parse_index((SOURCE/'object.idx').read_bytes(),len(package))['entries']}
    first,second=(READER.unpack_resource(package,entries[path])[0] for path in PATHS)
    if first!=second:
        raise ValueError('Original die and lose are no longer exact packed aliases')
    meta,_=CODEC['inspect_native'](first,metadata_only=True)
    if (meta['frameCount'],meta['directions'],meta['trailingByteLength'],meta['strictDeclaredStructureAccepted'])!=(4,1,0,True):
        raise ValueError('Expected a strict four-position single-direction defeat action')
    positions,headers,distinct=[],[],set()
    cursor=0
    for frame in meta['frames']:
        start=frame['pixelDataOffset']
        headers.append({'offset':cursor,'hex':first[cursor:start].hex()})
        cursor=start+frame['pixelByteLength']
        picture=CODEC['decode_native_frame'](first,frame)
        distinct.add(M['hash_bytes'](picture.tobytes()))
        positions.append({'index':frame['index'],'size':list(picture.size),'offset':frame['frameOffset'],
                          'alpha':M['coverage'](picture.getchannel('A'))})
    if len(distinct)!=4 or cursor!=len(first) or any(row['pixelMode']!=3 for row in meta['frames']):
        raise ValueError('The original defeat frame or distinctness contract changed')
    return {'schemaVersion':1,'roleId':11,'routing':M['evidence'](ROUTING),'sourceLength':len(first),
            'sourceSha256':M['hash_bytes'](first),'headers':headers,'positions':positions,'generation':M['evidence'](PROVENANCE)}


def sprite(atlas,index):
    column,row=index%2,index//2
    cell=atlas.crop((atlas.width*column//2,atlas.height*row//2,
                    atlas.width*(column+1)//2,atlas.height*(row+1)//2))
    firm=cell.getchannel('A').point(lambda value:255 if value>=96 else 0).filter(ImageFilter.MinFilter(5))
    bbox=firm.getbbox()
    if not bbox:
        raise ValueError('Original defeat art has an empty panel')
    x1,y1,x2,y2=bbox
    return cell.crop((max(0,x1-3),max(0,y1-3),min(cell.width,x2+3),min(cell.height,y2+3)))


def export(data,check):
    M['checked'](data['routing'])
    with Image.open(WING['generated_master'](data['generation'])) as atlas:
        images={}
        for row in data['positions']:
            i=row['index']
            images[i],_=WING['fit'](sprite(atlas,i),row,1)
    raw=bytearray(data['sourceLength'])
    for header in data['headers']:
        start=header['offset']
        contents=bytes.fromhex(header['hex'])
        raw[start:start+len(contents)]=contents
    dimg,_,decoded=CODEC['replace_frames'](bytes(raw),images)
    output=M['persist'](HERE/'cloth11101_defeat.img',dimg,check)
    contact=Image.new('RGB',(416,104),'#294141')
    draw=ImageDraw.Draw(contact)
    frames=[]
    unique=set()
    for frame,picture in decoded:
        i=frame['index']
        row=data['positions'][i]
        if frame['frameOffset']!=row['offset']:
            raise ValueError('Native defeat anchor changed')
        alpha=M['coverage'](picture.getchannel('A'))
        for old,new in zip(row['alpha'],alpha,strict=True):
            if max(abs(a-b) for a,b in zip(old['box'],new['box'],strict=True))>1 or abs(new['pixels']/old['pixels']-1)>.12:
                raise ValueError(f'Original defeat mask exceeds native tolerance after encoding at {i}')
        unique.add(M['hash_bytes'](picture.tobytes()))
        frames.append({'index':i,**M['persist_png'](HERE/f'frame-{i:02d}.png',picture,check)})
        x,y=row['offset']
        contact.paste(picture,(i*104+x,y),picture)
        draw.text((i*104+4,4),str(i),fill='#ffe8bd')
    for header in data['headers']:
        head=bytes.fromhex(header['hex'])
        start=header['offset']
        if dimg[start:start+len(head)]!=head:
            raise ValueError('Native defeat frame headers changed')
    if len(unique)!=4:
        raise ValueError('Two distinct native defeat frames were merged')
    preview=M['persist_png'](HERE/'native-contact.png',contact,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),'preview':preview,
                           'items':[{'nativePath':path,'sourceSha256':data['sourceSha256'],**output,'frames':frames}
                                    for path in PATHS]},check)
    print('Verified two original Lu Zhishen defeat paths and eight native frame positions.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    M['persist_json'](PROVENANCE,{'schemaVersion':1,'tool':'Built-in image generation','actualModel':None,'actualQuality':None,
        'transparentBackgroundRequested':True,'request':M['evidence'](PROMPT),
        'references':[M['evidence'](path) for path in REFERENCES],'output':M['evidence'](ART)},args.check)
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data=M['load'](GEOMETRY)
    if args.verify_source and data!=capture():
        raise ValueError('Defeat source changed from the exact Role11 action contract')
    export(data,args.check)
