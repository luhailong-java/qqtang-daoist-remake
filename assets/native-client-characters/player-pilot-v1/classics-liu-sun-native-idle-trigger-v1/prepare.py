"""Register Liu Bei's and Sun Erniang's ordinary wait and trigger art."""

import argparse
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
PIPELINE = runpy.run_path(str(HERE.parent / 'classics-song-zhuge-native-idle-trigger-v1/prepare.py'))
ROOT, QUEEN, SONG, WIN, IO, NATIVE, READER, FIXTURE, SOURCE = (
    PIPELINE[key] for key in ('ROOT', 'QUEEN', 'SONG', 'WIN', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'SOURCE')
)
REGISTRATION = HERE / 'source-registration.json'
DELIVERIES = {
    'liu-trigger': ('13-trigger', 'liu-bei', (4, 3)),
    'liu-wait': ('13-wait', 'liu-bei', (3, 2)),
    'sun-trigger': ('14-trigger', 'sun-er-niang', (4, 3)),
    'sun-wait': ('14-wait', 'sun-er-niang', (3, 2)),
}


def sun_trigger_poses(folder, master):
    source = folder / master
    proof = IO['read'](folder / (master + '.generation.json'))
    cuts = IO['read'](folder / 'grid-registration.json')
    if IO['record'](source)['sha256'] != proof['sha256'] or cuts['sourceSha256'] != proof['sha256']:
        raise ValueError('Sun Erniang atlas or grid registration changed')
    if len(proof['references']) != 3:
        raise ValueError('Sun Erniang atlas requires all three actual references')
    for record in [proof['prompt'], proof['submission'], proof['returnedMetadata'], *proof['references']]:
        if IO['record'](ROOT / record['file'])['sha256'] != record['sha256']:
            raise ValueError(f'Generation inputs changed: {record["file"]}')
    with Image.open(source) as sheet:
        cols, rows = cuts['xCuts'], cuts['yCuts']
        if (sheet.mode != 'RGBA' or sheet.size != (cols[-1], rows[-1])
                or sheet.getchannel('A').getextrema()[0] != 0):
            raise ValueError('Sun Erniang atlas has unexpected canvas or alpha')
        for separators, count in ((cols, 5), (rows, 4)):
            if len(separators) != count or separators[0] != 0 or any(
                    second <= first for first, second in zip(separators, separators[1:])):
                raise ValueError('Sun Erniang atlas has unexpected grid separators')
        for y, (top, bottom) in enumerate(zip(rows, rows[1:])):
            for x, (left, right) in enumerate(zip(cols, cols[1:])):
                cell = sheet.crop((left, top, right, bottom))
                alpha = cell.getchannel('A')
                bounds = alpha.point(lambda a: 255 if a >= 72 else 0).getbbox()
                if not bounds:
                    raise ValueError(f'Missing artwork in cell {(x, y)}')
                l, t, r, b = bounds
                minimum_top = 2
                if (x, y) == (3, 0):
                    # The top antialias fringe is below the retained silhouette threshold.
                    if alpha.crop((0, 0, cell.width, 1)).getextrema()[1] > 47:
                        raise ValueError('The early hop bun may have been clipped')
                    minimum_top = 1
                if min(l, cell.width - r, cell.height - b) < 2 or t < minimum_top:
                    raise ValueError(f'Artwork crosses transparent cell {(x, y)}')
                art = cell.crop(bounds)
                art.putalpha(alpha.crop(bounds).point(lambda a: a if a >= 14 else 0))
                if art.getchannel('A').point(lambda a: 255 if a >= 72 else 0).histogram()[255] < .30 * art.width * art.height:
                    raise ValueError(f'Incomplete silhouette in cell {(x, y)}')
                yield art, (left + l, top + t, left + r, top + b)


def register_frames(action, stock, spec, folder, grid, master):
    metadata, _ = NATIVE['inspect_native'](stock, metadata_only=True)
    origin = metadata['frames']
    windows = [[*row['frameOffset'], row['width'], row['height'], row['pixelMode']] for row in origin]
    repeats = spec['repeats']
    if (IO['digest'](stock) != spec['sha'] or metadata['directions'] != spec['directions']
            or metadata['declaredCanvas'] != spec['canvas'] or windows != spec['windows']
            or list(QUEEN['repeat_positions'](origin)) != repeats):
        raise ValueError(f'Source frames differ from the fixed registration: {folder.name}')
    art = list(sun_trigger_poses(folder, master) if folder.name == 'sun-trigger'
               else QUEEN['poses'](folder, grid, master))
    images, details = {}, {}
    for row, cell in zip(origin, repeats, strict=True):
        i = row['index']
        drawn, bounds = art[cell]
        original = NATIVE['decode_native_frame'](stock, row)
        images[i], fit = QUEEN['pose_export'](action, drawn, original, i)
        details[i] = {'artCell': cell, 'sourceAlphaBoundsLTRB': bounds, **fit}
    payload, validation, decoded = NATIVE['replace_frames'](stock, images)
    native_frames = validation['frames']
    if (IO['framing'](stock, origin) != IO['framing'](payload, native_frames)
            or list(QUEEN['repeat_positions'](native_frames)) != repeats):
        raise ValueError('The replacement changed non-pixel bytes or repeated positions')
    return payload, metadata, decoded, details


