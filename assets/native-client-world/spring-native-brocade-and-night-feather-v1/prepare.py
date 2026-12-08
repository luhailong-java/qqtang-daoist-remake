"""Register two original surrounding garments in the native 4-stand, 24-walk BGRA format."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-next-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
CAP, CODEC, HEAD, IO, READER, SHOP, WARDROBE = (
    BASE[name] for name in ('CAP','CODEC','HEAD','IO','READER','SHOP','WARDROBE')
)
GARMENTS = {4565: (63, PAINT['brocade']), 4642: (66, PAINT['feather'])}
TRANSACTION = HERE / 'brocade-and-night-feather-loose-v1'


def native_geometry(raw, count, path):
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (meta['version'] != 65537 or meta['directions'] != 4 or meta['frameCount'] != count
            or meta['declaredCanvas'] != [100,100] or meta['trailingByteLength']
            or any(f['empty'] or f['pixelMode'] != 8 for f in meta['frames'])):
        raise ValueError(f'Unexpected BGRA contract for {path}')
    return meta


def fit(paint, old, checks):
    alpha = old.getchannel('A')
    _, bounds, old_area = BASE['alpha_box'](alpha,32)
    left, top, right, bottom = bounds
    width,height = right-left,bottom-top
    cap = Image.new('L', old.size, 255)
    for level, face, _,_,_ in checks:
        old_support = alpha.point(lambda value: 255 if value >= level else 0)
        exposed = ImageChops.multiply(face, ImageChops.invert(old_support))
        cap = ImageChops.darker(cap, exposed.point(lambda value: level-10 if value else 255))
    cut = paint.crop(paint.getchannel('A').getbbox())
    for sx,sy in ((1,1),(1,.96),(.97,1),(.97,.97),(1,.91),(.93,.96),(.93,.92)):
        w,h=max(1,round(width*sx)),max(1,round(height*sy))
        fixed=BASE['resize'](cut,(w,h))
        for dx,dy in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-2,0),(2,0)):
            x,y=left+(width-w)//2+dx,bottom-h+dy
            if min(x,y)<0 or x+w>old.width or y+h>old.height:
                continue
            new=Image.new('RGBA',old.size)
            new.alpha_composite(fixed,(x,y))
            own_alpha = ImageChops.darker(new.getchannel('A'),cap)
            new.putalpha(own_alpha)
            observed = {level:BASE['alpha_box'](own_alpha,level) for level in (32,128)}
            _,box,area = observed[32]
            if (not box or not .50 <= area/old_area <= 1.42
                    or max(abs(a-b) for a,b in zip(box,bounds,strict=True))>5):
                continue
            if all(WARDROBE['overlap'](observed[level][0],face)<=face_cap and
                   (touch<8 or WARDROBE['overlap'](observed[level][0],torso)>=max(2,round(.29*touch)))
                   for level,face,torso,face_cap,touch in checks):
                return new, {'sourceWindow':bounds, 'fittedWindow':box, 'insideNativeXYWH':[x,y,w,h]}
    raise ValueError('The original garment and actor windows need a different registered painting')


def write_route(path, old, meta, frames, output, check):
    art, after, decoded = CODEC['replace_frames'](old, frames)
    if (IO['framing'](old, meta['frames']) != IO['framing'](art, after['frames'])
            or len(old) != len(art)):
        raise ValueError(f'Changed native garment container outside pixel data for {path}')
    cels = [im for _, im in decoded]
    encoded = IO['write'](output / Path(path).name, art, check)
    pngs = [{'index': i, **IO['png_write'](output / f'{i:02}.png', cel, check)}
            for i,cel in enumerate(cels)]
    original = {'nativePath':path,'sourceSha256':IO['digest'](old),'sourceLoose':True,'sourcePacked':False}
    return cels, {**original, **encoded,'frames':pngs}, {**original,'metadata':meta}


def standing_review(item, phases, frames, actors, orders):
    board=Image.new('RGB',(4*106,108),'#273a31')
    labels=ImageDraw.Draw(board)
    actor=next(iter(actors.values()))['stand']
    for q,(picture,frame) in enumerate(zip(phases,frames,strict=True)):
        tile=Image.new('RGBA',(100,100),'#43644f')
        model=WARDROBE['at_camera'](actor,q,0,'stand')
        for part in orders['stand'][q]:
            if part in model:
                sprite,offset=model[part]
                tile.alpha_composite(sprite,tuple(offset))
        tile.alpha_composite(picture,tuple(frame['frameOffset']))
        board.paste(tile,(q*106+2,5))
        labels.text((q*106+3,0),f'{item} · {q:02}',fill='#ffedcc')
    return board


def build(readback, check):
    registry = IO['read'](HEAD['CATALOG'])
    catalog = {row['item_id']:row for row in registry['items']}
    inventory = {row['itemId']:row for row in IO['read'](BASE['WARE'])['items'] if row['category']=='ear'}
    icons = {row['itemId']:row for row in IO['read'](BASE['ART'])['items']}
    actor_pin,actors,samples = BASE['actor_data']()
    pinfile=HERE/'selection.json'
    if readback:
        checked = IO['read'](readback)
        adopted={r['nativePath'].casefold():r['installedSha256'] for r in checked['resources']}
        values=[]
        for item,(resource,_) in GARMENTS.items():
            paths=[f'object/ear/ear{resource}_{action}.img' for action in ('stand','walk')]
            icon=inventory[item]
            if any(p in adopted for p in paths) or adopted.get(icon['nativePath'].casefold()) != icon['sha256']:
                raise ValueError(f'{item}: artwork already installed or original inventory identity missing')
            values.append({'itemId':item,'paths':paths,'iconInstalledSha256':icon['sha256']})
        planned={'readback':IO['record'](readback.resolve()),'items':values}
    else:
        planned=IO['read'](pinfile)
    selection=IO['json_write'](pinfile,planned,check)
    built,sources,evidence,before=[],[],[],{}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix=HEAD['PREFIX']
        layer=archive.read(prefix+BASE['LAYER_Z'])
        if IO['digest'](layer) != actor_pin['layerDepthConfig']['sha256']:
            raise ValueError('Native layer depths changed')
        rules = HEAD['RawConfigParser']()
        rules.read_string(layer.decode('gb18030'))
        for action in ('stand','walk'):
            for direction in ('right','up','left','down'):
                if rules.getint(action,f'ear_z_{direction}') <= max(
                    rules.getint(action,f'{part}_z_{direction}') for part in ('hair','face','body','cloth')
                ):
                    raise ValueError('The native surrounding garment is not overlaid on the actor')
        idx=archive.read(prefix+'data/object.idx')
        packed={e['path'].replace('\\','/').casefold() for e in READER.parse_index(
            idx,archive.getinfo(prefix+'data/object.pkg').file_size)['entries']}
        shop=archive.read(SHOP['SHOP'])
        offers,_=SHOP['shop_routes'](shop)
        if (registry['sourceArchiveSha256'] != READER.ARCHIVE_SHA256 or
                IO['digest'](archive.read(registry['sourceMember']))!=registry['sourceMemberSha256']):
            raise ValueError('Fixed source or original equipment catalog identity changed')
        for selected in planned['items']:
            item=selected['itemId']
            resource, painter=GARMENTS[item]
            paths = selected['paths']
            expected = [f'object/ear/ear{resource}_{action}.img' for action in ('stand','walk')]
            if (paths != expected or not set(paths)<=set(catalog[item]['installed_files']) or
                    set(paths)&packed or item not in offers):
                raise ValueError(f'{item}: registered loose native paths or original store route differ')
            stand_path,walk_path=paths
            stand_raw,walk_raw=(archive.read(prefix+p) for p in paths)
            stand_meta=native_geometry(stand_raw,4,stand_path)
            walk_meta=native_geometry(walk_raw,24,walk_path)
            walk_old,repeats,mirrors=CAP['repeat_and_mirror'](walk_raw,walk_meta)
            stand_old,stand_reps,stand_mirrors=CAP['repeat_and_mirror'](stand_raw,stand_meta)
            phase0=[0,6,12,18]
            for i,j in enumerate(phase0):
                stand=stand_old[i]
                walk=walk_old[j]
                if (stand.size != walk.size or stand.tobytes()!=walk.tobytes() or
                        stand_meta['frames'][i]['frameOffset']!=walk_meta['frames'][j]['frameOffset']):
                    raise ValueError(f'{item}: native stand and base walk phase differ at direction {i}')
            groups,audits=BASE['constraints'](walk_meta['frames'],walk_old,repeats,mirrors,samples)
            painted, poses={},{}
            for slot,rep in enumerate(repeats):
                if rep!=slot:
                    painted[slot]=painted[rep]
                    poses[slot]={'repeatOf':rep}
                elif slot in mirrors:
                    painted[slot]=ImageOps.mirror(painted[mirrors[slot]])
                    poses[slot]={'mirrorOf':mirrors[slot]}
                else:
                    direction,beat=divmod(slot,6)
                    try:
                        painted[slot],poses[slot]=fit(painter(direction,beat),walk_old[slot],groups[slot])
                    except ValueError as error:
                        raise ValueError(f'{item} slot {slot}: {error}') from error
            target=HERE/str(item)
            walk_frames, walk_record, walk_source = write_route(walk_path,walk_raw,walk_meta,painted,target/'walk',check)
            stand_frames, stand_record, stand_source = write_route(
                stand_path,stand_raw,stand_meta,{i:painted[j] for i,j in enumerate(phase0)},target/'stand',check)
            audit=BASE['validate'](repeats,mirrors,walk_frames,audits)
            stand_audit=BASE['validate'](stand_reps,stand_mirrors,stand_frames,[
                [check for check in audits[j] if check[1]=='stand'] for j in phase0])
            if any(stand_frames[i].tobytes()!=walk_frames[j].tobytes() for i,j in enumerate(phase0)):
                raise ValueError(f'{item}: output stand and walk base phase pixels differ')
            walk_review=IO['png_write'](target/'walk-contact.png',BASE['review'](
                item,walk_frames,walk_meta['frames'],actors,actor_pin['registration']['layerOrders']),check)
            stand_review=IO['png_write'](target/'stand-contact.png',standing_review(
                item,stand_frames,stand_meta['frames'],actors,actor_pin['registration']['layerOrders']),check)
            _, provenance = own_art(item,icons,inventory)
            evidence.append({'itemId':item,'resourceId':resource,'shopEntries':offers[item],
                             'standContact':stand_review,'walkContact':walk_review,'poses':poses,
                             'walkRiderAndFace':audit,'standRiderAndFace':stand_audit,**provenance})
            built.extend((stand_record,walk_record))
            sources.extend((stand_source,walk_source))
            before.update(zip(paths,(stand_raw,walk_raw),strict=True))

    art = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':selection,'items':evidence,
        'shopSha256':IO['digest'](shop),'nativeDrawOrderSha256':IO['digest'](layer),'nativeRuntimeVerified':False},check)
    source = IO['json_write'](TRANSACTION/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':registry['sourceArchiveSha256'],'items':sources},check)
    manifest = TRANSACTION/'manifest.json'
    receipt = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source,
       'renderEvidence':art,'items':built},check)
    print(f'{len(evidence)} original surrounding garments, {len(built)} paths, {sum(len(r["frames"]) for r in built)} frames')
    return manifest,receipt,before,built


def own_art(item, icons, inventory):
    impl = BASE['own_art']
    impl.__globals__['ITEMS'] = {item: resource for item,(resource,_) in GARMENTS.items()}
    return impl(item,icons,inventory)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    result=build(args.from_readback,args.check)
    if args.fixture:
        CAP['exercise'](*result,args.check)


if __name__=='__main__':
    main()
