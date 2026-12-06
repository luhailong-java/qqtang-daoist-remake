"""Verify the shipped Role16 geometry, encoded pictures, source lineage, and installation evidence."""

from hashlib import sha256
import json
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
NATIVE = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))


def read(path):
    return json.loads(path.read_bytes())


def checksum(data):
    return sha256(data).hexdigest()


def verified(record):
    path = (ROOT / record['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or checksum(path.read_bytes()) != record['sha256']:
        raise ValueError(f'Original delivery hash differs: {record["file"]}')
    return path


def check():
    manifest = read(HERE / 'manifest.json')
    contract = read(verified(manifest['sourceGeometry']))
    verified(contract['assignment']['productionPlan'])
    receipt = read(HERE / 'installation-receipt.json')
    live = read(verified(receipt['batch']['manifest']))
    if not receipt['resources'] or live['items'] != manifest['items']:
        raise ValueError('Published installation and original action manifests differ')
    for state in manifest['states'].values():
        generation = read(verified(state['generation']))
        verified(state['originalImage'])
        verified(state['readback'])
        if generation['sha256'] != state['originalImage']['sha256']:
            raise ValueError('Artwork no longer matches its generation record')
        for record in generation['references']:
            verified(record)
    resources = {row['nativePath']: row for row in receipt['resources']}
    count = 0
    for item in manifest['items']:
        path = item['nativePath']
        original = contract['resources'][path]
        installed = resources[path]
        data = verified(item).read_bytes()
        meta, _ = NATIVE['inspect_native'](data, metadata_only=True)
        if (len(data), meta['frameCount'], meta['directions'], installed['installedSha256'], installed['sourceSha256']) != (
                original['byteLength'], original['frameCount'], original['directionCount'], item['sha256'], item['sourceSha256']):
            raise ValueError(f'Encoded geometry or install record differs at {path}')
        for head in original['framing']:
            start, contents = head['offset'], bytes.fromhex(head['hex'])
            if data[start:start+len(contents)] != contents:
                raise ValueError(f'Pinned native frame heads differ at {path}')
        before, after = {}, {}
        for frame, source, preview in zip(meta['frames'], original['frames'], item['frames'], strict=True):
            picture = NATIVE['decode_native_frame'](data, frame)
            if (list(picture.size), frame['frameOffset'], frame['index']) != (source['size'], source['offset'], preview['index']):
                raise ValueError(f'Frame position differs at {path}/{preview["index"]}')
            digest = checksum(picture.tobytes())
            if before.setdefault(source['payloadSha256'], digest) != digest or after.setdefault(digest, source['payloadSha256']) != source['payloadSha256']:
                raise ValueError(f'Original frame alias relation changed at {path}')
            with Image.open(verified(preview)) as expected:
                if (expected.mode, expected.size, expected.tobytes()) != (picture.mode, picture.size, picture.tobytes()):
                    raise ValueError(f'Native preview bytes differ at {path}/{preview["index"]}')
            count += 1
    if count != 31 or len(resources) != 2:
        raise ValueError('Unexpected original Zhang Fei action coverage')
    print('Verified 2 original Role16 actions, 31 native decoded frames and installation evidence.')


if __name__ == '__main__':
    check()
