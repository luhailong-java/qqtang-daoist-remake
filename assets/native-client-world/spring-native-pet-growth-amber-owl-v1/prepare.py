"""Build the original amber owl flight poses for the Pet25901 growth route."""

import argparse
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
AIR=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-ink-lantern-moth-v1/air.py'))
ATLAS=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WINGS=runpy.run_path(str(HERE/'warp_pose.py'))
CELLS={
    (101,'south'):(39,88,498,421),
    (101,'east'):(590,86,948,420),
    (101,'north'):(1034,81,1503,417),
    (102,'south'):(0,527,544,973),
    (102,'east'):(547,532,990,973),
    (102,'north'):(999,528,1536,976),
}
REFERENCES={
    'owlAnatomyAndLayeredFeathers':'assets/creatures/spring-native-adventure-late-roles81-136-v1/208/walk-contact.png',
    'originalRaisedAndLoweredWingRhythm':'assets/native-client-world/spring-native-pet-growth-woven-sunbird-v1/64/walk/contact.png',
    'generatedAngles':str((HERE/'master.png').relative_to(AIR['ROOT'])).replace(chr(92),'/'),
}
FLAP=(5,-10,-23,0,15,24)
TAIL=(0,5,10,-4,-9,-7)


def build(check):
    source=WINGS['painted_cells'](lambda boxes:ATLAS['atlas'](HERE/'master.png',boxes),CELLS,True)
    ease=WINGS['ease']

    def draw(model,angle,phase,moving):
        side=angle=='east'
        old=model==102
        maximum=1.18 if old else .91

        def wing_motion(x,y):
            if side:
                reach=ease((.66-x)/.57)
            else:
                reach=ease((abs(x-.50)-.12)/.36)
            wing=reach*ease((y-.19)/.28)*ease((.96-y)/.19)
            shadowed=x>=.5 and not side
            primary=FLAP[(phase+1)%6] if shadowed and moving else FLAP[phase]
            blend=primary*maximum*wing
            side_sign=1 if x<.5 else -1
            turn=side_sign*(abs(primary)*wing*.47)
            tail=ease((y-.79)/.16)*(1-min(1,abs(x-.52)*1.75))
            fringe=TAIL[phase]*tail
            return turn+fringe*.62,blend+fringe*.38

        return WINGS['remap'](source[model,angle],wing_motion)

    AIR['build'](HERE,'New amber-feather owl stages for Pet25901',(25901,101,102),draw,REFERENCES,check)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
