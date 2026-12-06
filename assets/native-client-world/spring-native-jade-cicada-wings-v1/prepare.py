"""Project the original jade cicada inventory painting into its native transparent wing sequence."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
WING = runpy.run_path(str(HERE.parent/'spring-native-crane-orchid-wings-v1/prepare.py'))
M, ROOT, CODEC = (WING[name] for name in ('MOTION','ROOT','CODEC'))
SOURCE = WING['SOURCE']
PREFIX = WING['ARCHIVE_PREFIX']
ART = ROOT/'assets/items/wing-adornments/spirit-wings-a/133-jade-cicada-wings.png'
GEOMETRY = HERE/'source-geometry.json'
PATHS = [f'object/fpack/fpack15_{activity}.img' for activity in ('stand','walk')]
SIDES = ((0,12),(1,13),(2,14))
PATTERN = ((0, 8, 2,10),(12,4,14,6),(3,11,1,9),(15,7,13,5))


def capture():
    catalog=M['load'](WING['CATALOG'])['items']
    item,=[row for row in catalog if row['item_id']==133]
    if (item['category'],item['resource_id']) != ('fpack',15) or not set(PATHS)<=set(item['installed_files']):
        raise ValueError('Source no longer binds the jade cicada to the exact fpack15 paths')
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        first,second=(archive.read(PREFIX+name) for name in PATHS)
        if first!=second:
            raise ValueError('Standing and walking source paths no longer share identical rasters')
    meta,_=CODEC['inspect_native'](first,metadata_only=True)
    if not meta['strictDeclaredStructureAccepted'] or meta['directions']!=4 or len(meta['frames'])!=24 or meta['trailingByteLength']:
        raise ValueError('Expected a strict four-direction wing container')
    headers,positions,frames,canonical=[],[],[],{}
    cursor=0
    for frame in meta['frames']:
        start=frame['pixelDataOffset']
        headers.append({'offset':cursor,'hex':first[cursor:start].hex()})
        cursor=start+frame['pixelByteLength']
        index=frame['index']
        img=CODEC['decode_native_frame'](first,frame)
        alpha=img.getchannel('A')
        if frame['empty'] or frame['pixelMode']!=3 or set(alpha.get_flattened_data())!={0,255}:
            raise ValueError('Native cicada opacity is no longer a binary openwork pattern')
        alias=canonical.setdefault(M['hash_bytes'](img.tobytes()),index)
        frames.append(img)
        positions.append({'index':index,'canonical':alias,'offset':frame['frameOffset'],'size':list(img.size),
                          'alpha':M['coverage'](alpha)})
    if sorted(canonical.values())!=[0,1,2,6,7,8,12,13,14] or cursor!=len(first):
        raise ValueError('Native wing phase aliases changed')
    for left,right in SIDES:
        if frames[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=frames[right].tobytes():
            raise ValueError('The two native side directions are no longer mirror images')
    return {'schemaVersion':1,'nativePaths':PATHS,'sourceSha256':M['hash_bytes'](first),
            'sourceLength':len(first),'headers':headers,'positions':positions,'mirrorPairs':[list(pair) for pair in SIDES],
            'actorCanvas':meta['declaredCanvas'],'inventoryArtwork':M['evidence'](ART),
            'inventoryProvenance':M['evidence'](ART.with_suffix('.png.provenance.json'))}


def openwork(paint, phase, population):
    width,height=paint.size
    pixels=paint.load()
    scores={}
    for y in range(height):
        for x in range(width):
            red,green,blue,alpha=pixels[x,y]
            if alpha<24:
                continue
            # Preserve the gold filigree and choose a regular subset of the painted membrane.
            gold=max(0,red-blue)
            lattice=PATTERN[y%4][x%4]
            flutter=(23*x+31*y+13*phase)%17 - (23*x+31*y)%17
            scores[x,y]=alpha/7+1.35*gold-3*lattice+flutter
    if len(scores)<population:
        raise ValueError('The original painting does not cover enough of its native wing window')
    boundary=set()
    for axis,edges in ((0,(0,width-1)),(1,(0,height-1))):
        for edge in edges:
            safe=[point for point in scores if abs(point[axis]-edge)<=1]
            if not safe:
                raise ValueError('The original wing lacks a native boundary')
            boundary.add(max(safe,key=scores.__getitem__))
    ranked=sorted((point for point in scores if point not in boundary),key=scores.__getitem__,reverse=True)
    selected=boundary.union(ranked[:population-len(boundary)])
    raster=Image.new('RGBA',(width,height))
    for point in selected:
        raster.putpixel(point,(*pixels[point][:3],255))
    return raster


def export(geometry, check):
    M['checked'](geometry['inventoryProvenance'])
    with Image.open(M['checked'](geometry['inventoryArtwork'])) as authored:
        left=authored.crop((0,0,authored.width//2,authored.height)).convert('RGBA')
        alpha=left.getchannel('A').point(lambda value:255 if value>=24 else 0)
        size=tuple(geometry['positions'][0]['size'])
        paint=left.crop(alpha.getbbox()).convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
    width,height=size
    authored={}
    for phase,(l,r) in enumerate(geometry['mirrorPairs']):
        side=openwork(paint,phase,geometry['positions'][l]['alpha'][0]['pixels'])
        reflected=side.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        right_width,right_height=geometry['positions'][phase+6]['size']
        whole=Image.new('RGBA',(right_width,right_height))
        whole.paste(side,(0,0))
        whole.paste(reflected,(right_width-width,0))
        authored.update({l:side,r:reflected,phase+6:whole})
    template=bytearray(geometry['sourceLength'])
    for header in geometry['headers']:
        content=bytes.fromhex(header['hex'])
        start=header['offset']
        template[start:start+len(content)]=content
    pictures={row['index']:authored[row['canonical']] for row in geometry['positions']}
    raw, _, decoded=CODEC['replace_frames'](bytes(template),pictures)
    folder=HERE/'cicada'
    output=M['persist'](folder/'fpack15.img',raw,check)
    frames=[]
    classes={}
    contact=Image.new('RGB',(648,432),'#2a413a')
    labels=ImageDraw.Draw(contact)
    for frame,image in decoded:
        i=frame['index']
        source=geometry['positions'][i]
        alpha=M['coverage'](image.getchannel('A'))
        bounds=max(abs(a-b) for old,new in zip(source['alpha'],alpha,strict=True) for a,b in zip(old['box'],new['box'],strict=True))
        digest=M['hash_bytes'](image.tobytes())
        if (classes.setdefault(digest,source['canonical'])!=source['canonical'] or bounds>1 or
                [x['pixels'] for x in alpha]!=[x['pixels'] for x in source['alpha']] or frame['frameOffset']!=source['offset']):
            raise ValueError(f'Cicada openwork, original raster aliases or signed offset differ at frame {i}')
        frames.append({'index':i,**M['persist_png'](folder/f'frame-{i:02}.png',image,check)})
        x,y=i%6*108,i//6*108
        ox,oy=source['offset']
        contact.paste(image,(x+4+ox,y+4+oy),image)
        labels.text((x+4,y+4),str(i),fill='#ebdec3')
    for header in geometry['headers']:
        start=header['offset']
        content=bytes.fromhex(header['hex'])
        if raw[start:start+len(content)]!=content:
            raise ValueError('An original native framing byte changed')
    if len(classes)!=9:
        raise ValueError('The standing and moving wing cycles need nine distinct native frame rasters')
    preview=M['persist_png'](HERE/'native-contact.png',contact,check)
    manifest={'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),'preview':preview,
               'items':[{'nativePath':path,'sourceSha256':geometry['sourceSha256'],**output,'frames':frames} for path in PATHS]}
    M['persist_json'](HERE/'manifest.json',manifest,check)
    print('Verified original cicada wings in 48 native standing and walking positions, with exact openwork alpha coverage.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    args=parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data=M['load'](GEOMETRY)
    if args.verify_source and capture()!=data:
        raise ValueError('Pinned cicada equipment registration changed')
    export(data,args.check)
