"""Install original caps with different native standing and walking banks."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
STYLES = runpy.run_path(str(HERE.parent / 'spring-native-festival-caps-circlets-v1/prepare.py'))
PIPELINE, CAP, MOUNT = (STYLES[key] for key in ('PIPELINE', 'CAP', 'MOUNT'))
HEAD, FOLLOW, IO, CODEC, READER, WARDROBE, SHOP = (
    PIPELINE[key] for key in ('HEAD', 'FOLLOW', 'IO', 'CODEC', 'READER', 'WARDROBE', 'SHOP'))
ITEMS = {4496: (602, 4), 4553: (610, 4), 4554: (611, 4), 4681: (629, 16)}


def select(readback, icons):
    actual = {row['nativePath'].casefold(): row['installedSha256'] for row in IO['read'](readback)['resources']}
    selected = []
    for item, (resource, stills) in ITEMS.items():
        icon = icons[item]
        routes = [f'object/cap/cap{resource}_{action}.img' for action in ('stand', 'walk')]
        if actual.get(icon['nativePath'].casefold()) != icon['sha256'] or any(route in actual for route in routes):
            raise ValueError(f'{item}: cap icon or verified world path changed')
        selected.append({'itemId': item, 'resourceId': resource, 'nativePaths': routes,
                         'standFrames': stills, 'exactInventorySha256': icon['sha256']})
    return {'baseline': IO['record'](readback.resolve()), 'items': selected}


def paint_bank(source, item, action, count, actors, samples, views, order):
    metadata, _ = CODEC['inspect_native'](source, metadata_only=True)
    if (metadata['declaredCanvas'] != [100, 100] or metadata['frameCount'] != count
        or metadata['directions'] != 4 or metadata['trailingByteLength']
        or any(row['empty'] or row['pixelMode'] != 8 for row in metadata['frames'])):
        raise ValueError(f'{item}: original {action} layout differs')
    old, repeats, mirrors = CAP['repeat_and_mirror'](source, metadata)
    active_samples = {key: value for key, value in samples.items() if key[1] == action}
    new, fits, check = MOUNT['register'](item, metadata, old, repeats, mirrors, active_samples, views)
    output, decoded, pngs = CODEC['replace_frames'](source, new)
    if IO['framing'](source, metadata['frames']) != IO['framing'](output, decoded['frames']):
        raise ValueError(f'{item}: native {action} frame framing changed')
    pictures = [image for _, image in pngs]
    verification = CAP['verify_pixels'](item, pictures, repeats, mirrors, check)
    preview = CAP['native_preview'](item, pictures, metadata['frames'], metadata, actors, order)
    return output, metadata, pictures, fits, verification, preview


def build(readback, check):
    inventory = IO['read'](HEAD['CATALOG'])
    registry = {row['item_id']: row for row in inventory['items']}
    icons = FOLLOW['icon_records']()
    layers = IO['read'](CAP['REGISTER'])
    actors = WARDROBE['load_actors'](layers['actorLayers'])
    samples = CAP['fixed_actor_samples'](actors)
    selection = HERE/'selection.json'
    selected = select(readback, icons) if readback else IO['read'](selection)
    pinned = IO['json_write'](selection, selected, check)
    items, originals, contracts, done, held = [], {}, [], [], []
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {inventory['sourceMember']: inventory['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: layers['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: layers['compiledLayerSha256']}
        if any(IO['digest'](archive.read(path)) != digest for path, digest in pins.items()):
            raise ValueError('Fixed registry or draw order differs')
        packed = {row['path'].replace('\\', '/').casefold() for row in READER.parse_index(
            archive.read(prefix+'data/object.idx'), archive.getinfo(prefix+'data/object.pkg').file_size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](shop)
        for record in selected['items']:
            item, paths = record['itemId'], record['nativePaths']
            current = registry[item]
            if (current['resource_id'] != record['resourceId'] or current['category'] != 'cap'
                or not set(paths) <= set(current['installed_files']) or any(path in packed for path in paths)
                or item not in offers or record['exactInventorySha256'] != icons[item]['sha256']):
                raise ValueError(f'{item}: native item or icon contract changed')
            art, evidence = STYLES['artwork'](item, icons[item])
            ready = []
            try:
                for path, action, count in zip(paths, ('stand', 'walk'), (record['standFrames'], 24), strict=True):
                    source = archive.read(prefix + path)
                    result = paint_bank(source, item, action, count, actors, samples, art, layers['registration']['layerOrders'])
                    ready.append((path, action, source, result))
            except ValueError as err:
                held.append({'itemId': item, 'reason': str(err)})
                continue
            motions = {}
            for path, action, source, result in ready:
                raw, metadata, pictures, fits, tests, preview = result
                folder = HERE / str(item) / action
                source_pin = {'nativePath': path, 'sourcePacked': False, 'sourceLoose': True, 'sourceSha256': IO['digest'](source)}
                frames = [{'index': i, **IO['png_write'](folder / f'{i:02}.png', im, check)} for i, im in enumerate(pictures)]
                motions[action] = {'nativePath': path, 'poses': fits, 'fit': tests,
                                   'contact': IO['png_write'](folder / 'contact.png', preview, check)}
                originals[path] = source
                contracts.append({**source_pin, 'metadata': metadata})
                items.append({**source_pin, **IO['write'](folder / Path(path).name, raw, check), 'frames': frames})
            done.append({'itemId': item, 'actions': motions, **evidence})
    render = IO['json_write'](HERE/'render-evidence.json', {'selection': pinned, 'accepted': done, 'held': held,
                        'nativeRuntimeVerified': False, 'shopConfigSha256': IO['digest'](shop)}, check)
    manifest = HERE/'overlay/manifest.json'
    contract = IO['json_write'](manifest.parent/'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': inventory['sourceArchiveSha256'], 'items': contracts}, check)
    reference = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': contract,
                                           'renderEvidence': render, 'items': items}, check)
    print(len(done), 'caps,', len(items), 'separate native banks')
    for row in held:
        print(row['itemId'], row['reason'])
    return manifest, reference, originals, items


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    product = build(args.from_readback, args.check)
    if not product[3]:
        parser.exit(1, 'No separately registered caps passed.\n')
    if args.fixture:
        CAP['exercise'](*product, args.check)
