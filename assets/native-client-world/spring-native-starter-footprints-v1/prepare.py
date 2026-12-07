"""Author three registered travel trails with their exact native footprint fade banks."""

import argparse
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M = runpy.run_path(str(ROOT/'assets/maps/spring-native-production-motion-v1/prepare.py'))
CODEC, READER = M['CODEC'], M['READER']
SOURCE = HERE/'source-geometry.json'
ART = ROOT/'assets/items/footprints/art.json'
CATALOG = ROOT/'references/qqtang-item-data/catalog.json'
ARCHIVE = M['SOURCE']/'QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
SELECTED = {400: 1, 401: 2, 419: 4}
TRANSFORMS = (None, Image.Transpose.ROTATE_90, Image.Transpose.FLIP_LEFT_RIGHT, Image.Transpose.TRANSPOSE)
ART_DIRECTION = {
    400: {'crop':(125, 10, 198, 106), 'placed':(6, 2, 15, 14), 'leaf':'#89cbb1', 'glow':'#e6e3aa'},
    401: {'crop':(30, 14, 131, 104), 'placed':(5, 4, 24, 24), 'leaf':'#8dad81', 'glow':'#f0d396'},
    419: {'crop':(43, 13, 126, 91), 'placed':(4, 3, 24, 16), 'leaf':'#c98f47', 'glow':'#ffe3a7'},
}


def rotate(picture, direction):
    turn = TRANSFORMS[direction]
    return picture.copy() if turn is None else picture.transpose(turn)


def binary_mask(picture):
    return picture.getchannel('A').point(lambda alpha: 255 if alpha else 0)


def alpha_code(alpha):
    return (alpha * 32 + 127) // 255


def source_bank(data, resource):
    meta, _ = CODEC['inspect_native'](data, metadata_only=True)
    if (meta['version'], meta['frameCount'], meta['directions'], meta['declaredCanvas']) != (65536, 20, 4, [40, 40]):
        raise ValueError(f'Unexpected footprint bank declaration at {resource}')
    if not meta['strictDeclaredStructureAccepted'] or meta['trailingByteLength']:
        raise ValueError(f'Unexpected footprint bank boundary at {resource}')
    images, frames, headers, seen = [], [], [], {}
    cursor = 0
    for f in meta['frames']:
        i, start = f['index'], f['pixelDataOffset']
        if f['empty'] or f['pixelMode'] != 3:
            raise ValueError(f'Unexpected registered footprint frame mode at {resource}/{i}')
        image = CODEC['decode_native_frame'](data,f)
        matte = image.getchannel('A')
        occupied = binary_mask(image)
        values = [i for i, count in enumerate(matte.histogram()) if count]
        if len(values)!=2 or values[0]!=0 or values[1]<32 or occupied.getbbox()!=(0,0,*image.size):
            raise ValueError(f'Expected one visible alpha plateau in every footprint phase at {resource}/{i}')
        direction, phase = divmod(i,5)
        if images and rotate(binary_mask(images[0]),direction).tobytes()!=occupied.tobytes():
            raise ValueError(f'Unexpected registered directional transform at {resource}/{i}')
        images.append(image)
        headers.append({'offset':cursor,'hex':data[cursor:start].hex()})
        cursor = start + f['pixelByteLength']
        key = (image.size,M['hash_bytes'](image.tobytes()))
        frames.append({'index':i,'directionSlot':direction,'phase':phase,'canonical':seen.setdefault(key,i),
                       'offset':f['frameOffset'],'size':list(image.size),'alphaCode':alpha_code(values[1]),
                       'visiblePixels':sum(matte.histogram()[1:]),'bounds':list(occupied.getbbox())})
    if cursor != len(data):
        raise ValueError('Footprint source frame bytes do not end at EOF')
    return {'sourceSha256':M['hash_bytes'](data),'sourceLength':len(data),'headerChunks':headers,'frames':frames}


