"""Register original parade banners and long back ornaments in their native action windows."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
ITEMS = (259, 1094, 1095, 1104, 1262, 1549, 1999, 3030, 3828, 4293, 4436, 4703)


if __name__ == '__main__':
    PROPS['main'](HERE, ITEMS, __doc__)
