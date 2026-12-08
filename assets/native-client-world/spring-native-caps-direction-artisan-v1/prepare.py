"""Fit the three remaining original festival cap designs into their native stand and walk banks."""

import argparse
from pathlib import Path, PureWindowsPath
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
WORLD = HERE.parent
BASE = runpy.run_path(str(WORLD / 'spring-native-caps-direction-final-candidates-v1/prepare.py'))
ART = runpy.run_path(str(HERE / 'paint_views.py'))
HEAD, FOLLOW, CAP, IO, READER, WARDROBE, SHOP = (
    BASE[key] for key in ('HEAD', 'FOLLOW', 'CAP', 'IO', 'READER', 'WARDROBE', 'SHOP'))
ITEMS = tuple(ART['SUBJECTS'])
VISUAL_HOLDS = {}


def choose(catalog, icons, archive, client):
    registry = {row['item_id']: row for row in catalog['items'] if row['category'] == 'cap'}
    occupied = set()
    for folder in WORLD.iterdir():
        if folder == HERE or not folder.is_dir() or not any(s in folder.name for s in ('cap', 'head', 'wardrobe', 'wearable')):
            continue
        for manifest in folder.rglob('manifest.json'):
            occupied.update(row['nativePath'].casefold() for row in IO['read'](manifest).get('items', [])
                            if isinstance(row, dict) and 'nativePath' in row)
    result = []
    for item in ITEMS:
        catalog_row, icon = registry[item], icons[item]
        number = catalog_row['resource_id']
        paths = FOLLOW['world_paths'](catalog_row)
        if paths != [f'object/cap/cap{number}_{action}.img' for action in ('stand', 'walk')]:
            raise ValueError(f'{item}: the original native paths differ from the catalog')
        if any(path.casefold() in occupied for path in paths):
            raise ValueError(f'{item}: another batch already owns original art for the same native cap')
        if client and (IO['digest']((client / icon['nativePath']).read_bytes()) != icon['sha256']
                       or any((client / path).read_bytes() != archive.read(HEAD['PREFIX'] + path) for path in paths)):
            raise ValueError(f'{item}: the original icon or unreplaced world banks differ in the designated client')
        source, _ = FOLLOW['art_records'](icon)
        result.append({'itemId': item, 'resourceId': number, 'catalogName': catalog_row['name'], 'paths': paths,
                       'inventoryArt': source, 'inventoryPath': icon['nativePath'], 'inventorySha256': icon['sha256']})
    return {'nativeCatalogCaps': 447, 'dualBankOriginalsInstalledAtSelection': 437,
            'unreplacedCapPairsAtSelection': 10, 'eligibleOriginalsAfterExclusions': 6, 'claimedConcurrently': [1632, 1734, 2342], 'items': result}


def build(client, check):
    catalog = IO['read'](HEAD['CATALOG'])
    geometry = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](geometry['actorLayers'])
    active_masks = BASE['actor_sources'](geometry['actorLayers'], client)
    samples = CAP['fixed_actor_samples'](actors)
    order = geometry['registration']['layerOrders']
    icons = FOLLOW['icon_records']()
    items, sources, originals, accepted, held = [], [], {}, [], []
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']: catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: geometry['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: geometry['compiledLayerSha256'],
                prefix + 'Client.exe': geometry['clientExeSha256']}
        if any(IO['digest'](archive.read(name)) != sha for name, sha in pins.items()):
            raise ValueError('Fixed native catalog or cap layer resolver differs')
        if client and any(IO['digest']((client / path.removeprefix(prefix)).read_bytes()) != sha
                          for path, sha in pins.items() if path.startswith(prefix) and path != catalog['sourceMember']):
            raise ValueError('The designated client uses different native layer registrations')
        index = archive.read(prefix + 'data/object.idx')
        package_size = archive.getinfo(prefix + 'data/object.pkg').file_size
        packed = {PureWindowsPath(row['path']).as_posix().casefold()
                  for row in READER.parse_index(index, package_size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](shop)
        routes = choose(catalog, icons, archive, client)
        selection = IO['json_write'](HERE / 'selection.json', routes, check)
        for item in routes['items']:
            number = item['itemId']
            if number in VISUAL_HOLDS:
                held.append({**item, 'reason': VISUAL_HOLDS[number]})
                continue
            if number not in offers or set(item['paths']) & packed:
                raise ValueError(f'{number}: the registered loose cap or its shop link differs')
            initial, provenance = FOLLOW['cap_art'](number, icons[number])
            views, projection = ART['directions'](number, initial[3])
            staged = []
            try:
                for action, path in zip(('stand', 'walk'), item['paths'], strict=True):
                    raw = archive.read(prefix + path)
                    staged.append((action, path, raw, BASE['fit'](number, raw, action, views, actors, order, samples)))
            except ValueError as error:
                held.append({**item, 'reason': str(error)})
                continue
            folder = HERE / str(number)
            orientations = [IO['png_write'](folder / f'view-{direction}.png', art, check)
                            for direction, art in zip('enws', views, strict=True)]
            actions = {}
            for action, path, raw, verified in staged:
                compiled, geometry_metadata, pictures, registration, readings, composite = verified
                part = folder / action
                contact = IO['png_write'](part / 'native-contact.png', composite, check)
                outputs = [{'index': i, **IO['png_write'](part / f'{i:02}.png', art, check)}
                           for i, art in enumerate(pictures)]
                pin = {'nativePath': path, 'sourceLoose': True, 'sourcePacked': False, 'sourceSha256': IO['digest'](raw)}
                items.append({**pin, **IO['write'](part / Path(path).name, compiled, check), 'frames': outputs})
                sources.append({**pin, 'metadata': geometry_metadata})
                originals[path] = raw
                actions[action] = {'nativePath': path, 'frames': geometry_metadata['frameCount'], 'contact': contact,
                                   'registration': registration, 'faceAndHair': readings}
            accepted.append({**item, **provenance, 'projection': projection, 'views': orientations,
                             'actionProof': actions, 'commodityRoutes': offers[number]})
    evidence = IO['json_write'](HERE / 'render-evidence.json', {
        'selection': selection, 'accepted': accepted, 'held': held, 'faceAndHairActorSources': active_masks,
        'sourceCommoditySha256': IO['digest'](shop), 'nativeRuntimeVerified': False}, check)
    overlay = HERE / 'overlay'
    contract = IO['json_write'](overlay / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': sources}, check)
    manifest = overlay / 'manifest.json'
    manifest_info = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
        'sourceContract': contract, 'renderEvidence': evidence, 'nativeRuntimeVerified': False}, check)
    print(f'{len(accepted)} original caps, {len(items)} native motion resources, {sum(len(row["frames"]) for row in items)} cels')
    for row in held:
        print(row['itemId'], row['reason'])
    return manifest, manifest_info, originals, items


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--client-root', type=Path)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    args = cli.parse_args()
    review = build(args.client_root, args.check)
    if not review[-1]:
        cli.exit(1, 'No cap met the native fitting criteria.\n')
    if args.fixture:
        CAP['exercise'](*review, args.check)


if __name__ == '__main__':
    main()
