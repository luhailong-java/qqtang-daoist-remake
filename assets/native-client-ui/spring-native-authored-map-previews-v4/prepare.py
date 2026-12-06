"""Build another native room card batch from an exact, verified client art snapshot."""

import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PREPARE = HERE.with_name('spring-native-authored-map-previews-v2') / 'prepare.py'
GEOMETRY = HERE / 'source-geometry.json'
PORTABLE_RECEIPT = HERE / 'standing-installation-receipt.json'
EXCLUSIONS = (
    ('spring-native-authored-map-previews-v2/manifest.json', 'items'),
    ('spring-native-authored-map-previews-v3/manifest.json', 'items'),
    ('spring-native-authored-sparse-map-previews-v1/manifest.json', 'items'),
    ('spring-native-pve-map-previews-v1/manifest.json', 'items'),
    ('spring-native-mine-room-previews-v1/manifest.json', 'items'),
    ('spring-native-random-room-preview-v1/manifest.json', 'items'),
    ('spring-native-water01-room-preview-v1/manifest.json', 'items'),
    ('spring-replay-map-previews-v1/installation-receipt.json', 'resources'),
    ('spring-native-map-mode-select-v1/installation-receipt.json', 'resources'),
    ('spring-native-tutorial-map-art-v1/manifest.json', 'items'),
)
CLIENT_PINS = {
    'data/object.pkg': 'installedPackageSha256',
    'data/object.idx': 'installedIndexSha256',
    'Client.exe': 'clientExeSha256',
}


def load_pipeline():
    spec = importlib.util.spec_from_file_location('room_card_pipeline', SHARED_PREPARE)
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    pipeline.HERE = HERE
    pipeline.GEOMETRY = GEOMETRY
    return pipeline


def readback_from(payload):
    raw = json.loads(payload)
    readback = raw.get('combinedReadback', raw)
    if (raw.get('actualInstallation') is False or readback.get('actualInstallation') is False
            or not readback.get('batches') or not all(readback.get(pin) for pin in CLIENT_PINS.values())):
        raise ValueError('Need a combined installed-art readback with the live package, index and executable pins')
    return readback


def receipt_record(pipeline, source, payload):
    portable = source
    if not source.is_relative_to(ROOT) or source.is_relative_to(ROOT / '.artifacts'):
        portable = PORTABLE_RECEIPT
    return {'file': portable.relative_to(ROOT).as_posix(), 'sha256': pipeline.sha(payload)}


def manifest_items(pipeline, readback):
    items = {}
    for batch in readback['batches']:
        record = batch['manifest']
        for item in pipeline.read(pipeline.checked(record))['items']:
            key = pipeline.native_key(item['nativePath'])
            if key in items:
                raise ValueError(f'Two active manifests list the same path: {key}')
            items[key] = (record, item)
    return items


def capture(pipeline, readback, evidence, installed):
    excluded = set()
    sources = []
    for relative, field in EXCLUSIONS:
        manifest = HERE.parent / relative
        sources.append({**pipeline.record(manifest), 'resourceField': field})
        excluded.update(pipeline.native_key(item['nativePath']) for item in pipeline.read(manifest)[field])

    art = {}
    for source in pipeline.read(pipeline.PRODUCTION)['elements']:
        key = pipeline.native_key(source['candidatePath'] or '')
        if key not in installed or not source.get('runtimeOriginalArt'):
            continue
        record, item = installed[key]
        if item['sha256'] == item['sourceSha256']:
            continue
        if item['sourceSha256'] != source.get('dimgSha256'):
            raise ValueError(f'Installed standing source differs from the source element registry: {key}')
        position = source.get('selectedFrame', 0)
        frame = next((row for row in item['frames'] if row['index'] == position), None)
        if not frame or not source.get('selectedFrameSize') or not source.get('footprintCells'):
            continue
        paint = {'file': frame['file'], 'sha256': frame['sha256']}
        pipeline.checked(paint)
        ident = source['elementId']
        art[ident] = {'elementId': ident, 'nativeStandingPath': item['nativePath'],
            'originalStandingSha256': item['sourceSha256'], 'installedStandingSha256': item['sha256'],
            'installedManifest': record, 'art': paint, 'selectedFrame': position,
            'size': source['selectedFrameSize'], 'footprint': source['footprintCells'],
            'mapElemOffset': source['mapElemOffsetRaw'], 'nativeFrameOffset': source['selectedFrameOffsetRaw']}

    pipeline.BASE = ROOT / evidence['file']
    original_record, original_registry = pipeline.record, pipeline.art_registry
    pipeline.record = lambda path: evidence if path == pipeline.BASE else original_record(path)
    pipeline.art_registry = lambda: (art, set(installed) | excluded)
    try:
        result = pipeline.capture()
    finally:
        pipeline.record, pipeline.art_registry = original_record, original_registry
    result['sharedPipeline'] = pipeline.record(SHARED_PREPARE)
    result['excludedPreviewSources'] = sources
    result['clientSnapshot'] = {file: readback[key] for file, key in CLIENT_PINS.items()}
    return result


