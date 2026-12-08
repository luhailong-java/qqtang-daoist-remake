"""Register single-object alternatives for the native fpack equipment mounts."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
WINGS = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-panels-v1/prepare.py'))
IO, BACK, SHARED, HALO, FIT, WORLD, FOOT, READER, SHOP = (
    WINGS[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','FOOT','READER','SHOP')
)
CELLS = WINGS['ENGINE']['CELLS']
ITEMS = (1204,1206,1208,1978,2173,2290,2388,2632,2633,2634,3762,3766)


def original_prop(raw, ident, art, actors, layer):
    data,meta,frames,notes = CELLS['render'](raw,ident,art,actors,layer)
    for row in notes:
        if row['placement']['projection'] != 'transparent slot' and row['alphaOverlap'] < .48:
            raise ValueError(f'frame {row["index"]} requires a separate side painting at {row["alphaOverlap"]:.3f}')
    return data,meta,frames,notes


def build(readback, check):
    selected_path = HERE/'selection.json'
    catalog = IO['read'](BACK['CATALOG'])
    icons = {item['nativePath']:item for item in IO['read'](WINGS['ENGINE']['ICONS'])['items']}
    selection = WINGS['select'](readback,catalog,icons,ITEMS) if readback else IO['read'](selected_path)
    selected = IO['json_write'](selected_path,selection,check)
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    assets, source, evidence, gallery, pending, originals = [],[],[],[],[],{}
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        registry = archive.read(catalog['sourceMember'])
        if IO['digest'](registry) != catalog['sourceMemberSha256']:
            raise ValueError('fixed catalog registration changed')
        index = archive.read(prefix+'data/object.idx')
        size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {entry['path'].replace('\\','/').casefold() for entry in READER.parse_index(index,size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](shop)
        layers_path = BACK['BACK']['LAYER_PATH']
        layer_bytes = archive.read(prefix+layers_path)
        layers = ConfigParser(interpolation=None)
        layers.read_string(layer_bytes.decode('gb18030'))
        depth = {action:{d:{key:layers.getint(action,f'{native}_z_{d}') for key,native in WINGS['ENGINE']['PARTS']}
                 for d in SHARED['DIRECTIONS']} for action in ('stand','walk')}
        for row in selection['items']:
            ident = row['itemId']
            paths = row['nativePaths']
            if ident not in offers or any(p.casefold() in packed for p in paths):
                raise ValueError(f'{ident} offer or fixed loose resource registration is unavailable')
            art, refs = BACK['own_art'](row,icons)
            motions,cache = [],{}
            try:
                for path in paths:
                    action = Path(path).stem.rsplit('_',1)[1]
                    raw = archive.read(prefix+path)
                    signature = IO['digest'](raw),repr(depth[action])
                    if signature not in cache:
                        cache[signature] = original_prop(raw,ident,art,actors,depth[action])
                    motions.append((path,action,raw,*cache[signature]))
            except ValueError as exc:
                pending.append({'itemId':ident,'nativePaths':paths,'reason':str(exc)})
                continue
            visible = []
            for path,action,raw,data,meta,frames,notes in motions:
                directory = HERE/str(ident)/action
                binding = {'nativePath':path,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
                image_ref = IO['write'](directory/Path(path).name,data,check)
                frame_refs = [{'index':i,**IO['png_write'](directory/f'{i:02}.png',im,check)} for i,im in frames.items()]
                assets.append({**binding,**image_ref,'frames':frame_refs})
                source.append({**binding,'metadata':meta})
                visible.append({'nativePath':path,'frames':notes})
                originals[path] = raw
            _,_,_,_,meta,frames,_ = motions[0]
            gallery.append((ident,meta,frames))
            evidence.append({'itemId':ident,'originalArt':refs,'actions':visible})
    previews = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',FIT['contact'](gallery[i:i+6],actors,depth['stand']),check)
                for i in range(0,len(gallery),6)]
    report = IO['json_write'](HERE/'render-evidence.json',{'selection':selected,'items':evidence,'pending':pending,
              'mountDepth':{'nativePath':layers_path,'sha256':IO['digest'](layer_bytes),'layers':depth},
              'shopSha256':IO['digest'](shop),'preview':previews},check)
    contract = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':catalog['sourceArchiveSha256'],
                             'items':source},check)
    manifest = HERE/'manifest.json'
    manifest_ref = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                                  'renderEvidence':report,'items':assets},check)
    print(f'{len(evidence)} original attachments, {len(assets)} native routes, {sum(len(row["frames"]) for row in assets)} positions')
    for row in pending:
        print(f'{row["itemId"]}: {row["reason"]}')
    return manifest,manifest_ref,originals,assets


if __name__ == '__main__':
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
