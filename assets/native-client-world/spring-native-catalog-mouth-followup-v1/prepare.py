"""Build registered original eyewear and props for the native character face layer."""

import argparse
from collections import defaultdict
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = runpy.run_path(str(HERE.parent/'spring-native-catalog-mouth-motion-v1/prepare.py'))
FOOT, WORLD, SHARED, IO, CODEC, READER, SHOP = (PREVIOUS[k] for k in
                                              ('FOOT','WORLD','SHARED','IO','CODEC','READER','SHOP'))
ART = PREVIOUS['MASK']
ALPHA = PREVIOUS['ALPHA']
EYEWEAR = (196,246,255,293,301,302,303,456,1229,1309,1310,1536,1771,1840,1915,1916,2019,2143,
           2356,2494,2495,2496,2745,2746,3018,3019,3626,3873,3953,3956,4160,4689)
PROPS = (200,249,252,406,1052,1092,1093,1318,1437,1913,1914,2264,3954)
ITEMS = EYEWEAR + PROPS
OPTICAL = set(EYEWEAR) | {249,1092,1914}
NARROW_BORDER = {456,2745,2264}
PROTECT_SMALL_EDGE = {200,1052}
SINGLE = {196,456,1229,1310}
ADORN_PROFILE = {249,252,406,1092,1318,1437,1914,3954}
EYE_REGIONS = {
    'Guan Yu': (((55,38,64,45),), (), ((35,38,44,45),), ((40,38,47,45),(53,38,61,45))),
    'Zhao Yun': (((55,42,63,51),), (), ((36,42,44,51),), ((40,42,47,49),(54,42,61,49))),
}


def selection(readback, catalog, icons):
    active = {r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](readback)['resources']}
    previous = IO['read'](HERE.parent/'spring-native-catalog-mouth-motion-v1/manifest.json')
    active.update({r['nativePath'].casefold():r['sha256'] for r in previous['items']})
    entries = []
    for item in ITEMS:
        known = catalog[item]
        resource = known['resource_id']
        icon = f'res/uires/icon/mouth/mouth{resource}.img'
        paths = [p for p in known['installed_files'] if p.startswith('object/mouth/') and p.endswith('.img')]
        if len(paths)!=2 or known['category']!='mouth' or active.get(icon)!=icons[icon]['sha256']:
            raise ValueError(f'No original world and inventory registration for {item}')
        if not any(p.casefold() in active for p in paths):
            entries.append({'id':item,'resource':resource,'icon':icon,'inventorySha256':active[icon],'paths':paths})
    return {'readback':IO['record'](readback.resolve()),'items':entries}


def profile(art, item, direction, slot):
    w,h = art.size
    if slot[1]<=3:
        return art, 'native edge or fastening'
    if item==200:
        if direction==0:
            return ImageOps.mirror(art),'microphone aimed forward from the near ear'
        if direction==1:
            return ART['trim'](art.crop((round(w*.68),0,w,round(h*.70)))),'rear ear clip'
        return art,'microphone above cheek'
    if item==1052:
        swung = art.convert('RGBa').rotate(31,Image.Resampling.BICUBIC,expand=True).convert('RGBA')
        side = ART['trim'](swung)
        return (ImageOps.mirror(side) if direction==2 else side),'rose held across the mouth'
    if item==1093 and slot[0]<=18:
        return ART['trim'](art.crop((0,round(h*.36),w,h))),'pipe body cropped below smoke'
    if direction in (0,2) and (item in EYEWEAR and item not in SINGLE or item in ADORN_PROFILE):
        ratio = .65 if item in (246,255,1309,2496,2745,3018,4160) else .54
        left = ART['trim'](art.crop((0,0,round(w*ratio),h)))
        return (ImageOps.mirror(left) if direction==2 else left),'near lens or cheek in profile'
    if direction==2 and item in (196,200,456,1052,1093,1229,1310,1913,2264):
        return ImageOps.mirror(art),'prop facing opposite cheek'
    if item==196 and direction==1:
        return ART['trim'](art.crop((round(w*.48),0,w,h))),'visible temple hoop'
    return art,'corresponding inventory surface'


def eye_bounds(rows, image, actors, direction, beat):
    height,width = image.height,image.width
    left,top = rows['frameOffset']
    result = {}
    for name, parts in actors.items():
        default,_ = parts['face'][direction*6]
        offset,_ = parts['face'][direction*6+beat]
        dx,dy = offset[0]-default[0]-left,offset[1]-default[1]-top
        regions = [(max(0,x1+dx),max(0,y1+dy),min(width,x2+dx),min(height,y2+dy))
                   for x1,y1,x2,y2 in EYE_REGIONS[name][direction]]
        result[name] = [box for box in regions if box[0]<box[2] and box[1]<box[3]]
    return result


def eye_pixels(image, boxes):
    alpha = image.getchannel('A')
    return {(x,y):alpha.getpixel((x,y)) for x1,y1,x2,y2 in boxes for y in range(y1,y2) for x in range(x1,x2)}


