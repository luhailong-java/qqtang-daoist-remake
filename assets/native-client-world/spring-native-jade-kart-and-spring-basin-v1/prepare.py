"""Paint a jade animal kart and an animated spring basin for native rider mounts."""

import argparse
from functools import partial
from math import sin, tau
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
RACE = runpy.run_path(str(HERE.parent / 'spring-native-open-wheel-cars-v1/prepare.py'))
BASE = RACE['BASE']
ITEMS = {2361: 25, 2621: 29}


def paint(item, heading, beat):
    side = heading % 2 == 0
    rear = heading == 1
    canvas = Image.new('RGBA',(400,260))
    pen = ImageDraw.Draw(canvas)
    turn = sin(beat * tau / 6)

    def path(points):
        return [(round(x*4),round(y*4)) for x,y in points]

    def oval(box, fill, outline=None, rim=1):
        pen.ellipse(tuple(round(n*4) for n in box),fill,outline,width=round(rim*4))

    def line(points, fill, width=1):
        pen.line(path(points),fill=fill,width=round(width*4),joint='curve')

    def poly(points, fill, border):
        pen.polygon(path(points),fill=fill)
        line((*points,points[0]),border,1.3)

    if item == 2361:
        wheels = (16,81) if side else (14,86)
        oval((1,49,99,64),(28,37,46,93))
        for x in wheels:
            oval((x-11,40,x+11,62),'#293a45','#374345',1.2)
        poly(((4,41),(13,31),(26,26),(38,18),(56,20),(69,26),(81,27),(96,39),(95,49),(79,56),
              (20,57),(4,51)), '#29695f','#263c3f')
        oval((6,31,94,54),'#70b1a0','#305a55',1.2)
        oval((17,31,88,46),'#b8d9be')
        oval((30,23,70,38),'#355a62','#99a76c',1.1)
        line(((14,42),(32,38),(52,41),(74,38),(93,43)),'#e8c27c',1.4)
        if side:
            oval((31,14,54,31),'#d6e2c1','#587f76',1.2)
            oval((56,22,81,37),'#92bda5','#517868',1.1)
            line(((11,38),(10,26),(4,23),(7,18),(13,22)),'#a8d0b2',2.1)
            oval((87,34,97,46),'#fff6c4','#93754e')
            oval((62,28,67,32),'#34474a')
        else:
            center = 40 if rear else 35
            oval((18,18,center,36),'#d5e8bd','#507d6e',1)
            oval((100-center,18,82,36),'#d5e8bd','#507d6e',1)
            oval((33,26,67,43),'#94c1a0','#496b66',1.2)
            if rear:
                oval((45,30,55,39),'#477070','#e5c990',1.2)
            else:
                oval((44,33,56,41),'#ede0b0','#4e7363',.75)
                oval((48,33,52,38),'#33474c')
        for x in wheels:
            oval((x-7,44,x+7,57),'#375b65','#e3be78',1.15)
            line(((x-3,51+turn),(x+3,51-turn)),'#e8ce96',.8)
    else:
        rim = 42
        oval((5,49,96,64),(45,65,57,112))
        for x in (23,77):
            oval((x-6,53,x+5,64),'#d59755','#785b43',1.2)
            oval((x-5,56,x+2,61),'#fde3a8')
        poly(((4,37),(16,34),(84,34),(96,37),(92,49),(83,57),(66,61),(35,61),(18,57),(9,49)),
             '#dddec6','#618a85')
        oval((5,31,95,51),'#f2e8c6','#648d84',1.2)
        oval((10,34,90,rim+4),'#529b98','#80b9ae',1)
        oval((16,36,84,rim+1),'#73c3ac')
        line(((14,41),(31,43),(51,42),(68,44),(84,40)),'#d8f5d0',1.2)
        line(((14,53),(35,58),(67,58),(86,52)),'#bda66d',1.25)
        spout = 15 if heading in (0,1) else 86
        if not rear:
            line(((spout,37),(spout,27),(spout+4,23),(spout+10,24),(spout+10,29)),'#b3864d',2.8)
            line(((spout,30),(spout+5,23),(spout+10,24)),'#ffe2a3',.9)
        else:
            oval((35,42,65,56),'#efdeb2','#a28655',.85)
            line(((47,49),(51,46),(55,49)),'#6d9990',1.3)
        for i in range(8):
            x = 21 + 8*i + 3*turn*sin(i)
            y = 33 - (i*11+beat*6)%12
            if side and beat in (3,4,5) and i%3==0:
                y -= 13 + (i+beat)%8
            r = 1.65 + (i+beat)%3
            oval((x-r,y-r,x+r,y+r),(194,249,219,142),'#a0e8db',.65)
            oval((x-r*.55,y-r*.55,x-r*.1,y-r*.08),'#fff7dd')
    return canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if heading==2 else canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(HERE=HERE,ITEMS=ITEMS,distinct_views=lambda _item,_icon:tuple(range(4)),
                             local_fit=partial(RACE['register'],painter=paint),__doc__=__doc__)
    result = build(args.from_readback,args.check)
    if not result[3]:
        parser.exit(1,'No native rider windows passed.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result,args.check)


if __name__ == '__main__':
    main()
