"""Build original four-direction small backpacks, capes, and dangling back accessories."""

import argparse
from collections import defaultdict
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BACK = runpy.run_path(str(HERE.parent/'spring-native-catalog-backpacks-motion-v1/prepare.py'))
FOOT = runpy.run_path(str(HERE.parent/'spring-native-catalog-footprints-motion-v1/prepare.py'))
WORLD, HALO, SHARED, IO, CODEC, READER, SHOP = (BACK[k] for k in ('WORLD','HALO','SHARED','IO','CODEC','READER','SHOP'))
ITEMS = (47,57,1100,1550,1551,1671,1920,1921,1993,2167,2168,2171,2283,2526,3662,4111)
BALLOONS = {1550,1551,4111}
FOLDED = {47,57,2168,2171}
TAILS = {1993,2167,2526}
UPRIGHT = {47,57,1550,1551,2168,2171,2283,4111}
ICON_MANIFEST = ROOT/'assets/native-client-ui/npack-extra-v1/manifest.json'
PREVIOUS = HERE.parent/'spring-native-catalog-backpacks-placement-v1/render-evidence.json'
THRESHOLDS = (32,128)
LUT = [(((value*32+127)//255)*255+16)//32 for value in range(256)]


def choose(readback, catalog, icons):
    baseline = IO['read'](readback)
    active = {i['nativePath'].casefold():i['installedSha256'] for i in baseline['resources']}
    pending = {r['itemId'] for r in IO['read'](PREVIOUS)['remaining']}
    selected = []
    for item in ITEMS:
        entry = catalog[item]
        rid = entry['resource_id']
        icon = f'res/uiRes/icon/npack/npack{rid}.img'
        routes = [r for r in entry['installed_files'] if r.startswith('object/npack/') and r.endswith('.img')]
        if item not in pending or entry['category']!='npack' or len(routes)!=2:
            raise ValueError(f'{item}: missing prior rejected native registration')
        if active.get(icon.casefold())!=icons[icon]['sha256']:
            raise ValueError(f'{item}: original store icon differs from verified readback')
        if not any(p.casefold() in active for p in routes):
            selected.append({'itemId':item,'resourceId':rid,'iconPath':icon,'iconSha256':icons[icon]['sha256'],
                             'nativePaths':routes})
    return {'baseline':IO['record'](readback.resolve()),'priorReview':IO['record'](PREVIOUS),'items':selected}


def transform(art, degrees, mirror):
    result = ImageOps.mirror(art) if mirror else art
    return BACK['transform'](result,degrees,False) if degrees else result


def profile(art, item, direction):
    w,h = art.size
    if item in FOLDED and direction in (0,2):
        ratios = {47:.64,57:.62,2168:.59,2171:.63}
        cropped = BACK['BACK']['trim'](art.crop((0,0,round(w*ratios[item]),h)))
        return (ImageOps.mirror(cropped) if direction==2 else cropped),'one visible panel'
    if item==57 and direction==3:
        return BACK['BACK']['trim'](art.crop((0,0,w,round(h*.53)))),'top rim of the shell'
    if item==1100 and direction in (1,3):
        fin = BACK['BACK']['trim'](art.crop((round(w*.35),0,round(w*.80),h)))
        return fin,'narrow fin edge'
    if item==2171 and direction==3:
        return BACK['BACK']['trim'](art.crop((round(w*.10),round(h*.13),round(w*.92),round(h*.88)))),'cape section visible below shoulders'
    if item==1993 and direction in (0,2):
        return BACK['BACK']['trim'](art.crop((round(w*.25),0,w,h))),'tail arrow and root ribbon in profile'
    if item in (1920,1921) and direction==1:
        return BACK['BACK']['trim'](art.crop((0,round(h*.04),w,round(h*.88)))),'instrument body and effective strap in rear view'
    if item==2283 and direction==1:
        return BACK['BACK']['trim'](art.crop((0,round(h*.27),w,h))),'cage and clip below the hood'
    return art,'complete original profile'


def pose_window(art, size, rect, ratio_limit, shift=(0,0), amount=1, axis=(1,1)):
    left,top,right,bottom = rect
    width,height = right-left,bottom-top
    sx,sy = width/art.width,height/art.height
    ww = max(1,round(art.width*min(sx,sy*ratio_limit)*amount*axis[0]))
    hh = max(1,round(art.height*min(sy,sx*ratio_limit)*amount*axis[1]))
    sprite = art.convert('RGBa').resize((ww,hh),Image.Resampling.LANCZOS).convert('RGBA')
    x = left+(width-ww)//2+shift[0]
    y = top+(height-hh)//2+shift[1]
    out = Image.new('RGBA',size)
    if x<0 or y<0 or x+ww>size[0] or y+hh>size[1]:
        return None
    out.alpha_composite(sprite,(x,y))
    return out


def balloon(art, old, phase):
    alpha = BACK['alpha_mask'](old,32)
    mask = alpha.load()
    parts = FOOT['HEARTS']['clusters'](alpha)
    rich,trail = [],[]
    for detail in parts:
        x,y,right,bottom = detail['box']
        if detail['pixels']>75 and right-x>=9:
            widths = [sum(mask[xi,yi]>0 for xi in range(x,right)) for yi in range(y,bottom)]
            cutoff = max(6,round(max(widths,default=0)*.28))
            body_bottom = max((y+i+1 for i,width in enumerate(widths) if width>=cutoff),default=bottom)
            if body_bottom-y>=8:
                rich.append((x,y,right,body_bottom))
                if bottom>body_bottom+2:
                    tail = [xi for xi in range(x,right) if mask[xi,bottom-1]]
                    if tail:
                        trail.append(((x+right)//2,body_bottom-2,(tail[0]+tail[-1])//2,bottom-1))
    if not rich:
        return None
    crop = max(1,round(.78*art.height))
    painted = BACK['BACK']['trim'](art.crop((0,0,art.width,crop)))
    canvas = Image.new('RGBA',old.size)
    for rect in rich:
        bulb = pose_window(painted,old.size,rect,1.58)
        if bulb:
            canvas.alpha_composite(bulb)
    wire = Image.new('RGBA',(old.width*4,old.height*4))
    filament = ImageDraw.Draw(wire)
    for x,y,end_x,end_y in trail:
        lifespan = max(1,end_y-y)
        sweep = (0,2,3,0,-2,-3)[phase]
        line = []
        for j in range(lifespan+1):
            portion = j/lifespan
            dx = sweep*4*portion*(1-portion)
            line.append((round(4*(x+(end_x-x)*portion+dx)),4*(y+j)))
        filament.line(line,fill='#963930',width=5)
        filament.line([(x-1,y) for x,y in line],fill='#f3ad77',width=2)
    canvas.alpha_composite(wire.resize(old.size,Image.Resampling.LANCZOS))
    return canvas


def alpha_limits(frames, images, stride, groups, actors, z):
    out = defaultdict(list)
    for row in frames:
        i = row['index']
        root,flip,_ = groups[i]
        d,beat = divmod(i,stride)
        layers = z[SHARED['DIRECTIONS'][d]]
        if layers['attachment']<=layers['face']:
            continue
        source = images[i]
        x,y = row['frameOffset']
        for name,actor in actors.items():
            offset,face = actor['face'][d*6+beat]
            mask = Image.new('L',(100,100))
            mask.paste(face.getchannel('A'),tuple(offset))
            panel = mask.crop((x,y,x+source.width,y+source.height))
            for threshold in THRESHOLDS:
                test = panel.point(lambda a:255 if a>=threshold else 0)
                before = ImageChops.darker(test,BACK['alpha_mask'](source,threshold)).histogram()[255]
                out[root].append((name,threshold,ImageOps.mirror(test) if flip else test,before))
    return out


def evaluate(candidate, target, limits, mode):
    preview = candidate
    if mode==3:
        preview = candidate.copy()
        preview.putalpha(candidate.getchannel('A').point(LUT))
    masks = {k:BACK['alpha_mask'](preview,k) for k in THRESHOLDS}
    excess = max((ImageChops.darker(masks[key],face).histogram()[255]-allowed
                 for _,key,face,allowed in limits),default=0)
    if excess>0:
        return None
    score = BACK['silhouette_score'](target,preview)
    return score


def clear_face_edge(candidate, limits, mode):
    if not limits:
        return candidate
    image = candidate.copy()
    channel = image.getchannel('A')
    visible = sum(channel.histogram()[32:])
    opened = set()
    for _,threshold,face,allowed in limits:
        coded = channel.point(LUT) if mode==3 else channel
        data = coded.load()
        boundary = face.load()
        restricted = [(data[x,y],x,y) for y in range(image.height) for x in range(image.width)
                      if boundary[x,y] and data[x,y]>=threshold]
        excess = len(restricted)-allowed
        if excess>0:
            for _,x,y in sorted(restricted)[:excess]:
                channel.putpixel((x,y),min(channel.getpixel((x,y)),threshold-8))
                opened.add((x,y))
    if len(opened)>round(visible*.075):
        return None
    image.putalpha(channel)
    return image


def shell_rims(art, source):
    pieces = FOOT['HEARTS']['clusters'](BACK['alpha_mask'](source,32))
    if len(pieces)<2:
        return None
    strongest = sorted(pieces,key=lambda p:p['pixels'],reverse=True)[:2]
    rim = BACK['BACK']['trim'](art.crop((0,0,round(.65*art.width),round(.64*art.height))))
    image = Image.new('RGBA',source.size)
    for i,shape in enumerate(sorted(strongest,key=lambda p:p['box'][0])):
        a = ImageOps.mirror(rim) if i else rim
        limb = pose_window(a,source.size,shape['box'],2.3)
        if limb:
            image.alpha_composite(limb)
    return image


def pendant_parts(art, source):
    pieces = FOOT['HEARTS']['clusters'](BACK['alpha_mask'](source,32))
    largest = max((part['pixels'] for part in pieces),default=0)
    if not largest or len(pieces)<2:
        return None
    w,h = art.size
    cage = BACK['BACK']['trim'](art.crop((0,round(h*.15),w,round(h*.91))))
    tassel = BACK['BACK']['trim'](art.crop((round(w*.30),round(h*.76),round(w*.70),h)))
    out = Image.new('RGBA',source.size)
    for part in pieces:
        rect = part['box']
        patch = pose_window(cage if part['pixels']>=largest*.33 else tassel,source.size,rect,2.10)
        if patch:
            out.alpha_composite(patch)
    return out


def solve(art, source, row, item, direction, beat, opts, limits, cache):
    masks = [BACK['alpha_mask'](source,k) for k in THRESHOLDS]
    region = masks[0].getbbox()
    if not region:
        return Image.new('RGBA',source.size),{'declaredTransparent':True}
    posed,reason = profile(art,item,direction)
    controlled,method = None,''
    if item in BALLOONS:
        controlled,method = balloon(art,source,beat),'independent balloon body and tether'
    elif item==57 and direction==3:
        controlled,method = shell_rims(art,source),'separate visible shell rims'
    elif item==2283:
        controlled,method = pendant_parts(art,source),'separated lantern casing and tassel'
    best = None
    if controlled:
        success = evaluate(controlled,masks,limits,row['pixelMode'])
        if success is not None:
            best = (success,success,controlled,{'projection':method,'angle':0,'flip':False})
    backups = []
    for degrees,mirror in opts:
        key = (direction,degrees,mirror)
        if key not in cache:
            cache[key] = transform(posed,degrees,mirror)
        sprite = cache[key]
        # Narrow side views need stronger foreshortening; only native framing data sets the pose window.
        ratio = 3.3 if item in (1671,1993) else 2.40 if item in FOLDED or item in TAILS or item==1100 else 1.90
        for shift,amount in (((0,0),1),((0,1),1),((-1,0),1),((1,0),1),((0,2),.96),
                              ((-2,1),.94),((2,1),.94),((0,0),.90),((0,3),.92),
                              ((-3,2),.89),((3,2),.89),((0,1),.82),((0,0),.84)):
            candidate = pose_window(sprite,source.size,region,ratio,shift,amount)
            if candidate is None:
                continue
            score = evaluate(candidate,masks,limits,row['pixelMode'])
            placement = {'projection':reason,'angle':degrees,'flip':mirror,'shift':list(shift),'scale':amount}
            if score is None:
                if limits and (best is None or best[1]<.42):
                    backups.append((evaluate(candidate,masks,(),row['pixelMode']),candidate,placement))
                continue
            fit = score-.0004*abs(degrees)-.002*(abs(shift[0])+abs(shift[1]))
            if best is None or fit>best[0]:
                best = (fit,score,candidate,placement)
    if item in (1920,1921,1993,2171,2283,2526,3662,4111) and (best is None or best[1]<.42):
        for degrees,mirror in opts:
            sprite = cache[direction,degrees,mirror]
            for axis in ((.88,1),(1,.88),(.79,1),(1,.78),(.93,.93),(.91,.81),(.78,.97)):
                for shift in ((0,0),(0,2),(-2,1),(2,1),(0,-1),(1,-2),(0,1)):
                    candidate = pose_window(sprite,source.size,region,2.5,shift,1,axis)
                    if candidate is None:
                        continue
                    score = evaluate(candidate,masks,limits,row['pixelMode'])
                    placement = {'projection':reason,'angle':degrees,'flip':mirror,'shift':list(shift),'scaleXY':list(axis)}
                    if score is None:
                        if limits:
                            backups.append((evaluate(candidate,masks,(),row['pixelMode']),candidate,placement))
                        continue
                    fit = score-.002*(abs(shift[0])+abs(shift[1]))
                    if best is None or fit>best[0]:
                        best = (fit,score,candidate,placement)
    if best is None or best[1]<.40:
        for score,candidate,placement in sorted(backups,key=lambda x:x[0],reverse=True)[:10]:
            if score<.40:
                break
            clear = clear_face_edge(candidate,limits,row['pixelMode'])
            if clear:
                enough = evaluate(clear,masks,limits,row['pixelMode'])
                if enough is not None and enough>=.40:
                    best = (enough,enough,clear,{**placement,'faceEdgeTrim':True})
                    break
    if best is None or best[1]<.40:
        raise ValueError(f'Frame {row["index"]}: own silhouette cannot register at accepted overlap ({best[1]:.3f})'
                         if best is not None else f'Frame {row["index"]}: no placement keeps the actor face clear')
    return best[2],best[3]


def read_bank(raw, art, item, depths, actors):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    rows = [f for f in meta['frames'] if not f['empty']]
    allowed = {47:[42,36],57:[34,29]}.get(item,[100,100])
    if (meta['declaredCanvas']!=allowed or meta['directions']!=4 or meta['frameCount'] not in (4,24)
        or meta['trailingByteLength'] or any(r['pixelMode'] not in (3,8) for r in rows)):
        raise ValueError('Native attachment has an independent envelope')
    stride = meta['frameCount']//4
    old = {f['index']:CODEC['decode_native_frame'](raw,f) for f in rows}
    links,unique = {},{}
    for f in rows:
        i = f['index']
        asset = old[i]
        prior = unique.setdefault((asset.size,asset.tobytes()),i)
        east = i-2*stride
        if i!=prior:
            head,flip = links[prior][:2]
        elif 2*stride<=i<3*stride and east in old and asset.size==old[east].size and asset.tobytes()==ImageOps.mirror(old[east]).tobytes():
            head,flip = links[east][0],True
        else:
            head,flip = i,False
        links[i] = head,flip,prior
    limits = alpha_limits(rows,old,stride,links,actors,depths)
    initial,placements,direction_anchor,cache = {},{},{},{}
    for row in rows:
        i = row['index']
        if links[i][0]!=i:
            continue
        direction,beat = divmod(i,stride)
        if direction in direction_anchor:
            angle,flip = direction_anchor[direction]
            options = [(angle+n,flip) for n in (0,-8,8,-18,18,-27,27)]
        else:
            angles = (0,-8,8,-18,18,-33,33,-51,51) if item in UPRIGHT else (0,-15,15,-18,18,-30,30,-45,45,-65,65,-90,90)
            options = [(angle,flip) for angle in angles for flip in (False,True)]
        picture,choice = solve(art,old[i],row,item,direction,beat,options,limits.get(i,()),cache)
        initial[i] = BACK['BACK']['light'](picture,beat,direction)
        placements[i] = choice
        if direction not in direction_anchor and 'angle' in choice:
            direction_anchor[direction] = (choice['angle'],choice['flip'])
    payload = {i:ImageOps.mirror(initial[head]) if mirror else initial[head] for i,(head,mirror,_) in links.items()}
    encoded,_,decoded = CODEC['replace_frames'](raw,payload)
    after,_ = CODEC['inspect_native'](encoded,metadata_only=True)
    if IO['framing'](raw,rows)!=IO['framing'](encoded,[f for f in after['frames'] if not f['empty']]):
        raise ValueError('A non-pixel byte changed')
    final,metrics,painted_aliases = {},[],{}
    for row,image in decoded:
        i = row['index']
        head,mirror,repeat = links[i]
        if painted_aliases.setdefault((image.size,image.tobytes()),i)!=repeat:
            raise ValueError(f'Frame {i}: original exact alias changed')
        if mirror and image.tobytes()!=ImageOps.mirror(final[head]).tobytes():
            raise ValueError(f'Frame {i}: original side mirror changed')
        source_masks = [BACK['alpha_mask'](old[i],level) for level in THRESHOLDS]
        overlap = BACK['silhouette_score'](source_masks,image)
        if source_masks[0].getbbox() and overlap<.40:
            raise ValueError(f'Frame {i}: decoded native silhouette overlap {overlap:.3f}')
        if i==head and evaluate(image,source_masks,limits.get(i,()),8) is None:
            raise ValueError(f'Frame {i}: decoded face overlap grew')
        final[i] = image
        metrics.append({'index':i,'offset':row['frameOffset'],'overlap':round(overlap,4),
                        'registration':placements[head],'repeatOf':repeat,'mirrorOf':head if mirror else None,
                        'faceTests':[{'actor':name,'alpha':a,'sourceMax':expected,
                                      'outputOverlap':ImageChops.darker(BACK['alpha_mask'](final[head],a),pixels).histogram()[255]}
                                     for name,a,pixels,expected in limits.get(head,())]})
    return encoded,meta,final,metrics


def contact(page, actors, layers):
    out = Image.new('RGBA',(856,len(page)*116),'#25392e')
    labels = ImageDraw.Draw(out)
    for j,(item,meta,frames) in enumerate(page):
        stride = meta['frameCount']//4
        labels.text((7,j*116+4),str(item),fill='#fff2d0')
        for n,actor in enumerate(actors.values()):
            for d,direction in enumerate(SHARED['DIRECTIONS']):
                cell = Image.new('RGBA',(100,100),'#456049')
                z = layers[direction]
                i = d*stride
                equipment = {part:actor[part][d*6] for part in ('leg','cloth','face','hair','cap') if part in actor}
                if i in frames:
                    equipment['attachment'] = (meta['frames'][i]['frameOffset'],frames[i])
                for part in sorted(equipment,key=z.get):
                    offset,image = equipment[part]
                    cell.alpha_composite(image,tuple(offset))
                out.alpha_composite(cell,(106*(n*4+d)+5,116*j+12))
    return out


def build(readback, check):
    registry = IO['read'](BACK['CATALOG'])
    catalog = {r['item_id']:r for r in registry['items']}
    icons = {r['nativePath']:r for r in IO['read'](ICON_MANIFEST)['items']}
    key = HERE/'selection.json'
    data = choose(readback,catalog,icons) if readback else IO['read'](key)
    selected = IO['json_write'](key,data,check)
    originals,items,contracts,proof,gallery,pending = {},[],[],[],[],[]
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        layer_path = BACK['BACK']['LAYER_PATH']
        depth_data = archive.read(prefix+layer_path)
        cfg = ConfigParser(interpolation=None)
        cfg.read_string(depth_data.decode('gb18030'))
        depth = {action:{d:{part:cfg.getint(action,f'{part if part!="attachment" else "npack"}_z_{d}')
                     for part in ('leg','cloth','face','hair','cap','attachment')} for d in SHARED['DIRECTIONS']}
                 for action in ('stand','walk')}
        index = archive.read(prefix+'data/object.idx')
        length = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {r['path'].replace('\\','/').casefold() for r in READER.parse_index(index,length)['entries']}
        if IO['digest'](archive.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('Exact catalog metadata differs from archive')
        for entry in data['items']:
            item,rid = entry['itemId'],entry['resourceId']
            if item not in offers or any(p.casefold() in packed for p in entry['nativePaths']):
                raise ValueError(f'{item}: fixed shop or loose rendering route changed')
            art,source_art = BACK['own_art'](entry,icons)
            ready,cache = [],{}
            try:
                for native in entry['nativePaths']:
                    action = Path(native).stem.rsplit('_',1)[1]
                    raw = archive.read(prefix+native)
                    pin = (IO['digest'](raw),repr(depth[action]))
                    if pin not in cache:
                        cache[pin] = read_bank(raw,art,item,depth[action],actors)
                    ready.append((native,action,raw,*cache[pin]))
            except ValueError as failure:
                pending.append({'itemId':item,'reason':str(failure)})
                continue
            batches = []
            for native,action,raw,payload,meta,frames,layout in ready:
                folder = HERE/str(item)/action
                source = {'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
                png = [{'index':i,**IO['png_write'](folder/f'{i:02}.png',image,check)} for i,image in frames.items()]
                items.append({**source,**IO['write'](folder/Path(native).name,payload,check),'frames':png})
                contracts.append({**source,'metadata':meta})
                originals[native] = raw
                batches.append({'path':native,'frames':layout})
            proof.append({'itemId':item,'originalArt':source_art,'paths':batches})
            _,_,_,_,met,frm,_ = ready[0]
            gallery.append((item,met,frm))
    previews = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',contact(gallery[i:i+6],actors,depth['stand']),check)
                for i in range(0,len(gallery),6)]
    render = IO['json_write'](HERE/'render-evidence.json',{'selection':selected,'painted':proof,'pending':pending,
                'shopSha256':IO['digest'](shop),'mounting':{'path':layer_path,'sha256':IO['digest'](depth_data),'depths':depth},
                'previews':previews},check)
    contract = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                                                              'items':contracts},check)
    manifest = HERE/'manifest.json'
    entry = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                                         'renderEvidence':render,'items':items},check)
    print(f'{len(proof)} original backs, {len(items)} routes, {sum(len(i["frames"]) for i in items)} occupied positions')
    for row in pending:
        print(row['itemId'],row['reason'])
    return manifest,entry,originals,items


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--verify-baseline',type=Path)
    args = cli.parse_args()
    report = build(args.from_readback,args.check)
    if args.fixture:
        WORLD['exercise'](*report,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,report[2])
