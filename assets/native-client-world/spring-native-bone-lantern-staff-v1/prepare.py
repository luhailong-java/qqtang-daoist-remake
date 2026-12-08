"""Paint the bone-lantern staff and its expanding jade seal in the registered four directions."""

import math
from pathlib import Path
import runpy


HERE=Path(__file__).resolve().parent
COMMON=runpy.run_path(str(HERE.parent/'spring-native-crossed-jade-and-opera-flags-v1/prepare.py'))
FRAME=COMMON['FRAME']
Sprite, segment=(FRAME[k] for k in ('Sprite','segment'))
MOTION, PROPS=(COMMON[k] for k in ('MOTION','PROPS'))
SIDE=((18,13,35.8,67),(18.7,9,37.25,62),(11.4,8.3,28,61),
      (18,13,35.75,67),(18.7,9,37.25,62),(11.4,8.3,28,61))
BROADSIDE=((21.5,25,73.6,67),(19.9,21.5,71.5,65),(13.8,15.3,64.75,58.5),
           (21.5,25,73.6,67),(19.9,21.5,71.5,65),(13.8,15.3,64.75,58.5))
SEALS=((48.5,45.0,10.4),(46.5,42.5,12.8),(43.6,36.8,17.4),
       (48.5,43.7,20.9),(46.5,42.5,23.4),(0,0,0))
BRONZE='#9f653f'
COPPER='#d69a61'
GOLD='#f0ca89'
BONE='#f5e0ae'
UMBER='#65443a'
SHADOW='#463234'


def skull(sprite,center,width,phase,side,south):
    cx,cy=center
    sign=-1 if south else 1
    fade=(0,2.3,-1.55,0,2.3,-1.55)[phase]
    def p(x,y):
        return cx + x*width*sign, cy+y*width

    def shape(pts,color):
        sprite.polygon(tuple(p(x,y) for x,y in pts),color)

    def branch(pts,color,weight):
        sprite.line(tuple(p(x,y) for x,y in pts),color,weight)

    if side:
        fangs=(
            ((-2,-4),(-9,-7),(-16,-9+fade),(-13,-5+fade*.4),(-8,-2),(-3,1)),
            ((-2,-2),(-9,-2),(-16,2+fade*.4),(-12,2.2),(-7,1),(-3,2.6)),
            ((-2,1),(-7,3),(-11,8+fade),(-8,7+fade*.44),(-3,4.6)),
        )
    else:
        fangs=(
            ((-2,-5),(-3,-13),(-8,-24+fade),(-8,-16),(-5,-8),(-2,-2)),
            ((-5,-4),(-11,-6),(-20,-6+fade),(-15,-3.8),(-10,-2),(-4,0)),
            ((-4,-1),(-8,2),(-16,9+fade),(-11,8+fade*.4),(-7,5),(-2,3)),
            ((1,-5),(6,-11),(10,-16+fade),(7,-10),(5,-4),(2,-2)),
        )
    for pts in fangs:
        shape(pts,'#552f42')
        branch((pts[1],pts[2],pts[3]),'#9f5861',1.08)
        branch((pts[1],pts[2]),COPPER,.62)
    if side:
        shape(((-7,-6),(-3,-8),(2,-8),(7,-4),(8,1),(5,4),(4,7),
               (0,9.25),(-3,7),(-4,3),(-7,1)),UMBER)
        shape(((-6,-5),(-3,-7),(2,-7),(6,-4),(7,1),(4,3),(3,6),(0,8),
               (-2,6),(-3,2),(-6,1)),BONE)
        sprite.oval(p(2.1,-1.5),2.62*width,2.27*width,SHADOW,BRONZE,.63)
        sprite.oval(p(1.18,-1.68),.55,.69,'#b47469')
        shape(((4,1.9),(6,2.4),(4.5,3.7),(3.4,3.4)),SHADOW)
        branch(((-2,5),(.35,4.6),(3,5.5)),BRONZE,.72)
    else:
        shape(((-8,-8),(-4,-10),(2,-9),(7,-7),(9,-2),(10,3),(6,6),(4,9),
               (-2,9),(-5,6),(-9,3),(-10,-1)),UMBER)
        shape(((-7,-7),(-4,-9),(2,-8),(6,-6),(8,-2),(9,3),(5,5),(3,8),
               (-2,8),(-4,5),(-8,2),(-9,-1)),BONE)
        shape(((-8,-2),(-5,1),(-3,5),(3,8),(-2,8),(-4,5),(-7,2)),COPPER)
        for x,y,r in ((-4.1,-.7,2.73),(3.9,-.68,2.96)):
            sprite.oval(p(x,y),r*width,(r-.38)*width,SHADOW,BRONZE,.68)
            sprite.oval(p(x+.31,y-.56),.57,.61,'#b97970')
        shape(((-.15,1.5),(1.22,3.8),(0,4.4),(-1.23,3.72)),SHADOW)
        branch(((-3.14,5.8),(-1.02,6.57),(1.35,6.48),(3.28,5.79)),BRONZE,.9)
        branch(((-1.42,6.27),(-1.30,7.64)),BRONZE,.64)
        branch(((1.03,6.35),(1.14,7.67)),BRONZE,.64)
    branch(((-3.4,-6.23),(0,-7.2),(3.75,-6.24)),GOLD,.90)


