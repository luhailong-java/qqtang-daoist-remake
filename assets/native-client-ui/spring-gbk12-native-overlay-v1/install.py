"""Verify, install or restore the pinned QQTang-Local GBK12 art asset."""

import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import runpy

from prepare import ROOT, TARGET, check_bitmap, digest, plan_inputs, read_pinned, require


LOADING = runpy.run_path(str(ROOT / 'scripts/native-loading-movie.py'))
COLOR = runpy.run_path(str(ROOT / 'scripts/native-ui-color-data.py'))
bounded, atomic = (LOADING[name] for name in ('bounded', 'atomic'))
operation_lock = COLOR['operation_lock']
check_stopped = COLOR['io'].check_stopped
DEFAULT_BACKUP_ROOT = ROOT / '.artifacts/native-client-ui-backup/spring-gbk12-native-overlay-v1'


def inspect_state(client, target, plan):
    for name, sha in plan['verifiedClientComponents'].items():
        read_pinned(bounded(client / name, client), sha)
    raw = target.read_bytes()
    current = digest(raw)
    states = {plan['before']['sha256']: 'original', plan['after']['sha256']: 'installed'}
    require(current in states, 'The selected font bytes are unknown')
    return raw, states[current]


def operate(client_root, action='verify', backup_root=DEFAULT_BACKUP_ROOT):
    require(action in ('verify', 'apply', 'restore'), 'Unknown overlay action')
    plan, manifest, _, replacement = plan_inputs()
    check_bitmap(replacement, manifest)
    client = bounded(client_root, client_root.absolute().anchor)
    target = bounded(client / TARGET, client)
    initial, state = inspect_state(client, target, plan)
    client_key = digest(os.path.normcase(str(client)).encode())[:16]
    slot = bounded(backup_root / client_key, backup_root.absolute().anchor)
    original_path = bounded(slot / 'original-GBK12.bmp', slot)
    if action != 'verify':
        check_stopped()
        bounded(slot / 'operation.lock', slot)
    lock = nullcontext() if action == 'verify' else operation_lock(slot)
    with lock:
        if action != 'verify':
            target = bounded(client / TARGET, client)
            initial, state = inspect_state(client, target, plan)
            original_path = bounded(slot / 'original-GBK12.bmp', slot)
        original = read_pinned(original_path, plan['before']['sha256']) if original_path.exists() else None
        changed = False
        if action != 'verify':
            if state == 'installed':
                require(original is not None, 'The installed font lacks a hash-matched original backup')
            desired = replacement if action == 'apply' else original
            if action == 'apply' and original is None:
                atomic(original_path, initial)
                original = read_pinned(original_path, plan['before']['sha256'])
            if desired is not None and desired != initial:
                check_stopped()
                require(bounded(target, client).read_bytes() == initial, 'Font changed during preflight')
                try:
                    atomic(target, desired)
                    written, state = inspect_state(client, target, plan)
                    require(written == desired, 'Font write readback differs')
                except (OSError, ValueError):
                    # Never replace a competing writer's unknown bytes.
                    if bounded(target, client).read_bytes() == desired:
                        atomic(target, initial)
                    raise
                changed = True
        final, state = inspect_state(client, target, plan)
    return {
        'schemaVersion': 1, 'action': action, 'state': state, 'changed': changed, 'target': TARGET,
        'clientAlias': 'selected-client-' + client_key, 'actualSha256': digest(final),
        'sourceSha256': plan['before']['sha256'], 'replacementSha256': plan['after']['sha256'],
        'backupVerified': original is not None, 'clientComponentsUnchanged': True,
        'sourceProgramsExecuted': False, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', required=True, type=Path)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument('--apply', action='store_true')
    actions.add_argument('--restore', action='store_true')
    options = parser.parse_args()
    action = 'apply' if options.apply else 'restore' if options.restore else 'verify'
    print(json.dumps(operate(options.client_root, action), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
