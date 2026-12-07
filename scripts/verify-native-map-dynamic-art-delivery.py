"""Check complete selectable map previews and placed destruction artwork for offline delivery."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT/'docs/native-spring-map-dynamic-delivery-20261206.json'
SHARED = runpy.run_path(str(ROOT/'scripts/verify-native-standing-art-delivery.py'))
CODEC, RECORDED = SHARED['CODEC'], SHARED['recorded']
EXPECTED = {'positiveLifetimeDestruction':85, 'selectableRoomMapPreviews':325}


def verify(manifest):
    data=json.loads(manifest.read_bytes())
    scopes=data['scopes']
    if data['selectableDirectoryEntries']!=376 or scopes.keys()!=EXPECTED.keys():
        raise ValueError('Recorded native map destruction or room picker scope changed')
    for scope,limit in EXPECTED.items():
        rows=scopes[scope]
        if len(rows)!=limit or len({row['nativePath'].lower() for row in rows})!=limit:
            raise ValueError(f'{scope}: missing or repeated native path')
        count=0
        for row in rows:
            key=row['nativePath']
            if row['sha256']==row['sourceSha256']:
                raise ValueError(f'{key}: runtime has no authored replacement')
            raw=RECORDED(ROOT,row).read_bytes()
            meta,_=CODEC['inspect_native'](raw,metadata_only=True)
            native={frame['index']:frame for frame in meta['frames'] if not frame['empty']}
            if {frame['index'] for frame in row['frames']}!=native.keys():
                raise ValueError(f'{key}: different nonempty native frame positions')
            for item in row['frames']:
                image=CODEC['decode_native_frame'](raw,native[item['index']])
                with Image.open(RECORDED(ROOT,item)) as check:
                    if (image.mode,image.size,image.tobytes())!=(check.mode,check.size,check.tobytes()):
                        raise ValueError(f'{key}: decoded native pixels differ at {item["index"]}')
                count+=1
        print(f'Verified {limit} {scope} paths and {count} nonempty native frame positions.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,default=DEFAULT)
    args=parser.parse_args()
    verify(args.manifest.resolve(strict=True))
