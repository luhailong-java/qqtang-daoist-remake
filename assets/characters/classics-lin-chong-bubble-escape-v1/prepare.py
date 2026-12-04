"""Replay registered bubble escape poses for this hero."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / 'classics-sun-wukong-bubble-escape-v1' / 'prepare.py'
CUTS = (588, 642, 610)
STAGES = (
    ('01-crack', 331, (310, 492), 198, {'chest': (331, 371), 'bubbleCenter': (319, 306)}),
    ('02-open', 315, (290, 544), 211, {'chest': (314, 364), 'bubbleCenter': (313, 329)}),
    ('03-land', 344, (438, 540), 224, {'chest': (328, 395), 'bubbleCenter': (337, 503)}),
    ('04-ready', 291, (333, 541), 224, {'chest': (292, 341), 'weaponGrip': (158, 333)}),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export_escape = runpy.run_path(str(SHARED))['export_escape']
    export_escape(HERE, 'lin-chong', STAGES, .35, parser.parse_args().check, CUTS)


if __name__ == "__main__":
    main()
