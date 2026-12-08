"""Register the original jade, bronze, and crystal relics as directional back ornaments."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
ITEMS = (134, 135, 194, 198, 203, 1102, 2106, 2289, 2383, 4355, 4702)


if __name__ == '__main__':
    PROPS['main'](HERE, ITEMS, __doc__)
