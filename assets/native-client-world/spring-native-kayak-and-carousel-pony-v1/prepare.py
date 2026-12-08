"""Paint the spring kayak and carousel pony in the original rider frame windows."""

import argparse
from functools import partial
from math import sin, tau
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
RACE = runpy.run_path(str(HERE.parent / 'spring-native-open-wheel-cars-v1/prepare.py'))
BASE = RACE['BASE']
ITEMS = {3754: 43, 3825: 45}


def mount(item, direction, beat):
    side = direction % 2 == 0
    rear = direction == 1
    output = Image.new('RGBA',(400,260))
    draw = ImageDraw.Draw(output)
    phase = (0, .53, .98, .16, -.54, -.96)[beat] if item == 3754 else sin(beat*tau/6)

    def pts(shape):
        return [(round(x*4),round(y*4)) for x,y in shape]

    def line(shape,color,width):
        draw.line(pts(shape),fill=color,width=round(width*4),joint='curve')

    def poly(shape,fill,outline):
        draw.polygon(pts(shape),fill=fill)
        line((*shape,shape[0]),outline,1.25)

    def oval(bounds,fill,stroke=None,width=1):
        draw.ellipse(tuple(round(v*4) for v in bounds),fill,stroke,width=round(width*4))

    if item==3754:
        if side:
            poly(((3,26),(15,30),(34,29),(61,26),(80,25),(97,20),(95,37),(78,44),(23,45),(8,38)),
                 '#297b8b','#2d5263')
            poly(((4,27),(26,29),(42,26),(65,24),(85,24),(97,21),(90,32),(76,37),(24,37),(9,34)),
                 '#68b6a6','#edbe77')
            oval((35,27,68,34),'#2d626a','#e4cd95',.9)
            line(((11,35),(27,39),(83,38),(92,31)),'#e7d7ab',1.35)
            tip = 53 + 9*phase
            line(((69,15-6*phase),(tip,50+6*phase)),'#9d744f',2.2)
            poly(((tip-5,46+6*phase),(tip+2,49+6*phase),(tip+1,59+5*phase),
                  (tip-5,63+phase),(tip-8,58+2*phase)),'#f8d598','#e3b575')
            oval((tip-4,52+beat*.8,tip-1,54+beat*.8),'#ffecba')
        else:
            poly(((21,23),(34,11),(66,11),(79,23),(66 if rear else 69,48),(50,63),(34,48)),
                 '#347f8c','#2b5065')
            poly(((23,24),(38,14),(63,14),(76,24),(64,43),(50,52),(36,43)),
                 '#76baaa','#edc082')
            oval((37,17,63,35),'#3b6370','#b0d2a4')
            line(((27,31),(38,44),(50,54),(63,44),(73,31)),'#ebd2a3',1.6)
            for sign in (-1,1):
                x=50+sign*(32+phase*2)
                y=45+sign*5*phase
                line(((50+sign*18,13),(x,y)),'#a97a54',2.0)
                poly(((x-3,y-3),(x+3,y-3),(x+4,y+7),(x,y+11),(x-4,y+7)),'#f6d49b','#deb074')
                line(((x-2,y-1+beat*.9),(x+2,y+beat*.9)),'#fff0c3',1.1)
    else:
        if side:
            poly(((17,37),(7,26),(7,18),(12,15),(20,19),(21,29),(27,36)),'#c98961','#593e3e')
            poly(((18,42),(24,32),(52,32),(63,22),(69,13),(68,4),(74,2),(79,10),(87,12),
                  (91,21),(85,31),(75,27),(68,36),(74,47),(69,55),(60,52),(56,47),(39,47),
                  (37,56),(28,55),(26,47)),'#d5986b','#684a43')
            poly(((61,23),(65,11),(72,7),(77,10),(72,14),(71,21),(65,30)),
                 '#ae724f','#684a43')
            oval((75,14,78,17),'#413a45')
            oval((79,21,89,27),'#eec59c','#966c57',.85)
            poly(((26,31),(49,30),(59,34),(54,45),(33,45)),'#82b3a0','#537e73')
            line(((29,34),(48,33),(54,36),(50,42)),'#efe0b1',1.3)
        else:
            poly(((31,39),(27,29),(30,21),(34,15),(35,3),(42,4),(46,12),(54,12),(59,3),
                  (67,5),(66,15),(72,21),(74,29),(69,40),(66,53),(58,57),(43,57),(35,52)),
                 '#d6986c','#684a43')
            if rear:
                poly(((36,28),(49,24),(65,28),(67,41),(57,47),(43,47),(35,41)),
                     '#6c9f91','#618675')
                line(((50,36),(47,46),(52,54)),'#c17d56',3)
            else:
                oval((40,16,60,37),'#ecc99d','#a36f51',1)
                oval((45,25,55,32),'#eccca7')
                for x in (40,60):
                    oval((x-1,18,x+2,21),'#514144')
        for x in ((27,75) if side else (25,75)):
            oval((x-10,50,x+10,63),'#425257','#925f4c',1.15)
            oval((x-5,53,x+5,60),'#e0b77c','#a16d55',.82)
            line(((x-3,56+phase),(x+3,56-phase)),'#ffdf9f',.86)
    return output.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if direction==2 else output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    build=BASE['build']
    build.__globals__.update(HERE=HERE,ITEMS=ITEMS,distinct_views=lambda _item,_icon:tuple(range(4)),
                             local_fit=partial(RACE['register'],painter=mount),__doc__=__doc__)
    result=build(args.from_readback,args.check)
    if not result[3]:
        parser.exit(1,'No mounted designs fit the native rider visibility.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result,args.check)


if __name__=='__main__':
    main()
