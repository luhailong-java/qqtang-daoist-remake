"""Install Zhang Fei's original private three-layer four-direction head art."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GUAN = runpy.run_path(str(HERE.parent/'classics-guan-yu-native-head-motion-v1/prepare.py'))
FIT,IO,NATIVE,READER,ORIGINAL,PREFIX = (GUAN[key] for key in ('FIT','IO','NATIVE','READER','ORIGINAL','PREFIX'))
MASTER = HERE/'zhang-head-layers-master.png'
PARTS = ('hair','face','cap')
DIRECTIONS = ('right','up','left','down')
ACTIONS = {'stand':4,'walk':24}
PATHS = {(action,part):f'object/{part}/{part}11601_{action}.img' for action in ACTIONS for part in PARTS}
PUBLIC = {action:f'object/head/head1_{action}.img' for action in ACTIONS}
SWAY = (0,-.41,-.70,0,.42,.74)
COLORS = {'face':(205,139,101),'hair':(57,46,42),'cap':(52,43,39)}


def ini(source):
    config = ConfigParser(interpolation=None)
    config.read_string(source.decode('gb18030'))
    return config


def keyframes(client):
    pack,index,rows = FIT['package'](ORIGINAL)
    packed = GUAN['record_index'](rows)
    fixed,depth = {},{}
    with ZipFile(FIT['ARCHIVE']) as archive:
        names = {path.casefold() for path in archive.namelist()}
        if archive.read(PREFIX+'data/object.idx')!=index:
            raise ValueError('The reference archive does not contain the pinned package index')
        consumers = {key:[] for key in PATHS}
        groups = [member for member in archive.namelist() if GUAN['INI_RE'].fullmatch(member)]
        for member in groups:
            role = int(GUAN['INI_RE'].fullmatch(member)[1])
            raw = archive.read(member)
            player = ini(raw)
            for action,part in PATHS:
                if player.has_section(action) and player[action].get(part)=='11601':
                    consumers[action,part].append(role)
            if role==16:
                path = member.removeprefix(PREFIX)
                if client and (client/path).read_bytes()!=raw:
                    raise ValueError('Current Role16 configuration differs')
                fixed['role'] = {'metadataPath':path,'sha256':IO['digest'](raw),'roleId':16}
                for action in ACTIONS:
                    if player.getint(action,'head')!=1:
                        raise ValueError('Shared head no longer resolves to head1')
        if len(groups)!=109 or any(roles!=[16] for roles in consumers.values()):
            raise ValueError('The six part slots are no longer unique to Role16')
        fixed['consumers'] = {f'{action}.{part}':roles for (action,part),roles in consumers.items()}
        fixed['playerConfigurationsExamined'] = len(groups)
        layer_path = 'object/player/player_z.ini'
        layer_data = archive.read(PREFIX+layer_path)
        if client and (client/layer_path).read_bytes()!=layer_data:
            raise ValueError('Current client shared draw order differs from the archive')
        layer = ini(layer_data)
        for action in ACTIONS:
            for direction in DIRECTIONS:
                values = {part:layer.getint(action,f'{part}_z_{direction}') for part in ('head','face','hair','cap')}
                if sorted(values,key=values.get)!=['head','face','hair','cap']:
                    raise ValueError('Expected the shared head behind face, hair, and cap')
                depth[action,direction] = values
        fixed['layers'] = {'metadataPath':layer_path,'sha256':IO['digest'](layer_data),
                           'z':{f'{a}.{d}':z for (a,d),z in depth.items()}}
    slots = {}
    for (action,part),path in PATHS.items():
        if (PREFIX+path).casefold() in names or (client and (client/path).exists()):
            raise ValueError('Loose path masks a packed Role16 head layer '+path)
        entry = packed[path]
        raw,stream = READER.unpack_resource(pack,entry)
        meta,_ = NATIVE['inspect_native'](raw,metadata_only=True)
        if ((meta['version'],meta['directions'],meta['declaredCanvas'],meta['frameCount'],meta['trailingByteLength'])
            !=(65536,4,[100,100],ACTIONS[action],0)
            or any(f['empty'] or f['pixelMode']!=3 for f in meta['frames'])):
            raise ValueError('Unexpected original hair, face, or crown framing '+path)
        slots[action,part] = (entry,raw,stream,meta)
    shared = {}
    for action,path in PUBLIC.items():
        item = packed[path]
        raw,_ = READER.unpack_resource(pack,item)
        meta,_ = NATIVE['inspect_native'](raw,metadata_only=True)
        shared[action] = [(f,NATIVE['decode_native_frame'](raw,f)) for f in meta['frames']]
        fixed.setdefault('unmodifiedSharedHead',[]).append({'nativePath':path,'sourceSha256':IO['digest'](raw)})
    return fixed,slots,shared


def painted_parts():
    receipt_path = MASTER.with_suffix('.png.generation.json')
    receipt = IO['read'](receipt_path)
    for entry in [receipt,receipt['prompt'],*receipt['references']]:
        if IO['record'](ROOT/entry['file'])['sha256']!=entry['sha256']:
            raise ValueError('Head-layer atlas or a style reference differs from the saved call')
    with Image.open(MASTER) as source:
        if source.mode!='RGBA' or source.size!=(1448,1086):
            raise ValueError('Expected a transparent atlas of 12 original painted cells')
        atlas = source.copy()
    pieces = {}
    for row,part in enumerate(PARTS):
        for direction in range(4):
            x,y = direction*362,row*362
            box = (x,y,x+362,y+362)
            tile = atlas.crop(box)
            alpha = tile.getchannel('A').filter(ImageFilter.MedianFilter(5))
            alpha = alpha.point(lambda a:min(255,max(0,(a-60)*255//167)))
            crop = alpha.point(lambda a:255 if a>=116 else 0).getbbox()
            if not crop or min(crop[0],crop[1],tile.width-crop[2],tile.height-crop[3])<4:
                raise ValueError(f'Authored {part} cell {direction} lacks a complete isolated silhouette {crop}')
            tile.putalpha(alpha)
            pieces[part,direction] = (tile.crop(crop),{'masterCellLTRB':box,'cropInCellLTRB':crop})
    return pieces,{'master':IO['record'](MASTER),'generation':IO['record'](receipt_path)}


def visible_window(direction,x,y):
    # Free the modeled eyes and mouth inside the side and front apertures.
    # Coordinates are authored in the common 100x100 pose, independent of
    # source opacity maps; no legacy alpha plane enters the artwork.
    cx,cy,rx,ry = {0:(58.5,47.5,10,11.4),2:(41.5,47.5,10,11.4),3:(50,47,13.2,10.9)}[direction]
    return ((x-cx)/rx)**2+((y-cy)/ry)**2<=1


def points_on_edges(bounds,width,rank,available):
    left,top,right,bottom = bounds
    sides = ((y*width+left for y in range(top,bottom)),
             (y*width+right-1 for y in range(top,bottom)),
             (top*width+x for x in range(left,right)),
             ((bottom-1)*width+x for x in range(left,right)))
    results = set()
    for group in sides:
        positions = [i for i in group if i in available]
        if positions:
            results.add(max(positions,key=rank.__getitem__))
    return results


def fit_layer(part,direction,art,baseline,offset,cover):
    alpha = baseline.getchannel('A')
    width,height = art.size
    source = art.getchannel('A')
    near = source.filter(ImageFilter.GaussianBlur(2))
    distant = source.filter(ImageFilter.GaussianBlur(5))
    ox,oy = offset
    eligible = set(range(width*height))
    if part!='face' and direction!=1:
        eligible = {i for i in eligible if not visible_window(direction,ox+i%width,oy+i//width)}
    required = {(x-ox)+(y-oy)*width for x,y in cover if ox<=x<ox+width and oy<=y<oy+height}
    if cover and len(required)!=len(cover):
        raise ValueError(f'Authored rear face lies outside {part} aperture')
    rank = [a*11+b*6+c*2 for a,b,c in zip(source.tobytes(),near.tobytes(),distant.tobytes(),strict=True)]
    if part=='cap' and direction!=1:
        for y in range(height):
            for x in range(width):
                dx,dy = abs((2*x+1)/width-1),abs((2*y+1)/height-1)
                rank[y*width+x] -= round(1700*(dx**4+dy**4))
    histogram = alpha.histogram()
    values = bytearray(width*height)
    for lo,hi in ((32,256),(8,32),(1,8)):
        levels = [a for a in range(lo,hi) for _ in range(histogram[a])]
        if not levels:
            continue
        bounds = alpha.point(lambda a:255 if a>=lo else 0).getbbox()
        left,top,right,bottom = bounds
        possible = {y*width+x for y in range(top,bottom) for x in range(left,right)
                    if y*width+x in eligible and not values[y*width+x]}
        if len(possible)<len(levels):
            raise ValueError(f'Authored eye aperture leaves too few opaque {part} pixels in direction {direction}')
        anchors = sorted(points_on_edges(bounds,width,rank,possible)-required)
        if lo==32:
            if not required<=possible or len(required)>sum(a>=224 for a in levels):
                raise ValueError(f'Rear {part} does not contain enough opaque pixels to cover the face')
            # Transparent contour points use the weakest levels. The rear
            # underpainting lies entirely in the strongest layer coverage.
            for pixel,opacity in zip(sorted(required),reversed(levels)):
                values[pixel] = opacity
            del levels[len(levels)-len(required):]
        if len(anchors)>len(levels):
            raise ValueError('Native alpha aperture anchors exceed their tier')
        for pixel,opacity in zip(anchors,levels):
            values[pixel] = opacity
        remaining = sorted((i for i in possible if not values[i]),key=rank.__getitem__,reverse=True)
        for pixel,opacity in zip(remaining,reversed(levels[len(anchors):])):
            values[pixel] = opacity
    material = COLORS[part]
    result = bytearray(width*height*4)
    for i,(r,g,b,a) in enumerate(art.get_flattened_data()):
        amount = min(1,a/112)
        base_material = (62,46,41) if part=='face' and i//width>=height*.66 else material
        tone = tuple(round(base+(component-base)*amount) for base,component in zip(base_material,(r,g,b),strict=True))
        result[i*4:i*4+4] = bytes((*tone,values[i]))
    return Image.frombytes('RGBA',art.size,bytes(result))


def take_native(art,part,direction,phase,source,face_cover):
    f,baseline = source
    # The north plate needs a legitimate face insert as underpaint, even
    # though the rear hair/cap hide it. Use the painted face shared with
    # the frontal view and explicitly exercise that cover in composites.
    cell = 3 if part=='face' and direction==1 else direction
    tile,source_ref = art[part,cell]
    width,height = baseline.size
    target_height = round(height*.69) if part=='cap' and direction!=1 else height
    inset_x = 1 if part=='face' and direction==1 else 0
    paint_width = width-2*inset_x
    scaled = tile.convert('RGBa').resize((paint_width,target_height),Image.Resampling.LANCZOS).convert('RGBA')
    preview = Image.new('RGBA',baseline.size)
    registration = {'sourceDirection':DIRECTIONS[cell],'sourceArt':source_ref,
                    'ownedPartBoxXYWH':[inset_x,0,paint_width,target_height]}
    if part=='cap' and direction!=1:
        # The front band extends to a separate dark cloth layer. Reuse the
        # atlas's black folded textile underneath the band, at lower strength.
        rear,rear_ref = art['cap',1]
        underlay = rear.convert('RGBa').resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
        underlay.putalpha(underlay.getchannel('A').point(lambda a: round(a*.67)))
        preview.alpha_composite(underlay)
        registration['wrapBackingTexture'] = rear_ref
    preview.alpha_composite(scaled,(inset_x,0))
    sway = SWAY[phase] * {'face':.30,'hair':1.00,'cap':.66}[part]
    if part=='face' and phase==3:
        sway = .37
    if sway:
        preview = GUAN['stride'](preview,sway)
    kept = fit_layer(part,direction,preview,baseline,f['frameOffset'],face_cover)
    return kept,{**registration,'swayPx':sway}


def absolute_coverage(frame,paint):
    ox,oy = frame['frameOffset']
    return {(ox+i%paint.width,oy+i//paint.width) for i,a in enumerate(paint.getchannel('A').get_flattened_data()) if a>=8}


def mounted(frame,paint):
    layer = Image.new('RGBA',(100,100))
    layer.paste(paint,tuple(frame['frameOffset']))
    return layer


def collar_edge(direction,shared):
    # The small warm skin edge in the stock shared skull is under the rear
    # end of the beard. Give it to the private hair layer in the side views.
    if direction not in (0,2):
        return set()
    x0,x1 = (42,48) if direction==0 else (52,58)
    base = mounted(*shared).getchannel('A')
    return {(x,y) for x in range(x0,x1) for y in range(60,62) if base.getpixel((x,y))>=128}


def combined(action,poses,head,check):
    height,width = 4*134, 1320
    preview = Image.new('RGB',(width,height),'#254238')
    pen = ImageDraw.Draw(preview)
    checks = []
    for direction,name in enumerate(DIRECTIONS):
        row_y = direction*134
        samples = [direction] if action=='stand' else range(direction*6,direction*6+6)
        for column,index in enumerate(samples):
            face = mounted(*poses['face'][index])
            hair = mounted(*poses['hair'][index])
            cap = mounted(*poses['cap'][index])
            under = mounted(*head[index])
            painted = Image.alpha_composite(under,face)
            uncapped = Image.alpha_composite(painted,hair)
            final = Image.alpha_composite(uncapped,cap)
            fa,hi,ci = (img.getchannel('A').get_flattened_data() for img in (face,hair,cap))
            exposed = [i for i,(a,h,c) in enumerate(zip(fa,hi,ci,strict=True)) if a>=32 and h<128 and c<128]
            rear_holes = sum(a>=8 and min(h,c)<128 for a,h,c in zip(fa,hi,ci,strict=True)) if direction==1 else 0
            exposed_seam = sum(hi[y*100+x]<128 for x,y in collar_edge(direction,head[index]))
            if rear_holes or exposed_seam or (direction!=1 and len(exposed)<185):
                raise ValueError(f'Unexpected native {name} face coverage {action}/{index}: {len(exposed)}')
            checks.append({'frame':index,'direction':name,'visibleFacePixelsA32':len(exposed),
                           'paintedRearFaceUnderBothLayers':direction==1,'exposedSideCollarPixels':exposed_seam})
            top = row_y+17
            if action=='stand':
                groups = ((face,'face'),(hair,'hair'),(cap,'headwrap'),(uncapped,'face + hair'),(final,'all layers'))
                for i,(canvas,label) in enumerate(groups):
                    tile = canvas.crop((14,18,89,74)).resize((150,112),Image.Resampling.NEAREST)
                    x = 55+i*235
                    preview.paste(tile,(x,top),tile)
                    pen.text((x+2,top+106),label,fill='#f3e8c6')
            else:
                tile = final.crop((14,18,89,74)).resize((150,112),Image.Resampling.NEAREST)
                x = 55+column*210
                preview.paste(tile,(x,top),tile)
                pen.text((x+9,top+106),str(index),fill='#f3e8c6')
        pen.text((6,row_y+4),name,fill='#f3e8c6')
    return checks,IO['png_write'](HERE/f'{action}-composition.png',preview,check)


def build(client,check):
    bindings,slots,shared = keyframes(client)
    art,master = painted_parts()
    items,sources,evidence,contacts = [],[],[],{}
    for action,count in ACTIONS.items():
        poses = {}
        for part in ('face','hair','cap'):
            entry,stock,stream,metadata = slots[action,part]
            fixed = metadata['frames']
            aliases = GUAN['alias_groups'](fixed)
            output,registration = {},{}
            path = PATHS[action,part]
            for i in range(count):
                canonical = aliases[i]
                if canonical in output:
                    continue
                direction,phase = (i,0) if action=='stand' else divmod(i,6)
                before = NATIVE['decode_native_frame'](stock,fixed[i])
                cover = absolute_coverage(*poses['face'][i]) if direction==1 and part!='face' else set()
                if part=='hair':
                    cover.update(collar_edge(direction,shared[action][i]))
                output[i],registration[i] = take_native(art,part,direction,phase,(fixed[i],before),cover)
            group = {i:output[alias] for i,alias in enumerate(aliases)}
            binary,_,readback = NATIVE['replace_frames'](stock,group)
            if IO['framing'](stock,fixed)!=IO['framing'](binary,fixed):
                raise ValueError('A native head layer offset or header was changed')
            saved,frame_rows = [],[]
            poses[part] = {}
            for frame,picture in readback:
                i = frame['index']
                raw = NATIVE['decode_native_frame'](stock,fixed[i])
                if (IO['measure'](picture)!=IO['measure'](raw) or
                    picture.getchannel('A').histogram()!=raw.getchannel('A').histogram() or
                    picture.tobytes()==raw.tobytes()):
                    raise ValueError(f'Native frame aperture or palette changed outside the art contract {path} {i}')
                slot = IO['png_write'](HERE/part/action/f'{i:02d}.png',picture,check)
                saved.append({'index':i,**slot})
                poses[part][i] = (frame,picture)
                frame_rows.append({'index':i,'art':slot,'alpha':IO['measure'](picture),'offset':frame['frameOffset'],
                                   'nativeAliasOf':aliases[i],**registration[aliases[i]]})
            if len({frame['sha256'] for frame in saved})!=len(set(aliases)):
                same = {row['index']:[other['index'] for other in saved
                                     if other['sha256']==row['sha256'] and aliases[other['index']]!=aliases[row['index']]]
                        for row in saved}
                raise ValueError(f'Original sprite aliases changed or distinct frames became identical {path}: '
                                 f'{[(i,group) for i,group in same.items() if group]}')
            scope = {'nativePath':path,'sourcePacked':True,'sourceLoose':False,'sourceSha256':IO['digest'](stock)}
            items.append({**scope,**IO['write'](HERE/Path(path).name,binary,check),'frames':saved})
            sources.append({**scope,'sourcePackageEntry':entry,'sourceCompressedSha256':stream,'metadata':metadata})
            evidence.append({'nativePath':path,'phaseCount':count,'nativeAliases':aliases,'frames':frame_rows})
        visual_checks,contact = combined(action,poses,shared[action],check)
        contacts[action] = {'readback':contact,'coverCheck':visual_checks}
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'assignment':bindings,'directionOrder':DIRECTIONS,
                    'generation':master,'resources':evidence,'composition':contacts},check)
    return items,sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--base-data',type=Path,default=ORIGINAL)
    parser.add_argument('--overlay',choices=('zhang-head-fixture-v1','zhang-head-live-v1'),default='zhang-head-fixture-v1')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    items,sources = build(args.verify_client,args.check)
    package,index,rows = FIT['package'](args.base_data)
    by_path = GUAN['record_index'](rows)
    for src in sources:
        entry = by_path[src['nativePath']]
        raw,stream = READER.unpack_resource(package,entry)
        if (entry,IO['digest'](raw),stream)!=(src['sourcePackageEntry'],src['sourceSha256'],src['sourceCompressedSha256']):
            raise ValueError('Proposed base changed Role16 private frame source '+src['nativePath'])
    original_package,_,original_rows = FIT['package'](ORIGINAL)
    original_entries = GUAN['record_index'](original_rows)
    for path in PUBLIC.values():
        core,_ = READER.unpack_resource(package,by_path[path])
        reference,_ = READER.unpack_resource(original_package,original_entries[path])
        if core!=reference:
            raise ValueError('The proposed base changed the shared skull used in the layering proof '+path)
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    source_ref = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Zhang Fei hair, face, and headwrap layers',
                               'sourceContract':source_ref,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified six Zhang Fei assets, 84 native positions, four directions, and hidden rear face artwork.')


if __name__=='__main__':
    main()
