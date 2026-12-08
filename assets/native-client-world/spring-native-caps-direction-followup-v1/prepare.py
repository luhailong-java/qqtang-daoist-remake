"""Fit a second batch of project-owned mascot hats to actual native stand and walk frames."""

import argparse
from pathlib import Path, PureWindowsPath
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
PREVIOUS = runpy.run_path(str(PILOT / 'spring-native-caps-direction-final-candidates-v1/prepare.py'))
ART = runpy.run_path(str(HERE / 'paint_views.py'))
HEAD, FOLLOW, IO, READER, WARDROBE, CAP, SHOP = (PREVIOUS[k] for k in
    ('HEAD', 'FOLLOW', 'IO', 'READER', 'WARDROBE', 'CAP', 'SHOP'))
ITEMS = (1730, 1731, 2332, 2472, 3613, 4494, 4584, 4635)
EXCLUDED = {
    '16fb1ee80': (27, 29, 177, 201, 205, 207, 244, 246, 341, 342, 392, 504),
    'a32a0b672': (602, 610, 611, 629),
    'f204615a1': (395, 452, 463, 464),
    'previousCandidates': (240, 241, 546, 606, 620),
}
VISUAL_HOLDS = {}


def selection(catalog, icons, archive, client, group):
    lookup = {row['item_id']: row for row in catalog['items'] if row['category'] == 'cap'}
    excluded = {x for choices in EXCLUDED.values() for x in choices}
    used_paths = set()
    for folder in PILOT.iterdir():
        if folder == HERE or not folder.is_dir() or not any(key in folder.name for key in ('head', 'wearable', 'wardrobe', 'cap')):
            continue
        for report in folder.rglob('manifest.json'):
            used_paths.update(row['nativePath'].casefold() for row in IO['read'](report).get('items', [])
                              if isinstance(row, dict) and 'nativePath' in row)
    result = []
    for item in group:
        row, icon = lookup[item], icons[item]
        resource = row['resource_id']
        paths = FOLLOW['world_paths'](row)
        if resource in excluded or any(path.casefold() in used_paths for path in paths):
            raise ValueError(f'{item}: matching native cap art already exists in another batch')
        if paths != [f'object/cap/cap{resource}_{action}.img' for action in ('stand', 'walk')]:
            raise ValueError(f'{item}: the registered native stand and walk paths differ')
        if client and (IO['digest']((client / icon['nativePath']).read_bytes()) != icon['sha256']
                       or any((client / path).read_bytes() != archive.read(HEAD['PREFIX'] + path) for path in paths)):
            raise ValueError(f'{item}: designated client icon or native banks differ from the verified start')
        painting, _ = FOLLOW['art_records'](icon)
        result.append({'itemId': item, 'resourceId': resource, 'name': row['name'], 'paths': paths,
                       'inventoryArtwork': painting, 'inventoryPath': icon['nativePath'], 'inventorySha256': icon['sha256']})
    return {'catalogCount': 447, 'observedInstalledPairs': 396, 'observedOriginalPairs': 51,
            'excludeNativeResourceIds': EXCLUDED, 'items': result}


