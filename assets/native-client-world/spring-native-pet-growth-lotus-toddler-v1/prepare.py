"""Author the new crawling-and-walking Lotus Bell child for Pet25017."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw


HERE=Path(__file__).resolve().parent
BASE=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-bamboo-drum-v1/ground.py'))
art,shade,translated,outline_line,oval,eye=(BASE[k] for k in ('art','shade','translated','outline_line','oval','eye'))
REFERENCES={
    'lotusAndChildColors':'assets/items/petcards/icons/28028-lotus-baby-boy-card.png',
    'frontalAndSideFeet':'assets/native-client-world/spring-native-pet-growth-bamboo-drum-v1/29/walk/contact.png',
}
SKIN=('#d69578','#ffd3a8','#a77766')
LACQUER=('#b66973','#ffd0a5','#a35e65')
BUD=('#bd8475','#f9caa2','#a97068')
JADE=('#609583','#bad0a2','#568879')
SASH=('#6b9b92','#dbdfac','#638777')
HAIR=('#4c382f','#805c43','#48382f')
GOLD=('#a77d46','#eac87c','#977957')
PACE=(0,10,18,-5,-17,-8)
BOB=(0,-3,-4,0,3,4)


def lotus(pic,x,y,scale,tilt=0):
    petals=[(-27,8),(-22,-9),(-8,0),(-4,-18),(6,-18),(15,0),(28,-13),(32,7),(15,20),(-14,20)]
    petals=[(round(x+a*scale+tilt*b*.07),round(y+b*scale)) for a,b in petals]
    shade(pic,petals,*BUD,poly=True)
    pen=ImageDraw.Draw(pic)
    pen.line([(x-17*scale,y+7*scale),(x,y+13*scale),(x+18*scale,y+5*scale)],fill='#ffe1b4',width=3)
    oval(pic,(x,y+13*scale),(12*scale,10*scale),GOLD)


def portrait(pic,x,y,angle,adult,phase,moving):
    rear=angle=='north'
    side=angle=='east'
    head=(102,100) if not adult else (94,98)
    oval(pic,(x,y),head,HAIR)
    for direction in (-1,1):
        if side and direction==1:
            continue
        oval(pic,(x+direction*44,y+12),(23,26),SKIN)
    if not rear:
        f=x+(13 if side else 0)
        oval(pic,(f,y+10),(81 if side else 84,80),SKIN)
        feather=translated([(-39,-14),(-33,-31),(-12,-45),(12,-42),(32,-29),(35,-18),
                             (24,-28),(16,-15),(3,-22),(-8,-12),(-20,-18),(-31,-10)],f,y)
        shade(pic,feather,*HAIR,poly=True)
        for pupil in ([f+12] if side else [f-20,f+18]):
            eye(pic,pupil,y+7,'#734937',phase==3 and not moving)
            oval(pic,(pupil,y+25),(20,9),('#e2a68d','#ffc7a2','#d5a089'))
        mx=f+(18 if side else 0)
        pen=ImageDraw.Draw(pic)
        pen.arc((mx-11,y+22,mx+10,y+40),18,157,fill='#9c6451',width=4)
    else:
        pen=ImageDraw.Draw(pic)
        for sx in (-14,8,28):
            pen.arc((x+sx-19,y-12,x+sx+11,y+32),42,154,fill='#79583e',width=4)
    if adult:
        oval(pic,(x-15,y-47),(36,28),HAIR)
        lotus(pic,x-25,y-37,.65)
    else:
        shade(pic,translated([(-12,-37),(-18,-55),(5,-60),(11,-46),(1,-31)],x,y),*JADE,poly=True)
        lotus(pic,x-14,y-36,.42)


def crawl(pic,angle,phase,moving):
    side=angle=='east'
    rear=angle=='north'
    phase_step=PACE[phase] if moving else 0
    y=143+(BOB[phase] if moving else phase%3-1)
    torso_x=99 if side else 122
    # Rear feet and knees support the crawling body instead of standing it up.
    for sign in (-1,1):
        hip=(torso_x+sign*(20 if not side else 11),y)
        knee=(hip[0]-25 if side else hip[0]+sign*6,y+32-max(0,phase_step*sign)//3)
        toe=(knee[0]-17 if side else knee[0]+sign*6,knee[1]+4)
        outline_line(pic,[hip,knee,toe],'#e2aa8b','#b27d6b',13)
        oval(pic,toe,(24,16),SKIN)
    oval(pic,(torso_x,y+7),(97 if side else 89,65),JADE)
    if rear or side:
        lotus(pic,torso_x-16 if side else torso_x,y+13,.56,phase_step*.17)
    hx=154 if side else 121
    hy=105 if side else (106 if rear else 104)
    portrait(pic,hx,hy+BOB[phase]//2,angle,False,phase,moving)
    for sign in (-1,1):
        if side and sign>0:
            continue
        shoulder=(torso_x+sign*28 if not side else torso_x+26,y+3)
        swing=phase_step*sign
        elbow=(shoulder[0]+(8 if side else sign*12),y+23)
        palm=(elbow[0]+(28 if side else sign*9)+swing*.64,y+34-max(0,swing)//2)
        outline_line(pic,[shoulder,elbow,palm],'#eebc96','#b6836a',13)
        oval(pic,palm,(26,17),SKIN)
    if not rear:
        x=hx+(23 if side else 0)
        oval(pic,(x,137+BOB[phase]//2),(22,19),JADE)
        oval(pic,(x,137+BOB[phase]//2),(11,10),GOLD)


def upright(pic,angle,phase,moving):
    side=angle=='east'
    rear=angle=='north'
    step=PACE[phase] if moving else 0
    y=147+(BOB[phase] if moving else phase%3-1)
    for i,sign in enumerate((-1,1)):
        hx=119+sign*(11 if side else 22)
        dy=220-max(0,step*sign)
        foot=(hx+step*sign*(1 if side else .3),dy)
        outline_line(pic,[(hx,y+21),(hx-step*sign*.18,dy-15),foot],'#e5b38b','#af7b66',12)
        oval(pic,(foot[0]+(6 if side else 0),foot[1]),(26,17),LACQUER)
    coat=translated([(-30,-29),(26,-29),(43,25),(22,46),(0,40),(-23,48),(-43,29)],117,y)
    shade(pic,coat,*JADE,poly=True)
    for off in (-24,0,24):
        petal=translated([(-12,-9),(10,-11),(16,11),(5,22),(-8,20),(-15,8)],117+off,y+21)
        shade(pic,petal,*LACQUER,poly=True)
    sash=translated([(-26,-15),(-18,-20),(27,-4),(29,9),(0,9),(-30,-4)],117,y)
    shade(pic,sash,*SASH,poly=True)
    for i,sign in enumerate((-1,1)):
        if side and i==1:
            continue
        sx=117+sign*36
        hand=(sx+sign*10+step*.50,y+14-step*sign*.35)
        outline_line(pic,[(sx,y-14),(sx+sign*7,y+2),hand],'#c8cba0','#719287',15)
        oval(pic,hand,(19,19),SKIN)
        if i==0 and not rear:
            cord_y=hand[1]+22+abs(step)//3
            outline_line(pic,[hand,(hand[0]+5,cord_y)],'#bd9560','#927747',4)
            oval(pic,(hand[0]+5,cord_y),(23,19),GOLD)
            ImageDraw.Draw(pic).arc((hand[0]-2,cord_y-4,hand[0]+12,cord_y+6),12,168,fill='#f4df9a',width=3)
    portrait(pic,130 if side else 120,87+(y-147),angle,True,phase,moving)
    if rear:
        lotus(pic,117,y-1,.53,step*.13)


def child(model,angle,phase,moving):
    out=art()
    if model==33:
        crawl(out,angle,phase,moving)
    else:
        upright(out,angle,phase,moving)
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    BASE['build'](HERE,'New Lotus Bell child lineage for Pet25017',((25017,),33,34),child,REFERENCES,parser.parse_args().check)
