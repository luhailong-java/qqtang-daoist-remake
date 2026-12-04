"""Replay registered bubble escape poses for this hero."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / 'classics-sun-wukong-bubble-escape-v1' / 'prepare.py'
CUTS = (589, 655, 604)
STAGES = (
    ('01-crack', 333, (311, 476), 198, {'chest': (352, 348), 'bubbleCenter': (320, 299)}),
    ('02-open', 334, (349, 546), 211, {'chest': (352, 335), 'bubbleCenter': (333, 329)}),
    ('03-land', 336, (418, 544), 224, {'chest': (343, 381), 'bubbleCenter': (333, 500)}),
    ('04-ready', 294, (352, 553), 224, {'chest': (301, 318), 'weaponGrip': (163, 334)}),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export_escape = runpy.run_path(str(SHARED))['export_escape']
    export_escape(HERE, 'zhao-yun', STAGES, .35, parser.parse_args().check, CUTS)


if __name__ == "__main__":
    main()
