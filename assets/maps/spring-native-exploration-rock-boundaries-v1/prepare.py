"""Build eight authored rocks and lava fissures for three original adventure maps."""

import argparse
from itertools import combinations
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-standing-prop-fit-v1/prepare.py'))
G, M, CODEC = FIT['G'], FIT['M'], FIT['CODEC']
ROOT, SOURCE, READER = G['ROOT'], G['SOURCE'], G['READER']
GEOMETRY = HERE / 'source-geometry.json'
MAPS = ('pve20_4', 'pve21_4', 'pve22_4')
TARGETS = (16006, 16008, 16009, 16012, 16014, 16021, 16023, 16024)
FISSURE_CUTS = {16006: (4, 48), 16008: (48, 16), 16009: (8, 48)}
CONTEXT = HERE.parent / 'spring-native-standing-continuation-v3/installation-receipt.json'
CELL = 40


def owned_frame(source):
    ident = source['elementId']
    if ident not in FISSURE_CUTS:
        return FIT['candidate'](source)
    cut, floor = FISSURE_CUTS[ident]
    width, height = source['nativeSize']
    M['checked'](source['originalProvenance'])
    with Image.open(M['checked'](source['originalArtwork'])) as art:
        if (art.mode, art.size) != ('RGBA', (width*4, height*4)):
            raise ValueError(f'{ident}: expected the same-ID four-times artwork')
        crop = art.getchannel('A').point(lambda v: 255 if v >= cut else 0).getbbox()
        if not crop:
            raise ValueError(f'{ident}: empty fissure source artwork')
        fitted = art.crop(crop).convert('RGBa').resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
    fitted.putalpha(fitted.getchannel('A').point(lambda v: v if v >= floor else 0))
    return fitted, {'cropLTRB4x': list(crop), 'cropAlphaThreshold': cut, 'matteFloor': floor,
                    'targetXYWH': [0, 0, width, height]}


def encoded_frame(row):
    art, registration = owned_frame(row)
    if registration != row['registration']:
        raise ValueError(f'{row["elementId"]}: frozen artwork framing changed')
    header = bytes.fromhex(row['headerHex'])
    encoded, _, [(frame, decoded)] = CODEC['replace_frames'](
        header + bytes(row['sourceLength'] - len(header)), {0: art})
    edge, area = FIT['compare'](row['sourceAlpha'], decoded.getchannel('A'))
    if encoded[:68] != header or frame['frameOffset'] != row['nativeOffset'] or edge > 1 or area > .12:
        raise ValueError(f'{row["elementId"]}: exact header, offset or native alpha envelope changed ({edge}px, {area:.2%})')
    return encoded, decoded


def pixel_commands(layout, assets, targets_only=False):
    width, height = (layout['header'][axis] for axis in ('width', 'height'))
    commands = []
    for layer in layout['layers']:
        index, cells = layer['index'], layer['values']
        if len(cells) != width*height:
            raise ValueError('Map layer dimensions changed')
        for position, ident in enumerate(cells):
            if ident <= 0 or (targets_only and ident not in TARGETS):
                continue
            column, line = position%width, position//width
            row = assets[ident]
            dw, dh = row['footprint']
            if column+dw > width or line+dh > height:
                raise ValueError(f'{ident}: the registered footprint exceeds the map')
            mx, my = row['mapElemOffset']
            fx, fy = row['nativeFrameOffset']
            x, y = column*CELL-mx+fx, line*CELL-my+fy
            commands.append({'elementId':ident,'layer':index,'anchor':[column,line],
                             'bottomRow':line+dh,'nativeFrameOrigin':[x,y]})
    commands.sort(key=lambda c:(0 if c['layer']==2 else 1,c['bottomRow'],c['layer'],c['anchor'][0]))
    return commands


def intersection(first, second, artwork):
    ix, iy = first['nativeFrameOrigin']
    jx, jy = second['nativeFrameOrigin']
    a, b = (artwork[command['elementId']] for command in (first, second))
    lo_x, lo_y, hi_x, hi_y = max(ix,jx), max(iy,jy), min(ix+a.width,jx+b.width), min(iy+a.height,jy+b.height)
    if lo_x >= hi_x or lo_y >= hi_y:
        return 0
    a_crop = a.crop((lo_x-ix,lo_y-iy,hi_x-ix,hi_y-iy))
    b_crop = b.crop((lo_x-jx,lo_y-jy,hi_x-jx,hi_y-jy))
    return ImageChops.multiply(a_crop,b_crop).histogram()[255]


