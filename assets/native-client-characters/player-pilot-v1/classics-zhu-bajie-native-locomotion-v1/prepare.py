"""Preserve Role10 full-body standing and walking in its original DIMG windows."""

import argparse
from collections import defaultdict
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
NATIVE = IO['NATIVE']
PREFIX = 'QQTang-Local/runtime/client-patched/'
STOCK = ROOT / '.artifacts/reference-inputs'
SOURCE = HERE / 'source-registration.json'
PAINT = HERE / 'art-registration.json'
LIVE = HERE / 'active-role-routing.json'
CLIENT_AUDIT = ROOT / 'assets/creatures/spring-native-npc-imageid-static-audit-v2/prepare.py'
ORIGINAL = ROOT / 'assets/characters/classics-masters-v1/zhu-bajie/master-rgba.png'
MODES = ('stand', 'walk')
PATHS = {m: f'object/cloth/cloth11001_{m}.img' for m in MODES}
DIRECTIONS = ('right', 'back', 'left', 'front')
ANCHOR = (28, 25)
DECLARED = (100, 100)
MIRRORS = {'stand': [(0, 2)], 'walk': [(i, 12 + i) for i in range(6)]}
NEUTRALS = [[0], [6, 9], [12], [18]]
MAX_EDGE_ERROR = 1
MAX_AREA_ERROR = .12


def package(folder):
    data = (folder / 'object.pkg').read_bytes()
    index = (folder / 'object.idx').read_bytes()
    rows = NATIVE['reader'].parse_index(index, len(data))['entries']
    entries = {row['path'].replace('\\', '/').casefold(): row for row in rows}
    return data, index, entries


def extract(data, entries, path):
    return NATIVE['reader'].unpack_resource(data, entries[path])[0]


def raster_key(image):
    return image.size, IO['digest'](image.tobytes())


def aliases(sequence):
    seen = {}
    return [seen.setdefault(raster_key(image), i) for i, image in enumerate(sequence)]


def cross_alias(stand, walk):
    return [[i for i, stride in enumerate(walk) if raster_key(still) == raster_key(stride)] for still in stand]


def mirror_pairs(sequence, mode):
    return [(a, b) for a, b in MIRRORS[mode]
            if raster_key(ImageOps.mirror(sequence[a])) == raster_key(sequence[b])]


def capture():
    packed, index, rows = package(STOCK)
    registration = IO['capture'](list(PATHS.values()))
    defaults = defaultdict(list)
    inspected, cfgs = [], []
    stock_frames = {}
    with ZipFile(STOCK / 'QQTang-Local-v1.3.4.zip') as archive:
        if archive.read(PREFIX + 'data/object.idx') != index:
            raise ValueError('Source archive and extracted index no longer agree')
        present = {name.casefold() for name in archive.namelist()}
        if any((PREFIX + path).casefold() in present for path in PATHS.values()):
            raise ValueError('Expected native packed cloth with no shadow in the original package')
        for member in archive.namelist():
            if re.fullmatch(re.escape(PREFIX) + r'object/player/player(?:\d+|_z)\.cfg', member, re.IGNORECASE):
                payload = archive.read(member)
                if b'\xf9\x2a\x00\x00' in payload:
                    raise ValueError(f'Potential native binary role binding also points to cloth11001: {member}')
                cfgs.append({'file':member[len(PREFIX):], 'bytes':len(payload),'sha256':IO['digest'](payload)})
            match = re.fullmatch(re.escape(PREFIX) + r'object/player/player(\d+)\.ini', member, re.IGNORECASE)
            if not match:
                continue
            inspected.append(member)
            ini = ConfigParser(interpolation=None)
            raw = archive.read(member)
            ini.read_string(raw.decode('gb18030'))
            for mode in MODES:
                if ini.has_section(mode) and ini[mode].get('cloth') == '11001':
                    if dict(ini[mode]) != {'cloth':'11001'}:
                        raise ValueError('Expected full-body native locomotion without default auxiliary layers')
                    defaults[mode].append({'roleId':int(match[1]), 'file':member[len(PREFIX):],
                                           'sha256':IO['digest'](raw), 'layers':dict(ini[mode])})
    if set(defaults) != set(MODES) or any([entry['roleId'] for entry in defaults[mode]] != [10] for mode in MODES):
        raise ValueError('Role10 is the sole expected default full-body cloth consumer for both actions')
    for mode, path in PATHS.items():
        raw = extract(packed, rows, path)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        frames = metadata['frames']
        if ((metadata['version'], metadata['directions'], tuple(metadata['declaredCanvas']),
                metadata['frameCount'], metadata['trailingByteLength'])
                != (65536, 4, DECLARED, 4 if mode == 'stand' else 24, 0)):
            raise ValueError('Original single-layer movement frame container changed')
        if any(tuple(f['frameOffset']) != ANCHOR or f['pixelMode'] != 3 or f['empty'] for f in frames):
            raise ValueError('Original frame window or mode differs')
        sequence = [NATIVE['decode_native_frame'](raw, frame) for frame in frames]
        if mirror_pairs(sequence, mode) != MIRRORS[mode]:
            raise ValueError('Native mirrored direction symmetry changed')
        registration['resources'][path]['rgbaAliases'] = aliases(sequence)
        stock_frames[mode] = sequence
    if cross_alias(stock_frames['stand'], stock_frames['walk']) != NEUTRALS:
        raise ValueError('Native reused neutral pose identities changed')
    return {**registration, 'roleId':10, 'directionOrder':list(DIRECTIONS),
            'inspectableRoleIniFiles':len(inspected),'potentialBinaryRoleConfigurations':cfgs,
            'sourceDefaultConsumers':dict(defaults),'standingReuseInWalking':NEUTRALS,
            'exactMirrorPairs':{k:[list(pair) for pair in v] for k,v in MIRRORS.items()}}


