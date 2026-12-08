"""Installable original cap art with pinned inventory and native draw contracts."""

from pathlib import Path
import runpy
from zipfile import ZipFile


PROFILE = runpy.run_path(str(Path(__file__).resolve().parent.parent/'spring-native-festival-caps-profile-v1/prepare.py'))
FOLLOW,CAP,HEAD,IO,CODEC,READER,WARDROBE,SHOP = (PROFILE[k] for k in
    ('FOLLOW','CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))


def package(here, items, visual_holds, artwork, register, purpose, snapshot, check):
    inventory=IO['read'](HEAD['CATALOG'])
    registry={row['item_id']:row for row in inventory['items']}
    layer=IO['read'](CAP['REGISTER'])
    actors=WARDROBE['load_actors'](layer['actorLayers'])
    samples=CAP['fixed_actor_samples'](actors)
    icons=FOLLOW['icon_records']()
    selection_path=here/'selection.json'
    if snapshot:
        seen={row['nativePath'].casefold():row['installedSha256'] for row in IO['read'](snapshot)['resources']}
        requested=[]
        for item in items:
            native=FOLLOW['world_paths'](registry[item])
            icon=icons[item]
            if any(path.casefold() in seen for path in native) or seen.get(icon['nativePath'].casefold())!=icon['sha256']:
                raise ValueError(f'{item}: native appearance coverage or exact original icon differs')
            requested.append({'itemId':item,'resourceId':registry[item]['resource_id'],'paths':native,'iconSha256':icon['sha256']})
        selection={'basis':IO['record'](snapshot.resolve()),'items':requested}
    else:
        selection=IO['read'](selection_path)
    pinned=IO['json_write'](selection_path,selection,check)
    built,held,files,contracts,originals=[],[],[],[],{}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        base=HEAD['PREFIX']
        pins={inventory['sourceMember']:inventory['sourceMemberSha256'],
              base+CAP['CAP']['Z_INI']:layer['layerDepthConfig']['sha256'],
              base+CAP['CAP']['Z_CFG']:layer['compiledLayerSha256']}
        if any(IO['digest'](archive.read(path))!=pin for path,pin in pins.items()):
            raise ValueError('Pinned catalog or native world draw order changed')
        packed={entry['path'].replace('\\','/').casefold() for entry in READER.parse_index(
            archive.read(base+'data/object.idx'),archive.getinfo(base+'data/object.pkg').file_size)['entries']}
        commodity=archive.read(SHOP['SHOP'])
        offers,_=SHOP['shop_routes'](commodity)
        for entry in selection['items']:
            item=entry['itemId']
            if item in visual_holds:
                held.append({**entry,'reason':visual_holds[item]})
                continue
            try:
                original,metadata=FOLLOW['inspect_world'](archive,entry,registry[item],packed)
                if item not in offers or icons[item]['sha256']!=entry['iconSha256']:
                    raise ValueError('The exact original icon or real commodity route differs')
                views,provenance=artwork(item,icons[item])
                old,repeats,mirrors=CAP['repeat_and_mirror'](original,metadata)
                new,poses,verification=register(item,metadata,old,repeats,mirrors,samples,views)
                compiled,decoded,rgba=CODEC['replace_frames'](original,new)
                if IO['framing'](original,metadata['frames'])!=IO['framing'](compiled,decoded['frames']):
                    raise ValueError('Original native frame structure changed')
                pictures=[image for _,image in rgba]
                measurements=CAP['verify_pixels'](item,pictures,repeats,mirrors,verification)
            except ValueError as error:
                held.append({**entry,'reason':str(error)})
                continue
            out=here/str(item)
            preview=CAP['native_preview'](item,pictures,metadata['frames'],metadata,actors,layer['registration']['layerOrders'])
            contact=IO['png_write'](out/'native-contact.png',preview,check)
            angles=[IO['png_write'](out/f'view-{direction}.png',cel,check)
                    for direction,cel in zip('enws',views,strict=True)]
            frames=[{'index':i,**IO['png_write'](out/'frames'/f'{i:02}.png',im,check)} for i,im in enumerate(pictures)]
            for path in entry['paths']:
                pin={'nativePath':path,'sourceSha256':IO['digest'](original),'sourceLoose':True,'sourcePacked':False}
                files.append({**pin,**IO['write'](out/Path(path).name,compiled,check),'frames':frames})
                contracts.append({**pin,'metadata':metadata})
                originals[path]=original
            built.append({'itemId':item,'contact':contact,'views':angles,'fit':poses,'faceAndHair':measurements,
                          'commodityRoutes':offers[item],**provenance})
    render=IO['json_write'](here/'render-evidence.json',{'schemaVersion':1,'selection':pinned,'items':built,
                        'pending':held,'sourceCommoditySha256':IO['digest'](commodity),'nativeRuntimeVerified':False},check)
    overlay=here/'overlay'
    contract=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
                            'sourceArchiveSha256':inventory['sourceArchiveSha256'],'items':contracts},check)
    manifest=overlay/'manifest.json'
    receipt=IO['json_write'](manifest,{'schemaVersion':1,'purpose':purpose,'sourceContract':contract,
                              'renderEvidence':render,'items':files},check)
    print(f'{len(built)} native cap designs / {len(files)} files / {sum(len(row["frames"]) for row in files)} occupied frames')
    for entry in held:
        print(entry['itemId'],entry['reason'])
    return manifest,receipt,originals,files
