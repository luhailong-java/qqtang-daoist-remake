"""Install, verify or restore the pinned original Spring intro on QQTang-Local."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOADING = runpy.run_path(str(ROOT / 'scripts/native-loading-movie.py'))
INTRO = runpy.run_path(str(HERE / 'prepare.py'))
NATIVE_UI = runpy.run_path(str(ROOT / 'scripts/install-native-ui.py'))
bounded, atomic, sha = (LOADING[name] for name in ('bounded', 'atomic', 'sha'))
SOURCE = json.loads((HERE / 'source-envelope.json').read_bytes())
SOURCE_SHA = SOURCE['sourceSha256']
MOVIE = HERE / 'QQT2.wmv'
CLIENT_SHA = LOADING['CLIENT_SHA']


def candidate():
    INTRO['check_movie'](None)
    return MOVIE.read_bytes()


def inspect(client, action):
    client = bounded(client, client.absolute().anchor)
    executable = bounded(client / 'Client.exe', client)
    if sha(executable.read_bytes()) != CLIENT_SHA:
        raise ValueError('Client.exe does not match the target QQTang-Local build')
    target = bounded(client / 'QQT2.wmv', client)
    if target.name != SOURCE['nativePath']:
        raise ValueError('The pinned startup media path changed')
    replacement = candidate()
    installed_sha = sha(replacement)
    current = target.read_bytes()
    current_sha = sha(current)
    if current_sha not in (SOURCE_SHA, installed_sha):
        raise ValueError('The installed intro is neither the pinned original nor the Spring replacement')

    slot = sha(str(client).encode('utf-8'))[:16]
    backup_root = ROOT / '.artifacts/native-client-startup-backup/intro-v1'
    original = bounded(backup_root / slot / 'QQT2.wmv', ROOT)
    existing_backup = original.read_bytes() if original.exists() else None
    if existing_backup is not None and sha(existing_backup) != SOURCE_SHA:
        raise ValueError('The existing original backup failed its SHA-256 check')
    if current_sha == installed_sha and existing_backup is None:
        raise ValueError('The installed replacement has no matching original backup')
    changed = False

    if action != 'verify':
        NATIVE_UI['check_stopped']()
        if action == 'apply' and current_sha == SOURCE_SHA:
            if existing_backup is None:
                atomic(original, current)
            if sha(original.read_bytes()) != SOURCE_SHA:
                raise ValueError('Original media backup verification failed')
            desired = replacement
        elif action == 'restore' and current_sha == installed_sha:
            desired = existing_backup
        else:
            desired = current
        if desired != current:
            if target.read_bytes() != current:
                raise ValueError('Startup media changed during verification')
            atomic(target, desired)
            if target.read_bytes() != desired:
                raise ValueError('Startup media changed concurrently after the atomic replacement')
            changed = True

    final_sha = sha(target.read_bytes())
    if final_sha not in (SOURCE_SHA, installed_sha):
        raise ValueError('Unrecognized media at final readback')
    final_client_sha = sha(executable.read_bytes())
    return {
        'schemaVersion': 1,
        'verifiedAt': datetime.now(timezone.utc).isoformat(),
        'clientRootAlias': 'QQTang-Local/runtime/client-patched',
        'action': action,
        'nativePath': target.name,
        'changed': changed,
        'state': 'installed' if final_sha == installed_sha else 'original',
        'sourceSha256': SOURCE_SHA,
        'actualSha256': final_sha,
        'replacementSha256': installed_sha,
        'originalBackupVerified': original.is_file() and sha(original.read_bytes()) == SOURCE_SHA,
        'backupFolderRelativeToProject': original.parent.relative_to(ROOT).as_posix(),
        'clientExeSha256': final_client_sha,
        'clientExeUnchanged': final_client_sha == CLIENT_SHA,
        'sourceProgramsExecuted': False,
        'nativeRuntimeVerified': False,
        'userVisualAccepted': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', required=True, type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--apply', action='store_true')
    group.add_argument('--restore', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    receipt = bounded(ROOT / args.output, ROOT) if args.output else None
    if receipt and receipt.exists():
        parser.error('the specified receipt already exists')
    mode = 'apply' if args.apply else 'restore' if args.restore else 'verify'
    data = (json.dumps(inspect(args.client_root, mode), ensure_ascii=False, indent=2) + '\n').encode()
    if receipt:
        atomic(receipt, data)
    print(data.decode(), end='')


if __name__ == '__main__':
    main()
