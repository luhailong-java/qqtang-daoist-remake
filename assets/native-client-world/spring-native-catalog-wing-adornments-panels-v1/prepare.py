"""Fit a second group of exact original wing paintings to their native directional mounts."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-wing-adornments-cels-v1/prepare.py'))
IO, BACK, SHARED, HALO, FIT, WORLD, FOOT, READER, SHOP = (
    ENGINE[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','FOOT','READER','SHOP')
)
ITEMS = (197,1351,1664,1863,1981,2176,2291,2294)
PAIRED_FROM_SINGLE = {2291,2294}


def select(readback, source, icons, ids):
    installed = {r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](readback)['resources']}
    items = []
    for row in source['items']:
        ident = row['item_id']
        if ident not in ids:
            continue
        rid = row['resource_id']
        paths = [f'object/fpack/fpack{rid}_{a}.img' for a in ('stand','walk')]
        icon = f'res/uiRes/icon/fpack/fpack{rid}.img'
        if row['category'] != 'fpack' or not set(paths) <= set(row['installed_files']):
            raise ValueError(f'{ident} has no exact catalog wing binding')
        if any(path.casefold() in installed for path in paths):
            raise ValueError(f'{ident} already has a candidate match route')
        if installed.get(icon.casefold()) != icons[icon]['sha256']:
            raise ValueError(f'{ident} exact original inventory receipt is absent')
        items.append({'itemId':ident,'resourceId':rid,'iconPath':icon,
                      'iconSha256':icons[icon]['sha256'],'nativePaths':paths})
    if len(items) != len(ids):
        raise ValueError('A selected exact wing ID was not present')
    return {'baseline':IO['record'](readback.resolve()),'items':items}


def two_sides(art):
    """The inventory painting contains one wing surface with reversible feather trim."""
    pair = Image.new('RGBA',(art.width*2,art.height))
    pair.alpha_composite(art,(0,0))
    pair.alpha_composite(ImageOps.mirror(art),(art.width,0))
    return pair


def build(readback, check, scope=HERE, ids=ITEMS, reversible=PAIRED_FROM_SINGLE):
    key = scope/'selection.json'
    registry = IO['read'](BACK['CATALOG'])
    icons = {r['nativePath']:r for r in IO['read'](ENGINE['ICONS'])['items']}
    selection = select(readback,registry,icons,ids) if readback else IO['read'](key)
    picked = IO['json_write'](key,selection,check)
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    assets, source, reports, gallery, pending, originals = [],[],[],[],[],{}

    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('fixed catalog diverged')
        idx = archive.read(prefix+'data/object.idx')
        packed = {r['path'].replace('\\','/').casefold() for r in
                  READER.parse_index(idx,archive.getinfo(prefix+'data/object.pkg').file_size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        layers_path = BACK['BACK']['LAYER_PATH']
        raw_layers = archive.read(prefix+layers_path)
        cfg = ConfigParser(interpolation=None)
        cfg.read_string(raw_layers.decode('gb18030'))
        layers = {a:{d:{p:cfg.getint(a,f'{k}_z_{d}') for p,k in ENGINE['PARTS']}
                  for d in SHARED['DIRECTIONS']} for a in ('stand','walk')}

        for item in selection['items']:
            ident = item['itemId']
            paths = item['nativePaths']
            if ident not in offers or any(p.casefold() in packed for p in paths):
                raise ValueError(f'{ident} offer or native mount is unavailable')
            art,refs = BACK['own_art'](item,icons)
            prepared = two_sides(art) if ident in reversible else art
            pair,cache = [],{}
            try:
                for path in paths:
                    action = Path(path).stem.rsplit('_',1)[1]
                    raw = archive.read(prefix+path)
                    identity = IO['digest'](raw),repr(layers[action])
                    if identity not in cache:
                        cache[identity] = ENGINE['render'](raw,ident,prepared,actors,layers[action])
                    pair.append((path,action,raw,*cache[identity]))
            except ValueError as reason:
                pending.append({'itemId':ident,'nativePaths':paths,'reason':str(reason)})
                continue
            actions = []
            for path,action,old,binary,meta,frames,details in pair:
                folder = scope / str(ident) / action
                record = {'nativePath':path,'sourceSha256':IO['digest'](old),'sourcePacked':False,'sourceLoose':True}
                file = IO['write'](folder/Path(path).name,binary,check)
                mapped = [{'index':i,**IO['png_write'](folder/f'{i:02}.png',sprite,check)} for i,sprite in frames.items()]
                assets.append({**record,**file,'frames':mapped})
                source.append({**record,'metadata':meta})
                actions.append({'nativePath':path,'frames':details})
                originals[path] = old
            _,_,_,_,meta,frames,_ = pair[0]
            gallery.append((ident,meta,frames))
            reports.append({'itemId':ident,'originalArt':refs,'derivedPairFromSingle':ident in reversible,'actions':actions})

    previews = [IO['png_write'](scope/'preview'/f'{i//6+1:02}.png',FIT['contact'](gallery[i:i+6],actors,layers['stand']),check)
                for i in range(0,len(gallery),6)]
    evidence = IO['json_write'](scope/'render-evidence.json',{'selection':picked,'items':reports,'pending':pending,
                'mountDepth':{'nativePath':layers_path,'sha256':IO['digest'](raw_layers),'layers':layers},
                'shopSha256':IO['digest'](shop),'preview':previews},check)
    contract = IO['json_write'](scope/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                              'items':source},check)
    manifest = scope/'manifest.json'
    identified = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                                'renderEvidence':evidence,'items':assets},check)
    print(f'{len(reports)} wing designs, {len(assets)} native routes, {sum(len(r["frames"]) for r in assets)} nonempty positions')
    for row in pending:
        print(f'{row["itemId"]}: {row["reason"]}')
    return manifest,identified,originals,assets


def main(scope, ids, reversible):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--verify-baseline',type=Path)
    args = cli.parse_args()
    result = build(args.from_readback,args.check,scope,ids,reversible)
    if args.fixture:
        WORLD['exercise'](*result,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,result[2])


if __name__ == '__main__':
    main(HERE,ITEMS,PAIRED_FROM_SINGLE)