def opacity(image):
    return image.getchannel('A').point(lambda a: 255 if a >= 8 else 0)


def mapped_overlaps(commands, masks):
    observed = []
    for first, second in combinations(commands,2):
        pixels = intersection(first,second,masks)
        if pixels:
            observed.append({'a':[first['elementId'],*first['anchor']], 'b':[second['elementId'],*second['anchor']],
                             'visiblePixels':pixels})
    return observed


def capture():
    catalog = G['catalog']()
    package = (SOURCE/'object.pkg').read_bytes()
    index = {G['key'](row['path']):row for row in READER.parse_index((SOURCE/'object.idx').read_bytes(),len(package))['entries']}
    assets, items, originals = {}, [], {}
    for ident,source,error in G['native_sources'](TARGETS):
        if error:
            raise ValueError(f'{ident}: {error}')
        source['registration'] = owned_frame(source)[1]
        artwork = catalog[ident]
        assets[ident] = {'footprint':artwork['footprintCells'], 'mapElemOffset':source['mapElementOffset'],
                         'nativeFrameOffset':source['nativeOffset']}
        if source['nativeOffset'] != [0,0] or any(use['layer'] != 1 for use in source['mapUses']):
            raise ValueError(f'{ident}: unexpected frame anchor or original map layer')
        raw, _ = READER.unpack_resource(package,index[G['key'](source['nativePath'])])
        metadata, _ = CODEC['inspect_native'](raw,metadata_only=True)
        originals[ident] = opacity(CODEC['decode_native_frame'](raw,metadata['frames'][0]))
        items.append(source)

    neighbors, layouts = {}, []
    for name in MAPS:
        path = G['MAPS']/(name+'.json')
        layout = M['load'](path)
        commands = pixel_commands(layout,assets,targets_only=True)
        names = {use['sha256'] for row in items for use in row['mapUses'] if use['map'] == name+'.map'}
        if names != {layout['source']['sha256']}:
            raise ValueError(f'Unbound original map layout: {name}')
        for ident in {cmd['elementId'] for cmd in commands}:
            placed = [cmd for cmd in commands if cmd['elementId']==ident]
            row = next(row for row in items if row['elementId']==ident)
            use = next(use for use in row['mapUses'] if use['map']==name+'.map')
            if use['count'] != len(placed):
                raise ValueError(f'{name}: positive anchors no longer match {ident}')
        neighbor_ids = {value for layer in layout['layers'] for value in layer['values'] if value>0} - set(TARGETS)
        neighbors.update({ident:None for ident in neighbor_ids})
        layouts.append({'layout':M['evidence'](path),'nativeMap':name+'.map','sourceSha256':layout['source']['sha256'],
                        'targetCommands':commands,'sourceOverlaps':mapped_overlaps(commands,originals)})

    active = {}
    for batch in M['load'](CONTEXT)['batches']:
        manifest = M['checked'](batch['manifest'])
        for item in M['load'](manifest)['items']:
            active[G['key'](item['nativePath'])] = item
    for ident in sorted(neighbors):
        stock = catalog[ident]
        art = active[G['key'](stock['candidatePath'])]
        if art['sourceSha256'] != stock['dimgSha256']:
            raise ValueError(f'{ident}: contextual artwork belongs to a different source')
        frame = next(frame for frame in art['frames'] if frame['index']==stock['selectedFrame'])
        neighbors[ident] = {'art':{'file':frame['file'],'sha256':frame['sha256']},'footprint':stock['footprintCells'],
                            'mapElemOffset':stock['mapElemOffsetRaw'],'nativeFrameOffset':stock['selectedFrameOffsetRaw']}
        M['checked'](neighbors[ident]['art'])
    return {'schemaVersion':1,'items':items,'maps':layouts,
            'footprints':{str(ident):row['footprint'] for ident,row in assets.items()},
            'context':{str(ident):value for ident,value in sorted(neighbors.items())}}


