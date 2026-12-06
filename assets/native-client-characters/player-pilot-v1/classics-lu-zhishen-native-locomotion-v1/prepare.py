"""Register original Lu Zhishen character sprites on the exclusive full-body stand and walk paths."""

import argparse
import configparser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WING = runpy.run_path(str(ROOT/'assets/native-client-world/spring-native-crane-orchid-wings-v1/prepare.py'))
M, CODEC, SOURCE = (WING[name] for name in ('MOTION','CODEC','SOURCE'))
READER = M['READER']
ACTIONS = {'stand': 4, 'walk': 24}
PREFIX = WING['ARCHIVE_PREFIX']
ROLE = 'object/player/player11.ini'
MASTER = HERE/'lu-zhishen-motion-master.png'
PROMPT = HERE/'lu-zhishen-motion-prompt.txt'
PROVENANCE = HERE/'lu-zhishen-motion-master.png.generation.json'
REFERENCE = ROOT/'assets/characters/classics-masters-v1/lu-zhishen/master-rgba.png'
GEOMETRY = HERE/'source-geometry.json'
DIRECTIONS = ('right','up','left','down')
CFG_SHA = 'f8335ee1dfadcba4de972f459b2a471f028ea0edda3841d9c05b1c43148c6ec1'
CFG_COLUMNS = ('stand','walk','trigger','die','win','lose','wait')
CFG_READER = ROOT/'assets/creatures/spring-native-npc-imageid-static-audit-v2/prepare.py'


def cfg_route(executable, client):
    static = runpy.run_path(str(CFG_READER))
    if M['hash_bytes'](executable)!=static['CLIENT_SHA256']:
        raise ValueError('Unexpected native player configuration reader program')
    read = static['pe_reader'](executable)
    binary = read(0x453927, 21)
    indexed = read(0x453834, 25)
    if binary.hex()!='8b85f8feffff5068850000006a048b4dfc83c10851':
        raise ValueError('The native CFG reader no longer reads 133 four-byte entries')
    if indexed.hex()!='8b8df8feffff6bc91c8b55fc8d4c0a088b95f4feffff890491':
        raise ValueError('The original INI fallback no longer writes seven action columns per layer')
    action_table = read(0x7db120,28)
    if read(0x7db13c,28)!=action_table or read(0x453aae,17).hex()!='8b4d086bc91c8b55fc8d440a088b4df88b':
        raise ValueError('Runtime CFG accessor no longer uses the same action columns and native cloth field')
    action_ids = struct.unpack('<7I', action_table)
    names = tuple(read(struct.unpack('<I',read(0x7da010+value*4,4))[0],16).split(b'\0')[0].decode()
                  for value in action_ids)
    if names != CFG_COLUMNS or read(0x4489fb+13*4,4).hex()!='b7894400' or read(0x798d84,6)!=b'cloth\0':
        raise ValueError('Native cloth layer or action table differs')
    role_cfg = Path(ROLE).with_suffix('.cfg')
    if client:
        content = (client/role_cfg).read_bytes()
        if len(content)!=532 or M['hash_bytes'](content)!=CFG_SHA or struct.unpack_from('<2I',content,13*28)!=(11101,11101):
            raise ValueError('Actual CFG does not select the original Lu Zhishen stand/walk cloth paths')
        for path in (client/role_cfg.parent).glob('player*.cfg'):
            if path.name.lower() in ('player11.cfg','player_z.cfg'):
                continue
            other = path.read_bytes()
            if len(other)!=532 or 11101 in struct.unpack_from('<2I',other,13*28):
                raise ValueError(f'Unproven or shared native Lu Zhishen registration in {path.name}')
    return {'fileAlias':role_cfg.as_posix(),'sha256':CFG_SHA,'byteCount':532,'clothLayer':13,
            'standOffset':364,'walkOffset':368,'defaultValue':11101,'actionColumns':list(names),
            'binaryReaderVa':'0x453927','iniWriteVa':'0x453834','actionIdTableVa':'0x7db120','accessorVa':'0x453aae','accessorTableVa':'0x7db13c',
            'sourceExecutableSha256':static['CLIENT_SHA256']}


def path_key(value):
    return value.replace('\\','/').lower()


def config(raw):
    record=configparser.ConfigParser()
    record.read_string(raw.decode('gb18030'))
    return record


