"""Paint new crossed jade crescents and red silk opera flags in native back windows."""

import math
from pathlib import Path
import runpy

from PIL import Image, ImageChops


HERE=Path(__file__).resolve().parent
FRAME=runpy.run_path(str(HERE.parent/'spring-native-flame-blade-and-illusion-staff-v1/prepare.py'))
Sprite, PROPS, MOTION, FIT, MASK=(FRAME[k] for k in ('Sprite','PROPS','MOTION','FIT','MASK'))
TITLES={135:'paired jade crescents and narrow sword edge',259:'folded silk banners and lacquer carrier'}
CREAM='#fff0c8'
GOLD_LIGHT='#f5d078'
GOLD='#cf9b4b'
GOLD_SHADE='#7f5835'
JADE_DARK='#326355'
JADE='#7caa8b'
SILVER='#bddec0'
DARK_RED='#7e302b'
RED='#c54c35'
VERMILION='#ea754d'


def crescent(size,direction,beat,offset,width):
    w,h=size
    sprite=Sprite(size)
    glint=(.0,.06,.12,.0,.06,.12)[beat]
    if direction in (0,2):
        x=(w-1)*.5+offset[0]
        y=offset[1]
        sprite.line(((x,y),(x,y+h*.39)),GOLD_SHADE,4.1*width)
        sprite.line(((x-.57,y),(x-.56,y+h*.36)),JADE_DARK,2.45*width)
        sprite.line(((x-1.15,y+.4),(x-1.2,y+h*.36)),JADE,1.06*width)
        for t in (.08,.15,.23,.31):
            bend=t+glint*.12
            sprite.line(((x-1.8,y+h*bend),(x+1.6,y+h*(bend+.019))),GOLD,1.05*width)
        sprite.line(((x-2.75,y+h*.398),(x+2.64,y+h*.40)),GOLD_SHADE,3.15*width)
        sprite.line(((x-2.52,y+h*.385),(x+2.46,y+h*.389)),GOLD_LIGHT,1.35*width)
        sprite.polygon(((x-1.88*width,y+h*.425),(x+1.88*width,y+h*.426),
                        (x+1.9*width,y+h*.86),(x+1.03*width,y+h*.982),
                        (x-1.63*width,y+h*.982)),JADE_DARK)
        sprite.polygon(((x-.91*width,y+h*.435),(x+1.64*width,y+h*.443),
                        (x+1.61*width,y+h*.929),(x+.77*width,y+h*.985),
                        (x-.66*width,y+h*.985)),SILVER)
        sprite.line(((x+1.38*width,y+h*.45),(x+1.35*width,y+h*.961)),CREAM,.72)
        return sprite.finish()

    def point(x,y,hand):
        local=(x if hand else 60-x)
        return w*(.5+(local/60-.5)*width)+offset[0], h*y/42+offset[1]

    for hand in (False,True) if direction==1 else (True,False):
        p=lambda x,y:point(x,y,hand)
        poly=lambda points,color:sprite.polygon(tuple(p(x,y) for x,y in points),color)
        line=lambda points,color,weight:sprite.line(tuple(p(x,y) for x,y in points),color,weight)
        blade_light=SILVER if hand else '#b9d1bb'
        poly(((12,15),(18,13),(24,22),(30,28),(39,34),(47,36),(54,36),(59.5,33.5),
              (57,38),(53,40),(48,41.4),(42,41.6),(35,39.5),(28,36.3),(23,31),
              (17,23)),JADE_DARK)
        poly(((14,15),(17,14),(23,22),(30,28),(39,34),(47,36.6),(54,36.7),(59,34),
              (56,38),(50,40.4),(42,40.5),(35,38.4),(28,35.1),(22,28)),blade_light)
        poly(((15,16.3),(20,19),(25,26),(31,31),(38,35),(46.5,38),(49,38.25),
              (45,39.3),(38,37.8),(30,34.6),(23,28.8)),JADE)
        line(((16,15),(24,24),(31,30),(41,36),(49,38),(55,37.4),(58.4,35.3)),
             CREAM,1.06)
        line(((26,29),(29,31),(30,29.5),(32,31),(33,33.7),(38,35.3),(39,34.4),(40.4,36)),
             '#407064',.74)
        line(((4.6,3.8),(7.4,6.9),(10.5,11),(13.4,14.4)),GOLD_SHADE,4.4)
        line(((4.1,3.8),(7.1,6.7),(10.1,10.7),(13,13.6)),JADE_DARK,2.7)
        for i in (0,1,2):
            line(((5.8+i*1.95,7.1+i*2.1),(8.1+i*1.95,6.05+i*2.1)),GOLD,.90)
        sprite.oval(p(4,3),3.7,2.75,GOLD_SHADE)
        sprite.oval(p(4,2.5),2.85,1.96,GOLD,GOLD_LIGHT,.72)
        sprite.oval(p(4.2+glint*.3,2.05),.86,.55,CREAM)
        line(((10.2,17.2),(12.8,16.7),(14.2,15),(16,12.1),(18.8,12.2)),
             GOLD_SHADE,3.0)
        line(((10.9,17),(13.4,16.05),(14.7,14),(16.6,12),(18.4,12.05)),GOLD_LIGHT,1.28)
        sprite.oval(p(14.4,14.72),1.17,1.12,'#718c5f',GOLD,.60)
    return sprite.finish()


