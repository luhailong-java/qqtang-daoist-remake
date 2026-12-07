"""Fit the approved Paper Spirit and Bamboo Doll originals to their remaining native views."""

import argparse
from functools import partial
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent/'spring-native-paper-bamboo-role127-v1'
WORK = runpy.run_path(str(ORIGINAL/'prepare.py'))
SHARED = WORK['SHARED']
ADVENTURE = SHARED['ADVENTURE']
FIT,IO,READER,STOCK,TOOLS = (SHARED[key] for key in ('FIT','IO','READER','STOCK','TOOLS'))
DESIGNS = ((30080,133,186,18708,38601),(30080,134,187,18709,38701),(30081,133,188,18708,38801))


def at_native_pose(cels, direction, phase, _tilt, *, entity, donor, action):
    if action=='stand':
        step = 0
    elif donor==134:
        step = (0,1,4)[phase%3]
    else:
        step = phase
    return WORK['walk'](entity,cels,direction,step,False)


def prepare(check):
    fixed = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, rows = FIT['package'](STOCK)
    native = TOOLS['entries_by_path'](rows)
    cels = {entity:{name:WORK['read_sheet'](entity,name,True) for name in
                   (('half1','half2','exchange') if entity==30081 else ('half1','half2'))}
            for entity in (30080,30081)}
    plans,render = [],[]
    for entity,donor,private,source_cloth,private_cloth in DESIGNS:
        banks, slots = {}, {}
        for action in ('stand','walk'):
            path = f'object/cloth/cloth{source_cloth}_{action}.img'
            original,_ = READER.unpack_resource(package,native[path])
            pick = partial(at_native_pose,entity=entity,donor=donor,action=action)
            banks[action],slots[action] = SHARED['make_bank'](HERE/str(private),f'cloth{private_cloth}_{action}.img',
                (action,source_cloth),original,cels[entity],check,pick,True)
        maps = {str(mid):count for mid,npc,image,count,_ in fixed['placements'] if (npc,image)==(entity,donor)}
        row = {'npcId':entity,'sourceImageId':donor,'privateImageId':private,'privateCloth':private_cloth,'maps':maps}
        plans.append({**row,'frames':banks})
        render.append({**row,'frames':slots})
    manifest = HERE/'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':plans},check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'existingArtworkDirectory':ORIGINAL.relative_to(HERE.parents[2]).as_posix(),
        'render':render},check)
    _,_,_,maps,rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} native banks, {sum(row["nonemptyPositions"] for row in rows)} visible slots, {len(maps)} battlefields.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    prepare(parser.parse_args().check)
