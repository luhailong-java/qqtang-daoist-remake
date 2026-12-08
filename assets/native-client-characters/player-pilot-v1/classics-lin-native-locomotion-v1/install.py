"""Verify, apply or restore the exact Role15 native standing and walking art."""

import argparse
from contextlib import nullcontext
from hashlib import sha256
import json
from pathlib import Path
import runpy
import struct
import zlib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IO = runpy.run_path(str(ROOT / 'scripts/install-native-ui.py'))
FILES = runpy.run_path(str(ROOT / 'scripts/native-loading-movie.py'))
operation_lock = runpy.run_path(str(ROOT / 'scripts/native-ui-color-data.py'))['operation_lock']
bounded, atomic = FILES['bounded'], FILES['atomic']
reader = IO['codec'].reader
PACKAGE, INDEX, ROLE = 'data/object.pkg', 'data/object.idx', 'object/player/player15.cfg'
ROLE_INI = 'object/player/player15.ini'
SLOT_CFG = 'object/player/player_z.cfg'
CLIENT = 'Client.exe'
PRIVATE_BASE = {'head': 1, 'body': 1, 'foot': 2}
PRIVATE_COSTUME = ('hair', 'face', 'mouth', 'cloth', 'leg')
ACTION_SLOTS = {'stand': 4, 'walk': 24}
EXPECTED = {f'object/{layer}/{layer}11501_{action}.img': count
            for layer in (*PRIVATE_BASE, *PRIVATE_COSTUME) for action, count in ACTION_SLOTS.items()}
TARGETS = (PACKAGE, INDEX, ROLE)
BACKUPS = ROOT / '.artifacts/native-client-ui-backup/classics-lin-native-locomotion-v1'
CLIENT_PINS = (CLIENT, ROLE_INI, SLOT_CFG)


def digest(data):
    return None if data is None else sha256(data).hexdigest()


def expect(test, message):
    if not test:
        raise ValueError(message)


def read(path):
    return path.read_bytes() if path.exists() else None


def metadata(data):
    meta, _ = IO['codec'].inspect_native(data, metadata_only=True)
    keys = ('frameOffset', 'width', 'height', 'pixelMode', 'empty', 'unknownImageHeaderWord')
    expect(meta['strictDeclaredStructureAccepted'] and not meta['trailingByteLength'], 'Noncanonical native DIMG')
    dimensions = tuple(meta[key] for key in ('byteLength', 'version', 'frameInfoSize', 'directions', 'declaredCanvas'))
    return dimensions, [tuple(frame.get(key) for key in keys) for frame in meta['frames']]


def native_index(index, package):
    table = reader.parse_index(index, len(package))
    entries = {row['path'].replace('\\', '/').lower(): row for row in table['entries']}
    expect(len(entries) == len(table['entries']), 'Ambiguous native indexed path')
    return table['entries'], entries


def asset(record):
    path = bounded(ROOT / record['file'], ROOT)
    data = path.read_bytes()
    expect(digest(data) == record['sha256'], f'Authored input differs: {record["file"]}')
    return data


def load_plan():
    plan = json.loads((HERE / 'manifest.json').read_bytes())
    rows = {row['nativePath']: row for row in plan['items']}
    expect(plan['roleId'] == 15 and len(plan['items']) == len(EXPECTED) and rows.keys() == EXPECTED.keys(),
           'Only the exact eight normal locomotion layers may be loaded')
    expect(plan['clientComponents'].keys() == set(CLIENT_PINS), 'Role15 client pins are incomplete')
    evidence = json.loads(asset(plan['configuration']['registration']))
    original = evidence['sourceRoleCells']
    after = original.copy()
    for layer, index in (('head', 4), ('body', 12), ('foot', 18)):
        for action in range(2):
            position = 7 * index + action
            expect(after[position] == PRIVATE_BASE[layer], 'Unexpected source Role15 cell')
            after[position] = 11501
    expected_cfg = struct.pack('<133I', *after)
    expect(asset(plan['configuration']) == expected_cfg, 'Role15 config differs outside its six private cells')
    replacement = {name: asset(row) for name, row in rows.items()}
    return plan, rows, replacement, expected_cfg


