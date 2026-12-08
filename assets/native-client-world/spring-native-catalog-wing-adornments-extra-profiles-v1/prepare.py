"""Register additional paired silhouettes for the native four-direction wing mounts."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-panels-v1/prepare.py'))
ITEMS = (2387,2531,2922,3006,3942,3993,4139,4142,4189,4244,4295)


if __name__ == '__main__':
    ENGINE['main'](HERE,ITEMS,())
