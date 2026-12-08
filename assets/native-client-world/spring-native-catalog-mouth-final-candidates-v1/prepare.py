"""Rebuild the last native mouth attachments, including both exact legacy BGRA envelopes."""

import argparse
from collections import defaultdict
from pathlib import Path
import runpy
from types import SimpleNamespace
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
THIRD = runpy.run_path(str(HERE.parent/'spring-native-catalog-mouth-third-v1/prepare.py'))
FIRST, SECOND, WORLD, FOOT, SHOP, SHARED, IO, CODEC, READER = (
    THIRD[k] for k in ('FIRST','SECOND','WORLD','FOOT','SHOP','SHARED','IO','CODEC','READER'))
ART = FIRST['MASK']
LEGACY = runpy.run_path(str(ROOT/'scripts/native-legacy-mouth-envelope.py'))
FORMAT = SimpleNamespace(**CODEC)
ITEMS = (456,2745,1052,1093,1913,2264,4461,4688,4561,4689)
LAYERED_ART = {1093,1913,4461,4688}
SOURCE_VARIANTS = (456,2745,4689)
MOUTH_MODES = (3,8)


def fit_to_stock(art, raw, frame, direction, beat, item):
    index = direction*6+beat
    if item in SOURCE_VARIANTS:
        asset,_ = SECOND['profile'](art,item,direction,raw.size)
    elif item in (1052,1093,2264):
        degrees = {1052:31,1093:8,2264:13}[item]
        asset = ART['trim'](art.convert('RGBa').rotate(degrees,Image.Resampling.BICUBIC,expand=True).convert('RGBA'))
        if direction==2:
            asset = ImageOps.mirror(asset)
    elif direction==2:
        asset = ImageOps.mirror(art)
    else:
        asset = art
    if item in LAYERED_ART:
        picture,fit = THIRD['fit_components'](asset,raw,frame['pixelMode'],index,item)
    else:
        picture,fit = THIRD['fit_tuned'](asset,raw,frame['pixelMode'],index)
    picture = THIRD['extend_effect'](picture,raw)
    return picture,fit


def registered(raw, art, actors, item):
    meta, _ = CODEC['inspect_native'](raw,metadata_only=True)
    rows = [f for f in meta['frames'] if not f['empty']]
    if (meta['declaredCanvas']!=[100,100] or meta['directions']!=4 or meta['frameCount'] not in (4,24)
        or meta['trailingByteLength'] or any(f['pixelMode'] not in MOUTH_MODES for f in rows)):
        raise ValueError('Native declared geometry differs')
    stride = meta['frameCount']//4
    old = {f['index']:CODEC['decode_native_frame'](raw,f) for f in rows}
    unique,link,groups,fits,poses = {},{},defaultdict(list),{},{}
    for frame in rows:
        i = frame['index']
        original = old[i]
        shape = (original.size,original.tobytes())
        a = unique.setdefault(shape,i)
        east = i-2*stride
        if a!=i:
            head,reflected = link[a][:2]
        elif 2*stride<=i<3*stride and east in old and original.size==old[east].size and original.tobytes()==ImageOps.mirror(old[east]).tobytes():
            head,reflected = link[east][0],True
        else:
            head,reflected = i,False
            direction,beat = divmod(i,stride)
            poses[i],fits[i] = fit_to_stock(art,original,frame,direction,beat,item)
        link[i] = (head,reflected,a)
        groups[head].append(frame)
    for head,members in groups.items():
        for frame in members:
            i = frame['index']
            direction,beat = divmod(i,stride)
            eyes = SECOND['eye_bounds'](frame,old[i],actors,direction,beat)
            mirror = link[i][1]
            canvas = ImageOps.mirror(poses[head]) if mirror else poses[head]
            if SECOND['clear_lens'](canvas,old[i],eyes,frame['pixelMode']):
                poses[head] = ImageOps.mirror(canvas) if mirror else canvas
                fits[head]['eyeClearance'] = True
    mapped = {i:ImageOps.mirror(poses[head]) if mirror else poses[head] for i,(head,mirror,_) in link.items()}
    binary,_,decoded = CODEC['replace_frames'](raw,mapped)
    target,_ = CODEC['inspect_native'](binary,metadata_only=True)
    if IO['framing'](raw,rows)!=IO['framing'](binary,[r for r in target['frames'] if not r['empty']]):
        raise ValueError('A declared nonpixel frame field changed')
    frames,readback,seen = {},[],{}
    for row,image in decoded:
        i = row['index']
        head,mirror,repeat_of = link[i]
        direction,beat = divmod(i,stride)
        eyes = SECOND['eye_bounds'](row,old[i],actors,direction,beat)
        before,after = (SECOND['count_opaque'](candidate,eyes) for candidate in (old[i],image))
        if any(after[name][level]>n for name,levels in before.items() for level,n in levels.items()):
            raise ValueError(f'Additional eye coverage at {i}')
        source_visual,rendered = (IO['alpha'](candidate,8) for candidate in (old[i],image))
        if source_visual['visiblePixels']:
            ratio = rendered['visiblePixels']/source_visual['visiblePixels']
            if (not .52<=ratio<=1.54 or rendered['bounds'] is None or
                max(abs(a-b) for a,b in zip(source_visual['bounds'],rendered['bounds'],strict=True))>2):
                raise ValueError(f'Visible geometry differs at {i}: {ratio:.4f}; {source_visual["bounds"]} → {rendered["bounds"]}')
        elif rendered['visiblePixels']:
            raise ValueError(f'Originally transparent frame became visible at {i}')
        if seen.setdefault((image.size,image.tobytes()),i)!=repeat_of:
            raise ValueError(f'Original repeat group changed at {i}')
        if mirror and image.tobytes()!=ImageOps.mirror(frames[head]).tobytes():
            raise ValueError('Exact native reflection changed')
        frames[i] = image
        readback.append({'index':i,'fit':fits[head],'repeatOf':repeat_of,'mirrorOf':head if mirror else None,
                         'nativeOffset':row['frameOffset'],'eyeBefore':before,'eyeAfter':after,
                         'alpha8Before':source_visual,'alpha8After':rendered})
    return binary,meta,frames,readback