def read_cfg_abi(executable):
    audit = runpy.run_path(str(CLIENT_AUDIT))
    digest = IO['digest'](executable)
    if digest != audit['CLIENT_SHA256']:
        raise ValueError('Expected the pinned native role configuration executable')
    read = audit['pe_reader'](executable)

    def match(address, expected):
        if read(address,len(expected)) != expected:
            raise ValueError(f'Native role binary or consumer differs at {address:#010x}')

    def jump(address, target, opcode=0xe9):
        match(address, bytes((opcode,)) + struct.pack('<i',target-address-5))

    def dwords(address,count):
        return struct.unpack(f'<{count}I',read(address,4*count))

    match(0x4538C8, b'\x68' + struct.pack('<I',0x7995E0))
    match(0x7995E0,b'./object/player/player%d.cfg\0')
    match(0x45392E,bytes.fromhex('68850000006a048b4dfc83c10851ff1540228600'))
    match(0x45381D,bytes.fromhex('8b148d20b17d00'))
    match(0x453834,bytes.fromhex('8b8df8feffff6bc91c8b55fc8d4c0a08'))
    match(0x453A91,bytes.fromhex('3b148d3cb17d00'))
    match(0x453AAE,bytes.fromhex('8b4d086bc91c8b55fc8d440a08'))
    jump(0x41250D,0x448930)
    match(0x44894C,bytes.fromhex('ff248dfb894400'))
    cloth_layer=13
    cloth_branch=dwords(0x4489FB+4*cloth_layer,1)[0]
    match(cloth_branch,b'\xb8'+struct.pack('<I',0x798D84))
    match(0x798D84,b'cloth\0')
    actions=dwords(0x7DB120,7)
    if actions != dwords(0x7DB13C,7):
        raise ValueError('Native role reader and fallback writer disagree on action slots')
    jump(0x40F1F5,0x4476D0)
    match(0x4476EF,bytes.fromhex('8b048510a07d00'))
    names=[read(dwords(0x7DA010+action*4,1)[0],16).partition(b'\0')[0].decode('ascii') for action in actions]
    if names != ['stand','walk','trigger','die','win','lose','wait']:
        raise ValueError('Unexpected native role action-column order')
    jump(0x425E25,0x40BEB5,0xe8)
    jump(0x40BEB5,0x453A60)
    jump(0x425E42,0x4060D7,0xe8)
    jump(0x4060D7,0x4269F0)
    match(0x426A0F,bytes.fromhex('ff248dc16b4200'))
    if dwords(0x426BC1+4*cloth_layer,1) != (0x426B3E,):
        raise ValueError('Unexpected graphics layer dispatch')
    match(0x426B46,b'\x6a\x16')
    jump(0x426B48,0x413A93,0xe8)
    jump(0x413A93,0x425400)
    match(0x42540C,bytes.fromhex('25ff000000c1e0188b4d0c81e1ffff0000c1e1080bc18b551083e27f0bc2'))
    return {
        'clientExeSha256':digest,'cfgPathTemplate':'object/player/player%d.cfg',
        'byteLength':532,'intSizeBytes':4,'layerCount':19,'actionColumns':names,
        'actionCodes':dict(zip(names,actions,strict=True)), 'clothLayerIndex':cloth_layer,
        'clothStandOffset':364,'clothWalkOffset':368,'clothResourceType':22,
        'loaderVa':'0x00453927','fallbackStorageVa':'0x00453834','consumerVa':'0x00453a60',
        'typedIdFormula':'(22 << 24) | ((id & 65535) << 8) | (action & 127)',
    }