def verify_live_inputs(pipeline, geometry, client, installed):
    package = (client / 'data/object.pkg').read_bytes()
    index = (client / 'data/object.idx').read_bytes()
    exe = (client / 'Client.exe').read_bytes()
    snapshot = {name: pipeline.sha(data) for name, data in zip(CLIENT_PINS, (package, index, exe), strict=True)}
    if snapshot != geometry['clientSnapshot']:
        raise ValueError('The actual client does not match the supplied combined installation receipt')
    reader = pipeline.CODEC['reader']
    packed = {pipeline.native_key(row['path']): row for row in reader.parse_index(index, len(package))['entries']}
    checked = set()
    for art in geometry['standingArtwork']:
        native = art['nativeStandingPath']
        position = art['selectedFrame']
        key = pipeline.native_key(native)
        if (key, position) in checked:
            continue
        _, item = installed[key]
        loose = client / native
        resources = []
        if item['sourcePacked']:
            data, _ = reader.unpack_resource(package, packed[key])
            resources.append(data)
        elif key in packed:
            raise ValueError(f'Unexpected packed shadow for the certified loose resource: {native}')
        if item['sourceLoose']:
            resources.append(loose.read_bytes())
        elif loose.exists():
            raise ValueError(f'Unexpected loose shadow for the certified packed resource: {native}')
        if not resources or any(pipeline.sha(data) != art['installedStandingSha256'] for data in resources):
            raise ValueError(f'The standing art bytes did not match the installed replacement: {native}')
        image_data = resources[0]
        metadata, _ = pipeline.CODEC['inspect_native'](image_data, metadata_only=True)
        frame = next(row for row in metadata['frames'] if row['index'] == position)
        actual = pipeline.CODEC['decode_native_frame'](image_data, frame)
        with Image.open(pipeline.checked(art['art'])) as expected:
            if (expected.mode, expected.size, expected.tobytes()) != (actual.mode, actual.size, actual.tobytes()):
                raise ValueError(f'Live DIMG readback differs from the committed map art PNG: {native} / {position}')
        checked.add((key, position))

    for row in geometry['items']:
        for path_key, sha_key in (('nativeMap', 'mapSha256'), ('nativePath', 'sourceSha256')):
            if pipeline.sha((client / row[path_key]).read_bytes()) != row[sha_key]:
                raise ValueError(f'Actual client map or original card differs: {row[path_key]}')
        if pipeline.native_key(row['nativePath']) in packed:
            raise ValueError(f'The original loose room card has a packed shadow: {row["nativePath"]}')
    print(f'Verified {len(checked)} live standing resource frames and {len(geometry["items"])} original loose room cards and maps.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--survey', action='store_true', help='Read-only scope count for the supplied receipt')
    parser.add_argument('--receipt', type=Path, help='Absolute or checkout-relative installation receipt path')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if (args.capture or args.survey) and not args.receipt:
        parser.error('--capture and --survey require --receipt')
    if args.capture and not args.verify_client:
        parser.error('--capture requires --verify-client to freeze actually installed source art')
    if args.capture and args.survey:
        parser.error('--capture and --survey are mutually exclusive')

    pipeline = load_pipeline()
    new = args.capture or args.survey
    geometry = None if new else pipeline.read(GEOMETRY)
    if new or args.verify_source or args.verify_client:
        evidence = None if new else geometry['actualOriginalArtReadback']
        supplied = args.receipt or ROOT / evidence['file']
        path = (ROOT / supplied).resolve(strict=True)
        payload = path.read_bytes()
        if not evidence:
            evidence = receipt_record(pipeline, path, payload)
        if pipeline.sha(payload) != evidence['sha256']:
            raise ValueError('The supplied receipt bytes differ from the portable source evidence')
        readback = readback_from(payload)
        installed = manifest_items(pipeline, readback)
        if new:
            try:
                geometry = capture(pipeline, readback, evidence, installed)
            except ValueError as error:
                if not args.survey or str(error) != 'No fully available native card was matched':
                    raise
                print(json.dumps({'nativeCards': 0, 'standingIds': 0, 'families': {}}))
                return
        elif args.verify_source and capture(pipeline, readback, evidence, installed) != geometry:
            raise ValueError('Pinned sources or existing room card exclusions changed')
        if args.verify_client:
            verify_live_inputs(pipeline, geometry, args.verify_client.resolve(strict=True), installed)
    if args.survey:
        families = Counter(row['selectorEntries'][0]['family'] for row in geometry['items'])
        print(json.dumps({'nativeCards': len(geometry['items']), 'standingIds': len(geometry['standingArtwork']),
                          'families': dict(families), 'rejected': geometry['rejectedAfterFramingOrLayoutGate']}))
        return
    if args.capture:
        if ROOT / evidence['file'] == PORTABLE_RECEIPT and path != PORTABLE_RECEIPT:
            pipeline.emit(PORTABLE_RECEIPT, payload, args.check)
        pipeline.emit(GEOMETRY, pipeline.json_bytes(geometry), args.check)
    pipeline.checked(geometry['sharedPipeline'])
    pipeline.export(geometry, args.check)


if __name__ == '__main__':
    main()
