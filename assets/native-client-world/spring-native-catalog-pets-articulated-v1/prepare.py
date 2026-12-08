"""Build four-angle pet body poses with hinged legs and flight membranes."""

import argparse
from math import sin, tau
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-pets-next-v1/prepare.py'))
IO, CODEC, WORLD, FIRST, AUDIT = (BASE[k] for k in ('IO', 'CODEC', 'WORLD', 'FIRST', 'AUDIT'))
ICON_MANIFEST = ROOT / 'assets/native-client-ui/extra-icons-v1/manifest.json'
ACTIONS = ('stand', 'walk')
DIRECTIONS = ('east', 'north', 'west', 'south')
MODELS = (26, 77, 78)
BOX = (240, 254)
BIRD_ANGLE = 'assets/characters/spring-native-cloud-duck-walk-v1/walk-master.png'


def art():
    return Image.new('RGBA', BOX)


def trim(pic):
    bounds = pic.getchannel('A').getbbox()
    if not bounds:
        raise ValueError('An original art layer has no visible pixels')
    return pic.crop(bounds)


def original(source):
    with Image.open(WORLD['verified'](source)) as opened:
        im = opened.convert('RGBA')
    im.putalpha(im.getchannel('A').point(lambda a: max(0, (a-15)*255//240)))
    return trim(im)


def part(source, border):
    alpha = Image.new('L', source.size)
    polygon = [(round(x*source.width), round(y*source.height)) for x, y in border]
    ImageDraw.Draw(alpha).polygon(polygon, fill=255)
    masked = source.copy()
    masked.putalpha(ImageChops.multiply(source.getchannel('A'), alpha.filter(ImageFilter.GaussianBlur(.85))))
    return trim(masked)


def sized(im, width, height):
    return im.convert('RGBa').resize((round(width), round(height)), Image.Resampling.LANCZOS).convert('RGBA')


def place(o, layer, center, size, tilt=0):
    im = sized(layer, *size)
    if tilt:
        im = im.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)
    o.alpha_composite(im, (round(center[0]-im.width/2), round(center[1]-im.height/2)))


def shade(pic, coords, dark, light, outline, *, poly=False):
    dark, light = ImageColor.getrgb(dark), ImageColor.getrgb(light)
    opacity = Image.new('L', BOX)
    mask = ImageDraw.Draw(opacity)
    if poly:
        mask.polygon(coords, fill=255)
        mask.line(coords + [coords[0]], fill=255, width=3, joint='curve')
    else:
        mask.ellipse(coords, fill=255)
    x0, y0, x1, y1 = opacity.getbbox()
    layer = art()
    colors = layer.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            u, v = (x-x0)/(x1-x0), (y-y0)/(y1-y0)
            h = max(0, 1-((u-.35)**2*2.8+(v-.28)**2*2.65))
            colors[x, y] = tuple(round(a+(b-a)*h) for a, b in zip(dark, light, strict=True))+(255,)
    layer.putalpha(opacity)
    pic.alpha_composite(layer)
    pen = ImageDraw.Draw(pic)
    if poly:
        pen.line(coords+[coords[0]], fill=outline, width=3, joint='curve')
    else:
        pen.ellipse(coords, outline=outline, width=3)


def outline_line(pic, line, color, dark, width):
    pen = ImageDraw.Draw(pic)
    pen.line(line, fill=dark, width=width+4, joint='curve')
    pen.line(line, fill=color, width=width, joint='curve')
    for x, y in line[1:]:
        radius = max(2, width//2)
        pen.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)


def translated(points, dx, dy):
    return [(x+dx,y+dy) for x,y in points]


def bird_parts(src):
    return {
        'front': part(src, [(-.02,-.02),(1.02,-.02),(1.02,.82),(.74,.875),(.28,.875),(-.02,.82)]),
        'crown': part(src, [(.08,-.02),(.89,-.02),(.86,.15),(.51,.203),(.13,.15)]),
        'eye': part(src, [(.59,.291),(.91,.282),(.93,.394),(.80,.45),(.63,.426),(.585,.373)]),
        'wing': part(src, [(.73,.54),(.84,.53),(.98,.685),(1.02,.799),(.88,.843),(.72,.81),(.72,.70)]),
    }


def bird_leg(out, x, y, stride, lift, facing, far):
    shades = ('#9b5831','#593525') if far else ('#efa94a','#7f4929')
    dx = round(stride)
    foot = (x+dx, y-round(lift))
    knee = (x-round(dx*.23), y-22-round(lift*.22))
    outline_line(out, [(x,y-35),knee,foot], *shades, 6)
    toes = ((16,-1),(12,5),(-7,5)) if facing == 'east' else ((-10,5),(0,7),(10,4))
    for tx, ty in toes:
        outline_line(out, [foot,(foot[0]+tx,foot[1]+ty)], *shades, 4)


def bird(bank, angle, phase, moving):
    out = art()
    step = (0, .75, 1, 0, -.75, -1)[phase] if moving else 0
    lifts = (0, 10, 18, 0, 12, 19)
    lift = lifts[phase] if moving else 0
    bob = (0,-3,-5,0,3,5)[phase] if moving else 0
    side = angle == 'east'
    for i, sign in enumerate((-1,1)):
        if side:
            x = 96 if i == 0 else 119
            y = 229 if i == 0 else 235
            speed = 23
        else:
            x = 109+sign*24
            y = 235
            speed = 9
        far = (i==0) if side else (moving and step*sign<0)
        bird_leg(out,x,y,step*sign*speed,lift if step*sign>0 else 0,angle,far)
    if angle == 'south':
        place(out, bank['front'], (109,119+bob), (152,202), -step*2)
        return out

    tail_color = '#873e39'
    if side:
        shade(out, translated([(91,170),(44,142),(40,165),(55,184),(84,194)],0,bob),
              '#9a3938','#db7c63',tail_color,poly=True)
        shade(out, (69,132+bob,147,211+bob), '#c47d69','#f9d9a3', '#9d594a')
        place(out,bank['wing'],(84,166+bob),(49,61),18+step*6)
        shade(out, translated([(103,81),(139,88),(141,110),(136,132),(132,140),(137,153),
                               (121,172),(99,174),(83,161),(102,145),(110,123)],0,bob),
              '#be7464','#f4c5a0','#a35d4d',poly=True)
        shade(out, (85,45+bob,166,133+bob), '#d09172','#ffe6b9', '#9f5a49')
        place(out,bank['crown'],(115,53+bob),(94,63),15-step*6)
        shade(out,translated([(155,78),(177,78),(199,85),(222,104),(225,114),(195,109),(169,110),(153,105)],0,bob),
              '#c8762b','#ffd976','#915026',poly=True)
        ImageDraw.Draw(out).line(translated([(155,101),(181,101),(199,108),(221,112)],0,bob), fill='#9f501e', width=3)
        place(out,bank['eye'],(145,88+bob),(44,32),4)
        pen = ImageDraw.Draw(out)
        pen.arc((99,97+bob,135,124+bob),69,167,fill='#ebb48a',width=4)
        pen.arc((104,118+bob,135,141+bob),47,143,fill='#d89872',width=3)
        pen.arc((99,137+bob,133,159+bob),54,129,fill='#e8aa81',width=3)
    else:
        shade(out, (61,130+bob,158,211+bob), '#bc7463','#f4c09b', '#9a534b')
        for i, (x,y) in enumerate(((71,159),(87,172),(109,183),(131,172),(146,160))):
            shade(out, translated([(x-9,y-7),(x+8,y-4),(x+6,y+26),(x,y+30),(x-9,y+15)],0,bob),
                  '#a74c48','#ed9779','#864448',poly=True)
        place(out,bank['wing'],(65,165+bob),(35,58),25)
        place(out,ImageOps.mirror(bank['wing']),(153,165+bob),(35,58),-25)
        shade(out, (68,58+bob,150,145+bob), '#c78571','#ffe1b9','#9b5b4e')
        place(out, ImageOps.mirror(bank['crown']), (109,58+bob), (88,68), -step*4)
        pen = ImageDraw.Draw(out)
        pen.arc((83,97+bob,136,135+bob),20,165,fill='#e6aa84',width=4)
        pen.arc((81,109+bob,132,143+bob),38,133,fill='#c88770',width=3)
        pen.line(translated([(90,120),(100,126),(107,124),(118,127),(134,119)],0,bob),fill='#ebbb90',width=3,joint='curve')
    return out

BAT_ANGLE = 'assets/native-client-world/spring-native-night-bat-wings-v1/wing-atlas.png'


def bat_parts(src, model):
    if model == 77:
        face = [(.50,-.03),(.66,.17),(.74,.39),(.69,.76),(.62,1.02),(.38,1.02),(.31,.76),(.26,.39),(.34,.17)]
        wing = [(-.02,.32),(.20,.28),(.27,.30),(.32,.57),(.37,.78),(.35,.93),(.13,1.02),(-.02,.93)]
        eye = [(.514,.48),(.659,.43),(.681,.681),(.635,.754),(.518,.72)]
        gem = [(.41,.03),(.50,-.02),(.58,.02),(.62,.258),(.516,.35),(.408,.219)]
        jaw = [(.39,.80),(.62,.80),(.62,1.01),(.39,1.01)]
    else:
        face = [(.24,.02),(.52,-.03),(.76,.09),(.86,.43),(.80,.59),(.75,.75),(.69,.96),(.35,.96),(.22,.77),(.17,.40)]
        wing = [(-.02,.42),(.15,.38),(.23,.43),(.26,.60),(.33,.75),(.38,.94),(.08,1.02),(-.02,1.01)]
        eye = [(.515,.359),(.711,.348),(.772,.511),(.737,.612),(.596,.629),(.521,.541)]
        gem = [(.48,-.01),(.75,-.01),(.86,.22),(.76,.407),(.61,.255),(.47,.135)]
        jaw = [(.37,.686),(.66,.691),(.67,.926),(.38,.926)]
    return {key: part(src, outline) for key, outline in
            {'face': face, 'wing': wing, 'eye': eye, 'gem': gem, 'jaw': jaw}.items()}


def membrane(out, wing, root, length, angle, facing):
    """Rotate each membrane from its shoulder while length changes with foreshortening."""
    breadth = length*.72
    w, h = round(length), round(breadth)
    im = sized(wing,w,h)
    if facing > 0:
        im = ImageOps.mirror(im)
    hinge_x = w-6 if facing < 0 else 6
    pivot = (w, h)
    work = Image.new('RGBA',(2*w,2*h))
    work.alpha_composite(im,(pivot[0]-hinge_x,pivot[1]-round(h*.56)))
    work = work.rotate(angle*facing, resample=Image.Resampling.BICUBIC,center=pivot)
    out.alpha_composite(work,(round(root[0]-pivot[0]),round(root[1]-pivot[1])))


def bat(bank, model, angle, phase, moving):
    out = art()
    tilt = (-6, 25, 59, 10, -26, -48)[phase]
    if not moving:
        tilt = round(tilt*.87)
    heave = (0,-7,-10,-2,6,4)[phase]
    if moving:
        heave -= 5
    width = (94,85,71,90,85,78)[phase]
    if model == 78:
        width *= 1.05
    y = 100+heave
    if angle == 'east':
        # The farther shoulder opens in the upper contour while the visible
        # wing folds down and behind the cheek.
        membrane(out,bank['wing'],(119,y+12),width*.52,tilt-14,1)
        membrane(out,bank['wing'],(120,y+26),width*.96,tilt,-1)
    else:
        slope = tilt if angle == 'south' else tilt+3
        membrane(out,bank['wing'],(92,y+20),width,slope,-1)
        membrane(out,bank['wing'],(148,y+20),width,slope,1)
    if angle == 'south':
        shape = (93,135) if model == 77 else (112,119)
        place(out,bank['face'],(120,y+7),shape, 2*sin(phase*tau/6))
        return out

    silver = model == 78
    dark = '#9d918f' if silver else '#b7a08a'
    light = '#f0ece3' if silver else '#fff1ca'
    edge = '#72626b' if silver else '#80664c'
    if angle == 'east':
        shade(out,(113,y+26,174,y+67),dark,light,edge)
        place(out,bank['jaw'],(148,y+46),(41,35),-19)
        shade(out,(94,y-48,171,y+42),dark,light,edge)
        shade(out,translated([(143,-11),(167,-3),(180,12),(169,29),(144,30),(136,18)],0,y),dark,light,edge,poly=True)
        place(out,bank['eye'],(156,y+5),(34,34) if silver else (37,47),-17)
        place(out,bank['gem'],(144,y-34),(39,40),-27)
        ImageDraw.Draw(out).line([(172,y+15),(177,y+18),(174,y+22)],fill=edge,width=4)
    else:
        shade(out,(96,y+25,145,y+56),dark,light,edge)
        shade(out,(76,y-47,164,y+40),dark,light,edge)
        pen = ImageDraw.Draw(out)
        seam = '#bcb0a4' if silver else '#d0b89b'
        pen.arc((96,y-35,145,y+32),70,255,fill=seam,width=3)
        for i in range(2 if silver else 3):
            pen.arc((100+i*10,y+36,116+i*10,y+53),18,145,fill=seam,width=3)
        placed = (145,y-38) if silver else (122,y-41)
        place(out,ImageOps.mirror(bank['gem']),placed,(28,27),11 if silver else 0)
    return out


def primary_bbox(stock):
    return stock.getchannel('A').point(lambda a: 255 if a >= 136 else 0).getbbox()


def native_pose(im, stock, fly):
    bounds = primary_bbox(stock)
    if not bounds:
        raise ValueError('Native source plane lacks a solid model')
    x, y, r, b = bounds
    w, h = r-x, b-y
    layer = trim(im)
    # Use each native body window to preserve the engine's displayed rise,
    # wing fold and contact positions. The separate shadow follows the ground.
    layer = sized(layer,w,h)
    render = Image.new('RGBA',stock.size)
    if fly:
        depth = stock.height-b
        if depth >= 4:
            render = FIRST['shadow'](stock.size,max(9,round(stock.width*.72)),min(12,depth))
    render.alpha_composite(layer,(x,y))
    a = render.getchannel('A')
    if a.getextrema()[0] != 0 or a.getextrema()[1] < 244:
        raise ValueError('Pet picture lacks a transparent margin or fully visible body')
    return render


def render_bank(raw, model, native, action, paint, check):
    before,_ = CODEC['inspect_native'](raw,metadata_only=True)
    version, mode = (65536,3) if model == 26 else (65537,8)
    if (before['frameCount'],before['directions'],before['declaredCanvas'],before['version'],
        before['trailingByteLength']) != (24,4,[100,100],version,0):
        raise ValueError(f'{native}: unexpected fixed envelope')
    if any(f['empty'] or f['pixelMode']!=mode for f in before['frames']):
        raise ValueError(f'{native}: unsupported native pixel mode')
    source = [CODEC['decode_native_frame'](raw,f) for f in before['frames']]
    order = FIRST['aliases'](source)
    cels = {}
    for i, stock in enumerate(source):
        direction, phase = divmod(i,6)
        if order[i] < i:
            cels[i] = cels[order[i]]
            continue
        if direction == 2 and stock.size == source[i-12].size and ImageOps.mirror(source[i-12]).tobytes() == stock.tobytes():
            cels[i] = ImageOps.mirror(cels[i-12])
            continue
        angle = DIRECTIONS[direction]
        artist = bank_artist(model,paint,angle,phase,action=='walk')
        if angle == 'west':
            artist = ImageOps.mirror(artist)
        cels[i] = native_pose(artist,stock,model != 26)

    binary,after,frames = CODEC['replace_frames'](raw,cels)
    if FIRST['aliases']([image for _,image in frames]) != order:
        raise ValueError(f'{native}: changed native alias positions')
    if IO['framing'](raw,before['frames']) != IO['framing'](binary,after['frames']):
        raise ValueError(f'{native}: changed native nonpixel framing')

    folder = HERE/str(model)/action
    contact = Image.new('RGB',(6*112,4*115),'#344d3e')
    labels = ImageDraw.Draw(contact)
    outputs, appearances = [], []
    for i,(f,image) in enumerate(frames):
        old, new = primary_bbox(source[i]),primary_bbox(image)
        if not new or any(lo<lim for lo,lim in zip(new[:2],old[:2],strict=True)) or any(hi>lim for hi,lim in zip(new[2:],old[2:],strict=True)):
            raise ValueError(f'{native} position {i} exceeds native body bounds {old} with {new}')
        if source[i].tobytes()==image.tobytes() or image.getchannel('A').getextrema()[0] !=0:
            raise ValueError(f'{native} position {i} still has stock art or lacks transparency')
        pane = Image.new('RGBA',(100,100),'#466755')
        pane.alpha_composite(image,tuple(f['frameOffset']))
        x,y = i%6*112,i//6*115
        contact.paste(pane,(x+4,y+13))
        labels.text((x+5,y+2),f'{model} {DIRECTIONS[i//6]} {i:02}',fill='#fff2da')
        outputs.append({'index':i,**IO['png_write'](folder/f'{i:02}.png',image,check)})
        appearances.append({'index':i,'direction':DIRECTIONS[i//6],'repeatOf':order[i],
                            'sourceSolidBounds':old,'solidBounds':new,'alphaExtrema':image.getchannel('A').getextrema()})
    pin = {'nativePath': native,'sourceSha256': IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    route = {**pin,**IO['write'](folder/Path(native).name,binary,check),'frames':outputs,
             'contact':IO['png_write'](folder/'contact.png',contact,check)}
    return route,{**pin,'metadata':before},{'nativePath':native,'slots':appearances}


def bank_artist(model, paint, angle, phase, moving):
    direction = 'east' if angle == 'west' else angle
    if model == 26:
        return bird(paint,direction,phase,moving)
    return bat(paint,model,direction,phase,moving)


def build(check):
    indexed = {
        int(item['nativePath'].split('/pet')[-1].removesuffix('.img')): item['frames'][0]['derivedFrom']
        for item in IO['read'](ICON_MANIFEST)['items'] if item['nativePath'].startswith('res/uiRes/icon/pet/pet')
    }
    items, contracts, art_records, raw_files = [], [], [], {}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        inputs = AUDIT['audited_inputs'](archive)
        known = AUDIT['levels'](inputs['config/PetCfg.ini'])
        selected = {k:v for k,v in known.items() if set(v.values()) & set(MODELS)}
        rows = {r['modelId']:r for r in AUDIT['world_records'](archive,selected,{})}
        for model in MODELS:
            own = indexed[model]
            if model == 26:
                paint = bird_parts(original(own['paintedCell']))
                angle_ref = IO['record'](ROOT/BIRD_ANGLE)
            else:
                paint = bat_parts(original(own['paintedCell']),model)
                angle_ref = IO['record'](ROOT/BAT_ANGLE)
            views = []
            for action,row in zip(ACTIONS,rows[model]['paths'],strict=True):
                native = f'object/pet/pet{model}_{action}.img'
                if row['nativePath'] != native or tuple(row['sourceSha256ByLane']) != ('loose',):
                    raise ValueError(f'{native}: native model lookup is shadowed or out of order')
                raw = archive.read(AUDIT['PREFIX']+native)
                route,policy,geometry=render_bank(raw,model,native,action,paint,check)
                items.append(route)
                contracts.append(policy)
                views.append(geometry)
                raw_files[native]=raw
            art_records.append({
                'modelId':model,'originalParts':own['paintedCell'],'originalProvenance':own['provenance'],
                'angleReference':angle_ref,'banks':views,
                'registeredTypeLevels':{t:{lvl:n for lvl,n in lvls.items() if n==model}
                                        for t,lvls in selected.items() if model in lvls.values()}})
    overlay = HERE/'overlay'
    registry = IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    src = IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],
        'items':contracts},check)
    art_evidence = IO['json_write'](overlay/'art-evidence.json',{'schemaVersion':1,'items':art_records,'fixedInputs':AUDIT['PINS']},check)
    manifest = overlay/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':src,
        'artEvidence':art_evidence,'items':items},check)
    WORLD['exercise'](manifest,record,raw_files,items,check)
    print(f'{len(items)} native assets and {sum(len(row["frames"]) for row in items)} frame positions')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
