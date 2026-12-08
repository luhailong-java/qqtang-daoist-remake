"""Fit six separately projected shop caps to their native stand and walk banks."""

import argparse
from pathlib import Path, PureWindowsPath
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
STYLES = runpy.run_path(str(PILOT / 'spring-native-festival-caps-circlets-v1/prepare.py'))
MOUNT, CAP, PIPELINE = (STYLES[key] for key in ('MOUNT', 'CAP', 'PIPELINE'))
HEAD, FOLLOW, IO, CODEC, READER, WARDROBE, SHOP = (PIPELINE[key] for key in
    ('HEAD', 'FOLLOW', 'IO', 'CODEC', 'READER', 'WARDROBE', 'SHOP'))
PAINT = runpy.run_path(str(HERE / 'paint_views.py'))
ITEMS = (1723, 1724, 4199, 4279, 4585, 4634)
AUDIT = {'catalogCaps': 447, 'installedPairs': 371, 'stockPairs': 76, 'mixedPairs': 0,
         'matchingOriginalArtOptionsAfterDeduplication': 54}
VISUAL_HOLDS = {}


def actor_sources(layers, client):
    records = []
    entries = {}
    if client:
        package = (client / 'data/object.pkg').read_bytes()
        index = (client / 'data/object.idx').read_bytes()
        entries = {PureWindowsPath(row['path']).as_posix().casefold(): row
                   for row in READER.parse_index(index, len(package))['entries']}
    for actor, motions in layers.items():
        for action, parts in motions.items():
            for part in ('face', 'hair'):
                reference = parts[part]
                name = f'object/{part}/{Path(reference["file"]).name}'
                if client:
                    loose = client / name
                    live = (loose.read_bytes() if loose.is_file()
                            else READER.unpack_resource(package, entries[name.casefold()])[0])
                    if IO['digest'](live) != reference['sha256']:
                        raise ValueError(f'{actor} {action}: designated {part} differs from the verified mask')
                records.append({'actor': actor, 'action': action, 'nativePath': name, **reference})
    return records


def route_plan(catalog, icons, archive, client):
    lookup = {row['item_id']: row for row in catalog['items'] if row['category'] == 'cap'}
    seen = set()
    for location in PILOT.iterdir():
        if not location.is_dir() or location == HERE or not any(
                text in location.name for text in ('cap', 'wearable', 'wardrobe', 'head')):
            continue
        for manifest in location.rglob('manifest.json'):
            for row in IO['read'](manifest).get('items', []):
                if isinstance(row, dict):
                    seen.add(row.get('nativePath', '').casefold())
    plan = []
    for item in ITEMS:
        row = lookup[item]
        native = FOLLOW['world_paths'](row)
        resource = row['resource_id']
        expected = [f'object/cap/cap{resource}_{action}.img' for action in ('stand', 'walk')]
        if native != expected or any(path.casefold() in seen for path in native):
            raise ValueError(f'{item}: unexpected cap topology or duplicate project artwork')
        icon = icons[item]
        original, _ = FOLLOW['art_records'](icon)
        if client and (IO['digest']((client / icon['nativePath']).read_bytes()) != icon['sha256']
                       or any((client / path).read_bytes() != archive.read(HEAD['PREFIX'] + path) for path in native)):
            raise ValueError(f'{item}: the designated client no longer pairs the verified icon with stock stand and walk')
        plan.append({'itemId': item, 'resourceId': resource, 'name': row['name'], 'paths': native,
                     'originalInventoryArtwork': original, 'installedInventoryPath': icon['nativePath'],
                     'installedInventorySha256': icon['sha256']})
    return {'observedCatalog': AUDIT, 'items': plan}


def fit(item, source, action, views, actors, geometry, samples):
    metadata, _ = CODEC['inspect_native'](source, metadata_only=True)
    if (metadata['declaredCanvas'] != [100, 100] or metadata['directions'] != 4
            or metadata['frameCount'] % 4 or not 1 <= metadata['frameCount'] // 4 <= 6
            or metadata['trailingByteLength']
            or any(row['empty'] or row['pixelMode'] not in (3, 8) for row in metadata['frames'])):
        raise ValueError(f'{item}: unsupported native {action} cap structure')
    original, aliases, mirrors = CAP['repeat_and_mirror'](source, metadata)
    active_samples = {key: value for key, value in samples.items() if key[1] == action}
    records, placements, checks = MOUNT['register'](item, metadata, original, aliases, mirrors, active_samples, views)
    result, new_frames, decoded = CODEC['replace_frames'](source, records)
    if IO['framing'](source, metadata['frames']) != IO['framing'](result, new_frames['frames']):
        raise ValueError(f'{item}: {action} frame windows, metadata or pixel mode changed')
    pictures = [im for _, im in decoded]
    verification = CAP['verify_pixels'](item, pictures, aliases, mirrors, checks)
    if any(old.getchannel('A').getbbox() is not None and im.getchannel('A').getbbox() is None
           for old, im in zip(original, pictures, strict=True)):
        raise ValueError(f'{item}: a native cap pose disappeared')
    stride = metadata['frameCount'] // 4
    view = Image.new('RGBA', (428, 112 * len(actors)), '#293e35')
    label = ImageDraw.Draw(view)
    for row, (name, actions) in enumerate(actors.items()):
        for direction in range(4):
            phase = 2 if action == 'walk' else 0
            index = direction * stride + min(stride - 1, phase)
            tiles = WARDROBE['at_camera'](actions[action], direction, phase, action)
            tiles['cap'] = pictures[index], metadata['frames'][index]['frameOffset']
            tile = Image.new('RGBA', (100, 100), '#46634e')
            for layer in geometry[action][direction]:
                if layer in tiles:
                    picture, offset = tiles[layer]
                    tile.alpha_composite(picture, tuple(offset))
            x, y = direction * 106 + 3, 112 * row
            view.alpha_composite(tile, (x, y + 11))
            label.text((x, y + 1), f'{name} {action} {"ENWS"[direction]}', fill='#f0e1bc')
    return result, metadata, pictures, placements, verification, view


