"""Build distinct native mounted views from the corresponding original inventory paintings."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAP = runpy.run_path(str(HERE.parent/'spring-native-festival-caps-next-v1/prepare.py'))
HEAD, IO, CODEC, READER, WARDROBE, SHOP = (CAP[k] for k in ('HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
ART = ROOT/'assets/items/surroundings/art.json'
WARE = ROOT/'assets/native-client-ui/inventory-v1/manifest.json'
LAYER_Z = 'object/player/player_z.ini'
ITEMS = {1540:12,2380:27,3043:38,3660:42,3757:44,3959:47,4212:50,4563:61}
PHASE_ANGLE = (0, -.8, -1.5, -0.35, 0.7, 1.45)
PHASE_LIGHT = (1, .967, 1.041, .95, 1.067, 1.014)


def own_art(item, icons, stock):
    art = icons[item]
    ref = {key:art[key] for key in ('file','sha256')}
    expected = stock[item]
    if expected['derivedFrom']!=ref or expected['resourceId']!=ITEMS[item]:
        raise ValueError(f'{item}: wrong exact inventory identity')
    file = CAP['checked_path'](ref)
    receipt = file.with_suffix('.png.provenance.json')
    if IO['read'](receipt)['sha256'] != ref['sha256']:
        raise ValueError('Existing inventory image and its provenance differ')
    with Image.open(file) as source:
        colored = source.convert('RGBA')
    alpha = colored.getchannel('A').point(lambda a: 0 if a<34 else a)
    cut = alpha.getbbox()
    if not cut:
        raise ValueError('Original art is empty')
    colored.putalpha(alpha)
    return colored.crop(cut), {'inventoryPainting':ref,'inventoryProvenance':IO['record'](receipt),
        'originalAlphaWindow':cut,'artSource':art['derivedFrom'],'newImageGeneration':False}


def crop(image, box):
    return image.crop(tuple(round(v*d/100) for v,d in zip(box,(*image.size,*image.size),strict=True)))


def resize(picture, dims):
    return picture.convert('RGBa').resize(tuple(dims),Image.Resampling.LANCZOS).convert('RGBA')


def composite(paint, pieces, scale=3):
    board = Image.new('RGBA',(100*scale,100*scale))
    for sample,destination,mirrored in pieces:
        x,y,w,h = (v*scale for v in destination)
        shaped = crop(paint,sample)
        if mirrored:
            shaped = ImageOps.mirror(shaped)
        board.alpha_composite(resize(shaped,(w,h)),(x,y))
    return board.crop(board.getchannel('A').point(lambda a:255 if a>=34 else 0).getbbox())


def stroller(paint):
    front = paint
    side = composite(paint,[
        ((4,0,29,62),(4,0,30,70),False),
        ((28,25,77,64),(24,28,51,45),False),
        ((15,52,87,83),(10,57,85,31),False),
        ((0,69,25,100),(8,70,24,30),False),
        ((76,69,100,100),(68,67,25,33),False),
    ])
    back = composite(paint,[
        ((0,0,100,100),(0,0,100,100),True),
        ((31,32,69,55),(23,54,53,24),True),
        ((23,61,77,79),(23,75,54,13),True),
    ])
    return side,back,front


def rowboat_bow(picture, rear):
    board = Image.new('RGBA',(300,300))
    bow = resize(crop(picture,(5,37,72,70)),(184,218))
    if rear:
        bow = ImageOps.mirror(bow)
    mask = Image.new('L',bow.size)
    coords = [(15,35),(51,9),(119,9),(167,35),(172,81),(151,135),(120,184),(94,210),(63,184),(31,135),(12,87)]
    ImageDraw.Draw(mask).polygon(coords,fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(2))
    bow.putalpha(ImageChops.multiply(bow.getchannel('A'),mask))
    board.alpha_composite(bow,(55,56))
    paddle = crop(picture,(70,61,100,100))
    paddle = resize(paddle,(91,126))
    other = ImageOps.mirror(paddle)
    if rear:
        board.alpha_composite(paddle,(182,111))
        other = ImageEnhance.Brightness(other).enhance(.9)
        board.alpha_composite(other,(16,129))
    else:
        board.alpha_composite(other,(18,108))
        board.alpha_composite(paddle,(188,131))
    return board.crop(board.getchannel('A').point(lambda a:255 if a>=34 else 0).getbbox())


def distinct_views(item, picture):
    if item in (3660,4212):
        east,north,south = stroller(picture)
    elif item==1540:
        east = composite(picture,[
            ((4,7,30,70),(65,13,28,76),True),
            ((31,0,70,83),(13,2,39,81),False),
            ((9,48,93,100),(0,54,100,46),False),
        ])
        north = composite(picture,[
            ((24,0,75,75),(31,0,38,79),True),
            ((0,34,100,100),(0,40,100,60),True),
            ((36,5,62,44),(34,48,32,36),True),
        ])
        south = picture
    elif item==2380:
        east = composite(picture,[
            ((0,5,100,100),(0,9,100,91),False),
            ((66,18,100,74),(59,3,41,65),False),
        ])
        north = composite(picture,[
            ((0,0,100,100),(0,0,100,100),True),
            ((10,24,36,64),(31,9,38,50),True),
        ])
        south = picture
    elif item==3043:
        east = ImageOps.mirror(picture)
        north = composite(picture,[
            ((23,53,92,100),(0,42,100,58),True),
            ((78,21,100,80),(27,0,47,84),False),
        ])
        south = composite(picture,[
            ((29,53,97,100),(0,37,100,63),False),
            ((0,0,59,78),(15,0,71,84),False),
        ])
    elif item==3757:
        east = ImageOps.mirror(crop(picture,(0,24,100,100)))
        north = rowboat_bow(picture,True)
        south = rowboat_bow(picture,False)
    elif item==3959:
        east = composite(picture,[
            ((0,11,100,100),(0,7,100,93),False),
            ((62,1,97,30),(71,0,29,31),False),
        ])
        north = composite(picture,[
            ((0,0,100,100),(0,0,100,100),True),
            ((19,4,78,23),(10,1,80,19),True),
        ])
        south = picture
    else:
        east = ImageOps.mirror(picture)
        north = composite(picture,[
            ((10,40,72,99),(7,34,86,66),True),
            ((73,0,100,100),(13,0,74,98),False),
        ])
        south = composite(picture,[
            ((0,34,67,100),(8,31,84,69),False),
            ((31,32,60,65),(28,16,44,37),False),
        ])
    return east,north,ImageOps.mirror(east),south


def actor_data():
    prior = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](prior['actorLayers'])
    samples = {}
    for actor,actions in actors.items():
        for action,parts in actions.items():
            for direction in range(4):
                for beat in (range(6) if action=='walk' else (0,)):
                    layers = WARDROBE['at_camera'](parts,direction,beat,action)
                    samples[actor,action,direction,beat] = [
                        (limit,WARDROBE['mask'](*layers['face'],limit),WARDROBE['mask'](*layers['cloth'],limit))
                        for limit in (32,128)]
    return prior,actors,samples


def constraints(frames, old, repeats, mirrors, sample):
    groups,frames_checks = {},[]
    stride = len(frames)//4
    for index, (meta, source) in enumerate(zip(frames,old,strict=True)):
        direction,phase = divmod(index,stride)
        x,y = meta['frameOffset']
        rect = (x,y,x+source.width,y+source.height)
        source_masks = {level:source.getchannel('A').point(lambda a:255 if a>=level else 0) for level in (32,128)}
        representative = repeats[index]
        mirror = representative in mirrors
        root = mirrors[representative] if mirror else representative
        audit = []
        for (actor,act,heading,beat),levels in sample.items():
            if heading!=direction or act=='walk' and beat!=phase:
                continue
            for level,face,torso in levels:
                f,t = face.crop(rect),torso.crop(rect)
                source_mask = source_masks[level]
                max_face = WARDROBE['overlap'](source_mask,f)
                torso_touch = WARDROBE['overlap'](source_mask,t)
                audit.append((actor,act,level,f,t,max_face,torso_touch))
                if mirror:
                    f,t = ImageOps.mirror(f),ImageOps.mirror(t)
                groups.setdefault(root,[]).append((level,f,t,max_face,torso_touch))
        frames_checks.append(audit)
    return groups,frames_checks


def alpha_box(alpha, level):
    active = alpha.point(lambda a:255 if a>=level else 0)
    return active,active.getbbox(),active.histogram()[255]


def local_fit(art, stock, phase, checks, mode, item):
    # The original pixels determine the frame envelope and rider exposure, never the new texture or mask.
    alpha = stock.getchannel('A')
    _,bounds,area = alpha_box(alpha,32)
    x,y,right,bottom = bounds
    w,h = right-x,bottom-y
    shape = art.convert('RGBa').rotate(PHASE_ANGLE[phase],expand=True,resample=Image.Resampling.BICUBIC)
    shape = shape.crop(shape.getchannel('a').point(lambda a:255 if a>=34 else 0).getbbox()).convert('RGBA')
    brightness = PHASE_LIGHT[phase]
    color = ImageEnhance.Brightness(shape.convert('RGB')).enhance(brightness).convert('RGBA')
    color.putalpha(shape.getchannel('A'))
    sizes = ((1,1),(1,.95),(.96,1),(.96,.91),(.91,.95),(.97,.85),(.91,.84),(.85,.87),(.84,.78))
    offsets = ((0,0),(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(0,2),(1,2),(-1,2),(0,-2),(2,0),(-2,0))
    allowance = 5
    if item==4563:
        # The quiet end-on carrot has a low inward curl and needs one more transparent row above it.
        sizes += ((1,.90),(.98,.89),(.95,.87))
        offsets += ((0,3),(1,3),(-1,3))
        allowance = 6
    for sx,sy in sizes:
        sw,sh = max(1,round(w*sx)),max(1,round(h*sy))
        fitted = resize(color,(sw,sh))
        for dx,dy in offsets:
            left,top = x+(w-sw)//2+dx,bottom-sh+dy
            if min(left,top)<0 or left+sw>stock.width or top+sh>stock.height:
                continue
            new = Image.new('RGBA',stock.size)
            new.alpha_composite(fitted,(left,top))
            own_alpha = new.getchannel('A')
            if mode==3:
                own_alpha = own_alpha.point(CAP['ALPHA32'])
            masks = {level:alpha_box(own_alpha,level) for level in (32,128)}
            _,own_box,own_area = masks[32]
            if not own_box or not .50<=own_area/area<=1.42 or max(abs(a-b) for a,b in zip(own_box,bounds))>allowance:
                continue
            if all(WARDROBE['overlap'](masks[c][0],face)<=max_face and
                   (torso_count<8 or WARDROBE['overlap'](masks[c][0],torso)>=max(2,round(torso_count*.29)))
                   for c,face,torso,max_face,torso_count in checks):
                return new,{'insideNativeXYWH':[left,top,sw,sh],'opacityWindow':own_box,'sourceOpacityWindow':bounds,
                            'phaseRotation':PHASE_ANGLE[phase],'phaseLuminance':brightness}
    raise ValueError('The art needs a separately drawn mount or rider opening for this frame')


def validate(repeats,mirrors,photos,audits):
    checks,seen = [],{}
    for index,picture in enumerate(photos):
        key = picture.size,picture.tobytes()
        if seen.setdefault(key,index)!=repeats[index]:
            raise ValueError(f'Native phase alias {index} was not preserved')
        if index in mirrors and picture.tobytes()!=ImageOps.mirror(photos[mirrors[index]]).tobytes():
            raise ValueError(f'Native side mirror {index} was not preserved')
        alpha = picture.getchannel('A')
        masks = {level:alpha_box(alpha,level)[0] for level in (32,128)}
        for actor,action,level,face,torso,max_face,torso_count in audits[index]:
            own_face = WARDROBE['overlap'](masks[level],face)
            own_torso = WARDROBE['overlap'](masks[level],torso)
            if own_face>max_face or torso_count>=8 and own_torso<max(2,round(torso_count*.29)):
                raise ValueError(f'Native geometry and rider visibility changed at {index}/{actor}/{action}')
            checks.append({'frame':index,'actor':actor,'action':action,'alpha':level,'facePixels':own_face,
                           'originalFacePixels':max_face,'riderMountPixels':own_torso,'originalMountPixels':torso_count})
    return checks


def review(item,photos,frames,actors,layer,action='walk'):
    stride = len(frames)//4
    board = Image.new('RGB',(stride*106,4*108),'#273a31')
    d = ImageDraw.Draw(board)
    actor = next(iter(actors.values()))[action]
    for index,(pic,frame) in enumerate(zip(photos,frames,strict=True)):
        direction,phase = divmod(index,stride)
        tile = Image.new('RGBA',(100,100),'#43644f')
        model = WARDROBE['at_camera'](actor,direction,phase,action)
        for part in layer[action][direction]:
            if part in model:
                skin,xy = model[part]
                tile.alpha_composite(skin,tuple(xy))
        tile.alpha_composite(pic,tuple(frame['frameOffset']))
        x,y = phase*106,direction*108
        board.paste(tile,(x+2,y+5))
        d.text((x+3,y),f'{item} · {index:02}',fill='#ffedcc')
    return board


def render_bank(source, item, views, samples, frame_count):
    meta, _ = CODEC['inspect_native'](source, metadata_only=True)
    if (meta['declaredCanvas'], meta['directions'], meta['frameCount'], meta['trailingByteLength']) != (
            [100,100],4,frame_count,0) or any(frame['empty'] for frame in meta['frames']):
        raise ValueError(f'{item}: original native action envelope differs')
    old,repeats,mirrors = CAP['repeat_and_mirror'](source,meta)
    groups,audits = constraints(meta['frames'],old,repeats,mirrors,samples)
    poses,painted = {},{}
    for i,(rep,slot) in enumerate(zip(repeats,meta['frames'],strict=True)):
        if rep!=i:
            painted[i],poses[i] = painted[rep],{'repeatOf':rep}
        elif i in mirrors:
            painted[i],poses[i] = ImageOps.mirror(painted[mirrors[i]]),{'mirrorOf':mirrors[i]}
        else:
            direction,phase = divmod(i,frame_count//4)
            try:
                painted[i],poses[i] = local_fit(views[direction],old[i],phase,groups[i],slot['pixelMode'],item)
            except ValueError as error:
                raise ValueError(f'Frame {i}: {error}') from error
    raw,after,images = CODEC['replace_frames'](source,painted)
    if IO['framing'](source,meta['frames'])!=IO['framing'](raw,after['frames']):
        raise ValueError(f'{item}: original nonpixel bytes changed')
    photos = [png for _,png in images]
    return raw,meta,photos,poses,validate(repeats,mirrors,photos,audits)


def build(readback,check):
    registry = IO['read'](HEAD['CATALOG'])
    catalog = {r['item_id']:r for r in registry['items']}
    actors_pin,actors,samples = actor_data()
    icons = {r['itemId']:r for r in IO['read'](ART)['items']}
    inventory = {r['itemId']:r for r in IO['read'](WARE)['items'] if r['category']=='ear'}
    pinfile = HERE/'selection.json'
    if readback:
        snapshot = IO['read'](readback)
        adopted = {r['nativePath'].casefold():r['installedSha256'] for r in snapshot['resources']}
        checked = []
        for item in ITEMS:
            r = ITEMS[item]
            world = [f'object/ear/ear{r}_{state}.img' for state in ('stand','walk')]
            inv = inventory[item]
            if any(p in adopted for p in world) or adopted.get(inv['nativePath'].casefold())!=inv['sha256']:
                raise ValueError(f'{item}: existing native mount or unmatched inventory art')
            checked.append({'itemId':item,'paths':world,'iconInstalledSha256':inv['sha256']})
        planned = {'readback':IO['record'](readback.resolve()),'items':checked}
    else:
        planned = IO['read'](pinfile)
    selection = IO['json_write'](pinfile,planned,check)
    built,sources,stock,results,pending = [],[],{},[],[]
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        layer_ini = archive.read(prefix+LAYER_Z)
        if IO['digest'](layer_ini)!=actors_pin['layerDepthConfig']['sha256']:
            raise ValueError('Native layer depths changed')
        parser = HEAD['RawConfigParser']()
        parser.read_string(layer_ini.decode('gb18030'))
        for action in ('stand','walk'):
            for direction in ('right','up','left','down'):
                if parser.getint(action,f'ear_z_{direction}')<=max(parser.getint(action,f'{p}_z_{direction}')
                     for p in ('hair','face','body','cloth')):
                    raise ValueError('The native attachment is not drawn above the actor')
        idx = archive.read(prefix+'data/object.idx')
        packed = {e['path'].replace('\\','/').casefold() for e in READER.parse_index(idx,archive.getinfo(
                  prefix+'data/object.pkg').file_size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        if IO['digest'](archive.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('Fixed equipment catalog differs')
        for registered in planned['items']:
            item,paths = registered['itemId'],registered['paths']
            row = catalog[item]
            if not set(paths)<=set(row['installed_files']) or set(paths)&packed or item not in offers:
                raise ValueError(f'{item}: exact installed item routes differ')
            stand,walk = (archive.read(prefix+path) for path in paths)
            art,provenance = own_art(item,icons,inventory)
            if registry['sourceArchiveSha256']!=READER.ARCHIVE_SHA256:
                raise ValueError('Original immutable package SHA differs')
            views = distinct_views(item,art)
            same = stand == walk
            banks = [(paths, walk, 'walk', 24, samples)] if same else [
                ((path,), source, action, count, {key:value for key,value in samples.items() if key[1]==action})
                for path,source,action,count in zip(paths,(stand,walk),('stand','walk'),(4,24),strict=True)]
            rendered = []
            try:
                for routes,source,action,count,actor_samples in banks:
                    rendered.append((routes,source,action,render_bank(source,item,views,actor_samples,count)))
            except ValueError as error:
                pending.append({'itemId':item,'resourceId':ITEMS[item],'action':action,'reason':str(error)})
                continue
            details = {}
            for routes,source,action,(raw,meta,photos,poses,audited) in rendered:
                out = HERE/str(item) if same else HERE/str(item)/action
                cp = IO['png_write'](out/'native-contact.png',review(item,photos,meta['frames'],actors,
                                     actors_pin['registration']['layerOrders'],action),check)
                pngs = [{'index':i,**IO['png_write'](out/'frames'/f'{i:02}.png',im,check)}
                        for i,im in enumerate(photos)]
                for path in routes:
                    common = {'nativePath':path,'sourceSha256':IO['digest'](source),'sourceLoose':True,'sourcePacked':False}
                    built.append({**common,**IO['write'](out/Path(path).name,raw,check),'frames':pngs})
                    sources.append({**common,'metadata':meta})
                    stock[path] = source
                details[action] = {'nativeContact':cp,'poses':poses,'riderAndFace':audited}
            displayed = details['walk'] if same else {'actions':details}
            results.append({'itemId':item,'resourceId':ITEMS[item],'shopEntries':offers[item],**displayed,**provenance})
    provenance = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':selection,'items':results,
        'pending':pending,'shopSha256':IO['digest'](shop),'nativeDrawOrderSha256':IO['digest'](layer_ini),
        'nativeRuntimeVerified':False},check)
    path = HERE/'overlay'
    source_pin = IO['json_write'](path/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],
        'items':sources},check)
    manifest = path/'manifest.json'
    receipt = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source_pin,
        'renderEvidence':provenance,'items':built},check)
    print(f'{len(results)} original mounts, {len(built)} native paths, {sum(len(row["frames"]) for row in built)} occupied positions')
    for entry in pending:
        print(entry)
    return manifest,receipt,stock,built


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    output = build(args.from_readback,args.check)
    if args.fixture and output[3]:
        CAP['exercise'](*output,args.check)
