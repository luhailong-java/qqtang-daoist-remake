"""Compile authored Cotton Cloud and Jade Ant appearances from the same native donor."""

import argparse
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/'spring-native-sprout-paper-lizard-role83-109-v1'
PIPE = runpy.run_path(str(PREVIOUS/'prepare.py'))
ADVENTURE,FIT,IO,READER,STOCK,TOOLS,SHARED = (PIPE[key] for key in ('ADVENTURE','FIT','IO','READER','STOCK','TOOLS','SHARED'))
DESIGNS = ((30001,69,98,29801),(30064,112,183,38301))
REFERENCES = {
    30001: ('spring-native-lotus-lantern-role126-v1/30079-half1.png',
            'spring-native-lotus-lantern-role126-v1/30079-half2.png',
            'spring-native-sprout-paper-lizard-role83-109-v1/30000-ends.png'),
    30064: ('spring-native-crab-fish-role144-v1/30097-motion.png',
            'spring-native-gourd-mushroom-role129-v1/30084-motion.png',
            'spring-native-apricot-reed-serpent-role70-110-v1/30062-ends-alpha.png'),
}


def idle(cels, _direction, phase, _tilt):
    return PIPE['painted'](cels,'ends',(0,1,2,3,0,3)[phase],(0,0,0,0,2,-1)[phase])


def walk(cels, direction, phase, _tilt):
    atlas = 'first' if phase<3 else 'second'
    return PIPE['painted'](cels,atlas,4*(phase%3)+direction)


def retreat(cels, _direction, phase, _tilt):
    return PIPE['painted'](cels,'ends',phase+4)


def build(check):
    fixed = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, rows = FIT['package'](STOCK)
    by_path = TOOLS['entries_by_path'](rows)
    appearances, proof = [], []
    for npc, donor, private, cloth in DESIGNS:
        cels = {name:PIPE['BASE']['sheet'](npc,name,check,folder=HERE,grid=(4,3),reference=HERE.parent/reference)
                for name,reference in zip(('first','second','ends'),REFERENCES[npc],strict=True)}
        banks,evidence = {},{}
        for action,drawer in (('stand',idle),('walk',walk),('die',retreat)):
            path = f'object/cloth/cloth16901_{action}.img'
            native,_ = READER.unpack_resource(package,by_path[path])
            banks[action],evidence[action] = SHARED['make_bank'](HERE/str(private),f'cloth{cloth}_{action}.img',
                (action,16901),native,cels,check,drawer,True)
        maps = {str(mid):count for mid,entity,original,count,_ in fixed['placements'] if (entity,original)==(npc,donor)}
        record = {'npcId':npc,'sourceImageId':donor,'privateImageId':private,'privateCloth':cloth,'maps':maps}
        appearances.append({**record,'frames':banks})
        proof.append({**record,'art':evidence})
    manifest = HERE/'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':appearances},check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'render':proof},check)
    _,_,_,maps,frames = ADVENTURE['load'](manifest)
    print(f'{len(frames)} native banks, {sum(row["nonemptyPositions"] for row in frames)} verified frames, {len(maps)} battlefields')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true')
    build(p.parse_args().check)
