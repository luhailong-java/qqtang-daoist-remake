"""Verify and publish the existing original oxygen animation for its second native path."""

import argparse
import runpy
from pathlib import Path

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / '.artifacts/reference-inputs'
HELPERS = runpy.run_path(str(ROOT / 'assets/maps/spring-native-production-motion-v1/prepare.py'))
CODEC = HELPERS['CODEC']
READER = CODEC['reader']
SOURCE = HERE / 'source-evidence.json'
WORLD = ROOT / 'assets/native-client-world/ready-v1/manifest.json'
REUSE = ROOT / 'assets/items/battlefield/reuse/62-from-26.json'
PIN = {
    'object.pkg': '3f5a8dfe0f629bd8bbd02ea81226f69be968e1e4c5d737ac78439a7221c1188a',
    'object.idx': '7f26487ceef121ab4352fab8d26051ddb88c8db8fc591c4ac4f267ac5c6e355e',
}
DIMG = '6edeeb3ff2441834b95bc5e867f8d6efd4cf75e2e389f7f6f536a69d9a7e3f35'
FROM = 'object/item/item26_stand.img'
TARGET = 'object/item/item62_stand.img'


def capture():
    inputs = {name: (DATA / name).read_bytes() for name in PIN}
    if {name: HELPERS['hash_bytes'](data) for name, data in inputs.items()} != PIN:
        raise ValueError('The archived client object package differs from the pinned source')
    package = inputs['object.pkg']
    entries = {entry['path'].replace('\\', '/').lower(): entry
               for entry in READER.parse_index(inputs['object.idx'], len(package))['entries']}
    original, _ = READER.unpack_resource(package, entries[FROM])
    other, _ = READER.unpack_resource(package, entries[TARGET])
    if original != other or HELPERS['hash_bytes'](original) != DIMG:
        raise ValueError('The two native scene resources must be exact complete stream aliases')
    # Only packed index metadata and parsed DIMG numeric fields are retained.
    metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
    return {'sourcePackageSha256': PIN['object.pkg'], 'sourceIndexSha256': PIN['object.idx'],
            'nativePaths': [FROM, TARGET], 'sourceDimgSha256': DIMG, 'metadata': metadata}


def publish(source, check):
    if source['nativePaths'] != [FROM, TARGET] or source['sourceDimgSha256'] != DIMG:
        raise ValueError('Unexpected alias source or target')
    reused = HELPERS['load'](REUSE)
    if (reused['sceneId'], reused['operation']['sourceSceneId'], reused['operation']['sourceDimgSha256']) != (62, 26, DIMG):
        raise ValueError('The original pickup art provenance changed')
    current = next(item for item in HELPERS['load'](WORLD)['items'] if item['nativePath'] == FROM)
    if current['sourceSha256'] != DIMG or current['sourceAlphaReused'] or current['sourceRgbReused']:
        raise ValueError('The installed oxygen art provenance changed')
    replacement = HELPERS['checked'](current).read_bytes()
    native, _ = CODEC['inspect_native'](replacement, metadata_only=True)
    shape = ('byteLength', 'version', 'frameInfoSize', 'frameCount', 'directions', 'declaredCanvas',
             'unknownHeaderWordsAt24And28', 'trailingByteLength')
    if any(native[key] != source['metadata'][key] for key in shape) or native['frameCount'] != 7:
        raise ValueError('The original oxygen animation differs from the target framing')
    frames = []
    alias_groups = {}
    for slot, old_slot, frame in zip(native['frames'], source['metadata']['frames'], current['frames'], strict=True):
        keys = ('index', 'offset', 'rawMarker', 'frameOffset', 'pixelMode', 'empty', 'width', 'height',
                'unknownImageHeaderWord', 'pixelDataOffset', 'pixelByteLength')
        if any(slot[key] != old_slot[key] for key in keys) or slot['empty'] or slot['index'] != frame['index']:
            raise ValueError(f'The target frame has different native metadata at position {frame["index"]}')
        raster = CODEC['decode_native_frame'](replacement, slot)
        with Image.open(HELPERS['checked'](frame)) as png:
            if raster.size != png.size or png.mode != 'RGBA' or raster.tobytes() != png.tobytes():
                raise ValueError(f'The existing original PNG differs at position {frame["index"]}')
        alias = HELPERS['hash_bytes'](raster.tobytes())
        alias_groups.setdefault(alias, []).append(frame['index'])
        frames.append({key: frame[key] for key in ('index', 'file', 'sha256')})
    if list(alias_groups.values()) != [[0], [1], [2, 6], [3, 5], [4]]:
        raise ValueError('The seven playback positions must preserve the five original raster phases')
    HELPERS['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'purpose': 'Existing original oxygen animation at the second native scene path',
        'sourceEvidence': HELPERS['evidence'](SOURCE), 'originalReadyWorldManifest': HELPERS['evidence'](WORLD),
        'originalReuseProvenance': HELPERS['evidence'](REUSE), 'sourceSceneId': 26, 'targetSceneId': 62,
        'playbackRasterAliases': list(alias_groups.values()), 'nativeRuntimeVerified': False,
        'userVisualAccepted': False, 'items': [{'nativePath': TARGET, 'sourceSha256': DIMG,
                                               'file': current['file'], 'sha256': current['sha256'], 'frames': frames}],
    }, check)
    print('Native scene 62 verified against original scene 26 art: 7 positions, 5 distinct rasters.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--check', action='store_true')
    options = parser.parse_args()
    if options.capture:
        HELPERS['persist_json'](SOURCE, capture(), SOURCE.exists())
    source = HELPERS['load'](SOURCE)
    if options.verify_source and capture() != source:
        raise ValueError('The archived byte identity evidence differs')
    publish(source, options.check)
