"""Transactionally install or restore the Role86 appearance used by NPC30005."""

import argparse
from contextlib import nullcontext
import json
from pathlib import Path
import runpy
import struct
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
binding = runpy.run_path(str(HERE / 'binding.py'))
ART, MAP, MAP_SHA = (binding[name] for name in ('ART', 'MAP', 'MAP_SHA'))
ROLE, ROLE_PATHS, STOCK_ROLE = (binding[name] for name in ('ROLE', 'ROLE_PATHS', 'STOCK_ROLE'))
ACTIONS, PRIVATE_PATHS, SOURCE_CLOTH = (binding[name] for name in ('ACTIONS', 'PRIVATE_PATHS', 'SOURCE_CLOTH'))
canonical_role, digest, map_patch, require = (binding[name] for name in ('canonical_role', 'digest', 'map_patch', 'require'))
REGISTRATION = HERE / 'binding.json'
SUPPORT = runpy.run_path(str(ROOT / 'assets/native-client-characters/player-pilot-v1/classics-lin-native-locomotion-v1/install.py'))
IO = SUPPORT['IO']
atomic, bounded = SUPPORT['atomic'], SUPPORT['bounded']
metadata, index_entries = SUPPORT['metadata'], SUPPORT['native_index']
operation_lock, write_exact = SUPPORT['operation_lock'], SUPPORT['write_exact']
snapshot, read, keys_to_sha = SUPPORT['snapshot'], SUPPORT['read'], SUPPORT['hashes']
PKG, IDX = SUPPORT['PACKAGE'], SUPPORT['INDEX']
TARGETS = (PKG, IDX, ROLE, MAP)
BACKUPS = ROOT / '.artifacts/native-client-ui-backup/spring-native-jar-map-binding-v1'
EXE_SHA = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'


def sources(plan):
    require(plan['nativeFramePaths'] == list(PRIVATE_PATHS), 'Known private frame path list differs')
    assets = json.loads((HERE / 'manifest.json').read_bytes())
    by_name = {row['nativePath']: row for row in assets['items']}
    require(by_name.keys() == set(PRIVATE_PATHS) and len(assets['items']) == len(PRIVATE_PATHS),
            'Private manifest does not contain exactly the three registered art banks')
    loaded = {}
    for name, row in by_name.items():
        target = bounded(ROOT / row['file'], ART)
        data = target.read_bytes()
        require(digest(data) == row['sha256'], f'Private frame bytes differ: {name}')
        loaded[name] = data
    return by_name, loaded


def validate_frames(references, stock_package, stock, loaded):
    for action, name in zip(ACTIONS, PRIVATE_PATHS, strict=True):
        donor = f'object/cloth/cloth{SOURCE_CLOTH}_{action}.img'
        old = IO['codec'].reader.unpack_resource(stock_package, stock[donor])[0]
        new = loaded[name]
        require(references[name]['sourceSha256'] == digest(old) and metadata(old) == metadata(new),
                f'Jar bank does not preserve its fixed native donor structure: {name}')


def append_assets(package, index, references, loaded):
    sequence, active = index_entries(index, package)
    require(not set((*PRIVATE_PATHS, *ROLE_PATHS, MAP)) & active.keys(), 'A packed resource shadows the map-local binding')
    validate_frames(references, package, active, loaded)
    packed, indexed = bytearray(package), bytearray(index)
    for name in PRIVATE_PATHS:
        encoded = name.replace('/', '\\').encode('ascii')
        payload = loaded[name]
        zipped = zlib.compress(payload, level=9)
        indexed.extend(struct.pack('<H', len(encoded)) + encoded
                       + struct.pack('<4I', 0, len(packed), len(payload), len(zipped)))
        packed.extend(zipped)
    struct.pack_into('<I', indexed, 4, len(sequence) + len(PRIVATE_PATHS))
    struct.pack_into('<I', indexed, 12, len(indexed) - 16)
    next_sequence, written = index_entries(indexed, packed)
    require(next_sequence[:len(sequence)] == sequence and bytes(packed).startswith(package),
            'Existing packed streams or index rows changed')
    require(set(written) - active.keys() == set(PRIVATE_PATHS), 'Unexpected additions to the object index')
    require(all(IO['codec'].reader.unpack_resource(packed, written[name])[0] == loaded[name] for name in PRIVATE_PATHS),
            'New private art failed unpacking')
    return bytes(packed), bytes(indexed)


def installed_images(client, package, index, sources_pkg, sources_idx, expected_map_sha=None):
    """Read registered art independently of package revisions made after the install."""
    plan = json.loads(REGISTRATION.read_bytes())
    references, loaded = sources(plan)
    require(digest(IO['child'](client, ROLE).read_bytes()) == plan['authoredRoleSha256']
            and digest(IO['child'](client, MAP).read_bytes()) == (expected_map_sha or plan['authoredBindingSha256']),
            'Role86 or its map-local binding differs')
    _, rows_live = index_entries(index, package)
    _, stock = index_entries(sources_idx, sources_pkg)
    require(not (set((*ROLE_PATHS, MAP)) & rows_live.keys()) and not IO['child'](client, ROLE_PATHS[1]).exists(),
            'A later role or map file shadows the installed binding')
    validate_frames(references, sources_pkg, stock, loaded)
    records = []
    for name in PRIVATE_PATHS:
        expected = loaded[name]
        require(not IO['child'](client, name).exists() and name in rows_live
                and IO['codec'].reader.unpack_resource(package, rows_live[name])[0] == expected,
                f'Unexpected active Jar asset: {name}')
        _, positions = metadata(expected)
        records.append({'nativePath': name, 'sourceSha256': references[name]['sourceSha256'],
                        'installedSha256': digest(expected), 'sourcePacked': True, 'sourceLoose': False,
                        'sourcePositions': len(positions), 'originalDeclaredPositions': len(positions),
                        'nonemptyPositions': sum(not pos[4] for pos in positions), 'containerNormalization': None})
    return records, set(PRIVATE_PATHS)


