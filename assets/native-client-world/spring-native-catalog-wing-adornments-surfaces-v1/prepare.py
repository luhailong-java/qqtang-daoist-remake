"""Register bat, leaf and paper wing surfaces for all native directions."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-panels-v1/prepare.py'))
ITEMS = (3985,4141,4397,4512,4595,4596,4597)
SINGLE_PANEL_ICONS = {3985,4397}


if __name__ == '__main__':
    ENGINE['main'](HERE,ITEMS,SINGLE_PANEL_ICONS)
