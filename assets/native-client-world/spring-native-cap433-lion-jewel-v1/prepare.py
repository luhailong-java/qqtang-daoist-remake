"""Install the original horned lion hood and its separately positioned dye banks."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
WORLD = HERE.parent
BASE = runpy.run_path(str(WORLD / 'spring-native-caps-direction-final-candidates-v1/prepare.py'))
MATERIAL = runpy.run_path(str(HERE / 'paint_views.py'))
HEAD, FOLLOW, CAP, IO, CODEC, WARDROBE, SHOP = (
    BASE[key] for key in ('HEAD', 'FOLLOW', 'CAP', 'IO', 'CODEC', 'WARDROBE', 'SHOP'))
ITEM = 433
ACTIONS = {'stand': 4, 'walk': 24}


def placed_mask(image, origin, size):
    local = Image.new('RGBA', size)
    local.alpha_composite(image, origin)
    return local


def world_relative(source, target):
    return tuple(a-b for a, b in zip(source['frameOffset'], target['frameOffset'], strict=True))


def luminosity(layer):
    tone = ImageOps.grayscale(layer).point(lambda v: min(255, round(v*.80 + 46)))
    return Image.merge('RGBA', (tone, tone, tone, layer.getchannel('A')))


def preserve_material(base, accent):
    # Keep the authored ruby and silk color at dye coordinates even where
    # antialiasing blends the accent with the underlying golden setting.
    support = accent.getchannel('A').point(lambda a: 255 if a >= 28 else 0)
    region = support.getbbox()
    if region is None:
        return
    left, top, right, bottom = region
    for y in range(top,bottom):
        for x in range(left,right):
            if not support.getpixel((x,y)):
                continue
            old_r,old_g,old_b,opacity = base.getpixel((x,y))
            if old_r >= 76 and old_r-old_g >= 37 and old_r-old_b >= 35 and abs(old_g-old_b) < 34:
                continue
            red,green,blue,_ = accent.getpixel((x,y))
            red = max(78,red)
            green = min(green,red-38)
            blue = max(green-30, min(blue,red-35,green+30))
            base.putpixel((x,y),(red,green,blue,opacity))


def fit_main(art, accent, raw, checks, phase):
    original = raw.getchannel('A').point(lambda value: 255 if value >= 32 else 0)
    width, height = raw.size
    solid_rows = [y for y in range(height) if original.crop((0,y,width,y+1)).histogram()[255] >= width*.27]
    first, last = solid_rows[0], solid_rows[-1]+1
    local = CAP['art_phase'](art, phase, 0)
    layer_alpha = local.getchannel('a')
    tone_factor = CAP['STRENGTH'][phase]
    if phase:
        recolored = local.convert('RGBA')
        rgb = recolored.convert('RGB').point(lambda value: min(255, round(value*tone_factor))).convert('RGBA')
        rgb.putalpha(layer_alpha)
        local = rgb.convert('RGBa')
    for stretch_x, stretch_y in ((1,1),(.97,.97),(.97,.91),(.93,.91),(.89,.88),(.85,.85),(.81,.82),(.73,.73)):
        fitted_size = (round(width*stretch_x), round((last-first+3)*stretch_y))
        crown = local.resize(fitted_size, Image.Resampling.LANCZOS).convert('RGBA')
        fit_width, fit_height = crown.size
        for shift_y in (0,-1,1,-2,2,-3,3,-4,4,-5,-6,5):
            for shift_x in (0,-1,1,-2,2,-3,3,-4,4):
                x = (width-fit_width)//2+shift_x
                y = last-fit_height+shift_y
                if min(x,y) < 0 or x+fit_width > width or y+fit_height > height:
                    continue
                candidate = placed_mask(crown, (x,y), raw.size)
                candidate.alpha_composite(accent)
                active = candidate.getchannel('A').point(lambda value: 255 if value >= 32 else 0)
                overlap = ImageChops.darker(active, original).histogram()[255]
                union = ImageChops.lighter(active, original).histogram()[255]
                if overlap/union >= .54 and CAP['matches'](candidate, checks):
                    preserve_material(candidate,accent)
                    return candidate, {'crownOrigin': [x,y], 'crownSize': list(fitted_size), 'stockOverlapA32': overlap/union}
    raise ValueError(f'{ITEM}: no crown placement fits the native face, hair and ornament constraints')


def inspect(raw, expected_count):
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (meta['declaredCanvas'] != [100, 100] or meta['frameCount'] != expected_count or meta['directions'] != 4
            or meta['trailingByteLength'] or any(row['empty'] or row['pixelMode'] != 3 for row in meta['frames'])):
        raise ValueError('Unexpected Lion Hood native frame geometry')
    return meta, CAP['repeat_and_mirror'](raw, meta)


def pair(raw, raw_dye, action, art, materials, samples):
    meta, (stock, aliases, mirrors) = inspect(raw, ACTIONS[action])
    mono, (dye_stock, dye_aliases, dye_mirrors) = inspect(raw_dye, ACTIONS[action])
    if (aliases, mirrors) != (dye_aliases, dye_mirrors):
        raise ValueError('Native color and dye phase relationships differ')
    count = meta['frameCount']//4
    local_samples = {key: value for key, value in samples.items() if key[1] == action}
    constraints, verified = CAP['frame_constraints'](ITEM, stock, meta['frames'], meta, aliases, mirrors, local_samples)
    _, dye_verified = CAP['frame_constraints'](ITEM, dye_stock, mono['frames'], mono, aliases, mirrors, local_samples)
    normal, gray, layouts = {}, {}, []
    for index, (ordinary, dye) in enumerate(zip(meta['frames'],mono['frames'],strict=True)):
        direction, phase = divmod(index,count)
        displacement = world_relative(dye, ordinary)
        if min(displacement) < 0 or any(at+span > dimension for at,span,dimension in zip(
                displacement, dye_stock[index].size, stock[index].size, strict=True)):
            raise ValueError('Dye registration is outside its parent view')
        if index != aliases[index]:
            normal[index], gray[index] = normal[aliases[index]], gray[aliases[index]]
            placement = {'aliasOf': aliases[index]}
        elif index in mirrors:
            normal[index], gray[index] = (ImageOps.mirror(bank[mirrors[index]]) for bank in (normal,gray))
            placement = {'mirrorOf': mirrors[index]}
        else:
            accent, tint, dye_layout = MATERIAL['accrual'](dye_stock[index],materials,direction,phase)
            gray[index] = luminosity(tint)
            small = placed_mask(accent, displacement, stock[index].size)
            try:
                normal[index], placement = fit_main(art[direction], small, stock[index], constraints[index], phase)
            except ValueError as exc:
                raise ValueError(f'{action} frame {index}: {exc}') from exc
            placement['materialRegions'] = dye_layout
        layouts.append({'index':index, 'worldPosition':ordinary['frameOffset'], 'dyePosition':dye['frameOffset'],
                        'ordinarySize':list(stock[index].size), 'dyeSize':list(dye_stock[index].size), **placement})
    compiled, upgraded, color_images = CODEC['replace_frames'](raw, normal)
    dyed, changed, dye_images = CODEC['replace_frames'](raw_dye, gray)
    for original, out, before, after in ((raw,compiled,meta,upgraded),(raw_dye,dyed,mono,changed)):
        if IO['framing'](original,before['frames']) != IO['framing'](out,after['frames']):
            raise ValueError('The color or dye bank changed native frame headers')
    color = [im for _, im in color_images]
    grays = [im for _, im in dye_images]
    coverage = CAP['verify_pixels'](ITEM,color,aliases,mirrors,verified)
    dye_coverage = CAP['verify_pixels'](ITEM,grays,aliases,mirrors,dye_verified)
    for index, (pic, gray_picture) in enumerate(zip(color,grays,strict=True)):
        ordinary, dye = meta['frames'][index], mono['frames'][index]
        cx, cy = world_relative(dye, ordinary)
        tinted_points = 0
        for y in range(gray_picture.height):
            for x in range(gray_picture.width):
                red,green,blue,opacity = gray_picture.getpixel((x,y))
                if opacity < 32:
                    continue
                tinted_points += 1
                if max(red,green,blue)-min(red,green,blue) > 8 or not MATERIAL['red'](pic.getpixel((x+cx,y+cy))):
                    color_sample = pic.getpixel((x+cx,y+cy))
                    raise ValueError(f'{action} frame {index}: tint escapes the ruby or red silk at {(x,y)}, '
                                     f'base={color_sample}, dye={(red,green,blue,opacity)}')
        if tinted_points < 12:
            raise ValueError(f'{action} frame {index}: dye coverage disappeared')
        layouts[index]['isolatedDyePixelsA32'] = tinted_points
    return ((compiled,meta,color),(dyed,mono,grays)), (layouts,coverage,dye_coverage)


def preview(banks, action, actors, order):
    (_,meta,color), (_,mono,dyes) = banks
    stride = meta['frameCount']//4
    stage = Image.new('RGBA',(848,112*len(actors)),'#263d32')
    text = ImageDraw.Draw(stage)
    for row, (actor, motions) in enumerate(actors.items()):
        for direction in range(4):
            phase = 2 if action == 'walk' else 0
            index = direction*stride + min(stride-1,phase)
            for sample in (0,1):
                pieces = WARDROBE['at_camera'](motions[action],direction,phase,action)
                view = color[index].copy()
                if sample:
                    tint = ImageOps.colorize(ImageOps.grayscale(dyes[index]),'#47255e','#e7bee2').convert('RGBA')
                    tint.putalpha(dyes[index].getchannel('A'))
                    view.alpha_composite(tint,world_relative(mono['frames'][index],meta['frames'][index]))
                pieces['cap'] = view, meta['frames'][index]['frameOffset']
                tile = Image.new('RGBA',(100,100),'#46634e')
                for layer in order[action][direction]:
                    if layer in pieces:
                        im, coords = pieces[layer]
                        tile.alpha_composite(im,tuple(coords))
                x, y = (4*sample+direction)*106+3, row*112
                stage.alpha_composite(tile,(x,y+11))
                text.text((x,y+1),f'{actor} {"ENWS"[direction]}'+(' tint' if sample else ''),fill='#f0e1bc')
    return stage


def build(check):
    catalog = IO['read'](HEAD['CATALOG'])
    definition = next(row for row in catalog['items'] if row['item_id'] == ITEM)
    paths = {action: tuple(f'object/cap/cap26_{action}{suffix}.img' for suffix in ('','_m'))
             for action in ACTIONS}
    if definition['resource_id'] != 26 or set(sum(paths.values(), ())) != set(FOLLOW['world_paths'](definition)):
        raise ValueError('The fixed Lion Hood registration differs')
    register = IO['read'](CAP['REGISTER'])
    layers = register['actorLayers']
    actors = WARDROBE['load_actors'](layers)
    samples = CAP['fixed_actor_samples'](actors)
    icon = FOLLOW['icon_records']()[ITEM]
    source, source_refs = FOLLOW['art_records'](icon)
    views, material, generation = MATERIAL['artwork'](source)
    art_sources = [IO['png_write'](HERE/f'view-{heading}.png',im,check)
                   for heading, im in zip('enws',views,strict=True)]
    material_sources = [IO['png_write'](HERE/f'{heading}.png',im,check)
                        for heading, im in zip(('ruby','silk'),material,strict=True)]
    items, sources, originals, actions = [],[],{},{}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']:catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']:register['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']:register['compiledLayerSha256'],
                prefix + 'Client.exe':register['clientExeSha256']}
        if any(IO['digest'](archive.read(name)) != digest for name,digest in pins.items()):
            raise ValueError('The reference archive, client renderer hash or layer order changed')
        offers, _ = SHOP['shop_routes'](archive.read(SHOP['SHOP']))
        if ITEM not in offers:
            raise ValueError('The Lion Hood has no recorded shop offer')
        for action, destinations in paths.items():
            raw, raw_dye = (archive.read(prefix + name) for name in destinations)
            banks, (proof, check_color, check_dye) = pair(raw,raw_dye,action,views,material,samples)
            for channel, name, original, (blob, metadata, pictures) in zip(
                    ('base','dye'),destinations,(raw,raw_dye),banks,strict=True):
                folder = HERE/action/channel
                identity = {'nativePath':name,'sourceLoose':True,'sourcePacked':False,'sourceSha256':IO['digest'](original)}
                sources.append({**identity,'metadata':metadata})
                frames = [{'index':index, **IO['png_write'](folder/f'{index:02}.png',im,check)}
                          for index, im in enumerate(pictures)]
                items.append({**identity,**IO['write'](folder/Path(name).name,blob,check),'frames':frames})
                originals[name] = original
            staged_preview = preview(banks,action,actors,register['registration']['layerOrders'])
            actions[action] = {'preview':IO['png_write'](HERE/action/'native-contact.png',staged_preview,check),
                               'reregistration':proof,'baseFaceHair':check_color,'dyeFaceHair':check_dye}
    evidence = IO['json_write'](HERE/'render-evidence.json',{'itemId':ITEM,'resourceId':26,'reference':source,
        'inventoryProvenance':source_refs,'generation':generation,'views':art_sources,'selectedTintMaterials':material_sources,
        'offer':offers[ITEM],'actions':actions,'nativeRuntimeVerified':False},check)
    overlay = HERE/'overlay'
    contract = IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':catalog['sourceArchiveSha256'],'items':sources},check)
    manifest = overlay/'manifest.json'
    result = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'items':items,
        'sourceContract':contract,'renderEvidence':evidence,'nativeRuntimeVerified':False},check)
    return manifest,result,originals,items


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    output = build(args.check)
    if args.fixture:
        CAP['exercise'](*output,args.check)
    print('Four Lion Hood banks verified across 56 color and dye positions')
