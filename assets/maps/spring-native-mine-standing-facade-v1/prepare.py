"""Register the seven authored frames used by the pve06_8 mine entrance."""

import argparse
from collections import Counter
from itertools import groupby
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
G = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
M, CODEC, READER = G['MOTION'], G['CODEC'], G['READER']
GEOMETRY = HERE / 'source-geometry.json'
LAYOUT = G['MAPS'] / 'pve06_8.json'
NATIVE_MAP = 'map/pve06_8.map'
TARGETS = set(range(4078,4085))
# On wide subframes, masonry and plain walkway can expand before the decorated portions do.
EXPANDABLE_MATERIAL = {4079: (0.28, 0.72), 4082: (0.40, 0.62), 4084: (0.62, 1.0)}
# The two walkways join the pale interior, so thin top recesses take nearby stone, not rim color.
STONE_WALKWAY = {4078: (26, 77), 4080: (52, 100)}


def runs(mask):
    width, height = mask.size
    values = mask.get_flattened_data()
    rows = []
    for y in range(height):
        x = 0
        spans = []
        for alpha, pixels in groupby(values[y*width:(y+1)*width]):
            length = sum(1 for _ in pixels)
            if alpha:
                spans.append([x, x+length, alpha])
            x += length
        rows.append(spans)
    return rows


def property_layout(catalog):
    layout = M['load'](LAYOUT)
    width, height = (layout['header'][axis] for axis in ('width','height'))
    layer, = [layer for layer in layout['layers'] if layer['index'] == 1]
    cells = layer['values']
    occupied = {}
    anchors = []
    for j, ident in enumerate(cells):
        if ident not in TARGETS:
            continue
        x,y = j % width, j // width
        fw,fh = catalog[ident]['footprintCells']
        anchors.append([ident,x,y])
        for dy in range(fh):
            for dx in range(fw):
                u,v = x+dx,y+dy
                if (u>=width or v>=height or (u,v) in occupied or
                        cells[v*width+u] != (-ident if dx or dy else ident)):
                    raise ValueError('Original facade signed footprints changed')
                occupied[u,v] = ident
    if {ident for ident,_,_ in anchors} != TARGETS or len(anchors) != len(TARGETS):
        raise ValueError('The native map must contain exactly one anchor per facade sprite')
    if any(cells[y*width+23] for y in range(3)):
        raise ValueError('The intentional opening on the right of the entrance shifted')
    contacts = Counter()
    for (x,y), ident in occupied.items():
        for direction, location in (('right',(x+1,y)), ('down',(x,y+1))):
            neighbor = occupied.get(location)
            if neighbor is not None and neighbor != ident:
                contacts[direction,ident,neighbor] += 1
    return layout['source']['sha256'], anchors, contacts, len(occupied)