def build(client, check):
    catalog = IO['read'](HEAD['CATALOG'])
    icons = FOLLOW['icon_records']()
    actor_geometry = IO['read'](CAP['REGISTER'])
    masks = actor_sources(actor_geometry['actorLayers'], client)
    actors = WARDROBE['load_actors'](actor_geometry['actorLayers'])
    samples = CAP['fixed_actor_samples'](actors)
    order = actor_geometry['registration']['layerOrders']
    files, contracts, originals, accepted, held = [], [], {}, [], []
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']: catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: actor_geometry['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: actor_geometry['compiledLayerSha256'],
                prefix + 'Client.exe': actor_geometry['clientExeSha256']}
        if any(IO['digest'](archive.read(path)) != pin for path, pin in pins.items()):
            raise ValueError('Fixed catalog, renderer, or cap layer depth changed')
        if client and any(IO['digest']((client / path.removeprefix(prefix)).read_bytes()) != pin
                          for path, pin in pins.items() if path.startswith(prefix) and path != catalog['sourceMember']):
            raise ValueError('The designated client layer resolver differs from the verified renderer')
        package_member = archive.getinfo(prefix + 'data/object.pkg')
        packed = {PureWindowsPath(row['path']).as_posix().casefold() for row in READER.parse_index(
            archive.read(prefix + 'data/object.idx'), package_member.file_size)['entries']}
        commodity = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](commodity)
        plan = route_plan(catalog, icons, archive, client)
        selection = IO['json_write'](HERE / 'selection.json', plan, check)
        for row in plan['items']:
            item = row['itemId']
            if item in VISUAL_HOLDS:
                held.append({**row, 'reason': VISUAL_HOLDS[item]})
                continue
            if item not in offers or set(row['paths']) & packed:
                raise ValueError(f'{item}: verified loose slot or actual shop offer changed')
            base, proof = FOLLOW['cap_art'](item, icons[item])
            views, projection = PAINT['directions'](item, base[3])
            rendered = []
            try:
                for action, path in zip(('stand', 'walk'), row['paths'], strict=True):
                    original = archive.read(prefix + path)
                    rendered.append((action, path, original,
                                     fit(item, original, action, views, actors, order, samples)))
            except ValueError as error:
                held.append({**row, 'reason': str(error)})
                continue
            output = HERE / str(item)
            view_files = [IO['png_write'](output / f'view-{direction}.png', cel, check)
                          for direction, cel in zip('enws', views, strict=True)]
            poses = {}
            for action, path, original, result in rendered:
                native, metadata, frames, placements, verification, panel = result
                folder = output / action
                contact = IO['png_write'](folder / 'native-contact.png', panel, check)
                photos = [{'index': i, **IO['png_write'](folder / f'{i:02}.png', image, check)}
                          for i, image in enumerate(frames)]
                common = {'nativePath': path, 'sourceLoose': True, 'sourcePacked': False, 'sourceSha256': IO['digest'](original)}
                files.append({**common, **IO['write'](folder / Path(path).name, native, check), 'frames': photos})
                contracts.append({**common, 'metadata': metadata})
                originals[path] = original
                poses[action] = {'nativePath': path, 'frames': metadata['frameCount'], 'contact': contact,
                                 'registration': placements, 'faceAndHair': verification}
            accepted.append({**row, **proof, 'authoredProjection': projection, 'fourViews': view_files,
                             'actionProof': poses, 'commodityRoutes': offers[item]})
    evidence = IO['json_write'](HERE / 'render-evidence.json', {
        'selection': selection, 'faceAndHairActorSources': masks, 'accepted': accepted, 'held': held,
        'nativeRuntimeVerified': False,
        'sourceShopSha256': IO['digest'](commodity)}, check)
    overlay = HERE / 'overlay'
    contract = IO['json_write'](overlay / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': contracts}, check)
    manifest = overlay / 'manifest.json'
    witness = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': files,
                            'sourceContract': contract, 'renderEvidence': evidence, 'nativeRuntimeVerified': False}, check)
    print(f'{len(accepted)} native hats, {len(files)} stand and walk resources, {sum(len(row["frames"]) for row in files)} occupied frames')
    for waiting in held:
        print(waiting['itemId'], waiting['reason'])
    return manifest, witness, originals, files


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--client-root', type=Path)
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result = build(args.client_root, args.check)
    if not result[-1]:
        cli.exit(1, 'No original cap candidates qualified.\n')
    if args.fixture:
        CAP['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
