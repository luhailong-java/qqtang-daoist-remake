"""Mount independently painted mascot heads on native stand and walk frames."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageOps


HERE=Path(__file__).resolve().parent
PORTRAITS=runpy.run_path(str(HERE.parent/'spring-native-festival-caps-skins-v1/prepare.py'))
PIPELINE,IO,CAP,FOLLOW,MOUNT=(PORTRAITS[key] for key in ('PIPELINE','IO','CAP','FOLLOW','MOUNT'))
LAYOUT=HERE.parent/'spring-native-festival-caps-hair-skins-v1/1140/master.png'
ITEMS=(2256,2336,2892,3038,3613,3986)
VISUAL_HOLDS={}


def isolate_wide_profile(master,item):
    if master.mode!='RGBA' or master.getchannel('A').getextrema()!=(0,255) or master.width%3:
        raise ValueError(f'{item}: transparent three-cell artwork required')
    alpha=master.getchannel('A')
    body=alpha.point(lambda v:255 if v>=112 else 0)
    occupied,_=body.getprojection()
    step=master.width//3
    splits=[0]
    for boundary in (step,2*step):
        corridor=range(boundary-step//10,boundary+step//10+1)
        blank=[x for x in corridor if not any(occupied[x-8:x+9])]
        if not blank:
            raise ValueError(f'{item}: a direction cell touches a neighbor')
        splits.append(min(blank,key=lambda x:abs(x-boundary)))
    splits.append(master.width)
    views=[]
    boxes=[]
    for left,right in zip(splits,splits[1:],strict=False):
        part=body.crop((left,0,right,master.height)).getbbox()
        if part is None:
            raise ValueError(f'{item}: an authored profile is empty')
        x0,y0,x1,y1=part
        if min(left+x0,y0,master.width-left-x1,master.height-y1)<3:
            raise ValueError(f'{item}: an authored direction crosses the exported canvas')
        box=(left+x0-3,y0-3,left+x1+3,y1+3)
        cel=master.crop(box)
        cel.putalpha(cel.getchannel('A').point(lambda value:0 if value<24 else value))
        views.append(cel)
        boxes.append(list(box))
    east,north,south=views
    return [east,north,ImageOps.mirror(east),south],boxes


def artwork(item,icon):
    source,provenance=FOLLOW['art_records'](icon)
    receipt_path=HERE/str(item)/'master.png.generation.json'
    receipt=IO['read'](receipt_path)
    references=[source,IO['record'](LAYOUT)]
    if (receipt['provider']!='built-in image_gen' or not receipt['transparentBackgroundRequested']
        or receipt['references']!=references or len(receipt['actualUploadedReferencePaths'])!=2):
        raise ValueError(f'{item}: generation needs the exact source identity and transparent layout reference')
    for tagged in (*references,receipt['inputs'],receipt['prompt']):
        CAP['checked_path'](tagged)
    mother=CAP['checked_path']({key:receipt[key] for key in ('file','sha256')})
    with Image.open(mother) as image:
        if item==3038:
            angles,boxes=isolate_wide_profile(image,item)
        else:
            angles,boxes=PORTRAITS['isolate_directions'](image,item)
    return angles,{'originalInventoryArt':source,'provenance':provenance,
        'actualGeneration':IO['record'](receipt_path),'newImageGeneration':True,
        'independentlyPaintedDirections':['east','north','south'],
        'westConstruction':'Horizontal reflection of the independently painted east cel',
        'masterWindowsLeftTopRightBottom':boxes}


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    flags=cli.parse_args()
    finished=PIPELINE['package'](HERE,ITEMS,VISUAL_HOLDS,artwork,MOUNT['register'],__doc__,flags.from_readback,flags.check)
    if flags.fixture and finished[3]:
        CAP['exercise'](*finished,flags.check)
