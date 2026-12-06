"""Prepare the exact legacy RGB565+A5 selector image for Water 01."""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SENDER = HERE.with_name('spring-native-authored-map-previews-v2') / 'prepare.py'
STANDING = ROOT / 'assets/maps/spring-native-standing-continuation-v2/installation-receipt.json'
MANIFEST = HERE / 'manifest.json'
GEOMETRY = HERE / 'source-geometry.json'
NATIVE = 'map/water01_4.img'
MAP = 'map/water01_4.map'
MAP_DESC = 'map/mapDesc.py'
MODE = 0x11000000


def load_pipeline():
    spec = importlib.util.spec_from_file_location('water_room_card_pipeline', SENDER)
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    pipeline.HERE, pipeline.GEOMETRY, pipeline.BASE = HERE, GEOMETRY, STANDING
    return pipeline


def capture(pipeline):
    archive_prefix = pipeline.PREFIX
    catalog = pipeline.read(pipeline.REFERENCE / 'catalog.json')
    entries = [entry for entry in catalog['entries'] if 'map/' + entry['previewFileName'].lower() == NATIVE]
    picked, = entries
    if (picked['id'], picked['selectableFlag'], picked['mapFileName']) != (1, 1, Path(MAP).name):
        raise ValueError('Water 01 no longer points to the asserted selection media')
    map_json = pipeline.REFERENCE / 'maps' / 'water01_4.json'
    layout = pipeline.read(map_json)
    used = sorted({n for layer in layout['layers'] for n in layer['values'] if n > 0})
    candidates, _ = pipeline.art_registry()
    art = {element: candidates[element] for element in used}
    pipeline.render_board(layout, art, {})
    with pipeline.source_archive() as archive:
        old_path = archive_prefix + MAP_DESC
        if pipeline.sha(archive.read(old_path)) != catalog['source']['sha256']:
            raise ValueError('The fixed water selector registry differs')
        base = archive.read(archive_prefix + NATIVE)
        original_map = archive.read(archive_prefix + MAP)
        if pipeline.sha(original_map) != layout['source']['sha256']:
            raise ValueError('Water 01 map geometry source differs')
    metadata, _ = pipeline.CODEC['inspect_native'](base, metadata_only=True)
    frame, = metadata['frames']
    if (metadata['version'], metadata['directions'], metadata['trailingByteLength'], frame['pixelMode'],
            frame['pixelDataOffset'], frame['frameOffset'], frame['width'], frame['height']) != (
            65536, 1, 0, MODE, 68, [0,0], 150, 125):
        raise ValueError('Water 01 must retain its exact compatible legacy DIMG frame')
    stock = pipeline.CODEC['decode_native_frame'](base, frame)
    if stock.getchannel('A').getextrema() != (255, 255):
        raise ValueError('The source water preview does not have an opaque frame')
    item = {'nativePath': NATIVE, 'sourceSha256': pipeline.sha(base), 'nativeMap': MAP,
            'mapSha256': pipeline.sha(original_map), 'metadata': metadata, 'headerHex': base[:68].hex(),
            'mapEvidence': pipeline.record(map_json), 'standingElementIds': used, 'selectorEntries': [picked]}
    return {'schemaVersion': 1, 'sourceArchiveSha256': pipeline.ARCHIVE_SHA,
            'nativeSelectorRegistry': {'archiveMember': old_path, 'sha256': catalog['source']['sha256']},
            'actualOriginalArtReadback': pipeline.record(STANDING), 'sharedPipeline': pipeline.record(SENDER),
            'standingArtwork': list(art.values()), 'items': [item]}


