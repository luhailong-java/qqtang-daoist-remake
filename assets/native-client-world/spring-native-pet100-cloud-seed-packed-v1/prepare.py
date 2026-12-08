"""Author a distinct tiny cloud spirit for the packed Model 100 lane."""

import argparse
from pathlib import Path
import runpy
import struct
from tempfile import TemporaryDirectory
import zlib

from PIL import Image, ImageDraw


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
AUDIT=runpy.run_path(str(HERE.parent/'spring-native-catalog-pet100-lane-audit-v1/check_lanes.py'))
IO,CODEC,FIRST,READER,WORLD=(AUDIT[k] for k in ('IO','CODEC','FIRST','READER','WORLD'))
ACTIONS=AUDIT['ACTIONS']
PACKAGE,INDEX=(AUDIT[k] for k in ('PACKAGE','INDEX'))
RABBIT=HERE.parent/'spring-native-pet100-silk-rabbit-v1'/'overlay/manifest.json'
REFS={
    'cloudCurl':'assets/items/petcards/icons/28025-pink-cloud-swirl-pet-card.png',
    'creamAndJade':'assets/characters/motion-generated/transformations/avatar-45-cloud-lantern-spirit/qa/master-ivory.jpg',
}
# Inclusive x spans at physical pixel resolution. Offsets, alias groups and
# frame sizes come from the native bank. These silhouettes are drawn anew.
REST=((7,9),(6,10),(6,10),(5,9),(3,10),(2,11),(1,11),(0,12),
      (0,12),(1,12),(2,11),(3,10),(4,9))
BREATH=((6,8),(6,10),(5,10),(5,9),(3,10),(2,11),(1,11),(0,12),
        (0,12),(0,12),(2,11),(3,10),(4,9),(5,8))
SQUASH=((9,11),(8,12),(7,12),(4,11),(2,12),(1,13),(0,14),
        (0,14),(0,14),(1,13),(2,12),(4,10))
RISE=((7,9),(6,10),(6,11),(5,10),(5,9),(4,10),(3,10),(2,11),
      (1,11),(1,12),(1,12),(1,12),(2,11),(2,10),(4,9),(5,8),(6,8))
SHAPES={
    'rest':((13,15),REST,8),
    'breath':((13,16),BREATH,8),
    'dip':((15,13),SQUASH,6),
    'rise':((13,18),RISE,10),
}
INK=(39,78,65,255)
SEA=(101,163,139,255)
RIM=(120,174,146,255)
CREAM=(255,252,231,255)


def blend(a,b,amount,opacity=255):
    return tuple(round(first+(last-first)*amount) for first,last in zip(a[:3],b[:3],strict=True))+(opacity,)


