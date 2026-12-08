"""Register independently drawn wing panels for the native standing and walking attachments."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
CELLS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-held-backpack-cels-v1/prepare.py'))
IO, SHARED, WORLD, HALO, FIT, BACK, FOOT, CODEC, READER, SHOP = (
    CELLS[k] for k in ('IO','SHARED','WORLD','HALO','FIT','BACK','FOOT','CODEC','READER','SHOP')
)
ICONS = HERE.parents[2] / 'assets/native-client-ui/fpack-extra-v1/manifest.json'
ITEMS = (1072,1904,1980,2075,2175,2292,2295,2532,2737,2920,3940,4087)
SINGLE_PANEL_ART = {2292}
MASK = CELLS['MASK']
LEVELS = CELLS['LEVELS']
PARTS = (('leg','leg'),('cloth','cloth'),('face','face'),('hair','hair'),('cap','cap'),('attachment','fpack'))


def select(readback, icons):
    original = IO['read'](BACK['CATALOG'])
    catalog = {r['item_id']: r for r in original['items']}
    have = {r['nativePath'].casefold(): r['installedSha256'] for r in IO['read'](readback)['resources']}
    items = []
    for ident in ITEMS:
        row = catalog[ident]
        rid = row['resource_id']
        path = f'res/uiRes/icon/fpack/fpack{rid}.img'
        slots = [f'object/fpack/fpack{rid}_{action}.img' for action in ('stand','walk')]
        if row['category'] != 'fpack' or not set(slots) <= set(row['installed_files']):
            raise ValueError(f'{ident} lost its original wing route')
        if any(p.casefold() in have for p in slots):
            raise ValueError(f'{ident} overlaps a registered attachment')
        if have.get(path.casefold()) != icons[path]['sha256']:
            raise ValueError(f'{ident} exact original inventory receipt has changed')
        items.append({'itemId':ident,'resourceId':rid,'iconPath':path,
                      'iconSha256':icons[path]['sha256'],'nativePaths':slots})
    return {'baseline':IO['record'](readback.resolve()),'items':items}


def wing_panels(art, ident):
    if ident in SINGLE_PANEL_ART:
        return art, ImageOps.mirror(art)
    # Keep the housing and trim on the visible wing in profile.
    part = CELLS['part']
    return part(art,(0,0,.51,1)), part(art,(.49,0,1,1))


def render_pose(art, panels, original, limits, row):
    direction = row['index']//6
    reference = [MASK(original,k) for k in LEVELS]
    rect = reference[0].getbbox()
    if rect is None:
        return Image.new('RGBA',original.size), {'profile':'native transparent slot'}

    best = None
    mode = row['pixelMode']

    def try_pose(image, parameters):
        nonlocal best
        if image is None:
            return
        safe = FIT['clear_face_edge'](image,limits,mode)
        if safe is None:
            return
        score = FIT['evaluate'](safe,reference,limits,mode)
        if score is not None and (best is None or score > best[0]+.005):
            best = score, safe, parameters

    side = direction in (0,2)
    left,right = panels
    if side:
        profile = ('right wing panel',right) if direction==0 else ('left wing panel',left)
        other = ('left wing panel',left) if direction==0 else ('right wing panel',right)
        profiles = (profile,other)
    else:
        profiles = (('full wing painting',art),)
        split = (rect[0]+rect[2])//2
        wing_areas = ((0,0,split,original.height),(split,0,original.width,original.height))
        for reversed_panels in (False,True):
            sides = ((right,left) if reversed_panels else panels)
            for shrink in (1,.91):
                image = Image.new('RGBA',original.size)
                for wing,area in zip(sides,wing_areas,strict=True):
                    crop = original.crop(area)
                    wing_rect = MASK(crop,32).getbbox()
                    if wing_rect is None:
                        continue
                    placed = FIT['pose_window'](wing,crop.size,wing_rect,2.4,amount=shrink)
                    if placed is not None:
                        image.alpha_composite(placed,area[:2])
                try_pose(image,{'profile':'separate left and right wing panels','exchangedPanels':reversed_panels,'sizeFactor':shrink})

    for name, source in profiles:
        for flip in (False,True):
            for angle in (0,15,-15,33,-33):
                panel = FIT['transform'](source,angle,flip)
                for extent in (.88,1):
                    proposed = FIT['pose_window'](panel,original.size,rect,2.7,amount=extent)
                    try_pose(proposed,{'profile':name,'flip':flip,'angle':angle,'sizeFactor':extent})
            if best is None or best[0] < .50:
                for angle in (0,18,-18,40,-40):
                    for width in (.87,1,1.15):
                        proposed=CELLS['contoured_art'](source,original,angle,flip,'column',False,width)
                        try_pose(proposed,{'profile':name,'flip':flip,'angle':angle,'widthFactor':width})

    # Front/rear wings can have a deep natural gap between their tips and the clasp.
    if not side and (best is None or best[0] < .50):
        for exchange in (False,True):
            image = Image.new('RGBA',original.size)
            for wing,area in zip((right,left) if exchange else panels,wing_areas,strict=True):
                crop = original.crop(area)
                projected=CELLS['contoured_art'](wing,crop,0,False,'column',False)
                image.alpha_composite(projected,area[:2])
            try_pose(image,{'profile':'separate wing profiles fitted to tip and hem','exchangedPanels':exchange})

    if not side and (best is None or best[0] < .48):
        for angle in (15,-15,30,-30,45,-45):
            for center_pull in (0,2):
                image = Image.new('RGBA',original.size)
                for index,(wing,area) in enumerate(zip(panels,wing_areas,strict=True)):
                    crop = original.crop(area)
                    panel = FIT['transform'](wing,angle * (1 if index else -1),False)
                    panel_rect = MASK(crop,32).getbbox()
                    if panel_rect is None:
                        continue
                    panel = FIT['pose_window'](panel,crop.size,panel_rect,3,(center_pull * (1 if index else -1),0))
                    if panel:
                        image.alpha_composite(panel,area[:2])
                try_pose(image,{'profile':'separately hinged wing halves','hingeAngle':angle,'inset':center_pull})
    if best is None or best[0] < .48:
        raise ValueError(f'frame {row["index"]}: '+(f'placement reaches {best[0]:.3f}' if best else 'placement still adds face overlap'))
    score, image, note = best
    return image,{**note,'alphaOverlap':round(score,4)}


def render(raw, item, art, actors, depth):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    if (meta['declaredCanvas'],meta['directions'],meta['frameCount'],meta['trailingByteLength']) != ([100,100],4,24,0):
        raise ValueError('wing uses a separate native envelope')
    rows = [r for r in meta['frames'] if not r['empty']]
    clean = {r['index']:CODEC['decode_native_frame'](raw,r) for r in rows}
    links,duplicates = {},{}
    for row in rows:
        i = row['index']
        native = clean[i]
        prior = duplicates.setdefault((native.size,native.tobytes()),i)
        east = i-12
        if prior != i:
            root,mirror = links[prior][:2]
        elif 12 <= i < 18 and east in clean and native.size == clean[east].size and native.tobytes() == ImageOps.mirror(clean[east]).tobytes():
            root,mirror = links[east][0],True
        else:
            root,mirror = i,False
        links[i] = root,mirror,prior
    limits = FIT['alpha_limits'](rows,clean,6,links,actors,depth)
    poses,placements = {},{}
    panels = wing_panels(art,item)
    for row in rows:
        i = row['index']
        if links[i][0] != i:
            continue
        direction,beat = divmod(i,6)
        image,notes = render_pose(art,panels,clean[i],limits.get(i,()),row)
        poses[i] = BACK['BACK']['light'](image,beat,direction)
        placements[i] = notes
    replacement = {i:ImageOps.mirror(poses[root]) if mirror else poses[root] for i,(root,mirror,_) in links.items()}
    binary,_,reopened = CODEC['replace_frames'](raw,replacement)
    reused,images,notes = {},{},[]
    new_meta,_ = CODEC['inspect_native'](binary,metadata_only=True)
    if IO['framing'](raw,rows) != IO['framing'](binary,[r for r in new_meta['frames'] if not r['empty']]):
        raise ValueError('a native nonpixel byte changed')
    for row,image in reopened:
        i = row['index']
        root,mirror,prior = links[i]
        if reused.setdefault((image.size,image.tobytes()),i) != prior:
            raise ValueError(f'frame {i} native frame reuse changed')
        if mirror and image.tobytes() != ImageOps.mirror(images[root]).tobytes():
            raise ValueError(f'frame {i} lost the east/west mirror')
        old_metrics = [MASK(clean[i],k) for k in LEVELS]
        shape = BACK['silhouette_score'](old_metrics,image)
        if old_metrics[0].getbbox() and shape < .48:
            raise ValueError(f'frame {i} native pixels overlap only {shape:.3f}')
        if i == root and FIT['evaluate'](image,old_metrics,limits.get(root,()),8) is None:
            raise ValueError(f'frame {i} native pixels add face overlap')
        images[i] = image
        checked = [{'actor':actor,'threshold':key,'source':count,
                    'rendered':FIT['ImageChops'].darker(MASK(images[root],key),area).histogram()[255]}
                   for actor,key,area,count in limits.get(root,())]
        notes.append({'index':i,'offset':row['frameOffset'],'reuse':prior,'mirrorOf':root if mirror else None,
                      'placement':placements[root],'alphaOverlap':round(shape,4),'faceCoverage':checked})
    return binary,meta,images,notes


def build(readback, check):
    manifest = HERE/'manifest.json'
    key = HERE/'selection.json'
    icons = {r['nativePath']:r for r in IO['read'](ICONS)['items']}
    selection = select(readback,icons) if readback else IO['read'](key)
    pick = IO['json_write'](key,selection,check)
    assets,contracts,reports,gallery,originals,pending = [],[],[],[],{},[]
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    registry = IO['read'](BACK['CATALOG'])
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('fixed native catalog changed')
        layers_path = BACK['BACK']['LAYER_PATH']
        cfg_raw = archive.read(prefix+layers_path)
        cfg = ConfigParser(interpolation=None)
        cfg.read_string(cfg_raw.decode('gb18030'))
        layers = {a:{d:{p:cfg.getint(a,f'{k}_z_{d}') for p,k in PARTS}
                  for d in SHARED['DIRECTIONS']} for a in ('stand','walk')}
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        idx = archive.read(prefix+'data/object.idx')
        packed = {r['path'].replace('\\','/').casefold() for r in
                  READER.parse_index(idx,archive.getinfo(prefix+'data/object.pkg').file_size)['entries']}

        for entry in selection['items']:
            ident = entry['itemId']
            paths = entry['nativePaths']
            if ident not in offers or any(p.casefold() in packed for p in paths):
                raise ValueError(f'{ident} fixed offer or loose path has changed')
            art,source = BACK['own_art'](entry,icons)
            options,cache = [],{}
            try:
                for path in paths:
                    action = Path(path).stem.rsplit('_',1)[1]
                    raw = archive.read(prefix+path)
                    identity = IO['digest'](raw),repr(layers[action])
                    if identity not in cache:
                        cache[identity] = render(raw,ident,art,actors,layers[action])
                    options.append((path,action,raw,*cache[identity]))
            except ValueError as exc:
                pending.append({'itemId':ident,'nativePaths':paths,'reason':str(exc)})
                continue
            timeline = []
            for path,action,raw,out,meta,frames,notes in options:
                folder = HERE/str(ident)/action
                native = {'nativePath':path,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
                asset = IO['write'](folder/Path(path).name,out,check)
                pngs = [{'index':i,**IO['png_write'](folder/f'{i:02}.png',im,check)} for i,im in frames.items()]
                assets.append({**native,**asset,'frames':pngs})
                contracts.append({**native,'metadata':meta})
                timeline.append({'nativePath':path,'frames':notes})
                originals[path] = raw
            _,_,_,_,m,frames,_ = options[0]
            gallery.append((ident,m,frames))
            reports.append({'itemId':ident,'originalArt':source,'actions':timeline})

    preview = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',FIT['contact'](gallery[i:i+6],actors,layers['stand']),check)
               for i in range(0,len(gallery),6)]
    receipt = IO['json_write'](HERE/'render-evidence.json',{'selection':pick,'items':reports,'pending':pending,
               'mountDepth':{'nativePath':layers_path,'sha256':IO['digest'](cfg_raw),'layers':layers},
               'shopSha256':IO['digest'](shop),'preview':preview},check)
    contract = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                             'items':contracts},check)
    verified = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                              'renderEvidence':receipt,'items':assets},check)
    print(f'{len(reports)} original four-direction wings, {len(assets)} resources, {sum(len(a["frames"]) for a in assets)} frame positions')
    for item in pending:
        print(f'{item["itemId"]}: {item["reason"]}')
    return manifest,verified,originals,assets


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    args = parser.parse_args()
    result = build(args.from_readback,args.check)
    if args.fixture:
        WORLD['exercise'](*result,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,result[2])
