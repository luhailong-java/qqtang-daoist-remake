"""Register six roles' original color result poses in their native grayscale slots."""

import argparse
from configparser import RawConfigParser
import json
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/'classics-result-monochrome-continuation-v1/prepare.py'
TOOLS = runpy.run_path(str(PREVIOUS))
ROOT, STOCK, IO, CODEC, READER = (TOOLS[k] for k in ('ROOT','STOCK','IO','CODEC','READER'))
PREFIX, ARCHIVE_SHA, EXE_SHA = (TOOLS[k] for k in ('PREFIX','ARCHIVE_SHA','EXE_SHA'))
package, canonical, checked, decode = (TOOLS[k] for k in ('package','canonical','checked','decode'))
silhouette_fit, connected_fraction = (TOOLS[k] for k in ('silhouette_fit','connected_fraction'))
ALL = ('win','die','lose')
LIU_SUN = 'classics-liu-sun-native-results-v1/liu-sun-result-overlay-v1'
# Each donor is the committed original color publication, independent of install-session paths.
ROLES = {
    6: ('Tang Seng',dict.fromkeys(ALL,'classics-tang-seng-native-results-v1/stock-overlay')),
    7: ('Wu Song',dict.fromkeys(ALL,'classics-wu-song-native-results-v1/stock-overlay')),
    8: ('Sun Shangxiang',dict.fromkeys(ALL,'classics-sun-shangxiang-native-results-v1/stock-overlay')),
    13: ('Liu Bei',dict.fromkeys(ALL,LIU_SUN)),
    14: ('Sun Erniang',dict.fromkeys(ALL,LIU_SUN)),
    20: ('Zhuge Liang',{'win':'classics-zhuge-liang-native-victory-v1/stock-overlay',
                       'lose':'classics-zhuge-liang-native-loss-v1/stock-overlay'}),
}
NATIVE_PATHS = tuple((role,action,directory) for role,(_,actions) in ROLES.items()
                     for action,directory in actions.items())


def routes(archive, client):
    exe = archive.read(PREFIX+'Client.exe')
    if IO['digest'](exe) != EXE_SHA or rb'object\%s\%s%d_%s_m.img' not in exe:
        raise ValueError('The fixed executable no longer matches the grayscale cloth resolver')
    if client and IO['digest']((client/'Client.exe').read_bytes()) != EXE_SHA:
        raise ValueError('The actual client does not match the fixed grayscale resolver')
    names = {x.casefold():x for x in archive.namelist()}
    rows = []
    for role,(_,actions) in ROLES.items():
        expected = f'object/player/player{role}.ini'
        member = names[(PREFIX+expected).casefold()]
        path = member.removeprefix(PREFIX)
        ini = archive.read(member)
        if client and (client/path).read_bytes() != ini:
            raise ValueError(f'The actual client has a different definition for role {role}')
        config = RawConfigParser()
        config.read_string(ini.decode('gb18030'))
        cloth_id = 10001+100*role
        flags = {act:config.getint(act,'cloth',fallback=0) for act in actions}
        if config.getint('stand','cloth') != cloth_id or not all(flags.values()):
            raise ValueError(f'The original cloth action gates or route changed for role {role}')
        row = {'roleId':role,'clothId':cloth_id,'activeActionGates':flags,
               'nativeIniPath':path,'sourceIniSha256':IO['digest'](ini)}
        cfg_member = names.get((PREFIX+expected.removesuffix('.ini')+'.cfg').casefold())
        if cfg_member:
            cfg = archive.read(cfg_member)
            if len(cfg) != 532:
                raise ValueError(f'The fixed compiled definition has unexpected layout for role {role}')
            stand,_,_,die,win,lose,_ = struct.unpack_from('<7I',cfg,13*28)
            active = {'win':win,'die':die,'lose':lose}
            cfg_path = cfg_member.removeprefix(PREFIX)
            if (stand != cloth_id or any(active[action]!=gate for action,gate in flags.items())
                    or (client and (client/cfg_path).read_bytes()!=cfg)):
                raise ValueError(f'The actual compiled result routes differ for role {role}')
            row.update({'nativeCfgPath':cfg_path,'sourceCfgSha256':IO['digest'](cfg)})
        elif client and (client/path).with_suffix('.cfg').exists():
            raise ValueError(f'An unexpected CFG shadows the fixed role definition {role}')
        rows.append(row)
    return {'clientExeSha256':EXE_SHA,'resolverVA':'0x447bd0','grayClothFormatVA':'0x798e54',
            'grayDisplayFlag':'0x80','grayCategory':22,'roles':rows,'nativeRuntimeVerified':False}


