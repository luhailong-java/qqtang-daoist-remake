"""Register the original Zhang Fei idle and trigger animations to exclusive Role16 slots."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ROLE = runpy.run_path(str(HERE.parent / 'classics-zhang-fei-victory-v1/prepare.py'))
FIT = runpy.run_path(str(ROOT / 'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = ROLE['IO']
NATIVE = IO['NATIVE']
READER = NATIVE['reader']
ORIGINAL = FIT['ORIGINAL']
ACTIONS = {
    'wait': ('idle', 3, 2, [0, 1, 3, 4, 5], 8),
    'trigger': ('trigger', 4, 3, list(range(11)), 23),
}


def aliases(values):
    first = {}
    return [first.setdefault(value, index) for index, value in enumerate(values)]


def build(geometry, stock, check):
    items, source_rows, state_data = [], [], {}
    for action, (label, columns, rows, used_cells, count) in ACTIONS.items():
        path = f'object/cloth/cloth11601_{action}.img'
        shape = geometry['resources'][path]
        source = stock[path.lower()]
        if shape['frameCount'] != count or shape['directionCount'] != 1:
            raise ValueError(f'Unexpected native Role16 {action} structure')
        template = shape['frames']
        source_aliases = aliases([frame['payloadSha256'] for frame in template])
        distinct = sorted(set(source_aliases))
        slots = dict(zip(distinct, used_cells, strict=True))
        master = HERE / f'{label}-master.png'
        receipt = HERE / (master.name + '.generation.json')
        master_record = IO['record'](master)
        if master_record['sha256'] != IO['read'](receipt)['sha256']:
            raise ValueError(f'Artwork differs from its recorded output: {master}')
        with Image.open(master) as img:
            if img.mode != 'RGBA':
                raise ValueError(f'Missing true alpha: {master}')
            sw, sh = img.size
        native_metadata, _ = NATIVE['inspect_native'](source['raw'], metadata_only=True)
        frames, fitting = {}, {}
        for index in distinct:
            cell = slots[index]
            x, y = cell % columns, cell // columns
            box = [sw*x//columns, sh*y//rows, sw*(x+1)//columns, sh*(y+1)//rows]
            native = NATIVE['decode_native_frame'](source['raw'], native_metadata['frames'][index])
            try:
                frames[index], fitting[index] = FIT['authored_window']((master, box), native)
            except ValueError as error:
                raise ValueError(f'Role16 {action} position {index}: {error}') from error

        binary, readback = IO['encode'](shape, {idx:frames[original] for idx,original in enumerate(source_aliases)})
        if aliases([IO['digest'](picture.tobytes()) for picture in readback]) != source_aliases:
            raise ValueError(f'Original Role16 {action} repeats or unique positions changed')
        raw_path = HERE / Path(path).name
        binary_record = IO['write'](raw_path, binary, check)
        decoded = []
        sheet = Image.new('RGBA', (8 * 112, ((count + 7) // 8) * 139), '#223c34')
        draw = ImageDraw.Draw(sheet)
        for i, (expected, picture) in enumerate(zip(template, readback, strict=True)):
            seen = IO['measure'](picture)
            for level in ('8', '32'):
                original, current = expected['alpha'][level], seen[level]
                if max(abs(a-b) for a,b in zip(original['bounds'],current['bounds'],strict=True))>1 or (
                    abs(current['visiblePixels']/original['visiblePixels']-1)>.12
                ):
                    raise ValueError(f'Native opacity or boundary changed at Role16 {action} {i}')
            var = IO['png_write'](HERE / action / f'frame-{i:02d}.png', picture, check)
            decoded.append({'index':i, **var, 'sourceAlias':source_aliases[i],
                            'nativeOffset':expected['offset'], 'nativeSize':expected['size'],
                            'registration':fitting[source_aliases[i]], 'alpha':seen})
            px, py = 112*(i%8),139*(i//8)
            actor = Image.new('RGBA', (100,100))
            actor.alpha_composite(picture, tuple(expected['offset']))
            sheet.alpha_composite(actor, (px+6,py+6))
            draw.text((px+8,py+115), f'{i+1:02d}', fill='#f5e8ce')
        common = {'nativePath':path, 'sourceSha256':shape['sourceSha256'], 'sourcePacked':True, 'sourceLoose':False}
        items.append({**common,**binary_record,'frames':[{
            k:row[k] for k in ('index','file','sha256')} for row in decoded]})
        source_rows.append({**common, 'sourcePackageEntry':source['entry'],
                            'sourceCompressedSha256':source['stream'], 'metadata':native_metadata})
        state_data[action] = {'originalImage':master_record, 'generation':IO['record'](receipt), 'frames':decoded,
                              'nativePath':path,'readback':IO['png_write'](HERE/f'{label}-native-contact.png',sheet,check),
                              'unverifiedCompanion':path.removesuffix('.img')+'_m.img'}
    IO['json_write'](HERE/'manifest.json',{'schemaVersion':1,'roleId':16,'states':state_data,
                    'sourceGeometry':IO['record'](HERE/'source-geometry.json'),'items':items},check)
    return items,source_rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=ORIGINAL)
    parser.add_argument('--overlay',choices=('zhang-action-fixture-v1','zhang-action-live-v1'),default='zhang-action-fixture-v1')
    args=parser.parse_args()
    geometry=ROLE['capture'](list(ACTIONS))
    IO['json_write'](HERE/'source-geometry.json', geometry, args.check)
    original, _, packed=FIT['package'](ORIGINAL)
    names={f'object/cloth/cloth11601_{action}.img' for action in ACTIONS}
    stock={}
    for entry in packed:
        path=entry['path'].replace('\\','/').lower()
        if path in names:
            raw,stream=READER.unpack_resource(original,entry)
            stock[path]={'entry':entry,'raw':raw,'stream':stream}
    items,sources=build(geometry,stock,args.check)
    native_data,native_idx,current_rows=FIT['package'](args.base_data)
    current={row['path'].replace('\\','/').lower():row for row in current_rows}
    for source in sources:
        entry=current[source['nativePath'].lower()]
        raw,stream=READER.unpack_resource(native_data,entry)
        if (entry,IO['digest'](raw),stream)!=(source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError(f'A newer package already changed {source["nativePath"]}')
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](native_data)},'sourceIndex':{'sha256':IO['digest'](native_idx)},
              'items':sources}
    directory=HERE/args.overlay
    path=directory/'manifest.json'
    source=IO['json_write'](directory/'source-contract.json',contract,args.check)
    IO['json_write'](path,{'schemaVersion':1,'purpose':'Original Zhang Fei idle and trigger','sourceContract':source,
                           'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,path,contract,args.check)
    print('Role16 idle and trigger verified across 31 native frame slots.')


if __name__=='__main__':
    main()
