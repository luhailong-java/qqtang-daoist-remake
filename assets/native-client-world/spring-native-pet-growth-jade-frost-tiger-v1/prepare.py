"""Paint and validate the Jade Frost Tiger pair, including the rebuilt pet67 tails."""

import argparse
from functools import partial
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PAINT = runpy.run_path(str(HERE/'paint.py'))
REFERENCES = {
    'frostFurAndIndependentQuadrupedStride': 'assets/native-client-world/spring-native-pet-growth-frost-civet-v1/84/walk/contact.png',
    'jadeArmourFastenings': 'assets/native-client-world/spring-native-pet-growth-mortise-scorpion-v1/40/walk/contact.png',
}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    PAINT['ASSEMBLY']['build'](HERE, 25043, 67, 'Jade Frost Tiger', (236696, 238396),
                             partial(PAINT['tiger'], white=True), REFERENCES, parser.parse_args().check)
