"""Paint and validate the Amber Ribbon Tiger pair, including the rebuilt pet69 tails."""

import argparse
from functools import partial
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PAINT = runpy.run_path(str(HERE.parent/'spring-native-pet-growth-jade-frost-tiger-v1/paint.py'))
REFERENCES = {
    'russetFurAndWarmBeigeMarkings': 'assets/native-client-world/spring-native-pet-growth-hazel-squirrel-v1/75/walk/contact.png',
    'goldThreadDeepRedFestivalSash': 'assets/native-client-world/spring-native-pet-growth-plum-sash-child-v1/82/stand/contact.png',
}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    PAINT['ASSEMBLY']['build'](HERE, 25044, 69, 'Amber Ribbon Tiger', (177088, 176896),
                             partial(PAINT['tiger'], white=False), REFERENCES, parser.parse_args().check)