def pack(package, index, rows, replacement):
    ordered, existing = native_index(index, package)
    expect(ROLE not in existing and ROLE_INI not in existing, 'PACK shadows the Role15 config')
    new_package, new_index = bytearray(package), bytearray(index)
    modified, appended = set(), []
    for name, count in EXPECTED.items():
        row, data = rows[name], replacement[name]
        layer = name.split('/')[1]
        action = name.rsplit('_', 1)[1].split('.')[0]
        added = layer in PRIVATE_BASE
        template = f'object/{layer}/{layer}{PRIVATE_BASE[layer]}_{action}.img' if added else name
        mono = name.removesuffix('.img') + '_m.img'
        expect(template == row['sourcePath'] and ((name not in existing and mono not in existing) if added else name in existing),
               f'Unexpected resource route: {name}')
        template_entry = existing[template]
        source = reader.unpack_resource(package, template_entry)[0]
        portable_template = row.get('portableTemplateSha256')
        expect(portable_template is None or added and template in {
            'object/foot/foot2_stand.img', 'object/foot/foot2_walk.img',
        }, f'Unrecognized portable template predecessor: {template}')
        template_sha = row['sourceSha256'] if portable_template is None else portable_template
        expect(digest(source) == template_sha, f'Original authored input no longer applies: {template}')
        envelope, frames = metadata(data)
        expect(len(frames) == count and envelope[3:5] == (4, [100, 100]) and (envelope, frames) == metadata(source),
               f'Native frame geometry differs: {name}')
        packed = zlib.compress(data, level=9)
        stream = struct.pack('<3I', len(new_package), len(data), len(packed))
        new_package.extend(packed)
        if added:
            encoded = name.replace('/', '\\').encode('ascii')
            expect(template_entry['reservedWord'] == 0, f'New private layer template has an unknown flag: {name}')
            new_index.extend(struct.pack('<H', len(encoded)) + encoded + bytes(4) + stream)
            appended.append(name)
        else:
            offset = template_entry['indexOffset'] + 2 + len(template_entry['path'].encode('gb18030')) + 4
            new_index[offset:offset + 12] = stream
            modified.add(template_entry['ordinal'])
    struct.pack_into('<I', new_index, 4, len(ordered) + len(appended))
    struct.pack_into('<I', new_index, 12, len(new_index) - 16)
    new_package, new_index = bytes(new_package), bytes(new_index)
    updated, by_name = native_index(new_index, new_package)
    expect(new_package.startswith(package) and len(updated) == len(ordered) + 6, 'Unrelated package bytes changed')
    expect(all(old == new for old, new in zip(ordered, updated) if old['ordinal'] not in modified),
           'Unrelated native index entries changed')
    expect([row['path'].replace('\\', '/') for row in updated[len(ordered):]] == appended, 'New path order differs')
    expect(all(reader.unpack_resource(new_package, by_name[name])[0] == data for name, data in replacement.items()),
           'Prepared native resources failed readback')
    return new_package, new_index


def require_routes(client, plan):
    for name, expected in plan['clientComponents'].items():
        expect(digest(read(IO['child'](client, name))) == expected, f'Role15 client component differs: {name}')
    for path in EXPECTED:
        expect(not IO['child'](client, path).exists(), f'Loose asset would shadow the packaged path: {path}')
        if path.split('/')[1] in PRIVATE_BASE:
            expect(not IO['child'](client, path.removesuffix('.img') + '_m.img').exists(),
                   f'Loose gray overlay would shadow the base path: {path}')


def verify_installed(client, package, index, source_package, source_index):
    """Read only the registered Role15 resources from a later compatible package."""
    plan, rows, replacements, cfg = load_plan()
    require_routes(client, plan)
    expect(read(IO['child'](client, ROLE)) == cfg, 'Installed Role15 config differs')
    _, active = native_index(index, package)
    _, stock = native_index(source_index, source_package)
    expect(not ({ROLE, ROLE_INI} & active.keys()), 'An indexed file shadows the loose Role15 configuration')
    result = []
    for name, payload in replacements.items():
        row = rows[name]
        original = reader.unpack_resource(source_package, stock[row['sourcePath']])[0]
        expected_frames = EXPECTED[name]
        envelope, frames = metadata(payload)
        expect(digest(original) == row['sourceSha256'] and metadata(original) == (envelope, frames),
               f'Role15 original frame contract differs: {name}')
        expect(name in active and reader.unpack_resource(package, active[name])[0] == payload,
               f'Installed Role15 DIMG differs: {name}')
        expect(len(frames) == expected_frames, f'Installed Role15 position count differs: {name}')
        result.append({'nativePath': name, 'sourceSha256': row['sourceSha256'], 'installedSha256': digest(payload),
                       'sourcePacked': True, 'sourceLoose': False, 'sourcePositions': expected_frames,
                       'originalDeclaredPositions': expected_frames, 'nonemptyPositions': sum(not frame[4] for frame in frames),
                       'containerNormalization': None})
    return result, set(EXPECTED) - stock.keys()


def hashes(values):
    return {name: digest(value) for name, value in values.items()}


def journal_inputs(client, backup):
    paths = {name: IO['child'](client, name) for name in TARGETS}
    originals = {name: bounded(backup / name, backup) for name in (PACKAGE, INDEX)}
    return paths, originals, bounded(backup / 'journal.json', backup)


def result(action, manifest_sha, before, after, current, actual):
    return {'schemaVersion': 1, 'action': action, 'manifestSha256': manifest_sha,
            'installed': actual == after, 'changed': actual != current, 'actual': actual,
            'before': before, 'after': after, 'newNativePaths': 6, 'replacedNativePaths': 10,
            'sourcePositions': sum(EXPECTED.values()), 'otherPackedEntriesUnchanged': True,
            'nativeRuntimeVerified': False, 'userVisualAccepted': False}