def live_role_routing(client):
    abi=read_cfg_abi((client/'Client.exe').read_bytes())
    folder=client/'object/player'
    active=[]
    matched={mode:[] for mode in MODES}
    cfg_count=0
    role10=None
    ini_paths={int(match[1]):path for path in folder.iterdir()
               if (match:=re.fullmatch(r'player(\d+)\.ini',path.name,re.IGNORECASE))}
    cfg_paths={int(match[1]):path for path in folder.iterdir()
               if (match:=re.fullmatch(r'player(\d+)\.cfg',path.name,re.IGNORECASE))}
    for ident in sorted(set(ini_paths)|set(cfg_paths)):
        if ident in cfg_paths:
            path=cfg_paths[ident]
            raw=path.read_bytes()
            if len(raw) != abi['byteLength']:
                raise ValueError(f'Unhandled active numbered role configuration: {path.name}')
            cfg_count+=1
            counts=struct.unpack('<133I',raw)
            cloth={mode:counts[13*7+column] for column,mode in enumerate(MODES)}
            if ident==10:
                if [counts[layer*7+column] for layer in range(19) if layer!=13 for column in range(2)] != [0]*36:
                    raise ValueError('Role10 active stand or walk declares an extra layer')
                role10={'file':path.relative_to(client).as_posix(),'sha256':IO['digest'](raw),'bytes':len(raw),
                        'nativeClothRow':list(counts[13*7:14*7]),'extraActiveStandOrWalkLayers':0}
        else:
            path=ini_paths[ident]
            ini=ConfigParser(interpolation=None)
            ini.read_string(path.read_text(encoding='gb18030'))
            cloth={mode:ini.get(mode,'cloth',fallback='') for mode in MODES}
        for mode,value in cloth.items():
            if str(value)=='11001':
                matched[mode].append({'roleId':ident,'file':path.relative_to(client).as_posix()})
        active.append(ident)
    if role10 is None or role10['nativeClothRow'][:2] != [11001,11001]:
        raise ValueError('Active Role10 CFG does not select cloth11001 for both move states')
    if any([row['roleId'] for row in matched[mode]] != [10] for mode in MODES):
        raise ValueError('Role10 is not the only active default cloth11001 locomotion consumer')
    return {'schemaVersion':1,'clientRootAlias':'QQTang-Local/runtime/client-patched',
            'nativeCfgLayout':abi,'role10ActiveCfg':role10,'numberedRolesChecked':len(active),
            'numberedCfgFilesChecked':cfg_count,'activeDefaultBindings':matched,
            'typedResources':{mode:f'0x{(22<<24)|(11001<<8)|abi["actionCodes"][mode]:08x}' for mode in MODES},
            'clientExecuted':False}


def verify_client(client, items):
    if live_role_routing(client) != IO['read'](LIVE):
        raise ValueError('Actual client role routing differs from the verified active snapshot')
    packed, _, rows = package(client / 'data')
    for path in PATHS.values():
        scope, = [item for item in items if item['nativePath'] == path]
        if ((client / path).exists() or
                IO['digest'](extract(packed,rows,path)) not in (scope['sourceSha256'],scope['sha256'])):
            raise ValueError(f'Unexpected actual graphic contents or loose file shadow at {path}')