def portrait(actors, gear, direction, beat, width, height):
    parts = actors['Zhao Yun']
    sprite = Image.new('RGBA',(100,100))
    preview_index = direction*6+beat
    for name in ('leg','cloth','face','hair','cap'):
        if name in parts:
            offset,image = parts[name][preview_index]
            sprite.alpha_composite(image,tuple(offset))
    # Use the approved role art as the old supplemental full-body silhouette's original replacement.
    eyes = SECOND['EYE_REGIONS']['Zhao Yun'][direction][0]
    default,_ = parts['face'][direction*6]
    xy,_ = parts['face'][preview_index]
    sx,sy = xy[0]-default[0],xy[1]-default[1]
    project,_ = SECOND['profile'](gear,4689,direction,(12,10))
    lens = project.convert('RGBa').resize((13,10),Image.Resampling.LANCZOS).convert('RGBA')
    lens.putalpha(lens.getchannel('A').point(lambda a: round(a*.60)))
    sprite.alpha_composite(lens,(eyes[0]+sx-2,eyes[1]+sy-1))
    base = sprite.crop(sprite.getchannel('A').getbbox())
    return base.convert('RGBa').resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')


def last_mouth229(raw, declared, art, actors):
    path = LEGACY['MOUTH229_WALK']
    base,extra = LEGACY['inspect_physical'](path,raw,FORMAT)
    metadata,_ = CODEC['inspect_native'](declared,metadata_only=True)
    patched = bytearray(raw)
    patched[:len(declared)] = declared
    body = []
    for j,(frame,link) in enumerate(zip(extra,LEGACY['BOUNDED_DONOR_229'],strict=True)):
        n = frame['index']
        if link is not None:
            pixels = LEGACY['pixels'](declared,metadata['frames'][link])
            origin = {'declaredPhase':link}
        else:
            facing,beat = (0,j+4) if j<2 else (2,j-8)
            image = portrait(actors,art,facing,beat,frame['width'],frame['height'])
            pixels = CODEC['encode_pixels'](image,8)
            origin = {'originalModel':'Zhao Yun','facing':facing,'walkPhase':beat}
        start = frame['pixelDataOffset']
        if len(pixels)!=frame['pixelByteLength'] or pixels==LEGACY['pixels'](raw,frame):
            raise ValueError(f'Mouth229 appended artwork did not replace native plane {n}')
        patched[start:start+len(pixels)] = pixels
        if j==0:
            finish = LEGACY['PINS'][path]['fragmentEnd']
            tail = pixels[1856:]
            if (frame['width'],frame['height'],len(tail))!=(38,56,6656):
                raise ValueError('Mouth229 bounded fragment geometry changed')
            patched[base['parsedByteLength']:finish] = tail
        body.append((frame,origin))
    return bytes(patched),body


def prepare_item(archive, entry, art, actors):
    prefix = SHARED['PREFIX']
    raws = {n:archive.read(prefix+n) for n in entry['nativePaths']}
    item = entry['itemId']
    prepared = {}
    for path,raw in raws.items():
        if path in LEGACY['PINS']:
            fixed,_ = LEGACY['inspect_physical'](path,raw,FORMAT)
            pin = LEGACY['PINS'][path]
            if fixed['sha256']!=pin['sha256'] or fixed['trailingBytesSha256']!=pin['trailingBytesSha256']:
                raise ValueError(f'Fixed legacy source bytes differ: {path}')
            declared = raw[:fixed['parsedByteLength']]
        else:
            declared = raw
        encoded,meta,frames,evidence = registered(declared,art,actors,item)
        prepared[path] = (encoded,meta if declared==raw else fixed,frames,evidence,[])
    if item==4561:
        name,donor = (LEGACY[k] for k in ('MOUTH226_STAND','MOUTH226_WALK'))
        old_stand,old_walk = (raws[p] for p in (name,donor))
        standing,meta,frames,evidence,_ = prepared[name]
        end = meta['parsedByteLength']
        if (IO['digest'](old_walk)!='73a0ed4c23d82c0f21d3599571c6ea7fe053531ece341e34c8d4482ab9a438f3'
            or old_stand[end:]!=old_walk[end:]):
            raise ValueError('Fixed mouth226 donor fragment and appended BGRA differ')
        exact = standing+prepared[donor][0][end:]
        LEGACY['validate_linked_replacements']({name:exact,donor:prepared[donor][0]})
        _,physical = LEGACY['inspect_physical'](name,exact,FORMAT)
        for a,b in zip(physical,prepared[donor][1]['frames'][5:],strict=True):
            if LEGACY['pixels'](exact,a)!=LEGACY['pixels'](prepared[donor][0],b):
                raise ValueError('Mouth226 supplemental frame differs from the rebuilt sibling')
        prepared[name] = (exact,meta,frames,evidence,[(frame,{'linkedWalkFrame':n}) for n,frame in enumerate(physical,5)])
    if item==4689:
        name = LEGACY['MOUTH229_WALK']
        declared,meta,frames,evidence,_ = prepared[name]
        exact,body = last_mouth229(raws[name],declared,art,actors)
        prepared[name] = (exact,meta,frames,evidence,body)
    return raws,prepared


