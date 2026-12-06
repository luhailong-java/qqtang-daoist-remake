"""Fit six owned mask designs to their explicitly registered native wear slots."""

import argparse
from math import cos, pi
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE=Path(__file__).resolve().parent
SHARED=runpy.run_path(str(HERE.parent/'spring-native-crane-orchid-wings-v1/prepare.py'))
M,CODEC,SOURCE=SHARED['MOTION'],SHARED['CODEC'],SHARED['SOURCE']
ROOT,READER=M['ROOT'],M['READER']
GEOMETRY=HERE/'source-geometry.json'
ART=ROOT/'assets/items/mouth-adornments/cloud-masquerade-a/art.json'
ROUTE=ROOT/'assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/mouth-consumer-evidence-20261130.json'
IDENTITIES={1230:('紫羽云纹假面','left'),1232:('素瓷斗阵面','right'),1233:('朱羽戏面','left'),
            1234:('云纹金礼面','left'),1306:('月兔灯会面','left'),1307:('青玉仙子面','left')}


def coverage(picture):
    return M['coverage'](picture.getchannel('A'))


def center(raw):
    mask=raw.getchannel('A')
    w,h=mask.size
    points={(x,y) for y in range(h) for x in range(w) if mask.getpixel((x,y))>=8}
    largest=set()
    while points:
        component={points.pop()}
        pending=list(component)
        while pending:
            x,y=pending.pop()
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    other=x+dx,y+dy
                    if other in points:
                        points.remove(other)
                        component.add(other)
                        pending.append(other)
        if len(component)>len(largest):
            largest=component
    xs,ys=zip(*largest)
    return min(xs),min(ys),max(xs)+1,max(ys)+1


