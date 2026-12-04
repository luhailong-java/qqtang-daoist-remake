"""Replay this character's original bubble capture artwork."""
import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / 'classics-sun-wukong-bubble-capture-v1' / 'prepare.py'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    runpy.run_path(str(SHARED))['export_capture'](HERE, parser.parse_args().check)


if __name__ == '__main__':
    main()
