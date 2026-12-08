"""Fit original directional masks and helmets to the native stand and walk registry."""

import argparse
from pathlib import Path, PureWindowsPath
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
PREVIOUS = runpy.run_path(str(PILOT / 'spring-native-caps-direction-final-candidates-v1/prepare.py'))
PAINTER = runpy.run_path(str(HERE / 'paint_views.py'))
HEAD, FOLLOW, CAP, IO, READER, WARDROBE, SHOP = (
    PREVIOUS[k] for k in ('HEAD', 'FOLLOW', 'CAP', 'IO', 'READER', 'WARDROBE', 'SHOP'))
ITEMS = tuple(PAINTER['PAINT'])
EXCLUDED = {
    '16fb1ee80': (27, 29, 177, 201, 205, 207, 244, 246, 341, 342, 392, 504),
    'a32a0b672': (602, 610, 611, 629),
    'f204615a1': (395, 452, 463, 464),
    '6987d6eb0': (140, 142, 143, 145),
    'paintedCapsFirst': (240, 241, 546, 606, 620),
    'paintedCapsSecond': (247, 248, 356, 377, 470, 600, 605, 621, 532),
}
VISUAL_HOLDS = {}


def prepare_routes(inventory, icons, archive, client):
    items = {row['item_id']: row for row in inventory['items'] if row['category'] == 'cap'}
    skip = set().union(*EXCLUDED.values())
    existing = set()
    for folder in PILOT.iterdir():
        if not folder.is_dir() or folder == HERE or not any(s in folder.name for s in ('cap', 'head', 'wearable', 'wardrobe')):
            continue
        for manifest in folder.rglob('manifest.json'):
            existing.update(row['nativePath'].casefold() for row in IO['read'](manifest).get('items', [])
                            if isinstance(row, dict) and 'nativePath' in row)
    routes = []
    for item in ITEMS:
        info, icon = items[item], icons[item]
        number = info['resource_id']
        paths = FOLLOW['world_paths'](info)
        if number in skip or any(path.casefold() in existing for path in paths):
            raise ValueError(f'{item}: another batch owns a native bank')
        if paths != [f'object/cap/cap{number}_{action}.img' for action in ('stand', 'walk')]:
            raise ValueError(f'{item}: inventory links different world banks')
        if client and (IO['digest']((client / icon['nativePath']).read_bytes()) != icon['sha256']
                       or any((client / path).read_bytes() != archive.read(HEAD['PREFIX'] + path) for path in paths)):
            raise ValueError(f'{item}: original inventory pixels or stock native banks do not match the client')
        reference, _ = FOLLOW['art_records'](icon)
        routes.append({'itemId': item, 'resourceId': number, 'name': info['name'], 'paths': paths,
                       'inventoryArt': reference, 'inventoryPath': icon['nativePath'],
                       'inventorySha256': icon['sha256']})
    return {'catalogCount': 447, 'acceptedPairCountAtSelection': 405, 'fixedOriginalPairCount': 42,
            'excludedNativeResourceIds': EXCLUDED, 'items': routes}