def build(client, check, group=ITEMS, location_root=HERE, purpose=__doc__):
    catalog = IO['read'](HEAD['CATALOG'])
    icons = FOLLOW['icon_records']()
    geometry = IO['read'](CAP['REGISTER'])
    masks = PREVIOUS['actor_sources'](geometry['actorLayers'], client)
    actors = WARDROBE['load_actors'](geometry['actorLayers'])
    samples = CAP['fixed_actor_samples'](actors)
    location = geometry['registration']['layerOrders']
    files, contracts, originals, accepted, held = [], [], {}, [], []
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']: catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: geometry['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: geometry['compiledLayerSha256'],
                prefix + 'Client.exe': geometry['clientExeSha256']}
        if any(IO['digest'](archive.read(name)) != sha for name, sha in pins.items()):
            raise ValueError('Pinned catalog or native drawing order differs')
        if client and any(IO['digest']((client / name.removeprefix(prefix)).read_bytes()) != sha
                          for name, sha in pins.items() if name.startswith(prefix) and name != catalog['sourceMember']):
            raise ValueError('The designated client renderer differs from the fixed source')
        packed = {PureWindowsPath(row['path']).as_posix().casefold() for row in READER.parse_index(
            archive.read(prefix + 'data/object.idx'), archive.getinfo(prefix + 'data/object.pkg').file_size)['entries']}
        commodity = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](commodity)
        plan = selection(catalog, icons, archive, client, group)
        pinned = IO['json_write'](location_root / 'selection.json', plan, check)
        for row in plan['items']:
            item = row['itemId']
            if item in VISUAL_HOLDS:
                held.append({**row, 'reason': VISUAL_HOLDS[item]})
                continue
            if item not in offers or set(row['paths']) & packed:
                raise ValueError(f'{item}: expected loose item or native shop offer changed')
            initial, proof = FOLLOW['cap_art'](item, icons[item])
            art, projection = ART['directions'](item, initial[3])
            actions = []
            try:
                for action, path in zip(('stand', 'walk'), row['paths'], strict=True):
                    source = archive.read(prefix + path)
                    result = PREVIOUS['fit'](item, source, action, art, actors, location, samples)
                    actions.append((action, path, source, result))
            except ValueError as error:
                held.append({**row, 'reason': str(error)})
                continue
            output = location_root / str(item)
            directions = [IO['png_write'](output / f'view-{direction}.png', image, check)
                          for direction, image in zip('enws', art, strict=True)]
            pose = {}
            for action, path, source, result in actions:
                data, metadata, images, placements, measured, preview = result
                part = output / action
                contact = IO['png_write'](part / 'native-contact.png', preview, check)
                frames = [{'index': i, **IO['png_write'](part / f'{i:02}.png', image, check)}
                          for i, image in enumerate(images)]
                context = {'nativePath': path, 'sourceLoose': True, 'sourcePacked': False,
                           'sourceSha256': IO['digest'](source)}
                files.append({**context, **IO['write'](part / Path(path).name, data, check), 'frames': frames})
                contracts.append({**context, 'metadata': metadata})
                originals[path] = source
                pose[action] = {'nativePath': path, 'frames': metadata['frameCount'], 'contact': contact,
                                'registration': placements, 'faceAndHair': measured}
            accepted.append({**row, **proof, 'projection': projection, 'views': directions, 'actionProof': pose,
                             'commodityRoutes': offers[item]})
    render = IO['json_write'](location_root / 'render-evidence.json', {
        'selection': pinned, 'sourceShopSha256': IO['digest'](commodity), 'faceAndHairActorSources': masks,
        'accepted': accepted, 'held': held, 'nativeRuntimeVerified': False}, check)
    folder = location_root / 'overlay'
    contract = IO['json_write'](folder / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': contracts}, check)
    manifest = folder / 'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': purpose, 'sourceContract': contract,
                              'renderEvidence': render, 'items': files, 'nativeRuntimeVerified': False}, check)
    print(f'{len(accepted)} original caps, {len(files)} native banks, {sum(len(x["frames"]) for x in files)} occupied frames')
    for item in held:
        print(item['itemId'], item['reason'])
    return manifest, record, originals, files


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--client-root', type=Path)
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--crown-only', action='store_true')
    args = cli.parse_args()
    release = (build(args.client_root, args.check, (4199,), HERE / 'crown4199',
                     'Fit the separate open rear projection of the original 4199 diadem.')
               if args.crown_only else build(args.client_root, args.check))
    if not release[-1]:
        cli.exit(1, 'No cap met the native fitting criteria.\n')
    if args.fixture:
        CAP['exercise'](*release, args.check)


if __name__ == '__main__':
    main()
