"""Build the new vermilion-ribbon fox for the Pet25906 growth line."""

import argparse
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
STAGE=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-bronze-crab-v1/stage.py'))
MOTION=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-pine-lantern-v1/repose.py'))
SILK=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
BOXES={
    (111,'south'):(60,22,493,454),
    (111,'east'):(525,21,995,457),
    (111,'north'):(1112,21,1487,457),
    (112,'south'):(57,465,500,981),
    (112,'east'):(507,464,1048,981),
    (112,'north'):(1113,461,1467,980),
}
REFERENCES={
    'inkFoxFurAndCheekCurves':'assets/characters/motion-generated/transformations/avatar-42-ink-horn-fox/master.png',
    'quadrupedDirections':'assets/native-client-world/spring-native-pet-growth-peach-deer-v1/32/walk/contact.png',
    'generatedAngles':str((HERE/'master.png').relative_to(STAGE['ROOT'])).replace(chr(92),'/'),
}
PACE=(0,12,21,-5,-18,-8)
RIBBON=(-5,5,12,2,-10,-16)


def build(check=False):
    atlas=SILK['painted_cells'](lambda boxes:MOTION['atlas'](HERE/'master.png',boxes),BOXES,True)
    ease=SILK['ease']

    def pose(model,angle,phase,moving,size):
        grown=model==112
        sprite=atlas[model,angle]
        sway=RIBBON[phase]
        motion=PACE[phase] if moving else PACE[phase]*.19
        if angle=='east':
            centers=(.36,.43,.69,.79) if grown else (.31,.45,.68,.76)
        else:
            centers=(.21,.35,.64,.79)

        def tail_field(x,y):
            if angle=='east':
                region=ease((.57-x)/.41)*ease((y-.15)/.19)*ease((.65-y)/.18)
            elif angle=='north':
                region=ease((.83-y)/.48)*ease((y-.40)/.18)*(1-min(1,abs(x-.51)*2))
            else:
                region=ease((x-.57)/.31)*ease((y-.15)/.16)*ease((.68-y)/.21)
            return sway*region*.53,sway*region*(1.1 if grown else .50)

        cloth=SILK['remap'](sprite,tail_field)
        cloth=cloth.crop(cloth.getchannel('A').getbbox())
        return MOTION['apply'](cloth,sway*.20,motion*(1.14 if grown else .89),motion*1.06 if moving else 0,
                               centers,'horse')

    STAGE['build'](HERE,'New vermilion-ribbon fox stages for Pet25906',(25906,111,112),REFERENCES,pose,check)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    build(cli.parse_args().check)
