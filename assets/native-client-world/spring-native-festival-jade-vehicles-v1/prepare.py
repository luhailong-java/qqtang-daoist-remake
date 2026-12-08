"""Fit three independently painted jade vehicles to the original rider windows."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
RIDES = runpy.run_path(str(HERE.parent / 'spring-native-festival-rider-turns-v1/prepare.py'))
BASE = RIDES['BASE']
ITEMS = {3988: 48, 4187: 49, 4288: 52}
MASTER = 'dc67ac9ccd67587dd218717714710d4cde3fe0d55b6bf10180d8dd858b9b9ba4'
COLUMNS = ((0,397,730,1086), (0,362,724,1086), (0,362,724,1086), (0,400,724,1086))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    artwork = RIDES['original_views'](args.check, HERE, (3754, *ITEMS), MASTER, COLUMNS)
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, distinct_views=lambda item, _icon: tuple(enumerate(artwork[item])),
                             local_fit=RIDES['place_vehicle'], __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No new jade vehicle passed the registered rider requirements.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)
