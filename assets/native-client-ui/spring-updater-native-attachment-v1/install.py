"""Apply or restore only the fixed updater's original bitmap, without running it."""

import argparse
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory, NamedTemporaryFile
from zipfile import ZipFile
import json
import os
import runpy
import subprocess


HERE = Path(__file__).resolve().parent
ASSEMBLY = runpy.run_path(str(HERE / 'prepare.py'))
ROOT = ASSEMBLY['ROOT']
need, digest = ASSEMBLY['need'], ASSEMBLY['digest']
BACKUP = ROOT / '.artifacts/native-client-ui-backup/spring-updater-native-attachment-v1'
CLIENT_SHA = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'
UPDATER = 'QQTLiveUpdate.exe'
FIXTURE = HERE / 'transaction-fixture-receipt.json'


def freeze(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def checked_file(path):
    need(path.is_file() and not path.is_symlink()
         and not getattr(path.stat(), 'st_file_attributes', 0) & 0x400,
         f'The expected ordinary native file is unavailable: {path.name}')
    return path.read_bytes()


def check_stopped():
    if os.name == 'nt':
        matches = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {UPDATER}', '/FO', 'CSV', '/NH'],
                                 capture_output=True, check=True)
        need(b'"qqtliveupdate.exe"' not in matches.stdout.lower(), f'Close {UPDATER} before changing its bitmap')


def write_temp(path, data, expected):
    temporary = None
    try:
        with NamedTemporaryFile(prefix=path.name + '.', suffix='.tmp', dir=path.parent, delete=False) as staged:
            temporary = Path(staged.name)
            staged.write(data)
            staged.flush()
            os.fsync(staged.fileno())
        need(temporary.read_bytes() == data, f'Staged bytes differ for {path.name}')
        actual = checked_file(path) if path.exists() else None
        need(actual == expected, f'{path.name} changed during staging')
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


@contextmanager
def lock(backup):
    backup.mkdir(parents=True, exist_ok=True)
    marker = backup / 'apply-or-restore.lock'
    with marker.open('x', encoding='ascii') as stream:
        stream.write(str(os.getpid()) + '\n')
    try:
        yield
    finally:
        marker.unlink()


def operate(client_root, mode, backup_root=BACKUP, process_guard=check_stopped):
    contract, _, _, art = ASSEMBLY['load_art']()
    pinned = json.loads(ASSEMBLY['RECEIPT'].read_bytes())
    source_hash = contract['sourceExecutableSha256']
    installed_hash = pinned['candidateExecutableSha256']
    client_root = client_root.resolve(strict=True)
    client = client_root / 'Client.exe'
    updater = client_root / UPDATER
    need(digest(checked_file(client)) == CLIENT_SHA, 'Expected the fixed paired Client.exe')
    current_hash = digest(checked_file(updater))
    need(current_hash in (source_hash, installed_hash), 'The updater matches neither the original nor the artwork assembly')
    if mode == 'verify':
        return {'clientExeSha256': CLIENT_SHA, 'updaterSha256': current_hash,
                'bitmapInstalled': current_hash == installed_hash, 'changed': False, 'nativeRuntimeVerified': False}
    process_guard()
    key = digest(str(client_root).casefold().encode('utf-8'))[:16]
    backup = backup_root / key
    original_path = backup / 'original' / UPDATER
    receipt_path = backup / 'receipt.json'
    with lock(backup):
        current = checked_file(updater)
        need(digest(current) == current_hash, 'Updater changed while acquiring the operation lock')
        original = checked_file(original_path) if original_path.exists() else None
        if original is None:
            need(mode == 'apply' and current_hash == source_hash, 'The verified original updater backup is unavailable')
            original = current
        need(digest(original) == source_hash, 'Original updater backup SHA-256 differs')
        candidate, evidence = ASSEMBLY['assemble'](original, contract, art)
        need(evidence['candidateExecutableSha256'] == installed_hash, 'Assembled target SHA-256 differs')
        if not original_path.exists():
            original_path.parent.mkdir(exist_ok=True)
            write_temp(original_path, original, None)
        desired = candidate if mode == 'apply' else original
        changed = current != desired
        if changed:
            process_guard()
            write_temp(updater, desired, current)
        actual = checked_file(updater)
        need(actual == desired and checked_file(original_path) == original and digest(checked_file(client)) == CLIENT_SHA,
             'Updater transaction readback differs')
        receipt = {'schemaVersion': 1, 'clientRoot': str(client_root), 'asset': UPDATER, 'mode': mode,
                   'changed': changed, 'beforeSha256': current_hash, 'afterSha256': digest(actual),
                   'backupSha256': source_hash, 'clientExeUnchanged': True,
                   'bitmapInstalled': mode == 'apply', 'nativeRuntimeVerified': False}
        previous_receipt = checked_file(receipt_path) if receipt_path.exists() else None
        write_temp(receipt_path, freeze(receipt), previous_receipt)
    return receipt


