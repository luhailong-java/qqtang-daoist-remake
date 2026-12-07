"""Export the original ice robot and six sparse native fragment phases."""

import argparse
from math import sqrt
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPORT = runpy.run_path(str(HERE.parent/'spring-native-rail-and-season-breaks-v1/prepare.py'))
PROP, UTIL, CODEC, READER, MAP, FIT = (EXPORT[key] for key in ('PROP','UTIL','CODEC','READER','MAP','FIT'))
MASTER = HERE/'ice-kit-master.png'
STANDING_PATH = 'object/mapelem/box/elem100_stand.img'
ELEMENT_ID = 14100
STANDING = HERE.parent/'spring-native-transparent-props-wave-v3/transparent-props-overlay-v1/manifest.json'
CELLS = ('body','teal','milky','cobalt')
# Identities 0-3 trace four edges within each documented native aperture.
# Subsequent entries are smaller interior particles that disappear as they fall.
PARTICLES = (
    ('teal','left',1.8,-19), ('milky','right',1.4,20), ('milky','top',1.1,-12),
    ('cobalt','bottom',1.0,22), ('teal','center',2.3,29), ('cobalt','center',1.5,-18),
    ('milky','center',.8,33), ('teal','center',.7,-29), ('cobalt','center',.5,14),
)
CENTERS = (
    ((.12,.32),(.91,.23),(.61,.09),(.36,.96),(.47,.54),(.75,.74),(.20,.74),(.29,.16),(.55,.83)),
    ((.10,.35),(.92,.27),(.56,.10),(.35,.95),(.46,.57),(.74,.76),(.22,.70)),
    ((.10,.45),(.93,.30),(.51,.11),(.34,.95),(.47,.62),(.74,.75)),
    ((.08,.53),(.95,.37),(.48,.10),(.33,.95),(.47,.67),(.74,.79)),
    ((.06,.59),(.96,.42),(.46,.11),(.31,.93),(.53,.72)),
    ((.05,.64),(.96,.44),(.44,.10),(.29,.93)),
)


def catalog_opening(client):
    item, = [row for row in UTIL['read'](STANDING)['items'] if MAP['key'](row['nativePath'])==STANDING_PATH]
    frame, = [row for row in item['frames'] if row['index']==0]
    asset = {'file':frame['file'],'sha256':frame['sha256']}
    if UTIL['record'](ROOT/frame['file'])!=asset or item['sha256']==item['sourceSha256']:
        raise ValueError('Approved original ice robot standing layer differs')
    if client:
        data,_,packed=UTIL['package'](client/'data')
        entry,=[row for row in packed if MAP['key'](row['path'])==STANDING_PATH]
        raw,_=READER.unpack_resource(data,entry)
        if (client/STANDING_PATH).exists() or UTIL['digest'](raw)!=item['sha256']:
            raise ValueError('Actual box stand art differs from approved original provenance')
        metadata,_=CODEC['inspect_native'](raw,metadata_only=True)
        rendered=CODEC['decode_native_frame'](raw,metadata['frames'][0])
        with Image.open(ROOT/frame['file']) as verified:
            if (rendered.size,rendered.mode,rendered.tobytes())!=(verified.size,verified.mode,verified.tobytes()):
                raise ValueError('Actual box stand raster differs from its committed readback')
    return {'installedManifest':UTIL['record'](STANDING),'nativePath':item['nativePath'],
            'nativePayloadSha256':item['sha256'],'ownedStandingFrame':asset}


def alpha_tile(master, region):
    cell=master.crop(region)
    alpha=cell.getchannel('A')
    tight=alpha.point(lambda value:255 if value>=48 else 0).getbbox()
    if not tight or min(tight[0],tight[1],cell.width-tight[2],cell.height-tight[3])<4:
        raise ValueError('An original fragment is absent or touches its crop margin')
    piece=cell.crop(tight)
    return piece, tight


