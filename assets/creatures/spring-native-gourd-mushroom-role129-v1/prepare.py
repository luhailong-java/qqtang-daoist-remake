"""Compile the original gourd and bell-cap mushroom adventure appearances."""

import argparse
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
LOTUS = HERE.parent / 'spring-native-lotus-lantern-role126-v1'
ADAPTER = runpy.run_path(str(LOTUS / 'prepare.py'))
ADVENTURE,FIT,IO,READER,STOCK,TOOLS,SHARED = (ADAPTER[key] for key in ('ADVENTURE','FIT','IO','READER','STOCK','TOOLS','SHARED'))
DESIGNS = ((30084,129,159,18704,35901),(30085,129,160,18704,36001),(30085,134,161,18709,36101))


def choose_idle(cels, _direction, phase, _tilt):
    index = phase % 3
    drawing,bounds = cels['idle'][index]
    return drawing,{'atlas':'idle','cell':index,'cropLTRB':bounds}


def choose_motion(cels, direction, phase, _tilt):
    index = (phase % 3)*4+direction
    drawing,bounds = cels['motion'][index]
    return drawing,{'atlas':'motion','cell':index,'cropLTRB':bounds}


def style_refs(npc):
    ref = 30079 if npc == 30084 else 30078
    return {'motion':LOTUS/f'{ref}-half1.png','idle':LOTUS/f'{ref}-idle.png'}


def build(check, *, folder=HERE, designs=DESIGNS, references=style_refs, repairs=None, motion_picker=choose_motion):
    source = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    plans, witnesses, masters = [], [], {}
    for npc, donor, private, cloth, private_cloth in designs:
        if npc not in masters:
            refs = references(npc)
            masters[npc] = {
                'motion':ADAPTER['sheet'](npc,'motion',check,folder=folder,grid=(4,3),reference=refs['motion']),
                'idle':ADAPTER['sheet'](npc,'idle',check,folder=folder,grid=(3,1),reference=refs['idle']),
            }
            if repairs is not None:
                masters[npc].update(repairs(npc,check))
        banks, evidence = {}, {}
        for action in ('stand','walk'):
            donor_name = f'object/cloth/cloth{cloth}_{action}.img'
            old,_ = READER.unpack_resource(package,stock[donor_name])
            shape, _ = SHARED['NATIVE']['inspect_native'](old,metadata_only=True)
            drawing = choose_idle if action=='stand' and shape['directions']==1 else motion_picker
            banks[action],evidence[action] = SHARED['make_bank'](folder/str(private),f'cloth{private_cloth}_{action}.img',
                                                                (action,cloth),old,masters[npc],check,drawing,True)
        maps = {str(mid):count for mid,entity,role,count,_ in source['placements'] if (entity,role)==(npc,donor)}
        plans.append({'npcId':npc,'sourceImageId':donor,'privateImageId':private,'privateCloth':private_cloth,'maps':maps,'frames':banks})
        witnesses.append({'npcId':npc,'sourceImageId':donor,'privateImageId':private,'maps':maps,'frames':evidence})
    manifest = folder/'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':plans},check)
    IO['json_write'](folder/'render-evidence.json',{'schemaVersion':1,'render':witnesses},check)
    _,_,_,maps,rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} banks, {sum(row["nonemptyPositions"] for row in rows)} native drawing positions, {len(maps)} battlefields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