def silk(size,direction,beat,offset,width):
    w,h=size
    sprite=Sprite(size)
    flow=math.sin(beat*math.tau/6)
    side=direction in (0,2)
    axis=(28,42) if side else (48,37)

    def p(x,y):
        return w*(.5+(x/axis[0]-.5)*width)+offset[0],h*y/axis[1]+offset[1]

    def poly(points,color):
        sprite.polygon(tuple(p(*xy) for xy in points),color)

    def line(points,color,thickness):
        sprite.line(tuple(p(*xy) for xy in points),color,thickness)

    def emblem(x,y,amp):
        points=((x-amp,y),(x-amp*.56,y-amp*.48),(x,y-amp*.14),
                (x+amp*.55,y-amp*.66),(x+amp*.92,y-amp*.28),(x+amp*.37,y+amp*.23),
                (x-amp*.15,y+amp*.24))
        line(points,GOLD,1.17)
        sprite.oval(p(x+.42*amp,y-amp*.22),.57,.70,GOLD_LIGHT)

    if side:
        top=((16.4,1),(17.9,2.8),(20.7,15),(23.4,28),(25.6,35.3),
             (18.2,30.9),(14.8,28.7),(10.6,24.6),(6.9,22.8),(10.4,16.2),(13.5,10))
        low=((1.7,12.8),(5.2,15.6),(10.7,22.9),(15.8,25.5),(21.6,31.7),
             (23.5,34.2),(16.8,32.3),(11.9,33.4),(6.4,32.5),(1.1,34.4),
             (.45,30.6),(1.1,24.8),(1.2,19.7))
        for points in (top,low):
            poly(points,DARK_RED)
        poly(((16,3.6),(17.7,4.6),(19.8,16.3),(22.1,27.2),(23.1,31.6),
              (17.8,27.6),(9.1,22),(12.9,14.7)),RED)
        poly(((2.6,15.9),(6.7,20.9),(10.2,23.3),(14.8,25.6),(20.4,31.5),
              (11.4,31.5),(7.1,30.8),(2.1,32.4)),RED)
        line(((15.8,4.7),(12.8,14.3),(9.5,21.1),(16.3,27.2),(22.5,31.4)),
             GOLD_LIGHT,1.32)
        line(((2.57,15.5),(2.6,24),(2.1,31.9),(8.6,30.9),(14.8,31.7),(21.3,32.3)),
             GOLD_LIGHT,1.19)
        line(((5.4,20.7+flow*.65),(9.5,24.8),(16.3,28.1)),VERMILION,1.42)
        emblem(13.5,21.7,3.2)
        emblem(8.5,28.7,3.3)
        line(((16.7,1),(18,5),(20.6,16),(23.7,30),(26.7,39.7)),
             GOLD_SHADE,2.65)
        line(((16.4,1.1),(17.53,5),(20.01,16),(23.14,30),(26.36,39.8)),
             GOLD_LIGHT,1.10)
    else:
        for hand in (-1,1):
            warp=lambda pts:tuple((24+x*hand,y) for x,y in pts)
            poly(warp(((8.1,0.15),(10.2,2.25),(11.3,5.4),(15,11.7),(17.4,17),
                       (23,12),(23.6,24.8),(23.3,33.1),(18,31.8),(11,33),
                       (5.5,30.9),(1.5,34.55),(2.1,27.9),(7.1,23),(3.5,18.1),
                       (3.6,13.6),(6.2,6.3))),DARK_RED)
            poly(warp(((8.5,3),(10.1,5.1),(13,10.7),(14.4,16.4),(10.3,21.1),
                       (3.1,25),(5.1,16.8),(4.8,13.9))),RED)
            poly(warp(((22.2,14.5),(21.6,31.1),(17.5,30.4),(11,31.5),(7,30),
                       (2.9,32.6),(9.2,25.6),(16.1,22.6))),RED)
            line(warp(((8.7,3.3),(10.3,6.4),(13.4,12.5),(14.3,16.5),(10.9,19.2),
                       (4.7,22.3))),GOLD_LIGHT,1.35)
            line(warp(((22,15.1),(21.5,29.5),(17,29.7),(11.3,31),(6.9,30.0),
                       (3.8,32.7))),GOLD_LIGHT,1.42)
            line(warp(((20.3,19.1),(17.4,22.7),(13.6,24.6+flow*.56),(10.1,27.8))),
                 VERMILION if direction==1 else '#db6343',1.27)
            emblem(24+hand*10.8,15.2,2.68)
            emblem(24+hand*16.3,26.7+flow*.32,3.42)
            line(warp(((9.3,2.2),(6.1,14.5),(2.8,25.2),(1.2,32.8))),GOLD_SHADE,2.74)
            line(warp(((9.7,3),(6.6,14.2),(3.3,25.1),(2.1,32.7))),GOLD_LIGHT,1.03)
        sprite.oval(p(24,31.9),2.8,2.3,GOLD_SHADE,GOLD,1)
        sprite.oval(p(24,31.4),1.5,1.06,'#8dba7b',CREAM,.53)
        line(((24,34.2),(24.2+flow*.45,36.4)),GOLD_LIGHT,1.27)
    return sprite.finish()


