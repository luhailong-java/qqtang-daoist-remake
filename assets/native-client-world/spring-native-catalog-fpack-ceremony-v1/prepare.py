"""Register long single-object wardrobe accessories at their original four-direction mounts."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent/'spring-native-catalog-fpack-props-v1/prepare.py'))
IO, BACK, SHARED, HALO, FIT, WORLD, FOOT, READER, SHOP, WINGS = (
    BASE[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','FOOT','READER','SHOP','WINGS')
)
ITEMS = (1429,1430,1431,1559,1661,2172,2528,2529,2636,3764,3765)


def build(readback, check):
    catalog = IO['read'](BACK['CATALOG'])
    icons = {item['nativePath']:item for item in IO['read'](WINGS['ENGINE']['ICONS'])['items']}
    selection = HERE/'selection.json'
    entries = WINGS['select'](readback,catalog,icons,ITEMS) if readback else IO['read'](selection)
    pick = IO['json_write'](selection,entries,check)
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    assets, source, items, held, previews, old = [],[],[],[],[],{}

    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        if IO['digest'](archive.read(catalog['sourceMember'])) != catalog['sourceMemberSha256']:
            raise ValueError('fixed source inventory changed')
        index = archive.read(prefix+'data/object.idx')
        size = archive.getinfo(prefix+'data/object.pkg').file_size
        mounted = {r['path'].replace('\\','/').casefold() for r in READER.parse_index(index,size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        layer_path = BACK['BACK']['LAYER_PATH']
        layers = archive.read(prefix+layer_path)
        cfg = ConfigParser(interpolation=None)
        cfg.read_string(layers.decode('gb18030'))
        layer = {a:{d:{p:cfg.getint(a,f'{n}_z_{d}') for p,n in WINGS['ENGINE']['PARTS']}
                 for d in SHARED['DIRECTIONS']} for a in ('stand','walk')}

        for entry in entries['items']:
            ident = entry['itemId']
            paths = entry['nativePaths']
            if ident not in offers or any(p.casefold() in mounted for p in paths):
                raise ValueError(f'{ident} no longer has its exact original loose mount')
            art, refs = BACK['own_art'](entry,icons)
            rolls,cache = [],{}
            try:
                for path in paths:
                    action = Path(path).stem.rsplit('_',1)[1]
                    original = archive.read(prefix+path)
                    signature = IO['digest'](original),repr(layer[action])
                    if signature not in cache:
                        cache[signature] = BASE['original_prop'](original,ident,art,actors,layer[action])
                    rolls.append((path,action,original,*cache[signature]))
            except ValueError as exc:
                held.append({'itemId':ident,'nativePaths':paths,'reason':str(exc)})
                continue
            report = []
            for path,action,original,binary,meta,frames,details in rolls:
                folder = HERE/str(ident)/action
                key = {'nativePath':path,'sourceSha256':IO['digest'](original),'sourcePacked':False,'sourceLoose':True}
                asset = IO['write'](folder/Path(path).name,binary,check)
                frame_files = [{'index':i,**IO['png_write'](folder/f'{i:02}.png',frame,check)} for i,frame in frames.items()]
                assets.append({**key,**asset,'frames':frame_files})
                source.append({**key,'metadata':meta})
                old[path] = original
                report.append({'nativePath':path,'frames':details})
            _,_,_,_,meta,frames,_ = rolls[0]
            items.append({'itemId':ident,'originalArt':refs,'actions':report})
            previews.append((ident,meta,frames))

    images = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',FIT['contact'](previews[i:i+6],actors,layer['stand']),check)
              for i in range(0,len(previews),6)]
    evidence = IO['json_write'](HERE/'render-evidence.json',{'selection':pick,'items':items,'pending':held,
                'mountDepth':{'nativePath':layer_path,'sha256':IO['digest'](layers),'layers':layer},
                'shopSha256':IO['digest'](shop),'preview':images},check)
    record = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':catalog['sourceArchiveSha256'],
                           'items':source},check)
    manifest = HERE/'manifest.json'
    pointer = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':record,
                              'renderEvidence':evidence,'items':assets},check)
    print(f'{len(items)} original props, {len(assets)} routes, {sum(len(a["frames"]) for a in assets)} nonempty positions')
    for row in held:
        print(f'{row["itemId"]}: {row["reason"]}')
    return manifest,pointer,old,assets


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    args = parser.parse_args()
    result = build(args.from_readback,args.check)
    if args.fixture:
        WORLD['exercise'](*result,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,result[2])
