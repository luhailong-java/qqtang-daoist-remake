"""Compile the original Crab Scout and Paddlefin Spirit Role144 variants."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIPELINE = runpy.run_path(str(HERE.parent/'spring-native-gourd-mushroom-role129-v1/prepare.py'))
DESIGNS = ((30097,144,162,18810,36201),(30098,144,163,18810,36301))


def style_refs(entity):
    if entity == 30097:
        reference = ROOT/'assets/native-client-characters/player-pilot-v1/native-transformation-crab-walk-v1/crab-walk-tripods-v2-master.png'
        return {'motion':reference,'idle':reference}
    lantern = HERE.parent/'spring-native-lotus-lantern-role126-v1'
    return {'motion':lantern/'30079-half1.png','idle':lantern/'30079-idle.png'}


def repairs(entity, check):
    if entity != 30097:
        return {}
    cells = PIPELINE['ADAPTER']['sheet'](entity,'rear-repair',check,folder=HERE,grid=(1,1),reference=HERE/'30097-motion.png')
    return {'rear-repair':cells}


def motion(cels, direction, phase, tilt):
    if direction == 1 and phase % 3 == 2 and 'rear-repair' in cels:
        image, bounds = cels['rear-repair'][0]
        return image,{'atlas':'rear-repair','cell':0,'cropLTRB':bounds}
    return PIPELINE['choose_motion'](cels,direction,phase,tilt)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    PIPELINE['build'](parser.parse_args().check,folder=HERE,designs=DESIGNS,references=style_refs,
                      repairs=repairs,motion_picker=motion)
