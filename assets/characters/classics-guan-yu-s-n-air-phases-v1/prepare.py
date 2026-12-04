"""Replay this character’s authored running-air sprites."""
import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / 'classics-sun-wukong-s-n-air-phases-v1' / 'prepare.py'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    runpy.run_path(str(SHARED))['export'](HERE, parser.parse_args().check)


if __name__ == '__main__':
    main()