def cells():
    proof=UTIL['read'](MASTER.with_suffix('.png.generation.json'))
    if UTIL['record'](MASTER)['sha256']!=proof['sha256']:
        raise ValueError('The clean painted kit differs from its receipt')
    with Image.open(MASTER) as file:
        if file.mode!='RGBA' or file.getchannel('A').getextrema()[0]!=0:
            raise ValueError('The ice kit requires completely transparent gutters')
        image=file.copy()
    width,height=image.size
    result={}
    for index,key in enumerate(CELLS):
        row,column=divmod(index,2)
        bounds=(column*width//2,row*height//2,(column+1)*width//2,(row+1)*height//2)
        piece,crop=alpha_tile(image,bounds)
        result[key]=(piece,{'atlasCell':bounds,'cropInCell':crop})
    return result


def registered_patch(piece, count, angle, *, preferred_size=None):
    if angle:
        piece=piece.rotate(angle,Image.Resampling.BICUBIC,expand=True)
        area=piece.getchannel('A').point(lambda value:255 if value>=48 else 0).getbbox()
        piece=piece.crop(area)
    aspect=max(.42,min(2.4,piece.width/piece.height))
    # The target area determines size; the painter's shape and color determine
    # occupancy order. No original raster or mask enters this operation.
    width,height=preferred_size or (max(2,round(sqrt(count*aspect/.61))),
                                    max(2,round(sqrt(count/aspect/.61))))
    if width*height<count:
        raise ValueError('Painted fragment target is too small for its aggregate count')
    art=piece.convert('RGBa').resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
    alpha=art.getchannel('A')
    spread=alpha.filter(ImageFilter.GaussianBlur(.75))
    def order(pos):
        return (-alpha.getpixel(pos)*(256+spread.getpixel(pos)),pos)
    points=sorted(((x,y) for y in range(height) for x in range(width)),key=order)
    output=Image.new('RGBA',art.size)
    for point in points[:count]:
        paint=art.getpixel(point)
        output.putpixel(point,(*paint[:3],max(112,paint[3])))
    return output.crop(output.getbbox())


def partition(total, weights):
    shares=[total*weight/sum(weights) for weight in weights]
    counts=[int(amount) for amount in shares]
    priority=sorted(range(len(weights)),key=lambda i:(counts[i]-shares[i],i))
    for i in priority[:total-sum(counts)]:
        counts[i]+=1
    return counts


def mark_positions(art, index, baseline):
    wanted8,wanted32=MAP['coverage'](baseline.getchannel('A'))
    if wanted8!=wanted32 or wanted8['box']!=[0,0,baseline.width,baseline.height]:
        raise ValueError('The requested native fragment aperture or alpha tiers changed')
    points=CENTERS[index-1]
    counts=partition(wanted32['pixels'],[PARTICLES[i][2] for i in range(len(points))])
    target=Image.new('RGBA',baseline.size)
    assembled=[]
    for i,((cx,cy),count) in enumerate(zip(points,counts,strict=True)):
        color,edge,_,initial=PARTICLES[i]
        chip,region=art[color]
        angle=initial+(index-1)*(7 if i%2 else -8)
        paint=registered_patch(chip,count,angle)
        x=max(0,min(target.width-paint.width,round(cx*target.width-paint.width/2)))
        y=max(0,min(target.height-paint.height,round(cy*target.height-paint.height/2)))
        if edge=='left':
            x=0
        elif edge=='right':
            x=target.width-paint.width
        elif edge=='top':
            y=0
        elif edge=='bottom':
            y=target.height-paint.height
        target.alpha_composite(paint,(x,y))
        assembled.append({'fragment':color,'nativePlacement':[x,y,paint.width,paint.height],
                          'rotationDegrees':angle,'targetCount':count,**region})
    encoded=target.getchannel('A').point(FIT['COMMON']['ALPHA_LUT'])
    measured=MAP['coverage'](encoded)
    if measured!=[wanted8,wanted32]:
        raise ValueError(f'Frame {index} fragment occupancy differs: {measured}; wanted {wanted8}; '
                         f'{[row["nativePlacement"] for row in assembled]}')
    return target,{'source':UTIL['record'](MASTER),'fragments':assembled}


def first_frost(art, baseline, opening):
    expected=MAP['coverage'](baseline.getchannel('A'))
    if expected[0]!=expected[1]:
        raise ValueError('Unexpected tier split in the initial ice robot')
    rectangle=expected[1]['box']
    width,height=baseline.size
    if rectangle!=[0,0,width,height]:
        raise ValueError('The initial ice robot frame has an unexpected inset')
    chip_count=(25,28,26)
    crack=registered_patch(art['body'][0],expected[1]['pixels']-sum(chip_count),0,
                           preferred_size=(width-4,height-13))
    picture=Image.new('RGBA',baseline.size)
    base=(max(0,(width-crack.width)//2),height-crack.height)
    placements={'crackedRobot':[base[0],base[1],crack.width,crack.height]}
    picture.alpha_composite(crack,base)
    pieces=[]
    for region,count in zip(('teal','milky','cobalt'),chip_count,strict=True):
        piece=registered_patch(art[region][0],count,0)
        if region=='teal':
            point=(width//3,0)
        elif region=='milky':
            point=(0,height//5)
        else:
            point=(width-piece.width,height//5-2)
        pieces.append({'fragment':region,'nativePlacement':[point[0],point[1],piece.width,piece.height],
                       'targetCount':count,**art[region][1]})
        picture.alpha_composite(piece,point)
    actual=MAP['coverage'](picture.getchannel('A').point(FIT['COMMON']['ALPHA_LUT']))
    if actual!=expected:
        raise ValueError(f'The fracture opener did not match its aggregate visible pixels: {actual}')
    return picture,{'source':UTIL['record'](MASTER),**placements,'crackedAtlasCell':art['body'][1],
                    'looseChips':pieces,'approvedStandingContinuity':opening}


def contact(items,check):
    # Fit the seven native readback frames into a clear two-row review sheet.
    scene=Image.new('RGB',(708,284),'#26413a')
    pen=ImageDraw.Draw(scene)
    for i,frame in enumerate(items[0]['frames']):
        with Image.open(ROOT/frame['file']) as raw:
            view=raw.copy()
        view.thumbnail((142,108))
        column,row=i%4,i//4
        x,y=column*177,row*142
        scene.paste(view,(x+(177-view.width)//2,y+122-view.height),view)
        pen.text((x+9,y+8),f'14100 / {i+1}',fill='#f0e1b6')
    UTIL['write_png'](HERE/'native-review.png',scene,check)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-client-maps',type=Path)
    parser.add_argument('--base-data',type=Path,default=UTIL['ORIGINAL'])
    parser.add_argument('--overlay',choices=('ice-box-fixture-v1','ice-box-live-v1'),default='ice-box-fixture-v1')
    args=parser.parse_args()
    opening=catalog_opening(args.verify_client_maps)
    art=cells()
    def fit(ident,index,source,baseline):
        if ident!=ELEMENT_ID:
            raise ValueError('Only the actor-approved ice box may use these fragments')
        return first_frost(art,baseline,opening) if index==0 else mark_positions(art,index,baseline)
    # The shared pipeline validates exact native metadata and re-reads every encoded position.
    scope={ELEMENT_ID:[('ice-kit',0,0)]*7}
    items,sources=EXPORT['build'](args.check,args.verify_client_maps,directory=HERE,atlases={'ice-kit':(2,2)},
                                  track_tiles=scope,alternate_fit=fit)
    if len(items)!=1 or len(items[0]['frames'])!=7:
        raise ValueError('The expected ice box break sequence has seven visible native frames')
    contact(items,args.check)
    manifest,contract=PROP['overlay'](HERE/args.overlay,args.base_data,items,sources,args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified the original ice robot fractured body and six crystal dispersal positions.')


if __name__=='__main__':
    main()
