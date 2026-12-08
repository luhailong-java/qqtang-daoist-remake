"""Draw the original bamboo-drum spirit for Pet25015."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw


HERE=Path(__file__).resolve().parent
BASE=runpy.run_path(str(HERE/'ground.py'))
art,shade,translated,outline_line,oval,eye=(BASE[k] for k in ('art','shade','translated','outline_line','oval','eye'))
REFERENCES={
    'hoodAndSeedProportions':'assets/native-client-ui/extra-icons-v1/painted-cells/class-014.png',
    'cinnabarDrum':'assets/maps/spring-native-town-drum-desert-cloudstone-v1/3004/stand-00.png',
}
BAMBOO=('#53886d','#bace8a','#4b735e')
BRIGHT=('#5a9579','#d3e3a4','#63816b')
WOOD=('#b3a16b','#f4deb0','#998158')
CLOTH=('#458473','#9ccd9b','#466f63')
GOLD=('#ae894f','#efd590','#8f7548')
RED=('#a85045','#eb8d67','#8c4e3d')
STEPPING=(0,9,16,-4,-14,-8)
BOB=(0,-3,-5,0,3,4)


def foot(pic,hip,sign,step,bob,side,adult):
    x,y=hip
    spread=step*sign*(1 if side else .40)
    ground=222-max(0,sign*step)
    knee=(x-spread*.23,y+15+bob//2)
    toe=(x+spread,ground)
    outline_line(pic,[(x,y),knee,toe], '#79a881','#4d755f',12 if adult else 10)
    oval(pic,(toe[0]+(6 if side else 0),toe[1]),(33 if adult else 29,23),(CLOTH[0],CLOTH[1],BAMBOO[2]))
    ImageDraw.Draw(pic).arc((toe[0]-8,toe[1]-3,toe[0]+14,toe[1]+7),18,149,fill='#b8cf93',width=3)


def drum(pic,x,y,adult,top):
    w,h=(30,26) if adult else (23,21)
    shape=translated([(-w,-h),(w,-h),(w+3,h-6),(w-4,h+1),(-w+3,h+1),(-w-3,h-6)],x,y)
    shade(pic,shape,*RED,poly=True)
    oval(pic,(x,y-h),(2*w+3,16),GOLD if top else RED)
    oval(pic,(x,y+h-3),(2*w,13),GOLD)
    p=ImageDraw.Draw(pic)
    p.line([(x-w+4,y-h+2),(x-6,y+h-2),(x+w-3,y-h+2)],fill='#f7d394',width=4)
    p.line([(x-w+12,y+h-2),(x+9,y-h+2),(x+w-4,y+h-2)],fill='#e6ae80',width=3)
    if adult:
        oval(pic,(x,y-1),(18,15),BRIGHT)


def bamboo_pose(model,angle,phase,moving):
    pic=art()
    side=angle=='east'
    rear=angle=='north'
    adult=model==30
    step=STEPPING[phase] if moving else 0
    bob=BOB[phase] if moving else (0,-1,-3,1,2,3)[phase]
    cx=120
    cy=149+bob
    for sign in (-1,1):
        x=cx+sign*(11 if side else 25)
        foot(pic,(x,cy+31),sign,step,bob,side,adult)
    oval(pic,(cx,cy+21),(92 if adult else 74,67 if adult else 58),CLOTH)
    if rear:
        strap=[(77,cy-12),(91,cy-13),(149,cy+19),(151,cy+46),(133,cy+36),(75,cy+5)]
        shade(pic,strap,*RED,poly=True)
    else:
        pen=ImageDraw.Draw(pic)
        pen.arc((77,cy+9,161,cy+44),9,172,fill='#bc9661',width=12)
        pen.arc((77,cy+9,161,cy+41),10,173,fill='#dfad72',width=7)
    for i,sign in enumerate((-1,1)):
        if side and i==1:
            continue
        sx=cx+sign*(43 if adult else 35)
        y=cy+3
        hand=(sx+sign*(7 if adult else 4)+step*.68,y+40-step*sign*.48)
        outline_line(pic,[(sx,y),(sx+sign*11,y+18),hand],'#8fb795','#4d735e',17 if adult else 13)
        if adult:
            shoulder=translated([(-15,-4),(-10,-18),(11,-18),(19,-2),(13,10),(-12,8)],sx,y)
            shade(pic,shoulder,*BAMBOO,poly=True)
            ImageDraw.Draw(pic).line([(sx-9,y-10),(sx+12,y-9)],fill='#d6dc9a',width=4)
        oval(pic,hand,(23,23),WOOD)
        if not rear and (i==0 or adult):
            tx=hand[0]+13*sign
            ty=hand[1]-21-step*.28
            outline_line(pic,[hand,(tx,ty)],'#d6af68','#a17e51',5)
            oval(pic,(tx,ty),(10,10),RED)
    if adult or rear:
        drum(pic,137 if side else 123,cy+26,adult,not rear)
    else:
        drum(pic,141 if side else 122,cy+31,adult,True)
    hx=128 if side else 119
    hy=96+bob
    if adult:
        bevel=translated([(-43,-18),(-24,-35),(24,-38),(48,-19),(45,23),(24,40),(-24,40),(-47,18)],hx,hy)
        shade(pic,bevel,*BAMBOO,poly=True)
    else:
        oval(pic,(hx,hy),(86,91),BAMBOO)
    oval(pic,(hx+(12 if side else 0),hy+9),(64 if side else 70,61),WOOD)
    pen=ImageDraw.Draw(pic)
    for offset in (-2,9):
        pen.arc((hx-40,hy-34+offset,hx+40,hy+5+offset),197,334,fill='#a8c58c',width=4)
    crown=[(hx-7,hy-28),(hx-43,hy-44),(hx-46,hy-67),(hx-24,hy-57),(hx,hy-34),
           (hx+24,hy-63+bob),(hx+44,hy-68+bob),(hx+40,hy-40),(hx+13,hy-27)]
    if adult:
        crown=[(hx-46,hy-30),(hx-38,hy-43),(hx-24,hy-45),(hx-16,hy-66),(hx-4,hy-69),
               (hx+3,hy-58),(hx+19,hy-77+bob),(hx+36,hy-74+bob),(hx+31,hy-49),
               (hx+45,hy-42),(hx+49,hy-31),(hx+24,hy-25),(hx-21,hy-25)]
    shade(pic,crown,*BRIGHT,poly=True)
    if adult:
        pen.line([(hx-36,hy-38),(hx+1,hy-41),(hx+40,hy-36)],fill='#e2d491',width=4,joint='curve')
        pen.line([(hx+9,hy-48),(hx+27,hy-67+bob)],fill='#d7df9b',width=4)
        oval(pic,(hx,hy-28),(26,18),GOLD)
        oval(pic,(hx,hy-28),(12,10),BRIGHT)
    else:
        pen.line([(hx,hy-34),(hx-32,hy-54)],fill='#bdd28e',width=3)
        pen.line([(hx+2,hy-35),(hx+35,hy-54+bob)],fill='#c1d595',width=3)
    if rear:
        pen.arc((hx-27,hy-3,hx+25,hy+23),18,310,fill='#c7af7a',width=4)
        pen.line([(hx+6,hy+4),(hx+6,hy+18),(hx-4,hy+18)],fill='#b59860',width=3)
    else:
        face_y=hy+4
        for u in ([hx+19] if side else [hx-21,hx+20]):
            eye(pic,u,face_y,'#625344',phase==2 and not moving)
            oval(pic,(u,face_y+18),(19,8),('#be8d6f','#e5b58a','#c39575'))
        u=hx+(26 if side else 0)
        pen.arc((u-13,face_y+11,u+12,face_y+30),22,151,fill='#8b684c',width=4)
    return pic


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    BASE['build'](HERE,'New bamboo-drum spirit for Pet25015',((25015,),29,30),bamboo_pose,REFERENCES,cli.parse_args().check)
