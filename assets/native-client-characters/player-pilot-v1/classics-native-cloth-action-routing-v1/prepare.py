"""Rebuild the read-only native Role10/11 cloth action routing proof."""

import argparse
import configparser
import hashlib
import json
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PROOF = HERE / 'routing-evidence.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EXE_SHA = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'
SOURCE_INDEX_SHA = '7f26487ceef121ab4352fab8d26051ddb88c8db8fc591c4ac4f267ac5c6e355e'
LAYER, RESOURCE_TYPE = 13, 22
ACTION_IDS = (1,4,2,6,10,8,11)
ACTIONS = ('stand','walk','trigger','die','win','lose','wait')
WINDOWS = {
    'text_config_reader':(0x453750,0x10d),
    'binary_config_reader':(0x4538b0,0xac),
    'layer_action_cell_getter':(0x453a60,0x68),
    'cloth_layer_registration':(0x424630,0x86),
    'layer_constructor':(0x425730,0x173),
    'layer_virtual_table':(0x797058,0x40),
    'layer_bank_initializer':(0x425d60,0x14f),
    'layer_bank_slot_creation':(0x425f10,0xbd),
    'typed_resource_encoding':(0x425400,0x31),
    'cloth_layer_typed_dispatch':(0x426b3e,0x14),
    'typed_resource_action_replace':(0x426fc0,0x6d),
    'typed_resource_item_extraction':(0x427080,0x3d),
    'typed_resource_action_extraction':(0x447710,0x2b),
    'action_label_reader':(0x4476d0,0x2d),
    'cloth_label_reader':(0x447846,0x7),
    'cloth_filename_format':(0x447cfc,0x7e),
    'animation_resource_creation':(0x487ae0,0x7f),
    'resource_path_lookup':(0x480a30,0xca),
}
CONFIG_BYTES = {10:'37eb5e5278ce045047a2f1b5ffde8ebd32d3a385785f7c397344b34dca95b365',
                11:'f8335ee1dfadcba4de972f459b2a471f028ea0edda3841d9c05b1c43148c6ec1'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def u32(payload, offset=0):
    return struct.unpack_from('<I',payload,offset)[0]


def pe_reader(exe):
    pe=u32(exe,60)
    if exe[pe:pe+4]!=b'PE\0\0':
        raise ValueError('Expected the pinned PE32 community program')
    count,size=struct.unpack_from('<H12xH',exe,pe+6)
    image_base=u32(exe,pe+52)
    sections=[struct.unpack_from('<8s4I',exe,pe+24+size+slot*40) for slot in range(count)]

    def take(address,length):
        for _,_,rva,stored,start in sections:
            offset=address-image_base-rva
            if 0<=offset<=stored-length:
                return exe[start+offset:start+offset+length]
        raise ValueError(f'Address outside the pinned executable: {address:#x}')

    return take


def check_binary(exe):
    if sha(exe)!=EXE_SHA:
        raise ValueError('Pinned client program changed')
    read=pe_reader(exe)
    actions=list(struct.unpack('<7I',read(0x7db13c,28)))
    names=tuple(read(u32(read(0x7da010+action*4,4)),16).split(b'\0')[0].decode('ascii') for action in actions)
    if tuple(actions)!=ACTION_IDS or names!=ACTIONS:
        raise ValueError('Compiled action slots changed')
    if read(0x7995bc,29).split(b'\0')[0]!=b'./object/player/player%d.ini':
        raise ValueError('Original INI file format changed')
    if read(0x7995e0,29).split(b'\0')[0]!=b'./object/player/player%d.cfg':
        raise ValueError('Original CFG file format changed')

    def branch(address,opcode=0xe8):
        raw=read(address,5)
        if raw[0]!=opcode:
            raise ValueError(f'Pinned branch opcode changed at {address:#x}')
        return address+5+struct.unpack('<i',raw[1:])[0]

    if (branch(0x424672)!=0x40c275 or branch(0x40c275,0xe9)!=0x425730 or
            u32(read(0x42583c,4))!=0x797058 or
            branch(u32(read(0x797058+0x2c,4)),0xe9)!=0x425d60 or
            branch(u32(read(0x797058+0x38,4)),0xe9)!=0x425f10):
        raise ValueError('The actor no longer constructs the audited cloth layer vtable')
    if any(branch(a)!=0x40beb5 for a in (0x425e25,0x425e89)) or branch(0x40beb5,0xe9)!=0x453a60:
        raise ValueError('Layer action registry getter changed')
    if (read(0x425e4a,3)!=b'\x89\x42\x30' or read(0x425e91,6)!=bytes.fromhex('837df4007e0f') or
            read(0x425ea3,3)!=bytes.fromhex('ff5038') or read(0x425f49,3)!=bytes.fromhex('8b4830')):
        raise ValueError('Base-bank storage or nonzero-only action gate changed')
    if (branch(0x425f4d)!=0x4103cf or branch(0x4103cf,0xe9)!=0x426fc0 or
            branch(0x42701e)!=0x413a93 or branch(0x413a93,0xe9)!=0x425400 or
            branch(0x425fa7)!=0x406de8 or branch(0x406de8,0xe9)!=0x487ae0 or branch(0x487b04)!=0x40f939):
        raise ValueError('Ordinary animation creation or typed filename bank route changed')
    cloth=u32(read(0x426bc1+LAYER*4,4))
    variant=read(0x447fce+RESOURCE_TYPE-1,1)[0]
    if (cloth!=0x426b3e or read(cloth+8,2)!=b'\x6a\x16' or
            u32(read(0x447faa+variant*4,4))!=0x447cfc or read(0x798d84,6)!=b'cloth\0' or
            read(0x798e38,27).split(b'\0')[0]!=b'object\\%s\\%s%d_%s.img' or
            read(0x798e54,28).split(b'\0')[0]!=b'object\\%s\\%s%d_%s_m.img'):
        raise ValueError('Cloth typed filename formatting changed')
    return [{'identifier':key,'va':address,'byteLength':length,'sha256':sha(read(address,length))}
            for key,(address,length) in WINDOWS.items()]


def config_rows(ini):
    data=configparser.RawConfigParser()
    data.read_string(ini.decode('utf-8-sig'))
    if any(set(data[section]) != {'cloth'} for section in data.sections()):
        raise ValueError('The pilot no longer uses only the private cloth layer')
    ids={action:data.getint(action,'cloth') for action in data.sections()}
    rows=[0]*(19*7)
    for j,action in enumerate(ACTIONS):
        rows[LAYER*7+j]=ids[action]
    return ids,struct.pack('<133I',*rows)



def resource_proof(codec, package, paths, path):
    decoder=codec['reader']
    raw,_=decoder.unpack_resource(package,paths[path])
    metadata,_=codec['inspect_native'](raw,metadata_only=True)
    visible=[frame for frame in metadata['frames'] if not frame['empty']]
    rasters={sha(codec['decode_native_frame'](raw,frame).tobytes()) for frame in visible}
    return {'nativePath':path,'stockSha256':sha(raw),'declaredCanvas':metadata['declaredCanvas'],
            'directions':metadata['directions'],'framePositions':len(metadata['frames']),
            'nonemptyPositions':len(visible),'distinctRgbaFrames':len(rasters)}


def capture():
    codec=runpy.run_path(str(ROOT/'scripts/native-ui-format.py'))
    with ZipFile(ARCHIVE) as source:
        exe=source.read(PREFIX+'Client.exe')
        windows=check_binary(exe)
        index=source.read(PREFIX+'data/object.idx')
        package=source.read(PREFIX+'data/object.pkg')
        if sha(index)!=SOURCE_INDEX_SHA:
            raise ValueError('The source packed index is of a different build')
        paths={entry['path'].replace('\\','/').lower():entry
               for entry in codec['reader'].parse_index(index,len(package))['entries']}
        archive_paths={entry.lower().removeprefix(PREFIX.lower()) for entry in source.namelist()}
        player=source.read(PREFIX+'object/player/player.py')
        if not re.search(rb'(?m)^actCry[ \t]*=[ \t]*8[ \t]*\r?$',player):
            raise ValueError('The scripted event numeric label for Cry changed')
        roles=[]
        for role, base in ((10,11001),(11,11101)):
            ini_path=f'object/player/player{role}.ini'
            cfg_path=f'object/player/player{role}.cfg'
            ini=source.read(PREFIX+ini_path)
            actions,expected_cfg=config_rows(ini)
            if actions['stand']!=base or actions['cry']!=actions['lose'] or sha(expected_cfg)!=CONFIG_BYTES[role]:
                raise ValueError(f'Pinned Role{role} default cloth binding changed')
            records=[]
            for action,suffix in zip(ACTION_IDS,ACTIONS,strict=True):
                gate=actions[suffix]
                if gate<=0:
                    raise ValueError(f'Role{role} uses an unenabled bank slot')
                filename=f'object/cloth/cloth{base}_{suffix}.img'
                gated_name=f'object/cloth/cloth{gate}_{suffix}.img'
                gated_path_exists=gated_name in paths or gated_name in archive_paths
                if filename not in paths or filename in archive_paths or (gate==base)!=gated_path_exists:
                    raise ValueError(f'Role{role} original indexed resource relation changed for {suffix}')
                records.append({'id':action,'slot':suffix,'configuredGate':gate,'typedAssetId':RESOURCE_TYPE<<24|base<<8|action,
                                'lookalikeFromGate':gated_name,'lookalikeExists':gated_path_exists,
                                **resource_proof(codec,package,paths,filename)})
            other_cry=resource_proof(codec,package,paths,f'object/cloth/cloth{base}_cry.img')
            if other_cry['stockSha256']!=next(row['stockSha256'] for row in records if row['slot']=='lose'):
                raise ValueError(f'The differently named original cry package entry changed for Role{role}')
            roles.append({'roleId':role,'layerIndex':LAYER,'baseIdFromStand':base,'iniPath':ini_path,
                          'iniSha256':sha(ini),'cfgPath':cfg_path,'expectedCfgBytes':len(expected_cfg),
                          'expectedCfgSha256':sha(expected_cfg),'cfgAbsentFromPinnedZip':cfg_path not in archive_paths,
                          'enabledSlots':records,'separateCryStockEntry':other_cry})
    return {'schemaVersion':1,'scope':'Pinned Role10 and Role11 ordinary cloth bank; static read-only',
            'sourceClientSha256':EXE_SHA,'sourcePackageIndexSha256':SOURCE_INDEX_SHA,
            'namedScriptActionSourceSha256':sha(player),'sourceCodeWindows':windows,'clothType':RESOURCE_TYPE,
            'filenameFormat':'object/cloth/cloth<standClothId>_<nativeAction>.img',
            'configuredFieldUse':'For each slot a positive CFG value enables the action. The checked layer path combines the stand cloth ID with the native action code.',
            'scriptCryAlias':{'name':'actCry','eventId':8,'rendererSuffix':'lose',
                              'separatePackedCryBindingVerified':False},
            'optionalVariant':{'format':'object/cloth/cloth<standClothId>_<nativeAction>_m.img',
                               'modifierBit':128,'runtimeSelectionVerified':False},
            'runtimeExecuted':False,'clientModified':False,'items':roles}


def check(data):
    if (data['sourceClientSha256']!=EXE_SHA or data['sourcePackageIndexSha256']!=SOURCE_INDEX_SHA or
            data['clothType']!=RESOURCE_TYPE or data['scriptCryAlias']!={
                'name':'actCry','eventId':8,'rendererSuffix':'lose','separatePackedCryBindingVerified':False} or
            data['runtimeExecuted'] or data['clientModified'] or data['optionalVariant']['runtimeSelectionVerified']):
        raise ValueError('Static route scope or unresolved variants changed')
    if {window['identifier']:(window['va'],window['byteLength']) for window in data['sourceCodeWindows']}!=WINDOWS:
        raise ValueError('Recorded pinned code windows changed')
    if any(not re.fullmatch('[0-9a-f]{64}',row['sha256']) for row in data['sourceCodeWindows']):
        raise ValueError('Missing source code digest')
    counts={10:[4,24,23,4,3,4,12],11:[4,24,16,4,11,4,6]}
    distinct={10:[4,23,11,2,3,2,9],11:[4,24,11,4,7,4,4]}
    for item,role in zip(data['items'],(10,11),strict=True):
        base=10001+role*100
        if (item['roleId'],item['layerIndex'],item['baseIdFromStand'],item['expectedCfgSha256'],item['expectedCfgBytes'])!=(
                role,LAYER,base,CONFIG_BYTES[role],532):
            raise ValueError(f'Pinned action CFG identity changed for Role{role}')
        for j,(slot,action,suffix) in enumerate(zip(item['enabledSlots'],ACTION_IDS,ACTIONS,strict=True)):
            expected_gate=base+((0,0,1,4,3,4,5)[j])
            if (slot['id'],slot['slot'],slot['configuredGate'],slot['nativePath'],slot['typedAssetId'],
                    slot['framePositions'],slot['nonemptyPositions'],slot['distinctRgbaFrames'])!=(
                    action,suffix,expected_gate,f'object/cloth/cloth{base}_{suffix}.img',
                    RESOURCE_TYPE<<24|base<<8|action,counts[role][j],counts[role][j],distinct[role][j]):
                raise ValueError(f'Frozen registration or native frame counts changed for Role{role} {suffix}')
            if slot['lookalikeExists']!=(expected_gate==base) or not re.fullmatch('[0-9a-f]{64}',slot['stockSha256']):
                raise ValueError(f'Unverified configured-gate-only path or digest for Role{role} {suffix}')
        lose=item['enabledSlots'][ACTIONS.index('lose')]
        if item['separateCryStockEntry']['stockSha256']!=lose['stockSha256']:
            raise ValueError(f'Unbound original cry entry is incorrectly documented for Role{role}')
    print('Verified two exact seven-action ordinary cloth banks, 143 source frame positions and their CFG gate semantics.')


def verify_client(data, client):
    check_binary((client/'Client.exe').read_bytes())
    for role in data['items']:
        ini=(client/role['iniPath']).read_bytes()
        cfg=(client/role['cfgPath']).read_bytes()
        _,expected=config_rows(ini)
        if (sha(ini)!=role['iniSha256'] or cfg!=expected or
                len(cfg)!=role['expectedCfgBytes'] or sha(cfg)!=role['expectedCfgSha256']):
            raise ValueError(f'Actual CFG or INI diverges for Role{role["roleId"]}')
    print('Actual Role10/11 compiled CFG and text INI match the audited pinned renderer route.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args=parser.parse_args()
    if args.capture and args.check:
        parser.error('--capture writes proof data; --check is read-only')
    if args.capture:
        data=capture()
        PROOF.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
    data=json.loads(PROOF.read_bytes())
    if args.verify_source and capture()!=data:
        raise ValueError('Pinned source corpus no longer reproduces the frozen route')
    check(data)
    if args.verify_client:
        verify_client(data,args.verify_client)
