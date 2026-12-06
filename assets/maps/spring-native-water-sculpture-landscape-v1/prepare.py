"""Bake two original wide maps elements into their opaque native frame windows."""

import argparse
from pathlib import Path
import runpy
from statistics import median
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, SOURCE, CODEC, READER = (M[key] for key in ('ROOT','SOURCE','CODEC','READER'))
GEOMETRY = HERE / 'source-geometry.json'
ARCHIVE = SOURCE / 'QQTang-Local-v1.3.4.zip'
PREFIX = 'QQTang-Local/runtime/client-patched/'
TERRAIN = {5036: ('water16_8', 1, (0, 0), (15, 2)), 12022: ('sculpture03_8', 2, (10, 11), (5, 2))}
GRASS = HERE.parent / 'spring-native-shared-floor-completion-v1/12001/native-00.png'


def key(path):
    return path.replace('\\', '/').lower()


def capture():
    catalog = {row['elementId']: row for row in M['load'](M['INDEX'])['elements']}
    package = (SOURCE/'object.pkg').read_bytes()
    entries = {key(row['path']): row for row in READER.parse_index((SOURCE/'object.idx').read_bytes(), len(package))['entries']}
    result = []
    with ZipFile(ARCHIVE) as archive:
        for ident, (name, layer, (x, y), (fw, fh)) in TERRAIN.items():
            row = catalog[ident]
            path = entries[key(row['candidatePath'])]
            raw, _ = READER.unpack_resource(package, path)
            metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
            frame, = metadata['frames']
            width, height = fw*40, fh*40
            decoded = CODEC['decode_native_frame'](raw, frame)
            if decoded.size != (width,height) or decoded.getchannel('A').getextrema() != (255,255):
                raise ValueError(f'{ident}: expected an opaque cell-aligned standing image')
            if frame['frameOffset'] != [0,0] or row['mapElemOffsetRaw'] != [0,0] or row['footprintCells'] != [fw,fh]:
                raise ValueError(f'{ident}: frame or map element offset changed')
            if len(row['usedByMaps']) != 1 or row['usedByMaps'][0]['file'] != name+'.map':
                raise ValueError(f'{ident}: resource is not used only on the registered map')
            layout_path = ROOT / 'references/qqtang-map-data/maps' / (name+'.json')
            layout = M['load'](layout_path)
            native = 'map/'+name+'.map'
            map_hash=M['hash_bytes'](archive.read(PREFIX+native))
            if map_hash != layout['source']['sha256'] or M['hash_bytes'](raw) != row['dimgSha256']:
                raise ValueError(f'{ident}: pinned package or baseline map data changed')
            values, = [value['values'] for value in layout['layers'] if value['index']==layer]
            stride, depth = layout['header']['width'], layout['header']['height']
            if values.count(ident)!=1 or values.count(-ident)!=fw*fh-1:
                raise ValueError(f'{ident}: inconsistent signed source counts')
            for dy in range(fh):
                for dx in range(fw):
                    expected = ident if dx==dy==0 else -ident
                    if values[(y+dy)*stride+x+dx]!=expected:
                        raise ValueError(f'{ident}: inconsistent signed footprint')
            if ident == 12022:
                above = {values[(y-1)*stride+x+dx] for dx in range(fw)}
                left = {values[(y+dy)*stride+x-1] for dy in range(fh)}
                if above != {12001} or left != {12001} or x+fw!=stride or y+fh!=depth:
                    raise ValueError('Sculpture grass boundaries changed')
            own=row['runtimeOriginalArt']
            result.append({'elementId':ident,'nativePath':path['path'].replace('\\','/'),
                'sourceSha256':row['dimgSha256'],'headerHex':raw[:68].hex(),'sourceLength':len(raw),'size':[width,height],
                'geometry':{'map':native,'sha256':map_hash,'layout':M['evidence'](layout_path),'layer':layer,'anchor':[x,y],'footprint':[fw,fh]},
                'originalArtwork':{'file':own['file'],'sha256':own['sha256']},
                'originalProvenance':{'file':own['provenanceRecord'],'sha256':own['provenanceSha256']}})
    return {'schemaVersion':1,'grassNeighbor':M['evidence'](GRASS),'items':result}


