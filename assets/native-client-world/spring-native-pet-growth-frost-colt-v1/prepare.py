"""Create independently posed frost-jade horses for Pet25912."""

import argparse
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
STAGE=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ART=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-pine-lantern-v1/repose.py'))
CELLS={
    (123,'south'):(170,10,414,409),
    (123,'east'):(574,12,953,411),
    (123,'north'):(1103,9,1374,407),
    (124,'south'):(126,410,424,998),
    (124,'east'):(505,407,1069,997),
    (124,'north'):(1088,409,1432,999),
}
REFERENCES={
    'horseFrontAndRear':'assets/native-client-world/spring-native-fpack129-ivory-horse-v1/ivory-horse-front-and-back-source.png',
    'horseShapeAndSaddle':'assets/items/surroundings/icons/3825-cloud-wood-rocking-horse.png',
    'selectedGeneratedAngles':str((HERE/'master.png').relative_to(STAGE['ROOT'])).replace(chr(92),'/'),
}
PACE=(0,13,23,-4,-19,-10)
MANE=(0,3,8,-2,-6,-4)


def build(check):
    source=ART['atlas'](HERE/'master.png',CELLS)

    def draw(model,angle,phase,moving,size):
        grown=model==124
        if angle=='east':
            positions=(.31,.40,.66,.77) if grown else (.28,.41,.64,.76)
        else:
            positions=(.22,.34,.67,.79)
        toes=PACE[phase]*(1.18 if grown else .97) if moving else PACE[phase]*.18
        lift=PACE[phase]*(1.25 if grown else .88) if moving else 0
        return ART['apply'](source[model,angle],MANE[phase]*(1.2 if grown else .85),toes,lift,positions,'horse')

    STAGE['build'](HERE,'New frost-jade horse stages for Pet25912',(25912,123,124),REFERENCES,draw,check)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    build(cli.parse_args().check)
