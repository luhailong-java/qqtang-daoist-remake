"""Extend the original room map card set using the next installed standing art batch."""

import argparse
from hashlib import sha256
import importlib.util
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V2 = HERE.with_name('spring-native-authored-map-previews-v2')
SHARED_PREPARE = V2 / 'prepare.py'
GEOMETRY = HERE / 'source-geometry.json'
STANDING_RECEIPT = ROOT / 'assets/maps/spring-native-standing-prop-fit-v1/installation-receipt.json'
EXCLUSIONS = (
    (V2 / 'manifest.json', 'items'),
    (HERE.with_name('spring-replay-map-previews-v1') / 'installation-receipt.json', 'resources'),
    (HERE.with_name('spring-native-map-mode-select-v1') / 'installation-receipt.json', 'resources'),
    (HERE.with_name('spring-native-tutorial-map-art-v1') / 'manifest.json', 'items'),
)


def load_pipeline():
    spec = importlib.util.spec_from_file_location('room_card_pipeline', SHARED_PREPARE)
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    pipeline.HERE = HERE
    pipeline.GEOMETRY = GEOMETRY
    pipeline.BASE = STANDING_RECEIPT
    return pipeline


def capture(pipeline):
    art, active = pipeline.art_registry()
    excluded = set()
    for path, field in EXCLUSIONS:
        for item in pipeline.read(path)[field]:
            excluded.add(pipeline.native_key(item['nativePath']))

    original_registry = pipeline.art_registry
    pipeline.art_registry = lambda: (art, active | excluded)
    try:
        geometry = pipeline.capture()
    finally:
        pipeline.art_registry = original_registry

    geometry['sharedPipeline'] = pipeline.record(SHARED_PREPARE)
    geometry['excludedPreviewSources'] = [
        {**pipeline.record(path), 'resourceField': field} for path, field in EXCLUSIONS
    ]
    return geometry


def verify_original_client(pipeline, rows, client_root):
    for row in rows:
        for path_key, sha_key in (('nativeMap', 'mapSha256'), ('nativePath', 'sourceSha256')):
            client_path = client_root / row[path_key]
            if sha256(client_path.read_bytes()).hexdigest() != row[sha_key]:
                raise ValueError(f'Installed client input differs: {row[path_key]}')
    print(f'Verified {len(rows)} original loose room cards and their corresponding native maps.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()

    pipeline = load_pipeline()
    if args.capture:
        geometry = capture(pipeline)
        pipeline.emit(GEOMETRY, pipeline.json_bytes(geometry), args.check)
    else:
        geometry = pipeline.read(GEOMETRY)
    pipeline.checked(geometry['sharedPipeline'])
    if args.verify_source and not args.capture and capture(pipeline) != geometry:
        raise ValueError('Pinned sources or existing room card exclusions changed')
    if args.verify_client:
        verify_original_client(pipeline, geometry['items'], args.verify_client)
    pipeline.export(geometry, args.check)


if __name__ == '__main__':
    main()