def build(check):
    registry = IO['read'](SHARED['CATALOG'])
    records = {row['item_id']:row for row in registry['items']}
    icons = FIRST['inventory_sources']()
    items, sources, original, entries, gallery, outstanding = [], [], {}, [], [], []
    with ZipFile(SHARED['ARCHIVE']) as arc:
        prefix = SHARED['PREFIX']
        index = arc.read(prefix+'data/object.idx')
        length = arc.getinfo(prefix+'data/object.pkg').file_size
        packed = {r['path'].replace('\\','/').casefold() for r in READER.parse_index(index,length)['entries']}
        depth,layers,actors = FIRST['layer_setup'](arc)
        shop = arc.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        if IO['digest'](arc.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('Fixed catalog differs')
        for item in ITEMS:
            row = records[item]
            rid = row['resource_id']
            paths = [p for p in row['installed_files'] if p.startswith('object/mouth/') and p.endswith('.img')]
            if len(paths)!=2 or row['category']!='mouth' or item not in offers or any(p.casefold() in packed for p in paths):
                raise ValueError(f'Exact mouth route differs at {item}')
            art,source_art = FIRST['own_art'](icons[f'res/uires/icon/mouth/mouth{rid}.img'])
            try:
                originals, validated = prepare_item(arc,{'itemId':item,'nativePaths':paths},art,actors)
            except ValueError as failure:
                outstanding.append({'itemId':item,'paths':paths,'review':str(failure)})
                continue
            actions = []
            for path,result in validated.items():
                binary,meta,frames,proof,physical = result
                common = {'nativePath':path,'sourceSha256':IO['digest'](originals[path]),'sourcePacked':False,'sourceLoose':True}
                source = {**common,'metadata':meta}
                if path in LEGACY['PINS']:
                    LEGACY['inspect_replacement'](path,common,source,binary,FORMAT)
                folder = HERE/str(item)/Path(path).stem.rsplit('_',1)[1]
                native = IO['write'](folder/Path(path).name,binary,check)
                pngs = [{'index':i,**IO['png_write'](folder/f'{i:02}.png',image,check)} for i,image in frames.items()]
                tail = []
                for frame,lineage in physical:
                    i = frame['index']
                    image = CODEC['decode_native_frame'](binary,frame)
                    tail.append({'physicalFrame':frame,'origin':lineage,
                                 'visible':IO['png_write'](folder/'physical'/f'{i:02}.png',image,check)})
                items.append({**common,**native,'frames':pngs})
                sources.append(source)
                original[path] = originals[path]
                actions.append({'nativePath':path,'declaredFrames':proof,'physicalSupplement':tail})
            _,meta,images,_,_ = next(iter(validated.values()))
            gallery.append((item,meta,images))
            entries.append({'itemId':item,'artwork':source_art,'actions':actions})
    contacts = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',
                FIRST['make_contact'](gallery[i:i+6],layers['stand'],actors),check) for i in range(0,len(gallery),6)]
    evidence = IO['json_write'](HERE/'render-evidence.json',{'items':entries,'pending':outstanding,'layerDepth':depth,
                'previewRoleLayers':IO['read'](WORLD['HALO']['SOURCE'])['previewRoleLayers'],'shopSha256':IO['digest'](shop),
                'contact':contacts},check)
    source_contract = IO['json_write'](HERE/'source-contract.json',{'schemaVersion':1,
                'sourceArchiveSha256':registry['sourceArchiveSha256'],'items':sources},check)
    manifest = HERE/'manifest.json'
    rec = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'items':items,'renderEvidence':evidence,
                                    'sourceContract':source_contract},check)
    print(f'{len(entries)} items, {len(items)} native routes, {sum(len(r["frames"]) for r in items)} declared visible positions')
    for issue in outstanding:
        print(issue['itemId'],issue['review'])
    return manifest,rec,original,items


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    args = parser.parse_args()
    edition = build(args.check)
    if args.fixture:
        WORLD['exercise'](*edition,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,edition[2])
