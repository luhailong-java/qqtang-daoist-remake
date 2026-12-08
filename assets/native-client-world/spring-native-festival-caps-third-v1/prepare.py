"""Match additional original festival cap art to the registered native field attachments."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOLLOWUP = HERE.parent / 'spring-native-festival-caps-followup-v1'
TOOLS = runpy.run_path(str(FOLLOWUP / 'prepare.py'))
CAP, HEAD, IO, CODEC, READER, WARDROBE, SHOP = (TOOLS[name] for name in
    ('CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
BASE_MANIFESTS = (
    HERE.parent/'spring-native-festival-caps-next-v1/overlay/manifest.json',
    FOLLOWUP/'overlay/manifest.json',
)
FIRST_ID = 1299
INDEPENDENT_REAR = {
    1300,1301,1303,1305,1358,1473,1474,1528,1529,1530,1534,1627,1630,1632,1634,
    1721,1722,1723,1724,1725,1727,1728,1729,1730,1731,1734,
    2122,2123,2126,2138,2142,2245,2252,2253,2265,2332,2336,2342,2344,2345,
}
PROFILE_MOUNT_REVIEW = {1628,1879,1883,2139}
# The original hanging court beads are the front brow section of the hat.
REAR_RIMS = {1304:.66}


def candidates(inventory, icons, readback, cap):
    snapshot = IO['read'](readback)
    if snapshot['nativeResources'] < 6783:
        raise ValueError('This batch requires the current integrated native readback')
    adopted = {row['nativePath'].casefold(): row['installedSha256'] for row in snapshot['resources']}
    rejected = IO['read'](FOLLOWUP/'render-evidence.json')['pending']
    seen = set(adopted)
    seen.update(r['nativePath'].casefold() for manifest in BASE_MANIFESTS for r in IO['read'](manifest)['items'])
    seen.update(p.casefold() for row in rejected for p in row['paths'])
    chosen, pending = [], []
    for item in inventory:
        if item['category'] != 'cap' or item['item_id'] < FIRST_ID:
            continue
        identity = item['item_id']
        paths = TOOLS['world_paths'](item)
        if not paths or any(path.casefold() in seen for path in paths):
            continue
        offer = icons[identity]
        if adopted.get(offer['nativePath'].casefold()) != offer['sha256']:
            raise ValueError(f'{identity}: installed icon differs from the matching project painting')
        entry = {'itemId':identity, 'resourceId':item['resource_id'], 'paths':paths,
                 'inventoryPath':offer['nativePath'], 'inventorySha256':offer['sha256']}
        if identity in INDEPENDENT_REAR:
            pending.append({**entry, 'reason':'Needs separate rear or profile art for front-facing motif'})
        elif identity in PROFILE_MOUNT_REVIEW:
            pending.append({**entry, 'reason':'Visual review requires new profile contact and cap scale'})
        else:
            chosen.append(entry)
        if len(chosen)==cap:
            break
    return {'items':chosen, 'pendingDirectionalArt':pending, 'readback':IO['record'](readback.resolve()),
            'keptScopes':[IO['record'](p) for p in BASE_MANIFESTS]}


def compile_cap(archive, registration, catalog, packed, icon, actors, samples, layer, check):
    item = registration['itemId']
    stock, meta = TOOLS['inspect_world'](archive,registration,catalog,packed)
    views, provenance = TOOLS['cap_art'](item,icon)
    if item in REAR_RIMS:
        front = views[3]
        shape = front.crop((0,0,front.width,round(front.height*REAR_RIMS[item])))
        bounds = shape.getchannel('A').getbbox()
        views[1] = ImageOps.mirror(shape.crop(bounds))
        provenance['rearViewGeometry'] = 'Own cap panel omits hanging front-only brow beads'
    originals, repeats, mirrors = CAP['repeat_and_mirror'](stock,meta)
    painted, poses, checks = CAP['output_pictures'](item,originals,meta['frames'],meta,repeats,mirrors,samples,views)
    native, verified, frames = CODEC['replace_frames'](stock,painted)
    if IO['framing'](stock,meta['frames']) != IO['framing'](native,verified['frames']):
        raise ValueError('Original nonpixel bytes changed')
    pictures = [p for _,p in frames]
    checks = CAP['verify_pixels'](item,pictures,repeats,mirrors,checks)
    for index, (new, old) in enumerate(zip(pictures,originals,strict=True)):
        strong_new = sum(new.getchannel('A').histogram()[128:])
        strong_old = sum(old.getchannel('A').histogram()[128:])
        ratio = strong_new/strong_old
        if not .36 <= ratio <= 2.0:
            raise ValueError(f'Original hat material coverage varies excessively at frame {index} ({ratio:.2f})')
    output = HERE/str(item)
    board = CAP['native_preview'](item,pictures,meta['frames'],meta,actors,layer)
    preview = IO['png_write'](output/'native-contact.png',board,check)
    images = [{'index':i, **IO['png_write'](output/'frames'/f'{i:02}.png',picture,check)}
              for i,picture in enumerate(pictures)]
    items, contracts = [], []
    for path in registration['paths']:
        common = {'nativePath':path,'sourceSha256':IO['digest'](stock),'sourceLoose':True,'sourcePacked':False}
        items.append({**common, **IO['write'](output/Path(path).name,native,check), 'frames':images})
        contracts.append({**common,'metadata':meta})
    return items,contracts,stock,{'itemId':item,'resourceId':registration['resourceId'],'poses':poses,
        'faceAndHair':checks,'preview':preview,**provenance}


def build(readback, maximum, check):
    catalog = IO['read'](HEAD['CATALOG'])
    cap_detail = {row['item_id']:row for row in catalog['items'] if row['category']=='cap'}
    source = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](source['actorLayers'])
    samples = CAP['fixed_actor_samples'](actors)
    depth = source['registration']['layerOrders']
    icons = TOOLS['icon_records']()
    file = HERE/'selection.json'
    plan = candidates(catalog['items'],icons,readback,maximum) if readback else IO['read'](file)
    selection_ref = IO['json_write'](file,plan,check)
    all_items, all_contracts, all_stock, review = [],[],{},[]
    pending = list(plan['pendingDirectionalArt'])
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']:source['catalogMemberSha256'],
                prefix+'Client.exe':source['clientExeSha256'],
                prefix+CAP['CAP']['Z_INI']:source['layerDepthConfig']['sha256'],
                prefix+CAP['CAP']['Z_CFG']:source['compiledLayerSha256']}
        if any(IO['digest'](archive.read(p))!=sha for p,sha in pins.items()):
            raise ValueError('Compiled layer order or fixed native catalog differs')
        package = archive.getinfo(prefix+'data/object.pkg').file_size
        archive_index = archive.read(prefix+'data/object.idx')
        packed = {p['path'].replace('\\','/').casefold() for p in READER.parse_index(archive_index,package)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        for entry in plan['items']:
            item = entry['itemId']
            if item not in offers or entry['inventorySha256'] != icons[item]['sha256']:
                raise ValueError(f'{item}: commodity or exact original icon changed')
            try:
                files, contracts, stock, result = compile_cap(archive,entry,cap_detail[item],packed,icons[item],
                                                              actors,samples,depth,check)
            except ValueError as e:
                pending.append({**entry,'reason':str(e)})
                continue
            all_items.extend(files)
            all_contracts.extend(contracts)
            all_stock.update(dict.fromkeys(entry['paths'],stock))
            review.append({**result,'commodityRoutes':offers[item]})
    pages = []
    for start in range(0,len(review),14):
        subset = review[start:start+14]
        sheet = Image.new('RGB',(842,115*len(subset)),'#25392f')
        for row,result in enumerate(subset):
            with Image.open(ROOT/result['preview']['file']) as preview:
                sheet.paste(preview.crop((0,0,842,115)),(0,115*row))
        pages.append(IO['png_write'](HERE/'preview'/f'{start//14+1:02}.png',sheet,check))
    evidence = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,
        'selection':selection_ref,'sourceCommoditySha256':IO['digest'](shop),'sourceLayerOrder':IO['record'](CAP['REGISTER']),
        'items':review,'pending':pending,'previews':pages,'nativeRuntimeVerified':False},check)
    overlay = HERE/'overlay'
    contract = IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':catalog['sourceArchiveSha256'],'items':all_contracts},check)
    manifest = overlay/'manifest.json'
    manifest_record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
        'renderEvidence':evidence,'items':all_items},check)
    print(f'{len(review)} cap designs / {len(all_items)} native paths / {sum(len(row["frames"]) for row in all_items)} occupied positions; {len(pending)} pending')
    for record in pending:
        print(record['itemId'],record['reason'])
    return manifest,manifest_record,all_stock,all_items


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--limit',type=int,default=84)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    args = cli.parse_args()
    result = build(args.from_readback,args.limit,args.check)
    if args.fixture:
        CAP['exercise'](*result,args.check)
