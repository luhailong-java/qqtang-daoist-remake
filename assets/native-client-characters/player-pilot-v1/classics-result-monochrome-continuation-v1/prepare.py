"""Fit installed original result artwork to five roles' native grayscale banks."""

import argparse
from configparser import RawConfigParser
import json
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IO = runpy.run_path(str(ROOT/'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC = IO['NATIVE']
READER = CODEC['reader']
STOCK = ROOT/'.artifacts/reference-inputs'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EXE_SHA = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
ACTIONS = ('win','die','lose')
ROLE_LABELS = {1:'Guan Yu',2:'Diao Chan',3:'Sun Wukong',4:'Zhao Yun',5:'Xiao Qiao'}
KEEP_SILHOUETTE = {1,4}
SHARED_VICTORY = 'classics-native-victories-v1/patched-overlay'
SHARED_DEFEAT = 'classics-native-defeats-v1/sun-zhao-defeat-overlay-v1'
DIAO_XIAO = 'classics-diao-xiao-native-results-v1/diao-xiao-result-overlay-v1'
DONORS = {
    1: ('classics-guan-yu-native-victory-v1/victory-candidate-v1',
        'classics-guan-yu-native-defeats-v1/guan-yu-defeat-overlay-v1'),
    2: (DIAO_XIAO,DIAO_XIAO),
    3: (SHARED_VICTORY,SHARED_DEFEAT),
    4: (SHARED_VICTORY,SHARED_DEFEAT),
    5: (DIAO_XIAO,DIAO_XIAO),
}


def canonical(images):
    earlier = {}
    return [earlier.setdefault((image.size,IO['digest'](image.tobytes())),i) for i,image in enumerate(images)]


def silhouette_fit(image, source_frame, gray_frame):
    """Place the whole actor and held prop inside the smaller variant window."""
    box = image.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
    if box is None:
        raise ValueError('A color role action has no visible figure')
    occupied = image.crop(box)
    width,height = gray_frame['width'],gray_frame['height']
    factor = min(1,width/occupied.width,height/occupied.height)
    size = (max(1,round(occupied.width*factor)),max(1,round(occupied.height*factor)))
    painted = occupied.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
    x = (source_frame['frameOffset'][0] - gray_frame['frameOffset'][0]
         + box[0] + (occupied.width-painted.width)//2)
    y = source_frame['frameOffset'][1] - gray_frame['frameOffset'][1] + box[3] - painted.height
    output = Image.new('RGBA',(width,height))
    output.alpha_composite(painted,(max(0,min(width-painted.width,x)),max(0,min(height-painted.height,y))))
    return output


def connected_fraction(image):
    alpha = image.getchannel('A')
    pending = {(i%alpha.width,i//alpha.width) for i,value in enumerate(alpha.tobytes()) if value>=32}
    count = len(pending)
    largest = 0
    while pending:
        component = [pending.pop()]
        for x,y in component:
            new = {(x+dx,y+dy) for dx in (-1,0,1) for dy in (-1,0,1)} & pending
            pending.difference_update(new)
            component.extend(new)
        largest = max(largest,len(component))
    return round(largest/count,6) if count else 0.0


def package(folder):
    binary = (folder/'object.pkg').read_bytes()
    index = (folder/'object.idx').read_bytes()
    entries = {record['path'].replace('\\','/').casefold():record
               for record in READER.parse_index(index,len(binary))['entries']}
    return binary, index, entries


def role_records(archive, client):
    exe = archive.read(PREFIX+'Client.exe')
    if IO['digest'](exe) != EXE_SHA or rb'object\%s\%s%d_%s_m.img' not in exe:
        raise ValueError('The recorded native cloth resolver changed')
    if client and IO['digest']((client/'Client.exe').read_bytes()) != EXE_SHA:
        raise ValueError('The actual client executable does not match the grayscale resolver')
    names = {item.casefold():item for item in archive.namelist()}
    rows = []
    for role in DONORS:
        guessed = f'object/player/player{role}.ini'
        actual = names[(PREFIX+guessed).casefold()]
        ini = archive.read(actual)
        settings = RawConfigParser()
        settings.read_string(ini.decode('gb18030'))
        cloth = 10001+100*role
        if settings.getint('stand','cloth') != cloth or any(
                settings.getint(action,'cloth',fallback=0) <= 0 for action in ACTIONS):
            raise ValueError(f'Unexpected default cloth routing for role {role}')
        path = actual.removeprefix(PREFIX)
        if client and ((client/path).read_bytes() != ini or (client/path).with_suffix('.cfg').exists()):
            raise ValueError(f'The actual client has a different role descriptor at {path}')
        rows.append({'roleId':role,'clothId':cloth,'roleIni':path,'roleIniSha256':IO['digest'](ini),
                     'enabledActions':{action:settings.getint(action,'cloth') for action in ACTIONS}})
    return rows


def candidate(base, client, output, check):
    tools = runpy.run_path(str(HERE.parent/'classics-zhang-fei-monochrome-v1/prepare.py'))
    guide, fit = tools['GUIDE'], tools['FIT']
    stock, _, stock_rows = package(STOCK)
    current, index, current_rows = package(base)
    archive_path = STOCK/'QQTang-Local-v1.3.4.zip'
    if IO['digest'](archive_path.read_bytes()) != ARCHIVE_SHA:
        raise ValueError('The fixed native archive differs from the original')
    if not current.startswith(stock):
        raise ValueError('The proposed client package does not retain the original package prefix')
    with ZipFile(archive_path) as archive:
        roles = role_records(archive,client)
    items, sources, descriptions = [], [], []
    for role, groups in DONORS.items():
        cloth = 10001+100*role
        for action in ACTIONS:
            color_path = f'object/cloth/cloth{cloth}_{action}.img'
            gray_path = color_path.removesuffix('.img')+'_m.img'
            directory = groups[action != 'win']
            provenance = HERE.parent/directory/'manifest.json'
            color_row, = [row for row in IO['read'](provenance)['items'] if row['nativePath'].casefold()==color_path]
            donor = checked(color_row)
            gray_entry = stock_rows[gray_path]
            gray, compressed = READER.unpack_resource(stock,gray_entry)
            if (current_rows[gray_path] != gray_entry
                    or READER.unpack_resource(current,current_rows[gray_path]) != (gray,compressed)):
                raise ValueError(f'The grayscale native target was modified: {gray_path}')
            if base != STOCK and READER.unpack_resource(current,current_rows[color_path])[0] != donor:
                raise ValueError(f'The original color donor is not active for {color_path}')
            if client and ((client/gray_path).exists() or (client/color_path).exists()):
                raise ValueError(f'A loose file shadows a resolved packed cloth path: {gray_path}')

            stock_meta, _ = CODEC['inspect_native'](gray,metadata_only=True)
            donor_meta, _ = CODEC['inspect_native'](donor,metadata_only=True)
            originals = decode(gray,stock_meta)
            colors = decode(donor,donor_meta)
            repetition = canonical(originals)
            if len(originals) != len(colors) or stock_meta['directions'] != 1:
                raise ValueError(f'Unexpected native animation positions at {gray_path}')
            art, source_alpha = {}, []
            for i, original in enumerate(originals):
                alpha = original.getchannel('A')
                source_alpha.append(IO['measure'](original))
                if i != repetition[i]:
                    art[i] = art[repetition[i]]
                    continue
                if role in KEEP_SILHOUETTE:
                    image = silhouette_fit(colors[i],donor_meta['frames'][i],stock_meta['frames'][i])
                else:
                    expanded = ImageOps.expand(colors[i],border=2,fill=(0,0,0,0))
                    image, _ = guide['register'](expanded,alpha)
                    image = tools['suppress_specks'](image)
                channel = ImageOps.grayscale(image)
                art[i] = Image.merge('RGBA',(channel,channel,channel,image.getchannel('A')))
            binary, _, decoded = CODEC['replace_frames'](gray,art)
            metadata, _ = CODEC['inspect_native'](binary,metadata_only=True)
            images = [image for _,image in decoded]
            if (IO['framing'](binary,metadata['frames']) != IO['framing'](gray,stock_meta['frames'])
                    or canonical(images) != repetition):
                raise ValueError(f'Native grayscale framing or pose topology changed at {gray_path}')
            actor = HERE/f'{role:02}'
            file = IO['write'](actor/Path(gray_path).name,binary,check)
            frames = [{'index':i,**IO['png_write'](actor/action/f'{i:02}.png',image,check)}
                      for i,image in enumerate(images)]
            common = {'nativePath':gray_path,'sourceSha256':IO['digest'](gray),'sourcePacked':True,'sourceLoose':False}
            items.append({**common,**file,'frames':frames})
            sources.append({**common,'sourcePackageEntry':gray_entry,'sourceCompressedSha256':compressed,'metadata':stock_meta})
            descriptions.append({'nativePath':gray_path,'roleId':role,'action':action,
                                 'colorManifest':IO['record'](provenance),
                                 'colorAsset':{k:color_row[k] for k in ('file','sha256','nativePath')},
                                 'sourceAliases':repetition,'sourceAlpha':source_alpha,
                                 'registration':'uniform_actor_silhouette' if role in KEEP_SILHOUETTE else 'source_alpha_coverage',
                                 'authoredAlpha':[IO['measure'](image) for image in images],
                                 'connectedA32':[connected_fraction(image) for image in images],
                                 'framing':IO['framing'](gray,stock_meta['frames'])})

    evidence = {'schemaVersion':1,'clientExeSha256':EXE_SHA,'filenameResolverVA':'0x447bd0',
                'variantFormatVA':'0x798e54','clothCategory':22,'variantBit':'0x80','roles':roles,
                'items':descriptions,'nativeRuntimeVerified':False}
    route = IO['json_write'](HERE/'art-evidence.json',evidence,check)
    contract = {'schemaVersion':1,'sourceArchiveSha256':ARCHIVE_SHA,
                'sourcePackage':{'sha256':IO['digest'](current)},'sourceIndex':{'sha256':IO['digest'](index)},
                'items':sources}
    manifest = output/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,
                               'sourceContract':IO['json_write'](output/'source-contract.json',contract,check),
                               'artEvidence':route,'items':items},check)
    return manifest,contract


def checked(record):
    file = (ROOT/record['file']).resolve(strict=True)
    if not file.is_relative_to(ROOT):
        raise ValueError(f'Artwork is outside the repository: {file}')
    data = file.read_bytes()
    if IO['digest'](data) != record['sha256']:
        raise ValueError(f'Artwork changed: {file}')
    return data


def decode(raw, metadata):
    if any(frame['empty'] for frame in metadata['frames']):
        raise ValueError('This batch requires a populated grayscale frame bank')
    return [CODEC['decode_native_frame'](raw,frame) for frame in metadata['frames']]


def contact(manifest, check):
    data = IO['read'](manifest)
    contract = json.loads(checked(data['sourceContract']))
    route = IO['read'](HERE/'art-evidence.json')
    if IO['record'](HERE/'art-evidence.json') != data['artEvidence']:
        raise ValueError('The original artwork evidence does not match the installer manifest')
    board = Image.new('RGBA',(540,15*123),'#243a32')
    draw = ImageDraw.Draw(board)
    positions = 0
    for row,(item,source,original) in enumerate(zip(data['items'],route['items'],contract['items'],strict=True)):
        path = item['nativePath']
        if source['nativePath'] != path or original['nativePath'] != path or original['sourceSha256'] != item['sourceSha256']:
            raise ValueError('Readback order changed')
        color_manifest = json.loads(checked(source['colorManifest']))
        if not any(all(donor.get(k)==value for k,value in source['colorAsset'].items())
                   for donor in color_manifest['items']):
            raise ValueError(f'Monochrome donor is not listed in its original manifest: {path}')
        checked(source['colorAsset'])
        raw = checked(item)
        meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
        sprites = decode(raw,meta)
        if IO['framing'](raw,meta['frames']) != source['framing'] or canonical(sprites) != source['sourceAliases']:
            raise ValueError(f'Portable grayscale framing or frame order changed: {path}')
        y = row*123
        draw.text((7,y+3),f"{ROLE_LABELS[source['roleId']]} / {source['action']}",fill='#f4ebd5')
        field = '#5e665b' if row%2==0 else '#a99f82'
        for i,(image,frame,reference,preview) in enumerate(zip(sprites,meta['frames'],source['sourceAlpha'],item['frames'],strict=True)):
            if preview['index'] != i:
                raise ValueError(f'Readback frame number differs at {path} {i}')
            present = IO['measure'](image)
            if present != source['authoredAlpha'][i] or connected_fraction(image) != source['connectedA32'][i]:
                raise ValueError(f'Portable silhouette evidence changed at {path} {i}')
            if source['registration']=='source_alpha_coverage':
                for level, metric in present.items():
                    expected = reference[level]['visiblePixels']
                    if not 0 <= 1 - metric['visiblePixels']/expected <= .015:
                        raise ValueError(f'Grayscale alpha coverage drift at {path} {i}')
            elif connected_fraction(image) < .95:
                raise ValueError(f'The downsized actor or held prop separated at {path} {i}')
            if max(max(r,g,b)-min(r,g,b) for r,g,b,a in image.get_flattened_data() if a>=8) > 8:
                raise ValueError(f'Encoded grayscale acquired a color cast at {path} {i}')
            file = ROOT/preview['file']
            if IO['png_write'](file,image,True) != {k:preview[k] for k in ('file','sha256')}:
                raise ValueError(f'Decoded grayscale differs from the checked PNG at {path} {i}')
            sample = Image.new('RGBA',(100,100),field)
            sample.alpha_composite(image,tuple(frame['frameOffset']))
            board.alpha_composite(sample,(8+i*105,y+18))
            positions += 1
    if len(data['items']) != 15 or positions != 58:
        raise ValueError('Expected 15 grayscale banks with 58 populated positions')
    IO['png_write'](HERE/'native-contact.png',board,check)
    print(f'Verified {len(data["items"])} original grayscale paths and {positions} decoded frame positions.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    if args.capture and args.check:
        parser.error('--capture writes the batch instead of checking it')
    if args.verify_source and not args.check:
        parser.error('--verify-source requires --check')
    if args.verify_client and not (args.capture or args.verify_source):
        parser.error('--verify-client requires a stock comparison')
    base = args.base_data.resolve()
    output = HERE/('stock-overlay-v1' if base==STOCK else 'results-monochrome-overlay-v1')
    if args.capture or args.verify_source:
        manifest, contract = candidate(base,args.verify_client,output,args.check)
    else:
        manifest = output/'manifest.json'
        if not manifest.exists() and base==STOCK and not args.fixture:
            manifest = HERE/'results-monochrome-overlay-v1/manifest.json'
        contract = IO['read'](manifest.parent/'source-contract.json')
    contact(manifest,args.check or not args.capture)
    if args.fixture:
        fixture = runpy.run_path(str(ROOT/'assets/maps/spring-native-exploration-jade-tree-16110-v1/prepare.py'))
        fixture['fixture'](base,manifest,contract,args.check)


if __name__ == '__main__':
    main()
