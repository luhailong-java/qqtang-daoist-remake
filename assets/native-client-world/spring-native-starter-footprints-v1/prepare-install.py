"""Freeze the three original footprint paths for the common loose-art installer."""

import argparse
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ART = runpy.run_path(str(HERE / 'prepare.py'))
TOOLS = ART['M']
ROOT = ART['ROOT']
OUT = HERE / 'starter-footprint-loose-overlay-v1'
INSTALL = ROOT / 'scripts/install-native-ui.py'


def prepare(check):
    source = ART['capture']()
    if source != TOOLS['load'](ART['SOURCE']):
        raise ValueError('The fixed archive footprint geometry differs from the authored input')
    candidate_path = HERE / 'manifest.json'
    candidate = TOOLS['load'](candidate_path)
    expected = {row['nativePath']: row for row in source['items']}
    targets = candidate['items']
    if set(expected) != {row['nativePath'] for row in targets} or len(expected) != len(targets):
        raise ValueError('The three registered footwear routes differ from the art manifest')
    originals, contracts = {}, []
    with ZipFile(ART['ARCHIVE']) as archive:
        for item in targets:
            name = item['nativePath']
            raw = archive.read(ART['PREFIX'] + name)
            if TOOLS['hash_bytes'](raw) != item['sourceSha256'] or item['sourcePacked'] or not item['sourceLoose']:
                raise ValueError(f'Expected the original loose source at {name}')
            metadata, _ = ART['CODEC']['inspect_native'](raw, metadata_only=True)
            contracts.append({'nativePath': name, 'sourceSha256': item['sourceSha256'], 'sourcePacked': False,
                              'sourceLoose': True, 'metadata': metadata})
            originals[name] = raw

    contract = TOOLS['persist_json'](OUT / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': ART['ARCHIVE_SHA'], 'items': contracts,
    }, check)
    manifest = OUT / 'manifest.json'
    row = TOOLS['persist_json'](manifest, {
        'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': contract, 'items': targets,
    }, check)
    return manifest, row, originals


def fixture(manifest, row, originals, check):
    import json

    with TemporaryDirectory(prefix='starter-footprint-source-') as directory:
        client = Path(directory)
        program = client / 'Client.exe'
        sentinel = b'Footprint fixture only. No native executable included.'
        program.write_bytes(sentinel)
        for name, data in originals.items():
            target = client / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        def install(*flags):
            process = subprocess.run([sys.executable, '-B', str(INSTALL), '--client-root', str(client),
                                      '--manifest', str(manifest), *flags], cwd=ROOT, check=True,
                                     capture_output=True, encoding='utf-8')
            return json.loads(process.stdout.splitlines()[-1])

        preflight = install()
        applied = install('--apply')
        candidate = TOOLS['load'](manifest)
        files = {item['nativePath']: TOOLS['hash_bytes']((client / item['nativePath']).read_bytes())
                 for item in candidate['items']}
        expected = {item['nativePath']: item['sha256'] for item in candidate['items']}
        repeat = install('--apply')
        restored = install('--restore')
        if (preflight['patchedLooseResources'] != 3 or preflight['patchedPackedResources'] != 0
                or not applied['applied'] or files != expected or not repeat.get('alreadyInstalled')
                or restored['restoredFiles'] != 3 or any((client / name).read_bytes() != raw for name, raw in originals.items())
                or program.read_bytes() != sentinel):
            raise ValueError('The three loose footprint paths failed the exact install and restore check')
    TOOLS['persist_json'](OUT / 'fixture-receipt.json', {
        'schemaVersion': 1, 'manifest': row, 'preflightApplyIdempotencyAndRestorationVerified': True,
        'installedSha256ByPath': files, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    manifest, row, originals = prepare(args.check)
    if args.fixture:
        fixture(manifest, row, originals, args.check)
    print('Three registered loose footprint files and 60 declared frame positions.')
