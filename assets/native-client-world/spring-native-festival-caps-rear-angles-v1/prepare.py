"""Rebuild closed rear panels and directional trim for original festival headwear."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOLLOW = runpy.run_path(str(HERE.parent/'spring-native-festival-caps-followup-v1/prepare.py'))
CAP, HEAD, IO, CODEC, READER, WARDROBE, SHOP = (FOLLOW[name] for name in
    ('CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
SCALE = 3
# Texture, rear shell and seam positions are normalized inside that item's own original artwork.
RECIPES = {
    116: ((14,26,27,37),(5,23,95,89),(19,27,82,70),'cloth'),
    191: ((44,22,58,31),(6,28,91,95),(6,30,85,71),'fur'),
    238: ((24,18,31,26),(5,21,95,97),(14,35,87,83),'helmet'),
    253: ((40,28,53,34),(5,17,93,98),(8,27,82,92),'helmet'),
    281: ((29,13,43,23),(6,23,94,97),(7,34,93,76),'leather'),
    1084: ((39,28,53,34),(6,35,95,98),(13,40,87,99),'helmet'),
    1087: ((18,54,27,67),(11,18,89,90),(12,22,88,86),'feather'),
    1193: ((39,21,47,27),(10,19,91,98),(15,25,87,84),'fur'),
    1243: ((18,36,27,45),(8,22,92,99),(17,31,83,79),'fur'),
    1245: ((22,29,32,43),(10,23,91,97),(15,34,86,92),'fur'),
    1305: ((31,24,47,31),(7,24,91,93),(11,30,88,76),'fur'),
    1474: ((16,38,26,55),(7,24,93,97),(15,28,86,78),'fur'),
    1534: ((29,33,37,43),(24,20,77,58),(30,19,71,61),'band'),
    2477: ((13,27,29,41),(4,27,95,99),(14,29,87,78),'fur'),
    3622: ((39,18,51,27),(11,25,88,96),(12,29,88,81),'fur'),
    4339: ((42,32,49,41),(5,20,94,97),(15,30,88,87),'fur'),
}
HELD = {281}
BACK_TOP = {116:27,191:33,238:36,253:29,1084:39,1193:29,1243:33,1245:35,
            1305:31,1474:34,2477:32,3622:36,4339:32}
REAR_TRIM = {
    116: [((18,58,31,66),(15,65,38,80)),((67,55,78,65),(59,64,86,80))],
    238: [((35,9,40,29),(35,4,44,70)),((59,9,64,29),(56,4,65,70)),
          ((36,88,64,99),(26,79,74,94))],
    253: [((78,4,91,13),(40,17,59,37)),((83,17,94,33),(42,33,62,60)),
          ((86,52,98,67),(42,56,62,83))],
    1084: [((50,27,64,37),(34,51,66,83))],
    1243: [((6,57,12,71),(16,67,27,86)),((87,51,95,71),(73,67,84,86))],
    1245: [((10,40,22,61),(12,53,32,80)),((81,40,92,61),(68,53,87,80))],
    1474: [((8,37,18,52),(17,73,34,90)),((82,38,92,52),(66,73,84,90))],
}


def rect(box):
    return tuple(round(a*SCALE) for a in box)


def with_alpha(image, alpha):
    result = image.convert('RGBA')
    result.putalpha(alpha)
    return result


def shape_mask(size, box, softness, mode):
    bounds = rect(box)
    mask = Image.new('L',size)
    brush = ImageDraw.Draw(mask)
    if mode=='band':
        left,top,right,bottom = bounds
        brush.rounded_rectangle(bounds,radius=(bottom-top)//3,fill=255)
        brush.ellipse((left+6,top+(bottom-top)//2,right-6,bottom+40),fill=0)
    else:
        brush.ellipse(bounds,fill=255)
    if softness:
        return mask.filter(ImageFilter.GaussianBlur(softness))
    return mask


def wolf_mane(mask):
    # The separate nape panel retains an irregular wool hem below the ear clumps.
    silhouette = Image.new('L',mask.size)
    path = [(39,67),(67,59),(115,58),(157,59),(215,66),(252,84),(265,128),(283,160),
            (264,166),(278,185),(262,191),(268,214),(239,219),(245,236),(215,241),(210,256),
            (176,266),(166,257),(147,267),(122,259),(111,269),(89,253),(71,251),(58,232),
            (31,222),(43,207),(24,195),(38,177),(25,165),(39,137),(24,125)]
    ImageDraw.Draw(silhouette).polygon(path,fill=255)
    return ImageChops.lighter(mask,silhouette.filter(ImageFilter.GaussianBlur(1.9)))


def add_trim(back,panel,texture,item):
    for sample,position in REAR_TRIM.get(item,()):
        left,top,right,bottom = rect(position)
        sprite = texture.crop(rect(sample)).convert('RGBa').resize((right-left,bottom-top),Image.Resampling.LANCZOS).convert('RGBA')
        feather = Image.new('L',sprite.size)
        inset = max(2,round(min(feather.size)*.09))
        ImageDraw.Draw(feather).rounded_rectangle((inset,inset,feather.width-inset-1,feather.height-inset-1),
                                                  radius=max(2,feather.width//5),fill=223)
        decoration = ImageChops.multiply(sprite.getchannel('A'),feather.filter(ImageFilter.GaussianBlur(inset*.9)))
        decoration = ImageChops.multiply(decoration,panel.crop((left,top,right,bottom)))
        sprite.putalpha(decoration)
        back.alpha_composite(sprite,(left,top))
    if item in (1193,4339):
        field = Image.new('L',back.size)
        points = {
            1193: [(92,242),(120,252),(162,251),(198,240),(216,215),(230,220),(227,279),(88,285)],
            4339: [(18,97),(48,89),(104,104),(125,126),(99,164),(101,184),(64,204),(39,201),(10,183)],
        }
        ImageDraw.Draw(field).polygon(points[item],fill=255)
        matte = ImageChops.multiply(field.filter(ImageFilter.GaussianBlur(4.2)),panel)
        seed = (5,8,21,17) if item==1193 else (42,13,50,21)
        spot = texture.crop(rect(seed)).convert('RGB').resize(back.size,Image.Resampling.BICUBIC)
        back.alpha_composite(with_alpha(spot,matte))


def rear_panel(original, item):
    texture, body_zone, obstruction, seam = RECIPES[item]
    shape = original.convert('RGBa').resize((100*SCALE,100*SCALE),Image.Resampling.LANCZOS).convert('RGBA')
    back = ImageOps.mirror(shape)
    canvas = back.size
    material = shape.crop(rect(texture)).convert('RGB')
    if min(material.size)<3 or shape.getchannel('A').crop(rect(texture)).getextrema()[1]<218:
        raise ValueError('The rear material section does not have solid painted texture')
    own_alpha = back.getchannel('A')
    erase = Image.new('L',canvas)
    brush = ImageDraw.Draw(erase)
    if item in BACK_TOP:
        cutoff = BACK_TOP[item]*SCALE
        brush.rectangle((0,cutoff,canvas[0],canvas[1]),fill=255)
    else:
        brush.rounded_rectangle(rect(obstruction),radius=8*SCALE,fill=255)
    erase = erase.filter(ImageFilter.GaussianBlur(1.7*SCALE))
    surface = shape_mask(canvas,body_zone,1.10*SCALE,seam)
    if item in (191,1305):
        surface = wolf_mane(surface)
    opacity = surface if item in BACK_TOP else ImageChops.lighter(surface,erase)
    if item==116:
        # The two tied ribbons hang below the cap and turn with it.
        ornaments = Image.new('L',canvas)
        trim = ImageDraw.Draw(ornaments)
        trim.polygon([(24,213),(117,217),(120,300),(15,291)],fill=255)
        trim.polygon([(181,217),(276,219),(299,291),(187,298)],fill=255)
        kept = ImageChops.multiply(own_alpha,ornaments)
    else:
        kept = Image.new('L',canvas)
    back.putalpha(ImageChops.lighter(ImageChops.subtract(own_alpha,erase),kept))
    if seam=='band':
        opacity = ImageChops.multiply(opacity, own_alpha.filter(ImageFilter.MaxFilter(9)))
    pane = material.resize(canvas,Image.Resampling.BICUBIC)
    if item in BACK_TOP:
        mirrored = ImageOps.mirror(pane).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        pane = Image.blend(pane,mirrored,.43)
    level = Image.new('L',canvas)
    pixels = level.load()
    for y in range(level.height):
        deep = y/level.height
        for x in range(level.width):
            distance = (x/level.width-.47)**2+(deep-.36)**2*.52
            pixels[x,y] = max(156,round(243*(1-.51*distance)))
    pane = with_alpha(ImageChops.multiply(pane,Image.merge('RGB',(level,)*3)),opacity)
    back.alpha_composite(pane)
    add_trim(back,opacity,shape,item)
    seam_alpha = Image.new('L',canvas)
    sewing = ImageDraw.Draw(seam_alpha)
    left,top,right,bottom = rect(body_zone)
    dye = {'cloth':83,'fur':53,'helmet':95,'leather':97,'feather':49,'band':60}[seam]
    if seam=='band':
        sewing.arc((left+6,top+1,right-6,bottom-4),192,345,fill=dye,width=4)
    else:
        sewing.arc((left+8,top+13,right-8,bottom-5),15,166,fill=dye,width=4)
        if seam in ('leather','helmet','cloth'):
            sewing.arc((left+35,top+5,right-33,bottom-16),112,257,fill=dye,width=3)
    seam_alpha = ImageChops.multiply(seam_alpha,back.getchannel('A'))
    stitch = ImageEnhance.Brightness(pane.convert('RGB')).enhance(.70)
    back.alpha_composite(with_alpha(stitch,seam_alpha))
    bounds = back.getchannel('A').point(lambda a:255 if a>=40 else 0).getbbox()
    return back.crop(bounds)


def view_art(item, icon):
    ordinary, provenance = FOLLOW['cap_art'](item,icon)
    back = rear_panel(ordinary[3],item)
    ordinary[1] = back
    texture, body_zone, obstruction, seam = RECIPES[item]
    return ordinary,{**provenance,'rearMaterialRectPercent':texture,'rearPanelRectPercent':body_zone,
                     'frontMotifsRemovedPercent':obstruction,'rearPanelMaterial':seam}


def plan(snapshot, icons, registered):
    readback = IO['read'](snapshot)
    baked = {r['nativePath'].casefold():r['installedSha256'] for r in readback['resources']}
    selection = []
    for item in RECIPES:
        routes = FOLLOW['world_paths'](registered[item])
        icon = icons[item]
        if any(r.casefold() in baked for r in routes):
            raise ValueError(f'{item}: original artwork already occupied an audited native path')
        if baked.get(icon['nativePath'].casefold())!=icon['sha256']:
            raise ValueError(f'{item}: exact installed icon does not match the originating art')
        selection.append({'itemId':item,'resourceId':registered[item]['resource_id'],'paths':routes,
                          'inventorySha256':icon['sha256']})
    return {'items':selection,'currentInventoryBasis':IO['record'](snapshot.resolve())}


def build(snapshot,check):
    base = IO['read'](HEAD['CATALOG'])
    official = {row['item_id']:row for row in base['items'] if row['category']=='cap'}
    ini = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](ini['actorLayers'])
    actor_measurements = CAP['fixed_actor_samples'](actors)
    icons = FOLLOW['icon_records']()
    selection = HERE/'selection.json'
    chosen = plan(snapshot,icons,official) if snapshot else IO['read'](selection)
    pointer = IO['json_write'](selection,chosen,check)
    items,sources,originals,accepted,held = [],[],{},[],[]
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        for name,wanted in ((base['sourceMember'],base['sourceMemberSha256']),
            (prefix+CAP['CAP']['Z_INI'],ini['layerDepthConfig']['sha256']),
            (prefix+CAP['CAP']['Z_CFG'],ini['compiledLayerSha256'])):
            if IO['digest'](archive.read(name))!=wanted:
                raise ValueError('Pinned cap layer configuration or commodity catalog differs')
        index = archive.read(prefix+'data/object.idx')
        pkg_size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {row['path'].replace('\\','/').casefold() for row in READER.parse_index(index,pkg_size)['entries']}
        commerce = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](commerce)
        for item in chosen['items']:
            identity = item['itemId']
            if identity in HELD:
                held.append({**item,'reason':'Original native-size visual review requires another rear plate'})
                continue
            try:
                raw,meta = FOLLOW['inspect_world'](archive,item,official[identity],packed)
                if identity not in offers:
                    raise ValueError('Native shop offer unavailable')
                views,provenance = view_art(identity,icons[identity])
                old,reps,mirrors = CAP['repeat_and_mirror'](raw,meta)
                prepared,fit,audits = CAP['output_pictures'](identity,old,meta['frames'],meta,reps,mirrors,actor_measurements,views)
                image,decoded,render = CODEC['replace_frames'](raw,prepared)
                if IO['framing'](raw,meta['frames']) != IO['framing'](image,decoded['frames']):
                    raise ValueError('Native nonpixel bytes changed')
                pictures = [p for _,p in render]
                measurements = CAP['verify_pixels'](identity,pictures,reps,mirrors,audits)
                for i,(own,original) in enumerate(zip(pictures,old,strict=True)):
                    authored_coverage = sum(own.getchannel('A').histogram()[128:])
                    stock_coverage = sum(original.getchannel('A').histogram()[128:])
                    if not .32<=authored_coverage/stock_coverage<=2.15:
                        raise ValueError(f'Frame {i} could not hold the original silhouette envelope')
            except ValueError as e:
                held.append({**item,'reason':str(e)})
                continue
            target = HERE/str(identity)
            rear = IO['png_write'](target/'rear-projection.png',views[1],check)
            preview = CAP['native_preview'](identity,pictures,meta['frames'],meta,actors,ini['registration']['layerOrders'])
            player = IO['png_write'](target/'native-contact.png',preview,check)
            frames = [{'index':i,**IO['png_write'](target/'frames'/f'{i:02}.png',picture,check)}
                      for i,picture in enumerate(pictures)]
            for native in item['paths']:
                common = {'nativePath':native,'sourceSha256':IO['digest'](raw),'sourceLoose':True,'sourcePacked':False}
                items.append({**common,**IO['write'](target/Path(native).name,image,check),'frames':frames})
                sources.append({**common,'metadata':meta})
                originals[native] = raw
            accepted.append({'itemId':identity,'resourceId':item['resourceId'],'projectedRear':rear,'nativeContact':player,
                             'shopOffers':offers[identity],'poses':fit,'faceAndHair':measurements,**provenance})
    evidence = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':pointer,
        'items':accepted,'pending':held,'sourceCommoditySha256':IO['digest'](commerce),
        'sourceDrawTable':IO['record'](CAP['REGISTER']),'nativeRuntimeVerified':False},check)
    overlay = HERE/'overlay'
    contract = IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':base['sourceArchiveSha256'],
        'items':sources},check)
    manifest = overlay/'manifest.json'
    pin = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
        'renderEvidence':evidence,'items':items},check)
    print(f'{len(accepted)} original hats / {len(items)} native paths / {sum(len(row["frames"]) for row in items)} positions')
    for item in held:
        print(item['itemId'],item['reason'])
    return manifest,pin,originals,items


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    args = cli.parse_args()
    result = build(args.from_readback,args.check)
    if args.fixture and result[3]:
        CAP['exercise'](*result,args.check)
