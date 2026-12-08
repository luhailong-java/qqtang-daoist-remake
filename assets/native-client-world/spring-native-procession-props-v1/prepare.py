"""Fit the original festival instruments and procession props to the native back mounts."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-catalog-held-backpack-cels-v1/prepare.py'))
IO = MOTION['IO']
ITEMS = (1219, 1362, 2645, 2646, 4162, 4166, 4273, 4341)


def select(readback, catalog, icons, items=ITEMS):
    live = {row['nativePath'].casefold(): row['installedSha256'] for row in IO['read'](readback)['resources']}
    result = []
    for item in items:
        entry = catalog[item]
        number = entry['resource_id']
        key = f'res/uiRes/icon/npack/npack{number}.img'
        paths = tuple(f'object/npack/npack{number}_{action}.img' for action in ('stand','walk'))
        if (entry['category'] != 'npack' or not set(paths).issubset(entry['installed_files'])
                or live.get(key.casefold()) != icons[key]['sha256']):
            raise ValueError(f'{item} does not have its exact original artwork and recorded attachment')
        if any(path.casefold() in live for path in paths):
            raise ValueError(f'{item} would overwrite a verified back attachment')
        result.append({'itemId':item,'resourceId':number,'iconPath':key,'iconSha256':icons[key]['sha256'],
                       'nativePaths':list(paths)})
    return {'baseline':IO['record'](readback.resolve()), 'items':result}


def register(raw, item, art, actors, depth):
    result = MOTION['render'](raw,item,art,actors,depth)
    for frame in result[3]:
        if frame['alphaOverlap'] < .48 and frame['placement'].get('projection') != 'transparent slot':
            raise ValueError(f'Frame {frame["index"]} requires additional painted silhouette at {frame["alphaOverlap"]}')
    return result


def main(scope=HERE, items=ITEMS, purpose=__doc__):
    parser = argparse.ArgumentParser(description=purpose)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    build = MOTION['build']
    build.__globals__.update(HERE=scope,select=lambda base,db,icons:select(base,db,icons,items),
                             render=register,__doc__=purpose)
    result = build(args.from_readback,args.check)
    if result[3] and args.fixture:
        MOTION['WORLD']['exercise'](*result,args.check)


if __name__ == '__main__':
    main()
