"""Draw the copper-tide crab's two ground-level growth stages for Pet25032."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw


HERE=Path(__file__).resolve().parent
BASE=runpy.run_path(str(HERE/'stage.py'))
art,shade,outline_line,translated,oval,eye=(BASE[k] for k in ('art','shade','outline_line','translated','oval','eye'))
REFERENCES={
    'shellAndTwinPincers':'assets/characters/motion-generated/transformations/avatar-54-jade-shell-crab/qa/walk-single-direction-keys-v1-ivory.jpg',
    'copperBodyAndJadePivots':'assets/creatures/spring-native-clockwork-mouse-role107-v1/foot-contact.png',
}
COPPER=('#a96e54','#f6bf80','#8d6656')
RUST=('#a76355','#edaf83','#854b43')
JADE=('#5d9e8b','#c0d7a6','#568477')
GOLD=('#a98259','#e4c08d','#876951')
SAND=('#d1a685','#ffedc6','#bc9782')
STEP=(0,10,18,-4,-15,-8)
BOB=(0,-2,-4,0,4,5)


def walking_legs(p,y,distance,moving,side,narrow,adult):
    offset=STEP[distance] if moving else STEP[distance]*.3
    for sign in (-1,1):
        for j in range(4):
            s=1 if (j+sign)%2 else -1
            root_x=120+sign*(26+5*j if not side else 22+6*j)
            knuckle_x=120+sign*(52+8*j if not narrow else 35+6*j)
            knuckle_y=y+6+j*10+(sign*4 if side else 0)
            toe=(knuckle_x+sign*(13+offset*s*.52),knuckle_y+15-max(0,offset*s)*.38)
            outline_line(p,[(root_x,y+5+j*7),(knuckle_x,knuckle_y),toe],'#d5a77b','#95684d',9 if adult else 7)
            oval(p,(knuckle_x,knuckle_y),(11,11),JADE)
            oval(p,toe,(12,8),RUST)


def pincer(p,sign,x,y,phase,adult,far=False):
    swing=STEP[phase]
    span=22 if adult else 17
    port=(x+sign*span,y+7+sign*swing*.43)
    wrist=(x+sign*span*.65,y+10)
    outline_line(p,[(x,y+27),wrist,port],'#d29468','#8f644c',13 if adult else 10)
    oval(p,wrist,(18 if adult else 14,17),GOLD)
    oval(p,port,(39 if adult else 34,38),RUST)
    px,py=port
    q=(-1 if far else 1)*(swing*.33)
    points0=[(px-9*sign,py-7),(px-7*sign,py-29-q),(px+7*sign,py-45-q),
             (px+12*sign,py-25-q),(px+6*sign,py-10)]
    points1=[(px+10*sign,py-2),(px+19*sign,py-17+q),(px+26*sign,py-26+q),
             (px+26*sign,py-10+q),(px+17*sign,py+9)]
    shade(p,points0,*COPPER,poly=True)
    shade(p,points1,*COPPER,poly=True)
    pen=ImageDraw.Draw(p)
    pen.line([(px-2*sign,py-16-q),(px+5*sign,py-34-q)],fill='#f4c79b',width=4)
    pen.arc((px-13,py-12,px+13,py+14),23,153,fill='#dcaa80',width=3)
    if adult:
        oval(p,(px,py+9),(18,17),JADE)


def tide_tools(p,y,phase,side,narrow):
    swivel=STEP[phase]*.48
    # Each original instrument pivots away from the shell at its own rhythm.
    for sign in (-1,1):
        ox=120+sign*(29 if narrow else 41)
        middle=(ox+sign*11,y-31)
        cap=(ox+sign*(18+swivel*.32),y-72+swivel*sign)
        outline_line(p,[(ox,y),middle,cap],'#cfaa7a','#806c54',11)
        oval(p,middle,(19,19),JADE)
        x,top=cap
        if (side and sign<0) or sign==-1:
            fan=[(x-10,top+4),(x-23,top-17),(x-11,top-29),(x+8,top-24),(x+18,top-9),(x+11,top+7)]
            shade(p,fan,*JADE,poly=True)
            ImageDraw.Draw(p).arc((x-14,top-21,x+9,top+3),7,251,fill='#e5d5a4',width=4)
        else:
            oval(p,(x,top-7),(38,32),GOLD)
            oval(p,(x,top-7),(27,21),SAND)
            ImageDraw.Draw(p).line([(x-3,top-1),(x+10,top-14)],fill='#a17f56',width=3)


def crab(model,angle,phase,moving,size):
    p=art()
    side=angle=='east'
    back=angle=='north'
    adult=model==54
    narrow=size[0]<size[1]*.77
    y=151+BOB[phase]
    walking_legs(p,y,phase,moving,side,narrow,adult)
    if adult:
        tide_tools(p,y-27,phase,side,narrow)
    if side or narrow:
        pincer(p,-1,72 if not narrow else 85,y-4,phase,adult,True)
    oval(p,(120,y+5),(124 if not narrow else 104,80 if adult else 86),COPPER)
    shell=[(61,y+9),(59,y-10),(76,y-36),(103,y-46),(139,y-44),(159,y-31),(181,y-9),
           (177,y+17),(156,y+26),(90,y+26)]
    shade(p,shell,*RUST,poly=True)
    fine=ImageDraw.Draw(p)
    fine.arc((79,y-31,162,y+15),193,348,fill='#f3c196',width=5)
    if adult:
        lap=[(91,y-18),(119,y-33),(152,y-17),(158,y+12),(122,y+27),(89,y+11)]
        shade(p,lap,*GOLD,poly=True)
        oval(p,(122,y-2),(36,27),JADE)
        fine.arc((112,y-9,134,y+7),6,309,fill='#d3e0b0',width=4)
    elif not back:
        oval(p,(121,y+13),(77,36),SAND)
        fine.arc((108,y+13,134,y+30),19,155,fill='#905648',width=4)
    for sign in (-1,1):
        if back or (side and sign<0):
            continue
        base_x=121+sign*(29 if not narrow else 20)
        tip=(base_x+sign*5,y-44+sign*BOB[phase])
        outline_line(p,[(base_x,y-26),tip],'#d3a47b','#93674f',9)
        oval(p,tip,(29,26),GOLD)
        eye(p,tip[0],tip[1],'#755248',False)
    if not side and not narrow:
        pincer(p,-1,74,y-2,phase,adult)
    pincer(p,1,162 if not narrow else 154,y-2,phase,adult)
    return p


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    BASE['build'](HERE,'New copper-tide crab stages for Pet25032',(25032,53,54),REFERENCES,crab,cli.parse_args().check)