def capture(client=None):
    result=[]
    original_pkg=(SOURCE/'object.pkg').read_bytes()
    original_idx=(SOURCE/'object.idx').read_bytes()
    rows={path_key(row['path']):row for row in READER.parse_index(original_idx,len(original_pkg))['entries']}
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        if archive.read(PREFIX+'data/object.idx')!=original_idx:
            raise ValueError('Fixed native reference index changed')
        own=archive.read(PREFIX+ROLE)
        names=set(archive.namelist())
        player_entries=[(int(match[1]),name) for name in names
                        if (match:=re.fullmatch(re.escape(PREFIX)+r'object/player/player([0-9]+)\.ini',name,re.I))]
        if len(player_entries)!=109 or PREFIX+ROLE.removesuffix('.ini')+'.cfg' in names:
            raise ValueError('Lu Zhishen no longer has the expected exclusive INI registration')
        consumers={action:[] for action in ACTIONS}
        for ident,name in player_entries:
            settings=config(archive.read(name))
            for action in ACTIONS:
                if settings.has_section(action) and settings[action].get('cloth')=='11101':
                    consumers[action].append(ident)
        if any(used_by!=[11] for used_by in consumers.values()) or any(
                dict(config(own)[action])!={'cloth':'11101'} for action in ACTIONS):
            raise ValueError('Lu Zhishen stand and walk must use the same role-exclusive full-body layer')
        if client and (client/ROLE).read_bytes()!=own:
            raise ValueError('Actual INI fallback no longer selects Lu Zhishen full-body player11')
        live_binding=cfg_route(archive.read(PREFIX+'Client.exe'),client)
        for action, expected_frames in ACTIONS.items():
            path=f'object/cloth/cloth11101_{action}.img'
            if PREFIX+path in names or client and (client/path).exists():
                raise ValueError(f'Unexpected loose shadow for original packed path {path}')
            raw,_=READER.unpack_resource(original_pkg,rows[path])
            meta,_=CODEC['inspect_native'](raw,metadata_only=True)
            if (meta['frameCount'],meta['directions'],meta['declaredCanvas'],meta['trailingByteLength'],
                meta['strictDeclaredStructureAccepted'])!=(expected_frames,4,[100,100],0,True):
                raise ValueError(f'{action}: unexpected source DIMG envelope')
            frames,images,headers,aliases=[],[],[],{}
            cursor=0
            for frame in meta['frames']:
                if frame['empty'] or frame['pixelMode']!=3:
                    raise ValueError('Unexpected source framing or pixel format')
                start=frame['pixelDataOffset']
                headers.append({'offset':cursor,'hex':raw[cursor:start].hex()})
                cursor=start+frame['pixelByteLength']
                art=CODEC['decode_native_frame'](raw,frame)
                index=frame['index']
                alias=aliases.setdefault(M['hash_bytes'](art.tobytes()),index)
                frames.append({'index':index,'canonical':alias,'offset':frame['frameOffset'],'size':list(art.size),
                               'alpha':M['coverage'](art.getchannel('A'))})
                images.append(art)
            width=expected_frames//4
            pairs=[[i,2*width+i] for i in range(width)]
            if cursor!=len(raw) or any(images[i].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=images[j].tobytes() for i,j in pairs):
                raise ValueError('Right and left are no longer exact native image mirrors')
            result.append({'action':action,'nativePath':path,'sourceSha256':M['hash_bytes'](raw),
                           'sourceLength':len(raw),'headers':headers,'frames':frames,
                           'mirroredPairs':pairs,'positionsPerDirection':width})
    return {'schemaVersion':1,'roleId':11,'roleIniPath':ROLE,'sourceIniSha256':M['hash_bytes'](own),
            'inspectedRoleIniCount':len(player_entries),'consumers':consumers,'binaryRoleBinding':live_binding,'directionOrder':list(DIRECTIONS),
            'generation':M['evidence'](PROVENANCE),'items':result}


def panel(atlas, direction, row):
    x0,x1=atlas.width*direction//3,atlas.width*(direction+1)//3
    y0,y1=atlas.height*row//3,atlas.height*(row+1)//3
    cell=atlas.crop((x0,y0,x1,y1))
    alpha=cell.getchannel('A')
    # Use a sizeable connected alpha signal to avoid isolated generation flecks.
    strong=alpha.point(lambda value:255 if value>=96 else 0).filter(ImageFilter.MinFilter(5))
    bounds=strong.getbbox()
    if not bounds:
        raise ValueError('Missing authored character panel')
    x0,y0,x1,y1=bounds
    crop=cell.crop((max(0,x0-3),max(0,y0-3),min(cell.width,x1+3),min(cell.height,y1+3)))
    return crop


