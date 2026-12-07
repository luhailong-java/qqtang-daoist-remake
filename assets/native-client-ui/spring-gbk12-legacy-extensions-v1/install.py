"""Install or restore the project-authored GBK12 extension bitmap."""

import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import runpy

from prepare import BASE, BASE_SHA, HERE, ROOT, digest, materialize, pinned, require


file_io = runpy.run_path(str(ROOT / 'scripts/native-loading-movie.py'))
color_io = runpy.run_path(str(ROOT / 'scripts/native-ui-color-data.py'))
bounded, atomic = file_io['bounded'], file_io['atomic']
operation_lock = color_io['operation_lock']
check_stopped = color_io['io'].check_stopped
LOCK_ROOT = ROOT / '.artifacts/native-client-ui-backup/spring-gbk12-native-overlay-v1'


def inspect(client, manifest):
    for name, sha in manifest['verifiedClientComponents'].items():
        pinned(bounded(client / name, client), sha)
    target = bounded(client / manifest['target'], client)
    data = target.read_bytes()
    require(digest(data) in (BASE_SHA, manifest['bmpSha256']), 'Unrecognized current GBK12 bitmap')
    return target, data


def apply_bitmap(client, action, lock_root=LOCK_ROOT):
    require(action in ('verify', 'apply', 'restore'), 'Unknown action')
    replacement, _, manifest = materialize(json.loads((HERE / 'glyphs.json').read_bytes()))
    require(replacement == pinned(HERE / 'GBK12.bmp', manifest['bmpSha256']), 'Frozen replacement differs')
    require(json.loads((HERE / 'manifest.json').read_bytes()) == manifest, 'Frozen contract differs')
    base = pinned(BASE / 'GBK12.bmp', BASE_SHA)
    client = bounded(client, client.absolute().anchor)
    client_key = digest(os.path.normcase(str(client)).encode())[:16]
    folder = bounded(lock_root / client_key, lock_root.absolute().anchor)
    if action != 'verify':
        bounded(folder / 'operation.lock', folder)
    lock = nullcontext() if action == 'verify' else operation_lock(folder)
    with lock:
        target, current = inspect(client, manifest)
        desired = {'verify': current, 'apply': replacement, 'restore': base}[action]
        if desired != current:
            check_stopped()
            require(target.read_bytes() == current, 'Font changed during preflight')
            try:
                atomic(target, desired)
                _, actual = inspect(client, manifest)
                require(actual == desired, 'Installed font readback differs')
            except (OSError, ValueError):
                if bounded(target, client).read_bytes() == desired:
                    atomic(target, current)
                raise
        _, actual = inspect(client, manifest)
    require(actual == desired, 'Final font changed during verification')
    return {
        'schemaVersion': 1, 'action': action, 'changed': actual != current, 'target': manifest['target'],
        'clientAlias': f'selected-client-{client_key}', 'actualSha256': digest(actual), 'bytes': len(actual),
        'rollbackSha256': BASE_SHA, 'installed': actual == replacement,
        'clientComponentsUnchanged': True, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', type=Path, required=True)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument('--apply', action='store_true')
    actions.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    action = 'apply' if args.apply else 'restore' if args.restore else 'verify'
    print(json.dumps(apply_bitmap(args.client_root, action), indent=2))


if __name__ == '__main__':
    main()
