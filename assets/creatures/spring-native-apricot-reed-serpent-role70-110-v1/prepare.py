"""Build three authored appearances from the shared stock Role70 and Role110 animation envelope."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
LOTUS = HERE.parent/'spring-native-lotus-lantern-role126-v1'
ADAPTER = runpy.run_path(str(LOTUS/'prepare.py'))
ADVENTURE,FIT,IO,READER,STOCK,TOOLS,SHARED = (ADAPTER[key] for key in ('ADVENTURE','FIT','IO','READER','STOCK','TOOLS','SHARED'))
ROLES = ((30002,70,90,29001),(30003,70,91,29101),(30062,110,171,37101))
REFERENCES = {
    30002:('spring-native-gourd-mushroom-role129-v1/30084-motion.png','spring-native-jade-seal-role30-v1/effects-master.png'),
    30003:('spring-native-paper-bamboo-role127-v1/30081-half1.png','spring-native-bamboo-basket-role29-v1/birth-and-fade-master.png'),
    30062:('spring-native-crab-fish-role144-v1/30098-motion.png','spring-native-dew-jade-slime-role33-v1/native-contact.png'),
}
REPAIRED = {(30003,'motion'):'motion-alpha',(30062,'ends'):'ends-alpha'}


def record_draft(entity, stage, reference, check, purpose='Original reference supplied to the accepted transparency edit'):
    atlas = HERE/f'{entity}-{stage}.png'
    with Image.open(atlas) as image:
        size = list(image.size)
    IO['json_write'](atlas.with_suffix('.png.generation.json'),{**IO['record'](atlas),
        'generationOutput':(HERE/f'{entity}-{stage}-tool-output.txt').read_text(encoding='ascii').strip(),
        'prompt':IO['record'](HERE/f'{entity}-{stage}-prompt.txt'),
        'references':[IO['record'](HERE.parents[2]/f'assets/maps/exploration/creatures/{entity}-master-v1.png'),IO['record'](reference)],
        'size':size,'purpose':purpose},check)


def master_cells(entity, stage, grid, path, check):
    name = REPAIRED.get((entity,stage),stage)
    reference = HERE.parent/path
    if name != stage:
        record_draft(entity,stage,reference,check)
        reference = HERE/f'{entity}-{stage}.png'
    if entity == 30003 and stage == 'ends':
        record_draft(entity,'ends-framed',HERE/'30003-ends.png',check,'Additional framing comparison for original reed idle and fade')
    options = {}
    if entity == 30062 and stage == 'motion':
        options['row_cuts'] = [0,360,694,1086]
    if entity == 30062 and stage == 'ends':
        options['minimum_alpha'] = 160
    return ADAPTER['sheet'](entity,name,check,folder=HERE,grid=grid,reference=reference,**options)


def idle(cels, _direction, phase, _tilt):
    index = phase % 3
    art,bounds = cels['ends'][index]
    return art,{'atlas':'ends','cell':index,'cropLTRB':bounds}


def walk(cels, direction, phase, _tilt):
    index = 4*(phase % 3)+direction
    art,bounds = cels['motion'][index]
    turn = 0
    if phase == 5 and direction in (0,2):
        turn = -2 if direction == 0 else 2
        art = art.rotate(turn,expand=True,resample=Image.Resampling.BICUBIC)
        art = art.crop(art.getchannel('A').getbbox())
    return art,{'atlas':'motion','cell':index,'cropLTRB':bounds,'followThroughDegrees':turn}


def retreat(cels, _direction, phase, _tilt):
    index = phase + 3
    art,bounds = cels['ends'][index]
    return art,{'atlas':'ends','cell':index,'cropLTRB':bounds}


def build(check):
    fixed = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, stock = FIT['package'](STOCK)
    indexed = TOOLS['entries_by_path'](stock)
    appearances, render = [], []
    for npc, source, private, private_cloth in ROLES:
        cels = {name:master_cells(npc,name,grid,reference,check)
                for name, grid, reference in zip(('motion','ends'),((4,3),(3,3)),REFERENCES[npc],strict=True)}
        frames, cells = {}, {}
        for action, drawer in (('stand',idle),('walk',walk),('die',retreat)):
            donor = f'object/cloth/cloth17001_{action}.img'
            data, _ = READER.unpack_resource(package,indexed[donor])
            frames[action],cells[action] = SHARED['make_bank'](HERE/str(private),f'cloth{private_cloth}_{action}.img',
                (action,17001),data,cels,check,drawer,True)
        maps = {str(map_id):count for map_id, entity, role, count, _ in fixed['placements'] if (entity,role)==(npc,source)}
        row = {'npcId':npc,'sourceImageId':source,'privateImageId':private,'privateCloth':private_cloth,'maps':maps}
        appearances.append({**row,'frames':frames})
        render.append({**row,'render':cells})
    manifest = HERE/'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':appearances},check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'nativeDrawings':render},check)
    _,_,_,maps,banks = ADVENTURE['load'](manifest)
    print(f'{len(banks)} action banks, {sum(row["nonemptyPositions"] for row in banks)} native positions, {len(maps)} battlefields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
