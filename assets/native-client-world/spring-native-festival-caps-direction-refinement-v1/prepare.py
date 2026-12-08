"""Fit revised original hats to the native front, back, and side attachment banks."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REAR = runpy.run_path(str(HERE.parent/'spring-native-festival-caps-rear-angles-v1/prepare.py'))
FOLLOW,CAP,HEAD,IO,CODEC,READER,WARDROBE,SHOP = (REAR[k] for k in
    ('FOLLOW','CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
ITEMS = (281,3622,2260,2699,1146,1147,4239)
HELD = set()
UNIT = 3


def rect(box):
    return tuple(v*UNIT for v in box)


def crop(source, box):
    return source.crop(rect(box))


def paste(board, source, source_box, target, mirror=False):
    x,y,r,b = rect(target)
    piece = crop(source,source_box)
    if mirror:
        piece = ImageOps.mirror(piece)
    board.alpha_composite(piece.convert('RGBa').resize((r-x,b-y),Image.Resampling.LANCZOS).convert('RGBA'),(x,y))


def painting():
    return Image.new('RGBA',(100*UNIT,100*UNIT))


def trim(image):
    bounds = image.getchannel('A').point(lambda a:255 if a>=36 else 0).getbbox()
    if not bounds:
        raise ValueError('No visible panel after airbrushing the original art')
    return image.crop(bounds)


def aviator_rear(original):
    board = painting()
    # The original red leather divider and fur seam turn around the rounded cap, above the open nape.
    paste(board,original,(14,7,43,27),(8,16,93,53),True)
    paste(board,original,(0,0,100,30),(0,0,100,39),True)
    paste(board,original,(0,58,26,100),(2,43,25,97),True)
    paste(board,original,(74,58,100,100),(75,43,98,97),True)
    cap_mask = Image.new('L',board.size)
    brush = ImageDraw.Draw(cap_mask)
    brush.ellipse(rect((5,3,95,72)),fill=255)
    brush.rounded_rectangle(rect((2,42,26,100)),radius=18,fill=255)
    brush.rounded_rectangle(rect((75,42,98,100)),radius=18,fill=255)
    mask = cap_mask.filter(ImageFilter.GaussianBlur(1)).point(lambda a:255 if a>180 else a)
    board.putalpha(ImageChops.multiply(board.getchannel('A'),mask))
    underline = painting()
    paste(underline,original,(45,3,54,20),(43,8,57,52))
    paste(underline,original,(15,26,35,34),(19,48,81,62))
    # The narrow stitched cap edge and soft ear flaps leave the wearer visible from behind.
    board.alpha_composite(underline)
    return trim(board)


def mouse_front(original):
    board = painting()
    # The hat rim rises above the brows while the two original bell strips sit at the temples.
    paste(board,original,(0,0,100,59),(0,0,100,47))
    paste(board,original,(3,49,27,100),(1,46,23,99))
    paste(board,original,(73,49,97,100),(77,46,99,99))
    cut = Image.new('L',board.size)
    d = ImageDraw.Draw(cut)
    d.ellipse(rect((23,35,77,92)),fill=255)
    board.putalpha(ImageChops.subtract(board.getchannel('A'),cut.filter(ImageFilter.GaussianBlur(1.6))))
    return trim(board)


def sunhat(original,north):
    board = painting()
    # The original woven hat has a raised right rim. Reposition the weave and flower
    # collar as separate parts so they do not slide down over the wearer's face.
    if north:
        paste(board,original,(36,8,74,44),(16,6,84,55),True)
        paste(board,original,(57,22,91,57),(4,33,96,65),True)
        paste(board,original,(4,12,54,73),(56,18,98,68),True)
    else:
        paste(board,original,(41,6,84,50),(21,3,81,49))
        paste(board,original,(47,33,100,70),(0,26,100,55))
        paste(board,original,(0,10,47,74),(3,2,48,61))
        paste(board,original,(5,59,25,100),(5,50,23,85))
    return trim(board)


def baseball_rear(original):
    board = painting()
    paste(board,original,(29,0,100,78),(5,2,95,74),True)
    paste(board,original,(58,64,97,91),(2,57,98,88),True)
    clip = Image.new('L',board.size)
    ImageDraw.Draw(clip).ellipse(rect((0,1,100,96)),fill=255)
    board.putalpha(ImageChops.multiply(board.getchannel('A'),clip.filter(ImageFilter.GaussianBlur(1.5))))
    return trim(board)


def scarf(original, angle):
    board = painting()
    if angle==1:
        paste(board,original,(10,3,90,55),(2,4,98,62),True)
        paste(board,original,(15,65,81,90),(47,39,100,83),True)
    elif angle==3:
        paste(board,original,(0,0,100,58),(0,0,100,64))
        paste(board,original,(37,48,61,78),(38,43,62,82))
    else:
        paste(board,original,(0,1,100,56),(4,8,96,64))
        paste(board,original,(0,37,36,91),(0,26,41,83))
    return trim(board)


def bow_profile(original):
    board = painting()
    paste(board,original,(45,0,100,53),(10,0,99,51))
    paste(board,original,(58,41,100,100),(28,33,91,100))
    return trim(board)


def angles(item, icon):
    existing,evidence = FOLLOW['cap_art'](item,icon)
    source = existing[3].convert('RGBa').resize((100*UNIT,100*UNIT),Image.Resampling.LANCZOS).convert('RGBA')
    if item==281:
        existing[1] = aviator_rear(source)
        changed = 'repositioned leather crown, seams and separate ear flaps'
    elif item==3622:
        existing[1] = REAR['rear_panel'](existing[3],item)
        existing[3] = mouse_front(source)
        changed = 'solid fur rear and enlarged open front shaped around the original bells'
    elif item==2260:
        existing[1],existing[3] = sunhat(source,True),sunhat(source,False)
        changed = 'reframed woven brim and separately placed front and rear flower collars'
    elif item==2699:
        existing[1] = baseball_rear(source)
        existing[0] = trim(crop(source,(0,0,100,84)))
        existing[2] = ImageOps.mirror(existing[0])
        changed = 'shortened turned visor with a separate curved rear band'
    elif item in (1146,1147):
        existing[0],existing[1],existing[3] = (scarf(source,i) for i in (0,1,3))
        existing[2] = ImageOps.mirror(existing[0])
        changed = 'separate profile wraps and rear knot on the exact cloth'
    else:
        existing[0] = bow_profile(source)
        existing[1] = ImageOps.mirror(source)
        existing[2] = ImageOps.mirror(existing[0])
        existing[3] = trim(crop(source,(0,0,100,74)))
        changed = 'narrow side loop, rear tails and raised front jewel'
    return existing,{**evidence,'authoredProjection':changed}


def select(snapshot,registry,icons):
    proof = IO['read'](snapshot)
    mounted = {r['nativePath'].casefold():r['installedSha256'] for r in proof['resources']}
    prepared = IO['read'](HERE.parent/'spring-native-festival-caps-rear-angles-v1/overlay/manifest.json')
    already_prepared = {r['nativePath'].casefold() for r in prepared['items']}
    rows = []
    for ident in ITEMS:
        row = registry[ident]
        icon = icons[ident]
        paths = FOLLOW['world_paths'](row)
        if any(p.casefold() in mounted or p.casefold() in already_prepared for p in paths):
            raise ValueError(f'{ident}: duplicate existing original cap route')
        if mounted.get(icon['nativePath'].casefold())!=icon['sha256']:
            raise ValueError(f'{ident}: current exact shop icon differs')
        rows.append({'itemId':ident,'resourceId':row['resource_id'],'paths':paths,
                     'icon':icon['nativePath'],'iconSha256':icon['sha256']})
    return {'items':rows,'sourceReadback':IO['record'](snapshot.resolve())}


def build(snapshot,check):
    registry = IO['read'](HEAD['CATALOG'])
    hats = {row['item_id']:row for row in registry['items'] if row['category']=='cap'}
    icons = FOLLOW['icon_records']()
    cap_layer = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](cap_layer['actorLayers'])
    positions = CAP['fixed_actor_samples'](actors)
    route_file = HERE/'selection.json'
    chosen = select(snapshot,hats,icons) if snapshot else IO['read'](route_file)
    selected = IO['json_write'](route_file,chosen,check)
    items,sources,stock,completed,pending = [],[],{},[],[]
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        chapter = {registry['sourceMember']:registry['sourceMemberSha256'],
                   prefix+CAP['CAP']['Z_INI']:cap_layer['layerDepthConfig']['sha256'],
                   prefix+CAP['CAP']['Z_CFG']:cap_layer['compiledLayerSha256']}
        if any(IO['digest'](archive.read(name))!=pin for name,pin in chapter.items()):
            raise ValueError('Fixed catalog or native layer sequence changed')
        pkg_size = archive.getinfo(prefix+'data/object.pkg').file_size
        index = archive.read(prefix+'data/object.idx')
        packed = {row['path'].replace('\\','/').casefold() for row in READER.parse_index(index,pkg_size)['entries']}
        goods = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](goods)
        for item in chosen['items']:
            identifier = item['itemId']
            if identifier in HELD:
                pending.append({**item,'reason':'The corrected craft still needs an independent painted view'})
                continue
            try:
                raw,meta = FOLLOW['inspect_world'](archive,item,hats[identifier],packed)
                if identifier not in offers or icons[identifier]['sha256']!=item['iconSha256']:
                    raise ValueError('The exact shop appearance or equip route changed')
                frames = meta['frames']
                own,provenance = angles(identifier,icons[identifier])
                pictures,repeats,mirrors = CAP['repeat_and_mirror'](raw,meta)
                rendered,fit,evidence = CAP['output_pictures'](identifier,pictures,frames,meta,repeats,mirrors,positions,own)
                new,header,decoded = CODEC['replace_frames'](raw,rendered)
                if IO['framing'](raw,frames)!=IO['framing'](new,header['frames']):
                    raise ValueError('Original frame metadata changed')
                images = [p for _,p in decoded]
                overlap = CAP['verify_pixels'](identifier,images,repeats,mirrors,evidence)
                for number,(out,old) in enumerate(zip(images,pictures,strict=True)):
                    ratio = sum(out.getchannel('A').histogram()[128:])/sum(old.getchannel('A').histogram()[128:])
                    if not .34<=ratio<=2.05:
                        raise ValueError(f'Native silhouette area differs at {number}: {ratio:.2f}')
            except ValueError as e:
                pending.append({**item,'reason':str(e)})
                continue
            out = HERE/str(identifier)
            frames_png = [{'index':i,**IO['png_write'](out/'frames'/f'{i:02}.png',img,check)}
                          for i,img in enumerate(images)]
            review = CAP['native_preview'](identifier,images,frames,meta,actors,cap_layer['registration']['layerOrders'])
            contact = IO['png_write'](out/'native-contact.png',review,check)
            viewpoints = [IO['png_write'](out/f'view-{d}.png',img,check) for d,img in zip('enws',own,strict=True)]
            for native in item['paths']:
                common = {'nativePath':native,'sourceSha256':IO['digest'](raw),'sourceLoose':True,'sourcePacked':False}
                items.append({**common, **IO['write'](out/Path(native).name,new,check), 'frames':frames_png})
                sources.append({**common,'metadata':meta})
                stock[native] = raw
            completed.append({'itemId':identifier,'nativeContact':contact,'views':viewpoints,'poses':fit,
                              'faceAndHair':overlap,'offers':offers[identifier],**provenance})
    render = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':selected,
        'items':completed,'pending':pending,'commoditySha256':IO['digest'](goods),
        'layerProof':IO['record'](CAP['REGISTER']),'nativeRuntimeVerified':False},check)
    overlay = HERE/'overlay'
    source_proof = IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':registry['sourceArchiveSha256'],'items':sources},check)
    manifest = overlay/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source_proof,
        'renderEvidence':render,'items':items},check)
    print(f'{len(completed)} original hats / {len(items)} native files / {sum(len(row["frames"]) for row in items)} positions')
    for row in pending:
        print(row['itemId'],row['reason'])
    return manifest,record,stock,items


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    args = cli.parse_args()
    result = build(args.from_readback,args.check)
    if args.fixture and result[3]:
        CAP['exercise'](*result,args.check)
