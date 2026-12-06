"""Register five original rail beds against the observed mine track topology."""

import argparse
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
G = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
M, CODEC, READER = G['MOTION'], G['CODEC'], G['READER']
LAYOUT = G['MAPS'] / 'mine20_4.json'
NATIVE_MAP = 'map/mine20_4.map'
GEOMETRY = HERE / 'source-geometry.json'
FLOOR = HERE.parent / 'spring-native-shared-floor-completion-v1/4003/native-00.png'
TRACK = {4001: 'NS', 4002: 'NE', 4009: 'NW', 4010: 'SW', 4011: 'SE'}
SIDES = 'NESW'
OPPOSITE = dict(zip(SIDES, 'SWNE', strict=True))
VECTORS = {'N': (0,-1), 'E': (1,0), 'S': (0,1), 'W': (-1,0)}


def position(side, offset, depth=0):
    return {'N': (offset, depth), 'E': (39-depth, offset),
            'S': (offset, 39-depth), 'W': (depth, offset)}[side]


def source_ports(image):
    pixels = image.load()
    ports = set()
    for side in SIDES:
        samples = [pixels[position(side, offset)][:3] for offset in range(40)]
        silver = [max(sample)-min(sample)<42 and sum(sample)>350 for sample in samples]
        if sum(silver[:20]) >= 6 and sum(silver[20:]) >= 6:
            ports.add(side)
    return ports


def capture():
    catalog = G['catalog']()
    index = (G['SOURCE'] / 'object.idx').read_bytes()
    package = (G['SOURCE'] / 'object.pkg').read_bytes()
    slots = READER.parse_index(index, len(package))['entries']
    layout = M['load'](LAYOUT)
    layer, = [entry for entry in layout['layers'] if entry['index'] == 2]
    cells = layer['values']
    width, height = (layout['header'][axis] for axis in ('width', 'height'))
    if set(cells) != set(TRACK) | {4003} or len(cells) != width * height:
        raise ValueError('Unexpected mine track or floor elements')
    if any(value in TRACK or -value in TRACK for other in layout['layers']
           if other['index'] != 2 for value in other['values']):
        raise ValueError('The track elements must remain exclusive to terrain layer 2')
    anchors, adjacencies, items = [], Counter(), []
    for j, value in enumerate(cells):
        if value not in TRACK:
            continue
        x,y = j%width, j//width
        anchors.append([value,x,y])
        for side,(dx,dy) in VECTORS.items():
            u,v=x+dx,y+dy
            if not (0<=u<width and 0<=v<height):
                continue
            other=cells[v*width+u]
            through=side in TRACK[value]
            if through != (OPPOSITE[side] in TRACK.get(other,'')):
                raise ValueError(f'Inconsistent rail connection at {(x,y)} on {side}')
            if side in 'ES' or other == 4003:
                adjacencies[value,side,other,through]+=1
    with ZipFile(G['SOURCE_ARCHIVE']) as archive:
        registry = archive.read(M['ARCHIVE_MEMBER'])
        native_sha=M['hash_bytes'](archive.read(G['MAP_PREFIX']+LAYOUT.stem+'.map'))
        if native_sha!=layout['source']['sha256']:
            raise ValueError('Pinned original mine map differs from its decoded layout')
    for ident, ports in TRACK.items():
        row=catalog[ident]
        if [use['file'] for use in row['usedByMaps']]!=[LAYOUT.stem+'.map']:
            raise ValueError('The track resource has different actual map usages')
        G['registry'](registry, ident)
        slot=slots[row['packageEntry']['ordinal']]
        raw, compressed=READER.unpack_resource(package, slot)
        meta,_=CODEC['inspect_native'](raw,metadata_only=True)
        frame,=meta['frames']
        image=CODEC['decode_native_frame'](raw,frame)
        if (G['key'](slot['path'])!=G['key'](row['candidatePath']) or
                M['hash_bytes'](raw)!=row['dimgSha256'] or compressed!=row['compressedStreamSha256'] or
                row['footprintCells']!=[1,1] or row['mapElemOffsetRaw']!=[0,0] or frame['frameOffset']!=[0,0] or
                frame['pixelMode']!=3 or frame['pixelDataOffset']!=68 or image.size!=(40,40) or
                image.getchannel('A').getextrema()!=(255,255) or source_ports(image)!=set(ports)):
            raise ValueError(f'The original native rail frame or connection ports differ at {ident}')
        own=row['runtimeOriginalArt']
        items.append({'elementId':ident,'nativePath':slot['path'].replace('\\','/'),
            'sourceSha256':row['dimgSha256'],'sourceLength':len(raw),'headerHex':raw[:68].hex(),
            'openTrackEdges':ports,'originalArtwork':{'file':own['file'],'sha256':own['sha256']},
            'originalProvenance':{'file':own['provenanceRecord'],'sha256':own['provenanceSha256']}})
    return {'schemaVersion':1,'sourceIndexSha256':M['hash_bytes'](index),'sourceRegistrySha256':M['hash_bytes'](registry),
            'floor':M['evidence'](FLOOR),'nativeMap':NATIVE_MAP,'nativeMapSha256':native_sha,
            'layout':M['evidence'](LAYOUT),'size':[width,height],'anchors':anchors,
            'adjacencies':[{'element':i,'side':s,'neighbor':n,'rail':r,'count':count}
                           for (i,s,n,r),count in sorted(adjacencies.items())],
            'items':items}