def fixture(check):
    contract, _, _, _ = ASSEMBLY['load_art']()
    archive = ROOT / contract['sourceArchive']['file']
    with ZipFile(archive) as fixed:
        source = fixed.read(ASSEMBLY['MEMBER'])
        client = fixed.read(ASSEMBLY['MEMBER'].replace(UPDATER, 'Client.exe'))
    with TemporaryDirectory(prefix='linghu-updater-bitmap-') as folder:
        fixture_root = Path(folder) / 'client'
        backup = Path(folder) / 'backups'
        fixture_root.mkdir()
        (fixture_root / UPDATER).write_bytes(source)
        (fixture_root / 'Client.exe').write_bytes(client)
        events = [operate(fixture_root, name, backup, lambda: None)
                  for name in ('verify', 'apply', 'apply', 'verify', 'restore', 'restore', 'verify')]
        need([x['bitmapInstalled'] for x in events] == [False, True, True, True, False, False, False]
             and [x['changed'] for x in events] == [False, True, False, False, True, False, False]
             and checked_file(fixture_root / UPDATER) == source
             and checked_file(fixture_root / 'Client.exe') == client,
             'Isolated updater install-repeat-restore sequence failed')
        key = digest(str(fixture_root.resolve()).casefold().encode('utf-8'))[:16]
        original_path = backup / key / 'original' / UPDATER
        need(checked_file(original_path) == source, 'Fixture backup bytes differ')

        def reject(mode, explanation):
            try:
                operate(fixture_root, mode, backup, lambda: None)
            except ValueError as error:
                need(explanation in str(error), 'Unexpected error while verifying rejection')
            else:
                raise ValueError('The updater accepted changed source or backup bytes')

        altered = source + b'fixture changed bytes'
        target = fixture_root / UPDATER
        target.write_bytes(altered)
        reject('apply', 'matches neither')
        need(checked_file(target) == altered and checked_file(original_path) == source,
             'Rejection wrote to the changed updater or its backup')
        target.write_bytes(source)
        original_path.write_bytes(altered)
        reject('restore', 'backup SHA-256 differs')
        need(checked_file(target) == source and checked_file(original_path) == altered,
             'Rejection wrote to the updater or the changed backup')
        report = {'schemaVersion': 1, 'sequence': [x.get('mode', 'verify') for x in events],
                  'changed': [x['changed'] for x in events], 'bitmapInstalled': [x['bitmapInstalled'] for x in events],
                  'sourceUpdaterSha256': digest(source), 'installedUpdaterSha256': events[1]['afterSha256'],
                  'restoredUpdaterSha256': events[-1]['updaterSha256'], 'clientExeUnchanged': True,
                  'backupPreservedByteExact': True, 'changedUpdaterAndBackupRejectedWithoutWrites': True,
                  'nativeRuntimeVerified': False}
    encoded = freeze(report)
    if check:
        need(FIXTURE.read_bytes() == encoded, 'Updater transaction fixture receipt differs')
    else:
        FIXTURE.write_bytes(encoded)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', type=Path)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument('--apply', action='store_true')
    actions.add_argument('--restore', action='store_true')
    actions.add_argument('--verify-client', action='store_true')
    actions.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.fixture:
        if args.client_root:
            parser.error('Fixture mode uses its own temporary client')
        report = fixture(args.check)
    else:
        if not args.client_root or args.check:
            parser.error('Supply --client-root. --check applies to --fixture.')
        mode = 'apply' if args.apply else 'restore' if args.restore else 'verify'
        report = operate(args.client_root, mode)
    print(json.dumps(report, ensure_ascii=True))


if __name__ == '__main__':
    main()