def build(delivery, baseline, expected_hashes, check):
    registration, identity, grid = DELIVERIES[delivery]
    action = registration.split('-')[1]
    spec = IO['read'](REGISTRATION)[registration]
    folder = HERE / delivery
    original_package, original_index, source_rows = FIXTURE['package'](SOURCE)
    source = WIN['index_paths'](source_rows)
    route = PIPELINE['prove_route'](action, identity, spec, original_package, original_index, source)
    path = route['nativePath']
    stock, compressed = READER.unpack_resource(original_package, source[path])
    pkg, idx, active_rows = FIXTURE['package'](baseline)
    hashes = IO['digest'](pkg), IO['digest'](idx)
    if expected_hashes and hashes != expected_hashes:
        raise ValueError('The isolated baseline differs from its combined readback')
    active = WIN['index_paths'](active_rows)
    if READER.unpack_resource(pkg, active[path]) != (stock, compressed):
        raise ValueError(f'The isolated baseline already modifies {path}')
    master = 'master-v2.png' if delivery == 'sun-trigger' else 'master-v1.png'
    payload, metadata, decoded, details = register_frames(action, stock, spec, folder, grid, master)

    frames, stages = [], []
    for row, image in decoded:
        i = row['index']
        stage = Image.new('RGBA', spec['canvas'])
        stage.alpha_composite(image, tuple(row['frameOffset']))
        stages.append(stage)
        alpha = IO['measure'](image)
        bounds = alpha['8']['bounds']
        if not bounds or bounds[3] < image.height - 2 or bounds[3] - bounds[1] < image.height * .74:
            raise ValueError(f'Native silhouette has a weak fit in {path} position {i}')
        frames.append({**IO['png_write'](folder / 'frames' / f'frame-{i:02}.png', image, check),
                       'index': i, 'offsetXY': row['frameOffset'], 'nativeSize': image.size,
                       'decodedAlpha': alpha, **details[i]})
    out = folder / ('stock-overlay' if baseline == SOURCE else 'verified-overlay')
    manifest = out / 'manifest.json'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': hashes[0]}, 'sourceIndex': {'sha256': hashes[1]},
                'items': [{'nativePath': path, 'sourceSha256': spec['sha'], 'sourcePacked': True,
                           'sourceLoose': False, 'sourcePackageEntry': active[path],
                           'sourceCompressedSha256': compressed, 'metadata': metadata}]}
    item = {**IO['write'](folder / Path(path).name, payload, check), 'nativePath': path,
            'sourceSha256': spec['sha'], 'sourcePacked': True, 'sourceLoose': False, 'frames': frames}
    preview_spec = {'canvas': spec['canvas'], 'windows': [win[:4] for win in spec['windows']]}
    grid_registration = folder / 'grid-registration.json'
    extra_proof = {'sourceGrid': IO['record'](grid_registration)} if grid_registration.is_file() else {}
    IO['json_write'](manifest, {'schemaVersion': 1, 'roleId': spec['role'], 'action': action,
                                'sourceRegistration': IO['record'](REGISTRATION),
                                'sourceContract': IO['json_write'](out / 'source-contract.json', contract, check),
                                'route': IO['json_write'](folder / 'routing-evidence.json', route, check),
                                'sourceArtwork': IO['record'](folder / (master + '.generation.json')),
                                'preview': IO['png_write'](folder / 'preview.png', SONG['contact'](stages, preview_spec), check),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': [item], **extra_proof}, check)
    return manifest, contract, len(frames), len(set(spec['repeats']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('delivery', choices=DELIVERIES)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path)
    parser.add_argument('--base-receipt', type=Path)
    args = parser.parse_args()
    if bool(args.base_data) != bool(args.base_receipt):
        parser.error('An alternate package requires its combined receipt')
    baseline = args.base_data.resolve() if args.base_data else SOURCE
    hashes = None
    if args.base_receipt:
        receipt = IO['read'](args.base_receipt)
        hashes = receipt['installedPackageSha256'], receipt['installedIndexSha256']
    manifest, contract, frames, unique = build(args.delivery, baseline, hashes, args.check)
    if args.fixture:
        FIXTURE['fixture'](baseline, manifest, contract, args.check)
    print(f'{args.delivery}: {frames} native positions, {unique} distinct poses ({manifest.parent.name}).')


if __name__ == '__main__':
    main()
