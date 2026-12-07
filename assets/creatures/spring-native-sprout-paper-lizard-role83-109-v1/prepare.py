"""Compile the Sprout Seed, Paper Trooper and Ink Scale native appearances."""

import argparse
from functools import partial
import json
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent/'spring-native-lotus-lantern-role126-v1/prepare.py'))
ADVENTURE,FIT,IO,READER,STOCK,TOOLS,SHARED = (BASE[key] for key in ('ADVENTURE','FIT','IO','READER','STOCK','TOOLS','SHARED'))
DESIGNS = ((30000,83,92,18301,29201),(30004,83,93,18301,29301),(30000,69,94,16901,29401),(30061,109,177,18301,37701))
REFERENCES = {
    30000:('spring-native-lotus-lantern-role126-v1/30078-half1.png','spring-native-apricot-reed-serpent-role70-110-v1/30002-ends.png'),
    30004:('spring-native-paper-bamboo-role127-v1/30080-half1.png','spring-native-apricot-reed-serpent-role70-110-v1/30003-ends.png'),
    30061:('spring-native-apricot-reed-serpent-role70-110-v1/30062-motion.png','spring-native-apricot-reed-serpent-role70-110-v1/30062-ends-alpha.png'),
}


def source_sheets(entity, check):
    wide = entity==30000
    layouts = {'motion':(4,3),'ends':(4,3) if wide else (3,3)}
    paths = dict(zip(layouts,REFERENCES[entity],strict=True))
    cels = {}
    for name,grid in layouts.items():
        reference = HERE.parent/paths[name]
        if (entity,name)==(30004,'ends'):
            original = HERE/'30004-ends.png'
            IO['json_write'](original.with_suffix('.png.generation.json'),{**IO['record'](original),
                'toolOutput':(HERE/'30004-ends-tool-output.txt').read_text(encoding='ascii').strip(),
                'prompt':IO['record'](HERE/'30004-ends-prompt.txt'),
                'references':[IO['record'](HERE.parents[2]/'assets/maps/exploration/creatures/30004-master-v1.png'),IO['record'](reference)],
                'purpose':'Original Paper Trooper supplied to the accepted transparency and framing edit'},check)
            cels[name] = BASE['sheet'](entity,'ends-final',check,folder=HERE,grid=grid,reference=original,minimum_alpha=228)
        else:
            cels[name] = BASE['sheet'](entity,name,check,folder=HERE,grid=grid,reference=reference)
    exchange_grid = {30000:(4,2),30004:(1,1),30061:(3,1)}[entity]
    columns = [0,795,1435,2172] if entity==30061 else None
    cels['exchange'] = BASE['sheet'](entity,'exchange',check,folder=HERE,grid=exchange_grid,
                                   reference=HERE/f'{entity}-motion.png',col_cuts=columns)
    return cels


def painted(cels, atlas, index, tilt=0):
    image,bounds = cels[atlas][index]
    if tilt:
        image = image.rotate(tilt,expand=True,resample=Image.Resampling.BICUBIC)
        image = image.crop(image.getchannel('A').getbbox())
    return image,{'atlas':atlas,'cell':index,'cropLTRB':bounds,'tiltDegrees':tilt}


def idle(cels, _direction, phase, _tilt, *, donor, entity):
    if donor==69:
        return painted(cels,'ends',(0,1,2,3,0,3)[phase], (0,0,0,0,2,-1)[phase])
    phase_slots = (0,2,3) if entity==30000 else (0,1,2)
    return painted(cels,'ends',phase_slots[phase%3])


def walk(cels, direction, phase, _tilt, *, donor, entity):
    if entity!=30000:
        repair = {30004:{3:0},30061:{2:0,1:1,3:2}}[entity]
        if phase%3 == 2 and direction in repair:
            return painted(cels,'exchange',repair[direction])
        return painted(cels,'motion',4*(phase%3)+direction)
    if donor==69:
        atlas,row = (('motion',0),('motion',1),('exchange',1),('motion',0),('exchange',0),('motion',2))[phase]
        if phase==3:
            return painted(cels,atlas,4*row+direction,2 if direction in (0,3) else -2)
    elif phase%3 == 2 and direction in (1,3):
        atlas,row = 'exchange',0
    else:
        atlas,row = 'motion',phase%3
    return painted(cels,atlas,4*row+direction)


def retreat(cels, _direction, phase, _tilt, *, donor, entity):
    if entity!=30000:
        return painted(cels,'ends',phase+3)
    order = range(4,12) if donor==69 else (4,5,7,9,10,11)
    return painted(cels,'ends',order[phase])


def build(check):
    fixed = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, stock = FIT['package'](STOCK)
    indexed = TOOLS['entries_by_path'](stock)
    sheets, appearances, render = {}, [], []
    for npc, donor, role, source_cloth, private_cloth in DESIGNS:
        if npc not in sheets:
            sheets[npc] = source_sheets(npc,check)
        frames, drawn = {}, {}
        for action, select in (('stand',idle),('walk',walk),('die',retreat)):
            source = f'object/cloth/cloth{source_cloth}_{action}.img'
            data,_ = READER.unpack_resource(package,indexed[source])
            render_slot = partial(select,donor=donor,entity=npc)
            frames[action],drawn[action] = SHARED['make_bank'](HERE/str(role),f'cloth{private_cloth}_{action}.img',
                (action,source_cloth),data,sheets[npc],check,render_slot,True)
        maps = {str(map_id):count for map_id, entity, old, count, _ in fixed['placements'] if (entity,old)==(npc,donor)}
        variant = {'npcId':npc,'sourceImageId':donor,'privateImageId':role,'privateCloth':private_cloth,'maps':maps}
        appearances.append({**variant,'frames':frames})
        render.append({**variant,'art':drawn})
    manifest = HERE/'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':appearances},check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'render':render},check)
    _,_,_,maps,banks = ADVENTURE['load'](manifest)
    print(f'{len(banks)} banks, {sum(row["nonemptyPositions"] for row in banks)} native positions, {len(maps)} battlefields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
