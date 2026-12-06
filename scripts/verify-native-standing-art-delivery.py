"""Verify the deliverable artwork for every placed native map standing ID."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT/'docs/native-spring-map-standing-delivery-20261206.json'
CODEC = runpy.run_path(str(ROOT/'scripts/native-ui-format.py'))


def recorded(root, entry):
    path = (root/entry['file']).resolve(strict=True)
    path.relative_to(root)
    if sha256(path.read_bytes()).hexdigest() != entry['sha256']:
        raise ValueError(f'Artwork differs from the verified manifest: {entry["file"]}')
    return path


def verify(root, manifest):
    data = json.loads(manifest.read_bytes())
    items = data['items']
    ids = {item['elementId'] for item in items}
    targets = {item['nativePath'].replace('\\','/').lower() for item in items}
    expected = data['installedOriginalStandings']
    if len(items) != expected or len(ids) != expected or len(targets) != expected:
        raise ValueError('Original standing IDs, native paths and expected scope differ')
    frames_checked = 0
    for item in items:
        if item['sourceSha256'] == item['sha256']:
            raise ValueError(f'{item["elementId"]}: no original replacement bytes')
        native = recorded(root,item).read_bytes()
        metadata,_ = CODEC['inspect_native'](native, metadata_only=True)
        positions = {frame['index']:frame for frame in metadata['frames'] if not frame['empty']}
        if {frame['index'] for frame in item['frames']} != positions.keys():
            raise ValueError(f'{item["elementId"]}: native nonempty frame and preview coverage differ')
        for frame in item['frames']:
            actual = CODEC['decode_native_frame'](native, positions[frame['index']])
            with Image.open(recorded(root,frame)) as original:
                if (actual.mode,actual.size,actual.tobytes()) != (original.mode,original.size,original.tobytes()):
                    raise ValueError(f'{item["elementId"]}: DIMG frame and original PNG readback pixels differ')
            frames_checked += 1
    print(f'Verified all {expected} original native standing paths and {frames_checked} nonempty frames.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=DEFAULT)
    args = parser.parse_args()
    verify(ROOT,args.manifest.resolve(strict=True))
