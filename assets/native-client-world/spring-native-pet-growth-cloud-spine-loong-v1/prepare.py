"""Draw the independent cloud-spine loong lineage for Pet25029."""

import argparse
from math import sin
from pathlib import Path
import runpy

from PIL import ImageDraw


HERE=Path(__file__).resolve().parent
BASE=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-ink-lantern-moth-v1/air.py'))
art,shade,translated,outline_line,oval,eye,muzzle=(BASE[k] for k in ('art','shade','translated','outline_line','oval','eye','muzzle'))
STYLE={
    'celadonCrestAndCreamHorn':'assets/items/petcards/icons/28041-jade-eastern-dragon-card.png',
    'limblessCoilsAndJadeScales':'assets/items/entry-effects/world-1658/1658-auspicious-jade-dragon.png',
}
GREEN=('#428582','#93cdb4','#3d756f')
DARK=('#336d6b','#79ae99','#386363')
IVORY=('#cfaf81','#ffe7b1','#af906a')
CLOUD=('#a6bfb5','#f5e8ce','#a2b9a8')
METAL=('#a68a59','#ead194','#947e59')
PHASES=(0,8,15,-3,-11,-5)


def cloud_cluster(p,side,phase):
    drift=PHASES[phase]
    base=[
        (35,213,45,22),(63,211,52,32),(90,221,57,22),(116,216,70,36),
        (146,219,60,24),(176,207,62,37),(210,217,43,23)
    ]
    for i,(x,y,w,h) in enumerate(base):
        oval(p,(x+drift*((i%3)-1)*.27,y+drift*((i%2)-.5)*.28),(w,h),CLOUD)
    p0=ImageDraw.Draw(p)
    p0.arc((44,200,94,223),185,313,fill='#d7d9ba',width=4)
    p0.arc((144,200,205,222),195,336,fill='#e7dfc4',width=5)
    if not side:
        oval(p,(115,231),(88,29),CLOUD)
        p0.arc((77,223,154,240),8,154,fill='#e2dbbd',width=5)


def smooth(points):
    extended=[points[0],*points,points[-1]]
    curve=[]
    for a,b,c,d in zip(extended,extended[1:],extended[2:],extended[3:]):
        for step in range(6):
            t=step/6
            curve.append(tuple(.5*((2*y)+(-x+z)*t+(2*x-5*y+4*z-w)*t*t+(-x+3*y-3*z+w)*t*t*t)
                               for x,y,z,w in zip(a,b,c,d,strict=True)))
    return [*curve,points[-1]]