def read_live(data, client, outputs):
    package = (client/'data/object.pkg').read_bytes()
    entries = {G['key'](row['path']):row for row in READER.parse_index((client/'data/object.idx').read_bytes(),len(package))['entries']}
    for row in data['maps']:
        if M['hash_bytes']((client/'map'/row['nativeMap']).read_bytes()) != row['sourceSha256']:
            raise ValueError(f'{row["nativeMap"]}: actual map bytes differ')
    for item in outputs:
        raw, _ = READER.unpack_resource(package,entries[G['key'](item['nativePath'])])
        if ((client/item['nativePath']).exists() or
                M['hash_bytes'](raw) not in (item['sourceSha256'],item['sha256'])):
            raise ValueError(f'{item["nativePath"]}: unexpected live art or loose shadow')


def export(data, check):
    frames, resources, commands_assets = {}, [], {}
    for row in data['items']:
        ident = row['elementId']
        raw, decoded = encoded_frame(row)
        folder = HERE/str(ident)
        frames[ident] = decoded
        resources.append({'elementId':ident,'nativePath':row['nativePath'],'sourceSha256':row['sourceSha256'],
                          **M['persist'](folder/Path(row['nativePath']).name,raw,check),
                          'frames':[{'index':0,**M['persist_png'](folder/'native-00.png',decoded,check)}]})
        commands_assets[ident] = {'footprint':data['footprints'][str(ident)],'mapElemOffset':row['mapElementOffset'],
                                  'nativeFrameOffset':row['nativeOffset']}
    masks = {ident:opacity(image) for ident,image in frames.items()}
    for ident, row in data['context'].items():
        commands_assets[int(ident)] = row
        with Image.open(M['checked'](row['art'])) as image:
            frames[int(ident)] = image.copy()

    maps, joins = [], []
    for row in data['maps']:
        layout = M['load'](M['checked'](row['layout']))
        commands = pixel_commands(layout,commands_assets)
        selected = [c for c in commands if c['elementId'] in TARGETS]
        if selected != row['targetCommands']:
            raise ValueError(f'{row["nativeMap"]}: selected native positions changed')
        before = row['sourceOverlaps']
        after = mapped_overlaps(selected,masks)
        if ([(a['a'],a['b']) for a in before] != [(b['a'],b['b']) for b in after]
                or any(abs(b['visiblePixels']/a['visiblePixels']-1)>.16 for a,b in zip(before,after,strict=True))):
            raise ValueError(f'{row["nativeMap"]}: original junctions separated or overlapped excessively')
        for a,b in zip(before,after,strict=True):
            joins.append({'map':row['nativeMap'],'a':a['a'],'b':a['b'],'stockVisiblePixels':a['visiblePixels'],
                          'decodedVisiblePixels':b['visiblePixels']})
        canvas=Image.new('RGBA',tuple(layout['header'][axis]*CELL for axis in ('width','height')))
        for command in commands:
            canvas.alpha_composite(frames[command['elementId']],tuple(command['nativeFrameOrigin']))
        if canvas.getchannel('A').getextrema() != (255,255):
            raise ValueError(f'{row["nativeMap"]}: preview misses original terrain')
        maps.append(canvas.convert('RGB'))
    board = Image.new('RGB',(1260,627),'#333632')
    draw = ImageDraw.Draw(board)
    for index,(row,image) in enumerate(zip(data['maps'],maps,strict=True)):
        image.thumbnail((408,600),Image.Resampling.LANCZOS)
        draw.text((index*420+12,12),row['nativeMap'],fill='#f4deb5')
        board.paste(image,(index*420+6+(408-image.width)//2,27))
    preview = M['persist_png'](HERE/'native-layout-review.png',board,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),
                       'items':resources,'junctions':joins,'preview':preview},check)
    print(f'Verified {len(resources)} authored original frames, {sum(len(r["targetCommands"]) for r in data["maps"])} actual map anchors and {len(joins)} original overlaps.')
    return resources


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data = M['load'](GEOMETRY)
    if args.verify_source and data != capture():
        raise ValueError('Pinned package, map, artwork or contextual evidence changed')
    outputs = export(data,args.check)
    if args.verify_client:
        read_live(data,args.verify_client,outputs)
        print('Verified all three actual map files and eight exact active package paths.')
