"""Exercise native art installation only in the fixed, nonexecuting local fixture.

The original client is never started. This tool deliberately does not relax the
real-client verifier's requirement that Client.exe match the supplied archive.
"""
import argparse
from datetime import date
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

import PIL
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / '.artifacts/native-ui-install-smoke/runtime/client-patched'
STUB = b'fixture marker only; never executed'
DEFAULT_MANIFEST = ROOT / 'assets/native-client-bundle/review-v1/manifest.json'
DEFAULT_OUTPUT = ROOT / 'docs/native-ui-install-fixture-20261115.json'
SOURCE_ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_PREFIX = 'QQTang-Local/runtime/client-patched/'
spec = importlib.util.spec_from_file_location('fixture_native_installer', ROOT / 'scripts/install-native-ui.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bounded(path, base=ROOT, exists=True):
    """Reject every reparse component before resolving, including the base itself."""
    path = Path(os.path.abspath(path))
    if not path.is_relative_to(base):
        raise ValueError(f'Fixture operation escapes its allowed directory: {path}')
    for component in (path, *path.parents):
        if component.is_symlink() or (component.exists() and
                getattr(component.stat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError(f'Reparse point in fixture operation: {component}')
    resolved = path.resolve(strict=exists)
    if resolved != path or not resolved.is_relative_to(base):
        raise ValueError('Fixture path changed while resolving')
    return resolved


def record(path):
    path = bounded(path)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def checked(entry):
    path = bounded(ROOT / entry['file'])
    if sha(path.read_bytes()) != entry['sha256']:
        raise ValueError(f'Fixture input hash differs: {entry["file"]}')
    return path


def snapshot(client):
    found = {}
    for directory, directories, filenames in os.walk(client, followlinks=False):
        bounded(Path(directory), client)
        for name in directories:
            bounded(Path(directory) / name, client)
        for name in filenames:
            path = bounded(Path(directory) / name, client)
            found[path.relative_to(client).as_posix()] = sha(path.read_bytes())
    return found


def protect_stub(client):
    if bounded(client / 'Client.exe', client).read_bytes() != STUB:
        raise ValueError('Only the exact 35-byte nonexecuting fixture stub is allowed')


def invoke(client, manifest_path, mode):
    protect_stub(client)
    installer.check_stopped()
    result = subprocess.run(
        [sys.executable, '-B', str(ROOT / 'scripts/install-native-ui.py'),
         '--client-root', str(client), '--manifest', str(manifest_path), mode],
        cwd=ROOT, check=False, capture_output=True, text=True, encoding='utf-8')
    protect_stub(client)
    if result.returncode:
        raise RuntimeError(f'Fixture installer {mode} failed: {result.stderr.strip()}')
    reports = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    if not reports:
        raise ValueError('Fixture installer returned no JSON report')
    return reports


def fill_missing_loose_sources(client, manifest, contract):
    """Only import missing source data, never overwrite an existing fixture file."""
    pending = [item for item in manifest['items']
               if item['sourceLoose'] and not bounded(client / item['nativePath'], client, exists=False).exists()]
    if not pending:
        return []
    archive_path = bounded(SOURCE_ARCHIVE)
    if sha(archive_path.read_bytes()) != contract['sourceArchiveSha256']:
        raise ValueError('Fixture source ZIP differs from the pinned source archive')
    hydrated = []
    with zipfile.ZipFile(archive_path) as archive:
        for item in pending:
            content = archive.read(ARCHIVE_PREFIX + item['nativePath'])
            if sha(content) != item['sourceSha256']:
                raise ValueError('Missing loose fixture source differs from the pinned source')
            target = bounded(client / item['nativePath'], client, exists=False)
            target.parent.mkdir(parents=True, exist_ok=True)
            bounded(target.parent, client)
            with target.open('xb') as output:
                output.write(content)
            if target.read_bytes() != content:
                raise ValueError('Hydrated loose fixture source differs')
            hydrated.append({'nativePath': item['nativePath'], 'sha256': sha(content)})
    return hydrated


def readback(client, manifest, contract, expected_files, original_files):
    for name, content in expected_files.items():
        if bounded(client / name, client).read_bytes() != content:
            raise ValueError(f'Fixture installed file differs: {name}')
    current_files = snapshot(client)
    if current_files.keys() != original_files.keys():
        raise ValueError('Fixture installation added or removed a file')
    for name, digest in original_files.items():
        if name not in expected_files and current_files[name] != digest:
            raise ValueError(f'An unrelated fixture file changed: {name}')
    package = bounded(client / 'data/object.pkg', client).read_bytes()
    index = bounded(client / 'data/object.idx', client).read_bytes()
    entries = installer.codec.reader.parse_index(index, len(package))['entries']
    by_path = {e['path'].replace('\\', '/').casefold(): e for e in entries}
    if len(by_path) != len(entries):
        raise ValueError('Duplicate packed fixture destinations')
    sources = {i['nativePath']: i for i in contract['items']}
    patched, decoded, resources = set(), 0, set()
    for item in manifest['items']:
        key = item['nativePath'].casefold()
        if key in resources:
            raise ValueError('Duplicate native fixture manifest destination')
        resources.add(key)
        expected = installer.native_replacement(item, sources[item['nativePath']])
        if item['sourcePacked']:
            actual, _ = installer.codec.reader.unpack_resource(package, by_path[key])
            patched.add(key)
            if actual != expected:
                raise ValueError(f'Packed fixture resource differs: {item["nativePath"]}')
        else:
            actual = bounded(client / item['nativePath'], client).read_bytes()
        loose = client / item['nativePath']
        if item['sourceLoose']:
            if bounded(loose, client).read_bytes() != expected:
                raise ValueError('Loose fixture image differs')
        elif loose.exists():
            raise ValueError('An unexpected loose image shadows packed fixture art')
        if actual != expected:
            raise ValueError('Installed fixture resource differs')
        metadata, _ = installer.inspect_replacement(item, sources[item['nativePath']], actual)
        previews = {frame['index']: frame for frame in item['frames']}
        if len(previews) != len(item['frames']):
            raise ValueError('Duplicate fixture decoded frame index')
        expected_indices = {frame['index'] for frame in metadata['frames'] if not frame['empty']}
        if {index for index, frame in previews.items() if not frame.get('empty', False)} != expected_indices:
            raise ValueError('Fixture previews do not cover every nonempty native frame')
        for frame in metadata['frames']:
            if frame['empty']:
                continue
            picture = installer.codec.decode_native_frame(actual, frame)
            preview = checked(previews[frame['index']])
            with Image.open(preview) as png:
                if (png.mode, png.size, png.tobytes()) != (picture.mode, picture.size, picture.tobytes()):
                    raise ValueError('Decoded fixture frame differs from its hashed PNG')
            decoded += 1
    original_package = checked(contract['sourcePackage']).read_bytes()
    original_index = checked(contract['sourceIndex']).read_bytes()
    old_entries = installer.codec.reader.parse_index(original_index, len(original_package))['entries']
    if not package.startswith(original_package) or len(entries) != len(old_entries):
        raise ValueError('Original package prefix or index extent changed')
    for before, after in zip(old_entries, entries, strict=True):
        if before['path'].replace('\\', '/').casefold() not in patched and before != after:
            raise ValueError('An unrelated packed fixture index entry changed')
    protect_stub(client)
    emotion_prefix = 'res/uiRes/face/faces/'
    untouched_emotions = [name for name in original_files
                          if name.startswith(emotion_prefix) and name.casefold() not in resources]
    return {'nativeResourcesReadBack': len(resources), 'nonemptyPositionsReadBack': decoded,
            'packedReplacements': len(patched),
            'looseReplacements': sum(item['sourceLoose'] for item in manifest['items']),
            'unchangedPackedEntries': len(entries) - len(patched),
            'unconvertedEmotionFilesStillSource': len(untouched_emotions),
            'originalPackagePrefixPreserved': True,
            'unrelatedFixtureFilesUnchanged': True,
            'installedPackageSha256': sha(package), 'installedIndexSha256': sha(index)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument('--verified-on', type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    client = bounded(FIXTURE)
    manifest_path = bounded(args.manifest)
    output_path = bounded(args.output, ROOT / 'docs', exists=False)
    protect_stub(client)
    installer.check_stopped()
    manifest = json.loads(manifest_path.read_bytes())
    contract_path = checked(manifest['sourceContract'])
    contract = json.loads(contract_path.read_bytes())
    source_refs = [record(checked(contract[key])) for key in ('sourcePackage', 'sourceIndex')]
    archive_ref = record(SOURCE_ARCHIVE)
    if archive_ref['sha256'] != contract['sourceArchiveSha256']:
        raise ValueError('Fixture source archive hash differs')
    source_refs.append(archive_ref)
    input_refs = [record(manifest_path), record(contract_path)]
    for item in manifest['items']:
        checked(item)
        for frame in item['frames']:
            if not frame.get('empty', False):
                checked(frame)
    installer.MANIFEST_PATH = manifest_path
    installer.BACKUP = bounded(ROOT / '.artifacts/native-client-ui-backup' /
                               manifest_path.parent.name / sha(str(client).encode())[:16], exists=False)
    hydrated = fill_missing_loose_sources(client, manifest, contract)
    # prepare() requires the original package and loose inputs, so an unrestored
    # fixture fails before the tool starts any installation transaction.
    expected_files, preparation = installer.prepare(client)
    original_files = snapshot(client)
    if len(expected_files) != 2 + sum(item['sourceLoose'] for item in manifest['items']):
        raise ValueError('Unexpected fixture physical-file replacement count')
    backup_receipt = bounded(installer.BACKUP / 'receipt.json', exists=False)
    if backup_receipt.exists():
        previous = json.loads(backup_receipt.read_bytes())
        if not previous.get('restored'):
            raise ValueError('Previous fixture receipt must be restored before this rehearsal')
    transaction_started, restoration = False, None
    try:
        transaction_started = True
        applied = invoke(client, manifest_path, '--apply')[-1]
        if not applied.get('applied') or applied['verifiedFileCount'] != len(expected_files):
            raise ValueError('Fixture install did not apply the expected complete batch')
        first = readback(client, manifest, contract, expected_files, original_files)
        repeated = invoke(client, manifest_path, '--apply')[-1]
        if repeated.get('alreadyInstalled') is not True:
            raise ValueError('Fixture repeated installation was not idempotent')
        second = readback(client, manifest, contract, expected_files, original_files)
        if first != second:
            raise ValueError('Fixture bytes changed on repeated installation')
    finally:
        if transaction_started:
            receipt_path = bounded(installer.BACKUP / 'receipt.json', exists=False)
            if receipt_path.exists() and not json.loads(receipt_path.read_bytes()).get('restored'):
                restoration = invoke(client, manifest_path, '--restore')[-1]
            if snapshot(client) != original_files:
                raise ValueError('Fixture was not restored byte-for-byte')
            protect_stub(client)
            for entry in source_refs + input_refs:
                checked(entry)
    if not restoration or restoration['restoredFiles'] != len(expected_files):
        raise ValueError('Fixture restore did not restore every replaced physical file')
    report = {'schemaVersion': 1, 'verifiedOn': args.verified_on.isoformat(),
              'scope': 'Isolated nonexecuting fixture install/repeat/readback/restore',
              'fixtureRoot': client.relative_to(ROOT).as_posix(), 'manifest': record(manifest_path),
              'sourceContract': record(contract_path), 'sourceInputs': source_refs,
              'hydratedMissingLooseSources': hydrated, 'pillowVersion': PIL.__version__,
              'verifier': record(Path(__file__).resolve()), 'installer': record(ROOT / 'scripts/install-native-ui.py'),
              'codec': record(ROOT / 'scripts/native-ui-format.py'), **first,
              'repeatApplyAlreadyInstalled': True, 'fullDecodedReadbacks': 2,
              'fixtureClientExeBytes': len(STUB), 'fixtureClientExeSha256': sha(STUB),
              'fixtureExeIsNonexecutingStub': True, 'sourceProgramsExecuted': False,
              'sourceInputsUnchanged': True, 'nativeRuntimeVerified': False,
              'restoreVerified': True, 'restoredFiles': restoration['restoredFiles']}
    installer.atomic_write(output_path, (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode())
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