def capture():
    catalog = G['catalog']()
    native_layout_sha, anchors, contacts, cells = property_layout(catalog)
    index = (G['SOURCE'] / 'object.idx').read_bytes()
    package = (G['SOURCE'] / 'object.pkg').read_bytes()
    slots = READER.parse_index(index, len(package))['entries']
    with ZipFile(G['SOURCE_ARCHIVE']) as archive:
        registry = archive.read(M['ARCHIVE_MEMBER'])
        if M['hash_bytes'](archive.read(G['MAP_PREFIX']+LAYOUT.stem+'.map')) != native_layout_sha:
            raise ValueError('Pinned original facade map differs from its placement evidence')
    candidates = []
    for ident in sorted(TARGETS):
        row = catalog[ident]
        G['registry'](registry, ident)
        if [use['file'] for use in row['usedByMaps']] != ['pve06_8.map']:
            raise ValueError('A facade resource has a different retained map usage')
        slot = slots[row['packageEntry']['ordinal']]
        raw, compressed = READER.unpack_resource(package, slot)
        metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
        frame, = metadata['frames']
        if (G['key'](slot['path']) != G['key'](row['candidatePath']) or
                M['hash_bytes'](raw) != row['dimgSha256'] or compressed != row['compressedStreamSha256'] or
                frame['pixelMode'] != 3 or frame['pixelDataOffset'] != 68 or frame['frameOffset'] != [0,0] or
                metadata['directions'] != 1 or metadata['trailingByteLength']):
            raise ValueError(f'Unexpected original facade DIMG contract for {ident}')
        shape = CODEC['decode_native_frame'](raw,frame).getchannel('A')
        own = row['runtimeOriginalArt']
        art = {'file':own['file'],'sha256':own['sha256']}
        provenance = {'file':own['provenanceRecord'],'sha256':own['provenanceSha256']}
        with Image.open(M['checked'](art)) as painting:
            if painting.mode != 'RGBA' or painting.size != tuple(size*4 for size in shape.size):
                raise ValueError(f'Expected the registered original 4x facade painting at {ident}')
            crop = painting.getchannel('A').point(lambda value:255 if value>=96 else 0).getbbox()
        candidates.append({'elementId':ident,'nativePath':slot['path'].replace('\\','/'),
                           'sourceSha256':row['dimgSha256'],'sourceLength':len(raw),'headerHex':raw[:68].hex(),
                           'nativeSize':list(shape.size),'maskRuns':runs(shape),'mapElemOffset':row['mapElemOffsetRaw'],
                           'footprintCells':row['footprintCells'],'inkCropLTRB4x':list(crop),
                           'originalArtwork':art,'originalProvenance':provenance})
    return {'schemaVersion':1,'sourceIndexSha256':M['hash_bytes'](index),'sourceRegistrySha256':M['hash_bytes'](registry),
            'nativeMap':NATIVE_MAP,'nativeMapSha256':native_layout_sha,'layout':M['evidence'](LAYOUT),
            'layer':1,'anchors':anchors,'signedOccupiedCells':cells,
            'contacts':[{'direction':side,'fromElement':a,'toElement':b,'cellEdges':n}
                        for (side,a,b),n in sorted(contacts.items())],
            'items':candidates}


def proportioned_paint(row):
    M['checked'](row['originalProvenance'])
    with Image.open(M['checked'](row['originalArtwork'])) as original:
        ink = original.crop(row['inkCropLTRB4x']).convert('RGBa')
    width,height = row['nativeSize']
    ident = row['elementId']
    if ident not in EXPANDABLE_MATERIAL:
        return ink.resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
    iw,ih = ink.size
    mid_left,mid_right = EXPANDABLE_MATERIAL[ident]
    k,l = (round(f*iw) for f in (mid_left,mid_right))
    isotropic_width = round(iw*height/ih)
    a,b = (round(f*isotropic_width) for f in (mid_left,mid_right))
    shift = round((width-isotropic_width)/2)
    if l < iw:
        sections = [(0,k,0,a+shift),(k,l,a+shift,b+shift),(l,iw,b+shift,width)]
    else:
        sections = [(0,k,0,a),(k,l,a,width)]
    drawing = Image.new('RGBa',(width,height))
    for x,end,left,right in sections:
        drawing.paste(ink.crop((x,0,end,ih)).resize((right-left,height),Image.Resampling.LANCZOS),(left,0))
    return drawing.convert('RGBA')


def nearby_ink(pixels, width, height, x, y):
    for radius in range(1,9):
        points = [(i,j) for j in range(max(0,y-radius),min(height,y+radius+1))
                  for i in range(max(0,x-radius),min(width,x+radius+1))
                  if max(abs(i-x),abs(j-y)) == radius and pixels[i,j][3] >= 192]
        if points:
            return pixels[min(points,key=lambda p: (p[0]-x)**2+(p[1]-y)**2)],radius
    raise ValueError(f'Original artwork has no nearby paint at {(x,y)}')


