"""Draw the surrounding robe and feather cape as independent native-scale garment layers."""

from pathlib import Path
import runpy

from PIL import ImageOps


_PAINT = runpy.run_path(str(Path(__file__).resolve().parent.parent /
                            'spring-native-frog-and-twin-lantern-rovers-v1/prepare.py'))
Canvas = _PAINT['Canvas']
GOLD = '#bf8c46'
HIGHLIGHT = '#f4d294'
DEEP_GOLD = '#68462e'
BLACK_GREEN = '#193a32'
IVORY = '#fff1c2'
SWAY = (0, -1.6, -2.6, 0, 1.1, 2.3)


def branch(canvas, x, span, spread, phase, side=False):
    def mesh(points):
        return tuple((x + spread*u, 2.5 + span*v + phase*(1-v)) for u,v in points)

    canvas.line(mesh(((.75,1),(.40,.88),(.17,.66),(.08,.42),(.23,.23),(.68,.04))),
                BLACK_GREEN,5)
    canvas.line(mesh(((.75,1),(.40,.88),(.17,.66),(.08,.42),(.23,.23),(.68,.04))),
                '#9f753f',2.35)
    canvas.line(mesh(((.66,.91),(.35,.78),(.15,.53),(.16,.33),(.44,.14))),
                '#e6b45f',1.15)
    growth = ((.14,.41,-.34,.15),(.18,.54,.83,.23),(.23,.67,-.64,.39),(.35,.80,.88,.49),
              (.46,.86,-.41,.61),(.59,.93,.90,.68),(.28,.27,.85,.02))
    if side:
        growth += ((.13,.47,-.58,.25),(.27,.73,.98,.39))
    for ix,(u,v,tip_u,tip_v) in enumerate(growth):
        dx, dy = tip_u-u, tip_v-v
        blade = ((u,v),(u+dx*.16-.11,v+dy*.15), (u+dx*.43-.13,v+dy*.42-.025),
                 (tip_u,tip_v),(u+dx*.78+.13,v+dy*.75+.055),
                 (u+dx*.38+.19,v+dy*.39+.074),(u+dx*.05+.12,v+dy*.12+.022))
        canvas.polygon(mesh(blade), ('#287150','#36905b','#24654b')[ix%3],BLACK_GREEN,1.2)
        canvas.line(mesh(((u,v),(u+dx*.34,v+dy*.38),(u+dx*.73,v+dy*.75),
                          (tip_u,tip_v))),('#91b969','#6ca66c','#acd483')[ix%3],1.0)
        canvas.line(mesh(((u+dx*.33,v+dy*.38),(u+dx*.56+.09,v+dy*.62+.045))),
                    '#55a374',.65)
    for u,v in ((.25,.39),(.33,.63),(.50,.83)):
        px,py=mesh(((u,v),))[0]
        blossom(canvas,px,py,2.8)


def blossom(canvas,x,y,r):
    oval = canvas.oval
    oval((x-r,y-r,x+r,y+r), GOLD,DEEP_GOLD,.9)
    for dx,dy in ((-.33,0),(.28,-.20),(.1,.29)):
        oval((x+r*(dx-.37),y+r*(dy-.39),x+r*(dx+.38),y+r*(dy+.36)),IVORY)
    oval((x-.63,y-.55,x+.63,y+.55),'#e0a959')


def brocade(direction,beat):
    c = Canvas()
    oval, poly, line = c.oval, c.polygon,c.line
    swing=SWAY[beat]
    if direction in (0,2):
        branch(c,32,47,44,swing,side=True)
        branch(c,35,46,28,swing*.45)
        poly(((11,47),(27,43),(51,43),(69,42),(78,38),(91,42),(85,48),(89,55),
              (95+swing,61),(74+swing,63),(48,62),(24,62),(31,56),(16,52)),
             '#2c5b51',BLACK_GREEN,1.35)
        poly(((20,49),(32,45),(54,46),(70,43),(83,43),(79,48),(65,50),(50,47),
              (44,53),(34,54)), '#479769',GOLD,1.05)
        poly(((50,47),(62,52),(64,61),(47,62),(39+swing,60),(46,54)),
             '#1a635a',DEEP_GOLD,1.2)
        poly(((63,52),(75,49),(81,52),(86+swing,60),(71+swing,61)),
             '#42987b',GOLD,1.15)
        line(((39+swing,60),(49,59),(57,58),(62,58),(69,60),(84+swing,61)),HIGHLIGHT,1.3)
        line(((40,51),(45,52),(50,54),(54,54),(58,53)),HIGHLIGHT,1.1)
        blossom(c,74+swing*.8,55,3.2)
        blossom(c,58,47,2.7)
    else:
        branch(c,16 if direction==3 else 18,46,24,swing)
        branch(c,88 if direction==3 else 86,46,-24,swing*.7)
        poly(((4,49),(17,44),(30,44),(38,46),(51,51),(67,46),(76,44),(87,44),
              (100,49),(90,52),(83+swing,61),(65+swing,63),(54,62),(43,63),
              (21+swing,61),(15,53)), '#24584e',BLACK_GREEN,1.4)
        poly(((12,49),(24,46),(37,46),(46,51),(37,54),(30,53),(25,50),(15,51)),
             '#45886a',GOLD,1.05)
        poly(((92,49),(80,46),(67,46),(58,51),(67,54),(74,53),(79,50),(89,51)),
             '#45886a',GOLD,1.05)
        if direction == 3:
            poly(((39,49),(51,55),(62,49),(72,54),(80+swing,61),(64+swing,62),
                  (52,59),(39,62),(22+swing,61),(31,54)), '#22806e',GOLD,1.15)
            line(((43,49),(51,54),(59,49)),IVORY,1.25)
            oval((47,54,56,59),GOLD,DEEP_GOLD,1)
            oval((49,55,54,58),'#81b98b',IVORY,.5)
            for x in (33,70):
                blossom(c,x+swing*.7,57,3.2)
            line(((51,59),(50+swing,62)),HIGHLIGHT,1.25)
        else:
            poly(((25,52),(37,49),(52,51),(67,49),(79,52),(80+swing,61),
                  (65,62),(52,61),(40,62),(24+swing,61)), '#284f47',GOLD,1.05)
            line(((29,60),(35,57),(40,57),(47,60),(51,58),(54,59),(61,57),
                  (67,57),(74,60)),HIGHLIGHT,1.45)
            blossom(c,51,55,3.1)
    return ImageOps.mirror(c.image) if direction == 2 else c.image