def fit_paint(painter, src, row, direction, beat, limits, cache):
    reference=[MASK(src,k) for k in MOTION['LEVELS']]
    if not reference[0].getbbox():
        return Image.new('RGBA',src.size), {'projection':'transparent slot'}
    cap=Image.new('L',src.size,255)
    original_alpha=src.getchannel('A')
    for _,level,face,_ in limits:
        support=original_alpha.point(lambda a:255 if a>=level else 0)
        excess=ImageChops.multiply(face,ImageChops.invert(support))
        cap=ImageChops.darker(cap,excess.point(lambda a:level-15 if a else 255))
    key=(src.size,direction,beat,painter.__name__)
    step=.26 if src.width<=8 else .9
    if key not in cache:
        cache[key]=[(painter(src.size,direction,beat,(dx,dy),width),(dx,dy),width)
                    for dx,dy in ((0,0),(-step,0),(step,0),(0,-.9),(0,.9),
                                  (-step,-.9),(-step,.9),(step,-.9),(step,.9))
                    for width in (.91,1,1.075,1.16)]
    best=None
    for portrait,offset,width in cache[key]:
        safe=portrait.copy()
        safe.putalpha(ImageChops.darker(portrait.getchannel('A'),cap))
        score=FIT['evaluate'](safe,reference,limits,row['pixelMode'])
        if score is not None and (best is None or score>best[0]):
            best=score,safe,offset,width
    if best is None or best[0]<.48:
        raise ValueError(f'frame {row["index"]}: independent painting does not match native overlap: {best[0] if best else 0:.3f}')
    return best[1],{'silhouetteScore':round(best[0],4),'localShift':best[2],'widthFactor':best[3]}


def candidate(art,src,row,item,direction,beat,limits,cache):
    picture,report=fit_paint(crescent if item==135 else silk,src,row,direction,beat,limits,cache)
    return picture,{'projection':TITLES[item],**report}


if __name__=='__main__':
    MOTION['render'].__globals__['choose_pose']=candidate
    PROPS['main'](HERE,(135,259),__doc__)