def coiled_body(p,points,adult,phase):
    move=PHASES[phase]
    waveform=[]
    for i,(x,y) in enumerate(points):
        dx=move*.31*sin(i*.84)
        dy=move*.56*sin(i*.93)
        waveform.append((x+dx,y+dy))
    waveform=smooth(waveform)
    sizes=[round((19 if adult else 13)+(23 if adult else 18)*i/(len(waveform)-1)) for i in range(len(waveform))]
    pen=ImageDraw.Draw(p)
    for shrink,shade_color,yoff in ((0,'#376a66',0),(5,'#5a9c90',0),(13,'#91bdaa',-3)):
        for i in range(len(waveform)-1):
            x,y=waveform[i]
            px,py=waveform[i+1]
            s=max(4,sizes[i]-shrink)
            r=s//2
            pen.ellipse((x-r,y-r+yoff,x+r,y+r+yoff),fill=shade_color)
            pen.line([(x,y+yoff),(px,py+yoff)], fill=shade_color,width=s)
        x,y=waveform[-1]
        r=max(3,(sizes[-1]-shrink)//2)
        pen.ellipse((x-r,y-r+yoff,x+r,y+r+yoff),fill=shade_color)
    belly=[(x,y+sizes[i]*.28) for i,(x,y) in enumerate(waveform)]
    pen.line(belly,fill='#bfc49d',width=7 if adult else 5,joint='curve')
    for i,(x,y) in enumerate(belly[7:-2:7]):
        s=6+i if adult else 5+i
        pen.arc((x-s,y-5,x+s,y+5),23,154,fill='#e2d7aa',width=3)
    sx,sy=waveform[0]
    fin=translated([(-6,4),(-17,-9),(-21,-26),(-9,-21),(-3,-9),(7,-8),(9,4)],sx,sy)
    shade(p,fin,*GREEN,poly=True)


def loong_head(p,angle,x,y,phase,adult,moving):
    side=angle=='east'
    rear=angle=='north'
    swing=PHASES[phase]*(.38 if moving else .19)
    for sign in (-1,1):
        ox=x+sign*(19 if adult else 13)
        horn=[(ox-5,y-19),(ox+sign*(4+swing*.10),y-38),(ox+sign*5,y-(63 if adult else 43)),
              (ox+sign*14,y-43),(ox+sign*17,y-26),(ox+4,y-15)]
        shade(p,horn,*IVORY,poly=True)
    if adult or rear:
        for sign in (-1,1):
            fin=[(x+sign*12,y-10),(x+sign*46,y-40+swing),(x+sign*49,y-18),
                 (x+sign*36,y+5),(x+sign*28,y+10),(x+sign*9,y+9)]
            shade(p,fin,*DARK,poly=True)
    outline=translated([(-34,-15),(-23,-32),(14,-30),(33,-15),(37,7),(21,26),(-4,32),(-30,23),(-34,7)],x,y)
    shade(p,outline,*GREEN,poly=True)
    pen=ImageDraw.Draw(p)
    for dx in (-12,3,18):
        pen.arc((x+dx-14,y-23,x+dx+3,y-5),181,316,fill='#9fc9a7',width=3)
    if adult:
        crest=[(x-14,y-20),(x+1,y-35),(x+16,y-18),(x+7,y-2),(x-5,y-1)]
        shade(p,crest,*METAL,poly=True)
        oval(p,(x,y-16),(13,13),GREEN)
    if rear:
        for t in (-20,1,21):
            pen.arc((x+t-11,y+6,x+t+11,y+24),25,141,fill='#6aab98',width=4)
        return
    for g in ([x+14] if side else [x-18,x+18]):
        eye(p,g,y+6,'#4f6860',phase==3 and not moving)
    mx=x+(30 if side else 0)
    oval(p,(mx,y+19),(41 if adult else 33,24),IVORY)
    muzzle(p,mx,y+18,'#6f705c')
    if adult:
        for sign in (-1,1):
            if side and sign<0:
                continue
            length=.66 if side else 1
            whisker=[(mx+sign*10,y+15),(mx+sign*29*length,y+16),
                     (mx+sign*41*length,y+4+swing),(mx+sign*48*length,y-6+swing)]
            outline_line(p,whisker,'#e5d09a','#a6946f',4)


def dragon(model,angle,phase,moving):
    p=art()
    side=angle=='east'
    rear=angle=='north'
    adult=model==48
    if adult:
        cloud_cluster(p,side,phase)
    if side:
        first=[(35,177),(62,157),(86,136),(98,151),(117,179),(144,174),(155,145),(151,114),(165,87)] if adult else [
               (31,164),(49,146),(65,139),(80,157),(104,178),(132,173),(149,151),(161,123),(178,121)]
        x,y=(173,91) if adult else (177,118)
    elif rear:
        first=[(101,201),(71,181),(80,155),(107,136),(135,146),(146,121),(127,96),(118,85)] if adult else [
               (106,184),(99,155),(117,148),(127,129),(116,104),(113,86)]
        x,y=(117,88) if adult else (115,85)
    else:
        first=[(160,187),(168,158),(155,140),(132,133),(105,145),(93,188),(80,179),(89,131),(101,108),(121,91)] if adult else [
               (134,181),(115,163),(110,144),(119,129),(120,105),(118,86)]
        x,y=(122,95) if adult else (120,84)
    coiled_body(p,first,adult,phase)
    if adult:
        for dx,dy in ((-24,5),(16,0)):
            claw=[(x+dx,y+57+dy),(x+dx-9,y+67+dy),(x+dx-4,y+74+dy)]
            outline_line(p,claw,'#a9c7a3','#4f8275',7)
    lift=(0,-2,-5,1,4,6)[phase]
    loong_head(p,angle,x+lift//2,y+lift,phase,adult,moving)
    if adult:
        oval(p,(55+PHASES[phase]*.2,219),(51,17),CLOUD)
        oval(p,(166+PHASES[phase]*.3,226),(68,18),CLOUD)
    return p


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    BASE['build'](HERE,'New cloud-spine loong for Pet25029',(25029,47,48),dragon,STYLE,cli.parse_args().check)