def seal(sprite,center,radius,beat,south):
    x,y=center
    hard=(221,211,211,196,109,0)[beat]
    bright=(219,206,216,193,104,0)[beat]
    if not radius:
        return
    colour=(161,220,191,hard)
    pale=(219,237,196,bright)
    thickness=(1.58,1.74,2.10,2.10,2.67,1.0)[beat]
    vertical=.96
    inner=.81
    angle=math.tau*(.022+beat*.018+(.016 if south else .003)) - math.pi*.5
    if beat==3:
        thickness=1.45 if south else 2.40
        angle=math.radians(19 if south else 45)
        vertical=1.0
        inner=.84 if south else .81
    sprite.oval((x,y),radius,radius*vertical,None,colour,thickness)
    sprite.oval((x,y),radius*inner,radius*vertical*inner,None,pale,thickness*.68)
    pts=tuple((x+radius*.90*math.cos(angle+math.tau*i/6),
               y+radius*vertical*.88*math.sin(angle+math.tau*i/6)) for i in range(6))
    for triplet in ((0,2,4,0),(1,3,5,1)):
        sprite.line([pts[i] for i in triplet],colour,thickness*.82)
    for pt in pts:
        sprite.oval(pt,.91,.95,pale)


def paint(size,direction,beat,shift,width):
    w,h=size
    side=direction in (0,2)
    south=direction in (2,3)
    sx,sy,tx,ty=(SIDE if side else BROADSIDE)[beat]
    if south:
        sx=w-1-sx
        tx=w-1-tx
        if not side and beat==3:
            sx-=1.20
            tx-=1.20
    head=(sx+shift[0],sy+shift[1])
    tail=(tx+shift[0],ty+shift[1])
    p=lambda t,o=0:segment(head,tail,t,o*width)
    sprite=Sprite(size)
    if not side:
        x,y,radius=SEALS[beat]
        if south and beat==3:
            x+=.70
            radius-=.65
        seal(sprite,((w-1-x if south else x)+shift[0],y+shift[1]),radius*width,beat,south)
    elif beat in (0,1,2,3,4):
        flashes=(1.66,2.89,2.04,2.34,1.47,0)[beat]
        sprite.line((p(.25,2.46),p(.40,3.25+flashes),p(.57,4.23+flashes),p(.71,1.67)),
                    (169,229,196,178),1.18)
        sprite.line((p(.29,2.5),p(.50,4.55),p(.59,5.78),p(.66,2.08)),
                    (161,200,171,154),.98)
    sprite.line((p(.16),p(.26),p(.46,-.3),p(.70,.23),p(.95)),UMBER,5.45*width)
    sprite.line((p(.168,-1.02),p(.29,-.85),p(.45,-.96),p(.72,-.68),p(.94,-.51)),
                COPPER,3.35*width)
    sprite.line((p(.185,-1.42),p(.48,-1.30),p(.69,-1.37),p(.92,-.94)),BONE,1.17*width)
    for i,t in enumerate((.278,.337,.418,.499,.586,.673,.758,.835)):
        sprite.line((p(t,-2.36),p(t+.019,2.3)),BRONZE,1.67)
        if i%2==0:
            sprite.line((p(t+.002,-2.13),p(t+.015,.99)),GOLD,.84)
    grip=(p(.852,-3.15),p(.883,-4.0),p(.913,-3.19),p(.939,-2.70),
          p(.955,1.68),p(.915,3.48),p(.862,3.4))
    sprite.polygon(grip,BRONZE)
    sprite.line((p(.848,-1.96),p(.873,-2.1),p(.899,2.44),p(.927,1.43)),GOLD,1.38)
    ornament=tuple(p(t,o) for t,o in ((.88,0),(.91,-4.65),(.975,-5.83),(.962,-1.93),
                                     (1.055,0),(.957,1.91),(.977,5.7),(.92,4.27)))
    sprite.polygon(ornament,UMBER)
    sprite.line((p(.91,-4.18),p(.933,-2.23),p(.953,-1),p(1.055,0)),COPPER,1.46)
    sprite.line((p(.912,4.16),p(.936,1.85),p(.951,.68),p(1.037,0)),GOLD,1.17)
    sprite.oval(p(.928),2.60*width,2.44*width,COPPER,BRONZE,.73)
    sprite.oval(p(.913,-.47),.83,.83,BONE)
    for t in (.112,.158,.201):
        sprite.oval(p(t),3.24*width,2.78*width,BRONZE)
        sprite.line((p(t-.028,-2.04),p(t+.032,2.4)),GOLD,.95)
    skull(sprite,head,width,beat,side,south)
    return sprite.finish()


def candidate(_art,src,row,_item,direction,beat,limits,cache):
    picture,record=COMMON['fit_paint'](paint,src,row,direction,beat,limits,cache)
    return picture,{'projection':'bone skull, bronze stem and independent five-phase jade seal',**record}


if __name__=='__main__':
    MOTION['render'].__globals__['choose_pose']=candidate
    PROPS['main'](HERE,(4164,),__doc__)
