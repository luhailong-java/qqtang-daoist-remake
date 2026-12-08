"""Fit remaining original shop headwear to its verified native cap attachment banks."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
THIRD = runpy.run_path(str(HERE.parent/'spring-native-festival-caps-third-v1/prepare.py'))
TOOLS, CAP, HEAD, IO, CODEC, READER, WARDROBE, SHOP = (THIRD[k] for k in
    ('TOOLS','CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
PREVIOUS = [HERE.parent/f'spring-native-festival-caps-{name}-v1' for name in ('next','followup','third')]
FACE_HOLDS = {
    2252,2253,2256,2265,2332,2336,2342,2344,2345,2471,2472,2477,2478,2479,2481,2483,2487,2490,
    2578,2601,2652,2707,2881,2882,2884,2885,2892,2974,2980,3034,3036,3037,3038,3610,3613,3617,
    3618,3622,3630,3632,3633,3859,3872,3944,3949,3986,4038,4072,4089,4103,4124,4125,4180,4183,
    4184,4195,4197,4201,4242,4257,4281,4339,4346,4347,4413,4416,4420,4457,4490,4494,4495,4496,
    4552,4553,4584,4585,4632,4633,4634,4635,4675,4681,
}
VISUAL_HOLDS = {2339,2600,2710,3623,3914,4245,4279}


def inspect_plan(registry, icons, readback):
    snapshot = IO['read'](readback)
    if snapshot['nativeResources'] < 6783:
        raise ValueError('Current native baseline must contain the verified shop inventory')
    offered = {row['nativePath'].casefold():row['installedSha256'] for row in snapshot['resources']}
    adopted = set(offered)
    checked = {1297}
    for base in PREVIOUS:
        adopted.update(row['nativePath'].casefold() for row in IO['read'](base/'overlay/manifest.json')['items'])
        report = IO['read'](base/'render-evidence.json')
        checked.update(item['itemId'] for item in report.get('pending',[]))
    desired, held = [],[]
    for row in registry['items']:
        if row['category']!='cap' or row['item_id'] in checked:
            continue
        item = row['item_id']
        paths = TOOLS['world_paths'](row)
        if not paths or any(path.casefold() in adopted for path in paths):
            continue
        icon = icons[item]
        if offered.get(icon['nativePath'].casefold())!=icon['sha256']:
            raise ValueError(f'{item}: own icon is missing or differs from the current shop artwork')
        entry = {'itemId':item,'resourceId':row['resource_id'],'paths':paths,'icon':icon['nativePath'],
                 'iconSha256':icon['sha256']}
        if item in FACE_HOLDS:
            held.append({**entry,'reason':'Distinct face, helmet, or character silhouette needs separately painted rear / side'})
        elif item in VISUAL_HOLDS:
            held.append({**entry,'reason':'Native-scale view requires a separate placement, rear, or rotation drawing'})
        else:
            desired.append(entry)
    return {'items':desired,'directionalReview':held,'basis':IO['record'](readback.resolve()),
            'previousWorldBatches':[IO['record'](base/'overlay/manifest.json') for base in PREVIOUS]}


def path_actions(entry, raw_by_path):
    stem = f'object/cap/cap{entry["resourceId"]}_'
    routes = {path: path.removeprefix(stem).removesuffix('.img') for path in raw_by_path}
    if set(routes.values()) not in ({'stand','walk'},{'stand','walk','stand_m','walk_m'}):
        raise ValueError('Unconfirmed original animation-bank layout')
    return routes


def original_banks(archive, entry, packed):
    paths = entry['paths']
    if set(paths)&packed:
        raise ValueError('A native wearable route is shadowed inside the original package')
    raw_by_path = {path:archive.read(HEAD['PREFIX']+path) for path in paths}
    lanes = path_actions(entry,raw_by_path)
    by_bank = {}
    for path,raw in raw_by_path.items():
        key = (raw,lanes[path].endswith('_m'))
        by_bank.setdefault(key,[]).append((path,lanes[path]))
    return raw_by_path,by_bank


def compose_bank(item, raw, paths_and_actions, monochrome, original_views, all_samples):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    if (meta['version'] not in (65536,65537) or meta['directions'] not in (1,4)
        or meta['trailingByteLength'] or not meta['frameCount']
        or meta['frameCount'] % meta['directions'] or meta['frameCount']//meta['directions'] > 6
        or any(f['empty'] or f['pixelMode'] not in (3,8) for f in meta['frames'])):
        raise ValueError('Native source requires an individual timing, framing, or codec treatment')
    actions = {lane.removesuffix('_m') for _,lane in paths_and_actions}
    samples = {key:value for key,value in all_samples.items() if key[1] in actions}
    if monochrome:
        views = []
        for src in original_views:
            target = ImageOps.grayscale(src.convert('RGB')).convert('RGBA')
            target.putalpha(src.getchannel('A'))
            views.append(target)
    else:
        views = original_views
    old,repeats,mirrors = CAP['repeat_and_mirror'](raw,meta)
    art,poses,rules = CAP['output_pictures'](item,old,meta['frames'],meta,repeats,mirrors,samples,views)
    native,loaded,decoded = CODEC['replace_frames'](raw,art)
    if IO['framing'](raw,meta['frames'])!=IO['framing'](native,loaded['frames']):
        raise ValueError('Original nonpixel data changed')
    pictures = [image for _,image in decoded]
    verification = CAP['verify_pixels'](item,pictures,repeats,mirrors,rules)
    for i,(new,prior) in enumerate(zip(pictures,old,strict=True)):
        original_pixel_area = sum(prior.getchannel('A').histogram()[128:])
        own_pixel_area = sum(new.getchannel('A').histogram()[128:])
        if not original_pixel_area or not .36<=own_pixel_area/original_pixel_area<=2.0:
            raise ValueError(f'Actual game-scale alpha area differs at native frame {i}')
    return native,meta,pictures,poses,verification


def one_item(archive, entry, catalog, icons, packed, samples, actors, depth, offer, check):
    item = entry['itemId']
    row = catalog[item]
    if TOOLS['world_paths'](row)!=entry['paths'] or row['resource_id']!=entry['resourceId']:
        raise ValueError('Original cap route differs from restored catalog')
    icon = icons[item]
    if icon['sha256']!=entry['iconSha256'] or not offer:
        raise ValueError('Exact shop painting or offer path changed')
    views,provenance = TOOLS['cap_art'](item,icon)
    originals,banks = original_banks(archive,entry,packed)
    prepared = [(*compose_bank(item,raw,links,gray,views,samples),links,raw) for (raw,gray),links in banks.items()]
    out = HERE/str(item)
    exported,contract,stills = [],[],{}
    bank_evidence = []
    for number,(native,meta,frames,poses,checks,links,raw) in enumerate(prepared):
        cell_folder = out/f'frames-{number+1}'
        images = [{'index':i,**IO['png_write'](cell_folder/f'{i:02}.png',art,check)} for i,art in enumerate(frames)]
        for path,action in links:
            common = {'nativePath':path,'sourceSha256':IO['digest'](raw),'sourceLoose':True,'sourcePacked':False}
            exported.append({**common,**IO['write'](out/Path(path).name,native,check),'frames':images})
            contract.append({**common,'metadata':meta})
            if not action.endswith('_m'):
                stills[action] = frames,meta
        bank_evidence.append({'paths':[path for path,_ in links],'poses':poses,'faceAndHair':checks,
                              'sourcePixelModes':sorted({f['pixelMode'] for f in meta['frames']})})
    panels = {}
    for action,(frames,meta) in stills.items():
        panels[action] = CAP['native_preview'](item,frames,meta['frames'],meta,actors,depth)
    x = panels['stand'].width//2
    panels['stand'].paste(panels['walk'].crop((x,0,panels['walk'].width,panels['walk'].height)),(x,0))
    preview = IO['png_write'](out/'native-contact.png',panels['stand'],check)
    return exported,contract,originals,{'itemId':item,'resourceId':entry['resourceId'],'banks':bank_evidence,
        'preview':preview,'commodityRoutes':offer,**provenance}


def compile_subset(selected,check):
    catalog = IO['read'](HEAD['CATALOG'])
    catalog_rows = {row['item_id']:row for row in catalog['items'] if row['category']=='cap'}
    prior = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](prior['actorLayers'])
    samples = CAP['fixed_actor_samples'](actors)
    depth = prior['registration']['layerOrders']
    icons = TOOLS['icon_records']()
    output,pending = [],[]
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        expected = {catalog['sourceMember']:prior['catalogMemberSha256'],prefix+'Client.exe':prior['clientExeSha256'],
                    prefix+CAP['CAP']['Z_INI']:prior['layerDepthConfig']['sha256'],
                    prefix+CAP['CAP']['Z_CFG']:prior['compiledLayerSha256']}
        if any(IO['digest'](archive.read(n))!=sha for n,sha in expected.items()):
            raise ValueError('Fixed world layout, catalog, or compiled cap order changed')
        package = archive.getinfo(prefix+'data/object.pkg').file_size
        idx = archive.read(prefix+'data/object.idx')
        packed = {p['path'].replace('\\','/').casefold() for p in READER.parse_index(idx,package)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        for entry in selected:
            item = entry['itemId']
            try:
                output.append(one_item(archive,entry,catalog_rows,icons,packed,samples,actors,depth,offers.get(item),check))
            except ValueError as error:
                pending.append({**entry,'reason':str(error)})
    return output,pending,IO['digest'](shop)


def artifact(install,readback,workers,check):
    selection = HERE/'selection.json'
    plan = inspect_plan(IO['read'](HEAD['CATALOG']),TOOLS['icon_records'](),readback) if readback else IO['read'](selection)
    selection_ref = IO['json_write'](selection,plan,check)
    paths = {p.casefold() for entry in plan['items'] for p in entry['paths']}
    if sum(len(e['paths']) for e in plan['items'])!=len(paths):
        raise ValueError('Duplicate native hat path in selection')
    size = (len(plan['items'])+workers-1)//workers
    chunks = [plan['items'][i:i+size] for i in range(0,len(plan['items']),size)]
    if workers==1:
        results = [compile_subset(chunks[0],check)]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(compile_subset,chunk,check) for chunk in chunks]
            results = [future.result() for future in futures]
    items,contract,originals,reviews = [],[],{},[]
    pending = list(plan['directionalReview'])
    shops = set()
    for compiled,missed,shop in results:
        shops.add(shop)
        pending.extend(missed)
        for files,exact,stock,review in compiled:
            items += files
            contract += exact
            originals.update(stock)
            reviews.append(review)
    shop, = shops
    contacts = []
    for start in range(0,len(reviews),16):
        rows = reviews[start:start+16]
        board = Image.new('RGB',(842,115*len(rows)),'#25392f')
        for row,result in enumerate(rows):
            with Image.open(ROOT/result['preview']['file']) as contact:
                board.paste(contact.crop((0,0,842,115)),(0,115*row))
        contacts.append(IO['png_write'](HERE/'preview'/f'{start//16+1:02}.png',board,check))
    evidence = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':selection_ref,'items':reviews,
        'pending':pending,'shopSha256':shop,'layerTable':IO['record'](CAP['REGISTER']),
        'previews':contacts,'nativeRuntimeVerified':False},check)
    overlay = HERE/'overlay'
    source = IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':IO['read'](HEAD['CATALOG'])['sourceArchiveSha256'],'items':contract},check)
    manifest = overlay/'manifest.json'
    receipt = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source,'renderEvidence':evidence,
        'items':items},check)
    if install:
        CAP['exercise'](manifest,receipt,originals,items,check)
    print(f'{len(reviews)} original cap designs / {len(items)} native assets / {sum(len(row["frames"]) for row in items)} occupied frames; {len(pending)} held')
    for entry in pending:
        if entry not in plan['directionalReview']:
            print(entry['itemId'],entry['reason'])


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--jobs',type=int,default=4,choices=range(1,5))
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    args = cli.parse_args()
    artifact(args.fixture,args.from_readback,args.jobs,args.check)
