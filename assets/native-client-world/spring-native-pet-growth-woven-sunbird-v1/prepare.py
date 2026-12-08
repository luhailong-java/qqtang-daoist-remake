"""Author the two festival flight forms of the original woven sunbird."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw


HERE=Path(__file__).resolve().parent
BASE=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-bronze-crab-v1/stage.py'))
art,shade,outline_line,translated,oval,eye=(BASE[k] for k in ('art','shade','outline_line','translated','oval','eye'))
REFERENCES={
    'spreadAndRaisedPrimaryFeathers':'assets/items/wing-adornments/world-147/phoenix-v2.png',
    'layeredPaleSecondaryFeathers':'assets/native-client-world/spring-native-crane-orchid-wings-v1/crane-open-master.png',
}
GOLD=('#c58b60','#ffeaa6','#ab7957')
PEACH=('#cb805e','#ffc486','#a8705b')
RUST=('#b66b65','#f3a072','#a86758')
JADE=('#699f8b','#cae0a5','#648582')
INDIGO=('#777697','#c3acc1','#735e85')
IVORY=('#d8b990','#fff0bc','#be9c75')
WING_HEIGHT=(-19,-4,28,16,-12,-27)
TAIL_SWAY=(0,6,11,-2,-13,-9)
BOB=(0,-3,-6,1,3,4)


def plume(p,start,finish,width,dyes):
    x,y=start
    end_x,end_y=finish
    vx,vy=end_x-x,end_y-y
    distance=max(1,(vx*vx+vy*vy)**.5)
    n1,n2=-vy*width/distance,vx*width/distance
    region=[
        (x-n1*.30,y-n2*.30),(x+vx*.34-n1*.74,y+vy*.34-n2*.74),
        (x+vx*.70-n1*.53,y+vy*.70-n2*.53),(end_x,end_y),
        (x+vx*.69+n1*.55,y+vy*.69+n2*.55),(x+vx*.30+n1*.70,y+vy*.30+n2*.70),
        (x+n1*.24,y+n2*.24),
    ]
    shade(p,region,*dyes,poly=True)
    ImageDraw.Draw(p).line([(x+vx*.19,y+vy*.19),(x+vx*.52,y+vy*.52),(x+vx*.85,y+vy*.85)],
                          fill=dyes[1],width=3,joint='curve')


def tail(p,x,y,grown,angle,phase):
    side=angle=='east'
    twist=TAIL_SWAY[phase]
    options=(RUST,GOLD,JADE,INDIGO,PEACH) if grown else (PEACH,JADE,IVORY)
    count=len(options)
    for i,paint in enumerate(options):
        space=i-(count-1)*.5
        if side:
            dist=74 if grown else 57
            finish=(x-dist-space*5+twist*.6,y+32+space*13)
        else:
            finish=(x+space*(20 if grown else 14)+twist*.7,y+(76 if grown else 56)-abs(space)*5)
        plume(p,(x+2*space,y),finish,17 if grown else 11,paint)


def wings(p,shoulder,sign,step,grown,far):
    x,y=shoulder
    rise=WING_HEIGHT[step]
    fan=(68 if grown else 39)
    if far:
        fan=round(fan*.67)
    hinge=(x+sign*(fan*.42),y-rise*.54-10)
    if grown:
        shoulder_shape=[(x-sign*4,y+13),(x+sign*12,y-22),(hinge[0],hinge[1]-14),
                        (x+sign*fan*.88,y-rise-19),(x+sign*fan*.91,y-rise+9),
                        (x+sign*fan*.70,y+rise*.19+29),(x+sign*17,y+23)]
        shade(p,shoulder_shape,*PEACH,poly=True)
    outline_line(p,[shoulder,hinge,(hinge[0]+sign*11,hinge[1]-5)],'#cc956a','#a5775d',9)
    colors=(RUST,PEACH,PEACH,JADE,GOLD) if grown else (PEACH,JADE,GOLD)
    for i,palette in enumerate(colors):
        idx=i-(len(colors)-1)*.5
        reach=fan*(1.03-abs(idx)*.09)
        wx=x+sign*reach
        wy=y-rise+idx*(17 if grown else 12)
        plume(p,(hinge[0]-sign*4,hinge[1]+2),(wx,wy),23 if grown else 13,palette)
    oval(p,hinge,(30 if grown else 21,26 if grown else 18),GOLD)


def sunbird(model,angle,phase,moving,size):
    p=art()
    grown=model==64
    side=angle=='east'
    rear=angle=='north'
    bob=BOB[phase]
    tall=size[0]<size[1]*.85
    x=119
    cy=128+bob
    if side:
        tail(p,91,cy+17,grown,angle,phase)
        wings(p,(116,cy-3),1,(phase+1)%6,grown,True)
        wings(p,(100,cy+2),-1,phase,grown,False)
    else:
        tail(p,x,cy+26,grown,angle,phase)
        for sign in (-1,1):
            wx=x+sign*(31 if not tall else 23)
            wings(p,(wx,cy),sign,(phase+1)%6 if sign>0 and moving else phase,grown,False)
    oval(p,(x,cy+18),(78 if grown else 72,77 if grown else 73),PEACH)
    if not rear:
        oval(p,(x+(6 if side else 0),cy+18),(60,58),IVORY)
    hy=cy-27
    hx=144 if side else 119
    oval(p,(hx,hy),(91 if grown else 82,76),GOLD)
    crest=[(hx-14,hy-23),(hx-2,hy-45+bob),(hx+8,hy-30),(hx+16,hy-57+bob),
           (hx+26,hy-40),(hx+16,hy-18)]
    shade(p,crest,*(RUST if grown else PEACH),poly=True)
    if grown:
        plume(p,(hx-8,hy-20),(hx-29,hy-53-bob),13,JADE)
        plume(p,(hx+6,hy-23),(hx+26,hy-57+bob),13,GOLD)
    if rear:
        for u in (-16,1,18):
            ImageDraw.Draw(p).arc((hx+u-11,hy+3,hx+u+12,hy+18),22,149,fill='#e8b88a',width=4)
    else:
        bill_x=hx+(39 if side else 0)
        bill=translated([(-9,-6),(12,-6),(24,4),(14,12),(-7,10)],bill_x,hy+14) if side else translated([
            (-11,-7),(11,-7),(14,5),(0,19),(-14,7)],bill_x,hy+14)
        shade(p,bill,*PEACH,poly=True)
        for ix in ([hx+18] if side else [hx-19,hx+19]):
            eye(p,ix,hy+4,'#6c533e',phase==3 and not moving)
    if grown:
        for sign in (-1,1):
            px=x+sign*18
            outline_line(p,[(px,cy+44),(px-2,cy+56),(px+sign*7+TAIL_SWAY[phase]*.3,cy+60)],'#d2a477','#9f7257',6)
    return p


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    BASE['build'](HERE,'New woven sunbird stages for Pet25041',(25041,63,64),REFERENCES,sunbird,cli.parse_args().check)