def passing(sprite, phase):
    width,height=sprite.size
    split=round(height*.72)
    chest=sprite.crop((0,0,width,split))
    legs=sprite.crop((0,split,width,height))
    scale=.83 if phase==1 else .90
    new_h=round(legs.height*scale)
    fitted=legs.convert('RGBa').resize((width,new_h),Image.Resampling.LANCZOS).convert('RGBA')
    result=Image.new('RGBA',(width,split+new_h))
    result.paste(chest,(0,0))
    result.paste(fitted,(0,split))
    return result


def export(data, check):
    assets=[]
    with Image.open(WING['generated_master'](data['generation'])) as atlas:
        original={(direction,step):panel(atlas,direction,step) for direction in range(3) for step in range(3)}
    for entry in data['items']:
        action=entry['action']
        per=entry['positionsPerDirection']
        choices={}
        for direction,art_column in ((0,0),(1,1),(3,2)):
            neutral,first,second=(original[art_column,step] for step in range(3))
            poses=(neutral,passing(second,1),first,passing(neutral,0),passing(first,1),second)
            for phase in range(per):
                i=direction*per+phase
                choices[i],_=WING['fit'](poses[phase],entry['frames'][i],1)
        for right,left in entry['mirroredPairs']:
            choices[left]=choices[right].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        buffer=bytearray(entry['sourceLength'])
        for part in entry['headers']:
            start=part['offset']
            block=bytes.fromhex(part['hex'])
            buffer[start:start+len(block)]=block
        input_frames={row['index']:choices[row['canonical']] for row in entry['frames']}
        compiled,_,decoded=CODEC['replace_frames'](bytes(buffer),input_frames)
        seen={}
        dest=HERE/action
        raster=M['persist'](dest/Path(entry['nativePath']).name,compiled,check)
        proof=[]
        board=Image.new('RGB',(104*per,412),'#284240')
        labels=ImageDraw.Draw(board)
        for frame,picture in decoded:
            i=frame['index']
            expected=entry['frames'][i]
            digest=M['hash_bytes'](picture.tobytes())
            if seen.setdefault(digest,expected['canonical'])!=expected['canonical'] or frame['frameOffset']!=expected['offset']:
                raise ValueError(f'{action}/{i}: alias or native anchor changed')
            for old,new in zip(expected['alpha'],M['coverage'](picture.getchannel('A')),strict=True):
                if max(abs(a-b) for a,b in zip(old['box'],new['box'],strict=True))>1 or abs(new['pixels']/old['pixels']-1)>.12:
                    raise ValueError(f'{action}/{i}: encoded transparency does not preserve the original framing')
            proof.append({'index':i,**M['persist_png'](dest/f'frame-{i:02d}.png',picture,check)})
            x,y=i%per*104,i//per*103
            ox,oy=expected['offset']
            board.paste(picture,(x+ox,y+oy),picture)
            labels.text((x+4,y+4),str(i),fill='#e9e6ce')
        for part in entry['headers']:
            start=part['offset']
            block=bytes.fromhex(part['hex'])
            if compiled[start:start+len(block)]!=block:
                raise ValueError('Original non-pixel bytes changed')
        contact=M['persist_png'](dest/'native-contact.png',board,check)
        assets.append({'nativePath':entry['nativePath'],'sourceSha256':entry['sourceSha256'],
                       **raster,'frames':proof,'nativeContact':contact})
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),'items':assets},check)
    print('Verified Lu Zhishen four directional standing frames and 24 movement frames.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args=parser.parse_args()
    M['persist_json'](PROVENANCE,{'schemaVersion':1,'tool':'Built-in image generation',
        'actualModel':None,'actualQuality':None,'transparentBackgroundRequested':True,
        'request':M['evidence'](PROMPT),'references':[M['evidence'](REFERENCE)],'output':M['evidence'](MASTER)},args.check)
    if args.capture:
        M['persist_json'](GEOMETRY,capture(args.verify_client),args.check)
    data=M['load'](GEOMETRY)
    if (args.verify_source or args.verify_client) and capture(args.verify_client)!=data:
        raise ValueError('Lu Zhishen exclusive native motion contract changed')
    export(data,args.check)
