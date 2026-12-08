"""Mount independently painted original character heads on native stand and walk frames."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageOps


HERE=Path(__file__).resolve().parent
PIPELINE=runpy.run_path(str(HERE.parent/'spring-native-festival-caps-attachment-v1/pipeline.py'))
PROFILE=PIPELINE['PROFILE']
IO,CAP,FOLLOW=(PIPELINE[key] for key in ('IO','CAP','FOLLOW'))
MOUNT=PROFILE['MOUNT']
ITEMS=(2490,2974,3036,3037)
VISUAL_HOLDS={}


def isolate_directions(master,item):
    if master.mode!='RGBA' or master.getchannel('A').getextrema()!=(0,255) or master.width%3:
        raise ValueError(f'{item}: master needs three equally spaced transparent direction cells')
    step=master.width//3
    views=[]
    positions=[]
    for cell in range(3):
        tile=master.crop((step*cell,0,step*(cell+1),master.height))
        alpha=tile.getchannel('A')
        solid=alpha.point(lambda value:255 if value>=112 else 0)
        bounds=solid.getbbox()
        if bounds is None:
            raise ValueError(f'{item}/{cell}: master direction is empty')
        left,upper,right,lower=bounds
        if min(left,upper,step-right,master.height-lower)<8:
            raise ValueError(f'{item}/{cell}: painted head crosses the protected cell gutter')
        tile.putalpha(alpha.point(lambda value:0 if value<24 else value))
        crop=(left-3,upper-3,right+3,lower+3)
        views.append(tile.crop(crop))
        positions.append([crop[0]+step*cell,crop[1],crop[2]+step*cell,crop[3]])
    east,north,south=views
    return [east,north,ImageOps.mirror(east),south],positions


def artwork(item,icon):
    source,origins=FOLLOW['art_records'](icon)
    receipt_path=HERE/str(item)/'master.png.generation.json'
    receipt=IO['read'](receipt_path)
    if (receipt['provider']!='built-in image_gen' or not receipt['transparentBackgroundRequested']
        or receipt['references']!=[source]):
        raise ValueError(f'{item}: generated direction cells lack the exact uploaded original art')
    for reference in (source,receipt['prompt'],receipt['inputs']):
        CAP['checked_path'](reference)
    file=CAP['checked_path']({key:receipt[key] for key in ('file','sha256')})
    with Image.open(file) as master:
        directions,windows=isolate_directions(master,item)
    return directions,{'originalInventoryArt':source,'provenance':origins,
        'actualGeneration':IO['record'](receipt_path),'independentlyPaintedDirections':['east','north','south'],
        'westConstruction':'Horizontal reflection of the separately painted east cell',
        'masterWindowsLeftTopRightBottom':windows,'newImageGeneration':True}


if __name__=='__main__':
    command=argparse.ArgumentParser(description=__doc__)
    command.add_argument('--from-readback',type=Path)
    command.add_argument('--check',action='store_true')
    command.add_argument('--fixture',action='store_true')
    options=command.parse_args()
    result=PIPELINE['package'](HERE,ITEMS,VISUAL_HOLDS,artwork,MOUNT['register'],__doc__,options.from_readback,options.check)
    if options.fixture and result[3]:
        CAP['exercise'](*result,options.check)
