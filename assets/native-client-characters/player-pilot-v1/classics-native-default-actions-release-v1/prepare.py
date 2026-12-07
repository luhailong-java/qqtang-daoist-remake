"""Install the reviewed remaining default cloth actions as one native package transaction."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ENGINE = runpy.run_path(str(PILOT / 'classics-native-defeats-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE = (
    ENGINE[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE'))
SINGLE_BATCHES = (
    'classics-guan-yu-native-wait-trigger-v1/stock-overlay',
    'classics-hu-sanniang-native-results-v1/stock-overlay',
    'classics-iron-fan-native-actions-v1/stock-overlay',
    'classics-sha-seng-native-actions-v1/all-stock-overlay',
    'classics-sun-hu-native-wait-trigger-v1/stock-overlay',
    'classics-tang-wu-native-ordinary-actions-v1/stock-overlay',
)
SELECTED = SINGLE_BATCHES + tuple(
    f'classics-queen-native-actions-v1/{action}/stock-overlay'
    for action in ('die', 'lose', 'trigger', 'wait', 'win')) + tuple(
    f'classics-song-zhuge-native-idle-trigger-v1/{action}/stock-overlay'
    for action in ('song-trigger', 'song-wait', 'zhu-trigger', 'zhu-wait'))
SLOTS = dict(stand=0, trigger=2, die=3, win=4, lose=5, wait=6)
STOCK_EXE = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'


def checked(row):
    path = (ROOT / row['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or IO['record'](path)['sha256'] != row['sha256']:
        raise ValueError(f'The reviewed art record differs at {row["file"]}')
    return path


def approved():
    items, sources, evidence = {}, {}, []
    for selection in SELECTED:
        folder = PILOT / selection
        manifest = folder / 'manifest.json'
        receipt = folder / 'fixture-receipt.json'
        data = IO['read'](manifest)
        source = IO['read'](checked(data['sourceContract']))
        records = {row['nativePath'].casefold(): row for row in source['items']}
        if source['sourceArchiveSha256'] != READER.ARCHIVE_SHA256:
            raise ValueError(f'The reviewed stock archive differs at {selection}')
        evidence.append({'selection': IO['record'](manifest), 'isolatedProof': IO['record'](receipt)})
        for item in data['items']:
            key = item['nativePath'].casefold()
            original = records[key]
            if key in items or not item['sourcePacked'] or item['sourceLoose'] or (
                    original['sourceSha256'] != item['sourceSha256']):
                raise ValueError(f'Conflicting native art row at {key}')
            replacement = checked(item).read_bytes()
            meta, _ = NATIVE['inspect_native'](replacement, metadata_only=True)
            preview_rows = {row['index']: row for row in item['frames']}
            if len(preview_rows) != len(item['frames']):
                raise ValueError(f'Duplicate painted frame at {key}')
            for slot in meta['frames']:
                if not slot['empty']:
                    checked(preview_rows[slot['index']])
            items[key], sources[key] = item, original
    if len(items) != 32:
        raise ValueError(f'Expected 32 approved default cloth paths, got {len(items)}')
    return items, sources, evidence


def registrations(paths, client):
    evidence = IO['read'](PILOT / 'source-evidence.json')
    roster = IO['read'](ROOT / 'assets/characters/classics-masters-v1/roster.json')
    rows = {row['roleId']: row for row in evidence['players']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        files = {name.casefold(): name for name in archive.namelist()}
        actual = {}
        for role in roster['characters']:
            role_id = role['plannedNativeRoleId']
            row = rows[role_id]
            raw = archive.read(row['archiveMember'])
            if IO['digest'](raw) != row['sha256']:
                raise ValueError(f'Pinned registered character changed at Role{role_id}')
            name = row['archiveMember'].removeprefix(PREFIX)
            cfg_name = Path(name).with_suffix('.cfg').as_posix()
            compiled_member = files.get((PREFIX + cfg_name).casefold())
            compiled = archive.read(compiled_member) if compiled_member else None
            config = RawConfigParser()
            config.read_string(raw.decode(row['encoding']))
            cloth = config.getint('stand', 'cloth')
            target_actions = [action for action in SLOTS if action != 'stand'
                              and f'object/cloth/cloth{cloth}_{action}.img' in paths]
            if not target_actions:
                continue
            active_cfg = (client / cfg_name) if client else None
            effective = (active_cfg.read_bytes() if active_cfg.is_file() else None) if client else compiled
            if client and ((client / name).read_bytes() != raw or compiled is not None and effective != compiled):
                raise ValueError(f'Active native descriptor changed at Role{role_id}')
            routes = [(a, config.getint(a, 'cloth')) for a in target_actions]
            if effective is not None:
                if len(effective) != 532:
                    raise ValueError(f'Compiled descriptor differs at Role{role_id}')
                cells = struct.unpack_from('<7I', effective, 13 * 28)
                if cells[0] != cloth or any(cells[SLOTS[action]] != gate for action, gate in routes):
                    raise ValueError(f'Text and compiled cloth routes diverge at Role{role_id}')
            for action, gate in routes:
                path = f'object/cloth/cloth{cloth}_{action}.img'
                if gate <= 0 or path in actual or client and (client / path).exists():
                    raise ValueError(f'The registered cloth action is ambiguous at {path}')
                actual[path] = {'roleId': role_id, 'identity': role['slug'], 'baseCloth': cloth, 'gate': gate,
                                'iniSha256': row['sha256'],
                                'stockCfgSha256': IO['digest'](compiled) if compiled else None,
                                'effectiveCfgSha256': IO['digest'](effective) if effective else None}
    if set(actual) != set(paths):
        raise ValueError('The approved art paths do not match exact native registrations')
    return actual


def prepare(base, client, check):
    items, sources, reviewed = approved()
    registered = registrations(items, client)
    if client and IO['digest']((client / 'Client.exe').read_bytes()) != STOCK_EXE:
        raise ValueError('The active client executable differs from the route evidence')
    package, index, entries = ENGINE['indexed'](base)
    stock, _, original_entries = ENGINE['indexed'](SOURCE)
    if not package.startswith(stock):
        raise ValueError('The application base no longer preserves the original package prefix')
    for path, item in items.items():
        origin = READER.unpack_resource(stock, original_entries[path])
        if (IO['digest'](origin[0]) != item['sourceSha256']
                or READER.unpack_resource(package, entries[path]) != origin):
            raise ValueError(f'A selected route differs from its original bytes before application: {path}')
    destination = HERE / 'default-actions-release-live-overlay-v1'
    ordering = list(sorted(items))
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': [sources[key] for key in ordering]}
    proof = IO['json_write'](HERE / 'native-registrations.json',
                             {'schemaVersion': 1, 'routes': registered, 'reviewedCandidates': reviewed}, check)
    manifest = destination / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': IO['json_write'](destination / 'source-contract.json', contract, check),
        'reviewedInputs': proof, 'items': [items[key] for key in ordering], 'nativeRuntimeVerified': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, required=True)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = prepare(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'{len(contract["items"])} checked native default actions ready for installation')


if __name__ == '__main__':
    main()
