"""Register shop vein, filigree and metal wing art in the four native directions."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-panels-v1/prepare.py'))
ITEMS = (1557,2078,4140,4294,4396,4437,4438,4469,4514)
SINGLE_PANEL_ICONS = {1557,2078,4140,4396,4469}


if __name__ == '__main__':
    ENGINE['main'](HERE,ITEMS,SINGLE_PANEL_ICONS)
