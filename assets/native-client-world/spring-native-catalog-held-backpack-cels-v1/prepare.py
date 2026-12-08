"""Register separate painted parts and perspective fits for eight original back accessories."""

import argparse
from configparser import ConfigParser
from pathlib import Path
from zipfile import ZipFile
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIT = runpy.run_path(str(HERE.parent/'spring-native-catalog-backpack-specials-v1/prepare.py'))
BACK, FOOT, WORLD, HALO, SHARED, IO, CODEC, READER, SHOP = (FIT[k] for k in
    ('BACK','FOOT','WORLD','HALO','SHARED','IO','CODEC','READER','SHOP'))
ITEMS = (1671,1920,1921,1993,2283,2526,3662,4111)
LEVELS = FIT['THRESHOLDS']
TRIM = BACK['BACK']['trim']
MASK = BACK['alpha_mask']
# Frame-local anchors for the separate parchment and each visible heart (x, y, opacity).
LETTER_ENVELOPE_X = (17,17,14,15,15,10,9,12,7,12,15,5,10,12,11,12,12,2,0,0,2,6,0,0)
LETTER_HEARTS = (
    ((0,0,255),(15,13,255),(8,23,255)), ((11,0,255),(0,15,255),(17,28,255)),
    ((0,0,255),(13,15,255),(4,32,255)), ((15,0,183),(0,16,104),(9,29,183)),
    ((0,3,48),(9,20,128)), ((0,0,48),),
    ((1,0,255),(0,12,255),(4,20,255)), ((12,0,255),(0,11,255),(3,22,255)),
    ((0,0,255),(9,8,255),(2,26,255)), ((0,0,207),(14,7,183),(3,31,255)),
    ((13,0,151),(0,4,72),(1,34,183)), ((3,23,48),),
    ((15,0,255),(0,13,255),(7,23,255)), ((6,0,255),(17,15,255),(0,28,255)),
    ((13,0,255),(0,15,255),(9,32,255)), ((0,0,183),(15,16,104),(6,29,183)),
    ((15,3,48),(6,20,128)), ((0,0,48),),
    ((9,0,255),(10,12,255),(6,20,255)), ((0,0,255),(15,15,255),(13,26,255)),
    ((11,0,255),(0,8,255),(5,26,255)), ((21,0,183),(0,10,128),(22,26,207)),
    ((3,0,72),(19,9,48),(15,27,207)), ((3,0,48),),
)


def select(readback,catalog,icons):
    previous = IO['read'](HERE.parent/'spring-native-catalog-backpack-specials-v1/render-evidence.json')
    hold = {r['itemId'] for r in previous['pending']}
    current = {r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](readback)['resources']}
    selected = []
    for i in ITEMS:
        r = catalog[i]
        rid = r['resource_id']
        icon = f'res/uiRes/icon/npack/npack{rid}.img'
        paths = [p for p in r['installed_files'] if p.startswith('object/npack/') and p.endswith('.img')]
        if i not in hold or r['category']!='npack' or len(paths)!=2 or icons[icon]['sha256']!=current.get(icon.casefold()):
            raise ValueError(f'{i}: prior review or verified inventory icon differs')
        if not any(p.casefold() in current for p in paths):
            selected.append({'itemId':i,'resourceId':rid,'iconPath':icon,'iconSha256':icons[icon]['sha256'],'nativePaths':paths})
    return {'baseline':IO['record'](readback.resolve()),'items':selected}


def part(art, rect):
    w,h = art.size
    return TRIM(art.crop((round(w*rect[0]),round(h*rect[1]),round(w*rect[2]),round(h*rect[3]))))


def row_spans(alpha):
    bins = []
    for y in range(alpha.height):
        row = [x for x in range(alpha.width) if alpha.getpixel((x,y))>0]
        bins.append((min(row),max(row)+1) if row else None)
    return bins


def smooth_span(rows, index, radius):
    begin,end = max(0,index-radius),min(len(rows),index+radius+1)
    visible = [r for r in rows[begin:end] if r]
    if not visible:
        return None
    center = sum((left+right)/2 for left,right in visible)/len(visible)
    span = sum(right-left for left,right in visible)/len(visible)
    return center,span


