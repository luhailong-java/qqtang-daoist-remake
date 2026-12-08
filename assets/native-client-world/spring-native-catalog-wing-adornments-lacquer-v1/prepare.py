"""Register shop feather and lacquer wing art in the four native directions."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-panels-v1/prepare.py'))
ITEMS = (1203,2005,2006,2293,2530,2533,4086,4088,4241)
SINGLE_PANEL_ICONS = {2293,2530,2533}


if __name__ == '__main__':
    ENGINE['main'](HERE,ITEMS,SINGLE_PANEL_ICONS)
