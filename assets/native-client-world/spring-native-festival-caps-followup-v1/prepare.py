"""Register additional original shop hats to their exact native headwear frames."""

import argparse
import json
import runpy
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent / 'spring-native-festival-caps-next-v1'
CAP = runpy.run_path(str(PREVIOUS / 'prepare.py'))
HEAD, IO, CODEC, READER, WARDROBE, SHOP = (CAP[k] for k in ('HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
EARLY_CAPS = frozenset(CAP['ITEMS'])
MANIFESTS = ('inventory-v1', 'cap-extra-v1')
FACE_COSTUMES = {
    116,161,191,238,253,281,286,309,433,438,1084,1086,1087,
    1140,1142,1143,1145,1191,1193,1221,1222,1228,1235,1243,1245,1297,
}


def icon_records():
    return {row['itemId']: row for name in MANIFESTS for row in IO['read'](
            ROOT / 'assets/native-client-ui' / name / 'manifest.json')['items'] if row['category']=='cap'}


def world_paths(catalog_row):
    return sorted(path for path in catalog_row['installed_files']
                  if path.startswith('object/cap/') and path.endswith('.img'))


def selection(registry, readback, icons, limit):
    verified = {row['nativePath'].casefold(): row['installedSha256'] for row in IO['read'](readback)['resources']}
    chosen, excluded = [], []
    for item in registry:
        if item['category']!='cap' or item['item_id'] in EARLY_CAPS:
            continue
        subject, path_set = item['item_id'], world_paths(item)
        if not path_set or any(path.casefold() in verified for path in path_set):
            continue
        icon = icons[subject]
        if verified.get(icon['nativePath'].casefold()) != icon['sha256']:
            raise ValueError(f'{subject}: original inventory graphic does not match installed artwork')
        row = {'itemId':subject, 'resourceId':item['resource_id'], 'paths':path_set,
               'inventoryPath':icon['nativePath'], 'inventorySha256':icon['sha256']}
        if subject in FACE_COSTUMES:
            excluded.append({**row, 'reason':'Needs separately painted directional mask and face openings'})
            continue
        chosen.append(row)
        if len(chosen) == limit:
            break
    return {'items':chosen, 'individuallyPaintedPending':excluded, 'readback':IO['record'](readback.resolve())}


def art_records(icon):
    if 'derivedFrom' in icon:
        art = {key:icon['derivedFrom'][key] for key in ('file','sha256')}
        path = CAP['checked_path'](art)
        provenance = path.with_suffix('.png.provenance.json')
        if IO['read'](provenance)['sha256'] != art['sha256']:
            raise ValueError('Original inventory art provenance differs')
        return art, {'provenance':IO['record'](provenance)}
    origin = icon['frames'][0]['derivedFrom']
    art = origin['paintedCell']
    proof = {key:origin[key] for key in ('provenance','mother','generationRecord')}
    for entry in [art,*proof.values()]:
        CAP['checked_path'](entry)
    if icon['frames'][0]['empty']:
        raise ValueError('Inventory image is silent')
    return art, proof


def cap_art(item, icon):
    record, proof = art_records(icon)
    with Image.open(CAP['checked_path'](record)) as handle:
        image = handle.convert('RGBA')
    alpha = image.getchannel('A')
    if alpha.getextrema()[0] == 255:
        raise ValueError('Own inventory painting needs a transparent world render')
    alpha = alpha.point(lambda a: 0 if a < 38 else a)
    trim = alpha.getbbox()
    if not trim:
        raise ValueError('Original cap paint has no visible shape')
    image.putalpha(alpha)
    front = image.crop(trim)
    side = CAP['frontal_to_side'](front,item)
    back = ImageOps.mirror(front)
    return [side,back,ImageOps.mirror(side),front], {'originalInventoryArt':record, 'provenance':proof,
        'originalPixelWindowLTRB':trim, 'projection':'Whole own RGB/alpha garment, side perspective and native frame fitting',
        'newImageGeneration':False}


def inspect_world(archive, entry, catalog_row, packed):
    item, rid, paths = (entry[key] for key in ('itemId','resourceId','paths'))
    expected = [f'object/cap/cap{rid}_{action}.img' for action in ('stand','walk')]
    if paths!=expected or set(paths)&packed or (catalog_row['category'],catalog_row['resource_id'])!=('cap',rid):
        raise ValueError('Needs additional compiled, alternate-state, or independent wearable path work')
    stand, walk = (archive.read(HEAD['PREFIX']+native) for native in paths)
    meta, _ = CODEC['inspect_native'](stand,metadata_only=True)
    if (stand!=walk or meta['version']!=65536 or meta['trailingByteLength']
        or meta['directions'] not in (1,4) or meta['frameCount'] % meta['directions']
        or meta['frameCount']//meta['directions'] > 6
        or any(f['empty'] or f['pixelMode']!=3 for f in meta['frames'])):
        raise ValueError('Needs separate stand and walk drawing or a different codec topology')
    return stand,meta


def render(archive, entry, catalog, packed, icon, actors, samples, layer, check):
    item = entry['itemId']
    if entry['inventorySha256'] != icon['sha256']:
        raise ValueError('Original inventory source has changed after selection')
    stock, meta = inspect_world(archive,entry,catalog,packed)
    views, provenance = cap_art(item,icon)
    old, repeats, mirrors = CAP['repeat_and_mirror'](stock,meta)
    pictures, poses, checks = CAP['output_pictures'](item,old,meta['frames'],meta,repeats,mirrors,samples,views)
    native, found, decoded = CODEC['replace_frames'](stock,pictures)
    if IO['framing'](stock,meta['frames']) != IO['framing'](native,found['frames']):
        raise ValueError('Nonpixel structure changed')
    images = [picture for _,picture in decoded]
    measurements = CAP['verify_pixels'](item,images,repeats,mirrors,checks)
    for i, (source, painted) in enumerate(zip(old,images,strict=True)):
        old_count = source.getchannel('A').histogram()[128:]
        new_count = painted.getchannel('A').histogram()[128:]
        relation = sum(new_count)/sum(old_count)
        if not .30 <= relation <= 2.20:
            raise ValueError(f'Frame {i} visible body did not register at native scale ({relation:.2f} of original area)')
    out = HERE/str(item)
    contact = CAP['native_preview'](item,images,meta['frames'],meta,actors,layer)
    contact_ref = IO['png_write'](out/'native-contact.png',contact,check)
    frames = [{'index':i, **IO['png_write'](out/'frames'/f'{i:02}.png',image,check)} for i,image in enumerate(images)]
    items, contracts = [], []
    for path in entry['paths']:
        common = {'nativePath':path, 'sourceSha256':IO['digest'](stock), 'sourceLoose':True, 'sourcePacked':False}
        items.append({**common, **IO['write'](out/Path(path).name,native,check), 'frames':frames})
        contracts.append({**common, 'metadata':meta})
    return items, contracts, stock, {'itemId':item,'resourceId':entry['resourceId'], 'preview':contact_ref,
        'poses':poses, 'faceAndHair':measurements, **provenance}


def construct(readback, limit, check):
    registry = IO['read'](HEAD['CATALOG'])
    known = {row['item_id']:row for row in registry['items']}
    prior = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](prior['actorLayers'])
    samples = CAP['fixed_actor_samples'](actors)
    choices = icon_records()
    selectfile = HERE/'selection.json'
    plan = selection(registry['items'],readback,choices,limit) if readback else IO['read'](selectfile)
    selection_pin = IO['json_write'](selectfile,plan,check)
    items, contracts, originals, authored, review = [], [], {}, [], []
    pending = list(plan['individuallyPaintedPending'])
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        archived = {registry['sourceMember']:prior['catalogMemberSha256'], prefix+'Client.exe':prior['clientExeSha256'],
                    prefix+CAP['CAP']['Z_INI']:prior['layerDepthConfig']['sha256'],
                    prefix+CAP['CAP']['Z_CFG']:prior['compiledLayerSha256']}
        if any(IO['digest'](archive.read(path))!=pin for path,pin in archived.items()):
            raise ValueError('Archived world navigation, sample layers or inventory registrations changed')
        packed = {row['path'].replace('\\','/').casefold() for row in READER.parse_index(
                  archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)['entries']}
        commodity = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](commodity)
        for entry in plan['items']:
            subject = entry['itemId']
            if subject not in offers:
                raise ValueError(f'{subject}: offer registry changed')
            try:
                resource, contract, stock, work = render(archive,entry,known[subject],packed,choices[subject],
                    actors,samples,prior['registration']['layerOrders'],check)
            except ValueError as reason:
                pending.append({**entry,'reason':str(reason)})
                continue
            originals.update(dict.fromkeys(entry['paths'],stock))
            items.extend(resource)
            contracts.extend(contract)
            authored.append(work)
    for start in range(0,len(authored),12):
        group = authored[start:start+12]
        sheet = Image.new('RGB',(842,115*len(group)),'#25392f')
        for row, item in enumerate(group):
            with Image.open(ROOT/item['preview']['file']) as image:
                sheet.paste(image.crop((0,0,842,115)),(0,115*row))
        review.append(IO['png_write'](HERE/'preview'/f'{start//12+1:02}.png',sheet,check))
    evidence = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':selection_pin,
        'sourceCommoditySha256':IO['digest'](commodity),'layerProof':IO['record'](CAP['REGISTER']),
        'items':authored,'pending':pending,'previews':review,'nativeRuntimeVerified':False},check)
    overlay = HERE/'overlay'
    contract = IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':
        registry['sourceArchiveSha256'],'items':contracts},check)
    manifest = overlay/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
        'renderEvidence':evidence,'items':items},check)
    print(f'{len(authored)} mounted caps, {len(items)} paths, {sum(len(row["frames"]) for row in items)} positions; {len(pending)} pending')
    for entry in pending:
        print(entry['itemId'],entry['reason'])
    return manifest,record,originals,items


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--limit',type=int,default=52)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    result = construct(args.from_readback,args.limit,args.check)
    if args.fixture:
        CAP['exercise'](*result,args.check)
