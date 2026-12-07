"""Fit original Guan Yu wait and mechanism reaction atlases to two native Role1 banks."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
RELATED = runpy.run_path(str(HERE.parent/'classics-native-defeats-v1/prepare.py'))
ROOT,SOURCE,IO,NATIVE,READER,FIXTURE,PREFIX = (RELATED[key] for key in
    ('ROOT','SOURCE','IO','NATIVE','READER','FIXTURE','PREFIX'))
FIT = runpy.run_path(str(ROOT/'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
LAYOUTS = {'wait':(6,11,10106,2,(0,1,2,3,4,3,5,3,6,3,7)),
           'trigger':(2,2,10102,3,(0,0,1,2,3,0,4,0,4,0,5,0,4,0,6,0,4,0,4,7,8,9,10))}


def audit(entries):
    common = IO['read'](RELATED['VICTORY']['ROUTING'])
    guan = IO['read'](HERE.parent/'classics-guan-yu-native-victory-v1/routing-evidence.json')
    code = {row['slot']:row['id'] for row in common['items'][0]['enabledSlots']}
    roles = {}
    pattern = re.compile(r'object/player/player(\d+)\.(ini|cfg)')
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        exe = IO['digest'](archive.read(PREFIX+'Client.exe'))
        idx = IO['digest'](archive.read(PREFIX+'data/object.idx'))
        if (exe,idx) != (common['sourceClientSha256'],common['sourcePackageIndexSha256']):
            raise ValueError('The audited action loader or source index changed')
        members = {name.removeprefix(PREFIX).casefold():name for name in archive.namelist() if name.startswith(PREFIX)}
        if IO['digest'](archive.read(members['object/player/player1.ini'])) != guan['roleIni']['sha256']:
            raise ValueError('Guan Yu Role1 data differs')
        for name in sorted(members,key=lambda name: name.endswith('.cfg')):
            match = pattern.fullmatch(name)
            if match is None:
                continue
            data = archive.read(members[name])
            if match[2] == 'cfg':
                values = struct.unpack_from('<7I',data,13*28)
                row = (values[0],*(values[slot] for slot,*_ in LAYOUTS.values()))
            else:
                config=RawConfigParser()
                config.read_string(data.decode('gb18030'))
                row = tuple(config.getint(action,'cloth',fallback=0) for action in ('stand',*LAYOUTS))
            roles[int(match[1])] = row
    evidence={}
    for i,(action,(_,action_code,gate,_,_)) in enumerate(LAYOUTS.items(),1):
        path=f'object/cloth/cloth10101_{action}.img'
        gate_path=f'object/cloth/cloth{gate}_{action}.img'
        owners=[role for role,row in roles.items() if row[0]==10101 and row[i]>0]
        if (owners != [1] or code[action] != action_code or roles[1][i] != gate or path not in entries or path in members
                or gate_path in entries or gate_path in members or 'object/player/player1.cfg' in members):
            raise ValueError(f'The ordinary native lane differs for {path}')
        evidence[action]={'nativePath':path,'code':action_code,'gate':gate,'owners':owners}
    return {'roleId':1,'identity':'guan-yu','clientExeSha256':exe,'sourceIndexSha256':idx,'actions':evidence}


def source_sheet(action):
    path=HERE/f'{action}-master.png'
    provenance=HERE/f'{path.name}.generation.json'
    data=IO['read'](provenance)
    if len(data['references'])!=3:
        raise ValueError(f'Missing actual identity, action and body-scale references for {action}')
    for row in [data,data['prompt'],*data['references']]:
        if IO['record'](ROOT/row['file'])['sha256'] != row['sha256']:
            raise ValueError(f'Original art or provenance differs: {row["file"]}')
    with Image.open(path) as source:
        if source.mode!='RGBA' or source.getchannel('A').getextrema()[0]!=0:
            raise ValueError(f'True transparency required for {action}')
        return path,source.size,IO['record'](provenance)


def build(check):
    package,index,entries=RELATED['indexed'](SOURCE)
    evidence=audit(entries)
    manifests,contracts=[],[]
    for action,(_,_,_,rows,expected_repeat) in LAYOUTS.items():
        path=evidence['actions'][action]['nativePath']
        original,stream_hash=READER.unpack_resource(package,entries[path])
        meta,_=NATIVE['inspect_native'](original,metadata_only=True)
        slots=meta['frames']
        encoded=[slot['encodedPixelSha256'] for slot in slots]
        distinct=list(dict.fromkeys(encoded))
        if (meta['declaredCanvas'],meta['directions'],tuple(distinct.index(value) for value in encoded)) != ([100,100],1,expected_repeat):
            raise ValueError(f'{action}: native frame positions or aliases differ')
        master,(width,height),receipt=source_sheet(action)
        cells={}
        for phase,source_hash in enumerate(distinct):
            y,x=divmod(phase,4)
            crop=(x*width//4,y*height//rows,(x+1)*width//4,(y+1)*height//rows)
            native=NATIVE['decode_native_frame'](original,slots[encoded.index(source_hash)])
            cells[phase]=FIT['authored_window']((master,crop),native,additional_radii=(12,16,-12,-16))
        output,after,decoded=NATIVE['replace_frames'](original,{i:cells[phase][0] for i,phase in enumerate(expected_repeat)})
        as_encoded=[slot['encodedPixelSha256'] for slot in after['frames']]
        ordered=list(dict.fromkeys(as_encoded))
        if (IO['framing'](original,slots) != IO['framing'](output,after['frames'])
                or tuple(ordered.index(value) for value in as_encoded)!=expected_repeat):
            raise ValueError(f'{action}: non-pixel bytes or repeated frame classes changed')
        contact=Image.new('RGBA',(8*108,((len(slots)+7)//8)*110),'#29463d')
        draw=ImageDraw.Draw(contact)
        frame_files=[]
        for i,(slot,image) in enumerate(decoded):
            native=slots[i]
            visual=IO['measure'](image)
            before=IO['measure'](NATIVE['decode_native_frame'](original,native))
            for alpha in ('8','32'):
                if (max(abs(a-b) for a,b in zip(before[alpha]['bounds'],visual[alpha]['bounds'],strict=True))>1
                        or abs(visual[alpha]['visiblePixels']/before[alpha]['visiblePixels']-1)>.12):
                    raise ValueError(f'{action} {i}: encoded alpha or geometry fell outside tested limits')
            x,y=(i%8)*108,(i//8)*110
            dx,dy=slot['frameOffset']
            contact.alpha_composite(image,(x+dx,y+dy))
            draw.text((x+4,y+93),f'{i:02} · {expected_repeat[i]}',fill='#f0e6cb')
            frame_files.append({'index':i,**IO['png_write'](HERE/action/f'frame-{i:02}.png',image,check),
                                'nativeOffset':slot['frameOffset'],'registration':cells[expected_repeat[i]][1]})
        common={'nativePath':path,'sourceSha256':IO['digest'](original),'sourcePacked':True,'sourceLoose':False}
        manifests.append({**common,**IO['write'](HERE/Path(path).name,output,check),'frames':frame_files,
                          'sourceArtwork':receipt,'preview':IO['png_write'](HERE/f'{action}-native-contact.png',contact,check)})
        contracts.append({**common,'sourcePackageEntry':entries[path],'sourceCompressedSha256':stream_hash,'metadata':meta})
    output=HERE/'stock-overlay'
    contract={'schemaVersion':1,'sourceArchiveSha256':READER.ARCHIVE_SHA256,
              'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':contracts}
    manifest=output/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'items':manifests,
        'sourceContract':IO['json_write'](output/'source-contract.json',contract,check),
        'route':IO['json_write'](HERE/'routing-evidence.json',evidence,check),'nativeRuntimeVerified':False},check)
    return manifest,contract


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    args=cli.parse_args()
    manifest,contract=build(args.check)
    if args.fixture:
        FIXTURE['fixture'](SOURCE,manifest,contract,args.check)