def bank(art, size):
    bounds = art.getchannel('A').point(lambda alpha: 255 if alpha>=16 else 0).getbbox()
    filtered=art.crop(bounds).convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    matte=Image.new('RGBA',size)
    width, height=size
    pixels=filtered.load()
    colors={}
    for y in range(height):
        opaque=[pixels[x,y][:3] for x in range(width) if pixels[x,y][3]>=224]
        if opaque:
            colors[y]=tuple(round(median(values)) for values in zip(*opaque))
    for y in range(height):
        nearest=min(colors,key=lambda known:abs(known-y))
        matte.paste((*colors[nearest],255),(0,y,width,y+1))
    matte.alpha_composite(filtered)
    return matte


def grass(art, size, neighbor):
    picture=Image.new('RGBA',size)
    for tile_y in range(0,size[1],40):
        for tile_x in range(0,size[0],40):
            picture.paste(neighbor,(tile_x,tile_y))
    picture.alpha_composite(art.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA'))
    for y in range(size[1]):
        for x in range(size[0]):
            weight_x, weight_y=max(0,4-x),max(0,4-y)
            if not (weight_x or weight_y):
                continue
            a,b=neighbor.getpixel((39,y%40)),neighbor.getpixel((x%40,39))
            edge=tuple(round((left*weight_x+above*weight_y)/(weight_x+weight_y)) for left,above in zip(a,b))
            strength=max(weight_x,weight_y)/4
            color=tuple(round(base*(1-strength)+border*strength) for base,border in zip(picture.getpixel((x,y)),edge))
            if x==0 and y>0:
                color=a
            if y==0 and x>0:
                color=b
            picture.putpixel((x,y),color)
    return picture


def render(data, check):
    with Image.open(M['checked'](data['grassNeighbor'])) as tile:
        neighbor=tile.convert('RGBA')
    outputs=[]
    board=Image.new('RGB',(620,216),'#2b3d37')
    labels=ImageDraw.Draw(board)
    for y, row in zip((12,114),data['items'],strict=True):
        ident=row['elementId']
        M['checked'](row['originalProvenance'])
        M['checked'](row['geometry']['layout'])
        with Image.open(M['checked'](row['originalArtwork'])) as artwork:
            picture=bank(artwork,row['size']) if ident==5036 else grass(artwork,row['size'],neighbor)
        native=bytes.fromhex(row['headerHex'])
        raw, _, [(_,decoded)]=CODEC['replace_frames'](native+bytes(row['sourceLength']-len(native)),{0:picture})
        if raw[:68]!=native or decoded.getchannel('A').getextrema()!=(255,255):
            raise ValueError('Opaque native frame validation failed')
        if ident==12022:
            if any(decoded.getpixel((0,k))!=neighbor.getpixel((39,k%40)) for k in range(1,decoded.height)):
                raise ValueError('Left grass boundary changed in RGB565 readback')
            if any(decoded.getpixel((k,0))!=neighbor.getpixel((k%40,39)) for k in range(1,decoded.width)):
                raise ValueError('Upper grass boundary changed in RGB565 readback')
        dest=HERE/str(ident)
        outputs.append({'nativePath':row['nativePath'],'sourceSha256':row['sourceSha256'],'elementId':ident,
            **M['persist'](dest/Path(row['nativePath']).name,raw,check),
            'frames':[{'index':0,**M['persist_png'](dest/'native-00.png',decoded,check)}]})
        labels.text((10,y),str(ident),fill='#f9e7c5')
        board.paste(decoded,(10,y+19))
    preview=M['persist_png'](HERE/'native-contact.png',board,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),'preview':preview,'items':outputs},check)
    print('Verified original 600×80 coast and 200×80 grass, both native anchors and 278 grass seam pixels.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client-maps',type=Path)
    args=parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data=M['load'](GEOMETRY)
    if args.verify_source and data!=capture():
        raise ValueError('Source landscape evidence changed')
    if args.verify_client_maps:
        for item in data['items']:
            geometry=item['geometry']
            if M['hash_bytes']((args.verify_client_maps/geometry['map']).read_bytes())!=geometry['sha256']:
                raise ValueError(f'Actual client map changed: {geometry["map"]}')
    render(data,args.check)
