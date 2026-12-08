"""Verify, apply, or restore the packed Model 100 cloud spirit beside the loose rabbit."""

import argparse
import json
import runpy
import struct
import sys
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COLOR = runpy.run_path(str(ROOT / 'scripts/native-ui-color-data.py'))
io = COLOR['io']
codec = io.codec
digest = io.digest
require = COLOR['require']

DEFAULT_MANIFEST = ROOT / 'assets/native-client-world/spring-native-pet100-cloud-seed-packed-v1/packed-lane-contract.json'
MANIFEST_SHA = '2fde715708f9aa9f40bbe5516d1d476effda078f8734679db90c1d9d5eb8a8d5'
PKG, IDX = 'data/object.pkg', 'data/object.idx'
BACKUP = '.linghu-pet100-packed'
RECEIPT = BACKUP + '/receipt.json'
INDEX_BACKUP = BACKUP + '/object.idx.original'
BANKS = {
    'object/pet/pet100_stand.img': (
        'stand',
        'bc894c2167c388d26b7bc12481fe1822127f6d10b9ae1d3274e04f86f82876f7',
        'c2bbf534e4222871e614be98577fd2dd5d1a83697e26272499dd92ad1b20373c',
        '2790db4e30e850fa9fb033c41ec9c08723524270a5de3f849baf5e57866e8e38',
    ),
    'object/pet/pet100_walk.img': (
        'walk',
        '25f027dfa2ec67c9afce7b86cbdb6fce5cd176416d49ad87a0adb9c7e737144b',
        'e69fbb8776cf876122022a74ac662dd8fad76fd097c363e8f2d34a54b09af29f',
        '87608f4468036ae3f32719b9ffd5f46f91d389fe4aeed31463e4e86a13e07cba',
    ),
}


def client_root(requested):
    requested = requested.expanduser().absolute()
    require(not requested.is_symlink() and not (requested.exists() and
            getattr(requested.stat(), 'st_file_attributes', 0) & 0x400), 'Client root is a reparse point')
    client = requested.resolve(strict=True)
    require(client.is_dir() and io.child(client, 'Client.exe').is_file(), 'Selected root lacks Client.exe')
    return client


def bank_geometry(metadata):
    keys = ('index', 'offset', 'rawMarker', 'frameOffset', 'pixelMode', 'width', 'height',
            'unknownImageHeaderWord', 'empty', 'pixelDataOffset', 'pixelByteLength')
    return [tuple(frame[key] for key in keys) for frame in metadata['frames']]


def inspect_bank(raw):
    metadata, _ = codec.inspect_native(raw, metadata_only=True)
    require((metadata['version'], metadata['directions'], metadata['frameCount'], metadata['declaredCanvas'],
             metadata['trailingByteLength']) == (65536, 4, 24, [100, 100], 0), 'Unexpected Model 100 DIMG geometry')
    require(all(frame['pixelMode'] == 3 and not frame['empty'] for frame in metadata['frames']),
            'Packed Model 100 bank has a missing or non-RGB565 frame')
    return metadata


def artwork(manifest):
    raw = manifest.read_bytes()
    require(digest(raw) == MANIFEST_SHA, 'Packed Model 100 contract differs from the known artwork')
    plan = json.loads(raw)
    records = plan['nativeResourceBanks']
    require(len(records) == len(BANKS) and {record['nativePath'] for record in records} == BANKS.keys(),
            'Packed Model 100 contract contains a different path set')
    result = {}
    for record in records:
        name = record['nativePath']
        action, original_sha, installed_sha, _ = BANKS[name]
        item = record['replacement']
        asset = io.child(manifest.parent, f'{action}/{Path(name).name}')
        require(Path(item['file']).parts[-2:] == (action, Path(name).name) and
                record['sourceLane'] == 'packed' and record['sourceSha256'] == original_sha and
                item['sha256'] == installed_sha, f'Unexpected binding for {name}')
        replacement = asset.read_bytes()
        require(digest(replacement) == installed_sha, f'Replacement changed: {name}')
        after = inspect_bank(replacement)
        source = record['originalMetadata']
        require(source['sha256'] == original_sha and after['byteLength'] == source['byteLength'] and
                bank_geometry(after) == bank_geometry(source), f'Frame positions changed: {name}')
        by_digest = {}
        aliases = [by_digest.setdefault(digest(codec.decode_native_frame(replacement, f).tobytes()), i)
                   for i, f in enumerate(after['frames'])]
        require(aliases == [f['repeatOf'] for f in record['frames']], f'Frame repetitions changed: {name}')
        result[name] = (replacement, source)
    return result


