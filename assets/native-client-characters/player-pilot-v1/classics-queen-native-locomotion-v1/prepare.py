"""Prepare the project's hand-drawn Queen of Women's Kingdom locomotion for isolated Role19 review."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
SUPPORT = runpy.run_path(str(PILOT / 'classics-wukong-native-locomotion-v1/prepare.py'))
LAYOUT = runpy.run_path(str(PILOT / 'classics-zhuge-liang-native-locomotion-v1/prepare.py'))
CONTACT = runpy.run_path(str(PILOT / 'classics-diao-chan-native-locomotion-v1/prepare.py'))['contact']
PAINT = runpy.run_path(str(HERE / 'paint.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, WALK, FIXTURE, ENGINE = (
    SUPPORT[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'WALK', 'FIXTURE', 'ENGINE')
)
GUAN = WALK['GUAN']
DIRECTIONS = PAINT['DIRECTIONS']
ACTIONS = {'stand': 4, 'walk': 24}
PARTS = ('hair', 'face', 'cloth', 'leg', 'cap')
BACKING = {'face': 'head', 'cloth': 'body', 'leg': 'foot'}
LAYERS = dict.fromkeys(PARTS, '11901') | dict.fromkeys(BACKING.values(), '1')
ROLE = 'object/player/player19.ini'
ROLE_SHA = 'ea097fe70e25699d91b9220c9b7e31872e5669b60b42ebd9db2be7eb54476988'
MASTER = ROOT / 'assets/characters/classics-masters-v1/nu-er-guo-wang/master.json'


def resource(action, part):
    return f'object/{part}/{part}{LAYERS[part]}_{action}.img'


def registration(client):
    source = IO['read'](PILOT / 'source-evidence.json')
    role, = (record for record in source['players'] if record['roleId'] == 19)
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        names = {name.casefold() for name in archive.namelist()}
        registry = {path: archive.read(PREFIX + path) for path in (
            ROLE, 'object/player/player_z.ini', 'object/player/player_z.cfg', 'Client.exe')}
        profile = SUPPORT['cfg'](registry[ROLE])
        if (role['archiveMember'] != PREFIX + ROLE or role['sha256'] != ROLE_SHA
                or IO['digest'](registry[ROLE]) != ROLE_SHA
                or any(dict(profile[action]) != LAYERS for action in ACTIONS)):
            raise ValueError('Role19 fixed database, skin banks or source descriptor changed')
        for name in archive.namelist():
            if name == PREFIX + ROLE or not GUAN['INI_RE'].fullmatch(name):
                continue
            other = SUPPORT['cfg'](archive.read(name))
            if any(other.get(action, part, fallback='0') == '11901' for action in ACTIONS for part in PARTS):
                raise ValueError(f'Fixed profile {name} also owns a Role19 locomotion bank')
    paths = (ROLE.removesuffix('.ini') + '.cfg', *(resource(a, p) for a in ACTIONS for p in LAYERS))
    if any((PREFIX + path).casefold() in names or (client and (client / path).is_file()) for path in paths):
        raise ValueError('A loose resource override shadows the Role19 registration')
    if client and any((client / path).read_bytes() != raw for path, raw in registry.items()):
        raise ValueError('Candidate client registry differs from the fixed Role19 registration')
    depth = SUPPORT['cfg'](registry['object/player/player_z.ini'])
    order = {action: [sorted(LAYERS, key=lambda part: depth.getint(action, f'{part}_z_{d}'))
                     for d in DIRECTIONS] for action in ACTIONS}
    return role, order, {path: IO['digest'](raw) for path, raw in registry.items()}


def part_frames(action, part, originals, colors):
    raw, meta, baseline = originals[action, part]
    aliases = GUAN['alias_groups'](meta['frames'])
    backing = originals.get((action, BACKING.get(part)))
    span = ACTIONS[action] // 4
    drawings = {}
    for first in sorted(set(aliases)):
        direction, phase = divmod(first, span)
        art = PAINT['draw'](part, DIRECTIONS[direction], phase, colors)
        drawings[first] = LAYOUT['fit'](art, baseline[first], backing[2][first] if backing else None,
                                        meta['frames'][first], backing[1]['frames'][first] if backing else None,
                                        part, None, ('e', 'n', 'w', 's')[direction])
    binary, _, frames = NATIVE['replace_frames'](raw, {i: drawings[alias] for i, alias in enumerate(aliases)})
    result, _ = NATIVE['inspect_native'](binary, metadata_only=True)
    if IO['framing'](binary, result['frames']) != IO['framing'](raw, meta['frames']):
        raise ValueError(f'Native frame header, offset or terminal data changed: {action}/{part}')
    actual_aliases = GUAN['alias_groups'](result['frames'])
    if actual_aliases != aliases:
        changed = [(i, old, new) for i, (old, new) in enumerate(zip(aliases, actual_aliases, strict=True)) if old != new]
        raise ValueError(f'Native repeated pose groups changed: {action}/{part} {changed}')
    if any(a['encodedPixelSha256'] == b['encodedPixelSha256']
           for a, b in zip(result['frames'], meta['frames'], strict=True)):
        raise ValueError(f'Stock private pixels remain in {action}/{part}')
    return binary, frames, aliases


def build(base_data, client, check, shared_preview):
    role, order, registry = registration(client)
    raw_master = IO['read'](MASTER)['packagedMaster']
    master_path = ROOT / raw_master['file']
    if IO['record'](master_path) != raw_master:
        raise ValueError('The project Queen master differs from its recorded image')
    colors = PAINT['palette'](IO['load_image'](master_path))
    stock, stock_index, stock_entries = ENGINE['indexed'](SOURCE)
    is_stock = base_data == SOURCE
    pkg, idx, entries = (stock, stock_index, stock_entries) if is_stock else ENGINE['indexed'](base_data)
    originals, composited, items, sources, aliases = {}, {}, [], [], {}
    for action, count in ACTIONS.items():
        for part in LAYERS:
            path = resource(action, part)
            raw, _ = READER.unpack_resource(stock, stock_entries[path])
            meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
            if ((meta['frameCount'], meta['directions'], meta['declaredCanvas']) != (count, 4, [100, 100])
                    or any(frame['empty'] or frame['pixelMode'] != 3 for frame in meta['frames'])):
                raise ValueError(f'Unexpected Role19 slot geometry: {path}')
            pictures = [NATIVE['decode_native_frame'](raw, frame) for frame in meta['frames']]
            originals[action, part] = raw, meta, pictures
            current, _ = READER.unpack_resource(pkg, entries[path])
            if part in PARTS and current != raw:
                raise ValueError(f'Another package already modifies {path}')
            if current != raw:
                current_meta, _ = NATIVE['inspect_native'](current, metadata_only=True)
                if IO['framing'](current, current_meta['frames']) != IO['framing'](raw, meta['frames']):
                    raise ValueError(f'The active shared layer has different frame geometry: {path}')
                pictures = [NATIVE['decode_native_frame'](current, frame) for frame in current_meta['frames']]
            composited[action, part] = list(zip(meta['frames'], pictures, strict=True))
        for part in PARTS:
            path = resource(action, part)
            source, meta, _ = originals[action, part]
            binary, frames, groups = part_frames(action, part, originals, colors)
            aliases[path] = groups
            composited[action, part] = frames
            _, active_stream = READER.unpack_resource(pkg, entries[path])
            base = {'nativePath': path, 'sourceSha256': IO['digest'](source), 'sourcePacked': True, 'sourceLoose': False}
            pngs = [{'index': f['index'], **IO['png_write'](HERE / 'frames' / action / part / f'{f["index"]:02}.png',
                                                           picture, check)} for f, picture in frames]
            saved = IO['write'](HERE / 'native' / Path(path).name, binary, check)
            items.append({**base, **saved, 'frames': pngs})
            sources.append({**base, 'sourcePackageEntry': entries[path], 'sourceCompressedSha256': active_stream,
                            'metadata': meta})
    preview = CONTACT(composited, order, HERE / 'native-contact.png', check)
    if shared_preview:
        label = 'stock' if is_stock else 'current-snapshot'
        CONTACT(composited, order, ROOT / f'.artifacts/queen-role19-with-shared-layers-{label}.png',
                False, include_shared=True)
    routing = IO['json_write'](HERE / 'routing-evidence.json', {
        'roleId': 19, 'roleDescriptor': role, 'layers': LAYERS, 'depthOrder': order, 'directions': DIRECTIONS,
        'sourceRoleHashes': registry, 'sourceAliasGroups': aliases, 'artMethod': 'original procedural drawing',
        'references': [raw_master, IO['record'](MASTER), IO['record'](HERE / 'paint.py')],
        'preview': preview, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    folder = HERE / ('queen-locomotion-stock-v1' if is_stock else 'queen-locomotion-snapshot-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
                'sourcePackage': {'sha256': IO['digest'](pkg)}, 'sourceIndex': {'sha256': IO['digest'](idx)}}
    proof = IO['json_write'](folder / 'source-contract.json', contract, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'sourceContract': proof,
                               'routing': routing, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path, help='Read registry and loose paths for confirmation')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--shared-preview', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.client_root, args.check, args.shared_preview)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print('Role19 four-way locomotion: 10 private DIMG paths and 140 nonempty frame positions.')


if __name__ == '__main__':
    main()
