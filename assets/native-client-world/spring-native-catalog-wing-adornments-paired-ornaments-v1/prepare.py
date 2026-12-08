"""Register ribbon, articulated ornament and crystal wing banks without shared stand/walk assumptions."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-panels-v1/prepare.py'))
ITEMS = (1326,1974,4570,4651,4704)


if __name__ == '__main__':
    ENGINE['main'](HERE,ITEMS,())