def capture():
    with ARCHIVE.open('rb') as stream:
        if file_digest(stream,'sha256').hexdigest()!=ARCHIVE_SHA:
            raise ValueError('Fixed native archive changed')
    catalog = M['load'](CATALOG)
    rows = {r['item_id']:r for r in catalog['items']}
    artwork = {r['itemId']:r for r in M['load'](ART)['items']}
    items=[]
    with ZipFile(ARCHIVE) as archive:
        registered = archive.read(catalog['sourceMember'])
        if M['hash_bytes'](registered)!=catalog['sourceMemberSha256']:
            raise ValueError('Fixed footprint item registry changed')
        exe = archive.read(PREFIX+'Client.exe')
        literals=((3771680,b'footprint\0'),(4039648,b'footprint\0'),(4038640,b'.?AVCFootPrintAdapter@@\0'))
        if any(exe[offset:offset+len(token)]!=token for offset,token in literals):
            raise ValueError('Fixed native footprint adapter evidence changed')
        idx=archive.read(PREFIX+'data/object.idx')
        size=archive.getinfo(PREFIX+'data/object.pkg').file_size
        packed={row['path'].replace('\\','/').casefold() for row in READER.parse_index(idx,size)['entries']}
        for item,resource in SELECTED.items():
            row=rows[item]
            native=f'object/footprint/footprint{resource}_stand.img'
            icon=artwork[item]
            art={key:icon[key] for key in ('file','sha256')}
            if (row['category'],row['resource_id'])!=('footprint',resource) or native not in row['installed_files'] or native in packed:
                raise ValueError(f'Native footprint item registration changed at {item}')
            M['checked'](art)
            items.append({'itemId':item,'resourceId':resource,'label':icon['projectDisplayName'],'nativePath':native,
                          'artwork':art,**source_bank(archive.read(PREFIX+native),resource)})
    return {'schemaVersion':1,'fixedArchiveSha256':ARCHIVE_SHA,
            'nativeItemRegistration':{'archiveMember':catalog['sourceMember'],'sha256':catalog['sourceMemberSha256']},
            'clientAdapterEvidence':{'clientExeSha256':M['hash_bytes'](exe),'literalOffsets':[offset for offset,_ in literals]},
            'directionTransforms':['identity','rotate90','flip-left-right','transpose'], 'items':items}


