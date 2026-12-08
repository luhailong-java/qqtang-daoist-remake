"""Check the fixed wardrobe draw order and compare facial silhouettes in all output cels."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE / 'prepare.py'))['BASE']
IO, CODEC, SHARED, GARMENT, HALO = (BASE[key] for key in ('IO', 'CODEC', 'SHARED', 'GARMENT', 'HALO'))
WARDROBE = runpy.run_path(str(HERE.parent / 'spring-native-knight-moon-capes-v1/prepare.py'))


def verify(check):
    overlay = IO['read'](HERE / 'manifest.json')
    art_by_path = {row['nativePath']: row for row in overlay['items']}
    source = IO['read'](HERE / 'source-contract.json')['items']
    actor_spec = IO['read'](HALO['SOURCE'])
    actors = SHARED['load_actors'](actor_spec['previewRoleLayers'])
    rows = []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        depth = GARMENT['verified_depths'](archive, actor_spec['layerDepthConfig'])
        for origin in source:
            native = origin['nativePath']
            action = Path(native).stem.split('_')[-1]
            asset = art_by_path[native]
            raw = archive.read(SHARED['PREFIX'] + native)
            if IO['digest'](raw) != origin['sourceSha256']:
                raise ValueError(f'Fixed garment changed at {native}')
            records = origin['metadata']['frames']
            stride = len(records) // 4
            above_face = [depth[action]['cladorn'][head] >= depth[action]['face'][head] for head in range(4)]
            face_counts, failures = 0, []
            for frame, exported in zip(records, asset['frames'], strict=True):
                heading, step = divmod(exported['index'], stride)
                if not above_face[heading]:
                    continue
                old = CODEC['decode_native_frame'](raw, frame)
                path = ROOT / exported['file']
                if IO['record'](path)['sha256'] != exported['sha256']:
                    raise ValueError(f'Garment PNG differs at {path}')
                with Image.open(path) as handle:
                    new = handle.convert('RGBA')
                for actor, actions in actors.items():
                    offset, face = actions[action]['face'][heading * 6 + step]
                    for alpha in (32, 128):
                        face_mask = WARDROBE['mask'](face, offset, alpha)
                        before, after = [WARDROBE['overlap'](face_mask, WARDROBE['mask'](
                            image, frame['frameOffset'], alpha)) for image in (old, new)]
                        face_counts += 1
                        if after > before:
                            failures.append({'actor': actor, 'slot': exported['index'], 'alpha': alpha,
                                             'stockObscured': before, 'ownObscured': after})
            rows.append({'nativePath': native, 'aboveFace': above_face, 'faceChecks': face_counts, 'failures': failures})
    result = {'manifest': IO['record'](HERE / 'manifest.json'), 'nativeRuntimeVerified': False, 'routes': rows}
    IO['json_write'](HERE / 'overlay-audit.json', result, check)
    failures = [row['nativePath'] for row in rows if row['failures']]
    print(f"{len(rows)} paths, {sum(row['faceChecks'] for row in rows)} direct face overlap checks")
    if failures:
        raise ValueError('New direct face overlap in: ' + ', '.join(failures))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    verify(parser.parse_args().check)
