"""Build the generated lantern pine poses of Pet25902."""

import argparse
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
STAGE=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ART=runpy.run_path(str(HERE/'repose.py'))
CELLS={
    (103,'south'):(111,48,465,435),
    (103,'east'):(599,50,929,441),
    (103,'north'):(1058,49,1416,438),
    (104,'south'):(16,491,503,967),
    (104,'east'):(515,492,977,966),
    (104,'north'):(989,494,1510,966),
}
REFERENCES={
    'jadeCanopy':'assets/maps/spring-native-exploration-jade-tree-16110-v1/native-contact.png',
    'projectSprout':'assets/native-client-ui/extra-icons-v1/painted-cells/class-015.png',
    'selectedGeneratedAngles':str((HERE/'master.png').relative_to(STAGE['ROOT'])).replace(chr(92),'/'),
}
PACE=(0,11,19,-3,-16,-9)
CROWN=(0,7,13,3,-8,-12)


def build(check):
    source=ART['atlas'](HERE/'master.png',CELLS)

    def draw(model,angle,phase,moving,size):
        grown=model==104
        positions=(.27,.42,.58,.73) if grown else (.37,.63)
        toes=PACE[phase]*(1.25 if grown else .83) if moving else PACE[phase]*.13
        vertical=PACE[phase]*(1.40 if grown else 1) if moving else 0
        return ART['apply'](source[model,angle],CROWN[phase]*(1.21 if grown else .7),toes,vertical,positions,'pine')

    STAGE['build'](HERE,'New pine lantern spirit stages for Pet25902',(25902,103,104),REFERENCES,draw,check)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    build(cli.parse_args().check)
