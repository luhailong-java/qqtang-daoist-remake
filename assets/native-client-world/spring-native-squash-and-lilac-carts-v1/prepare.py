"""Paint two original festival carts in the native rider pose."""

import argparse
from functools import partial
from math import sin, tau
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
RACE = runpy.run_path(str(HERE.parent / 'spring-native-open-wheel-cars-v1/prepare.py'))
BASE = RACE['BASE']
CARTS = {
    2149: (23, '#5b3b70', '#b472a5', '#eec6da', '#77c8bc', '#fff2cf'),
    2163: (24, '#86432e', '#e38a48', '#ffc66b', '#72b4a0', '#ffefc1'),
}


def carriage(item, direction, beat):
    _, shadow, body, shine, glass, gold = CARTS[item]
    squash = item == 2163
    side = direction in (0,2)
    back = direction == 1
    canvas = Image.new('RGBA',(400,240))
    pen = ImageDraw.Draw(canvas)
    outline = '#3a343b'

    def points(shape):
        return [(round(x*4),round(y*4)) for x,y in shape]

    def ellipse(bounds, fill, edge=None, rim=1):
        pen.ellipse(tuple(round(x*4) for x in bounds),fill,edge,width=round(rim*4))

    def line(shape, shade, width=1):
        pen.line(points(shape),fill=shade,width=round(width*4),joint='curve')

    def polygon(shape, fill, edge=None):
        pen.polygon(points(shape),fill)
        if edge:
            line((*shape,shape[0]),edge,1.3)

    def arc(bounds, start, stop, shade, width=1):
        pen.arc(tuple(round(x*4) for x in bounds),start,stop,fill=shade,width=round(width*4))

    tire_y = 45 + .5*sin(tau*beat/6)
    ellipse((1,44,99,59),(31,40,46,82))
    if side:
        polygon(((9,30),(15,19),(28,17),(35,18),(42,11),(56,13),(66,19),(73,22),(86,29),(95,40),
                 (94,48),(79,51),(22,52),(5,46)),shadow,outline)
        ellipse((8,25,95,49),body,shadow,1.4)
        ellipse((19,26,88,40),shine)
        polygon(((33,20),(44,13),(55,14),(63,20),(65,25),(56,26),(35,24)),glass,shadow)
        line(((40,19),(45,15),(54,16),(59,19)),gold,1.4)
        polygon(((15,32),(32,28),(51,32),(67,26),(82,29),(91,35),(89,39),(71,36),(56,40),(26,37)),body)
        line(((13,35),(35,32),(56,36),(78,31),(89,34)),gold,1.25)
        for center in (21,76):
            ellipse((center-12,tire_y-11,center+12,tire_y+11),'#344047',outline,1.2)
            ellipse((center-7,tire_y-6,center+7,tire_y+6),shadow,gold,1.5)
            ellipse((center-2,tire_y-2,center+2,tire_y+2),glass,gold,.75)
            arc((center-6,tire_y-5,center+6,tire_y+5),beat*43,beat*43+56,shine,1.2)
        ellipse((84,33,96,43),gold,shadow,1.4)
        ellipse((88,33,93,38),'#ffffdf')
        if squash:
            line(((19,22),(16,17),(12,16),(11,19),(15,20)),glass,2.5)
            for rib in (36,47,58):
                arc((rib-5,27,rib+11,45),267,88,shadow,1)
        else:
            ellipse((18,14,26,22),shine,shadow,1.2)
            ellipse((67,18,76,24),gold,shadow)
    else:
        for center in (14,86):
            ellipse((center-10,31,center+10,56),'#344047',outline,1)
        ellipse((4,16,95,55),shadow,outline,1.6)
        ellipse((4,18,95,49),body,shadow)
        ellipse((17,16,83,42),shine,gold,1)
        if back:
            polygon(((23,21),(39,14),(61,14),(77,21),(69,30),(30,30)),glass,shadow)
            line(((30,21),(46,17),(56,17),(69,21)),gold,1.25)
            polygon(((28,39),(72,39),(69,49),(60,51),(40,51),(31,48)),shadow,gold)
        else:
            ellipse((26,13,74,33),glass,shadow,1.5)
            arc((28,16,72,30),205,324,'#e7f5db',1.3)
            ellipse((16,28,84,48),body,shadow,1.4)
            arc((19,27,81,46),8,168,gold,1.5)
            if squash:
                for center in (33,50,67):
                    arc((center-7,30,center+7,51),55,261,shadow,1.1)
                line(((50,14),(49,10),(54,8),(56,11)),glass,2.35)
            else:
                ellipse((43,35,57,46),shine,gold,1.2)
                ellipse((48,37,52,44),glass)
        for center in (17,83):
            ellipse((center-6,34,center+6,45),gold,shadow,1.2)
            ellipse((center-3,35,center+3,41),'#ffecb5' if back else '#f6fdce')
            arc((center-4,35,center+4,42),10+beat*22,93+beat*22,shine,1)
    return canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if direction==2 else canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    build=BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS={item:values[0] for item,values in CARTS.items()},
                             distinct_views=lambda _item,_icon:tuple(range(4)),
                             local_fit=partial(RACE['register'],painter=carriage),__doc__=__doc__)
    result=build(args.from_readback,args.check)
    if not result[3]:
        parser.exit(1,'No original cart passed the native window.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result,args.check)


if __name__ == '__main__':
    main()
