"""Replay registered bubble escape poses for this hero."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / 'classics-sun-wukong-bubble-escape-v1' / 'prepare.py'
CUTS = (572, 650, 642)
STAGES = (
    ('01-crack', 325, (390, 512), 198, {'chest': (329, 403), 'bubbleCenter': (317, 341)}),
    ('02-open', 331, (265, 558), 211, {'chest': (309, 399), 'bubbleCenter': (325, 360)}),
    ('03-land', 336, (440, 526), 224, {'chest': (331, 376), 'bubbleCenter': (343, 476)}),
    ('04-ready', 281, (337, 537), 224, {'chest': (250, 368), 'weaponGrip': (138, 330)}),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export_escape = runpy.run_path(str(SHARED))['export_escape']
    export_escape(HERE, 'guan-yu', STAGES, .35, parser.parse_args().check, CUTS)


if __name__ == "__main__":
    main()
