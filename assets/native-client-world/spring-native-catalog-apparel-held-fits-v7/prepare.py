"""Fit original ceremonial mounts and armor as independent torso and side pieces."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
CRAFT = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-held-fits-v5/prepare.py'))
BASE, GARMENT, FIT = CRAFT['BASE'], CRAFT['GARMENT'], CRAFT['FIT']
RESAMPLE, TRIM, CROP = CRAFT['RESAMPLE'], CRAFT['TRIM'], CRAFT['CROP']
ISLANDS, POLYGON, STEPS = CRAFT['ISLANDS'], CRAFT['shape'], CRAFT['STRIDES']
PAINT_REAR = FIT['PAINT_REAR']


def authored_body(art, ident):
    # The mount or attached ornament is placed separately. A shoe or pedestal
    # in the inventory rendering never becomes part of the active torso cel.
    if ident == 1740:
        return CROP(art, .16, .98, .23, 1)
    if ident == 3943:
        return CROP(art, .22, .99, 0, .76)
    return CROP(art, .22, 1, .27, 1)


def rear_cloth(art, ident, formal):
    return PAINT_REAR(authored_body(art, ident), ident, formal)


def crest(size, direction, sway, profile):
    art = Image.new('RGBA', (size[0]*4,size[1]*4))
    draw = ImageDraw.Draw(art)
    if direction in (0,2):
        plume = ((.013,.08),(.034,.14),(.079,.32),(.134,.45),(.22,.54),(.34,.59),(.39,.67),
                 (.32,.72),(.24,.70),(.147,.61),(.082,.51),(.033,.34))
        shapes = (plume,tuple((1-x,y) for x,y in plume))
    else:
        plume = ((.027,.015),(.064,.09),(.062,.23),(.067,.34),(.116,.47),(.189,.56),(.255,.63),
                 (.222,.71),(.143,.66),(.09,.57),(.04,.43),(.016,.27))
        flip = direction == 1
        shapes = (tuple((1-x if flip else x,y) for x,y in plume),)
    for strand in shapes:
        strand = tuple(((x-.5)*profile+.5,y+sway*.22) for x,y in strand)
        p = POLYGON(draw,strand,art.size,'#b57e40','#77503b',3)
        draw.line(p[:7],fill='#f5d195',width=6,joint='curve')
        draw.line(p[4:9],fill='#e5aa5b',width=4,joint='curve')
        tip = p[6]
        draw.ellipse((tip[0]-6,tip[1]-6,tip[0]+6,tip[1]+6),fill='#83b995',outline='#e4ba79',width=3)
    return art.resize(size,RESAMPLE)


def ruby_ornament(size,direction,sway,profile):
    art = Image.new('RGBA',(size[0]*4,size[1]*4))
    draw = ImageDraw.Draw(art)
    # The ceremonial stem holds a red leaf ornament and a small folded silk tie.
    # Both are painted in the outfit palette and move separately from the armor.
    near = direction in (0,2)
    leaf = ((.975,.008),(.985,.091),(.940,.176),(.897,.246),(.933,.330),(.895,.424),(.846,.508),
            (.773,.578),(.730,.630),(.657,.657),(.605,.583),(.616,.499),(.642,.397),(.692,.318),
            (.750,.234),(.835,.139),(.913,.064))
    if near:
        leaf = tuple((x,min(.72,y*.89+.018)) for x,y in leaf)
    else:
        sweep = .76 + (profile-.94)*1.7
        leaf = tuple((.78+(x-.78)*sweep,min(.75,y*(1.04+(1-profile)*.70))) for x,y in leaf)
    flip = direction in (1,2)
    leaf = tuple((1-x if flip else x,y+sway*.19) for x,y in leaf)
    points = POLYGON(draw,leaf,art.size,'#a94437','#7a422f',4)
    draw.line(points[:9],fill='#e3865a',width=6,joint='curve')
    draw.line((points[2],points[4],points[6],points[8]),fill='#ffbd72',width=4,joint='curve')
    socket = points[8]
    anchor_x = round(art.width*(.46 if near else .58))
    if flip:
        anchor_x = art.width-anchor_x
    anchor = (anchor_x,round(art.height*profile))
    draw.line((socket,anchor),fill='#5d4038',width=11,joint='curve')
    draw.line((socket,anchor),fill='#c18b51',width=5,joint='curve')
    draw.ellipse((socket[0]-8,socket[1]-6,socket[0]+8,socket[1]+7),fill='#f0bd72',outline='#7b4f3b',width=3)
    return art.resize(size,RESAMPLE)


def place_body(body,stock,region,lean,scale,item):
    x0,y0,x1,y1 = region
    sample = stock.crop(region)
    sections = ISLANDS(sample,96)
    if not sections:
        return Image.new('RGBA',stock.size)
    core = sections[0][1]
    torso = FIT['FIT'](body,sample.crop(core),lean,scale,item)
    out = Image.new('RGBA',stock.size)
    out.alpha_composite(torso,(x0+core[0],y0+core[1]))
    return out


def body_region(ident,direction,size,split):
    w,h = size
    if ident == 1740:
        if direction in (0,2):
            return round(w*.28),0,round(w*.75),h
        return round(w*.06),round(h*split),round(w*.94),h
    if ident == 3943:
        if direction in (0,3):
            right = .49 if direction == 0 else .65
            return 0,round(h*split),round(w*right),h
        left = .51 if direction == 2 else .35
        return round(w*left),round(h*split),w,h
    return 0,round(h*split),w,h


def mount_arch(art,stock,direction,lean,scale, ybottom):
    w,h = stock.size
    right = direction in (0,3)
    cut = round(w*(.47 if right else .52))
    x0,x1 = (cut,w) if right else (0,cut)
    y1 = round(h*ybottom)
    source = CROP(art,0,.82,0,.39)
    if right:
        source = ImageOps.mirror(source)
    return place_body(source,stock,(x0,0,x1,y1),lean,scale,4126)


def fit_parts(ident, art, body, stock, direction, lean, scale):
    candidates = [FIT['FIT'](body,stock,lean,scale,ident)]
    if ident == 1740:
        cuts = (.37,.43,.49)
    elif ident == 3943:
        cuts = (.55,.59,.64) if direction in (0,2) else (.63,.67,.71,.74)
    else:
        cuts = (.36,.44,.52)
    for cut in cuts:
        torso = place_body(body,stock,body_region(ident,direction,stock.size,cut),lean,scale,ident)
        for span in (.88, .95, 1):
            if ident == 1740:
                piece = crest(stock.size,direction,lean,span)
            elif ident == 3943:
                piece = ruby_ornament(stock.size,direction,lean,span)
                width,height = stock.size
                if direction in (1,3):
                    break_y = round(height*.68)
                    top = TRIM(piece.crop((0,0,width,break_y)))
                    shaped = place_body(top,stock,(0,0,width,break_y),lean*.2,scale,ident)
                    shaped.alpha_composite(piece.crop((0,break_y,width,height)),(0,break_y))
                    shaped.alpha_composite(torso)
                    candidates.append(shaped)
            else:
                piece = mount_arch(art,stock,direction,lean,scale,span*.75)
            piece.alpha_composite(torso)
            candidates.append(piece)
    # The RGB565 assets use the same opacity quantization as their fixed source.
    # BGRA carries unquantized alpha, so evaluate exactly what its decoder reads.
    reference = [FIT['MOTION']['alpha_mask'](stock,t) for t in (32,128)]
    if ident == 1740:
        return max(candidates,key=lambda image: FIT['MOTION']['silhouette_score'](reference,image))
    winner = FIT['best_overlap'](stock,candidates)
    return FIT['last_fit'](winner,stock)


def slots(ident,meta,stock,atlas,action):
    stride, canonical, mirrors = GARMENT['find_slot_aliases'](meta,stock)
    art = atlas[3]
    front = authored_body(art,ident)
    side = CROP(front,0,1,.03,.89)
    views = (side,atlas[1],ImageOps.mirror(side),front)
    output, evidence = {},{}
    for index,source in enumerate(canonical):
        if index != source:
            output[index] = output[source]
            evidence[index] = {'repeatOf':source}
        elif index in mirrors:
            output[index] = ImageOps.mirror(output[mirrors[index]])
            evidence[index] = {'mirrorOf':mirrors[index]}
        else:
            direction,beat = divmod(index,stride)
            sway = STEPS[beat] * (.57 if action=='stand' else 1)
            scale = (1,.979,1.036,.96,1.027,.981)[beat]
            output[index] = fit_parts(ident,art,views[direction],stock[index],direction,sway,scale)
            evidence[index] = {'cel':direction,'lean':sway,'verticalChange':scale}
    return output,canonical,mirrors,evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    BASE['encode'].__globals__['GARMENT']['slot_art'] = slots
    build = BASE['build']
    build.__globals__['rear_jersey'] = rear_cloth
    output = build(args.check,True,True,args.from_readback,custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*output,args.check)


if __name__ == '__main__':
    main()