def alpha_deviation(expected, observed):
    bounds, areas = [], []
    for threshold in ('8', '32'):
        source, art = expected[threshold], observed[threshold]
        if not art['bounds']:
            raise ValueError('Authored native frame is empty')
        bounds.append(max(abs(a-b) for a,b in zip(source['bounds'],art['bounds'],strict=True)))
        areas.append(abs(art['visiblePixels']/source['visiblePixels']-1))
    return max(bounds), max(areas)



def verified_file(entry):
    path = (ROOT / entry['file']).resolve(strict=True)
    path.relative_to(ROOT)
    if IO['record'](path) != entry:
        raise ValueError(f'Changed authored art input: {path}')
    return path


def section_fit(image, target, split_in, split_out, lower_scale):
    width, height = (value*4 for value in target)
    source = image.convert('RGBa')
    native = Image.new('RGBa', (width,height))
    top = source.crop((0,0,source.width,split_in)).resize((width,split_out),Image.Resampling.LANCZOS)
    lower = source.crop((0,split_in,source.width,source.height))
    lower = lower.resize((width,height-split_out),Image.Resampling.LANCZOS)
    native.paste(top,(0,0))
    for y in range(lower.height):
        ramp = min(1,y/24)
        span = max(1, round(width * (1 + (lower_scale - 1)*ramp)))
        line = lower.crop((0,y,width,y+1))
        if span != width:
            line = line.resize((span,1),Image.Resampling.LANCZOS)
        native.paste(line,((width-span)//2,split_out+y))
    return native


def shorten_swing(high, side, pixels):
    width,height = high.size
    start = height-13*4
    out = Image.new('RGBa', high.size)
    out.paste(high.crop((0,0,width,start)),(0,0))
    for x in range(width):
        hemi = width/2-x if side == 'left' else x-width/2
        amount = round(pixels*4*max(0,min(1,hemi/12)))
        column=high.crop((x,start,x+1,height))
        if amount:
            column=column.resize((1,column.height-amount),Image.Resampling.BICUBIC)
        out.paste(column,(x,start))
    return out


def image_for(atlas, recipe, expected):
    cropped = atlas.crop(tuple(recipe['crop']))
    if cropped.getchannel('A').getbbox() is None:
        raise ValueError('Empty selected original action tile')
    width,height = expected['size']
    split_out = round(recipe['headFraction']*height*4)
    high = section_fit(cropped, (width,height), recipe['sourceHeadRows'], split_out, recipe['lowerScale'])
    if swing := recipe.get('raisedSwingFoot'):
        high=shorten_swing(high,swing['screenSide'],swing['pixels'])
    picture = high.resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
    if floor := recipe.get('matteFloor',0):
        picture.putalpha(picture.getchannel('A').point(lambda value: value if value>=floor else 0))
    return picture


def audit_alpha(mode, slots, sequence):
    measured=[]
    for frame, image in zip(slots,sequence,strict=True):
        coverage=IO['measure'](image)
        edge,area=alpha_deviation(frame['alpha'],coverage)
        if edge>MAX_EDGE_ERROR or area>MAX_AREA_ERROR:
            raise ValueError(f'{mode} {frame["index"]}: native alpha window deviated {edge}px / {area:.2%}')
        measured.append({'index':frame['index'],'nativeFrameOffset':frame['offset'],
                         'sourceAlpha':frame['alpha'],'decodedAlpha':coverage,
                         'maxBoundaryErrorPixels':edge,'maxCoverageDeviation':round(area,6)})
    return measured


def preview(poses, resources):
    board = Image.new('RGB',(7*114,4*126),'#263635')
    pen = ImageDraw.Draw(board)
    for direction,facing in enumerate(DIRECTIONS):
        for column in range(7):
            mode,index = ('stand',direction) if column==0 else ('walk',direction*6+column-1)
            paint = poses[mode][index]
            dx,dy = resources[PATHS[mode]]['frames'][index]['offset']
            x,y = column*114,direction*126
            pen.line((x+8,y+111,x+106,y+111),fill='#4d6255')
            pen.text((x+5,y+4), f'{facing} {column if column else "stand"}', fill='#f4e5c4')
            # At 1:1 native canvas resolution, draw both the registration and the sole line.
            board.paste(paint, (x+7+dx,y+29+dy), paint)
    return board


def export(frozen, check):
    art = IO['read'](PAINT)
    if verified_file(art['ownedIdentity']) != ORIGINAL:
        raise ValueError('Expected the project-owned Zhu Bajie identity source')
    atlases={}
    for name,value in art['directions'].items():
        verified_file(value['prompt'])
        atlases[name]=IO['load_image'](verified_file(value['atlas']))
    contract = frozen['resources']
    walk_contract=contract[PATHS['walk']]
    stride={}
    for direction in ('right','back','front'):
        group=DIRECTIONS.index(direction)
        recipes=art['directions'][direction]['recipes']
        if len(recipes)!=6:
            raise ValueError(f'{direction}: expected six documented original game motion frames')
        for phase,recipe in enumerate(recipes):
            index=group*6+phase
            alias=walk_contract['rgbaAliases'][index]
            if alias not in stride:
                stride[index]=image_for(atlases[direction],recipe,walk_contract['frames'][index])
            else:
                stride[index]=stride[alias]
    for i,j in MIRRORS['walk']:
        stride[j]=ImageOps.mirror(stride[i])
    selection={'stand': {direction:stride[direction*6] for direction in range(4)}, 'walk':stride}

    items, poses, measurements = [], {}, {}
    for mode,path in PATHS.items():
        info=contract[path]
        payload, decoded=IO['encode'](info,selection[mode])
        if aliases(decoded)!=info['rgbaAliases'] or mirror_pairs(decoded,mode)!=MIRRORS[mode]:
            raise ValueError(f'{mode}: changed source repeats, distinct poses or mirror relations')
        measurements[mode]=audit_alpha(mode,info['frames'],decoded)
        poses[mode]=decoded
        folder=HERE/mode
        frames=[{'index':i,**IO['png_write'](folder / f'native-{i:02}.png',frame,check)}
                for i,frame in enumerate(decoded)]
        items.append({'nativePath':path,'sourceSha256':info['sourceSha256'],
                      **IO['write'](folder/Path(path).name,payload,check),'frames':frames})
    if cross_alias(poses['stand'],poses['walk'])!=NEUTRALS:
        raise ValueError('Stand/walk shared neutral no longer matches the original reuse classes')
    artwork=IO['png_write'](HERE/'native-motion-review.png',preview(poses,contract),check)
    report=IO['json_write'](HERE/'frame-readback.json',{'schemaVersion':1, 'staticFrameMetrics':measurements,
                          'sourceFrameRepeatsPreserved':True,'sourceDirectionMirrorsPreserved':True,
                          'sharedNeutralFramesPreserved':True},check)
    IO['json_write'](HERE/'manifest.json',{'schemaVersion':1,'roleId':10,'sourceRegistration':IO['record'](SOURCE),
                      'originalArtRegistration':IO['record'](PAINT),'activeRoleEvidence':IO['record'](LIVE),'frameReadback':report,'preview':artwork,
                      'items':items,'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    print('Verified Zhu Bajie original full-body movement, 4 stand and 24 walk native positions.')
    return items


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', action='store_true')
    cli.add_argument('--verify-source', action='store_true')
    cli.add_argument('--verify-client', type=Path)
    cli.add_argument('--capture-client', type=Path)
    cli.add_argument('--source-only', action='store_true')
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    if args.capture:
        IO['json_write'](SOURCE, capture(), args.check)
    if args.capture_client:
        IO['json_write'](LIVE, live_role_routing(args.capture_client.resolve()), args.check)
    frozen = IO['read'](SOURCE)
    if args.verify_source and capture() != frozen:
        raise ValueError('Frozen native Role10 contract changed')
    if not args.source_only:
        items = export(frozen, args.check)
        if args.verify_client:
            verify_client(args.verify_client.resolve(), items)