def entry_map(index, package):
    original = codec.reader.parse_index(index, len(package))['entries']
    result = {e['path'].replace('\\', '/').lower(): e for e in original}
    require(len(result) == len(original), 'Object package has ambiguous case-insensitive names')
    require(BANKS.keys() <= result.keys(), 'Object package lacks a Model 100 bank')
    return result


def unpack(package, index):
    entries = entry_map(index, package)
    return {path: codec.reader.unpack_resource(package, entries[path])[0] for path in BANKS}


def append_art(before, assets):
    package, index = before[PKG], before[IDX]
    entries = entry_map(index, package)
    edited = bytearray(index)
    streams, tail = [], len(package)
    for name, (replacement, original_metadata) in assets.items():
        entry = entries[name]
        old = codec.reader.unpack_resource(package, entry)[0]
        require(digest(old) == BANKS[name][1] and inspect_bank(old) == original_metadata,
                f'Original packed Model 100 input changed: {name}')
        end = 0
        for frame in original_metadata['frames']:
            start = frame['pixelDataOffset']
            require(old[end:start] == replacement[end:start], f'Non-pixel framing changed: {name}')
            end = start + frame['pixelByteLength']
        require(old[end:] == replacement[end:], f'Non-pixel suffix changed: {name}')
        compressed = zlib.compress(replacement, level=9)
        pointer = entry['indexOffset'] + 2 + len(entry['path'].encode('gb18030')) + 4
        struct.pack_into('<3I', edited, pointer, tail, len(replacement), len(compressed))
        streams.append(compressed)
        tail += len(compressed)
    after = {PKG: package + b''.join(streams), IDX: bytes(edited)}
    new_entries = entry_map(after[IDX], after[PKG])
    require(new_entries.keys() == entries.keys() and
            all(new_entries[path] == entry for path, entry in entries.items() if path not in BANKS),
            'An unrelated object package entry changed')
    require(unpack(after[PKG], after[IDX]) == {name: row[0] for name, row in assets.items()},
            'Packaged Model 100 bytes did not round trip')
    return after


def read_pair(client):
    return {relative: io.child(client, relative).read_bytes() for relative in (PKG, IDX)}


def loose_guard(client):
    actual = {name: digest(io.child(client, name).read_bytes()) for name in BANKS}
    require(actual == {name: spec[3] for name, spec in BANKS.items()}, 'Frozen loose Model 100 rabbit differs')
    return actual


def fingerprints(pair):
    return {name: {'sha256': digest(raw), 'byteLength': len(raw)} for name, raw in pair.items()}


def journal_data(before, after):
    return {'schemaVersion': 1, 'manifestSha256': MANIFEST_SHA, 'before': fingerprints(before),
            'after': fingerprints(after)}


def known_pair(current, before, after):
    require(all(current[path] in (before[path], after[path]) for path in current),
            'An unrecognized package or index prevents the requested transaction')


def recover(client, current, assets):
    receipt = io.child(client, RECEIPT)
    if not receipt.exists():
        return None
    journal = io.read(receipt)
    before_index = io.child(client, INDEX_BACKUP).read_bytes()
    length = journal['before'][PKG]['byteLength']
    require(type(length) is int and 0 < length <= len(current[PKG]), 'Recorded original package length differs')
    before = {PKG: current[PKG][:length], IDX: before_index}
    require(journal['before'] == fingerprints(before), 'Original package prefix or backup index differs')
    after = append_art(before, assets)
    expected = journal_data(before, after)
    require(all(journal.get(key) == value for key, value in expected.items()), 'Private transaction receipt differs')
    known_pair(current, before, after)
    return before, after, expected


def snapshot(client, current, assets):
    old = recover(client, current, assets)
    if old is not None:
        before, after, journal = old
        state = 'original' if current == before else 'installed' if current == after else 'interrupted'
        read = unpack(current[PKG], current[IDX]) if state != 'interrupted' else None
        return state, old, read
    read = unpack(current[PKG], current[IDX])
    hashes = {name: digest(raw) for name, raw in read.items()}
    if hashes == {name: spec[2] for name, spec in BANKS.items()}:
        return 'installed', None, read
    require(hashes == {name: spec[1] for name, spec in BANKS.items()}, 'Packed Model 100 originals or replacements differ')
    after = append_art(current, assets)
    return 'original', (current, after, journal_data(current, after)), read