def authored_stamp(entry):
    item = entry['itemId']
    spec=ART_DIRECTION[item]
    first=entry['frames'][0]
    w,h=first['size']
    l,t,r,b=spec['placed']
    with Image.open(M['checked'](entry['artwork'])) as picture:
        glyph=picture.convert('RGBA').crop(spec['crop'])
    own=Image.new('RGBA',(w,h))
    own.alpha_composite(glyph.convert('RGBa').resize((r-l,b-t),Image.Resampling.LANCZOS).convert('RGBA'),(l,t))
    brush=ImageDraw.Draw(own)
    # Detached accents are intentional short leaf strokes and four-point glints in the original palette.
    accents=[((0,h-5),(1,h-5),(2,h-6)),((w-5,0),(w-4,1),(w-4,2)),
             ((w-1,3),(w-2,4),(w-3,4)),((max(2,w//4),h-1),(max(2,w//4)+1,h-2))]
    mandatory=set()
    for i, stroke in enumerate(accents):
        for j, point in enumerate(stroke):
            brush.point(point,fill=spec['glow'] if (i+j)%3==1 else spec['leaf'])
            mandatory.add(point)
    eligible = [(own.getpixel((x,y))[3], y,x) for y in range(h) for x in range(w)
                if (x,y) not in mandatory and own.getpixel((x,y))[3]>12]
    eligible.sort(reverse=True)
    mass=first['visiblePixels']
    if len(eligible)+len(mandatory)<mass:
        raise ValueError(f'Original glyph cannot fill the authored coverage at {item}: {len(eligible)+len(mandatory)} vs {mass}')
    chosen=mandatory|{(x,y) for _,y,x in eligible[:mass-len(mandatory)]}
    output=Image.new('RGBA',(w,h))
    for point in chosen:
        output.putpixel(point,(*own.getpixel(point)[:3],255))
    return output


def render(entry,check):
    base=authored_stamp(entry)
    blank=bytearray(entry['sourceLength'])
    for chunk in entry['headerChunks']:
        part=bytes.fromhex(chunk['hex']); start=chunk['offset']
        blank[start:start+len(part)]=part
    replacements={}
    for row in entry['frames']:
        frame=rotate(base,row['directionSlot'])
        opacity=(row['alphaCode']*255+16)//32
        frame.putalpha(frame.getchannel('A').point(lambda alpha: opacity if alpha else 0))
        replacements[row['index']]=frame
    output,_,decoded=CODEC['replace_frames'](bytes(blank),replacements)
    for chunk in entry['headerChunks']:
        part=bytes.fromhex(chunk['hex']); start=chunk['offset']
        if output[start:start+len(part)]!=part:
            raise ValueError('Non-pixel bytes changed in footprint output')
    folder=HERE/str(entry['itemId'])
    frames,seen,readback=[],{},[]
    for row,(slot,picture) in zip(entry['frames'],decoded,strict=True):
        i=row['index']; key=(picture.size,M['hash_bytes'](picture.tobytes()))
        matte=binary_mask(picture)
        if (list(picture.size)!=row['size'] or slot['frameOffset']!=row['offset'] or slot['index']!=i
                or seen.setdefault(key,i)!=row['canonical'] or list(matte.getbbox())!=row['bounds']
                or matte.histogram()[255]!=row['visiblePixels'] or
                alpha_code(picture.getchannel('A').getextrema()[1])!=row['alphaCode']):
            raise ValueError(f'Changed native envelope, original alias or fade at {entry["itemId"]}/{i}')
        frames.append({'index':i,**M['persist_png'](folder/f'frame-{i:02}.png',picture,check)})
        readback.append(picture)
    native_name=entry['nativePath'].rsplit('/',1)[1]
    art=M['persist'](folder/native_name,output,check)
    return {'nativePath':entry['nativePath'],'sourceSha256':entry['sourceSha256'],'sourcePacked':False,
            'sourceLoose':True,**art,'frames':frames},readback


def deliver(source,check):
    items, previews=[],[]
    sheet=Image.new('RGBA',(700,820),'#233a31')
    labels=ImageDraw.Draw(sheet)
    for row,entry in enumerate(source['items']):
        resource, readback=render(entry,check)
        items.append(resource)
        previews.append((entry,readback))
        y0=row*270
        labels.text((13,y0+7),str(entry['itemId']),fill='#f6e4ac')
        for i,picture in enumerate(readback):
            pose=entry['frames'][i]
            tile=Image.new('RGBA',(40,40),'#3e5848' if i//5%2==0 else '#706144')
            tile.alpha_composite(picture,tuple(pose['offset']))
            zoom=tile.resize((60,60),Image.Resampling.NEAREST)
            x,y=18+i%5*68,y0+23+i//5*60
            sheet.alpha_composite(zoom,(x,y))
        for d,index in enumerate((0,5,10,19 if entry['itemId']==419 else 15)):
            picture=readback[index]
            cell=Image.new('RGBA',(40,40),'#3e5848')
            cell.alpha_composite(picture,tuple(entry['frames'][index]['offset']))
            sheet.alpha_composite(cell.resize((110,110),Image.Resampling.NEAREST),(390+d%2*118,y0+20+d//2*116))
    review=M['persist_png'](HERE/'native-contact.png',sheet,check)
    animated=fade_preview(previews,check)
    manifest={'schemaVersion':1,'sourceGeometry':M['evidence'](SOURCE),'review':review,'items':items,
              'sampleCadencePreview':animated,
              'nativeRuntimeVerified':False,'userVisualAccepted':False}
    M['persist_json'](HERE/'manifest.json',manifest,check)
    print(f'Verified {len(items)} original footprint graphics and {sum(len(row["frames"]) for row in items)} native positions.')
    return items


def fade_preview(previews,check):
    samples=[]
    duration=[110]*5
    for phase in range(5):
        board=Image.new('RGBA',(368,300),'#233a31')
        labels=ImageDraw.Draw(board)
        for row,(entry,images) in enumerate(previews):
            y=12+row*96
            labels.text((12,y),f'{entry["itemId"]}   {phase+1}/5',fill='#f6e4ac')
            for direction in range(4):
                slot=direction*5+phase
                tile=Image.new('RGBA',(40,40),'#3e5848' if direction%2==0 else '#706144')
                tile.alpha_composite(images[slot],tuple(entry['frames'][slot]['offset']))
                board.alpha_composite(tile.resize((68,68),Image.Resampling.NEAREST),(15+direction*86,y+15))
        samples.append(board)
    output=BytesIO()
    samples[0].save(output,'PNG',save_all=True,append_images=samples[1:],duration=duration,loop=0,
                    optimize=True,disposal=0,blend=0)
    image_bytes=output.getvalue()
    with Image.open(BytesIO(image_bytes)) as restored:
        if restored.n_frames!=len(samples) or restored.info['loop']!=0:
            raise ValueError('Footprint phase preview did not encode all positions')
        for phase,expected in enumerate(samples):
            restored.seek(phase)
            if restored.convert('RGBA').tobytes()!=expected.tobytes() or restored.info['duration']!=duration[phase]:
                raise ValueError(f'Footprint preview timing or pixels changed at phase {phase}')
    return {**M['persist'](HERE/'fade-preview.apng',image_bytes,check),'sampleDurationMs':duration}


def verify_client(source,items,client):
    if M['hash_bytes']((client/'Client.exe').read_bytes())!=source['clientAdapterEvidence']['clientExeSha256']:
        raise ValueError('The active native footprint adapter differs')
    size=(client/'data/object.pkg').stat().st_size
    packed={row['path'].replace('\\','/').casefold() for row in READER.parse_index((client/'data/object.idx').read_bytes(),size)['entries']}
    for row in items:
        name=row['nativePath']; checksum=M['hash_bytes']((client/name).read_bytes())
        if name in packed or checksum not in (row['sourceSha256'],row['sha256']):
            raise ValueError(f'Active footprint path differs: {name}')
    print('Read-only verification matched all three exact native footprint registrations.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args=parser.parse_args()
    if args.capture or args.verify_source:
        M['persist_json'](SOURCE,capture(),args.check or args.verify_source)
    source=M['load'](SOURCE)
    result=deliver(source,args.check or args.verify_source or args.verify_client is not None)
    if args.verify_client:
        verify_client(source,result,args.verify_client)
