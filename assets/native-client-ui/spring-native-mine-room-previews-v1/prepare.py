"""Build six mine room thumbnails from the verified installed original standing art."""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = HERE.with_name('spring-native-authored-map-previews-v2') / 'prepare.py'
GEOMETRY = HERE / 'source-geometry.json'
STANDING = HERE / 'standing-readback.json'
MANIFEST = HERE / 'manifest.json'
INSTALL = ROOT / 'scripts/install-native-ui.py'
MAP_DESC = 'map/mapDesc.py'
TARGETS = {f'map/mine{number:02d}_8.img' for number in (9, 11, 13, 14, 17, 26)}


def pipeline():
    spec = importlib.util.spec_from_file_location('spring_room_card_pipeline', SHARED)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.HERE, module.GEOMETRY, module.BASE = HERE, GEOMETRY, STANDING
    return module


def capture(module):
    original_registry = module.art_registry
    art, active = original_registry()
    catalog = module.read(module.REFERENCE / 'catalog.json')['entries']
    others = {'map/' + row['previewFileName'].lower() for row in catalog if row['previewFileName']} - TARGETS
    module.art_registry = lambda: (art, active | others)
    try:
        geometry = module.capture()
    finally:
        module.art_registry = original_registry
    if {row['nativePath'] for row in geometry['items']} != TARGETS:
        raise ValueError('One or more of the six room previews were not reconstructed')
    geometry['sharedPipeline'] = module.record(SHARED)
    return geometry


def certify_standing(module, joined):
    receipt = module.read(joined)
    original_base = module.BASE
    module.BASE = joined
    try:
        geometry = capture(module)
    finally:
        module.BASE = original_base
    needed = {row['nativeStandingPath'].lower() for row in geometry['standingArtwork']}
    batches = {row['installedManifest']['file'] for row in geometry['standingArtwork']}
    rows = [row for row in receipt['resources'] if row['nativePath'].lower() in needed]
    if {row['nativePath'].lower() for row in rows} != needed:
        raise ValueError('Installed source proof does not name every composed standing artwork')
    for row in geometry['standingArtwork']:
        manifest = module.checked(row['installedManifest'])
        patch, = [item for item in module.read(manifest)['items'] if item['nativePath'] == row['nativeStandingPath']]
        readback, = [item for item in rows if item['nativePath'].lower() == row['nativeStandingPath'].lower()]
        if readback['installedSha256'] != patch['sha256']:
            raise ValueError('Compiled standing art does not match the verified installed payload')
    return {'schemaVersion': 1, 'basis': {key: receipt[key] for key in ('verifiedOn', 'installedPackageSha256',
             'installedIndexSha256', 'clientExeUnchanged', 'sourcePositionsMeaning')},
            'sourceReceiptSha256': module.sha(joined.read_bytes()), 'resources': rows,
            'batches': [row for row in receipt['batches'] if row['manifest']['file'] in batches]}


def verify_client(module, geometry, client):
    catalog = geometry['nativeSelectorRegistry']['sha256']
    if module.sha((client / MAP_DESC).read_bytes()) != catalog:
        raise ValueError('Actual client map registry differs from the fixed source')
    for row in geometry['items']:
        for slot, digest in (('nativeMap','mapSha256'), ('nativePath','sourceSha256')):
            if module.sha((client / row[slot]).read_bytes()) != row[digest]:
                raise ValueError(f'Actual client input differs: {row[slot]}')
    print('Verified six unchanged source maps and six loose native previews.')


def fixture(module, geometry):
    batch = module.read(MANIFEST)
    names = sorted(TARGETS | {row['nativeMap'] for row in geometry['items']} | {MAP_DESC})
    with tempfile.TemporaryDirectory(prefix='mine-room-previews-') as directory:
        root = Path(directory)
        (root / 'map').mkdir()
        with module.source_archive() as archive:
            for name in names:
                (root / name).write_bytes(archive.read(module.PREFIX + name))
        (root / 'Client.exe').write_bytes(b'Non-executing fixture sentinel')

        def snapshot():
            return {name: module.sha((root / name).read_bytes()) for name in names + ['Client.exe']}

        def install(*args):
            command = (sys.executable, '-B', str(INSTALL), '--client-root', str(root), '--manifest', str(MANIFEST), *args)
            run = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, encoding='utf-8')
            return json.loads(run.stdout.splitlines()[-1])

        original = snapshot()
        expected = {**original, **{row['nativePath']: row['sha256'] for row in batch['items']}}
        if install()['verifiedFileCount'] != len(TARGETS):
            raise ValueError('Unexpected fixture preflight count')
        first = install('--apply')
        if not first.get('applied') or first['patchedPackedResources'] or snapshot() != expected:
            raise ValueError('Fixture did not apply the exact loose replacements')
        if not install('--apply').get('alreadyInstalled') or snapshot() != expected:
            raise ValueError('Repeated fixture apply differs')
        result = install('--restore')
        if result['restoredFiles'] != len(TARGETS) or snapshot() != original:
            raise ValueError('Fixture restore differs from original input')
        return {'schemaVersion': 1, 'manifest': module.record(MANIFEST), 'verifiedResources': len(TARGETS),
                'applyReapplyRestore': True, 'nativeRuntimeVerified': False, 'before': original,
                'installed': expected, 'restored': snapshot()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--certify-standing', type=Path)
    args = parser.parse_args()
    room = pipeline()
    if args.certify_standing:
        proof = certify_standing(room, args.certify_standing.resolve())
        room.emit(STANDING, room.json_bytes(proof), args.check)
        room.emit(GEOMETRY, room.json_bytes(capture(room)), args.check)
    geometry = room.read(GEOMETRY)
    room.checked(geometry['sharedPipeline'])
    room.checked(geometry['actualOriginalArtReadback'])
    if args.verify_source and capture(room) != geometry:
        raise ValueError('Fixed source capture does not match the saved data')
    if args.verify_client:
        verify_client(room, geometry, args.verify_client)
    room.export(geometry, args.check)
    if args.fixture:
        room.emit(HERE / 'fixture-receipt.json', room.json_bytes(fixture(room, geometry)), args.check)


if __name__ == '__main__':
    main()
