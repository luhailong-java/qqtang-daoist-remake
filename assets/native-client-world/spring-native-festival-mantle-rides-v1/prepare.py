"""Fit the final jade vehicle and mantle directions to the registered rider slots."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
RIDES = runpy.run_path(str(HERE.parent / 'spring-native-festival-rider-turns-v1/prepare.py'))
AURAS = runpy.run_path(str(HERE.parent / 'spring-native-festival-aura-turns-v1/prepare.py'))
BASE = RIDES['BASE']
ITEMS = {4289: 53, 4564: 62}
MASTER = 'fea44bbda301f90399239799df790fccb95e7219f4a64905d1ae95d4fe868c3e'
COLUMNS = ((0,362,724,1086), (0,374,724,1086), (0,385,721,1086), (0,362,724,1086))
ROWS = (0, 362, 701, 1040, 1448)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    artwork = RIDES['original_views'](args.check, HERE, (4289,4290,4564,4565), MASTER, COLUMNS, ROWS)
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, distinct_views=lambda item, _icon: tuple(enumerate(artwork[item])),
                             local_fit=AURAS['fit_aura'], __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No directional mount passed native rider verification.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)