def tiny(shape,detail):
    size,spans,eye_y=SHAPES[shape]
    pic=Image.new('RGBA',size)
    pixels=pic.load()
    width,height=size
    for y,(first,last) in enumerate(spans):
        for x in range(first,last+1):
            u=(x-first)/max(1,last-first)
            v=y/(len(spans)-1)
            if y<4:
                weight=max(0.0,1.0-abs(u-.40)*1.8)
                pixels[x,y]=blend(SEA,(217,239,191),weight)
            else:
                weight=min(.96,max(.22,1.24-.88*v-abs(u-.45)*.50))
                pixels[x,y]=blend((160,206,172),CREAM,weight)
                if x in (first,last):
                    corner=(y in (4,len(spans)-1) or (y>4 and first!=spans[y-1][0] and last!=spans[y-1][1]))
                    pixels[x,y]=(*RIM[:3],192 if corner else 240)
    pen=ImageDraw.Draw(pic)
    if shape in ('rest','breath'):
        pen.line([(4,9),(2,9),(2,8),(3,8)],fill=(116,176,149,255),width=1)
    elif shape=='dip':
        pen.line([(3,8),(2,8),(2,7),(4,7)],fill=SEA,width=1)
    else:
        pen.line([(4,11),(3,11),(3,10),(4,9)],fill=SEA,width=1)
    if detail=='profile':
        pen.point((9 if width==13 else 10,eye_y),fill=INK)
        mouth_x=10 if width==13 else 11
        pen.point((mouth_x,eye_y+2),fill=(119,120,87,255))
        pen.point((8,eye_y+2),fill=(233,192,159,255))
    elif detail=='profile-blink':
        pen.line([(8,eye_y),(10,eye_y)],fill=INK,width=1)
        pen.point((8,eye_y+2),fill=(230,182,158,255))
    else:
        left,right=(5,9) if width==13 else (5,10)
        if detail=='blink':
            for x in (left,right):
                pen.line([(x-1,eye_y),(x+1,eye_y)],fill=INK,width=1)
        else:
            for x in (left,right):
                pen.point((x,eye_y),fill=INK)
        pen.point(((left+right)//2,eye_y+2),fill=(117,118,85,255))
        for x in (left-1,right+1):
            pen.point((x,eye_y+2),fill=(237,190,153,255))
    # A separate low-alpha footprint follows the native ground baseline.
    span=3 if shape=='rise' else 4
    cx=round((width-1)/2)
    pen.line([(cx-span,height-1),(cx+span,height-1)],fill=(27,66,50,56),width=1)
    if len(spans)+1<height-1:
        pen.line([(cx-span+1,height-2),(cx+span-1,height-2)],fill=(28,68,50,32),width=1)
    return pic


def phase_code(action,index):
    direct=index<6
    phase=index%6
    if action=='stand':
        if phase==1:
            return 'breath','profile-blink' if direct else 'blink'
        return 'rest','profile' if direct else 'front'
    shape=('rest','dip','rise')[phase]
    return shape,'profile' if direct else 'front'


def native_bank(raw,action,check):
    meta,stock=AUDIT['declared'](raw)
    original_repeats=FIRST['aliases'](stock)
    if set(original_repeats)!=(set((0,1,6,7)) if action=='stand' else set((0,1,2,6,7,8))):
        raise ValueError(f'{action}: source sharing changed')
    if meta['version']!=65536 or any(f['empty'] or f['pixelMode']!=3 for f in meta['frames']):
        raise ValueError(f'{action}: unexpected original packed image format')
    pictures={}
    semantics=[]
    for i,old in enumerate(stock):
        j=original_repeats[i]
        if j!=i:
            pictures[i]=pictures[j]
            semantics.append(semantics[j])
            continue
        shape,detail=phase_code(action,i)
        picture=tiny(shape,detail)
        if picture.size!=old.size:
            raise ValueError(f'{action}: native registration {i} does not fit {shape} size')
        pictures[i]=picture
        semantics.append((shape,detail))
    encoded,out,decoded=CODEC['replace_frames'](raw,pictures)
    if FIRST['aliases']([pic for _,pic in decoded])!=original_repeats:
        raise ValueError('Repeated native frame positions changed')
    if IO['framing'](raw,meta['frames'])!=IO['framing'](encoded,out['frames']):
        raise ValueError('Packed DIMG header, frame data stride or offsets changed')
    graph=Image.new('RGB',(504,338),'#304b3e')
    labels=ImageDraw.Draw(graph)
    records=[]
    path=HERE/action
    for i,(f,pic) in enumerate(decoded):
        alpha=pic.getchannel('A')
        if alpha.getextrema()!=(0,255) or pic.tobytes()==stock[i].tobytes():
            raise ValueError('Replacement retains stock or lost alpha range')
        old_alpha=stock[i].getchannel('A')
        solid_difference=sum((before>=136)!=(after>=136)
                             for before,after in zip(old_alpha.tobytes(),alpha.tobytes(),strict=True))
        if solid_difference<20:
            raise ValueError(f'{action} {i}: micro silhouette lacks meaningful independent coverage')
        labels.text(((i%6)*84+4,(i//6)*84+4),f'{i:02} {semantics[i][0]}',fill='#fff1da')
        plate=Image.new('RGBA',(18,18),'#426653')
        plate.alpha_composite(pic,((18-pic.width)//2,18-pic.height))
        frame=plate.resize((63,63),Image.Resampling.NEAREST)
        graph.paste(frame,((i%6)*84+8,(i//6)*84+18))
        records.append({'index':i,'repeatOf':original_repeats[i],'pose':semantics[i][0],
                        'face':semantics[i][1],'sourceOffset':f['frameOffset'],'size':pic.size,
                        'changedSolidPixels':solid_difference,
                        **IO['png_write'](path/f'{i:02}.png',pic,check)})
    native=AUDIT['resource'](action)
    asset=IO['write'](path/Path(native).name,encoded,check)
    proof=IO['png_write'](path/'contact.png',graph,check)
    return encoded,{'nativePath':native,'sourceLane':'packed','sourceSha256':IO['digest'](raw),
                    'originalMetadata':meta,'replacement':asset,'readbackContact':proof,'frames':records}


def rabbit_payloads():
    raw=RABBIT.read_bytes()
    if IO['digest'](raw)!='2451d8eadca3bcc92b536955db59ac7867cb196ce2008c38f556f74a11f7f10a':
        raise ValueError('Frozen loose rabbit manifest changed')
    items=IO['read'](RABBIT)['items']
    result={}
    for item in items:
        if item['sourcePacked'] or not item['sourceLoose']:
            raise ValueError('Rabbit fixture manifest would change the packed lane')
        path=WORLD['verified']({key:item[key] for key in ('file','sha256')})
        result[item['nativePath']]=path.read_bytes()
    if set(result)!={AUDIT['resource'](a) for a in ACTIONS}:
        raise ValueError('Frozen rabbit has unexpected paths')
    return result


def append_only(package,index,sources,replacements):
    old_entries=AUDIT['index_keys'](index,package)
    new_index=bytearray(index)
    offset=len(package)
    streams=[]
    for action in ACTIONS:
        path=AUDIT['resource'](action)
        entry=old_entries[path]
        fetched=READER['unpack_resource'](package,entry)[0]
        if fetched!=sources['packed',action] or IO['digest'](fetched)!=AUDIT['DIGESTS']['packed',action]:
            raise ValueError('Packed baseline does not correspond to the audited lane')
        delta=replacements[path]
        blob=zlib.compress(delta,9)
        index_position=entry['indexOffset']+2+len(entry['path'].encode('gb18030'))+4
        struct.pack_into('<3I',new_index,index_position,offset,len(delta),len(blob))
        offset+=len(blob)
        streams.append(blob)
    grown=package+b''.join(streams)
    new_index=bytes(new_index)
    updated_entries=AUDIT['index_keys'](new_index,grown)
    if old_entries.keys()!=updated_entries.keys() or not grown.startswith(package):
        raise ValueError('Package prefix or resource names changed')
    for name,row in old_entries.items():
        if name in replacements:
            if READER['unpack_resource'](grown,updated_entries[name])[0]!=replacements[name]:
                raise ValueError('Packed replacement is not recoverable from its updated index')
        elif updated_entries[name]!=row:
            raise ValueError(f'An unrelated file moved: {name}')
    return {PACKAGE:grown,INDEX:new_index},len(old_entries)-len(replacements)


def fixture(package,index,sources,replacements):
    base={PACKAGE:package,INDEX:index}
    modified,count=append_only(package,index,sources,replacements)
    rabbits=rabbit_payloads()
    with TemporaryDirectory(prefix='linghu-model100-packed-') as tmp:
        client=Path(tmp)
        original={**base,**rabbits,'Client.exe':b'isolated Model 100 packed proof sentinel'}
        for name,raw in original.items():
            p=client/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(raw)

        def read(names):
            return {name:(client/name).read_bytes() for name in names}

        def apply():
            found=read(base)
            if found==modified:
                return 'already-installed'
            if found!=base:
                raise ValueError('Current package and index do not form a reviewed pair')
            for name,raw in modified.items():
                (client/name).write_bytes(raw)
            return 'applied'

        journal=[]
        for _ in range(2):
            journal.append(apply())
            result=read(modified)
            if result!=modified or read(rabbits)!=rabbits:
                raise ValueError('Either the packed application or original loose rabbit changed unexpectedly')
            entries=AUDIT['index_keys'](result[INDEX],result[PACKAGE])
            packed={path:READER['unpack_resource'](result[PACKAGE],entries[path])[0] for path in replacements}
            if packed!=replacements or any(rabbits[path]==packed[path] for path in replacements):
                raise ValueError('Two lanes collapsed or packed readback differs')
        if journal!=['applied','already-installed']:
            raise ValueError('Second packed application did not detect the installed pair')
        for name,raw in base.items():
            (client/name).write_bytes(raw)
        if read(original)!=original:
            raise ValueError('Exact packed baseline or loose rabbit did not survive restoration')
    return {'applyReplayOutcome':journal,'applyRepeatAndRestoreVerified':True,
            'packagePrefixPreserved':True,'unrelatedPackageEntriesPreserved':count,
            'packedAppliedReadback':{name:IO['digest'](raw) for name,raw in packed.items()},
            'unchangedLooseOriginalRabbit':{name:IO['digest'](raw) for name,raw in rabbits.items()},
            'packedFileBefore':{name:IO['digest'](raw) for name,raw in base.items()},
            'packedFileAfter':{name:IO['digest'](raw) for name,raw in modified.items()},
            'combinedCandidateIntegrationVerified':False,'nativeRuntimeVerified':False}


def build(check):
    package,index,sources,registered=AUDIT['read_sources']()
    replacements,models={},[]
    for action in ACTIONS:
        name=AUDIT['resource'](action)
        drawing,description=native_bank(sources['packed',action],action,check)
        models.append(description)
        replacements[name]=drawing
    versions=fixture(package,index,sources,replacements)
    contract=IO['json_write'](HERE/'packed-lane-contract.json',
        {'schemaVersion':1,'modelId':100,'sourceLane':'packed','assetType':'tiny original cloud spirit',
         'references':{key:IO['record'](ROOT/ref) for key,ref in REFS.items()},
         'nativeResourceBanks':models,'registeredTypeLevels':registered,
         'looseLaneBase':IO['record'](RABBIT),'promotionVerified':False},check)
    IO['json_write'](HERE/'fixture-receipt.json',{'contract':contract,**versions},check)
    print('2 packed-only banks, 48 frame positions, 10 independent pictures; frozen rabbit preserved')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
