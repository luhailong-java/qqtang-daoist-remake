"""Create and exercise the travel backpack successor without changing the live client."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BASE_DIR = ROOT / 'assets/native-client-world/spring-native-travel-backpack-motion-v1/travel-backpack-motion-live-v1'
PREVIOUS = BASE_DIR / 'manifest.json'
TRANSACTION = HERE / 'fit-manifest.json'
SUCCESSOR = HERE / 'travel-backpack-anchor-fit-live-v2/manifest.json'
SELECTOR = HERE / 'snapshot-successor.json'
FIXTURE_RECEIPT = HERE / 'fit-fixture-receipt.json'
BODY = runpy.run_path(str(HERE.parent / 'classics-lin-private-body-motion-v1/prepare.py'))
IO = BODY['IO']
ORIGINALS = ROOT / '.artifacts/reference-inputs'
TOOL = ROOT / 'scripts/install-native-ui.py'
TARGETS = {f'object/npack/npack{resource}_{action}.img' for resource in (95, 96) for action in ('stand', 'walk')}
REPLACED_FIELDS = ('file', 'sha256', 'frames')


def indexed(items):
    by_path = {item['nativePath']: item for item in items}
    if len(by_path) != len(items):
        raise ValueError('Duplicate native travel backpack paths')
    return by_path


def file_sha(file):
    return IO['digest'](file.read_bytes())


def exact_ref(reference):
    return BODY['COMPOSITE']['checked_file'](reference)


def build(check):
    old = IO['read'](PREVIOUS)
    transfer = IO['read'](TRANSACTION)
    by_path = indexed(old['items'])
    fitted = indexed(transfer['items'])
    if (len(by_path) != 12 or set(fitted) != TARGETS or not TARGETS <= by_path.keys()
            or not all(item['sourceLoose'] and not item['sourcePacked'] for item in (*by_path.values(), *fitted.values()))):
        raise ValueError('The twelve world paths or bounded four-file fit scope changed')
    original = exact_ref(old['sourceContract'])
    source = indexed(IO['read'](original)['items'])
    rolling = indexed(IO['read'](exact_ref(transfer['sourceContract']))['items'])
    for native in sorted(TARGETS):
        if (by_path[native]['sourceSha256'] != source[native]['sourceSha256']
                or by_path[native]['sha256'] != fitted[native]['sourceSha256']
                or by_path[native]['sha256'] != rolling[native]['sourceSha256']
                or fitted[native]['sha256'] == by_path[native]['sha256']):
            raise ValueError(f'Original and current-owned source bindings differ at {native}')
    combined = []
    for item in old['items']:
        correction = fitted.get(item['nativePath'])
        updated = item | {key: correction[key] for key in REPLACED_FIELDS} if correction else item
        combined.append(updated)
    successor = old | {'purpose': 'Original travel backpack locomotion with corrected side attachments',
                       'items': combined}
    successor_ref = IO['json_write'](SUCCESSOR, successor, check)
    selector = {'schemaVersion': 1, 'previous': IO['record'](PREVIOUS), 'successor': successor_ref,
                'transaction': IO['record'](TRANSACTION), 'replacedNativePaths': sorted(TARGETS)}
    IO['json_write'](SELECTOR, selector, check)
    return by_path, indexed(combined)


def select_for_snapshot(client, paths, selector_file):
    selector = IO['read'](selector_file)
    old, new, transfer = (exact_ref(selector[key]) for key in ('previous', 'successor', 'transaction'))
    if old != PREVIOUS or new != SUCCESSOR or transfer != TRANSACTION:
        raise ValueError('Selector does not refer to the travel backpack replacement')
    previous, successor = IO['read'](old), IO['read'](new)
    before, after, fit = (indexed(data['items']) for data in (previous, successor, IO['read'](transfer)))
    changed = {key for key in before if before[key] != after.get(key)}
    if (len(before) != 12 or before.keys() != after.keys() or changed != set(selector['replacedNativePaths'])
            or changed != TARGETS or changed != fit.keys() or previous['sourceContract'] != successor['sourceContract']):
        raise ValueError('Selected successor does not preserve the vendor source contract and exact native scope')
    for path in changed:
        candidate = before[path] | {key: fit[path][key] for key in REPLACED_FIELDS}
        if candidate != after[path] or before[path]['sha256'] != fit[path]['sourceSha256']:
            raise ValueError(f'Successor changed more than the designated authored output at {path}')
    old_path, new_path = (path.relative_to(ROOT) for path in (old, new))
    position = [i for i, path in enumerate(paths) if (ROOT / path).resolve() in (old, new)]
    if len(position) != 1:
        raise ValueError('Baseline must include exactly one travel backpack generation')
    package_index = BODY['indexed_paths']((client / 'data/object.idx').read_bytes(),
                                          (client / 'data/object.pkg').stat().st_size)
    for path, bound in after.items():
        if path in package_index or file_sha(client / path) != bound['sha256']:
            raise ValueError(f'Selected successor art has not been installed at {path}')
    updated = list(paths)
    updated[position[0]] = new_path
    return updated


def invoke(client, operation=None):
    args = [sys.executable, '-B', str(TOOL), '--client-root', str(client), '--manifest', str(TRANSACTION)]
    if operation:
        args.append(operation)
    result = subprocess.run(args, cwd=ROOT, capture_output=True, encoding='utf-8', check=True)
    return json.loads(result.stdout)


def hash_tree(fixture):
    return {file.relative_to(fixture).as_posix(): file_sha(file) for file in fixture.rglob('*') if file.is_file()}


def fixture_test(client, before, after):
    source_package, source_index = ((ORIGINALS / name).read_bytes() for name in ('object.pkg', 'object.idx'))
    current_package_length = (client / 'data/object.pkg').stat().st_size
    current_index = BODY['indexed_paths']((client / 'data/object.idx').read_bytes(), current_package_length)
    art = {}
    successor_live = set()
    for path, item in before.items():
        current = (client / path).read_bytes()
        current_hash = IO['digest'](current)
        if path in current_index or current_hash not in (item['sha256'], after[path]['sha256']):
            raise ValueError(f'The fixture needs the exact active before art without a packed shadow at {path}')
        if current_hash == item['sha256']:
            art[path] = current
        else:
            art[path] = exact_ref(item).read_bytes()
            successor_live.add(path)
    if successor_live and successor_live != TARGETS:
        raise ValueError('The selected client has a partially applied travel backpack successor')
    verifier = runpy.run_path(str(ROOT / 'scripts/verify-native-client-art.py'))['verify']
    with ZipFile(BODY['ARCHIVE']) as archive:
        executable = archive.read(BODY['PREFIX'] + 'Client.exe')
    if file_sha(client / 'Client.exe') != IO['digest'](executable):
        raise ValueError('Selected client executable differs from the pinned asset reader')
    with TemporaryDirectory(dir=ROOT / '.artifacts', prefix='linghu-travel-strap-fixture-') as directory:
        fixture = Path(directory).resolve(strict=True)
        if fixture.parent != (ROOT / '.artifacts').resolve(strict=True):
            raise ValueError('Isolated fixture must stay beneath the ignored artifacts folder')
        contents = {'Client.exe': executable, 'data/object.pkg': source_package, 'data/object.idx': source_index,
                    'do-not-execute.txt': b'Static native art fixture. No executable is launched.', **art}
        for path, payload in contents.items():
            file = fixture / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(payload)
        baseline = hash_tree(fixture)
        previous = verifier(fixture, [PREVIOUS])
        preflight = invoke(fixture)
        if preflight['patchedLooseResources'] != len(TARGETS) or preflight['patchedPackedResources'] or hash_tree(fixture) != baseline:
            raise ValueError('Guarded fixture preflight changed the wrong scope')
        try:
            select_for_snapshot(fixture, [PREVIOUS], SELECTOR)
        except ValueError as error:
            if 'has not been installed' not in str(error):
                raise
        else:
            raise ValueError('Unapplied fit was selected as active')
        started = invoke(fixture, '--apply')
        if not started['applied']:
            raise ValueError('First isolated apply did not occur')
        installed = hash_tree(fixture)
        expected = baseline | {path: after[path]['sha256'] for path in TARGETS}
        if installed != expected:
            raise ValueError('Isolated application did not change exactly the four fit files')
        repeated = invoke(fixture, '--apply')
        if not repeated['alreadyInstalled'] or hash_tree(fixture) != installed:
            raise ValueError('Second isolated apply must be idempotent')
        selected = select_for_snapshot(fixture, [PREVIOUS], SELECTOR)
        if select_for_snapshot(fixture, selected, SELECTOR) != selected:
            raise ValueError('Applied manifest successor selection changed on repeat')
        verified = verifier(fixture, [ROOT / path for path in selected])
        if (verified['nativeResources'], verified['nonemptyPositions']) != (12, 288):
            raise ValueError('Standard readback did not cover the complete travel group')
        restored = invoke(fixture, '--restore')
        if restored['restoredFiles'] != len(TARGETS) or hash_tree(fixture) != baseline:
            raise ValueError('Isolated restore did not restore exact owned before bytes')
        verifier(fixture, [PREVIOUS])
    return {'schemaVersion': 1, 'actualInstallation': False, 'transaction': IO['record'](TRANSACTION),
            'selector': IO['record'](SELECTOR), 'successor': IO['record'](SUCCESSOR),
            'standardReadback': {'beforePaths': previous['nativeResources'], 'afterPaths': verified['nativeResources'],
                                 'afterDecodedPositions': verified['nonemptyPositions']},
            'fixture': {'preflight': True, 'secondApplyIdempotent': True, 'rollbackExact': True,
                        'unrelatedFilesUnchanged': True, 'selectorVerifiedBeforeAndAfter': True,
                        'changedLooseFiles': {path: {'before': before[path]['sha256'], 'after': after[path]['sha256']}
                                              for path in sorted(TARGETS)}}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', required=True, type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    before, after = build(args.check)
    evidence = fixture_test(args.client.resolve(strict=True), before, after)
    IO['json_write'](FIXTURE_RECEIPT, evidence, args.check)
    print('Four files applied, reapplied and restored in isolation. The standard successor readback covers twelve paths.')


if __name__ == '__main__':
    main()