def build(client, check):
    catalog = IO['read'](HEAD['CATALOG'])
    geometry = IO['read'](CAP['REGISTER'])
    masks = PREVIOUS['actor_sources'](geometry['actorLayers'], client)
    actors = WARDROBE['load_actors'](geometry['actorLayers'])
    samples = CAP['fixed_actor_samples'](actors)
    layer_order = geometry['registration']['layerOrders']
    icons = FOLLOW['icon_records']()
    outputs, contracts, originals, accepted, held = [], [], {}, [], []
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']: catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: geometry['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: geometry['compiledLayerSha256'],
                prefix + 'Client.exe': geometry['clientExeSha256']}
        if any(IO['digest'](archive.read(name)) != digest for name, digest in pins.items()):
            raise ValueError('The fixed catalog or renderer no longer matches its receipt')
        if client and any(IO['digest']((client / name.removeprefix(prefix)).read_bytes()) != digest
                          for name, digest in pins.items() if name.startswith(prefix) and name != catalog['sourceMember']):
            raise ValueError('The designated client layer resolver differs from the fixed server build')
        index = archive.read(prefix + 'data/object.idx')
        size = archive.getinfo(prefix + 'data/object.pkg').file_size
        packed = {PureWindowsPath(row['path']).as_posix().casefold() for row in READER.parse_index(index, size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        catalog_offers, _ = SHOP['shop_routes'](shop)
        route_plan = prepare_routes(catalog, icons, archive, client)
        plan = IO['json_write'](HERE / 'selection.json', route_plan, check)
        for item in route_plan['items']:
            number = item['itemId']
            if number in VISUAL_HOLDS:
                held.append({**item, 'reason': VISUAL_HOLDS[number]})
                continue
            if set(item['paths']) & packed or number not in catalog_offers:
                raise ValueError(f'{number}: expected loose bank or actual shop offer changed')
            original_views, references = FOLLOW['cap_art'](number, icons[number])
            views, projection = PAINTER['directions'](number, original_views[3])
            ready = []
            try:
                for action, path in zip(('stand', 'walk'), item['paths'], strict=True):
                    native = archive.read(prefix + path)
                    ready.append((action, path, native, PREVIOUS['fit'](
                        number, native, action, views, actors, layer_order, samples)))
            except ValueError as error:
                held.append({**item, 'reason': str(error)})
                continue
            base = HERE / str(number)
            evidence = [IO['png_write'](base / f'view-{direction}.png', frame, check)
                        for direction, frame in zip('enws', views, strict=True)]
            pose = {}
            for action, path, fixed, result in ready:
                image, meta, frames, placement, measurements, view = result
                folder = base / action
                check_image = IO['png_write'](folder / 'native-contact.png', view, check)
                frame_files = [{'index': i, **IO['png_write'](folder / f'{i:02}.png', cel, check)}
                               for i, cel in enumerate(frames)]
                pin = {'nativePath': path, 'sourceLoose': True, 'sourcePacked': False,
                       'sourceSha256': IO['digest'](fixed)}
                outputs.append({**pin, **IO['write'](folder / Path(path).name, image, check), 'frames': frame_files})
                contracts.append({**pin, 'metadata': meta})
                originals[path] = fixed
                pose[action] = {'nativePath': path, 'frames': meta['frameCount'], 'contact': check_image,
                                'fit': placement, 'faceAndHair': measurements}
            accepted.append({**item, **references, 'artProjection': projection, 'views': evidence,
                             'actionProof': pose, 'commodityRoutes': catalog_offers[number]})
    coverage = IO['json_write'](HERE / 'render-evidence.json', {
        'selection': plan, 'faceAndHairActorSources': masks, 'accepted': accepted, 'held': held,
        'sourceCommoditySha256': IO['digest'](shop), 'nativeRuntimeVerified': False}, check)
    target = HERE / 'overlay'
    contract = IO['json_write'](target / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': contracts}, check)
    manifest = target / 'manifest.json'
    manifest_info = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': outputs,
        'sourceContract': contract, 'renderEvidence': coverage, 'nativeRuntimeVerified': False}, check)
    print(f'{len(accepted)} original masks and hats, {len(outputs)} native banks, {sum(len(row["frames"]) for row in outputs)} frames')
    for item in held:
        print(item['itemId'], item['reason'])
    return manifest, manifest_info, originals, outputs


def main():
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument('--client-root', type=Path)
    command.add_argument('--fixture', action='store_true')
    command.add_argument('--check', action='store_true')
    args = command.parse_args()
    deal = build(args.client_root, args.check)
    if not deal[-1]:
        command.exit(1, 'No original mask met the native fitting criteria.\n')
    if args.fixture:
        CAP['exercise'](*deal, args.check)


if __name__ == '__main__':
    main()
