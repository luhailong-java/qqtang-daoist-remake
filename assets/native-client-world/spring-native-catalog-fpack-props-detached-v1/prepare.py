"""Stage separately painted mirror, gem, toy and racket parts at their native mounts."""

import argparse
from configparser import ConfigParser
from math import hypot
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent/'spring-native-catalog-fpack-props-v1/prepare.py'))
IO, BACK, SHARED, HALO, FIT, WORLD, FOOT, READER, SHOP, CELLS, WINGS = (
    BASE[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','FOOT','READER','SHOP','CELLS','WINGS')
)
MASK, CODEC, LEVELS = (CELLS[k] for k in ('MASK','CODEC','LEVELS'))
ITEMS = (2173,2290,2388,3766)


def painted_parts(art, ident):
    part = CELLS['part']
    if ident == 2173:
        return part(art,(0,0,1,.91)), None
    if ident == 2388:
        # The pink chest ornament supplies the independent floating heart color.
        return art, part(art,(.27,.58,.74,.84))
    if ident == 3766:
        feathers = part(art,(0,.21,.34,.58))
        racket = art.copy()
        alpha = art.getchannel('A')
        ImageDraw.Draw(alpha).rectangle((0,round(art.height*.21),round(art.width*.34),round(art.height*.58)),fill=0)
        # Keep the painted string highlights through the mesh openings and preserve the gold rim.
        rgba = art.load()
        mesh = alpha.load()
        for y in range(round(art.height*.53)):
            for x in range(round(art.width*.37),art.width):
                red,green,blue,_ = rgba[x,y]
                if green >= red+12 and blue >= red-13:
                    highlight = max(0,min(red,green,blue)-154)
                    mesh[x,y] = min(mesh[x,y],16+highlight*3)
        racket.putalpha(alpha)
        return CELLS['TRIM'](racket),feathers
    return art,None


def mirror_glow(size, outer):
    glow = Image.new('RGBA',size)
    x,y,r,b = outer
    cx,cy = (x+r-1)/2,(y+b-1)/2
    rx,ry = (r-x)/2,(b-y)/2
    pixels = glow.load()
    for py in range(size[1]):
        for px in range(size[0]):
            radius = hypot((px-cx)/rx,(py-cy)/ry)
            if radius < 1.25:
                power = 1-radius/1.25
                pixels[px,py] = (103,203,245,round(123*power**.88))
    return glow


def owned_emission(size, placements, heart):
    bits = Image.new('RGBA',size)
    for placement in placements:
        x,y,r,b = placement['box']
        if r-x >= 6 and b-y >= 5:
            decoration = FIT['pose_window'](heart,size,placement['box'],2.1)
            if decoration:
                bits.alpha_composite(decoration)
        elif placement['pixels'] >= 3:
            draw = ImageDraw.Draw(bits)
            cx,cy = (x+r-1)//2,(y+b-1)//2
            draw.line((cx,y,cx,b-1),fill='#f7a2c7',width=1)
            draw.line((x,cy,r-1,cy),fill='#f7a2c7',width=1)
            draw.point((cx,cy),fill='#fff3c1')
    return bits


def shuttle_mount(original):
    white = Image.new('L',original.size)
    raw = original.load()
    mask = white.load()
    for y in range(original.height):
        for x in range(original.width):
            red,green,blue,opacity = raw[x,y]
            if opacity >= 128 and min(red,green,blue) >= 170 and max(red,green,blue)-min(red,green,blue) <= 43:
                mask[x,y] = 255
    shapes = CELLS['component_layout'](white)
    return next((r['box'] for r in shapes if 9 <= r['pixels'] <= 180),None)


def position(parts, original, ident, row, limits):
    artwork,detail = parts
    masks = [MASK(original,k) for k in LEVELS]
    outer,solid = (m.getbbox() for m in masks)
    if outer is None:
        return Image.new('RGBA',original.size),{'phase':'transparent source'}
    if solid is None:
        solid = outer
    native_mode = row['pixelMode']
    clusters = CELLS['component_layout'](masks[0])
    major = clusters[0]['box']
    surface = (solid if ident == 2173 else major if ident == 2388 else outer)
    halo = None
    if ident == 2173 and masks[0].histogram()[255] > 1.65*masks[1].histogram()[255]:
        halo = mirror_glow(original.size,outer)
    sparks = owned_emission(original.size,clusters[1:],detail) if ident == 2388 else None
    shuttle = shuttle_mount(original) if ident == 3766 else None
    best = None

    def consider(art,how):
        nonlocal best
        if art is None:
            return
        canvas = halo.copy() if halo else Image.new('RGBA',original.size)
        canvas.alpha_composite(art)
        if sparks is not None:
            canvas.alpha_composite(sparks)
        if shuttle:
            inlay = FIT['pose_window'](detail,original.size,shuttle,2.8)
            if inlay:
                canvas.alpha_composite(inlay)
        limited = FIT['clear_face_edge'](canvas,limits,native_mode)
        if limited is None:
            return
        score = FIT['evaluate'](limited,masks,limits,native_mode)
        if score is not None and (best is None or score > best[0]+.004):
            best = score,limited,how

    for flip in (False,True):
        for angle in (0,18,-18,35,-35,58,-58,83,-83):
            turned = FIT['transform'](artwork,angle,flip)
            for width in (1,.87,.74):
                if ident == 2290:
                    two_lights = Image.new('RGBA',original.size)
                    for group in clusters:
                        if group['pixels'] >= 35:
                            placed = FIT['pose_window'](turned,original.size,group['box'],3.2,amount=width)
                            if placed:
                                two_lights.alpha_composite(placed)
                    consider(two_lights,{'phase':'independent gem mounts','angle':angle,'flip':flip,'scale':width})
                else:
                    placed = FIT['pose_window'](turned,original.size,surface,3.2,amount=width)
                    consider(placed,{'phase':'detached emission and solid member','angle':angle,'flip':flip,'scale':width})
        if ident == 3766 and (best is None or best[0] < .52):
            for angle in (0,25,-25,48,-48,70,-70):
                for factor in (.83,1,1.14):
                    placed = CELLS['contoured_art'](artwork,original,angle,flip,'column',True,factor)
                    consider(placed,{'phase':'independent shuttle and recessed handle','angle':angle,'flip':flip,'width':factor})
    if best is None or best[0] < .48:
        raise ValueError(f'frame {row["index"]}: '+(f'overlap {best[0]:.3f}' if best else 'extra face occlusion'))
    score,paint,details = best
    return paint,{**details,'overlap':round(score,4),'separateHalo':halo is not None,
                  'separateShuttle':shuttle,'separateEmissions':len(clusters)-1 if sparks is not None else 0}


def render(raw, ident, art, actors, depth):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    if (meta['declaredCanvas'],meta['directions'],meta['frameCount'],meta['trailingByteLength']) != ([100,100],4,24,0):
        raise ValueError('separate native envelope')
    rows = [r for r in meta['frames'] if not r['empty']]
    original = {r['index']:CODEC['decode_native_frame'](raw,r) for r in rows}
    reuse,links = {},{}
    for r in rows:
        i = r['index']; sprite = original[i]; opposite = i-12
        peer = reuse.setdefault((sprite.size,sprite.tobytes()),i)
        if peer != i:
            root,mirror = links[peer][:2]
        elif 12 <= i < 18 and opposite in original and sprite.size == original[opposite].size and sprite.tobytes() == ImageOps.mirror(original[opposite]).tobytes():
            root,mirror = links[opposite][0],True
        else:
            root,mirror = i,False
        links[i] = root,mirror,peer
    limits = FIT['alpha_limits'](rows,original,6,links,actors,depth)
    parts = painted_parts(art,ident)
    candidate,placement = {},{}
    for row in rows:
        i = row['index']
        if links[i][0] == i:
            pose,placement[i] = position(parts,original[i],ident,row,limits.get(i,()))
            direction,beat = divmod(i,6)
            candidate[i] = BACK['BACK']['light'](pose,beat,direction)
    frames = {i:ImageOps.mirror(candidate[root]) if mirror else candidate[root] for i,(root,mirror,_) in links.items()}
    binary,_,readback = CODEC['replace_frames'](raw,frames)
    replacement,_ = CODEC['inspect_native'](binary,metadata_only=True)
    if IO['framing'](raw,rows) != IO['framing'](binary,[r for r in replacement['frames'] if not r['empty']]):
        raise ValueError('native nonpixel data differs')
    actual, observed, info = {},{},[]
    for row,picture in readback:
        i = row['index']; root,mirrored,repeat = links[i]
        if observed.setdefault((picture.size,picture.tobytes()),i) != repeat:
            raise ValueError(f'frame {i} decoded source reuse changed')
        if mirrored and picture.tobytes() != ImageOps.mirror(actual[root]).tobytes():
            raise ValueError(f'frame {i} decoded native orientation lost its mirror')
        base = [MASK(original[i],k) for k in LEVELS]
        overlap = BACK['silhouette_score'](base,picture)
        if base[0].getbbox() and overlap < .48:
            raise ValueError(f'frame {i} decoded placement reaches {overlap:.3f}')
        if i == root and FIT['evaluate'](picture,base,limits.get(root,()),8) is None:
            raise ValueError(f'frame {i} decoded image adds face overlap')
        actual[i] = picture
        face = [{'actor':name,'alpha':t,'source':allowed,
                 'rendered':FIT['ImageChops'].darker(MASK(actual[root],t),window).histogram()[255]}
                for name,t,window,allowed in limits.get(root,())]
        info.append({'index':i,'offset':row['frameOffset'],'reuse':repeat,'mirrorOf':root if mirrored else None,
                     'placement':placement[root],'alphaOverlap':round(overlap,4),'faceCoverage':face})
    return binary,meta,actual,info


def build(baseline, check, probe=False):
    path = HERE/'selection.json'
    registry = IO['read'](BACK['CATALOG'])
    icons = {r['nativePath']:r for r in IO['read'](WINGS['ENGINE']['ICONS'])['items']}
    declared = WINGS['select'](baseline,registry,icons,ITEMS) if baseline else IO['read'](path)
    chosen = IO['record'](baseline.resolve()) if probe else IO['json_write'](path,declared,check)
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    assets, contracts, reports, gallery, pending, originals = [],[],[],[],[],{}
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('fixed native catalog changed')
        fixed_index = archive.read(prefix+'data/object.idx')
        size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {r['path'].replace('\\','/').casefold() for r in READER.parse_index(fixed_index,size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        layers_path = BACK['BACK']['LAYER_PATH']
        raw_layers = archive.read(prefix+layers_path)
        config = ConfigParser(interpolation=None)
        config.read_string(raw_layers.decode('gb18030'))
        layers = {act:{d:{p:config.getint(act,f'{n}_z_{d}') for p,n in WINGS['ENGINE']['PARTS']}
                  for d in SHARED['DIRECTIONS']} for act in ('stand','walk')}
        for item in declared['items']:
            ident = item['itemId']; paths = item['nativePaths']
            if ident not in offers or any(p.casefold() in packed for p in paths):
                raise ValueError(f'{ident} unavailable fixed route')
            art, origin = BACK['own_art'](item,icons)
            pair, cache = [],{}
            try:
                for p in paths:
                    action = Path(p).stem.rsplit('_',1)[1]
                    raw = archive.read(prefix+p)
                    key = IO['digest'](raw),repr(layers[action])
                    if key not in cache:
                        cache[key] = render(raw,ident,art,actors,layers[action])
                    pair.append((p,action,raw,*cache[key]))
            except ValueError as exc:
                pending.append({'itemId':ident,'nativePaths':paths,'reason':str(exc)})
                print(ident,str(exc),flush=True)
                continue
            if probe:
                print(ident,'pass',flush=True)
                continue
            actions = []
            for p,action,raw,binary,meta,frames,notes in pair:
                folder = HERE/str(ident)/action
                record = {'nativePath':p,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
                write = IO['write'](folder/Path(p).name,binary,check)
                frame_files = [{'index':i,**IO['png_write'](folder/f'{i:02}.png',picture,check)} for i,picture in frames.items()]
                assets.append({**record,**write,'frames':frame_files})
                contracts.append({**record,'metadata':meta})
                originals[p] = raw
                actions.append({'nativePath':p,'frames':notes})
            _,_,_,_,meta,frames,_ = pair[0]
            gallery.append((ident,meta,frames))
            reports.append({'itemId':ident,'originalArt':origin,'actions':actions})
    if probe:
        return
    previews = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',FIT['contact'](gallery[i:i+6],actors,layers['stand']),check)
                for i in range(0,len(gallery),6)]
    evidence = IO['json_write'](HERE/'render-evidence.json',{'selection':chosen,'items':reports,'pending':pending,
                'mountDepth':{'nativePath':layers_path,'sha256':IO['digest'](raw_layers),'layers':layers},
                'shopSha256':IO['digest'](shop),'preview':previews},check)
    source = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                           'items':contracts},check)
    manifest = HERE/'manifest.json'
    result = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source,
                             'renderEvidence':evidence,'items':assets},check)
    print(f'{len(reports)} original props, {len(assets)} routes, {sum(len(r["frames"]) for r in assets)} frame positions')
    return manifest,result,originals,assets


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    parser.add_argument('--probe',action='store_true')
    args = parser.parse_args()
    result = build(args.from_readback,args.check,args.probe)
    if not args.probe and args.fixture:
        WORLD['exercise'](*result,args.check)
    if not args.probe and args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,result[2])