def art(row, floor):
    M['checked'](row['originalProvenance'])
    with Image.open(M['checked'](row['originalArtwork'])) as painting:
        if painting.mode!='RGBA' or painting.size!=(160,160):
            raise ValueError('Expected the registered original 4x rail painting')
        tile=painting.convert('RGBa').resize((40,40), Image.Resampling.LANCZOS).convert('RGBA')
    return Image.alpha_composite(floor,tile)


def rail_profile(straight):
    strip=straight.crop((0,6,40,7))
    profile=Image.new('RGBA',(40,1))
    # Both rails keep their registered center-lines with room for the two dark ballast margins.
    for start,stop,left,right in ((0,6,0,7),(6,13,7,13),(13,28,13,26),(28,35,26,32),(35,40,32,40)):
        profile.paste(strip.crop((left,0,right,1)).resize((stop-start,1),Image.Resampling.BICUBIC),(start,0))
    return [profile.getpixel((x,0)) for x in range(40)]


def register(picture, floor, rails, ident):
    # Leave the authored bends intact. Blend the RGB of the end strips over five pixels.
    result=picture.copy()
    p=picture.load()
    target=result.load()
    tile=floor.load()
    for y in range(40):
        for x in range(40):
            lateral={'N':(y,x),'E':(39-x,y),'S':(39-y,x),'W':(x,y)}
            side=min(SIDES,key=lambda direction:lateral[direction][0])
            depth,offset=lateral[side]
            if depth>=5:
                continue
            color=rails[offset] if side in TRACK[ident] else tile[position(OPPOSITE[side],offset)]
            weight=(5-depth)/5
            target[x,y]=tuple(round(a*(1-weight)+b*weight) for a,b in zip(p[x,y],color,strict=True))
    return result


def metrics(data, native, floor):
    rails=0
    checked=0
    for link in data['adjacencies']:
        i,j,side=link['element'],link['neighbor'],link['side']
        a,b=native[i].load(),(floor if j==4003 else native[j]).load()
        pairs=[(a[position(side,k)],b[position(OPPOSITE[side],k)]) for k in range(1,39)]
        if link['rail'] or j==4003:
            if any(left!=right for left,right in pairs):
                raise ValueError(f'Native rail/end terrain colors differ at {i}/{side}/{j}')
            checked+=link['count']*len(pairs)
        if link['rail']:
            rails+=link['count']
    return rails,checked


def export(data,check):
    M['checked'](data['layout'])
    with Image.open(M['checked'](data['floor'])) as original:
        floor=original.convert('RGBA')
    if floor.size!=(40,40) or floor.getchannel('A').getextrema()!=(255,255):
        raise ValueError('Original installed slate terrain tile differs')
    pictures={row['elementId']:art(row,floor) for row in data['items']}
    colors=rail_profile(pictures[4001])
    items,native=[],{}
    for row in data['items']:
        ident=row['elementId']
        header=bytes.fromhex(row['headerHex'])
        framed,_,[(_,decoded)]=CODEC['replace_frames'](header+bytes(row['sourceLength']-len(header)),
                                                        {0:register(pictures[ident],floor,colors,ident)})
        if framed[:68]!=header or decoded.getchannel('A').getextrema()!=(255,255):
            raise ValueError(f'Native DIMG frame or opacity changed at {ident}')
        native[ident]=decoded
        folder=HERE/str(ident)
        items.append({'nativePath':row['nativePath'],'elementId':ident,'sourceSha256':row['sourceSha256'],
                      **M['persist'](folder/Path(row['nativePath']).name,framed,check),
                      'frames':[{'index':0,**M['persist_png'](folder/'native-00.png',decoded,check)}]})
    rail_joins, compared=metrics(data,native,floor)
    width,height=data['size']
    board=Image.new('RGB',(width*40+24,height*40+95),'#24312f')
    labels=ImageDraw.Draw(board)
    for i,(ident,picture) in enumerate(native.items()):
        pos=12+i*66
        labels.text((pos,8),str(ident),fill='#f4e9c4')
        board.paste(picture,(pos,28))
    for y in range(height):
        for x in range(width):
            board.paste(floor,(12+x*40,83+y*40))
    for ident,x,y in data['anchors']:
        board.paste(native[ident],(12+x*40,83+y*40))
    preview=M['persist_png'](HERE/'native-contact.png',board,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),
                         'preview':preview,'items':items},check)
    print(f'Verified {len(items)} rail resources at {len(data["anchors"])} native anchors with {rail_joins} rail joins and {compared} matching boundary pixel pairs.')
    return items


def verify_live(data, items, client):
    if M['hash_bytes']((client/data['nativeMap']).read_bytes())!=data['nativeMapSha256']:
        raise ValueError('Actual mine map differs from the lookup baseline')
    package=(client/'data/object.pkg').read_bytes()
    index=(client/'data/object.idx').read_bytes()
    entries={G['key'](entry['path']):entry for entry in READER.parse_index(index,len(package))['entries']}
    for item in items:
        path=item['nativePath']
        if (client/path).exists():
            raise ValueError(f'Unexpected loose file shadows the installed map resource at {path}')
        current,_=READER.unpack_resource(package,entries[G['key'](path)])
        if M['hash_bytes'](current) not in (item['sourceSha256'],item['sha256']):
            raise ValueError(f'Unexpected active entry {path}')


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
        raise ValueError('Pinned native mine rail geometry changed')
    items=export(data,args.check)
    if args.verify_client:
        verify_live(data,items,args.verify_client)