def feather(direction,beat):
    c=Canvas()
    oval,poly,line=c.oval,c.polygon,c.line
    swing=SWAY[beat]
    ink='#1d282b'
    black='#2f3b3e'
    slate='#49595b'
    silver='#6c7d77'
    wine='#805444'
    if direction in (0,2):
        poly(((2,10),(17,10),(31,6),(51,4),(72,5),(87,10),(83,17),(69,28),
              (74,39),(83+swing,48),(95+swing,53),(92+swing,57),(75+swing,56),
              (70+swing,59),(61+swing,57),(55+swing,63),(42,62),(36+swing,57),
              (26+swing,59),(20+swing,55),(8+swing,56),(16,47),(18,35),(21,26),
              (17,19)), black,ink,1.6)
        poly(((4,10),(17,13),(32,11),(53,7),(72,7),(83,11),(77,17),(61,18),
              (46,25),(31,22),(21,18)),wine,DEEP_GOLD,1.25)
        line(((7,10),(20,12),(32,10),(53,6),(73,6),(84,10)),HIGHLIGHT,1.05)
        poly(((28,23),(44,20),(53,24),(50,38),(47,46),(42+swing,57),
              (35+swing,53),(27+swing,54),(31,44),(31,36)),slate,None)
        poly(((49,25),(62,22),(67,31),(65,40),(71+swing,54),(65+swing,55),
              (58+swing,54),(55,45),(54,39)),slate,None)
        for x,width in ((24,9),(38,10),(52,8),(66,10),(77,9)):
            line(((x,36),(x+3,43),(x+width+swing,53),(x+width+5+swing,55)),silver,.85)
        line(((10+swing,54),(18+swing,53),(25+swing,57),(36+swing,55),(43,60),
              (53+swing,61),(60+swing,55),(69+swing,57),(75+swing,54),(91+swing,55)),
             GOLD,1.6)
        oval((49,19,56,25),'#5f967d',HIGHLIGHT,.9)
    else:
        if direction==3:
            shoulder=((0,13),(13,10),(23,7),(32,10),(41,17),(51,28),(62,17),(72,10),
                      (81,7),(91,11),(103,13))
            middle=((89,23),(72,25),(53,34),(35,27),(14,23))
        else:
            shoulder=((0,13),(14,11),(23,6),(32,2),(52,4),(73,2),(83,6),(91,11),(103,13))
            middle=((86,26),(70,23),(52,25),(32,23),(19,26))
        hem=((101,27),(97,36),(89+swing,36),(94+swing,47),(97+swing,53),(91+swing,56),
             (81+swing,54),(74+swing,59),(64+swing,55),(61+swing,63),(53,62),
             (43+swing,63),(40+swing,57),(31+swing,59),(24+swing,54),(14+swing,57),
             (9+swing,54),(14+swing,48),(17,37),(8,38),(3,32))
        poly((*shoulder,*hem),black,ink,1.5)
        poly((*shoulder,*middle),wine,DEEP_GOLD,1.1)
        line(shoulder,HIGHLIGHT,1.5)
        poly(((15,22),(31,22),(43,31),(53,36),(64,30),(74,22),(88,22),(83,30),
              (76,30),(68,38),(54,40),(38,38),(29,31),(20,30)),slate,ink,1)
        for x,d in ((18,-8),(32,-4),(43,-2),(53,0),(64,2),(75,5),(90,8)):
            y=32 if direction==3 else 27
            line(((x,y),(x+d*.27,y+11),(x+d*.62+swing,y+19),
                  (x+d+swing*.7,y+24)),silver,.94)
            line(((x+d*.4,swing*.2+y+16),(x+d+swing*.7,y+24)),ink,1.05)
        line(((11+swing,54),(21+swing,52),(29+swing,57),(40+swing,55),(44+swing,60),
              (53,61),(60+swing,61),(64+swing,54),(74+swing,57),(80+swing,52),
              (92+swing,54)),GOLD,1.65)
        if direction==3:
            line(((42,31),(52,34),(62,31)),GOLD,1.25)
            oval((47,32,57,39),'#498868',HIGHLIGHT,1.35)
            oval((49,33,55,36),'#80b18a',IVORY,.55)
            line(((52,39),(51+swing,44)),HIGHLIGHT,.9)
            oval((50+swing,42,53+swing,45),IVORY)
        else:
            line(((27,19),(44,18),(53,20),(61,18),(78,19)),GOLD,1.3)
            line(((37,47),(44,46),(49,49),(54,48),(58,49),(65,46),(70,47)),
                 '#78827a',.9)
    return ImageOps.mirror(c.image) if direction == 2 else c.image
