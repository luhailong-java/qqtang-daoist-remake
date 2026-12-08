"""Install independent ends of the festival headgear catalog in fixed animation windows."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
CRESTS = runpy.run_path(str(HERE.parent / 'spring-native-festival-caps-four-crests-v1/prepare.py'))
PIPELINE, IO, CAP, FOLLOW, MOUNT = (CRESTS[key] for key in ('PIPELINE', 'IO', 'CAP', 'FOLLOW', 'MOUNT'))
SPLIT = runpy.run_path(str(HERE.parent / 'spring-native-festival-caps-separated-poses-v1/prepare.py'))
ITEMS = (2479, 4490, 4632)
MASTER = '692d3e7a07e88a1ffb60ca49522558a544cbda8996f29280f782f92bd641e4cc'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    generated = HERE/'generation.json'
    receipt = IO['read'](generated)
    sources = {row['itemId']: {key: row[key] for key in ('file', 'sha256')} for row in receipt['actualInputs']}
    artwork = CRESTS['read_artwork'](args.check, HERE, ITEMS, MASTER, (1254, 1254), (0,418,836,1254))

    def same_item_art(item, icon):
        actual, refs = FOLLOW['art_records'](icon)
        if actual != sources[item] or not receipt['transparentBackgroundRequested']:
            raise ValueError(f'{item}: actual generation did not use its matching original inventory painting')
        CAP['checked_path'](actual)
        posed, views = artwork[item]
        return posed, {'originalInventoryArt': actual, 'provenance': refs, 'actualGeneration': IO['record'](generated),
                       'views': views, 'independentlyPaintedDirections': ['east', 'north', 'south'],
                       'newImageGeneration': True}

    same = PIPELINE['package'](HERE/'iron', (2479,), {}, same_item_art, MOUNT['register'],
                               __doc__, args.from_readback, args.check)
    epoch = SPLIT['build']
    epoch.__globals__.update(HERE=HERE/'split', ITEMS={4490: (596,4), 4632: (616,4)},
                             STYLES={'artwork': same_item_art}, __doc__=__doc__)
    split = epoch(args.from_readback, args.check)
    if args.fixture:
        for product in (same, split):
            if product[3]:
                CAP['exercise'](*product, args.check)
