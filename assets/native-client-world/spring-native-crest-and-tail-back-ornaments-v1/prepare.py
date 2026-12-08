"""Register directional crests, tails and long ornaments drawn for the festival."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent / 'spring-native-procession-props-v1/prepare.py'))
ITEMS = (
    434, 458, 1670, 1674, 2107, 2285, 2286, 2381, 2382, 2386, 2527, 2644,
    2932, 3774, 3829, 3832, 3964, 3998, 4112, 4163, 4164, 4511, 4648, 4649, 4699,
)


if __name__ == '__main__':
    PROPS['main'](HERE, ITEMS, __doc__)
