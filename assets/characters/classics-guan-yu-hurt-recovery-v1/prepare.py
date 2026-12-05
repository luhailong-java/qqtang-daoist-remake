"""Replay the authored recovery phase for this hero."""
import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / 'classics-sun-wukong-hurt-recovery-v1' / 'prepare.py'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    runpy.run_path(str(SHARED))['export'](HERE, cli.parse_args().check)


if __name__ == '__main__':
    main()