def contoured_art(art, source, angle, mirrored, axis, taper, strength=1):
    picture = FIT['transform'](art,angle,mirrored)
    target = MASK(source,32)
    turn = Image.Transpose.TRANSPOSE
    if axis=='row':
        picture,target = picture.transpose(turn),target.transpose(turn)
    width,height = target.size
    bounds = target.getbbox()
    if not bounds:
        return Image.new('RGBA',source.size)
    low,high = bounds[1],bounds[3]
    original = picture.convert('RGBa')
    sampling = original.resize((picture.width,(high-low)*3),Image.Resampling.LANCZOS).convert('RGBA')
    reference_rows = row_spans(target)
    original_rows = row_spans(MASK(sampling,33))
    scratch = Image.new('RGBa',(width*3,height*3))
    for y in range(low*3,high*3):
        at = y-low*3
        landmarks = smooth_span(reference_rows,y//3,1 if taper else 2)
        painted = original_rows[at]
        paint_near = smooth_span(original_rows,at,3)
        if landmarks is None or painted is None or paint_near is None:
            continue
        center,span = landmarks
        own_width = painted[1]-painted[0]
        ratio = own_width/max(1,paint_near[1])
        new_w = max(1,round(span*ratio*strength*3))
        shade = sampling.crop((painted[0],at,painted[1],at+1)).convert('RGBa')
        shade = shade.resize((new_w,1),Image.Resampling.LANCZOS)
        xpos = round(center*3-new_w/2)
        if xpos<0 or xpos+new_w>scratch.width:
            xpos = max(0,min(scratch.width-new_w,xpos))
        scratch.paste(shade,(xpos,y))
    out = scratch.resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
    return out.transpose(turn) if axis=='row' else out


def component_layout(alpha):
    return sorted(FOOT['HEARTS']['clusters'](alpha),key=lambda r:r['pixels'],reverse=True)


def palette_color(art, rect):
    swatch = part(art,rect).convert('RGBa').resize((1,1),Image.Resampling.LANCZOS).convert('RGBA')
    return swatch.getpixel((0,0))[:3]


def ribbon(art, old):
    mask = MASK(old,32)
    main = component_layout(mask)
    if not main:
        return Image.new('RGBA',old.size)
    # The arrowhead dominates one end of the ribbon. Use broad geometry to place the owned clasp.
    rows = [(x,y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x,y))]
    ends = (min(rows,key=lambda a:a[0]+a[1]//3),max(rows,key=lambda a:a[0]-a[1]//3))
    endpoint = max(ends,key=lambda p:sum(abs(x-p[0])<=5 and abs(y-p[1])<=5 for x,y in rows))
    if mask.width>=mask.height:
        left = endpoint[0]<mask.width/2
        anchors = [(x,y) for x,y in rows if x<=7] if left else [(x,y) for x,y in rows if x>=mask.width-8]
    else:
        anchors = [(x,y) for x,y in rows if y<=7]
    x,y = min(a[0] for a in anchors),min(a[1] for a in anchors)
    right,bottom = max(a[0] for a in anchors)+1,max(a[1] for a in anchors)+1
    gem = part(art,(.67,0,1,.36))
    origin = FIT['pose_window'](gem,old.size,(x,y,right,bottom),1.8)
    wire = Image.new('RGBA',(old.width*4,old.height*4))
    draw = ImageDraw.Draw(wire)
    points = []
    horizontal = old.width>=old.height
    length = old.width if horizontal else old.height
    for i in range(0,length,2):
        band = [(x,y) for x,y in rows if (x if horizontal else y) in range(i,min(length,i+2))]
        if band:
            px = sum(x for x,y in band)/len(band)
            py = sum(y for x,y in band)/len(band)
            points.append((round(px*4),round(py*4)))
    if len(points)>=2:
        draw.line(points,fill='#96424d',width=8,joint='curve')
        draw.line([(x,y-3) for x,y in points],fill='#e98e88',width=3,joint='curve')
    result = wire.resize(old.size,Image.Resampling.LANCZOS)
    if origin:
        result.alpha_composite(origin)
    return result


def dangling_lantern(art, old):
    pieces = component_layout(MASK(old,32))
    if len(pieces)<2:
        return None
    largest = pieces[0]['box']
    colored = part(art,(0,.12,1,.92))
    vase = FIT['pose_window'](colored,old.size,largest,2.4)
    if vase is None:
        return None
    draw = ImageDraw.Draw(vase)
    glow_color = palette_color(art,(.30,.68,.74,.96))
    for piece in pieces[1:]:
        if piece['pixels']>=10:
            x,y,right,bottom = piece['box']
            draw.ellipse((x,y,right-1,bottom-1),fill=(*glow_color,169))
    return vase


def heart_balloon(art, old, phase):
    simple = FIT['balloon'](art,old,phase)
    if simple is not None and MASK(simple,32).getbbox():
        return simple
    return None


def floating_letter(art, old, limits, reference, row):
    # Extract the top winged heart and the parchment as separate cels from the owned painting.
    heart = part(art, (.46, 0, 1, .247))
    matte = Image.new('L', art.size)
    ImageDraw.Draw(matte).polygon([
        (0, 100), (40, 100), (54, 115), (69, 126), (89, 131),
        (128, 130), (148, 144), (148, 226), (0, 226),
    ], fill=255)
    letter = art.copy()
    chops = FIT['ImageChops']
    letter.putalpha(chops.multiply(letter.getchannel('A'), matte))
    letter = TRIM(letter)
    index = row['index']
    mode = row['pixelMode']
    direction = index//6
    width = 30 if direction%2 else 17
    left = LETTER_ENVELOPE_X[index]
    bottom = (left, old.height-31, left+width, old.height)
    if direction in (2,3):
        letter,heart = ImageOps.mirror(letter),ImageOps.mirror(heart)
    best = None
    for offset in (0, -1, 1):
        for scale in (1, .94, .87, .79):
            ornaments = [(opacity, FIT['pose_window'](heart,old.size,(x,y,x+29,y+13),1.8,(offset,0),scale))
                         for x,y,opacity in LETTER_HEARTS[index]]
            if any(picture is None for _, picture in ornaments):
                continue
            for opacity, ornament in ornaments:
                ornament.putalpha(ornament.getchannel('A').point(lambda a: a * opacity // 255))
            for tilt in (0, 12, -12):
                composed = FIT['pose_window'](FIT['transform'](letter, tilt, False),
                                              old.size, bottom, 2.1)
                if composed is None:
                    continue
                for _, ornament in ornaments:
                    composed.alpha_composite(ornament)
                placed = FIT['clear_face_edge'](composed, limits, mode)
                if placed is None:
                    continue
                score = FIT['evaluate'](placed, reference, limits, mode)
                if score is not None and score >= .40 and (best is None or score > best[0]):
                    best = score, placed
    return best[1] if best else None


def choose_pose(art,src,row,item,direction,beat,limits,cache):
    reference = [MASK(src,k) for k in LEVELS]
    rectangle = reference[0].getbbox()
    if not rectangle:
        return Image.new('RGBA',src.size),{'projection':'transparent slot'}
    if item==1993:
        separate = ribbon(art,src)
        design = 'jade arrow fitting and hand-painted flexible ribbon'
    elif item==2283:
        separate = dangling_lantern(art,src)
        design = 'separate hanging lantern case and floor glow'
    elif item==4111:
        separate = heart_balloon(art,src,beat)
        design = 'independent heart-shaped balloon and flexible tether'
    elif item==3662:
        separate = floating_letter(art,src,limits,reference,row)
        design = 'separate winged-heart and parchment cels with the original fade cadence'
        if separate is None:
            raise ValueError(f'letter frame {row["index"]} exceeds the protected face or footprint')
    else:
        separate = None
        design = 'original material fitted through separate near edge and broad profiles'
    if separate:
        score = FIT['evaluate'](separate,reference,limits,row['pixelMode'])
        if score is not None and score>=.40:
            return separate,{'projection':design,'silhouetteScore':round(score,4)}
    angles = ((0,15,-15,32,-32,55,-55) if item in (1920,1921,1671,1993,2526) else (0,12,-12,28,-28))
    using_axis = 'row' if src.width>src.height*1.35 and item in (1993,2526) else 'column'
    best = None
    for mirror in (direction==0,direction!=0):
        for angle in angles:
            for coverage in (.84,1,1.12):
                key = (src.size,IO['digest'](reference[0].tobytes()),mirror,angle,coverage,using_axis)
                if key not in cache:
                    cache[key] = contoured_art(art,src,angle,mirror,using_axis,item in (1993,4111),coverage)
                projected = cache[key]
                if limits:
                    safe = FIT['clear_face_edge'](projected,limits,row['pixelMode'])
                    if safe is None:
                        continue
                else:
                    safe = projected
                score = FIT['evaluate'](safe,reference,limits,row['pixelMode'])
                if score is not None and (best is None or score>best[0]+.005):
                    best = (score,safe,{'projection':design,'axis':using_axis,'angle':angle,'flip':mirror,'widthFactor':coverage})
    if best is None or best[0]<.40:
        raise ValueError(f'frame {row["index"]} requires additional orthographic painting ({best[0]:.3f})'
                         if best is not None else f'frame {row["index"]} adds face overlap with candidate artwork')
    score,image,result = best
    return image,{**result,'silhouetteScore':round(score,4)}


def render(raw,item,art,actors,depth):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    rows = [r for r in meta['frames'] if not r['empty']]
    if (meta['declaredCanvas'],meta['directions'],meta['frameCount'],meta['trailingByteLength'])!=([100,100],4,24,0):
        raise ValueError('Accessory uses separate native structure')
    old = {r['index']:CODEC['decode_native_frame'](raw,r) for r in rows}
    links,alias = {},{}
    for row in rows:
        i = row['index']
        img = old[i]
        prior = alias.setdefault((img.size,img.tobytes()),i)
        east = i-12
        if prior!=i:
            main,mirror = links[prior][:2]
        elif 12<=i<18 and east in old and img.size==old[east].size and img.tobytes()==ImageOps.mirror(old[east]).tobytes():
            main,mirror = links[east][0],True
        else:
            main,mirror = i,False
        links[i] = main,mirror,prior
    limits = FIT['alpha_limits'](rows,old,6,links,actors,depth)
    placements,poses,cache = {},{},{}
    for row in rows:
        i = row['index']
        root,_,_ = links[i]
        if root!=i:
            continue
        facing,beat = divmod(i,6)
        proposed,fit = choose_pose(art,old[i],row,item,facing,beat,limits.get(i,()),cache)
        poses[i] = BACK['BACK']['light'](proposed,beat,facing)
        placements[i] = fit
    bank = {i:ImageOps.mirror(poses[root]) if mirror else poses[root] for i,(root,mirror,_) in links.items()}
    output,_,reread = CODEC['replace_frames'](raw,bank)
    decoded,_ = CODEC['inspect_native'](output,metadata_only=True)
    if IO['framing'](raw,rows)!=IO['framing'](output,[r for r in decoded['frames'] if not r['empty']]):
        raise ValueError('An original nonpixel byte changed')
    seen,physical,facts = {},{},[]
    for row,image in reread:
        i = row['index']
        root,mirror,repeat = links[i]
        if seen.setdefault((image.size,image.tobytes()),i)!=repeat:
            raise ValueError(f'frame {i}: original reuse did not survive output')
        if mirror and image.tobytes()!=ImageOps.mirror(physical[root]).tobytes():
            raise ValueError(f'frame {i}: exact East/West mirror did not survive output')
        alpha = [MASK(old[i],k) for k in LEVELS]
        score = BACK['silhouette_score'](alpha,image)
        if alpha[0].getbbox() and score<.40:
            raise ValueError(f'frame {i}: decoded artwork silhouette {score:.3f}')
        if i==root and FIT['evaluate'](image,alpha,limits.get(root,()),8) is None:
            raise ValueError(f'frame {i}: decoded artwork covers additional face')
        physical[i] = image
        checked = [{'actor':name,'alpha':k,'source':n,
                    'rendered':FIT['ImageChops'].darker(MASK(physical[root],k),box).histogram()[255]}
                   for name,k,box,n in limits.get(root,())]
        facts.append({'index':i,'offset':row['frameOffset'],'originalReuse':repeat,'mirrorOf':root if mirror else None,
                      'placement':placements[root],'alphaOverlap':round(score,4),'faceCoverage':checked})
    return output,meta,physical,facts


def build(readback,check):
    registry = IO['read'](BACK['CATALOG'])
    catalog = {r['item_id']:r for r in registry['items']}
    icons = {r['nativePath']:r for r in IO['read'](FIT['ICON_MANIFEST'])['items']}
    selection = HERE/'selection.json'
    found = select(readback,catalog,icons) if readback else IO['read'](selection)
    pick = IO['json_write'](selection,found,check)
    items,contract,originals,reports,gallery,pending = [],[],{},[],[],[]
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    with ZipFile(SHARED['ARCHIVE']) as z:
        prefix = SHARED['PREFIX']
        config_name = BACK['BACK']['LAYER_PATH']
        pin = z.read(prefix+config_name)
        config = ConfigParser(interpolation=None)
        config.read_string(pin.decode('gb18030'))
        layers = {action:{d:{key:config.getint(action,f'{part}_z_{d}') for key,part in
                  (('leg','leg'),('cloth','cloth'),('face','face'),('hair','hair'),('cap','cap'),('attachment','npack'))}
                  for d in SHARED['DIRECTIONS']} for action in ('stand','walk')}
        shop = z.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        index = z.read(prefix+'data/object.idx')
        length = z.getinfo(prefix+'data/object.pkg').file_size
        packed = {r['path'].replace('\\','/').casefold() for r in READER.parse_index(index,length)['entries']}
        if IO['digest'](z.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('Fixed inventory catalog changed')
        for entry in found['items']:
            item = entry['itemId']
            paths = entry['nativePaths']
            if item not in offers or any(p.casefold() in packed for p in paths):
                raise ValueError(f'{item}: fixed shop binding or path shadow changed')
            art,authored = BACK['own_art'](entry,icons)
            validated,cache = [],{}
            try:
                for p in paths:
                    action = Path(p).stem.rsplit('_',1)[1]
                    original = z.read(prefix+p)
                    digest = IO['digest'](original),repr(layers[action])
                    if digest not in cache:
                        cache[digest] = render(original,item,art,actors,layers[action])
                    validated.append((p,action,original,*cache[digest]))
            except ValueError as e:
                pending.append({'itemId':item,'nativePaths':paths,'review':str(e)})
                continue
            actions = []
            for p,action,raw,binary,meta,frames,info in validated:
                folder = HERE/str(item)/action
                base = {'nativePath':p,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
                record = IO['write'](folder/Path(p).name,binary,check)
                png = [{'index':i,**IO['png_write'](folder/f'{i:02}.png',im,check)} for i,im in frames.items()]
                items.append({**base,**record,'frames':png})
                contract.append({**base,'metadata':meta})
                originals[p] = raw
                actions.append({'nativePath':p,'frames':info})
            reports.append({'itemId':item,'originalArt':authored,'actions':actions})
            _,_,_,_,m,raster,_ = validated[0]
            gallery.append((item,m,raster))
    previews = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',FIT['contact'](gallery[i:i+6],actors,layers['stand']),check)
                for i in range(0,len(gallery),6)]
    report = IO['json_write'](HERE/'render-evidence.json',{'selection':pick,'items':reports,'pending':pending,
              'mountDepth':{'nativePath':config_name,'sha256':IO['digest'](pin),'layers':layers},
              'shopSha256':IO['digest'](shop),'preview':previews},check)
    sources = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                'items':contract},check)
    manifest = HERE/'manifest.json'
    result = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':sources,
                                       'renderEvidence':report,'items':items},check)
    print(f'{len(reports)} original four-direction pieces, {len(items)} files, {sum(len(r["frames"]) for r in items)} nonempty positions')
    for note in pending:
        print(note['itemId'],note['review'])
    return manifest,result,originals,items


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    args = parser.parse_args()
    release = build(args.from_readback,args.check)
    if args.fixture:
        WORLD['exercise'](*release,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,release[2])
