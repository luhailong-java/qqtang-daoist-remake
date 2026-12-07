"""Compile the original Lu Zhishen trigger with its native blend between bracing and kneeling."""

import argparse
from pathlib import Path
import runpy
from statistics import mean

from PIL import Image, ImageDraw


HERE=Path(__file__).resolve().parent
DEFEAT=runpy.run_path(str(HERE.parent/'classics-lu-zhishen-native-defeat-v1/prepare.py'))
M, CODEC, READER, SOURCE, WING, ROUTING = (DEFEAT[key] for key in ('M','CODEC','READER','SOURCE','WING','ROUTING'))
GEOMETRY=HERE/'source-geometry.json'
PATH='object/cloth/cloth11101_trigger.img'
PANELS={(40,53):0,(40,48):1,(41,36):2,(41,30):3}
SHADING={0:1.0,1:1.02,2:1.08,3:1.10,4:.98,5:1.12,8:1.07,12:1.14,13:1.16,14:.94,15:.91}


def capture():
    role,=[row for row in M['load'](ROUTING)['items'] if row['roleId']==11]
    bank,=[row for row in role['enabledSlots'] if row['nativePath']==PATH]
    pkg=(SOURCE/'object.pkg').read_bytes()
    idx=READER.parse_index((SOURCE/'object.idx').read_bytes(),len(pkg))['entries']
    source,=[entry for entry in idx if entry['path'].replace('\\','/').lower()==PATH]
    raw,_=READER.unpack_resource(pkg,source)
    if M['hash_bytes'](raw)!=bank['stockSha256']:
        raise ValueError('The triggered action is not the audited native Role11 path')
    meta,_=CODEC['inspect_native'](raw,metadata_only=True)
    if (meta['frameCount'],meta['directions'],meta['trailingByteLength'],meta['strictDeclaredStructureAccepted'])!=(16,1,0,True):
        raise ValueError('Expected the original 16 native action slots')
    positions,headers,aliases,original_mattes=[],[],{},{}
    cursor=0
    for row in meta['frames']:
        start=row['pixelDataOffset']
        headers.append({'offset':cursor,'hex':raw[cursor:start].hex()})
        cursor=start+row['pixelByteLength']
        im=CODEC['decode_native_frame'](raw,row)
        alpha=im.getchannel('A')
        if row['empty'] or row['pixelMode']!=3 or im.size not in PANELS:
            raise ValueError('Native trigger framing changed')
        canonical=aliases.setdefault(M['hash_bytes'](im.tobytes()),row['index'])
        matte_hash=M['hash_bytes'](alpha.tobytes())
        if original_mattes.setdefault(im.size,matte_hash)!=matte_hash:
            raise ValueError('Two original source positions of the same shape use different alpha mattes')
        rgb=[value[:3] for value in im.get_flattened_data() if value[3]>=32]
        positions.append({'index':row['index'],'canonical':canonical,'offset':row['frameOffset'],'size':list(im.size),
                          'alpha':M['coverage'](alpha),'sourceMeanRgb':[round(mean(c),2) for c in zip(*rgb)]})
    if set(aliases.values())!=set(SHADING) or cursor!=len(raw):
        raise ValueError('Original trigger raster phases differ')
    return {'schemaVersion':1,'roleId':11,'nativePath':PATH,'sourceSha256':bank['stockSha256'],
            'sourceLength':len(raw),'headers':headers,'positions':positions,
            'routing':M['evidence'](ROUTING),'artworkProvenance':M['evidence'](DEFEAT['PROVENANCE'])}


def export(data,check):
    M['checked'](data['routing'])
    with Image.open(WING['generated_master'](data['artworkProvenance'])) as source:
        panels={index:DEFEAT['sprite'](source,index) for index in range(4)}
    base,distinct={},{}
    for row in data['positions']:
        size=tuple(row['size'])
        if size not in base:
            base[size],_=WING['fit'](panels[PANELS[size]],row,1)
        key=row['canonical']
        if key not in distinct:
            current=base[size].convert('RGB').point(lambda value:min(255,round(value*SHADING[key]))).convert('RGBA')
            current.putalpha(base[size].getchannel('A'))
            distinct[key]=current
    generated=bytearray(data['sourceLength'])
    for item in data['headers']:
        start=item['offset']
        head=bytes.fromhex(item['hex'])
        generated[start:start+len(head)]=head
    raw,_,frames=CODEC['replace_frames'](bytes(generated),{row['index']:distinct[row['canonical']] for row in data['positions']})
    payload=M['persist'](HERE/'cloth11101_trigger.img',raw,check)
    contact=Image.new('RGB',(8*104,2*104),'#274041')
    labels=ImageDraw.Draw(contact)
    proof=[]
    observed={}
    for row,image in frames:
        i=row['index']
        source=data['positions'][i]
        digest=M['hash_bytes'](image.tobytes())
        if observed.setdefault(digest,source['canonical'])!=source['canonical'] or row['frameOffset']!=source['offset']:
            raise ValueError('Native raster aliases or signed offsets changed')
        for old,new in zip(source['alpha'],M['coverage'](image.getchannel('A')),strict=True):
            if max(abs(a-b) for a,b in zip(old['box'],new['box'],strict=True))>1 or abs(new['pixels']/old['pixels']-1)>.12:
                raise ValueError(f'Action alpha coverage failed at frame {i}')
        proof.append({'index':i,**M['persist_png'](HERE/f'frame-{i:02}.png',image,check)})
        x,y=i%8*104,i//8*104
        ox,oy=source['offset']
        contact.paste(image,(x+ox,y+oy),image)
        labels.text((x+4,y+4),str(i),fill='#efe3bd')
    for item in data['headers']:
        start=item['offset']
        head=bytes.fromhex(item['hex'])
        if raw[start:start+len(head)]!=head:
            raise ValueError('Native action header changed')
    if len(observed)!=len(SHADING):
        raise ValueError('Raster reuse and distinct frame coverage changed')
    preview=M['persist_png'](HERE/'native-contact.png',contact,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),'preview':preview,
                           'items':[{'nativePath':PATH,'sourceSha256':data['sourceSha256'],**payload,'frames':proof}]},check)
    print('Verified 16 Lu Zhishen trigger positions, including all 11 original raster group identities.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    args=parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data=M['load'](GEOMETRY)
    if args.verify_source and data!=capture():
        raise ValueError('Fixed native trigger resource changed')
    export(data,args.check)
