"""Export four individually redrawn apparel profiles and fit their native frames."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-drawn-garment-views-v1/prepare.py'))
MASTER_SHA256 = 'e63ee65c4f0469e3a71bd399cc6d79200cfcdf326f6340cd7c3e2b387cd048a8'


if __name__ == '__main__':
    ATLAS['main'](HERE, (1256, 2240, 2988, 4319), MASTER_SHA256,
                  alpha_floor=64, crop_alpha=80, normalize=True)