def render(gray,color,gray_shape,color_shape):
    target = decode(gray,gray_shape)
    donor = decode(color,color_shape)
    aliases = canonical(target)
    if len(target) != len(donor) or gray_shape['directions'] != 1 or color_shape['directions'] != 1:
        raise ValueError('The result actions do not use the same number of native poses')
    registrations = {}
    for i,(old,new) in enumerate(zip(gray_shape['frames'],color_shape['frames'],strict=True)):
        if aliases[i] < i:
            registrations[i] = registrations[aliases[i]]
            continue
        fitted = silhouette_fit(donor[i],new,old)
        lightness = ImageOps.grayscale(fitted)
        registrations[i] = Image.merge('RGBA',(lightness,lightness,lightness,fitted.getchannel('A')))
    payload,_,readback = CODEC['replace_frames'](gray,registrations)
    final,_ = CODEC['inspect_native'](payload,metadata_only=True)
    images = [image for _,image in readback]
    framing = IO['framing'](gray,gray_shape['frames'])
    if (framing != IO['framing'](payload,final['frames']) or canonical(images) != aliases
            or len(payload) != len(gray)):
        raise ValueError('The authored grayscale animation changes stock framing or repetition')
    if any(connected_fraction(image) != 1 for image in images):
        raise ValueError('An actor or held prop separated at A32')
    return payload,images,framing,aliases


def candidate(base, client, overlay, check):
    stock,_,stock_entries = package(STOCK)
    installed,index,live_entries = package(base)
    source = STOCK/'QQTang-Local-v1.3.4.zip'
    if IO['digest'](source.read_bytes()) != ARCHIVE_SHA or not installed.startswith(stock):
        raise ValueError('The source archive or verified native package prefix differs')
    with ZipFile(source) as archive:
        evidence = routes(archive,client)
    items, sources, audit = [], [], []
    for role,action,directory in NATIVE_PATHS:
        base_name = f'cloth{10001+100*role}_{action}'
        donor_path = f'object/cloth/{base_name}.img'
        native = f'object/cloth/{base_name}_m.img'
        color_manifest = HERE.parent/directory/'manifest.json'
        donor, = [row for row in IO['read'](color_manifest)['items'] if row['nativePath'].casefold()==donor_path]
        color = checked(donor)
        native_entry = stock_entries[native]
        gray,compressed = READER.unpack_resource(stock,native_entry)
        if live_entries[native] != native_entry or READER.unpack_resource(installed,live_entries[native]) != (gray,compressed):
            raise ValueError(f'The native grayscale destination is already changed: {native}')
        if base != STOCK and READER.unpack_resource(installed,live_entries[donor_path])[0] != color:
            raise ValueError(f'The original color artwork is not active at {donor_path}')
        if client and ((client/native).exists() or (client/donor_path).exists()):
            raise ValueError(f'An unexpected loose file shadows the native cloth {native}')
        gray_shape,_ = CODEC['inspect_native'](gray,metadata_only=True)
        color_shape,_ = CODEC['inspect_native'](color,metadata_only=True)
        payload,images,framing,aliases = render(gray,color,gray_shape,color_shape)
        out = HERE/f'{role:02}'
        img = IO['write'](out/Path(native).name,payload,check)
        previews = [{'index':i,**IO['png_write'](out/action/f'{i:02}.png',frame,check)}
                    for i,frame in enumerate(images)]
        shared = {'nativePath':native,'sourceSha256':IO['digest'](gray),'sourcePacked':True,'sourceLoose':False}
        sources.append({**shared,'sourcePackageEntry':native_entry,'sourceCompressedSha256':compressed,'metadata':gray_shape})
        items.append({**shared,**img,'frames':previews})
        audit.append({'nativePath':native,'roleId':role,'action':action,
                      'colorManifest':IO['record'](color_manifest),
                      'colorAsset':{key:donor[key] for key in ('nativePath','file','sha256')},
                      'sourceAliases':aliases,'sourceFraming':framing,'nativeAlpha':[IO['measure'](i) for i in images]})
    evidence['items'] = audit
    art = IO['json_write'](HERE/'art-evidence.json',evidence,check)
    contract = {'schemaVersion':1,'sourceArchiveSha256':ARCHIVE_SHA,
                'sourcePackage':{'sha256':IO['digest'](installed)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    manifest = overlay/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'artEvidence':art,
                               'sourceContract':IO['json_write'](overlay/'source-contract.json',contract,check),
                               'items':items},check)
    return manifest,contract


