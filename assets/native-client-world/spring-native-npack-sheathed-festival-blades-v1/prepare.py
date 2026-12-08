"""Install the original sheathed sword and moon-blade turns in their native back-attachment banks."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
FOLDED = runpy.run_path(str(HERE.parent/'spring-native-catalog-npack-folded-backs-v1/prepare.py'))
IO, FIT, BACK, SHARED, CODEC, WORLD = (FOLDED[k] for k in ('IO','FIT','BACK','SHARED','CODEC','WORLD'))
ITEMS = (134,135,434,458,2107,2382,3832,4648)
GROUPS = {item: (name,row) for name, items in (('a',ITEMS[:4]),('b',ITEMS[4:]))
          for row, item in enumerate(items)}
GEOMETRY = {134:([75,52], (24,), 3), 4648:([100,100], (4,24), 8)}
MASK = BACK['alpha_mask']
HELD = FOLDED['HELD']
FOLDED['fit'].__globals__['FLEXIBLE'] = frozenset(ITEMS)


def separate_row(sheet, row, item):
    if sheet.mode != 'RGBA' or sheet.width%3 or sheet.getchannel('A').getextrema() != (0,255):
        raise ValueError(f'{item}: Expected transparent four-row sprite atlas')
    clean = sheet.getchannel('A').point(lambda value: 255 if value >= 120 else 0)
    clean = clean.filter(ImageFilter.MedianFilter(5))
    _, rows = clean.getprojection()
    expected_span = sheet.height/4
    cuts = [0]
    for number in (1,2,3):
        estimate = round(number*expected_span)
        edge = round(expected_span*.20)
        clear = [y for y in range(estimate-edge,estimate+edge+1) if not any(rows[y-3:y+4])]
        if not clear:
            raise ValueError(f'{item}: neighboring painted rows are not separated')
        cuts.append(min(clear,key=lambda y: abs(y-estimate)))
    cuts.append(sheet.height)
    # Pad each row before the existing directional splitter validates its border.
    belt = sheet.crop((0,cuts[row],sheet.width,cuts[row+1]))
    strip = Image.new('RGBA',(belt.width,belt.height+16))
    strip.alpha_composite(belt,(0,8))
    pictures, boxes = FOLDED['separate'](strip,item)
    window_y = cuts[row]-8
    return pictures, [[left,top+window_y,right,bottom+window_y] for left,top,right,bottom in boxes]


def authored(entry, icons):
    _, record = BACK['own_art'](entry,icons)
    item = entry['itemId']
    group, row = GROUPS[item]
    path = HERE/f'atlas-{group}.generation.json'
    receipt = IO['read'](path)
    reference = next((p for p in receipt['actualInputs'] if p['itemId'] == item),None)
    if (receipt['provider'] != 'built-in image_gen' or not receipt['transparentBackgroundRequested']
            or reference is None or reference['source'] != record['paintedCell'] or reference['row'] != row):
        raise ValueError(f'{item}: inventory painting mismatch in actual generation inputs')
    WORLD['verified'](reference['source'])
    with Image.open(WORLD['verified'](receipt['localMaster'])) as atlas:
        pictures, boxes = separate_row(atlas,row,item)
    return pictures, {**record,'actualGeneration':IO['record'](path),
                      'actualDirectionOrder':['east','north','west reflected','south'],
                      'masterWindowsLeftTopRightBottom':boxes}


def frame_links(images, stride):
    unique, links = {}, {}
    for index, picture in images.items():
        first = unique.setdefault((picture.size,picture.tobytes()),index)
        opposite = images.get(index-2*stride)
        if first != index:
            root, flip, _ = links[first]
        elif (2*stride <= index < 3*stride and opposite is not None and picture.size == opposite.size
              and picture.tobytes() == ImageOps.mirror(opposite).tobytes()):
            root, parent_flip, _ = links[index-2*stride]
            flip = not parent_flip
        else:
            root, flip = index,False
        links[index] = root,flip,first
    return links


def close_profile(cel, native, strength):
    """Foreshorten the painted sword and knot together in a narrow side view."""
    footprint = MASK(native,32)
    left, top, right, bottom = footprint.getbbox()
    painted = cel.crop(MASK(cel,40).getbbox()).convert('RGBa')
    strip = painted.resize((painted.width,bottom-top),Image.Resampling.LANCZOS).convert('RGBA')
    swatch_spans = HELD['row_spans'](MASK(strip,48))
    out = Image.new('RGBA',native.size)
    for y, span in enumerate(HELD['row_spans'](footprint)[top:bottom],top):
        sample = swatch_spans[y-top]
        if sample is None or span is None:
            continue
        x0,x1 = span
        width = max(1,round((x1-x0)*strength))
        color = strip.crop((sample[0],y-top,sample[1],y-top+1)).convert('RGBa')
        shade = color.resize((width,1),Image.Resampling.LANCZOS).convert('RGBA')
        shade.putalpha(shade.getchannel('A').point(lambda value: min(255,round(value*1.32))))
        out.paste(shade,(max(left,min(right-width,(x0+x1-width)//2)),y))
    return out


def onto_mount(paint, native):
    """Keep supplemental motion light within the existing face-safe alpha envelope."""
    paint = paint.copy()
    paint.putalpha(ImageChops.darker(paint.getchannel('A'),native.getchannel('A')))
    return paint


def projection(cel, size, box):
    trim = cel.crop(MASK(cel,40).getbbox()).convert('RGBa')
    x0,y0,x1,y1 = box
    result = Image.new('RGBA',size)
    result.alpha_composite(trim.resize((x1-x0,y1-y0),Image.Resampling.LANCZOS).convert('RGBA'),(x0,y0))
    return result


def sword_echo(cel, native, direction, phase, width_ratio, spread):
    """Draw the moving purple inlay as two fading trails behind the painted steel."""
    x0,y0,x1,y1 = MASK(native,32).getbbox()
    width,height = x1-x0,y1-y0
    middle = (x0+x1)/2 + (1 if direction==0 else -1 if direction==2 else 0)
    blade = max(3,round(width*width_ratio))
    edge = round(middle-blade/2)
    hilt_y = y0+round(height*.86)
    body = projection(cel,native.size,(edge,y0,edge+blade,y1))
    trails = Image.new('RGBA', (native.width*3,native.height*3))
    ink = ImageDraw.Draw(trails)
    for side in (-1,1):
        tips = ((middle+side*width*spread,y0+height*.14),
                (middle+side*width*spread*.69,y0+height*.34),
                (middle+side*width*.09,hilt_y-height*.09))
        line = [(round(x*3),round(y*3)) for x,y in tips]
        ink.line(line,fill=(163,127,201,176),width=max(4,round(width*.29)),joint='curve')
        ink.line(line,fill=(93,45,141,211),width=max(3,round(width*.19)),joint='curve')
        gleam = [(x+side,y) for x,y in line]
        ink.line(gleam,fill=(236,166+phase*3,255,204),width=3,joint='curve')
    echo = onto_mount(trails.resize(native.size,Image.Resampling.LANCZOS),native)
    echo.alpha_composite(body)
    return echo


def ember_veil(cel, native, direction, phase, core, veil):
    """Place the crossed jade blades above a separate moving gold and red light layer."""
    footprint = MASK(native,32)
    x0,y0,x1,y1 = footprint.getbbox()
    width,height = x1-x0,y1-y0
    w,h = round(width*core),round(height*.78)
    left = x0+(width-w)//2
    top = y0+round(height*.18)
    blade = projection(cel,native.size,(left,top,left+w,top+h))
    pixels = Image.new('RGBA',native.size)
    dots = ImageDraw.Draw(pixels)
    # Keep the blaze continuous while tiny orange-gold embers move between the blade tips.
    palette = ((106,64,37),(188,89,46),(225,123,46),(243,175,72),(255,223,137))
    for y,span in enumerate(HELD['row_spans'](footprint)):
        if span is None:
            continue
        l,r = span
        midpoint = (l+r)/2
        for x in range(l,r):
            column = (x-midpoint)/max(1,r-l)
            height_fraction = (y-y0)/height
            lane = abs(column)*2
            spark = (7*x+11*y+13*phase+direction)%47
            color = palette[min(4,max(0,round(4*(1-.68*lane)-1.1*height_fraction)+(spark==1)))]
            edge_fade = 53*lane + 46*abs(height_fraction-.53)
            opacity = round(veil-edge_fade + (23 if spark in (5,6) else 0))
            dots.point((x,y),fill=(*color,min(255,opacity)))
    light = onto_mount(pixels.filter(ImageFilter.GaussianBlur(.8)),native)
    light.alpha_composite(blade)
    return light


def fit_blade(views, old, row, item, direction, phase, rules, cache):
    cel = views[direction]
    silhouette = [MASK(old,level) for level in FIT['THRESHOLDS']]
    mount = silhouette[0].getbbox()
    mode = row['pixelMode']
    error = None
    old_width = mount[2]-mount[0]
    effects = item == 2382 or item == 2107 and old_width > 30
    if not effects:
        try:
            return FOLDED['fit'](cel,old,row,item,direction,phase,rules,cache)
        except ValueError as fail:
            error = str(fail)
    options = []
    if item == 134 and direction in (0,2):
        options = [(close_profile(cel,old,width), {'mount':'foreshortened painted scabbard and tassel','scale':width})
                   for width in (.79,.94,1,1.12)]
    if item == 2107:
        if old_width > 30:
            options = [(sword_echo(cel,old,direction,phase,width,spread),
                        {'mount':'independent steel and purple swing echoes','coreWidth':width,'echoSpread':spread})
                       for width in (.18,.22,.26,.31) for spread in (.28,.34,.41)]
        else:
            options = [(close_profile(cel,old,width),{'mount':'foreshortened silver inlay and violet handle','scale':width})
                       for width in (.78,.90,1,1.08)]
    if item == 2382:
        # In the profile the metal remains crossed even when the two hi-res painted edges merge.
        profile = views[1] if direction in (0,2) else cel
        if direction == 2:
            profile = ImageOps.mirror(profile)
        options = [(ember_veil(profile,old,direction,phase,width,opacity),
                    {'mount':'independently painted jade blades with a separate ember veil','crossedWidth':width,
                    'emberOpacity':opacity}) for width in (.53,.65,.75,.87) for opacity in (137,154,173)]
    best = None
    for picture, detail in options:
        for candidate, clipped in ((picture,False),(onto_mount(picture,old),True)):
            score = FIT['evaluate'](candidate,silhouette,rules,mode)
            if score is not None and (best is None or score-.016*clipped > best[0]):
                best = score-.016*clipped,score,candidate,{**detail,'boundedEffects':clipped}
    if best is not None and best[1] >= .40:
        _,score,picture,detail = best
        return picture,{**detail,'silhouetteScore':round(score,4),'nativeWindow':mount}
    if error:
        raise ValueError(error)
    return FOLDED['fit'](cel,old,row,item,direction,phase,rules,cache)


def render(raw, item, views, actors, layers):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    declared, lengths, mode = GEOMETRY.get(item,([100,100],(24,),3))
    if (meta['declaredCanvas'] != declared or meta['directions'] != 4 or meta['frameCount'] not in lengths
            or meta['trailingByteLength'] or any(row['empty'] or row['pixelMode'] != mode for row in meta['frames'])):
        raise ValueError(f'{item}: original nPack framing changed')
    rows = meta['frames']
    original = {row['index']:CODEC['decode_native_frame'](raw,row) for row in rows}
    stride = meta['frameCount']//4
    links = frame_links(original,stride)
    limits = FIT['alpha_limits'](rows,original,stride,links,actors,layers)
    frames, poses, cache = {}, {}, {}
    for row in rows:
        index = row['index']
        if links[index][0] != index:
            continue
        view, phase = divmod(index,stride)
        picture, poses[index] = fit_blade(views,original[index],row,item,view,phase,limits.get(index,()),cache)
        frames[index] = BACK['BACK']['light'](picture,phase,view)
    staged = {i:ImageOps.mirror(frames[root]) if flipped else frames[root] for i,(root,flipped,_) in links.items()}
    changed, decoded, images = CODEC['replace_frames'](raw,staged)
    if IO['framing'](raw,rows) != IO['framing'](changed,decoded['frames']):
        raise ValueError('Original nPack header or nonpixel bytes changed')
    pictures, proof, aliases = {}, [], {}
    for row, image in images:
        index = row['index']
        root, reflected, prior = links[index]
        if aliases.setdefault((image.size,image.tobytes()),index) != prior:
            raise ValueError(f'Frame {index}: original nPack reuse changed')
        if reflected and image.tobytes() != ImageOps.mirror(pictures[root]).tobytes():
            raise ValueError(f'Frame {index}: original east-west reflection changed')
        masks = [BACK['alpha_mask'](original[index],value) for value in FIT['THRESHOLDS']]
        score = BACK['silhouette_score'](masks,image)
        if score < .40 or (index == root and FIT['evaluate'](image,masks,limits.get(root,()),8) is None):
            raise ValueError(f'Frame {index}: decoded A32/A128 overlap or face protection failed ({score:.3f})')
        pictures[index] = image
        facing_picture = pictures[root]
        tested = [{'actor':name,'alpha':threshold,'sourceMax':allowed,'outputOverlap':ImageChops.darker(
                    BACK['alpha_mask'](facing_picture,threshold),face).histogram()[255]}
                  for name,threshold,face,allowed in limits.get(root,())]
        proof.append({'index':index,'offset':row['frameOffset'],'overlap':round(score,4), 'repeatOf':prior,
                      'mirrorOf':root if reflected else None, 'placement':poses[root],'faceTests':tested})
    return changed,meta,pictures,proof


def phase_contact(item, meta, frames, actor, layers):
    stride = meta['frameCount']//4
    out = Image.new('RGB',(102*stride,438),'#314e3d')
    label = ImageDraw.Draw(out)
    for view,direction in enumerate(SHARED['DIRECTIONS']):
        for phase in range(stride):
            equipment_index = view*stride+phase
            actor_index = view*6+phase
            assets = {key:actor[key][actor_index] for key in ('leg','cloth','face','hair','cap') if key in actor}
            assets['attachment'] = meta['frames'][equipment_index]['frameOffset'],frames[equipment_index]
            preview = Image.new('RGBA',(100,100),'#426551')
            for key in sorted(assets,key=layers[direction].get):
                offset,image = assets[key]
                preview.alpha_composite(image,tuple(offset))
            x,y = phase*102+1,view*109+10
            out.paste(preview,(x,y))
            label.text((x+1,y-10),f'{item} {direction} {phase}',fill='#ffedc3')
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    builder = FOLDED['build']
    builder.__globals__.update(HERE=HERE,ITEMS=ITEMS,authored=authored,render=render,
                               phase_contact=phase_contact,__doc__=__doc__)
    result = builder(args.from_readback,args.check)
    if not result[3]:
        raise SystemExit('No verified blade bank was written')
    if args.fixture:
        WORLD['exercise'](*result,args.check)
