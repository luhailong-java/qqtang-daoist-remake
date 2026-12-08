"""Put independent festival beast rides and a cloudship into the native vehicle banks."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
RIDES = runpy.run_path(str(HERE.parent / 'spring-native-festival-rider-turns-v1/prepare.py'))
BASE = RIDES['BASE']
ITEMS = {2065: 21, 2361: 25, 3825: 45, 4321: 55}
MASTER = '669e95751aada6178f69c16ea16f66adf38cb510f090596fb0d51c6d45eb1080'
COLUMNS = ((0, 397, 724, 1086), (0, 397, 724, 1086),
           (0, 411, 724, 1086), (0, 402, 723, 1086))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    artwork = RIDES['original_views'](args.check, HERE, ITEMS, MASTER, COLUMNS)
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, distinct_views=lambda item, _icon: tuple(enumerate(artwork[item])),
                             local_fit=RIDES['place_vehicle'], __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No painted spirit ride passed the native view requirements.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)
