"""Build a new articulated jade-and-wood scorpion for Pet25021."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw


HERE=Path(__file__).resolve().parent
BASE=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-bamboo-drum-v1/ground.py'))
art,shade,translated,outline_line,oval=(BASE[k] for k in ('art','shade','translated','outline_line','oval'))
REFERENCES={
    'jadePlatesAndClawMaterials':'assets/items/petcards/icons/28032-jade-mechanical-scorpion-card.png',
    'movingBrassJoints':'assets/creatures/spring-native-clockwork-mouse-role107-v1/foot-contact.png',
}
STONE=('#426b68','#a1bea0','#315752')
JADE=('#528b7a','#acd1a7','#416858')
BRASS=('#a57946','#e3cb87','#80633f')
CINNABAR=('#976551','#d78d6a','#8a5c45')
PHASES=(0,10,18,-4,-16,-9)


def tail(pic,side,rear,adult,phase,moving):
    arc=PHASES[phase]*(1 if moving else .58)
    if side:
        nodes=([(106,156),(79,144),(59,127),(50,106),(53,80),(67,56),(95,48),(124,57)] if adult else
               [(97,159),(77,145),(64,128),(62,111),(75,96),(103,100)])
    else:
        if rear:
            nodes=([(120,165),(119,143),(115,119),(103,91),(107,63),(125,52),(142,64)] if adult else
                   [(120,160),(117,140),(105,120),(109,102),(128,101)])
        else:
            nodes=([(114,150),(109,134),(111,107),(120,78),(134,55),(155,60),(159,77)] if adult else
                   [(107,150),(110,129),(111,109),(126,97),(142,107)])
    bent=[(x+round(arc*(i/(len(nodes)-1))*.68),y+round(arc*(i/(len(nodes)-1))*.18)) for i,(x,y) in enumerate(nodes)]
    outline_line(pic,bent,'#82a786',STONE[2],17 if adult else 15)
    for i,(x,y) in enumerate(bent):
        step=(24-i if adult else 21-i,23-i if adult else 20-i)
        oval(pic,(x,y),step,BRASS if i%2==0 else CINNABAR)
        oval(pic,(x,y-2),(step[0]-7,step[1]-7),JADE)
    x,y=bent[-1]
    point=translated([(-7,0),(-10,-9),(7,-6),(21,3),(18,16),(10,25),(8,12)],x,y)
    shade(pic,point,*JADE,poly=True)
    ImageDraw.Draw(pic).line((x+5,y+2,x+15,y+10),fill='#c7d8a5',width=3)


def wrist(pic,site,sign,phase,moving,adult,side):
    x,y=site
    h=PHASES[phase]*(1 if moving else .48)
    if side:
        x+=10
        sign=1
    root=(x,y)
    elbow=(x+sign*20,y+7+h*.20)
    tip=(x+sign*(36 if adult else 32),y+26-h*sign*.34)
    outline_line(pic,[root,elbow,tip],JADE[1],STONE[2],11)
    oval(pic,elbow,(17,17),BRASS)
    oval(pic,tip,(27 if adult else 23,25 if adult else 22),JADE)
    a,b=tip
    aperture=(5+h*sign*.37) if adult else (4+h*sign*.28)
    upper=translated([(0,-11),(16*sign,-19-aperture),(33*sign,-22-aperture),(28*sign,-12-aperture),
                     (14*sign,-3),(0,3)],a,b)
    lower=translated([(0,5),(16*sign,13+aperture),(32*sign,12+aperture),(23*sign,22+aperture),(4*sign,21)],a,b)
    shade(pic,upper,*JADE,poly=True)
    shade(pic,lower,*JADE,poly=True)
    pen=ImageDraw.Draw(pic)
    pen.line([(a+7*sign,b-7),(a+23*sign,b-13-aperture)],fill='#d3d29a',width=4)
    pen.line([(a+7*sign,b+12),(a+20*sign,b+16+aperture)],fill='#e0bb79',width=3)


def steps(pic,side,phase,moving,adult):
    step=PHASES[phase] if moving else PHASES[phase]*.35
    for direction in (-1,1):
        for i in range(4):
            n=1 if i%2==0 else -1
            offset=step*n*direction
            if side:
                hip=(69+i*25,173+5*(direction>0))
                knee=(hip[0]+9,186+direction*9)
                foot=(hip[0]+3+offset*.56,205+direction*5-max(0,offset)//2)
            else:
                hip=(120+direction*(34+i*2),157+i*12)
                knee=(120+direction*(49+i*5),167+i*10)
                foot=(knee[0]+direction*(13+offset*.34),181+i*11-max(0,offset)//3)
            hue='#6b967d' if direction==-1 else '#9ebf93'
            outline_line(pic,[hip,knee,foot],hue,'#3b635b',8 if adult else 7)
            oval(pic,knee,(10,10),BRASS)


def shell(pic,side,rear,adult):
    if side:
        centers=[(79,160),(110,158),(132,153)]
        cap=(145,155)
    else:
        centers=[(121,139),(121,152),(121,167)]
        cap=(121,159 if rear else 173)
    for j,(x,y) in enumerate(centers):
        oval(pic,(x,y),(67-j*2 if adult else 56-j*2,53-j*3),STONE)
        pen=ImageDraw.Draw(pic)
        pen.arc((x-24,y-15,x+22,y+19),193,337,fill='#bec891',width=4)
    x,y=cap
    shape=translated([(-28,-18),(-14,-30),(14,-30),(29,-11),(26,12),(7,26),(-16,22),(-32,4)],x,y)
    shade(pic,shape,*JADE,poly=True)
    if adult:
        seal=translated([(-16,-17),(0,-26),(16,-15),(18,4),(2,13),(-13,4)],x,y)
        shade(pic,seal,*BRASS,poly=True)
        notch=translated([(-8,-12),(0,-18),(9,-12),(10,1),(2,7),(-7,2)],x,y)
        shade(pic,notch,*JADE,poly=True)
    if rear:
        pen=ImageDraw.Draw(pic)
        pen.line([(x-16,y-4),(x-10,y+11),(x+8,y+15),(x+16,y+4)],fill='#527c68',width=4,joint='curve')
        return
    eyes=[x+19] if side else [x-22,x+22]
    eye_y=y-6 if side else y+7
    for ex in eyes:
        oval(pic,(ex,eye_y),(16,16),('#7f5b43','#f3cc75','#5a5545'))
        ImageDraw.Draw(pic).ellipse((ex-2,eye_y-3,ex+2,eye_y+2),fill='#504f47')


def scorpion(model,angle,phase,moving):
    pic=art()
    side=angle=='east'
    back=angle=='north'
    adult=model==40
    tail(pic,side,back,adult,phase,moving)
    steps(pic,side,phase,moving,adult)
    shell(pic,side,back,adult)
    if side:
        wrist(pic,(155,158),1,phase,moving,adult,True)
    else:
        wrist(pic,(89,166 if back else 171),-1,phase,moving,adult,False)
        wrist(pic,(152,166 if back else 171),1,phase,moving,adult,False)
    return pic


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    BASE['build'](HERE,'New mortise scorpion lineage for Pet25021',((25021,),39,40),scorpion,REFERENCES,parser.parse_args().check)
