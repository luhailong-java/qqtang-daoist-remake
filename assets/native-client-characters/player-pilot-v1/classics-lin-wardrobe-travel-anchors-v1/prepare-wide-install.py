"""Build, validate and fixture-test the eight exact travel strap window updates."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE / 'prepare-install.py'))
ROOT, IO, BODY = (BASE[key] for key in ('ROOT', 'IO', 'BODY'))
PREVIOUS = BASE['SUCCESSOR']
AUTHORED = ROOT / 'assets/native-client-world/spring-native-travel-lower-straps-v1/manifest.json'
TRANSACTION = HERE / 'wide-side-fit-transaction-v1/manifest.json'
SOURCE = TRANSACTION.with_name('source-contract.json')
SUCCESSOR = HERE / 'travel-backpack-anchor-fit-live-v3/manifest.json'
SELECTOR = HERE / 'wide-snapshot-successor.json'
RECEIPT = HERE / 'wide-fit-fixture-receipt.json'
TARGETS = runpy.run_path(str(ROOT / 'scripts/native-travel-window-extension.py'))['ALLOWED']
FIELDS = ('file', 'sha256', 'frames')
indexed, exact_ref = BASE['indexed'], BASE['exact_ref']


def successor_item(old, patch):
    return old | {key: patch[key] for key in FIELDS} | {'travelBackpackWindowExtension': True}


def build(check):
    old = IO['read'](PREVIOUS)
    previous = indexed(old['items'])
    candidates = indexed(IO['read'](AUTHORED)['items'])
    if len(previous) != 12 or set(candidates) != TARGETS or not TARGETS <= previous.keys():
        raise ValueError('Expected exactly eight existing wardrobe paths in the twelve-resource active group')
    vendor = indexed(IO['read'](exact_ref(old['sourceContract']))['items'])
    files, metadata = [], []
    for path in sorted(TARGETS):
        donor, candidate = previous[path], candidates[path]
        bytes_before = exact_ref(donor).read_bytes()
        if (candidate['sourceSha256'] != donor['sha256'] or candidate['sha256'] == donor['sha256']
                or vendor[path]['sourceSha256'] != donor['sourceSha256']
                or not donor['sourceLoose'] or donor['sourcePacked']):
            raise ValueError(f'Unexpected original or deployed travel donor at {path}')
        exact_ref(candidate)
        inspected, _ = BODY['NATIVE']['inspect_native'](bytes_before, metadata_only=True)
        entry = {'nativePath': path, 'sourceSha256': donor['sha256'], 'sourceLoose': True, 'sourcePacked': False}
        metadata.append(entry | {'metadata': inspected})
        files.append(successor_item(entry, candidate))
    contract = IO['json_write'](SOURCE, {'schemaVersion': 1, 'items': metadata,
                                       'authoredManifest': IO['record'](AUTHORED)}, check)
    tx = IO['json_write'](TRANSACTION, {'schemaVersion': 1, 'sourceContract': contract, 'items': files}, check)
    combined = [successor_item(item, candidates[item['nativePath']]) if item['nativePath'] in TARGETS else item
                for item in old['items']]
    combined_ref = IO['json_write'](SUCCESSOR, old | {'items': combined}, check)
    IO['json_write'](SELECTOR, {'schemaVersion': 1, 'kind': 'travel-backpack-wide-side-fit',
                              'previous': IO['record'](PREVIOUS), 'successor': combined_ref, 'transaction': tx,
                              'replacedNativePaths': sorted(TARGETS)}, check)
    return previous, indexed(combined)


def select_for_snapshot(client, paths, selector_file):
    selector = IO['read'](selector_file)
    old, new, tx = (exact_ref(selector[key]) for key in ('previous', 'successor', 'transaction'))
    if (old, new, tx) != (PREVIOUS, SUCCESSOR, TRANSACTION) or set(selector['replacedNativePaths']) != TARGETS:
        raise ValueError('Snapshot selector is outside the exact wide travel fit')
    prior, combined = IO['read'](old), IO['read'](new)
    a, b, patch = (indexed(data['items']) for data in (prior, combined, IO['read'](tx)))
    if (set(a) != set(b) or len(a) != 12 or set(patch) != TARGETS
            or a.keys() != b.keys() or prior['sourceContract'] != combined['sourceContract']
            or {key for key in a if a[key] != b[key]} != TARGETS):
        raise ValueError('Combined twelve-file successor dropped or broadened its native scope')
    for path in TARGETS:
        if patch[path]['sourceSha256'] != a[path]['sha256'] or b[path] != successor_item(a[path], patch[path]):
            raise ValueError(f'Wide strap did not supersede the exact previous output: {path}')
    idx = BODY['indexed_paths']((client / 'data/object.idx').read_bytes(),
                                  (client / 'data/object.pkg').stat().st_size)
    if any(path in idx or BASE['file_sha'](client / path) != item['sha256'] for path, item in b.items()):
        raise ValueError('Exact active wide travel successor is incomplete or shadowed')
    positions = [i for i, path in enumerate(paths) if (ROOT / path).resolve() in (old, new)]
    if len(positions) != 1:
        raise ValueError('Snapshot needs exactly one previous or current travel group')
    updated = list(paths)
    updated[positions[0]] = new.relative_to(ROOT)
    return updated


def invoke(fixture, operation=None):
    command = [sys.executable, '-B', str(BASE['TOOL']), '--client-root', str(fixture), '--manifest', str(TRANSACTION)]
    if operation:
        command.append(operation)
    report = subprocess.run(command, cwd=ROOT, capture_output=True, encoding='utf-8', check=True)
    return json.loads(report.stdout)


def check_binding_guards():
    installer = runpy.run_path(str(BASE['TOOL']))
    manifest, contract = IO['read'](TRANSACTION), IO['read'](SOURCE)
    item = manifest['items'][0]
    source = indexed(contract['items'])[item['nativePath']]
    unauthorized = [
        ({k: v for k, v in item.items() if k != 'travelBackpackWindowExtension'}, source),
        (item | {'nativePath': 'object/npack/npack95_stand.img'}, source | {'nativePath': 'object/npack/npack95_stand.img'}),
    ]
    for patch, registered in unauthorized:
        try:
            installer['native_replacement'](patch, registered)
        except ValueError:
            continue
        raise ValueError('Unmarked or unlisted travel geometry widening was accepted')


def fixture_test(client, before, after):
    check_binding_guards()
    mounts = {}
    idx = BODY['indexed_paths']((client / 'data/object.idx').read_bytes(), (client / 'data/object.pkg').stat().st_size)
    seen_new = set()
    for path, previous in before.items():
        payload = (client / path).read_bytes()
        sha = IO['digest'](payload)
        if path in idx or sha not in (previous['sha256'], after[path]['sha256']):
            raise ValueError(f'Unexpected active source hash or packed shadow: {path}')
        if sha != previous['sha256']:
            seen_new.add(path)
            payload = exact_ref(previous).read_bytes()
        mounts[path] = payload
    if seen_new and seen_new != TARGETS:
        raise ValueError('The actual client is midway through the wide travel fit')
    with ZipFile(BODY['ARCHIVE']) as archive:
        executable = archive.read(BODY['PREFIX'] + 'Client.exe')
    if BASE['file_sha'](client / 'Client.exe') != IO['digest'](executable):
        raise ValueError('Fixture readback requires the fixed native client')
    before_refs = {path: row['sha256'] for path, row in before.items()}
    after_refs = {path: row['sha256'] for path, row in after.items()}
    verify = runpy.run_path(str(ROOT / 'scripts/verify-native-client-art.py'))['verify']
    with TemporaryDirectory(prefix='travel-wide-strap-fixture-', dir=ROOT / '.artifacts') as directory:
        fixture = Path(directory).resolve(strict=True)
        if fixture.parent != (ROOT / '.artifacts').resolve(strict=True):
            raise ValueError('Fixture escaped the ignored artifacts directory')
        stock = {f'data/{name}': (BASE['ORIGINALS'] / name).read_bytes() for name in ('object.pkg', 'object.idx')}
        for path, data in (stock | {'Client.exe': executable} | mounts).items():
            target = fixture / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        start = BASE['hash_tree'](fixture)
        initial = verify(fixture, [PREVIOUS])
        try:
            select_for_snapshot(fixture, [PREVIOUS], SELECTOR)
        except ValueError as error:
            if 'incomplete or shadowed' not in str(error):
                raise
        else:
            raise ValueError('Unapplied wide travel successor was selected')
        gate = invoke(fixture)
        if gate['patchedLooseResources'] != len(TARGETS) or gate['patchedPackedResources']:
            raise ValueError('Guarded preflight is not confined to the eight loose travel files')
        if not invoke(fixture, '--apply')['applied'] or not invoke(fixture, '--apply')['alreadyInstalled']:
            raise ValueError('Isolated apply did not complete idempotently')
        if BASE['hash_tree'](fixture) != start | after_refs:
            raise ValueError('Isolated wide fit changed unrelated files')
        selected = select_for_snapshot(fixture, [PREVIOUS], SELECTOR)
        replaced = verify(fixture, [ROOT / path for path in selected])
        if (initial['nativeResources'], replaced['nativeResources'], replaced['nonemptyPositions']) != (12, 12, 288):
            raise ValueError('Standard native verifier did not read back all twelve wardrobe resources')
        if invoke(fixture, '--restore')['restoredFiles'] != len(TARGETS) or BASE['hash_tree'](fixture) != start | before_refs:
            raise ValueError('Isolated rollback did not restore the exact prior owned art')
        verify(fixture, [PREVIOUS])
    return {'schemaVersion': 1, 'actualInstallation': False, 'transaction': IO['record'](TRANSACTION),
            'successor': IO['record'](SUCCESSOR), 'selector': IO['record'](SELECTOR),
            'isolatedIdempotence': True, 'isolatedRestoreExact': True, 'unrelatedFilesUnchanged': True,
            'unlistedAndUnmarkedGeometryRejected': True,
            'standardReadback': {'nativeResources': 12, 'nonemptyPositions': 288},
            'changedPaths': sorted(TARGETS)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', type=Path, required=True)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    before, after = build(args.check)
    IO['json_write'](RECEIPT, fixture_test(args.client.resolve(strict=True), before, after), args.check)
    print('Eight guarded window updates applied, verified and restored in isolation. Twelve successor paths decoded.')


if __name__ == '__main__':
    main()
