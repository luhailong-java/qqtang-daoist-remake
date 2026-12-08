"""Mount original dimensional headwear and a translucent dome on the native actor silhouettes."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
CLEARANCE = runpy.run_path(str(HERE.parent/'spring-native-festival-caps-clearance-v1/prepare.py'))
ADJUST,FOLLOW,CAP,HEAD,IO,CODEC,READER,WARDROBE,SHOP = (CLEARANCE[k] for k in
    ('ADJUST','FOLLOW','CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
ITEMS = (2699,3900,286,1086,1192,1221,1083)
VISUAL_HOLDS = {}


def painted_cell(source, area, outline, oval=True):
    texture = source.crop(ADJUST['rect'](area)).convert('RGB').resize((300,300),Image.Resampling.BICUBIC).convert('RGBA')
    matte = Image.new('L',texture.size)
    shape = ImageDraw.Draw(matte)
    if oval:
        shape.ellipse(ADJUST['rect'](outline),fill=255)
    else:
        shape.polygon([tuple(ADJUST['rect'](point)) for point in outline],fill=255)
    texture.putalpha(matte.filter(ImageFilter.GaussianBlur(2)))
    return texture


def sport_reverse(source):
    # The visor is on the far side, with only its blue end facing the camera.
    contour = [(0,50),(9,32),(20,23),(34,12),(51,4),(65,3),(76,12),(82,31),(82,47),(94,61),
               (99,75),(98,92),(91,96),(85,84),(78,67),(66,55),(50,53),(34,60),(19,70),(7,86),(1,97)]
    back = painted_cell(source,(44,21,61,44),contour,False)
    original = span(source,[((74,20,100,77),(0,9,30,91),True),((23,67,52,78),(76,56,100,96),True)])
    original.putalpha(ImageChops.multiply(original.getchannel('A'),back.getchannel('A')))
    back.alpha_composite(original)
    seam = Image.new('L',back.size)
    ImageDraw.Draw(seam).arc((37,52,247,235),25,154,fill=204,width=9)
    curve = source.crop((127,194,179,208)).convert('RGB').resize(back.size,Image.Resampling.BICUBIC).convert('RGBA')
    curve.putalpha(ImageChops.multiply(seam,back.getchannel('A')))
    back.alpha_composite(curve)
    return ADJUST['trim'](back)


def span(source, parts):
    art = ADJUST['painting']()
    for area, placement, flipped in parts:
        ADJUST['paste'](art,source,area,placement,flipped)
    return art


def devil_views(front):
    side = span(front, [((0,4,62,94),(1,1,78,95),False),((69,9,100,91),(60,4,100,91),True)])
    rear = painted_cell(front,(4,44,21,59),(3,29,97,92))
    rear.alpha_composite(span(front,[((0,0,25,42),(5,0,24,60),False),((74,0,100,44),(76,0,96,60),False),
                                     ((24,12,43,30),(23,19,48,47),True),((57,11,75,29),(52,16,77,44),True)]))
    return [ADJUST['trim'](side), ADJUST['trim'](rear), ImageOps.mirror(ADJUST['trim'](side)), front]


def cloth_wings(source):
    side = span(source,[((0,0,58,48),(0,0,89,58),False),((2,17,44,100),(2,13,70,100),False)])
    joined = span(source,[((0,0,100,51),(0,0,100,44),False),((7,44,32,100),(0,34,15,100),False),
                          ((69,44,94,100),(85,34,100,100),False)])
    return [ADJUST['trim'](side),ADJUST['trim'](joined),ImageOps.mirror(ADJUST['trim'](side)),ADJUST['trim'](joined)]


def cloth_fit(art, original, direction, phase, rules):
    # The old shared front/rear bank puts both hangers outside the head. Set them independently of the silk panel.
    width,height=original.size
    tile=art.convert('RGBa')
    arch=tile.crop((0,0,tile.width,round(tile.height*.41)))
    ends=[tile.crop((left,round(tile.height*.33),right,tile.height))
          for left,right in ((0,round(tile.width*.16)),(round(tile.width*.84),tile.width))]
    for crown_height in (.39,.35,.31,.285):
        for hang in (.047,.020,.0):
            canvas=Image.new('RGBA',original.size)
            h=round(height*crown_height)
            cast=arch.resize((width,h),Image.Resampling.LANCZOS).convert('RGBA')
            canvas.alpha_composite(cast)
            cord_width=max(2,round(width*.105))
            for index,end in enumerate(ends):
                x=round(width*hang)
                if index:
                    x=width-cord_width-x
                lead=h-3
                caster=end.resize((cord_width,height-lead),Image.Resampling.LANCZOS).convert('RGBA')
                canvas.alpha_composite(caster,(x,lead))
            if CAP['matches'](canvas,rules):
                alpha=canvas.getchannel('A')
                result=canvas.convert('RGB').point(lambda v:min(255,round(v*CAP['STRENGTH'][phase]))).convert('RGBA')
                result.putalpha(alpha)
                return result,{'silkPanelHeight':h,'tasselWidth':cord_width,'insetRatio':hang,'view':direction,'phase':phase}
    raise ValueError('The original embroidered crown and two tassels overlap the shared front/rear face window')


def rear_feathers(source):
    back = painted_cell(source,(19,15,31,25),(12,20,88,78))
    construct = span(source,[((0,28,28,100),(0,20,35,100),False),((72,28,100,100),(65,20,100,100),False),
                              ((0,28,29,95),(23,27,52,94),False),((71,29,100,96),(48,26,77,94),False),
                              ((24,1,47,29),(23,0,49,34),False),((53,0,76,29),(51,0,77,34),False)])
    back.alpha_composite(construct)
    return ADJUST['trim'](back)


def helmet_views(source, mode):
    if mode=='diver':
        side = span(source,[((9,0,94,100),(0,1,100,100),False),((0,35,22,69),(73,33,100,69),True)])
        rear = painted_cell(source,(18,23,44,37),(2,24,98,93))
        upper = span(source,[((25,0,75,37),(22,0,78,41),True),((1,36,22,70),(0,35,22,73),True),
                             ((78,36,100,70),(78,35,100,73),True),((10,83,90,100),(7,80,93,100),True)])
    else:
        side = span(source,[((0,0,72,100),(0,0,89,100),False),((76,40,100,79),(68,40,100,83),False)])
        rear = painted_cell(source,(26,29,37,42),(6,19,94,97))
        upper = span(source,[((42,0,76,29),(35,0,69,34),True),((0,41,24,94),(0,43,24,97),False),
                             ((76,40,100,95),(76,42,100,97),False)])
    rear.alpha_composite(upper)
    side=ADJUST['trim'](side)
    return [side,ADJUST['trim'](rear),ImageOps.mirror(side),source]


def artwork(item, icon):
    views,evidence = FOLLOW['cap_art'](item,icon)
    source = CLEARANCE['prepared_source'](views[3])
    if item==2699:
        views[1] = sport_reverse(source)
        method = 'Side stripe, shallow top button, crown contour and a partly hidden rear visor from the same cap'
    elif item==3900:
        views = [source,ImageOps.mirror(source),ImageOps.mirror(source),source]
        method = 'Original bubble art with directional glass transmission, a reflected highlight and a lower metal mount'
    elif item==286:
        views = devil_views(source)
        method = 'Original fur mantle, horns and a separate rear that removes the amber eyes and teeth'
    elif item==1192:
        views = cloth_wings(source)
        method = 'Pair of fabric wings and matching tassels on the aliased front and back, one near tassel on the sides'
    elif item==1221:
        side = span(source,[((0,0,69,100),(0,0,89,100),False),((66,28,99,95),(65,29,100,94),True)])
        views = [ADJUST['trim'](side),rear_feathers(source),ImageOps.mirror(ADJUST['trim'](side)),source]
        method = 'Overlapping original plumes, spiraled metal horns and a separately built feathered back'
    else:
        views = helmet_views(source,'diver' if item==1086 else 'fish')
        method = 'Original viewport or gill silhouette with a closed shell and separately placed profile ornaments'
    return views,{**evidence,'authoredProjection':method}


def glass_cel(art, old, direction, phase, profile):
    bright, dim, thickness, base, sweep = profile
    width,height = old.size
    radius_x = width*.49
    radius_y = height*.47
    light_x = (.17,.80,.83,.28)[direction] + (0,.018,.038,.016,-.009,-.017)[phase]
    artwork = art.resize((width,height),Image.Resampling.LANCZOS)
    for y in range(height):
        for x in range(width):
            red,green,blue,alpha = artwork.getpixel((x,y))
            u,v = (x+.5)/width,(y+.5)/height
            radius = (((x+.5-width*.5)/radius_x)**2 + ((y+.5-height*.465)/radius_y)**2)**.5
            rim = min(1,max(0,(radius-thickness)/(.96-thickness)))
            glint = max(0,1-abs(u-light_x)/.075-abs(v-.21)/.19)
            metal = min(1,max(0,(v-base)/.08))
            # Both glass and rim retain their own colors. The pane transmits the character layer under the polish.
            opacity = max(8 + rim*dim + glint*(bright-30), metal*bright)
            if sweep:
                center,tilt,spread,vertical=sweep
                bend=(v-vertical)**2*.48
                specular = max(0,1-abs(u-center-tilt*(v-vertical)-bend)/spread-abs(v-vertical)/.6)
                opacity = max(opacity,230*specular)
            if radius > .88 and v < .18:
                opacity = max(opacity,bright*(radius-.87)/.13)
            if alpha:
                shade = (1.0,.99,1.033,.966,1.023,.977)[phase] * (1.0,.987,1.016,.968)[direction]
                if glint and v<.40:
                    shade += glint * .07
                artwork.putpixel((x,y),(*(min(255,round(value*shade)) for value in (red,green,blue)),
                                        min(255,round(alpha*min(255,opacity)/255))))
    return artwork


def glass_fit(art, old, direction, phase, rules):
    plain = ((220,138,.72,.87),(188,125,.78,.90),(158,101,.80,.925),(145,98,.82,.94),
             (239,145,.66,.85),(245,163,.55,.86),(171,101,.67,.87),(141,80,.84,.95))
    centers = (.57,.48,.67,.40,.73,.83,.28,.90,.19)
    sweeps = ((x,tilt,spread,y) for x in centers for y in (.39,.53,.29) for spread in (.18,.25) for tilt in (.18,-.15))
    profiles = [(*base,None) for base in plain]
    profiles.extend((*base,sweep) for sweep in sweeps for base in plain)
    stock = sum(old.getchannel('A').histogram()[32:])
    for current in profiles:
        image = glass_cel(art,old,direction,phase,current)
        if CAP['matches'](image,rules):
            alpha = image.getchannel('A').point(CAP['ALPHA32'])
            visible = sum(alpha.histogram()[32:])
            if visible >= .35*stock:
                return image,{'glassProfile':current,'visibleGlassPixels':visible,'view':direction,'phase':phase}
    raise ValueError('No transparent original glass contour retains the face clearance, hair mount, and visible shell')


def register(item, metadata, old, repeats, mirrors, actors, views):
    limits, evidence=CAP['frame_constraints'](item,old,metadata['frames'],metadata,repeats,mirrors,actors)
    stride=metadata['frameCount']//metadata['directions']
    outputs,choices={},{}
    for index, rep in enumerate(repeats):
        if rep!=index:
            outputs[index],choices[index]=outputs[rep],{'repeatOf':rep}
        elif index in mirrors:
            outputs[index],choices[index]=ImageOps.mirror(outputs[mirrors[index]]),{'mirrorOf':mirrors[index]}
        else:
            view,phase=divmod(index,stride)
            try:
                if item==3900:
                    sprite,placement=glass_fit(views[view],old[index],view,phase,limits[index])
                elif item==1192 and view in (1,3):
                    sprite,placement=cloth_fit(views[view],old[index],view,phase,limits[index])
                else:
                    sprite,placement=CLEARANCE['fit'](views[view],old[index],view,phase,limits[index],item)
            except ValueError as error:
                raise ValueError(f'Frame {index}: {error}') from error
            outputs[index],choices[index]=sprite,placement
    return outputs,choices,evidence


def package(snapshot, check):
    inventory=IO['read'](HEAD['CATALOG'])
    registry={row['item_id']:row for row in inventory['items']}
    layer=IO['read'](CAP['REGISTER'])
    actors=WARDROBE['load_actors'](layer['actorLayers'])
    samples=CAP['fixed_actor_samples'](actors)
    icons=FOLLOW['icon_records']()
    selection_path=HERE/'selection.json'
    if snapshot:
        entries={row['nativePath'].casefold():row['installedSha256'] for row in IO['read'](snapshot)['resources']}
        selected=[]
        for item in ITEMS:
            gear=registry[item]
            native=FOLLOW['world_paths'](gear)
            icon=icons[item]
            if any(path.casefold() in entries for path in native) or entries.get(icon['nativePath'].casefold())!=icon['sha256']:
                raise ValueError(f'{item}: exact native appearance or original shop image changed')
            selected.append({'itemId':item,'resourceId':gear['resource_id'],'paths':native,'iconSha256':icon['sha256']})
        selection={'basis':IO['record'](snapshot.resolve()),'items':selected}
    else:
        selection=IO['read'](selection_path)
    source_pin=IO['json_write'](selection_path,selection,check)

    built,held,files,contracts,originals=[],[],[],[],{}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        base=HEAD['PREFIX']
        pins={inventory['sourceMember']:inventory['sourceMemberSha256'],
              base+CAP['CAP']['Z_INI']:layer['layerDepthConfig']['sha256'],
              base+CAP['CAP']['Z_CFG']:layer['compiledLayerSha256']}
        if any(IO['digest'](archive.read(path))!=pin for path,pin in pins.items()):
            raise ValueError('The catalog or world draw order differs from the fixed source')
        index=archive.read(base+'data/object.idx')
        packed={entry['path'].replace('\\','/').casefold() for entry in READER.parse_index(
            index,archive.getinfo(base+'data/object.pkg').file_size)['entries']}
        commodity=archive.read(SHOP['SHOP'])
        offers,_=SHOP['shop_routes'](commodity)
        for entry in selection['items']:
            item=entry['itemId']
            if item in VISUAL_HOLDS:
                held.append({**entry,'reason':VISUAL_HOLDS[item]})
                continue
            try:
                original,metadata=FOLLOW['inspect_world'](archive,entry,registry[item],packed)
                if item not in offers or icons[item]['sha256']!=entry['iconSha256']:
                    raise ValueError('The original icon or commodity route changed')
                directions,provenance=artwork(item,icons[item])
                old,repeats,mirrors=CAP['repeat_and_mirror'](original,metadata)
                new,poses,verification=register(item,metadata,old,repeats,mirrors,samples,directions)
                compiled,decoded,rgba=CODEC['replace_frames'](original,new)
                if IO['framing'](original,metadata['frames'])!=IO['framing'](compiled,decoded['frames']):
                    raise ValueError('Nonpixel bytes or frame metadata changed')
                pictures=[image for _,image in rgba]
                measurements=CAP['verify_pixels'](item,pictures,repeats,mirrors,verification)
            except ValueError as error:
                held.append({**entry,'reason':str(error)})
                continue
            out=HERE/str(item)
            preview=CAP['native_preview'](item,pictures,metadata['frames'],metadata,actors,layer['registration']['layerOrders'])
            contact=IO['png_write'](out/'native-contact.png',preview,check)
            if item==3900:
                stride=metadata['frameCount']//metadata['directions']
                directions=pictures[::stride]
            angles=[IO['png_write'](out/f'view-{direction}.png',cel,check)
                    for direction,cel in zip('enws',directions,strict=True)]
            frames=[{'index':i,**IO['png_write'](out/'frames'/f'{i:02}.png',im,check)} for i,im in enumerate(pictures)]
            for path in entry['paths']:
                pin={'nativePath':path,'sourceSha256':IO['digest'](original),'sourceLoose':True,'sourcePacked':False}
                files.append({**pin,**IO['write'](out/Path(path).name,compiled,check),'frames':frames})
                contracts.append({**pin,'metadata':metadata})
                originals[path]=original
            built.append({'itemId':item,'contact':contact,'views':angles,'fit':poses,'faceAndHair':measurements,
                          'commodityRoutes':offers[item],**provenance})
    render=IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':source_pin,'items':built,
                        'pending':held,'sourceCommoditySha256':IO['digest'](commodity),'nativeRuntimeVerified':False},check)
    overlay=HERE/'overlay'
    contract=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
                            'sourceArchiveSha256':inventory['sourceArchiveSha256'],'items':contracts},check)
    manifest=overlay/'manifest.json'
    receipt=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                              'renderEvidence':render,'items':files},check)
    print(f'{len(built)} native cap designs / {len(files)} files / {sum(len(row["frames"]) for row in files)} occupied frames')
    for entry in held:
        print(entry['itemId'],entry['reason'])
    return manifest,receipt,originals,files


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    flags=parser.parse_args()
    result=package(flags.from_readback,flags.check)
    if flags.fixture and result[3]:
        CAP['exercise'](*result,flags.check)
