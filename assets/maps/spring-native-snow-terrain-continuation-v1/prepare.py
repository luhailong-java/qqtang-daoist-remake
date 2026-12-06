"""Rebuild original snow route tiles, ice markings and one workshop marker."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, SOURCE, CODEC, READER = (M[k] for k in ('ROOT','SOURCE','CODEC','READER'))
GEOMETRY = HERE / 'source-geometry.json'
MAPS = ROOT / 'references/qqtang-map-data/maps'
PREFIX = 'QQTang-Local/runtime/client-patched/'
MARGINS = {2028:6, 2030:5, 2031:5, 2032:3, 2033:9, 2034:4, 2035:3, 2036:9, 2037:4, 2038:6,
           2042:8, 2043:7, 2044:7, 2045:10, 2046:7, 2047:13, 2048:0, 2049:8, 13015:5}
FROST = HERE.parent / 'spring-native-production-ground-v1/2039/native-00.png'


def placements(archive, catalog):
    uses, repeats = defaultdict(list), defaultdict(Counter)
    for p in sorted(MAPS.glob('*.json')):
        data = M['load'](p)
        width, height = data['header']['width'], data['header']['height']
        layer, = [entry['values'] for entry in data['layers'] if entry['index'] == 2]
        if len(layer) != width * height:
            raise ValueError(f'Unexpected terrain dimensions in {p.name}')
        selected = set(layer) & MARGINS.keys()
        if not selected:
            continue
        native = f'map/{p.stem}.map'
        sha = data['source']['sha256']
        if M['hash_bytes'](archive.read(PREFIX + native)) != sha:
            raise ValueError(f'Terrain source hash differs for {native}')
        occupied = {}
        occurrences = defaultdict(list)
        for j, ident in enumerate(layer):
            if ident not in selected:
                continue
            x, y = j % width, j // width
            fw, fh = catalog[ident]['footprintCells']
            if x + fw > width or y + fh > height:
                raise ValueError(f'Terrain footprint out of range at {native}/{ident}')
            for dy in range(fh):
                for dx in range(fw):
                    xx, yy = x + dx, y + dy
                    if layer[yy * width + xx] != (ident if dx == dy == 0 else -ident) or (xx, yy) in occupied:
                        raise ValueError(f'Terrain signed footprint differs at {native}/{ident}')
                    occupied[(xx, yy)] = (ident, j, dx, dy)
            occurrences[ident].append([x, y])
        for ident, anchors in occurrences.items():
            uses[ident].append({'nativePath':native,'sha256':sha,'size':[width,height],'anchors':anchors})
        for (x,y), (ident, anchor, dx, dy) in occupied.items():
            for side,at,section in (('x',(x+1,y),3),('y',(x,y+1),2)):
                adjacent = occupied.get(at)
                if adjacent and adjacent[0] == ident and adjacent[1] != anchor:
                    own_section = dy if side == 'x' else dx
                    if own_section == adjacent[section]:
                        repeats[ident][side] += 1
    return uses, repeats


def capture():
    catalog = {row['elementId']:row for row in M['load'](M['INDEX'])['elements']}
    package, index = [(SOURCE / ('object.'+part)).read_bytes() for part in ('pkg','idx')]
    entries = READER.parse_index(index, len(package))['entries']
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        source_registry = archive.read(M['ARCHIVE_MEMBER'])
        uses, repeats = placements(archive, catalog)
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*',source_registry)
    classes = dict(zip(parts[1::2],parts[2::2],strict=True))
    items = []
    for ident, margin in MARGINS.items():
        row = catalog[ident]
        slot = entries[row['packageEntry']['ordinal']]
        name = slot['path'].replace('\\','/')
        raw, compressed = READER.unpack_resource(package, slot)
        meta,_ = CODEC['inspect_native'](raw, metadata_only=True)
        frame, = meta['frames']
        picture = CODEC['decode_native_frame'](raw, frame)
        size = [n * 40 for n in row['footprintCells']]
        if (re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)',classes[f'QQTMapElem{ident}'.encode()]) != [str(ident).encode()]
                or list(picture.size) != size or row['mapElemOffsetRaw'] != [0,0] or frame['frameOffset'] != [0,0]
                or picture.getchannel('A').getextrema() != (255,255) or meta['directions'] != 1
                or meta['version'] != 65536 or frame['pixelMode'] != 3 or frame['pixelDataOffset'] != 68
                or meta['trailingByteLength'] or row['dimgSha256'] != M['hash_bytes'](raw)
                or row['compressedStreamSha256'] != compressed or name != row['candidatePath'].replace('\\','/')
                or {m['nativePath'][4:] for m in uses[ident]} != {m['file'] for m in row['usedByMaps']}):
            raise ValueError(f'Terrain registration differs at {ident}')
        art = row['runtimeOriginalArt']
        items.append({'elementId':ident, 'nativePath':name, 'sourceSha256':row['dimgSha256'], 'header':raw[:68].hex(),
                      'nativeSize':size, 'length':len(raw), 'maps':uses[ident], 'observedRepeats':dict(repeats[ident]),
                      'ownedPaint':{'file':art['file'],'sha256':art['sha256']}, 'cropMargin':margin,
                      'provenance':{'file':art['provenanceRecord'],'sha256':art['provenanceSha256']}})
    return {'schemaVersion':1,'sourceIndexSha256':M['hash_bytes'](index),'opaqueFrostSupport':M['evidence'](FROST),'items':items}


def equal_edges(picture, axes):
    width,height = picture.size
    pixels = picture.load()
    for side in axes:
        samples = height if side == 'x' else width
        for n in range(samples):
            first,last = ((0,n),(width-1,n)) if side == 'x' else ((n,0),(n,height-1))
            color = tuple((a+b+1)//2 for a,b in zip(pixels[first],pixels[last],strict=True))
            pixels[first],pixels[last] = color,color


def export(data, check):
    results = []
    contact = Image.new('RGB',(660,364),'#283b39')
    label = ImageDraw.Draw(contact)
    with Image.open(M['checked'](data['opaqueFrostSupport'])) as patch:
        frost = patch.copy()
    if frost.size != (40,40) or frost.getchannel('A').getextrema() != (255,255):
        raise ValueError('Owned snow ground support differs')
    for i,row in enumerate(data['items']):
        ident = row['elementId']
        M['checked'](row['provenance'])
        width,height = row['nativeSize']
        with Image.open(M['checked'](row['ownedPaint'])) as image:
            if image.mode != 'RGBA' or image.size != (width*4,height*4):
                raise ValueError(f'Original 4× opaque-terrain painting is missing at {ident}')
            margin = row['cropMargin']
            paint = image.crop((margin,margin,image.width-margin,image.height-margin))
            if margin and paint.getchannel('A').getextrema()[0] < 242:
                raise ValueError(f'Main terrain paint has opaque gaps at {ident}')
            layer = paint.convert('RGBa').resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
        if ident == 2048:
            tile = Image.new('RGBA',layer.size)
            for x in range(0,width,40):
                tile.paste(frost,(x,0))
            tile.alpha_composite(layer)
        else:
            tile = layer.convert('RGB').convert('RGBA')
        equal_edges(tile,row['observedRepeats'])
        before = bytes.fromhex(row['header'])
        template = before+bytes(row['length']-len(before))
        result,_,[(_,decoded)] = CODEC['replace_frames'](template,{0:tile})
        if result[:68]!=before or decoded.getchannel('A').getextrema() != (255,255):
            raise ValueError(f'Opaque terrain framing changed at {ident}')
        for axis in row['observedRepeats']:
            if axis == 'x':
                edges = (decoded.crop((0,0,1,height)),decoded.crop((width-1,0,width,height)))
            else:
                edges = (decoded.crop((0,0,width,1)),decoded.crop((0,height-1,width,height)))
            if edges[0].tobytes() != edges[1].tobytes():
                raise ValueError(f'Same-heading contact differs after quantization at {ident}/{axis}')
        out = HERE / str(ident)
        png = M['persist_png'](out/'native-00.png',decoded,check)
        img = M['persist'](out/Path(row['nativePath']).name,result,check)
        results.append({'elementId':ident,'nativePath':row['nativePath'],'sourceSha256':row['sourceSha256'],
                        **img,'frames':[{'index':0,**png}]})
        x,y = (i%6)*110,(i//6)*91
        contact.paste(decoded.convert('RGB'),(x+(110-width)//2,y+12))
        label.text((x+4,y+1),str(ident),fill='#f6ebcb')
    sheet = M['persist_png'](HERE/'native-contact.png',contact,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),
                     'preview':sheet,'items':results},check)
    print(f'Verified {len(results)} original terrain resources, including observed aligned repeat seams.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture',action='store_true')
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--verify-source',action='store_true')
    cli.add_argument('--verify-client-maps',type=Path)
    args = cli.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data = M['load'](GEOMETRY)
    if args.verify_source and capture()!=data:
        raise ValueError('Original terrain registration changed')
    if args.verify_client_maps:
        filenames = {meta['nativePath']:meta['sha256'] for row in data['items'] for meta in row['maps']}
        for name,sha in filenames.items():
            if M['hash_bytes']((args.verify_client_maps/name).read_bytes())!=sha:
                raise ValueError(f'Actual map changed: {name}')
        print(f'Verified original layouts in {len(filenames)} actual terrain maps.')
    export(data,args.check)
