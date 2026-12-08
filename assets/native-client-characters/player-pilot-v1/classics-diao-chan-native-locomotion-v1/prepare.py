"""Register and verify Diao Chan's original native stand and walk artwork."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
XIAO = runpy.run_path(str(HERE.parent / 'classics-xiao-qiao-native-locomotion-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
IO, FIT, NATIVE, READER, GUAN, WALK = (XIAO[key] for key in ('IO', 'FIT', 'NATIVE', 'READER', 'GUAN', 'WALK'))
ROOT, ORIGINAL, PRISTINE, PREFIX = (XIAO[key] for key in ('ROOT', 'ORIGINAL', 'PRISTINE', 'PREFIX'))
ACTIONS, DIRECTIONS = XIAO['ACTIONS'], XIAO['DIRECTIONS']
PARTS = ('hair', 'cap', 'face', 'cloth', 'leg')
SHARED = ('head', 'body', 'foot')
LAYERS = {part: '10201' for part in PARTS} | dict.fromkeys(SHARED, '1')
ROLE_PATH = 'object/player/player2.ini'
ROLE_SHA = 'c36a2633602ee51bd1ba3e5f9f8ec1f5dddab1a8cf842eb2215346248a644325'
MASTER = ROOT / 'assets/characters/classics-masters-v1/diao-chan/master.json'


def asset_path(action, part):
    return f'object/{part}/{part}{LAYERS[part]}_{action}.img'


def capture(client):
    with ZipFile(PRISTINE) as archive:
        members = {name.casefold() for name in archive.namelist()}
        profiles = [name for name in archive.namelist() if GUAN['INI_RE'].fullmatch(name)]
        role_member = PREFIX + ROLE_PATH
        raw = archive.read(role_member)
        ini = GUAN['ini'](raw)
        if IO['digest'](raw) != ROLE_SHA or any(dict(ini[action]) != LAYERS for action in ACTIONS):
            raise ValueError('Diao Chan role registration changed')
        for name in profiles:
            if name == role_member:
                continue
            other = GUAN['ini'](archive.read(name))
            if any(other.get(action, part, fallback='0') == LAYERS[part] for action in ACTIONS for part in PARTS):
                raise ValueError(f'A second profile uses Diao Chan artwork: {name}')
        for path in (ROLE_PATH.removesuffix('.ini') + '.cfg', *(asset_path(action, part) for action in ACTIONS for part in PARTS)):
            if (PREFIX + path).casefold() in members or client and (client / path).exists():
                raise ValueError(f'A different file shadows Diao Chan registration: {path}')
        config_paths = ('object/player/player_z.ini', 'object/player/player_z.cfg')
        registry = {path: archive.read(PREFIX + path) for path in (ROLE_PATH, *config_paths, 'Client.exe')}
        if client and any((client / path).read_bytes() != data for path, data in registry.items()):
            raise ValueError('Active native registry differs from the fixed input')
    layer = GUAN['ini'](registry[config_paths[0]])
    depths = {action: [sorted(LAYERS, key=lambda part: layer.getint(action, f'{part}_z_{direction}'))
                       for direction in DIRECTIONS] for action in ACTIONS}
    artwork = [IO['record'](MASTER), IO['record'](HERE / 'paint.py')]
    master_record = IO['read'](MASTER)['packagedMaster']
    if IO['record'](ROOT / master_record['file']) != master_record:
        raise ValueError('Approved Diao Chan master art changed')
    return {'roleId': 2, 'layers': LAYERS, 'profileCount': len(profiles), 'assetReferences': artwork + [master_record],
            'fixedRegistration': {path: IO['digest'](raw) for path, raw in registry.items()}, 'depthOrder': depths}


def fitted(part, direction, phase, contract, stock):
    painted = PAINT['draw'](part, direction, phase)
    art = painted.crop(painted.getchannel('A').getbbox())
    if part in ('hair', 'cap'):
        left, top, right, bottom = contract['alpha']['8']['bounds']
        drawing = Image.new('RGBA', stock.size)
        fit = art.convert('RGBa').resize((right-left, bottom-top), Image.Resampling.LANCZOS).convert('RGBA')
        drawing.paste(fit, (left, top))
        expanded_edge = drawing.getchannel('A').filter(ImageFilter.MaxFilter(3))
        registered = XIAO['polish_edge'](WALK['budget_alpha'](drawing, stock), drawing, fade=True)
        if part == 'cap':
            registered.putalpha(ImageChops.multiply(registered.getchannel('A'), expanded_edge))
        return registered
    return WALK['register'](art, stock, part, contract, 0.0, part)[0]


def layer_frames(action, part, source, geometry):
    original, _ = NATIVE['inspect_native'](source, metadata_only=True)
    originals = original['frames']
    if (original['directions'], original['declaredCanvas'], original['frameCount']) != (4, [100, 100], ACTIONS[action]):
        raise ValueError(f'Unexpected Diao Chan frame window for {action}/{part}')
    if any(frame['empty'] or frame['pixelMode'] != 3 for frame in originals):
        raise ValueError(f'Unexpected Diao Chan frame type for {action}/{part}')
    aliases = GUAN['alias_groups'](originals)
    stock = [NATIVE['decode_native_frame'](source, frame) for frame in originals]
    span = ACTIONS[action] // 4
    mirrors = {opposite: east for east in range(span) for opposite in (east + 2 * span,)
               if ImageOps.mirror(stock[east]).size == stock[opposite].size
               and ImageOps.mirror(stock[east]).tobytes() == stock[opposite].tobytes()}
    pictures, distinct = {}, set()
    for index in sorted(set(aliases)):
        direction, phase = divmod(index, span)
        name = DIRECTIONS[direction]
        contract = geometry['frames'][index]
        picture = (ImageOps.mirror(pictures[aliases[mirrors[index]]]) if index in mirrors
                   else fitted(part, name, phase, contract, stock[index]))
        pictures[index], _ = XIAO['separate_aliases'](picture, distinct, part, name, phase, contract)
    encoded, result = IO['encode'](geometry, {index: pictures[alias] for index, alias in enumerate(aliases)})
    after, _ = NATIVE['inspect_native'](encoded, metadata_only=True)
    if (GUAN['alias_groups'](after['frames']) != aliases
            or any(a['encodedPixelSha256'] == b['encodedPixelSha256'] for a, b in zip(originals, after['frames'], strict=True))
            or any(ImageOps.mirror(result[a]).tobytes() != result[b].tobytes() for b, a in mirrors.items())):
        raise ValueError(f'Different frame grouping, mirroring or unchanged art in {action}/{part}')
    return encoded, [(slot, result[slot['index']]) for slot in after['frames']], original


def contact(clips, depth, destination, check, include_shared=False):
    poster = Image.new('RGBA', (756, 528), '#263831')
    captions = ImageDraw.Draw(poster)
    for facing, direction in enumerate(DIRECTIONS):
        for column in range(7):
            action = 'walk' if column else 'stand'
            index = facing * 6 + column - 1 if column else facing
            tile = Image.new('RGBA', (100, 100))
            for part in depth[action][facing]:
                if part in SHARED and not include_shared:
                    continue
                slot, picture = clips[action, part][index]
                tile.alpha_composite(picture, tuple(slot['frameOffset']))
            x, y = 108 * column, 132 * facing
            poster.alpha_composite(tile.crop((19, 18, 82, 87)).resize((102, 112), Image.Resampling.NEAREST), (x + 2, y))
            captions.text((x + 8, y + 113), f'{direction} {action} {max(0, column-1)}', fill='#f6dcba')
    return IO['png_write'](destination, poster, check)


def build(base, client, check, review_shared):
    evidence = capture(client)
    geometry = IO['capture'](asset_path(action, part) for action in ACTIONS for part in PARTS)['resources']
    stock, _, fixed_rows = FIT['package'](ORIGINAL)
    active, index, active_rows = FIT['package'](base)
    fixed, current = GUAN['record_index'](fixed_rows), GUAN['record_index'](active_rows)
    clips, items, sources = {}, [], []
    for action in ACTIONS:
        for part in LAYERS:
            path = asset_path(action, part)
            raw, stream = READER.unpack_resource(active, current[path])
            if part in SHARED:
                meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
                clips[action, part] = [(slot, NATIVE['decode_native_frame'](raw, slot)) for slot in meta['frames']]
                continue
            if READER.unpack_resource(stock, fixed[path]) != (raw, stream) or fixed[path] != current[path]:
                raise ValueError(f'Another package already modifies {path}')
            output, frames, meta = layer_frames(action, part, raw, geometry[path])
            clips[action, part] = frames
            folder = HERE / action / part
            common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
            pngs = [{'index': slot['index'], **IO['png_write'](folder / f'{slot["index"]:02}.png', pic, check)}
                    for slot, pic in frames]
            items.append({**common, **IO['write'](folder / Path(path).name, output, check), 'frames': pngs})
            sources.append({**common, 'sourcePackageEntry': current[path], 'sourceCompressedSha256': stream, 'metadata': meta})
    evidence['preview'] = contact(clips, evidence['depthOrder'], HERE / 'native-contact.png', check)
    if review_shared:
        contact(clips, evidence['depthOrder'], ROOT / '.artifacts/online-art-20261206/diao-role2-live-underlays.png',
                False, include_shared=True)
    routing = IO['json_write'](HERE / 'routing-evidence.json', evidence, check)
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
                'sourcePackage': {'sha256': IO['digest'](active)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    output = HERE / ('diao-role2-stock-v1' if base == ORIGINAL else 'diao-role2-live-v1')
    pinned = IO['json_write'](output / 'source-contract.json', contract, check)
    manifest = output / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': pinned,
                               'routing': routing, 'items': items}, check)
    return manifest, contract


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--base-data', type=Path, default=ORIGINAL)
    cli.add_argument('--client-root', type=Path)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--review-shared', action='store_true', help='Write the local composite including shared native layers')
    args = cli.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.client_root, args.check, args.review_shared)
    if args.fixture:
        FIT['UTIL']['fixture'](base, manifest, contract, args.check)
    print('Diao Chan four-way locomotion: 10 native part paths, 140 occupied slots.')


if __name__ == '__main__':
    main()
