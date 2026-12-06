"""Recompose and verify the ten authored room sceneries from delivered assets."""

from pathlib import Path
import json
import runpy

from PIL import Image


HERE=Path(__file__).resolve().parent
APP=runpy.run_path(str(HERE/'prepare.py'))
ROOT,CODEC,RECIPES=APP['ROOT'],APP['CODEC'],APP['SCENES']


def read(path):
    return json.loads(path.read_bytes())


def evidence(item):
    path=(ROOT/item['file']).resolve(strict=True)
    path.relative_to(ROOT)
    if APP['sha'](path.read_bytes())!=item['sha256']:
        raise ValueError(f'Delivered artwork or evidence differs: {item["file"]}')
    return path


def geometry(metadata):
    return {**{key:value for key,value in metadata.items() if key!='sha256'},
            'frames':[{key:value for key,value in row.items() if key!='encodedPixelSha256'}
                      for row in metadata['frames']]}


def check():
    manifest=read(HERE/'manifest.json')
    source=read(evidence(manifest['sourceContract']))
    action=read(evidence(source['engineEvidence']))
    if (action['rectangles']['chatRoomBg']!=[11,62,491,426] or len(action['selectorActions'])!=2
            or action['runtimeExecuted'] or len(source['items'])!=len(RECIPES)):
        raise ValueError('Original native path and room action evidence differs')
    pictures={}
    for record in source['authoredSprites']:
        with Image.open(evidence(record['art'])) as image:
            pictures[record['elementId']]=image.copy()
    items=manifest['items']
    if len(items)!=10:
        raise ValueError('The native room menu must have ten delivered backgrounds')
    for index,(item,stock,recipe) in enumerate(zip(items,source['items'],RECIPES,strict=True)):
        if (item['roomBackgroundId']!=index or item['title']!=recipe[0] or
                item['nativePath']!=f'object/chatBg/chat{index}_stand.img' or
                stock['nativePath']!=item['nativePath'] or stock['sourceSha256']!=item['sourceSha256']):
            raise ValueError(f'Original room menu binding changed at {index}')
        raw=evidence(item).read_bytes()
        framing,_=CODEC['inspect_native'](raw,metadata_only=True)
        if geometry(framing)!=geometry(stock['metadata']):
            raise ValueError(f'Packed DIMG frame dimensions, alpha format or offset changed at {index}')
        frame,=framing['frames']
        image=CODEC['decode_native_frame'](raw,frame)
        preview,=item['frames']
        expected=APP['compose'](index,recipe,pictures)
        with Image.open(evidence(preview)) as decoded:
            if (image.mode!=decoded.mode or image.size!=decoded.size or image.tobytes()!=decoded.tobytes()
                    or image.tobytes()!=expected.tobytes() or image.getchannel('A').getextrema()!=(255,255)):
                raise ValueError(f'Room background does not match original artwork: {index}')
    preview=evidence(manifest['preview'])
    if not preview.is_file():
        raise ValueError('Missing preview contact sheet')
    print('Recomposed and verified 10 authored chat backgrounds and their native frame contracts.')


if __name__=='__main__':
    check()