def restore(client, backup):
    paths, originals, journal = journal_inputs(client, backup)
    receipt = json.loads(journal.read_bytes())
    before, after = receipt['before'], receipt['after']
    prior = {**{name: path.read_bytes() for name, path in originals.items()}, ROLE: None}
    expect(hashes(prior) == before, 'Original Role15 staging backup differs')
    current = snapshot(paths)
    expect(all(current[name] in (before[name], after[name]) for name in TARGETS),
           'Conflicting live art changes prevent writing or rolling back')
    # Release the new config first, then the index, then the package suffix.
    actual = write_exact(paths, current, prior, tuple(reversed(TARGETS)))
    expect(actual == before, 'Restored package or config readback differs')
    return result('restore', receipt['manifestSha256'], before, after, current, actual)


def prepare(client, baseline, backup, action):
    plan, rows, replacements, cfg = load_plan()
    receipt_hash = digest((HERE / 'manifest.json').read_bytes())
    require_routes(client, plan)
    paths, backup_paths, journal = journal_inputs(client, backup)
    current = {name: read(path) for name, path in paths.items()}
    prior = current.copy()
    if journal.exists():
        receipt = json.loads(journal.read_bytes())
        expect(receipt['manifestSha256'] == receipt_hash, 'Existing restore journal applies to another art revision')
        prior = {**{name: read(path) for name, path in backup_paths.items()}, ROLE: None}
        expect(receipt['before'] == hashes(prior), 'Original Role15 staging backup differs')
    else:
        expect(baseline, 'A current verified package baseline is required')
        expect(prior[ROLE] is None, 'Role15 config already exists')
        expect(hashes(prior) == {PACKAGE: baseline['installedPackageSha256'], INDEX: baseline['installedIndexSha256'], ROLE: None}
               and baseline['clientExeSha256'] == plan['clientComponents'][CLIENT], 'Active native baseline changed')
    package, index = pack(prior[PACKAGE], prior[INDEX], rows, replacements)
    desired = {PACKAGE: package, INDEX: index, ROLE: cfg}
    before_sha, after_sha, current_sha = hashes(prior), hashes(desired), hashes(current)
    if journal.exists():
        expect(receipt['after'] == after_sha, 'Role15 staging cannot be reproduced')
    expect(all(current_sha[name] in (before_sha[name], after_sha[name]) for name in TARGETS),
           'Conflicting live art changes prevent writing or rolling back')
    if action == 'verify':
        expect(current_sha in (before_sha, after_sha), 'Partial Role15 install needs apply or restore')
    if action == 'apply' and not journal.exists():
        for name, path in backup_paths.items():
            atomic(path, prior[name])
            expect(digest(path.read_bytes()) == before_sha[name], 'Backup readback differs')
        atomic(journal, (json.dumps({'manifestSha256': receipt_hash, 'before': before_sha, 'after': after_sha}, indent=2) + '\n').encode())
    if action == 'apply':
        try:
            actual = write_exact(paths, current_sha, desired, TARGETS)
            expect(actual == after_sha, 'Installed package or config readback differs')
            require_routes(client, plan)
        except (OSError, ValueError):
            partial = snapshot(paths)
            if all(partial[name] in (before_sha[name], after_sha[name]) for name in TARGETS):
                write_exact(paths, partial, prior, tuple(reversed(TARGETS)))
            raise
    else:
        actual = current_sha
    return result(action, receipt_hash, before_sha, after_sha, current_sha, actual)


def snapshot(paths):
    return {name: digest(read(path)) for name, path in paths.items()}


def write_exact(paths, current, desired, order):
    IO['check_stopped']()
    expect(snapshot(paths) == current, 'Live art changed after the final preflight')
    for name in order:
        path, payload = paths[name], desired[name]
        expect(digest(read(path)) == current[name], f'Competing write detected for {name}; the restore journal was preserved')
        if current[name] != digest(payload):
            if payload is None:
                path.unlink()
            else:
                atomic(path, payload)
    return snapshot(paths)


def operate(client, action='verify', baseline=None, backups=BACKUPS):
    expect(action in ('verify', 'apply', 'restore'), 'Unknown native operation')
    client = bounded(client, client.absolute().anchor)
    backup = bounded(backups / digest(str(client).casefold().encode())[:16], backups.absolute().anchor)
    if action != 'verify':
        bounded(backup / 'operation.lock', backup)
    with (nullcontext() if action == 'verify' else operation_lock(backup)):
        if action == 'restore':
            return restore(client, backup)
        return prepare(client, baseline, backup, action)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', type=Path, required=True)
    parser.add_argument('--baseline', type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--apply', action='store_true')
    action.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_bytes()) if args.baseline else None
    result = operate(args.client_root, 'apply' if args.apply else 'restore' if args.restore else 'verify', baseline)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
