"""Draw a new four-direction peach deer for the confirmed PetCfg growth family."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw


HERE=Path(__file__).resolve().parent
BASE=runpy.run_path(str(HERE.parent/'spring-native-pet-growth-bamboo-drum-v1/ground.py'))
art,shade,translated,outline_line,oval,eye=(BASE[k] for k in ('art','shade','translated','outline_line','oval','eye'))
REFERENCES={
    'antlerMaterial':'assets/maps/box/pieces/14123-deer-garden-ornament-v2.png',
    'fourFootDrawings':'assets/native-client-world/spring-native-catalog-pets-junior-second-v1/17/walk/contact.png',
}
COAT=('#c79170','#f3c494','#a87560')
CHEST=('#d3b28b','#fff0ce','#b78c72')
JADE=('#679d87','#bad8a6','#638f83')
BARK=('#9c6a4b','#d4ad72','#8d614e')
BLOSSOM=('#ca8385','#ffd4bc','#b37474')
STEPS=(0,11,19,-4,-16,-8)
BODY=(0,-3,-4,0,3,4)


def hoof(pic,x,y,travel,lift,near,adult):
    hue=('#a97761','#d9a67d') if near else ('#916b61','#c49378')
    knee=(x-travel*.26,y-25-lift//2)
    target=(x+travel,y-lift)
    width=12 if adult else 10
    outline_line(pic,[(x,y-44),knee,target],hue[1],hue[0],width)
    oval(pic,(target[0]+3,target[1]),(22 if adult else 19,13),('#805a4f','#b18069','#724f4b'))
    ImageDraw.Draw(pic).line((target[0]+5,target[1],target[0]+4,target[1]+4),fill='#d1a087',width=2)


def antlers(pic,x,y,side,adult,move):
    for sign in (-1,1):
        if side and sign==1:
            tx=x-1
            ty=y-6
        else:
            tx=x+sign*(11 if side else 18)
            ty=y
        elbow=(tx+sign*13,ty-20)
        tip=(tx+sign*16,ty-49 if adult else ty-25)
        outline_line(pic,[(tx,ty),elbow,tip],'#d3a575','#935e4b',8 if adult else 7)
        if adult:
            twig=(elbow[0]+sign*(16+move*.18),elbow[1]-7)
            outline_line(pic,[elbow,twig,(twig[0]+sign*4,twig[1]-14)],'#c98f68','#a67156',6)
            oval(pic,(tip[0]+sign*5,tip[1]+4),(14,12),BLOSSOM)
            oval(pic,twig,(13,10),BLOSSOM)
        else:
            oval(pic,tip,(12,11),BLOSSOM)


def peach_deer(model,angle,phase,moving):
    pic=art()
    side=angle=='east'
    rear=angle=='north'
    adult=model==32
    step=STEPS[phase] if moving else STEPS[phase]*.4
    bob=BODY[phase] if moving else (0,-1,-2,1,2,3)[phase]
    cy=152+bob
    x=109 if side else 120
    px=153 if side else 120
    hy=104+bob
    for sign in (-1,1):
        for index in (0,1):
            if side:
                leg=x+sign*(43 if adult else 34)+(10 if index else -9)
                osc=step*(1 if (sign>0)==bool(index) else -1)
            else:
                leg=x+sign*(24+9*index)
                osc=step*.42*(1 if (sign>0)==bool(index) else -1)
            ground=203-5*(1-index)
            hoof(pic,leg,ground,osc,round(max(0,osc)*.7) if moving else 0,index==1,adult)
    if side or rear:
        tail=(48 if side else 120,cy+1)
        dx=-1 if side else (.5 if step>0 else -.5)
        q=[(tail[0],tail[1]+11),(tail[0]+dx*14,tail[1]-4),
           (tail[0]+dx*21,tail[1]-19+step*.4),(tail[0]+dx*8,tail[1]-14),(tail[0]+dx*2,tail[1]-3)]
        shade(pic,q,*CHEST,poly=True)
    oval(pic,(x,cy),(139 if side and adult else 126 if side else 97,76 if side else 83),COAT)
    if side:
        neck=[(120,cy-10),(139,hy-3),(164,hy+1),(177,hy+36),(165,cy+28),(138,cy+43),(112,cy+27)]
        shade(pic,neck,*CHEST,poly=True)
    elif not rear:
        oval(pic,(120,cy+8),(66,68),CHEST)
    if side or rear:
        for dx,dy,w in ((-28,-11,15),(-39,5,13),(-13,-4,12),(-1,-14,9)):
            index=x+dx if side else x+dx*.66+18
            oval(pic,(index,cy+dy),(w,7),('#e2ba97','#fbe4b8','#d1a781'))
    growth=adult and side
    antlers(pic,px,hy-22,side,adult,step)
    for sign in (-1,1):
        if side and sign>0:
            continue
        anch=(px+sign*26,hy-8)
        ear=[(anch[0],anch[1]+15),(anch[0]+sign*22,anch[1]+9),(anch[0]+sign*27,anch[1]-9+(step*sign)//6),
             (anch[0]+sign*10,anch[1]-8),(anch[0]+sign*7,anch[1])]
        shade(pic,ear,*COAT,poly=True)
        pen=ImageDraw.Draw(pic)
        pen.line([(anch[0]+sign*4,anch[1]+5),(anch[0]+sign*21,anch[1]-4)],fill='#e6a589',width=5)
    oval(pic,(px,hy),(89 if growth else 79,65 if adult else 75),COAT)
    p=ImageDraw.Draw(pic)
    if rear:
        for adj in (-15,0,15):
            p.arc((px+adj-13,hy+8,px+adj+12,hy+24),29,141,fill='#e3b790',width=3)
        p.arc((px-35,hy+29,px+35,hy+49),7,173,fill='#74a58d',width=8)
    else:
        muzzle_x=px+27 if side else px
        oval(pic,(muzzle_x,hy+16),(41,31),CHEST)
        eye_y=hy+1
        for ex in ([px+13] if side else [px-20,px+20]):
            eye(pic,ex,eye_y,'#704c46',phase==3 and not moving)
            oval(pic,(ex,eye_y+17),(15,7),BLOSSOM)
        p.ellipse((muzzle_x-7,hy+11,muzzle_x+6,hy+20),fill='#a16663')
        p.arc((muzzle_x-10,hy+16,muzzle_x+9,hy+29),20,156,fill='#9b6c5c',width=3)
    if adult:
        neck_x=px-12 if side else px
        p.arc((neck_x-28,hy+30,neck_x+29,hy+57),8,177,fill='#689d84',width=8)
        if not rear:
            oval(pic,(neck_x+5,hy+50),(17,21),JADE)
            p.line([(neck_x+1,hy+53),(neck_x+11,hy+55)],fill='#488879',width=3)
    return pic


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    BASE['build'](HERE,'New peach deer lineage for Pet25016, Pet25019 and Pet25025',
                  ((25016,25019,25025),31,32),peach_deer,REFERENCES,cli.parse_args().check)