def capture():
    catalog={r['item_id']:r for r in M['load'](SHARED['CATALOG'])['items']}
    own={r['itemId']:r for r in M['load'](ART)['items']}
    layers=M['load'](ROUTE)
    numbers={catalog[i]['resource_id'] for i in IDENTITIES}
    for row in layers['catalogEvidence']:
        if not numbers <= (set(row['maskResourceNumbers'])|set(row['mouthResourceNumbers'])):
            raise ValueError('The fixed mask taxonomy cannot prove these wear resource numbers')
    order=layers['generalLayerOrder']
    masks=[]
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        if M['hash_bytes'](archive.read(order['archiveMember']))!=order['sourceSha256']:
            raise ValueError('Fixed original mouth standing/walking draw order changed')
        for ident,(label,profile) in IDENTITIES.items():
            item=catalog[ident]
            resource=item['resource_id']
            paths=[f'object/mouth/mouth{resource}_{state}.img' for state in ('stand','walk')]
            if item['category']!='mouth' or not set(paths)<=set(item['installed_files']):
                raise ValueError(f'Original wearable registry changed at {ident}')
            source,walk=(archive.read(SHARED['ARCHIVE_PREFIX']+path) for path in paths)
            if source!=walk:
                raise ValueError(f'Registration cannot reuse one payload at {ident}')
            meta,_=CODEC['inspect_native'](source,metadata_only=True)
            if (len(meta['frames'])!=24 or meta['directions']!=4 or meta['declaredCanvas']!=[100,100]
                    or not meta['strictDeclaredStructureAccepted'] or meta['trailingByteLength']):
                raise ValueError(f'Expected exactly 24 declared four-direction original positions at {ident}')
            cursor=0
            headers,frames=[],[]
            saved,images={},{}
            for frame in meta['frames']:
                idx=frame['index']
                if frame['empty'] or frame['pixelMode']!=3:
                    raise ValueError(f'Unexpected native mask mode at {ident}/{idx}')
                start=frame['pixelDataOffset']
                headers.append({'offset':cursor,'hex':source[cursor:start].hex()})
                cursor=start+frame['pixelByteLength']
                image=CODEC['decode_native_frame'](source,frame)
                images[idx]=image
                digest=M['hash_bytes'](image.tobytes())
                entry={'index':idx,'canonical':saved.setdefault(digest,idx),'offset':frame['frameOffset'],
                       'size':list(image.size),'alpha':coverage(image)}
                if ident==1234 and idx%2 and idx//6!=2:
                    box=center(image)
                    if idx==5:
                        # At this phase the left sparkle touches the mask. Fit the body only past its bright cross.
                        box=(9,5,42,52)
                    body=image.crop(box)
                    entry.update({'bodyBox':list(box),'bodyAlpha':coverage(body)})
                frames.append(entry)
            if cursor!=len(source):
                raise ValueError('Last original mask position does not end at the file boundary')
            mirrors=[]
            for idx in range(6):
                left,right=frames[idx]['canonical'],frames[idx+12]['canonical']
                pair=[left,right]
                if images[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=images[right].tobytes():
                    raise ValueError(f'Native side mirror contract changed at {ident}/{idx}')
                if pair not in mirrors:
                    mirrors.append(pair)
            original=own[ident]
            native_art={'file':original['file'],'sha256':original['sha256']}
            master=M['checked'](native_art)
            trace=M['evidence'](master.with_suffix('.png.provenance.json'))
            masks.append({'itemId':ident,'resourceId':resource,'label':label,'profileCrop':profile,
                          'nativePaths':paths,'sourceSha256':M['hash_bytes'](source),'sourceLength':len(source),
                          'headers':headers,'sourceMirroredPairs':mirrors,'frames':frames,
                          'originalArtwork':native_art,'originalProvenance':trace})
    return {'schemaVersion':1,'items':masks,'nativeMaskRouting':M['evidence'](ROUTE),
            'nativeMouthDrawOrder':order}


def alpha_difference(original,actual):
    return (max(abs(a-b) for first,second in zip(original,actual,strict=True)
                for a,b in zip(first['box'],second['box'],strict=True)),
            max(abs(y['pixels']/x['pixels']-1) for x,y in zip(original,actual,strict=True)))


def fit(pose, frame):
    try:
        return SHARED['fit'](pose,frame,1)
    except ValueError:
        # Fine scrollwork may need a slightly crisper matte to fit a small native pose.
        w,h=frame['size']
        high=pose.convert('RGBa').resize((w*4,h*4),Image.Resampling.LANCZOS).convert('RGBA')
        original=high.getchannel('A')
        for radius in (0,1,2,3,4):
            paint=high.copy()
            if radius:
                paint.putalpha(original.filter(ImageFilter.MinFilter(1+2*radius)))
            reduced=paint.convert('RGBa').resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
            for floor in (24,32,40,48,56,64,72):
                candidate=reduced.copy()
                matte=reduced.getchannel('A').point(lambda v: v if v>=floor else 0)
                reported=M['coverage'](matte.point(M['ALPHA_LUT']))
                if any(not row['box'] for row in reported):
                    continue
                edge,area=alpha_difference(frame['alpha'],reported)
                if edge<=1 and area<=.12:
                    candidate.putalpha(matte)
                    return candidate,{'rimAdjustmentQuarterPixels':-radius,'matteFloor':floor}
        raise


def trim(paint):
    crop=paint.getchannel('A').point(lambda alpha:255 if alpha>24 else 0).getbbox()
    if not crop:
        raise ValueError('Empty original mask artwork')
    result=paint.crop(crop)
    result.putalpha(result.getchannel('A').point(lambda alpha:alpha if alpha>=18 else 0))
    return result


def local_lighting(picture,index):
    output=picture.copy()
    sign,slope=((0,0),(1,1),(-1,1),(1,-1),(2,-1),(-2,-1))[index%6]
    back=int(index//6==3)
    pixels=output.load()
    w,h=output.size
    for y in range(h):
        for x in range(w):
            r,g,b,a=pixels[x,y]
            if not a:
                continue
            shade=round(8*sign*cos(pi*(x/w+y/h*slope))) - back*9
            pixels[x,y]=(max(0,min(255,r+shade)),max(0,min(255,g+shade)),max(0,min(255,b+shade)),a)
    return output


def glint(picture,x,y,size,color):
    pixels=picture.load()
    for dx,dy,brightness in [(0,0,255),(-1,0,240),(1,0,240),(0,-1,240),(0,1,240),
                            (-2,0,120),(2,0,120),(0,-2,120),(0,2,120)]:
        if max(abs(dx),abs(dy))<=size and 0<=x+dx<picture.width and 0<=y+dy<picture.height:
            old=pixels[x+dx,y+dy]
            if old[3]<brightness:
                pixels[x+dx,y+dy]=(*color,brightness)


def sparkle_layer(picture,index):
    w,h=picture.size
    if index<6:
        if index==5:
            points=((6,h//2,2),(int(.67*w),3,2),(0,h//2,0),(w-1,h//2,0),(w//2,0,0))
        else:
            points=((6,int(.64*h),2),(w//2,h-5,2),(0,int(.63*h),0),(w-1,int(.68*h),0),(w//2,h-1,0))
    else:
        points=((w//2,1,1),(0,int(.69*h),0),(w-1,int(.49*h),0),
                (5,int(.79*h),1),(w-8,int(.88*h),0))
    for j,(x,y,r) in enumerate(points):
        color=(255,238,168) if (index+j)%3 else (255,213,125)
        glint(picture,x,y,r,color)


def constrain_composite_matte(picture, frame):
    for floor in (0,24,32,40,48,56,64):
        current = picture.copy()
        matte = picture.getchannel('A').point(lambda a: a if a>=floor else 0)
        metrics = M['coverage'](matte.point(M['ALPHA_LUT']))
        bounds,area = alpha_difference(frame['alpha'],metrics)
        if bounds<=1 and area<=.12:
            current.putalpha(matte)
            return current,floor
    raise ValueError(f'Authored reflection and glow do not fit at {frame["index"]}')


def artwork(entry):
    M['checked'](entry['originalProvenance'])
    with Image.open(M['checked'](entry['originalArtwork'])) as source:
        front=trim(source.convert('RGBA'))
    profile=entry['profileCrop']
    width,height=front.size
    # Centerline stays within the crop, allowing the nasal edge to remain recognizable after fitting.
    crop=(0,0,round(width*.55),height) if profile=='left' else (round(width*.45),0,width,height)
    return front,trim(front.crop(crop))


def render_mask(entry, check):
    ident=entry['itemId']
    front,profile=artwork(entry)
    mirror={right:left for left,right in entry['sourceMirroredPairs']}
    bitmaps,edits={},{}
    for frame in entry['frames']:
        index=frame['index']
        if frame['canonical']!=index:
            continue
        if index in mirror:
            base=mirror[index]
            bitmaps[index]=bitmaps[base].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            edits[index]={**edits[base],'mirroredFrom':base}
            continue
        body=frame.get('bodyBox')
        if body:
            x,y,right,bottom=body
            target={**frame,'size':[right-x,bottom-y],'alpha':frame['bodyAlpha']}
        else:
            target=frame
        mask,attrs=fit(profile if index<6 else front,target)
        mask=local_lighting(mask,index)
        if body:
            expanded=Image.new('RGBA',frame['size'])
            expanded.paste(mask,(body[0],body[1]))
            sparkle_layer(expanded,index)
            mask,glow_floor=constrain_composite_matte(expanded,frame)
            attrs={**attrs,'combinedMaskMatteFloor':glow_floor}
        bitmaps[index]=mask
        edits[index]=attrs
    empty=bytearray(entry['sourceLength'])
    for header in entry['headers']:
        payload=bytes.fromhex(header['hex'])
        start=header['offset']
        empty[start:start+len(payload)]=payload
    output,_,frames=CODEC['replace_frames'](bytes(empty),{r['index']:bitmaps[r['canonical']] for r in entry['frames']})
    if any(output[ptr['offset']:ptr['offset']+len(bytes.fromhex(ptr['hex']))].hex()!=ptr['hex'] for ptr in entry['headers']):
        raise ValueError(f'Non-pixel file structure changed at {ident}')
    folder=HERE/str(ident)
    binary=M['persist'](folder/f'mouth{entry["resourceId"]}.img',output,check)
    keys,readback,positions,metrics={}, {}, [], []
    for slot,image in frames:
        i=slot['index']
        row=entry['frames'][i]
        appearance=coverage(image)
        bbox,area=alpha_difference(row['alpha'],appearance)
        if bbox>1 or area>0.12:
            raise ValueError(f'{ident}/{i} decoded alpha differs: bounds {bbox} area {area:.5f}')
        klass=keys.setdefault(M['hash_bytes'](image.tobytes()),i)
        if klass!=row['canonical'] or slot['frameOffset']!=row['offset'] or list(image.size)!=row['size']:
            raise ValueError(f'Encoded alias or native window changed at {ident}/{i}')
        positions.append({'index':i,**M['persist_png'](folder/f'frame-{i:02}.png',image,check)})
        readback[i]=image
        metrics.append({'index':i,'alpha':appearance,'maximumAlphaBoundError':bbox,'maximumAlphaCoverageDifference':area,
                       **edits[klass]})
    for side,reflect in entry['sourceMirroredPairs']:
        if readback[side].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=readback[reflect].tobytes():
            raise ValueError(f'Encoded side reflections differ at {ident}/{side}/{reflect}')
    board=Image.new('RGBA',(648,432),'#283939')
    label=ImageDraw.Draw(board)
    for frame in entry['frames']:
        i=frame['index']
        x,y=(i%6)*108,(i//6)*108
        ox,oy=frame['offset']
        board.alpha_composite(readback[i],(x+4+ox,y+4+oy))
        label.text((x+6,y+3),str(i),fill='#f0dcb7')
    contact=M['persist_png'](folder/'native-contact.png',board,check)
    return ([{'nativePath':path,'sourceSha256':entry['sourceSha256'],**binary,'frames':positions}
             for path in entry['nativePaths']],{'itemId':ident,'frames':metrics,'actorCanvasContact':contact},readback)


def deliver(data,check):
    resources,evidence=[],[]
    board=Image.new('RGBA',(700,148*len(data['items'])),'#253532')
    draw=ImageDraw.Draw(board)
    for row,entry in enumerate(data['items']):
        items,proof,frames=render_mask(entry,check)
        resources.extend(items)
        evidence.append(proof)
        y0=row*148
        draw.text((10,y0+9),str(entry['itemId']),fill='#f0dcb7')
        for i,index in enumerate((0,6,12,18)):
            image=frames[index]
            x=(i+1)*145-80
            large=image.resize((image.width*2,image.height*2),Image.Resampling.NEAREST)
            board.alpha_composite(large,(x+(145-large.width)//2,y0+23))
    contact=M['persist_png'](HERE/'native-contact.png',board,check)
    manifest={'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),'items':resources,
              'nativeRuntimeVerified':False,'userVisualAccepted':False}
    M['persist_json'](HERE/'manifest.json',manifest,check)
    M['persist_json'](HERE/'render-evidence.json',{'schemaVersion':1,'contact':contact,'items':evidence},check)
    print(f'Verified {len(resources)} mouth equipment paths and {len(resources)*24} decoded native positions.')
    return manifest


def verify_live(data,manifest,client):
    order=data['nativeMouthDrawOrder']
    name=order['archiveMember'].removeprefix(SHARED['ARCHIVE_PREFIX'])
    if M['hash_bytes']((client/name).read_bytes())!=order['sourceSha256']:
        raise ValueError('Client draw order configuration changed')
    package=(client/'data/object.pkg').stat().st_size
    index=(client/'data/object.idx').read_bytes()
    packed={r['path'].replace('\\','/').lower() for r in READER.parse_index(index,package)['entries']}
    for candidate in manifest['items']:
        name=candidate['nativePath']
        if name in packed:
            raise ValueError(f'A packed record could shadow loose mouth equipment: {name}')
        digest=M['hash_bytes']((client/name).read_bytes())
        if digest not in (candidate['sourceSha256'],candidate['sha256']):
            raise ValueError(f'Unexpected active mouth equipment resource: {name}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args=parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data=M['load'](GEOMETRY)
    if args.verify_source and capture()!=data:
        raise ValueError('Original mouth equipment source contract changed')
    result=deliver(data,args.check)
    if args.verify_client:
        verify_live(data,result,args.verify_client)