def check_item(item, evidence, source):
    path = item['nativePath']
    if path != evidence['nativePath'] or path != source['nativePath'] or item['sourceSha256'] != source['sourceSha256']:
        raise ValueError(f'Native manifest registration differs at {path}')
    color_manifest = json.loads(checked(evidence['colorManifest']))
    original = evidence['colorAsset']
    if not any(all(row.get(k)==v for k,v in original.items()) for row in color_manifest['items']):
        raise ValueError(f'The color donor is not in its original publication for {path}')
    checked(original)
    raw = checked(item)
    shape,_ = CODEC['inspect_native'](raw,metadata_only=True)
    images = decode(raw,shape)
    if IO['framing'](raw,shape['frames']) != evidence['sourceFraming'] or canonical(images) != evidence['sourceAliases']:
        raise ValueError(f'The grayscale window or pose order changed for {path}')
    sprites = []
    for i,(image,frame,preview,alpha) in enumerate(zip(images,shape['frames'],item['frames'],evidence['nativeAlpha'],strict=True)):
        if (preview['index']!=i or connected_fraction(image)!=1 or IO['measure'](image)!=alpha
                or max(max(r,g,b)-min(r,g,b) for r,g,b,a in image.get_flattened_data() if a>=32)>8):
            raise ValueError(f'The frame lost its pose, coverage, connection or grayscale at {path} {i}')
        if IO['png_write'](ROOT/preview['file'],image,True) != {k:preview[k] for k in ('file','sha256')}:
            raise ValueError(f'The preview is not the exact decoded grayscale frame at {path} {i}')
        sprite = Image.new('RGBA',(100,100))
        sprite.alpha_composite(image,tuple(frame['frameOffset']))
        sprites.append(sprite)
    return sprites


def review(manifest, check):
    data = IO['read'](manifest)
    source = json.loads(checked(data['sourceContract']))
    evidence = json.loads(checked(data['artEvidence']))
    rows = {role:[] for role in ROLES}
    for item, details, stock in zip(data['items'],evidence['items'],source['items'],strict=True):
        rows[details['roleId']].append((details['action'],check_item(item,details,stock)))

    all_preview = Image.new('RGBA',(940,745),'#253930')
    combined = ImageDraw.Draw(all_preview)
    total = 0
    for k,(role, actions) in enumerate(rows.items()):
        name = ROLES[role][0]
        nrows = sum((len(frames)+6)//7 for _,frames in actions)
        board = Image.new('RGBA',(756,22+nrows*119),'#253930')
        draw = ImageDraw.Draw(board)
        draw.text((8,5),name,fill='#f4eedb')
        section = 0
        for act,frames in actions:
            for i,sprite in enumerate(frames):
                x,y = i%7*106+8,(section+i//7)*119+22
                canvas = Image.new('RGBA',(100,100),'#697363' if section%2==0 else '#aa9c80')
                canvas.alpha_composite(sprite)
                board.alpha_composite(canvas,(x,y))
                draw.text((x,y+101),f'{act} {i+1}',fill='#f4eedb')
            sample = {'win':next(i for i,pose in enumerate(frames) if pose.getbbox()),'die':len(frames)-1,'lose':len(frames)-1}[act]
            x,y = k%3*312+9,k//3*371+27+('win','die','lose').index(act)*111
            canvas = Image.new('RGBA',(293,100),'#697363' if act!='die' else '#aa9c80')
            frames_selected = [sample,len(frames)//2,len(frames)-1]
            for position,frame in enumerate(frames_selected):
                canvas.alpha_composite(frames[frame],(position*96-2,0))
            all_preview.alpha_composite(canvas,(x,y))
            combined.text((x+5,y+2),act,fill='#f4eedb')
            section += (len(frames)+6)//7
            total += len(frames)
        combined.text((k%3*312+9,k//3*371+7),name,fill='#f4eedb')
        IO['png_write'](HERE/f'{role:02}'/'native-contact.png',board,check)
    if len(data['items']) != 17 or total != 82:
        raise ValueError('Expected 17 grayscale paths, 82 decoded frames')
    IO['png_write'](HERE/'native-contact.png',all_preview,check)
    print('Verified 17 native grayscale paths and 82 decoded result positions.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    args=parser.parse_args()
    if args.capture and args.check or args.verify_source and not args.check:
        parser.error('Use --capture to write or --check --verify-source to rebuild existing outputs')
    if args.verify_client and not (args.capture or args.verify_source):
        parser.error('--verify-client requires the fixed source comparison')
    base=args.base_data.resolve()
    overlay=HERE/('stock-overlay-v1' if base==STOCK else 'gray-second-wave-overlay-v1')
    if args.capture or args.verify_source:
        manifest,contract=candidate(base,args.verify_client,overlay,args.check)
    else:
        manifest=overlay/'manifest.json'
        contract=IO['read'](manifest.parent/'source-contract.json')
    review(manifest,args.check or not args.capture)
    if args.fixture:
        fixture=runpy.run_path(str(ROOT/'assets/maps/spring-native-exploration-jade-tree-16110-v1/prepare.py'))
        fixture['fixture'](base,manifest,contract,args.check)


if __name__ == '__main__':
    main()