def read_live(pipeline, geometry, client):
    reader = pipeline.CODEC['reader']
    package = (client / 'data/object.pkg').read_bytes()
    index = (client / 'data/object.idx').read_bytes()
    packed = {pipeline.native_key(row['path']): row for row in reader.parse_index(index, len(package))['entries']}
    if NATIVE in packed:
        raise ValueError('The exact loose water preview has an unexpected packed shadow')
    item, = geometry['items']
    for native, expected in ((NATIVE,item['sourceSha256']), (MAP,item['mapSha256']),
                             (MAP_DESC,geometry['nativeSelectorRegistry']['sha256'])):
        if pipeline.sha((client / native).read_bytes()) != expected:
            raise ValueError(f'Actual water preview or map input differs: {native}')
    records = []
    for element in geometry['standingArtwork']:
        path = element['nativeStandingPath']
        key = pipeline.native_key(path)
        manifest = pipeline.checked(element['installedManifest'])
        patch, = [row for row in pipeline.read(manifest)['items'] if pipeline.native_key(row['nativePath']) == key]
        entry = client / path
        sources = ([reader.unpack_resource(package, packed[key])[0]] if patch['sourcePacked'] else [])
        if patch['sourceLoose']:
            sources.append(entry.read_bytes())
        if not sources or any(pipeline.sha(plane) != patch['sha256'] for plane in sources):
            raise ValueError(f'Expected installed original standing art: {path}')
        if (key in packed) != patch['sourcePacked'] or entry.is_file() != patch['sourceLoose']:
            raise ValueError(f'Unexpected loose or packed standing shadow: {path}')
        proof = pipeline.checked(element['art'])
        preview, = [fr for fr in patch['frames'] if fr['file'] == element['art']['file']]
        meta, _ = pipeline.CODEC['inspect_native'](sources[0], metadata_only=True)
        frame = meta['frames'][preview['index']]
        decoded = pipeline.CODEC['decode_native_frame'](sources[0], frame)
        with Image.open(proof) as expected:
            if decoded.size != expected.size or expected.mode != 'RGBA' or ImageChops.difference(decoded, expected).getbbox(alpha_only=False):
                raise ValueError(f'Live water standing pixels differ: {path}')
        records.append({'nativePath': path, 'frame': preview['index'], 'installedSha256': patch['sha256'],
                        'imageSha256': element['art']['sha256']})
    return {'schemaVersion': 1, 'packageSha256': pipeline.sha(package), 'indexSha256': pipeline.sha(index),
            'nativeRuntimeVerified': False, 'standingFrames': records, 'looseInputsVerified': [NATIVE, MAP, MAP_DESC]}


def fixture(pipeline):
    with tempfile.TemporaryDirectory(prefix='water01-loose-preview-') as directory:
        client = Path(directory)
        (client / 'map').mkdir()
        basis = {native: None for native in (NATIVE, MAP, MAP_DESC)}
        with pipeline.source_archive() as archive:
            for name in basis:
                data = archive.read(pipeline.PREFIX + name)
                (client / name).write_bytes(data)
                basis[name] = pipeline.sha(data)
        marker = b'Inert fixture marker'
        (client / 'Client.exe').write_bytes(marker)
        basis['Client.exe'] = pipeline.sha(marker)
        item, = pipeline.read(MANIFEST)['items']
        expected = {**basis, NATIVE: item['sha256']}

        def sample():
            return {name: pipeline.sha((client / name).read_bytes()) for name in basis}

        def install(*args):
            command = (sys.executable, '-B', str(ROOT / 'scripts/install-native-ui.py'), '--client-root', str(client),
                       '--manifest', str(MANIFEST), *args)
            process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True)
            return json.loads(process.stdout.splitlines()[-1])

        if install()['verifiedFileCount'] != 1 or not install('--apply').get('applied') or sample() != expected:
            raise ValueError('Water01 did not install the exact loose payload')
        if not install('--apply').get('alreadyInstalled') or sample() != expected:
            raise ValueError('Repeated Water01 fixture install changed bytes')
        if install('--restore')['restoredFiles'] != 1 or sample() != basis:
            raise ValueError('Water01 fixture did not restore exact source bytes')
        return {'schemaVersion': 1, 'nativeRuntimeVerified': False, 'manifest': pipeline.record(MANIFEST),
                'applyReapplyRestoreVerified': True, 'before': basis, 'after': expected, 'restored': sample()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    pipeline = load_pipeline()
    if args.capture:
        pipeline.emit(GEOMETRY, pipeline.json_bytes(capture(pipeline)), args.check)
    geometry = pipeline.read(GEOMETRY)
    for key in ('sharedPipeline', 'actualOriginalArtReadback'):
        pipeline.checked(geometry[key])
    if args.verify_source and capture(pipeline) != geometry:
        raise ValueError('Water01 stored selector scope differs from the source capture')
    if args.verify_client:
        live = read_live(pipeline, geometry, args.verify_client)
        pipeline.emit(HERE / 'standing-live-readback.json', pipeline.json_bytes(live), args.check)
    pipeline.export(geometry, args.check)
    if args.fixture:
        pipeline.emit(HERE / 'fixture-receipt.json', pipeline.json_bytes(fixture(pipeline)), args.check)