def count_opaque(image, measurements):
    return {name:{str(level):sum(a>=level for a in eye_pixels(image,boxes).values()) for level in (32,128)}
            for name,boxes in measurements.items()}


def clear_lens(image, old, eyes, mode):
    target = count_opaque(old,eyes)
    decoded = image.copy()
    if mode==3:
        decoded.putalpha(decoded.getchannel('A').point(ALPHA))
    new = count_opaque(decoded,eyes)
    pix = image.load()
    changed = False
    for role,regions in eyes.items():
        points = eye_pixels(decoded,regions)
        baseline = eye_pixels(old,regions)
        for level in (128,32):
            excess = new[role][str(level)]-target[role][str(level)]
            if excess<=0:
                continue
            positions = [point for point,a in points.items() if a>=level and baseline[point]<level]
            for x,y in sorted(positions,key=lambda p:points[p])[:excess]:
                r,g,b,a = pix[x,y]
                pix[x,y] = r,g,b,min(a,level-8)
                changed = True
        if changed:
            decoded = image.copy()
            if mode==3:
                decoded.putalpha(decoded.getchannel('A').point(ALPHA))
            new = count_opaque(decoded,eyes)
    return changed


def registration(paint, old, mode, index, item):
    frame, method = PREVIOUS['fit'](paint,old,mode,index)
    native = IO['alpha'](old,8)['visiblePixels']
    if item in NARROW_BORDER and IO['alpha'](frame,8)['visiblePixels']>native*1.41:
        alpha = frame.getchannel('A')
        thinner = alpha.filter(ImageFilter.MinFilter(3))
        rough = Image.blend(alpha,thinner,.7)
        possible = sorted((rough.getpixel((x,y)),alpha.getpixel((x,y)),x,y)
                          for y in range(alpha.height) for x in range(alpha.width)
                          if alpha.getpixel((x,y))>=8)
        discard = len(possible)-round(native*1.40)
        if discard>0:
            for _,_,x,y in possible[:discard]:
                alpha.putpixel((x,y),0)
            frame.putalpha(alpha)
            return frame,{**method,'removedFeatherPixels':discard}
    return frame,method


def build_bank(raw, item, art, actors):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    visible = [f for f in meta['frames'] if not f['empty']]
    if (meta['directions']!=4 or meta['frameCount'] not in (4,24) or meta['trailingByteLength']
        or meta['declaredCanvas']!=[100,100] or any(f['pixelMode'] not in (3,8) for f in visible)):
        raise ValueError('Original image framing needs separate work')
    stride = meta['frameCount']//4
    old = {row['index']:CODEC['decode_native_frame'](raw,row) for row in visible}
    aliases, key, heads, pictures, fitting = {}, {}, {}, {}, {}
    memberships = defaultdict(list)
    for row in visible:
        i = row['index']
        source = old[i]
        aliases[i] = first = key.setdefault((source.size,source.tobytes()),i)
        east = i-2*stride
        if first!=i:
            head,mirror = heads[first]
        elif 2*stride<=i<3*stride and east in old and old[east].size==source.size and ImageOps.mirror(old[east]).tobytes()==source.tobytes():
            head,mirror = heads[east][0],True
        else:
            head,mirror = i,False
            direction,beat = divmod(i,stride)
            posed,meaning = profile(art,item,direction,source.size)
            pictures[i], fit = registration(posed,source,row['pixelMode'],direction*6+beat,item)
            fitting[i] = {'shape':meaning,**fit}
        heads[i] = (head,mirror)
        memberships[head].append(row)
    corrections = set()
    for head,members in memberships.items():
        for row in members:
            i = row['index']
            direction,beat = divmod(i,stride)
            eyes = eye_bounds(row,old[i],actors,direction,beat)
            mirror = heads[i][1]
            image = ImageOps.mirror(pictures[head]) if mirror else pictures[head]
            permitted = item in OPTICAL
            if item in PROTECT_SMALL_EDGE:
                before,after = count_opaque(old[i],eyes),count_opaque(image,eyes)
                permitted = all(after[role][level]-before[role][level]<=7 for role in actors for level in ('32','128'))
            if permitted and clear_lens(image,old[i],eyes,row['pixelMode']):
                pictures[head] = ImageOps.mirror(image) if mirror else image
                corrections.add(head)
    mapped = {i:ImageOps.mirror(pictures[head]) if mirror else pictures[head]
              for i,(head,mirror) in heads.items()}
    result,_,decoded = CODEC['replace_frames'](raw,mapped)
    reread,_ = CODEC['inspect_native'](result,metadata_only=True)
    if IO['framing'](raw,visible)!=IO['framing'](result,[r for r in reread['frames'] if not r['empty']]):
        raise ValueError('Original framing or blank slots changed')
    frames, report, seen = {}, [], {}
    for row,image in decoded:
        i = row['index']
        head,mirror = heads[i]
        direction,beat = divmod(i,stride)
        eyes = eye_bounds(row,old[i],actors,direction,beat)
        raw_eyes = count_opaque(old[i],eyes)
        new_eyes = count_opaque(image,eyes)
        if any(value>raw_eyes[actor][level] for actor,counts in new_eyes.items() for level,value in counts.items()):
            raise ValueError(f'eye occlusion increased in slot {i}: {raw_eyes} to {new_eyes}')
        native = IO['alpha'](old[i],8)
        exported = IO['alpha'](image,8)
        if native['visiblePixels']:
            ratio = exported['visiblePixels']/native['visiblePixels']
            if (not .58<=ratio<=1.48 or not exported['bounds'] or
                max(abs(a-b) for a,b in zip(native['bounds'],exported['bounds'],strict=True))>2):
                raise ValueError(f'visible window differs in slot {i}: {ratio:.4f}')
        elif exported['visiblePixels']:
            raise ValueError('Originally invisible edge became visible')
        if seen.setdefault((image.size,image.tobytes()),i)!=aliases[i]:
            raise ValueError(f'original phase alias collapsed in slot {i}')
        if mirror and image.tobytes()!=ImageOps.mirror(frames[head]).tobytes():
            raise ValueError('An exact original profile mirror changed')
        frames[i] = image
        report.append({'index':i,'geometry':fitting[head],'lensAdjusted':head in corrections,
                       'repeatOf':aliases[i],'mirrorOf':head if mirror else None,'offset':row['frameOffset'],
                       'eyeBoxes':eyes,'priorEyeOverlap':raw_eyes,'newEyeOverlap':new_eyes,
                       'priorAlpha8':native,'newAlpha8':exported})
    return result,meta,frames,report


