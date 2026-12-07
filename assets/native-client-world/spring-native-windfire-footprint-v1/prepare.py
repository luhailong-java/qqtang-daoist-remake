"""Register the original Windfire wheel on its six-phase, four-direction native footprint."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
S = runpy.run_path(str(HERE.parent / 'spring-native-starter-footprints-v1/prepare.py'))
M, CODEC, ROOT = (S[key] for key in ('M', 'CODEC', 'ROOT'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
SOURCE = HERE / 'source-geometry.json'
TARGET = 'object/footprint/footprint3_stand.img'
OUT = HERE / 'windfire-footprint-loose-overlay-v1'


def frozen_source():
    with ZipFile(S['ARCHIVE']) as archive:
        catalog = M['load'](S['CATALOG'])
        if M['hash_bytes'](archive.read(catalog['sourceMember'])) != catalog['sourceMemberSha256']:
            raise ValueError('Footwear catalog did not match the fixed registry')
        row, = (x for x in catalog['items'] if x['item_id'] == 1008)
        if row['category'] != 'footprint' or row['resource_id'] != 3 or TARGET not in row['installed_files']:
            raise ValueError('Windfire registry changed')
        path = S['PREFIX']
        client_sha = M['hash_bytes'](archive.read(path + 'Client.exe'))
        raw_idx = archive.read(path + 'data/object.idx')
        size = archive.getinfo(path + 'data/object.pkg').file_size
        if any(e['path'].replace('\\', '/').lower() == TARGET for e in S['READER'].parse_index(raw_idx,size)['entries']):
            raise ValueError('The Windfire wheel is not loose-only')
        raw = archive.read(path + TARGET)

    info, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (info['declaredCanvas'], info['directions'], info['frameCount'], info['trailingByteLength']) != ([40,40],4,24,0):
        raise ValueError('The native Windfire bank changed shape')
    headers, frames, aliases, cursor = [], [], {}, 0
    for frame in info['frames']:
        index, start, span = (frame[key] for key in ('index','pixelDataOffset','pixelByteLength'))
        image = CODEC['decode_native_frame'](raw, frame)
        hist = image.getchannel('A').histogram()
        if frame['empty'] or frame['pixelMode'] != 3 or image.getchannel('A').getbbox() != (0,0,*image.size):
            raise ValueError(f'The native Windfire frame changed at {index}')
        frames.append({'index':index,'size':list(image.size),'nativeOffset':frame['frameOffset'],
                       'repeatOf':aliases.setdefault(frame['encodedPixelSha256'],index),
                       'nativeAlphaHistogram':{str(value): count for value,count in enumerate(hist) if value and count}})
        headers.append({'offset':cursor,'hex':raw[cursor:start].hex()})
        cursor = start + span
    if cursor != len(raw):
        raise ValueError('Unexpected data at the end of the native Windfire bank')
    original = next(x for x in M['load'](S['ART'])['items'] if x['itemId'] == 1008)
    source = {'schemaVersion':1,'itemId':1008,'nativePath':TARGET,'originalArt':{key:original[key] for key in ('file','sha256')},
              'clientExeSha256':client_sha,'sourceSha256':M['hash_bytes'](raw),'sourceLength':len(raw),
              'nativeHeaderChunks':headers,'frames':frames}
    return source, raw, info


def paint(base, row):
    width,height = row['size']
    direction,phase = divmod(row['repeatOf'],6)
    image = Image.new('RGBA',(width,height))
    turned = base.convert('RGBa').rotate((0,90,180,270)[direction] + 11 * min(phase,2),
                                         resample=Image.Resampling.BICUBIC,expand=True)
    side = (25,28,28,25,25)[phase]
    turned = turned.resize((side,side),Image.Resampling.LANCZOS).convert('RGBA')
    image.alpha_composite(turned,((width-side)//2,(height-side)//2))
    draw = ImageDraw.Draw(image)
    dx,dy = ((1,0),(0,-1),(-1,0),(0,1))[direction]
    cx,cy = width//2,height//2
    if phase in (1,2):
        # Embers trail the rotating hub while the registered native windows open outward.
        rear = (cx - dx * 12, cy - dy * 12)
        for i in range(3):
            x,y = rear[0] + dy * (3+2*i) + dx*i, rear[1] - dx*(3+2*i) + dy*i
            if 0 <= x < width and 0 <= y < height:
                draw.point((x,y),fill=(255,193+19*i,113+16*i,155-i*34))
    accents = [(0,cy),(cx,0),(width-1,cy),(cx,height-1)]
    for point in accents:
        draw.point(point,fill=(249,175,76,74))

    hist = {int(value): count for value,count in row['nativeAlphaHistogram'].items()}
    strengths = []
    for y in range(height):
        for x in range(width):
            pixel = image.getpixel((x,y))
            weight = pixel[3]
            if weight and (x,y) not in accents:
                strengths.append((weight, -((x-cx)**2+(y-cy)**2),y,x,pixel[:3]))
    strengths.sort(reverse=True)
    selected = strengths[:sum(hist.values())-len(accents)]
    if len(selected)+len(accents) != sum(hist.values()):
        raise ValueError(f'Artwork does not fill registered alpha coverage at {row["index"]}')
    colors = [(x,y,rgb) for _,_,y,x,rgb in selected] + [(x,y,(249,175,76)) for x,y in accents]
    steps = [value for value,count in sorted(hist.items(),reverse=True) for _ in range(count)]
    result = Image.new('RGBA',image.size)
    for (x,y,rgb),alpha in zip(colors,steps,strict=True):
        result.putpixel((x,y),(*rgb,alpha))
    return result


def make(source, check):
    stack = bytearray(source['sourceLength'])
    for row in source['nativeHeaderChunks']:
        data = bytes.fromhex(row['hex'])
        stack[row['offset']:row['offset']+len(data)] = data
    with Image.open(M['checked'](source['originalArt'])) as picture:
        icon = picture.convert('RGBA').crop((23,14,172,155))
    own = {}
    for row in source['frames']:
        index, root = row['index'], row['repeatOf']
        own[index] = paint(icon,row) if root == index else own[root]
    packed, existing, decoded = CODEC['replace_frames'](bytes(stack),own)
    metadata, _ = CODEC['inspect_native'](packed,metadata_only=True)
    if IO['framing'](packed,metadata['frames']) != IO['framing'](bytes(stack),existing['frames']):
        raise ValueError('Original native non-pixel bytes changed')
    board = Image.new('RGB',(636,388),'#243c32')
    backdrop, aliases, frames = ImageDraw.Draw(board), {}, []
    for row, info, (_,image) in zip(source['frames'],metadata['frames'],decoded,strict=True):
        index = info['index']
        alpha = image.getchannel('A')
        hist = {str(value):count for value,count in enumerate(alpha.histogram()) if value and count}
        repeat = aliases.setdefault(info['encodedPixelSha256'],index)
        if hist != row['nativeAlphaHistogram'] or repeat != row['repeatOf'] or list(info['frameOffset']) != row['nativeOffset']:
            raise ValueError(f'Windfire alpha, repeat or geometry differs at {index}: {hist}, repeat of {repeat}, offset {info["frameOffset"]}')
        frames.append({'index':index,**M['persist_png'](HERE/'frames'/f'{index:02}.png',image,check)})
        direction,phase = divmod(index,6)
        x,y = 12 + 104 * phase, 8 + 96 * direction
        field = Image.new('RGBA',(40,40),'#425548' if phase % 2 == 0 else '#695837')
        field.alpha_composite(image,tuple(info['frameOffset']))
        board.paste(field.resize((80,80),Image.Resampling.NEAREST).convert('RGB'),(x,y))
        backdrop.text((x+3,y+82),f'{direction+1}  /  {phase+1}',fill='#f1d698')
    art = {**M['persist'](HERE/Path(TARGET).name,packed,check),'nativePath':TARGET,'sourceSha256':source['sourceSha256'],
           'sourcePacked':False,'sourceLoose':True,'frames':frames}
    contact = M['persist_png'](HERE/'native-contact.png',board,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](SOURCE),
                       'review':contact,'items':[art],'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    return art


def verify_client(client, source, art):
    checksum = M['hash_bytes']((client/TARGET).read_bytes())
    if (M['hash_bytes']((client/'Client.exe').read_bytes()) != source['clientExeSha256']
            or checksum not in (art['sourceSha256'],art['sha256'])):
        raise ValueError('Unexpected active Windfire source')
    data = client / 'data'
    index = S['READER'].parse_index((data/'object.idx').read_bytes(),(data/'object.pkg').stat().st_size)['entries']
    if any(row['path'].replace('\\','/').lower()==TARGET for row in index):
        raise ValueError('The loose Windfire wheel is shadowed by a packed path')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    if args.capture or args.verify_source:
        source, _, metadata = frozen_source()
        M['persist_json'](SOURCE,source,args.check or args.verify_source)
    source = M['load'](SOURCE)
    art = make(source,args.check)
    if args.capture or args.verify_source:
        contract = M['persist_json'](OUT/'source-contract.json',{'schemaVersion':1,
                     'sourceArchiveSha256':S['ARCHIVE_SHA'],'items':[{'nativePath':TARGET,'sourcePacked':False,
                     'sourceLoose':True,'sourceSha256':source['sourceSha256'],'metadata':metadata}]},args.check)
        M['persist_json'](OUT/'manifest.json',{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                          'items':[art]},args.check)
    if args.verify_client:
        verify_client(args.verify_client,source,art)
    print('Verified Windfire: 4 directions, 24 native frames and the registered per-frame alpha envelopes.')


if __name__ == '__main__':
    main()
