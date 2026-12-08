"""Install eight original festival weapons and charms in their native back-attachment banks."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent/'spring-native-npack-sheathed-festival-blades-v1/prepare.py'))
FOLDED, FIT, HELD, MASK = (BASE[key] for key in ('FOLDED','FIT','HELD','MASK'))
SPLIT = FOLDED['separate']
ITEMS = (198,459,2285,2383,2527,3774,3998,4702)
GROUPS = {item:(sheet,row) for sheet,items in (('a',ITEMS[:4]),('b',ITEMS[4:]))
          for row,item in enumerate(items)}
SWEEP_PALETTES = {
    2285:((143,189,82),(250,212,115)),
    2383:((62,183,158),(181,246,236)),
    2527:((122,177,66),(255,202,80)),
    4702:((168,75,214),(254,184,239)),
}


def split_row(strip, item):
    alpha = strip.getchannel('A')
    if item == 3998 and alpha.getextrema() == (0,254):
        # This generated full-opacity row stops one quantization step below the others.
        strip = strip.copy()
        strip.putalpha(alpha.point(lambda value: 255 if value==254 else value))
    return SPLIT(strip,item)


def authored(entry, icons):
    views, record = BASE['authored'](entry,icons)
    if entry['itemId'] == 198:
        # The south drawing points upward. Set the hilt on the shoulder side for the native turn.
        views[3] = ImageOps.flip(views[3])
        record['southMountCorrection'] = 'vertical flip to put the hilt at the high shoulder mount'
    return views,record


def sweep_haze(item, original, footprint, phase, peak):
    colors = SWEEP_PALETTES[item]
    _,top,_,bottom = footprint.getbbox()
    field = Image.new('RGBA',original.size)
    pen = ImageDraw.Draw(field)
    for y,band in enumerate(HELD['row_spans'](footprint)):
        if band is None:
            continue
        left,right = band
        center = (left+right)/2
        length = (y-top)/max(1,bottom-top)
        for x in range(left,right):
            fringe = abs(x-center)*2/max(1,right-left)
            sparkle = (5*x+11*y+17*phase)%43
            alpha = round(peak-45*fringe-43*length+(20 if sparkle in (6,7) else 0))
            color = colors[sparkle in (6,7) or fringe<.38 and length<.47]
            pen.point((x,y),fill=(*color,max(0,min(255,alpha))))
    return BASE['onto_mount'](field.filter(ImageFilter.GaussianBlur(.65)),original)


def separated_sweep(cel, original, row, item, phase, rules):
    masks = [MASK(original,level) for level in FIT['THRESHOLDS']]
    window = masks[0].getbbox()
    shape = FOLDED['PROFILES']['principal_angle']
    turn = round((shape(MASK(cel,32))-shape(masks[1])+90)%180-90)
    haze = [(peak,sweep_haze(item,original,masks[0],phase,peak)) for peak in (145,169,189)]
    best = None
    for angle in dict.fromkeys((0,turn,turn-10,turn+10,turn-22,turn+22,-18,18)):
        rotated = FIT['transform'](cel,angle,False)
        for scale, axes in ((.94,(1,1)),(1,(1,1)),(1,(.86,1)),(1,(1,.91)),(.90,(.97,1))):
            blade = FIT['pose_window'](rotated,original.size,window,3.4,(0,0),scale,axes)
            if blade is None:
                continue
            for peak,trails in haze:
                painted = trails.copy()
                painted.alpha_composite(blade)
                for candidate,bounded in ((painted,False),(BASE['onto_mount'](painted,original),True)):
                    score = FIT['evaluate'](candidate,masks,rules,row['pixelMode'])
                    if score is not None:
                        objective = score-.066*bounded-.0012*abs(angle)-.00032*(peak-145)
                        if best is None or objective>best[0]:
                            best = objective,score,candidate,{'mount':'rigid painted weapon over separate motion light',
                                   'nativeWindow':window,'angle':angle,'scale':scale,'axes':axes,
                                   'effectAlpha':peak,'boundedEffect':bounded}
    if best is None or best[1] < .40:
        return None
    _,score,picture,evidence = best
    return picture,{**evidence,'silhouetteScore':round(score,4)}


def fit_relic(views, original, row, item, direction, phase, rules, cache):
    cel = views[direction]
    try:
        result = FOLDED['fit'](cel,original,row,item,direction,phase,rules,cache)
        if item in SWEEP_PALETTES and result[1]['mount'] != 'independent painted view':
            separate = separated_sweep(cel,original,row,item,phase,rules)
            if separate is not None:
                return separate
        return result
    except ValueError as why:
        original_error = why

    if item in SWEEP_PALETTES:
        separate = separated_sweep(cel,original,row,item,phase,rules)
        if separate is not None:
            return separate

    masks = [MASK(original,level) for level in FIT['THRESHOLDS']]
    window = masks[0].getbbox()
    mode = row['pixelMode']
    shape = FOLDED['PROFILES']['principal_angle']
    turn = round((shape(MASK(cel,32))-shape(masks[0])+90)%180-90)
    best = None
    for axis in ('column','row'):
        for angle in dict.fromkeys((turn,turn-12,turn+12,turn-23,turn+23,0,-9,9)):
            for scale in (.67,.78,.89,1.01,1.14):
                art = HELD['contoured_art'](cel,original,angle,False,axis,False,scale)
                for picture,bounded in ((art,False),(BASE['onto_mount'](art,original),True)):
                    score = FIT['evaluate'](picture,masks,rules,mode)
                    if score is not None and (best is None or score-.02*bounded > best[0]):
                        best = score-.02*bounded,score,picture,{'mount':'painted profile follows its action window',
                                'nativeWindow':window,'axis':axis,'angle':angle,'scale':scale,'bounded':bounded}
                if best is not None and best[1] >= .57:
                    break
    if best is None or best[1] < .40:
        raise original_error
    _,score,picture,evidence = best
    return picture,{**evidence,'silhouetteScore':round(score,4)}


def build(snapshot, check):
    FOLDED['separate'] = split_row
    BASE['authored'].__globals__.update(HERE=HERE,GROUPS=GROUPS,GEOMETRY={4702:([100,100],(4,24),8)},
                                      fit_blade=fit_relic)
    implementation = FOLDED['build']
    implementation.__globals__.update(HERE=HERE,ITEMS=ITEMS,FLEXIBLE=frozenset(ITEMS),
                                      authored=authored,render=BASE['render'],
                                      phase_contact=BASE['phase_contact'],__doc__=__doc__)
    return implementation(snapshot,check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    output = build(args.from_readback,args.check)
    if not output[3]:
        raise SystemExit('No verified polearm or charm was written')
    if args.fixture:
        BASE['WORLD']['exercise'](*output,args.check)