def build(readback, check):
    known = IO['read'](SHARED['CATALOG'])
    catalog = {r['item_id']:r for r in known['items']}
    icons = PREVIOUS['inventory_sources']()
    place = HERE/'selection.json'
    chosen = selection(readback,catalog,icons) if readback else IO['read'](place)
    picked = IO['json_write'](place,chosen,check)
    original, items, contracts, evidence, contact, waiting = {}, [], [], [], [], []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        source_catalog = archive.read(known['sourceMember'])
        if IO['digest'](source_catalog)!=known['sourceMemberSha256']:
            raise ValueError('Exact source catalogue differs')
        stock_shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](stock_shop)
        index = archive.read(prefix+'data/object.idx')
        size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {r['path'].replace('\\','/').casefold() for r in READER.parse_index(index,size)['entries']}
        depth,layers,actors = PREVIOUS['layer_setup'](archive)
        for entry in chosen['items']:
            item = entry['id']
            art,art_record = PREVIOUS['own_art'](icons[entry['icon']])
            if item not in offers or entry['inventorySha256']!=icons[entry['icon']]['sha256']:
                raise ValueError(f'{item}: exact shop art missing')
            rows,cache = [],{}
            try:
                for native in entry['paths']:
                    if native.casefold() in packed or native not in catalog[item]['installed_files']:
                        raise ValueError('Original registration was shadowed or disconnected')
                    raw = archive.read(prefix+native)
                    stock_hash = IO['digest'](raw)
                    if stock_hash not in cache:
                        cache[stock_hash] = build_bank(raw,item,art,actors)
                    rows.append((native,raw,*cache[stock_hash]))
            except ValueError as error:
                waiting.append({'itemId':item,'nativePaths':entry['paths'],'review':str(error)})
                continue
            branches = []
            for native,raw,binary,metadata,frames,report in rows:
                out = HERE/'frames'/str(entry['resource'])/Path(native).stem.rsplit('_',1)[1]
                pin = {'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
                imgs = [{'index':i,**IO['png_write'](out/f'{i:02}.png',image,check)} for i,image in frames.items()]
                items.append({**pin,**IO['write'](out/Path(native).name,binary,check),'frames':imgs})
                contracts.append({**pin,'metadata':metadata})
                original[native] = raw
                branches.append({'path':native,'frames':report})
            evidence.append({'itemId':item,'originalArtwork':art_record,'actions':branches})
            _,_,_,metadata,frames,_ = rows[0]
            contact.append((item,metadata,frames))
    pages = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',
             PREVIOUS['make_contact'](contact[i:i+6],layers['stand'],actors),check) for i in range(0,len(contact),6)]
    details = IO['json_write'](HERE/'render-evidence.json',{'items':evidence,'pending':waiting,'selection':picked,
              'eyeLandmarksAtFirstFrame':EYE_REGIONS,'layerDepth':depth,'shopSha256':IO['digest'](stock_shop),
              'contacts':pages},check)
    contract = IO['json_write'](HERE/'source-contract.json',{'items':contracts,
              'sourceArchiveSha256':known['sourceArchiveSha256']},check)
    manifest = HERE/'manifest.json'
    receipt = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
              'renderEvidence':details,'items':items},check)
    print(f'{len(evidence)} original equipment looks, {len(items)} paths, {sum(len(i["frames"]) for i in items)} occupied positions')
    for declined in waiting:
        print(declined['itemId'],declined['review'])
    return manifest,receipt,original,items


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    args = parser.parse_args()
    report = build(args.from_readback,args.check)
    if args.fixture:
        WORLD['exercise'](*report,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,report[2])
