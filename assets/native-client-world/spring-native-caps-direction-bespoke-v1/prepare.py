"""Fit the next original headpieces to their independent native stand and walk banks."""

import argparse
from pathlib import Path, PureWindowsPath
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
WORLD = HERE.parent
BASE = runpy.run_path(str(WORLD / 'spring-native-caps-direction-final-candidates-v1/prepare.py'))
ART = runpy.run_path(str(HERE / 'paint_views.py'))
HEAD, FOLLOW, CAP, IO, READER, WARDROBE, SHOP = (BASE[name] for name in
    ('HEAD', 'FOLLOW', 'CAP', 'IO', 'READER', 'WARDROBE', 'SHOP'))
ITEMS = tuple(ART['PAINT'])
MASCOT_EXCLUSION = (345, 360, 447, 465, 470, 512)
VISUAL_HOLDS = {}


def candidates(catalog, icons, archive, client):
    registry = {row['item_id']: row for row in catalog['items'] if row['category'] == 'cap'}
    reserved = set()
    for folder in WORLD.iterdir():
        if folder == HERE or not folder.is_dir() or not any(
                word in folder.name for word in ('cap', 'head', 'wearable', 'wardrobe')):
            continue
        for manifest in folder.rglob('manifest.json'):
            reserved.update(row['nativePath'].casefold() for row in IO['read'](manifest).get('items', [])
                            if isinstance(row, dict) and 'nativePath' in row)
    result = []
    for number in ITEMS:
        row, icon = registry[number], icons[number]
        resource = row['resource_id']
        routes = FOLLOW['world_paths'](row)
        if resource in MASCOT_EXCLUSION or any(path.casefold() in reserved for path in routes):
            raise ValueError(f'{number}: overlapping cap release or prepared artifact')
        if routes != [f'object/cap/cap{resource}_{action}.img' for action in ('stand', 'walk')]:
            raise ValueError(f'{number}: expected two native cap trajectories')
        if client and (IO['digest']((client / icon['nativePath']).read_bytes()) != icon['sha256']
                       or any((client / path).read_bytes() != archive.read(HEAD['PREFIX'] + path) for path in routes)):
            raise ValueError(f'{number}: the original project inventory icon or the direct fixed native slots differ')
        source, _ = FOLLOW['art_records'](icon)
        result.append({'itemId': number, 'resourceId': resource, 'name': row['name'], 'paths': routes,
                       'originalInventoryArtwork': source, 'inventorySha256': icon['sha256'],
                       'inventoryNativePath': icon['nativePath']})
    return {'fixedCatalogCount': 447, 'installedPairsAtSelection': 417, 'originalPairsAtSelection': 30,
            'excludedMascotCommit': '32e7252b7', 'excludedMascotResources': MASCOT_EXCLUSION, 'items': result}


def build(client, check):
    catalog = IO['read'](HEAD['CATALOG'])
    icons = FOLLOW['icon_records']()
    geometry = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](geometry['actorLayers'])
    registered = BASE['actor_sources'](geometry['actorLayers'], client)
    samples = CAP['fixed_actor_samples'](actors)
    order = geometry['registration']['layerOrders']
    files, contracts, originals, accepted, held = [], [], {}, [], []
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']: catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: geometry['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: geometry['compiledLayerSha256'],
                prefix + 'Client.exe': geometry['clientExeSha256']}
        if any(IO['digest'](archive.read(name)) != sha for name, sha in pins.items()):
            raise ValueError('The fixed catalog or native actor layer ordering changed')
        if client and any(IO['digest']((client / path.removeprefix(prefix)).read_bytes()) != sha
                          for path, sha in pins.items() if path.startswith(prefix) and path != catalog['sourceMember']):
            raise ValueError('The designated actor layer resolver differs')
        index = archive.read(prefix + 'data/object.idx')
        packed = {PureWindowsPath(row['path']).as_posix().casefold() for row in
                  READER.parse_index(index, archive.getinfo(prefix + 'data/object.pkg').file_size)['entries']}
        commodity = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](commodity)
        capture = candidates(catalog, icons, archive, client)
        selection = IO['json_write'](HERE / 'selection.json', capture, check)
        for item in capture['items']:
            number = item['itemId']
            if number in VISUAL_HOLDS:
                held.append({**item, 'reason': VISUAL_HOLDS[number]})
                continue
            if number not in offers or set(item['paths']) & packed:
                raise ValueError(f'{number}: real shop link or loose runtime path differs')
            initial, proof = FOLLOW['cap_art'](number, icons[number])
            views, drawing = ART['directions'](number, initial[3])
            banks = []
            try:
                for action, path in zip(('stand', 'walk'), item['paths'], strict=True):
                    stock = archive.read(prefix + path)
                    banks.append((action, path, stock, BASE['fit'](number, stock, action, views, actors, order, samples)))
            except ValueError as error:
                held.append({**item, 'reason': str(error)})
                continue
            out = HERE / str(number)
            view_files = [IO['png_write'](out / f'view-{heading}.png', image, check)
                          for heading, image in zip('enws', views, strict=True)]
            poses = {}
            for action, path, stock, found in banks:
                output, metadata, frame_images, fits, measurements, panel = found
                folder = out / action
                contact = IO['png_write'](folder / 'native-contact.png', panel, check)
                png_files = [{'index': i, **IO['png_write'](folder / f'{i:02}.png', art, check)}
                             for i, art in enumerate(frame_images)]
                source = {'nativePath': path, 'sourceSha256': IO['digest'](stock), 'sourceLoose': True,
                          'sourcePacked': False}
                files.append({**source, **IO['write'](folder / Path(path).name, output, check), 'frames': png_files})
                contracts.append({**source, 'metadata': metadata})
                originals[path] = stock
                poses[action] = {'nativePath': path, 'frames': metadata['frameCount'], 'contact': contact,
                                 'fit': fits, 'faceAndHair': measurements}
            accepted.append({**item, **proof, 'projection': drawing, 'views': view_files, 'actionProof': poses,
                             'commodityRoutes': offers[number]})
    evidence = IO['json_write'](HERE / 'render-evidence.json', {
        'selection': selection, 'faceAndHairActorSources': registered, 'accepted': accepted, 'held': held,
        'sourceShopSha256': IO['digest'](commodity), 'nativeRuntimeVerified': False}, check)
    overlay = HERE / 'overlay'
    contract = IO['json_write'](overlay / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': contracts}, check)
    manifest = overlay / 'manifest.json'
    marked = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': files,
        'sourceContract': contract, 'renderEvidence': evidence, 'nativeRuntimeVerified': False}, check)
    print(f'{len(accepted)} original cap designs, {len(files)} motion banks, {sum(len(row["frames"]) for row in files)} positions')
    for item in held:
        print(item['itemId'], item['reason'])
    return manifest, marked, originals, files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    product = build(args.client_root, args.check)
    if not product[-1]:
        parser.exit(1, 'No cap passed original pose fitting.\n')
    if args.fixture:
        CAP['exercise'](*product, args.check)


if __name__ == '__main__':
    main()
