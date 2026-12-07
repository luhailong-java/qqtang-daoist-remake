"""Author the six packed original qi fist and moon-scythe effects."""

import argparse
import ast
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIT = runpy.run_path(str(ROOT/'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = runpy.run_path(str(ROOT/'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
STOCK = FIT['ORIGINAL']
CODEC = IO['NATIVE']
READER = CODEC['reader']
PREFIX = 'QQTang-Local/runtime/client-patched/'
RESOURCES = {
    84: ('fist', 0, 18, 'qi-fist-horizontal', (31,103,81)),
    85: ('fist', 1, 19, 'qi-fist-down', (31,103,81)),
    86: ('fist', 2, 19, 'qi-fist-up', (31,103,81)),
    93: ('scythe', 0, 7, 'moon-scythe', (61,34,92)),
    96: ('scythe', 1, 15, 'shared-horizontal-wind', (46,79,74)),
    97: ('scythe', 2, 10, 'shared-vertical-wind', (46,79,74)),
}
TRACKS = {
    'qiquan_LEFT': (84,96), 'qiquan_RIGHT': (84,96),
    'qiquan_DOWN': (85,97), 'qiquan_UP': (86,97),
    'siwangliandao_LEFT': (93,96), 'siwangliandao_RIGHT': (93,96),
    'siwangliandao_DOWN': (93,97), 'siwangliandao_UP': (93,97),
}
# Between phase keys, native apertures change by only a few pixels. The same
# cycle revisits onset rather than restarting as a jump on the second loop.
CYCLE = (0,.31,.65,.97,1.28,1.61,1.95,2.18,2.45,2.73)
ROW_BOUNDS = {'fist': (0,220,471,724), 'scythe': (0,418,836,1254)}


def normalize_path(path):
    return path.replace('\\','/').casefold()


def read_effects(client):
    proof = {}
    with ZipFile(FIT['ARCHIVE']) as archive:
        executable = archive.read(PREFIX+'Client.exe')
        label = re.compile(rb'[\'"]magic(84|85|86|93|96|97)[\'"]')
        for member in archive.namelist():
            if not member.startswith(PREFIX+'effect/') or not member.endswith('.eff'):
                continue
            stem = Path(member).stem
            raw = archive.read(member)
            if stem not in TRACKS:
                if label.search(raw):
                    raise ValueError('Unexpected shared consumer needs coverage: '+member)
                continue
            native_path = 'effect/'+stem+'.eff'
            if stem.encode() + b'.eff' not in executable:
                raise ValueError('Unbound client executable effect '+native_path)
            if client and (client/native_path).read_bytes()!=raw:
                raise ValueError('Current client effect descriptor has changed '+native_path)
            version, tracks, drawing_order = ast.literal_eval(raw.decode('ascii'))
            if version!=9 or tuple(track[0] for track,_ in tracks)!=TRACKS[stem]:
                raise ValueError('Native track structure differs '+native_path)
            track_proof = []
            for track,keys in tracks:
                ident,(source_name,start,delay,_),*_ = track
                if source_name!=f'magic{ident}' or start!=0 or delay<=0:
                    raise ValueError('Unexpected source label or frame interval')
                track_proof.append({'imageId':ident,'label':source_name,'intervalMs':delay,'keys':keys})
            proof[stem] = {'path':native_path,'archiveMember':member,'sha256':IO['digest'](raw),
                           'version':version,'tracks':track_proof,'drawOrder':drawing_order}
        if client and IO['digest']((client/'Client.exe').read_bytes())!=IO['digest'](executable):
            raise ValueError('The current executable consumer differs from the archive')
    if proof.keys()!=TRACKS.keys():
        raise ValueError('All eight exact-case directional descriptors must be present')
    return proof, IO['digest'](executable)


def source_crop(tile, family, row):
    width,height = tile.size
    pixels = list(tile.get_flattened_data())
    if family=='fist':
        # Separate the generated bands before registering to native apertures.
        # Recover the luminous ivory adjacent to colored painted edges while
        # dropping the neutral matte that bridges the atlas rows.
        signal = Image.frombytes('L',tile.size,bytes(
            min(a,max(0,max(r,g,b)-min(r,g,b)-8)*11) for r,g,b,a in pixels))
        nearby = signal.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(3))
        alpha = Image.frombytes('L',tile.size,bytes(
            round(a*max(s,min(255,max(0,n-46)*1.2))/255)
            for (_,_,_,a),s,n in zip(pixels,signal.tobytes(),nearby.tobytes(),strict=True)))
    else:
        # The alpha median removes single-pixel export speckle around the
        # colored crescent and ribbons without tracing a new silhouette.
        alpha = tile.getchannel('A').filter(ImageFilter.MedianFilter(5))
        alpha = alpha.point(lambda a: 0 if a<26 else min(255,(a-26)*255//192))
    bounds = alpha.point(lambda a:255 if a>=62 else 0).getbbox()
    if not bounds or width*height<10000:
        raise ValueError(f'Missing isolated art in {family} row {row}')
    tile.putalpha(alpha)
    return tile.crop(bounds), bounds


def load_master(family):
    path = HERE/f'{family}-master.png'
    receipt_path = path.with_suffix('.png.generation.json')
    receipt = IO['read'](receipt_path)
    if IO['record'](path)['sha256']!=receipt['sha256']:
        raise ValueError('ImageGen master changed '+family)
    for ref in [receipt['prompt'],*receipt['references']]:
        if IO['record'](ROOT/ref['file'])['sha256']!=ref['sha256']:
            raise ValueError('Master input changed '+ref['file'])
    with Image.open(path) as file:
        if file.mode!='RGBA' or file.height!=ROW_BOUNDS[family][-1] or file.getchannel('A').getextrema()[0]!=0:
            raise ValueError('Unexpected RGBA master size '+family)
        image = file.copy()
    tiles = []
    for row,(top,bottom) in enumerate(zip(ROW_BOUNDS[family],ROW_BOUNDS[family][1:])):
        phase = []
        for col in range(3):
            cell = (col*image.width//3,top,(col+1)*image.width//3,bottom)
            tile, crop = source_crop(image.crop(cell),family,row)
            phase.append((tile,{'masterCellLTRB':cell,'cleanedCropLTRB':crop}))
        tiles.append(phase)
    return tiles, {'master':IO['record'](path),'generation':IO['record'](receipt_path)}


def positions(bounds, width):
    left,top,right,bottom = bounds
    return [y*width+x for y in range(top,bottom) for x in range(left,right)]


def edge_points(bounds, width, rank):
    left,top,right,bottom = bounds
    sides = ((y*width+left for y in range(top,bottom)),
             (y*width+right-1 for y in range(top,bottom)),
             (top*width+x for x in range(left,right)),
             ((bottom-1)*width+x for x in range(left,right)))
    return {max(side,key=rank.__getitem__) for side in sides}


def fit_opacity(core, old_alpha, fill, *, qi_hand):
    # Stock inputs to this operation are two boxes and an opacity histogram.
    # All pixel placement is ranked from the original painted piece.
    width,height = core.size
    alpha = core.getchannel('A')
    blur = alpha.filter(ImageFilter.GaussianBlur(max(2,min(width,height)*.075)))
    outer = alpha.filter(ImageFilter.GaussianBlur(max(3,min(width,height)*.15)))
    pixels = list(core.get_flattened_data())
    if qi_hand:
        # The hand has few strong-alpha pixels. Give those to the face of
        # the knuckles rather than the surrounding soft painted cloud.
        rank = [a*16+b*5+c*5+min(r,g,blue)*a//31 for (r,g,blue,a),b,c in
                zip(pixels,blur.tobytes(),outer.tobytes(),strict=True)]
    else:
        rank = [a*2+b*9+c*20 for a,b,c in zip(alpha.tobytes(),blur.tobytes(),outer.tobytes(),strict=True)]
    values = old_alpha.histogram()
    dst = bytearray(width*height)
    for start,stop in ((32,256),(8,32),(1,8)):
        levels = [a for a in range(start,stop) for _ in range(values[a])]
        if not levels:
            continue
        bounds = old_alpha.point(lambda a:255 if a>=start else 0).getbbox()
        space = [p for p in positions(bounds,width) if not dst[p]]
        if len(space)<len(levels):
            raise ValueError('Native alpha histogram exceeds its own aggregate aperture')
        anchors = sorted(edge_points(bounds,width,rank).intersection(space))
        if len(anchors)>len(levels):
            raise ValueError('The visible native aperture has too few edge pixels')
        for point,value in zip(anchors,levels):
            dst[point] = value
        eligible = sorted((p for p in space if not dst[p]),key=rank.__getitem__,reverse=True)
        for point,value in zip(eligible,reversed(levels[len(anchors):])):
            dst[point] = value
    rgba = bytearray(core.width*core.height*4)
    for i,(r,g,b,a) in enumerate(pixels):
        weight = min(1,a/116)
        color = tuple(round(base+(value-base)*weight) for base,value in zip(fill,(r,g,b),strict=True))
        rgba[i*4:i*4+4] = bytes((*color,dst[i]))
    return Image.frombytes('RGBA',core.size,bytes(rgba))


def paint_frame(ident, tiles, index, original):
    family,_,_,_,fill = RESOURCES[ident]
    phase = CYCLE[index%len(CYCLE)] if ident!=93 else (0,.4,.9,1.35,1.83,2.15,2.55)[index]
    left = int(phase)
    mix = phase-left
    alpha = original.getchannel('A')
    x0,y0,x1,y1 = IO['measure'](original)['32']['bounds']
    sx,sy = x1-x0,y1-y0
    canvas = Image.new('RGBA',original.size)
    cells = [tiles[slot][1] for slot in (left,(left+1)%3)]
    painted = []
    for slot in (left,(left+1)%3):
        tile = tiles[slot][0]
        if ident==84:
            # The LEFT descriptor supplies +1 X scale, RIGHT uses -1.
            tile = ImageOps.mirror(tile)
        painted.append(tile.convert('RGBa').resize((sx,sy),Image.Resampling.LANCZOS))
    core = Image.blend(*painted,mix).convert('RGBA')
    canvas.paste(core,(x0,y0))
    art = fit_opacity(canvas,alpha,fill,qi_hand=family=='fist')
    return art, {'phase':phase,'sourceCells':cells,'paintAperture':[x0,y0,sx,sy]}


def build(client,check):
    eff,exe_hash = read_effects(client)
    original,_,rows = FIT['package'](STOCK)
    by_path = {normalize_path(row['path']):row for row in rows}
    masters = {key:load_master(key) for key in ROW_BOUNDS}
    items,sources,evidence = [],[],[]
    for ident,(family,row,count,purpose,_) in RESOURCES.items():
        native_path = f'object/magic/magic{ident:04d}.img'
        if client and (client/native_path).exists():
            raise ValueError('Loose resource would mask its packed slot '+native_path)
        stock_entry = by_path[native_path]
        stock,source_stream = READER.unpack_resource(original,stock_entry)
        metadata,_ = CODEC['inspect_native'](stock,metadata_only=True)
        if (metadata['version'],metadata['directions'],metadata['frameCount'])!=(65536,1,count):
            raise ValueError('Unexpected native frame structure '+native_path)
        pictures,baseline,registration = {},{},{}
        for frame in metadata['frames']:
            i = frame['index']
            if frame['empty'] or frame['pixelMode']!=3:
                raise ValueError('Expected a drawable mode-three native position')
            baseline[i] = CODEC['decode_native_frame'](stock,frame)
            pictures[i],registration[i] = paint_frame(ident,masters[family][0][row],i,baseline[i])
        binary,_,preview = CODEC['replace_frames'](stock,pictures)
        if IO['framing'](stock,metadata['frames'])!=IO['framing'](binary,metadata['frames']):
            raise ValueError('Exact frame headers, anchors or trailing bytes changed')
        paths=[]
        for frame,actual in preview:
            i = frame['index']
            source = baseline[i]
            if (actual.getchannel('A').histogram()!=source.getchannel('A').histogram()
                or IO['measure'](actual)!=IO['measure'](source)):
                raise ValueError(f'Native visibility tiers changed for {native_path} frame {i}')
            if actual.tobytes()==source.tobytes():
                raise ValueError('Legacy art remained in '+native_path)
            paths.append({'index':i,**IO['png_write'](HERE/'frames'/f'{ident:04d}'/f'{i:02d}.png',actual,check)})
        if len({frame['sha256'] for frame in paths})!=count:
            raise ValueError('Visually duplicate native frame exported '+native_path)
        entry = {'nativePath':native_path,'sourceSha256':IO['digest'](stock),'sourcePacked':True,'sourceLoose':False}
        items.append({**entry,**IO['write'](HERE/Path(native_path).name,binary,check),'frames':paths})
        sources.append({**entry,'sourcePackageEntry':stock_entry,'sourceCompressedSha256':source_stream,'metadata':metadata})
        evidence.append({'purpose':purpose,'nativePath':native_path,'frameCount':count,
                         'alphaHistogramAndA8A32AperturesPreserved':True,
                         'consumers':[key for key,ids in TRACKS.items() if ident in ids],
                         'frames':[{'art':frame,'registration':registration[frame['index']],
                                    'alpha':IO['measure'](baseline[frame['index']])} for frame in paths]})
    review = contact(items,check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'originalClientSha256':exe_hash,'effects':eff,
                     'masters':{key:info for key,(_,info) in masters.items()},'resources':evidence,'review':review},check)
    return items,sources


def contact(items,check):
    width,height = 720,996
    review = Image.new('RGB',(width,height),'#233933')
    pen = ImageDraw.Draw(review)
    for y,(item,(_,_,_,name,_)) in enumerate(zip(items,RESOURCES.values(),strict=True)):
        top = y*166
        pen.rectangle((360,top,719,top+163),fill='#b7a882')
        pen.text((10,top+8),name,fill='#f2e6c1')
        pen.text((370,top+8),name,fill='#354c43')
        for column,i in enumerate((0,len(item['frames'])//2,len(item['frames'])-1)):
            path = ROOT/item['frames'][i]['file']
            with Image.open(path) as image:
                view = image.copy()
            view.thumbnail((113,133),Image.Resampling.LANCZOS)
            x = column*120+(120-view.width)//2
            for offset in (0,360):
                review.paste(view,(offset+x,top+26+(133-view.height)//2),view)
    return IO['png_write'](HERE/'native-review.png',review,check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--overlay',choices=('qi-and-scythe-fixture-v1','qi-and-scythe-live-v1'),
                        default='qi-and-scythe-fixture-v1')
    args = parser.parse_args()
    items,sources = build(args.verify_client,args.check)
    data,index,packed = FIT['package'](args.base_data)
    lookup = {normalize_path(row['path']):row for row in packed}
    for src in sources:
        row = lookup[src['nativePath']]
        stock,stream = READER.unpack_resource(data,row)
        if (row,IO['digest'](stock),stream)!=(src['sourcePackageEntry'],src['sourceSha256'],src['sourceCompressedSha256']):
            raise ValueError('Packed source slot was changed in proposed base '+src['nativePath'])
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':IO['digest'](data)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    source = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Spring qi fist and moon-scythe FX',
                               'sourceContract':source,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print(f'{len(items)} packed original effects, {sum(len(row["frames"]) for row in items)} drawable frames.')


if __name__=='__main__':
    main()