def masked_paint(row):
    original = proportioned_paint(row)
    width,height = original.size
    pixels = original.load()
    picture = Image.new('RGBA',original.size)
    output = picture.load()
    filled, radius, visible = 0,0,0
    stone = STONE_WALKWAY.get(row['elementId'])
    for y,segments in enumerate(row['maskRuns']):
        for start,end,alpha in segments:
            visible += end-start
            for x in range(start,end):
                color = pixels[x,y]
                if color[3] < 192:
                    color,distance = nearby_ink(pixels,width,height,x,y)
                    filled += 1
                    radius = max(radius,distance)
                if stone and stone[0] <= x < stone[1] and y < 10 and max(color[:3]) < 176:
                    inside = pixels[x, y+13]
                    if inside[3] < 192 or max(inside[:3]) < 176:
                        raise ValueError('Missing adjacent pale original stone at stair junction')
                    color = inside
                output[x,y] = (*color[:3],alpha)
    if filled>visible*0.06:
        raise ValueError('Facade drawing requires more than a narrow fit to its own local paint')
    return picture, {'ownEdgePaintPixels':filled,'maximumEdgeExtensionPixels':radius,
                     'nativeVisiblePixels':visible,'elementId':row['elementId']}


def overview(data, frames):
    # Illustrates the reviewed layer at the actual signed anchors with the raw map offsets.
    # The clipped top edge follows the map boundary, while the room surrounding it is outside this sheet.
    canvas = Image.new('RGBA',(947,327),'#263b37')
    label = ImageDraw.Draw(canvas)
    label.text((11,9),'pve06_8 — mine entrance layer',fill='#f4e8c8')
    rows = {r['elementId']:r for r in data['items']}
    layer = Image.new('RGBA',(925,303))
    order = sorted(data['anchors'],key=lambda a:(a[2]+rows[a[0]]['footprintCells'][1], a[1]))
    for ident,x,y in order:
        ox,oy = rows[ident]['mapElemOffset']
        layer.alpha_composite(frames[ident],(x*40-ox-320,y*40-oy))
    canvas.alpha_composite(layer,(11,24))
    return canvas


def export(data, check):
    M['checked'](data['layout'])
    frames, stat, items = {}, [], []
    for row in data['items']:
        ident = row['elementId']
        art, stats = masked_paint(row)
        header = bytes.fromhex(row['headerHex'])
        raw, _, [(frame, decoded)] = CODEC['replace_frames'](
            header+bytes(row['sourceLength']-len(header)),{0:art})
        if (raw[:68] != header or frame['frameOffset'] != [0,0] or
                runs(decoded.getchannel('A')) != row['maskRuns']):
            raise ValueError(f'Encoded facade window or cutout changed at {ident}')
        folder = HERE / str(ident)
        frames[ident] = decoded
        stat.append(stats)
        items.append({'elementId':ident,'nativePath':row['nativePath'],'sourceSha256':row['sourceSha256'],
                      **M['persist'](folder/Path(row['nativePath']).name,raw,check),
                      'frames':[{'index':0,**M['persist_png'](folder/'native-00.png',decoded,check)}]})
    preview = M['persist_png'](HERE/'native-contact.png',overview(data,frames),check)
    stats = M['persist_json'](HERE/'render-evidence.json',{'items':stat},check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),
                'preview':preview,'renderEvidence':stats,'items':items},check)
    print(f'Verified {len(items)} mine entrance frames and exact alpha masks at {len(data["anchors"])} signed native anchors covering {data["signedOccupiedCells"]} cells.')
    return items


def verify_live(data, items, client):
    if M['hash_bytes']((client / data['nativeMap']).read_bytes()) != data['nativeMapSha256']:
        raise ValueError('Actual mine entrance map differs from frozen placements')
    pkg = (client/'data/object.pkg').read_bytes()
    idx = (client/'data/object.idx').read_bytes()
    rows = {G['key'](r['path']):r for r in READER.parse_index(idx,len(pkg))['entries']}
    for item in items:
        path = item['nativePath']
        raw,_ = READER.unpack_resource(pkg, rows[G['key'](path)])
        if (client/path).exists() or M['hash_bytes'](raw) not in (item['sourceSha256'],item['sha256']):
            raise ValueError(f'Unexpected packed/loose mine entrance resource at {path}')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data = M['load'](GEOMETRY)
    if args.verify_source and capture() != data:
        raise ValueError('Original mine entrance signed geometry changed')
    items = export(data,args.check)
    if args.verify_client:
        verify_live(data,items,args.verify_client)