def install_plan(client, baseline, prior):
    plan = json.loads(REGISTRATION.read_bytes())
    require(plan['originalMapSha256'] == MAP_SHA and plan['privateImageId'] == 86 and plan['targetCount'] == 6,
            'Unexpected map-local role registration')
    require(digest(IO['child'](client, 'Client.exe').read_bytes()) == EXE_SHA, 'Native program differs from the pinned release')
    full_role = IO['child'](client, STOCK_ROLE).read_bytes()
    require(digest(full_role) == plan['stockRoleSha256'], 'Shared Role69 configuration has changed')
    require(not IO['child'](client, ROLE_PATHS[1]).exists()
            and not any(IO['child'](client, name).exists() for name in PRIVATE_PATHS),
            'A loose asset shadows the map-local binding')
    require(prior[ROLE] is None and prior[MAP] is not None, 'Unexpected original role or map file')
    config, _ = map_patch(prior[MAP])
    role = canonical_role(full_role)
    require(digest(config) == plan['authoredBindingSha256'] and digest(role) == plan['authoredRoleSha256'],
            'The map-local binding does not match the recorded authored state')
    if baseline:
        require(digest(prior[PKG]) == baseline['installedPackageSha256']
                and digest(prior[IDX]) == baseline['installedIndexSha256'] and baseline['clientExeSha256'] == EXE_SHA,
                'A different package revision is installed')
    references, loaded = sources(plan)
    package, index = append_assets(prior[PKG], prior[IDX], references, loaded)
    return {PKG: package, IDX: index, ROLE: role, MAP: config}


def operate(client, action='verify', baseline=None, backup_root=BACKUPS):
    client = bounded(client, client.absolute().anchor)
    backup = bounded(backup_root / digest(str(client).casefold().encode())[:16], backup_root.absolute().anchor)
    paths = {name: IO['child'](client, name) for name in TARGETS}
    originals = {name: bounded(backup / name, backup) for name in (PKG, IDX, MAP)}
    journal = bounded(backup / 'journal.json', backup)
    if action != 'verify':
        bounded(backup / 'operation.lock', backup)
    with (nullcontext() if action == 'verify' else operation_lock(backup)):
        current = {name: read(path) for name, path in paths.items()}
        current_hashes = keys_to_sha(current)
        receipt = json.loads(journal.read_bytes()) if journal.is_file() else None
        if receipt:
            prior = {**{name: path.read_bytes() for name, path in originals.items()}, ROLE: None}
            before, after = receipt['before'], receipt['after']
            require(keys_to_sha(prior) == before, 'The persisted original package or map backup differs')
        else:
            require(baseline is not None and action != 'restore', 'Current native verification is required for the first write')
            prior = current
            before = current_hashes
        if action != 'restore':
            desired = install_plan(client, None if receipt else baseline, prior)
            after = keys_to_sha(desired)
            require(receipt is None or after == receipt['after'], 'This private map revision differs from its restore journal')
        require(all(current_hashes[name] in (before[name], after[name]) for name in TARGETS),
                'An unrelated client change prevents this transaction')
        actual = current_hashes
        if action == 'verify':
            require(current_hashes in (before, after), 'Partial install needs apply or restore')
        elif action == 'restore':
            actual = write_exact(paths, current_hashes, prior, tuple(reversed(TARGETS)))
            require(actual == before, 'Restored map binding differs')
        else:
            if receipt is None:
                for name, path in originals.items():
                    atomic(path, prior[name])
                    require(digest(path.read_bytes()) == before[name], 'Map backup failed readback')
                atomic(journal, (json.dumps({'before': before, 'after': after}, indent=2) + '\n').encode())
            try:
                actual = write_exact(paths, current_hashes, desired, TARGETS)
                require(actual == after, 'Installed map binding differs')
            except (OSError, ValueError):
                partial = snapshot(paths)
                if all(partial[name] in (before[name], after[name]) for name in TARGETS):
                    write_exact(paths, partial, prior, tuple(reversed(TARGETS)))
                raise
        return {'action': action, 'clientRootAlias': 'QQTang-Local/runtime/client-patched', 'installed': actual == after,
                'changed': actual != current_hashes, 'before': before, 'after': after, 'actual': actual,
                'registeredPaths': list(PRIVATE_PATHS), 'scopedMap': MAP,
                'nativeRuntimeVerified': False, 'userVisualAccepted': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', required=True, type=Path)
    parser.add_argument('--baseline', type=Path)
    commands = parser.add_mutually_exclusive_group()
    commands.add_argument('--apply', action='store_true')
    commands.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    action = 'apply' if args.apply else 'restore' if args.restore else 'verify'
    baseline = json.loads(args.baseline.read_bytes()) if args.baseline else None
    print(json.dumps(operate(args.client_root, action, baseline), indent=2))


if __name__ == '__main__':
    main()