def status(current, state, bank_readback, loose, action, backed, changed=0):
    return {'schemaVersion': 1, 'action': action, 'state': state, 'manifestSha256': MANIFEST_SHA,
            'changedFileCount': changed, 'backupVerified': backed, 'packageFiles': fingerprints(current),
            'applied': action == 'apply' and changed > 0,
            'alreadyInstalled': action == 'apply' and state == 'installed' and changed == 0,
            'restoredFiles': changed if action == 'restore' else 0,
            'packedSha256ByPath': None if bank_readback is None else {p: digest(raw) for p, raw in bank_readback.items()},
            'looseRabbitSha256ByPath': loose, 'nativeDirections': 4, 'nativeFramePositionsPerBank': 24,
            'nativeRuntimeVerified': False}


def replace_pair(client, initial, desired, order):
    expected = initial.copy()
    changed = 0
    for path in order:
        if expected[path] == desired[path]:
            continue
        io.check_stopped()
        loose_guard(client)
        require(read_pair(client) == expected, 'Package pair changed before the atomic write')
        io.atomic_write(io.child(client, path), desired[path])
        expected[path] = desired[path]
        changed += 1
    require(read_pair(client) == desired, 'Final package pair readback differs')
    loose_guard(client)
    return changed


def mutate(client, action, assets):
    io.check_stopped()
    loose_guard(client)
    folder = io.child(client, BACKUP)
    io.child(client, BACKUP + '/operation.lock')
    with COLOR['operation_lock'](folder):
        loose = loose_guard(client)
        current = read_pair(client)
        state, plan, bank_readback = snapshot(client, current, assets)
        receipt = io.child(client, RECEIPT)
        was_backed = receipt.is_file()
        require(plan is not None, 'The installed artwork has no verified original index backup')
        before, after, journal = plan
        if action == 'apply' and state == 'installed':
            return status(current, state, bank_readback, loose, action, True)
        if action == 'restore' and state == 'original':
            return status(current, state, bank_readback, loose, action, was_backed)

        index_backup = io.child(client, INDEX_BACKUP)
        if index_backup.exists():
            require(index_backup.read_bytes() == before[IDX], 'Existing private index backup differs')
        else:
            require(not was_backed and state == 'original', 'Original index backup is missing')
            io.atomic_write(index_backup, before[IDX])
        io.write_json(receipt, {**journal, 'status': 'prepared', 'action': action})
        try:
            if action == 'apply':
                changed = replace_pair(client, current, after, (PKG, IDX))
                desired, final_state = after, 'installed'
            else:
                changed = replace_pair(client, current, before, (IDX, PKG))
                desired, final_state = before, 'original'
            actual = unpack(desired[PKG], desired[IDX])
            result = status(desired, final_state, actual, loose, action, True, changed)
            io.write_json(receipt, {**journal, 'status': 'applied' if action == 'apply' else 'restored', 'result': result})
        except BaseException:
            interrupted = read_pair(client)
            known_pair(interrupted, before, after)
            replace_pair(client, interrupted, before, (IDX, PKG))
            io.write_json(receipt, {**journal, 'status': 'rolled-back', 'action': action})
            raise
        return result


def operate(client, manifest, action):
    assets = artwork(manifest.resolve(strict=True))
    client = client_root(client)
    if action != 'verify':
        return mutate(client, action, assets)
    loose = loose_guard(client)
    current = read_pair(client)
    state, _, bank_readback = snapshot(client, current, assets)
    require(read_pair(client) == current and loose_guard(client) == loose,
            'Package or loose rabbit changed while verifying')
    return status(current, state, bank_readback, loose, action, io.child(client, RECEIPT).is_file())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', type=Path, required=True, help='Native client directory, default action is read-only')
    parser.add_argument('--manifest', type=Path, default=DEFAULT_MANIFEST, help='Exact packed Model 100 contract')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_true')
    mode.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    try:
        result = operate(args.client_root, args.manifest, 'apply' if args.apply else 'restore' if args.restore else 'verify')
    except (OSError, ValueError, KeyError, struct.error, zlib.error) as error:
        print(json.dumps({'error': str(error), 'nativeRuntimeVerified': False}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
