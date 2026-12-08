"""Register the original red-gold captain's ornament with its native directional mounts."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
ITEMS = (459,)


if __name__ == '__main__':
    PROPS['main'](HERE, ITEMS, __doc__)
