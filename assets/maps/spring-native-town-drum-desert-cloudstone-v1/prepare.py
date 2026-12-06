"""Encode the original desert cloudstone and town drum in their exact native windows."""

import argparse
from collections import Counter
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
CORE = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
ORIGINAL, ARCHIVE, MAPS, CODEC, READER = (CORE[name] for name in ('ORIGINAL', 'ARCHIVE', 'MAPS', 'CODEC', 'READER'))
digest, package, read, record = (CORE[name] for name in ('digest', 'package', 'read', 'record'))
write, write_json, write_png = (CORE[name] for name in ('write', 'write_json', 'write_png'))
coverage, authored_window = (CORE[name] for name in ('coverage', 'authored_window'))
MASTER = HERE / 'master.png'
DESIGNS = [
    (1004, 'desert', 'stand', [(0, 0, 630, 620)]),
    (3004, 'town', 'stand', [(630, 0, 1263, 620)]),
    (3004, 'town', 'die', [(0, 620, 630, 1246), (630, 620, 1263, 1246)]),
]


def build(check):
    pack, index, slots = package(ORIGINAL)
    by_path = {slot['path'].lower():slot for slot in slots}
    with ZipFile(ARCHIVE) as archive:
        registry = archive.read(CORE['UTIL']['REGISTRY'])
    usage = {1004: [], 3004: []}
    for path in sorted(MAPS.glob('*.json')):
        for layer in read(path)['layers']:
            counts = Counter(layer['values'])
            for element, matches in usage.items():
                if counts[element]:
                    matches.append({'map': path.stem, 'layer': layer['index'], 'positions': counts[element],
                                    'layout': record(path)})
    assert [sum(row['positions'] for row in usage[key]) for key in usage] == [521, 645]
    entries, sources = [], []
    preview = Image.new('RGBA', (475, 145), '#243b34')
    labels = ImageDraw.Draw(preview)
    ordinal = 0
    for element, family, state, regions in DESIGNS:
        native_path = f'object/mapElem/{family}/elem4_{state}.img'
        row = by_path[native_path.lower().replace('/', '\\')]
        actual_rule = re.search(rb'(?m)^class QQTMapElem%d\b[^\r\n]*(.*?)(?=^class |\Z)' % element, registry, re.S | re.M)
        if not actual_rule or re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', actual_rule[1]) != [str(element).encode()]:
            raise ValueError(f'No exact registry binding for {element}')
        data, source_stream = READER.unpack_resource(pack, row)
        metadata, _ = CODEC['inspect_native'](data, metadata_only=True)
        source_frames = metadata['frames']
        assert len(source_frames) == len(regions)
        shapes = {}
        windows = []
        for target, box in zip(source_frames, regions, strict=True):
            assert target['pixelMode'] == 3 and not target['empty']
            unpacked = CODEC['decode_native_frame'](data,target)
            image, evidence = authored_window((MASTER, box), unpacked)
            shapes[target['index']] = image
            windows.append({**evidence, 'sourceAlpha':coverage(unpacked.getchannel('A'))})
        binary, _, decoded = CODEC['replace_frames'](data, shapes)
        assert len(binary) == len(data)
        native_frames = []
        cursor = 0
        for (frame, image), evidence in zip(decoded, windows, strict=True):
            start = frame['pixelDataOffset']
            assert binary[cursor:start] == data[cursor:start]
            cursor = start + frame['pixelByteLength']
            assert frame['frameOffset'] == source_frames[frame['index']]['frameOffset']
            measured = coverage(image.getchannel('A'))
            for before, after in zip(evidence['sourceAlpha'], measured, strict=True):
                assert max(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)) <= 1
                assert abs(after['pixels']/before['pixels']-1) <= 0.12
            evidence['nativeAlpha'] = measured
            evidence['nativeOffset'] = frame['frameOffset']
            picture = HERE/str(element)/f'{state}-{frame["index"]:02d}.png'
            native_frames.append({'index':frame['index'], **write_png(picture,image,check)})
            preview.alpha_composite(image.resize((image.width*2,image.height*2),Image.Resampling.NEAREST),
                                    (ordinal*118+10,121-image.height*2))
            labels.text((ordinal*118+8,125),f'{element} {state} {frame["index"]}',fill='#f7ecce')
            ordinal += 1
        assert cursor == len(data)
        source = {'nativePath':native_path, 'sourceSha256':digest(data), 'sourcePacked':True, 'sourceLoose':False}
        sources.append({**source,'sourcePackageEntry':row,'sourceCompressedSha256':source_stream,'metadata':metadata})
        payload = write(HERE/str(element)/Path(native_path).name,binary,check)
        entries.append({**source,**payload,'frames':native_frames,'evidence':windows})
    write_png(HERE/'native-contact.png',preview,check)
    write_json(HERE/'render-evidence.json',{'schemaVersion':1,'placements':usage,'sourceIndexSha256':digest(index),
                                           'items':entries},check)
    return entries,sources


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=ORIGINAL)
    parser.add_argument('--overlay',choices=('town-desert-fixture-overlay-v1','town-desert-live-overlay-v1'),
                        default='town-desert-fixture-overlay-v1')
    args=parser.parse_args()
    items,sources=build(args.check)
    data,index,rows=package(args.base_data)
    by_path={row['path'].lower():row for row in rows}
    for source in sources:
        entry=by_path[source['nativePath'].lower().replace('/','\\')]
        assert entry==source['sourcePackageEntry']
        raw,compressed=READER.unpack_resource(data,entry)
        assert (digest(raw),compressed)==(source['sourceSha256'],source['sourceCompressedSha256'])
    directory=HERE/args.overlay
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':digest(data)},'sourceIndex':{'sha256':digest(index)},'items':sources}
    contract_ref=write_json(directory/'source-contract.json',contract,args.check)
    manifest=directory/'manifest.json'
    write_json(manifest,{'schemaVersion':1,'purpose':'Original native desert cloudstone and town scarlet drum',
                         'sourceContract':contract_ref,'items':[{k:v for k,v in row.items() if k!='evidence'} for row in items]},
               args.check)
    if args.fixture:
        CORE['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified native original cloudstone and scarlet drum, 3 resources / 4 frames.')


if __name__=='__main__':
    main()
