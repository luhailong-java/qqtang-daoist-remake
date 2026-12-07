"""Build the fourth forge wing recipe from the installed Dan-feather phoenix poses."""

import argparse
from math import cos, sin, tau
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WING = runpy.run_path(str(HERE.parent / 'spring-native-forge-crane-wing-aura-v1/prepare.py'))
FIT, IO, CODEC, READER, STOCK, FORGE, SHARED = (WING[key] for key in ('FIT','IO','CODEC','READER','STOCK','FORGE','SHARED'))
SOURCE = ROOT / 'assets/native-client-world/ready-v1/manifest.json'
DONOR = 'object/fpack/fpack18_stand.img'
LAYERS = {164:((101,107),'paired','warm'), 165:((97,102),'paired','neutral'),
          174:((76,116),'profile','warm'), 175:((75,122),'profile','neutral')}
PALETTE = {'warm':('#593a0c','#ffe29c',(74,48,12)), 'neutral':('#b8b9b4','#fffefd',(216,218,212))}
COLORS = FORGE['COLORS']
POSES = {'paired':(4,5,6),'profile':(10,9,8)}
BEATS = {'paired':(.10,.11,.23,.56,1.47,1.90,1.64,1.39,.65,.54,.43,.24),
         'profile':(1.51,1.69,1.62,1.54,1.54,1.74,1.27,1.02,.62,.46,.16,.31)}
HUES = {'black':(0,0,0),'white':(255,255,255),'blue':(0,128,255),'red':(255,255,255),
        'green':(0,255,128),'purple':(128,0,255)}
RESAMPLE = Image.Resampling.LANCZOS


def recipe_bindings(client):
    contract = WING['consumers'](client)
    routes = contract['modes'][4]
    for path, recipe in routes.items():
        dye,suffix = recipe['dye'],recipe['suffix']
        expected = (174 if suffix else 164) + int(dye not in ('red','green'))
        tint = (0,128,255) if dye=='green' and not suffix else HUES[dye]
        scale = (-1,1) if suffix=='_left' else (1,1)
        opacity = .9 if dye=='white' or dye=='black' and not suffix else 1
        track = (expected,(f'magic{expected}',0,100,-2 if suffix else 1),
                 (0,) if dye=='black' else (1,),(0,),1,(0,0))
        state = ((0,0,0),scale,0,tint,opacity)
        if (recipe['nativeTrack']!=track or recipe['keys']!=[[0,state],[1200,state]]
                or recipe['drawOrder']!=[1,0]):
            raise ValueError('Fourth wing renderer contract differs: '+path)
    if len(routes)!=18 or {value['nativeTrack'][0] for value in routes.values()}!=LAYERS.keys():
        raise ValueError('Fourth wing six-color/direction coverage differs')
    return {'registration':contract['registration'],'selector':contract['selector'],'form':'wing4','routes':routes}


def donor_art(client):
    source, = (item for item in IO['read'](SOURCE)['items'] if item['nativePath']==DONOR)
    if (source['itemId']!=147 or source['state']!='stand' or source['sha256']==source['sourceSha256']
            or IO['record'](ROOT/source['file'])['sha256']!=source['sha256']):
        raise ValueError('Source phoenix does not match the installed original item')
    if client and IO['digest']((client/DONOR).read_bytes())!=source['sha256']:
        raise ValueError('Target client needs the registered original Dan-feather phoenix')
    selected,proof={},{}
    for index in sorted(set().union(*POSES.values())):
        frame = source['frames'][index]
        if frame['index']!=index or frame['empty']:
            raise ValueError('Original art phase is absent')
        decoded = IO['record'](ROOT/frame['file'])
        lineage = frame['derivedFrom']['fullRegisteredOwnFrame']
        file = ROOT/lineage['file']
        if decoded['sha256']!=frame['sha256'] or IO['record'](file)!=lineage:
            raise ValueError('The phoenix art phase does not match the installed readback')
        with Image.open(file) as full:
            if full.mode!='RGBA':
                raise ValueError('Expected original feather art with true transparent background')
            a=full.getchannel('A')
            cut=a.point([255 if v>=32 else 0 for v in range(256)]).getbbox()
            if cut is None:
                raise ValueError('Original feather phase is empty')
            selected[index]=full.crop(cut)
        proof[index]={'sourceIndex':index,'originalFeather':lineage,'nativeReadback':decoded,'cropLTRB':cut}
    return selected,{'manifest':IO['record'](SOURCE),'nativePath':DONOR,'installedSha256':source['sha256'],'phases':proof}


def shaded(sprite, palette):
    dark, light, _ = PALETTE[palette]
    output=ImageOps.colorize(sprite.convert('L'),dark,light,whitepoint=228)
    output.putalpha(sprite.getchannel('A'))
    return output.convert('RGBa')


def reinforce(source, style, index):
    width,height=source.size
    t=tau*index/12
    # Trailing plumage sits just above the donor movement. The soft layer comes
    # from the same actual pose and preserves the pair's central opening.
    echo=source.copy()
    alpha=echo.getchannel('A').filter(ImageFilter.GaussianBlur(max(1.0,width*.028))).point(
        [round(a*(.26+.08*cos(t))) for a in range(256)])
    color=(206,140,43) if style=='warm' else (242,244,235)
    echo=Image.new('RGBA',(width,height),color)
    echo.putalpha(alpha)
    out=Image.new('RGBA',source.size)
    out.alpha_composite(echo,(round(2*sin(t)),-round(2.3+1.5*cos(t))))
    out.alpha_composite(source,(0,0))
    return out


def alpha_color_table(reference):
    counts=[0]*256
    sums=[[0,0,0] for _ in counts]
    for r,g,b,a in reference.get_flattened_data():
        counts[a]+=1
        rgb=sums[a]
        rgb[0]+=r
        rgb[1]+=g
        rgb[2]+=b
    return [tuple(round(value/max(1,counts[i])) for value in rgb) for i,rgb in enumerate(sums)]


def balance_colors(art, original, style):
    by_alpha=alpha_color_table(original)
    rgba=[]
    for r,g,b,a in art.get_flattened_data():
        if not a:
            rgba.append((0,0,0,0))
            continue
        shape=(r*.30+g*.58+b*.12)/255
        baseline=by_alpha[a]
        if style=='warm':
            grade=tuple(max(0,min(255,round(channel*(.91+.17*shape)))) for channel in baseline)
        else:
            grade=tuple(max(0,min(255,round(channel - (6,6,9)[i]*(1-shape)))) for i,channel in enumerate(baseline))
        rgba.append((*grade,a))
    output=Image.new('RGBA',art.size)
    output.putdata(rgba)
    return output


def render(ident,index,source,feathers):
    _,role,style=LAYERS[ident]
    x0,y0,x1,y1=IO['measure'](source)['32']['bounds']
    aperture=x1-x0,y1-y0
    phase=BEATS[role][index]
    previous=int(phase)
    poses=(POSES[role][previous],POSES[role][min(previous+1,2)])
    tiles=[shaded(feathers[i],style).resize(aperture,RESAMPLE) for i in poses]
    body=Image.blend(*tiles,phase-previous).convert('RGBA')
    canvas=Image.new('RGBA',source.size)
    canvas.alpha_composite(reinforce(body,style,index),(x0,y0))
    fitted=SHARED['fit_opacity'](canvas,source.getchannel('A'),PALETTE[style][2],qi_hand=True)
    return balance_colors(fitted,source,style),{'part':role,'colorRole':style,'poses':poses,'phase':phase,'nativeInset':[x0,y0,x1,y1]}


def palette_means(image):
    samples=list(image.get_flattened_data())
    return {cutoff:[round(sum(channel)/len(channel),3) for channel in zip(*[rgb[:3] for rgb in samples if rgb[3]>=cutoff],strict=True)]
            for cutoff in (8,32,128)}


def reviews(decoded,bindings,check):
    cell_w,cell_h=143,148
    width,height=cell_w*len(COLORS),cell_h*6
    sheet=Image.new('RGB',(width,height),'#223a32')
    sheet.paste('#dfc89d',(0,cell_h*3,width,height))
    draw=ImageDraw.Draw(sheet)
    for row,(suffix,name) in enumerate((('','paired'),('_left','left'),('_right','right'))):
        for col,dye in enumerate(COLORS):
            path=FORGE['DIR']+f'wing4_{dye}{suffix}.eff'
            route=bindings['routes'][path]
            frame,layer=decoded[route['nativeTrack'][0]][2]
            _,(_,scale,_,rgb,opacity)=route['keys'][0]
            colored=layer.convert('RGB').point([round(i*c/255) for c in rgb for i in range(256)])
            colored.putalpha(layer.getchannel('A').point([round(a*opacity) for a in range(256)]))
            xoff,yoff=frame['frameOffset']
            if scale[0]<0:
                colored=ImageOps.mirror(colored)
                xoff=-xoff-colored.width
            for band in (0,3):
                x,y=col*cell_w,(row+band)*cell_h
                sheet.paste(colored,(x+cell_w//2+xoff,y+137+yoff),colored)
                draw.text((x+6,y+7),f'{name} / {dye}',fill='#f5e8c8' if not band else '#28372f')
    timeline=Image.new('RGB',(690,548),'#253c31')
    draw=ImageDraw.Draw(timeline)
    for row,(ident,sequence) in enumerate(decoded.items()):
        for col,index in enumerate((0,3,6,9,11)):
            frame,picture=sequence[index]
            x,y=col*138,row*137
            xoff,yoff=frame['frameOffset']
            timeline.paste(picture,(x+69+xoff,y+128+yoff),picture)
            draw.text((x+5,y+6),f'{ident} / {index*100} ms',fill='#f6e7bc')
    return IO['png_write'](HERE/'native-review.png',sheet,check),IO['png_write'](HERE/'timeline-preview.png',timeline,check)


def build(args):
    routes=recipe_bindings(args.verify_client)
    feathers,source_info=donor_art(args.verify_client)
    base,idx,index_rows=FIT['package'](args.base_data)
    stock,_,original_rows=FIT['package'](STOCK)
    current,original=({SHARED['normalize_path'](row['path']):row for row in rows} for rows in (index_rows,original_rows))
    results,templates,evidence,decoded=[],[],[],{}
    for ident,(canvas,role,style) in LAYERS.items():
        native=f'object/magic/magic{ident:04d}.img'
        row=original[native]
        raw,packed=READER.unpack_resource(stock,row)
        if (current[native]!=row or READER.unpack_resource(base,current[native])!=(raw,packed)
                or args.verify_client and (args.verify_client/native).exists()):
            raise ValueError('Wing four template is already masked or replaced '+native)
        meta,_=CODEC['inspect_native'](raw,metadata_only=True)
        frames=meta['frames']
        if (meta['version']!=65536 or meta['directions']!=1 or tuple(meta['declaredCanvas'])!=canvas
                or len(frames)!=12 or meta['trailingByteLength'] or any(f['pixelMode']!=3 or f['empty'] for f in frames)):
            raise ValueError('Native wing four retained the wrong frame structure '+native)
        reference,painted,details={},{},[]
        for frame in frames:
            index=frame['index']
            reference[index]=CODEC['decode_native_frame'](raw,frame)
            painted[index],placement=render(ident,index,reference[index],feathers)
            details.append(placement)
        binary,_,decoded[ident]=CODEC['replace_frames'](raw,painted)
        encoded,_=CODEC['inspect_native'](binary,metadata_only=True)
        if len(binary)!=len(raw) or IO['framing'](binary,encoded['frames'])!=IO['framing'](raw,frames):
            raise ValueError('Native nonpixel framing changed '+native)
        pngs=[]
        for (frame,art),after,placement in zip(decoded[ident],encoded['frames'],details,strict=True):
            index=frame['index']
            truth=reference[index]
            alpha=art.getchannel('A')
            if (alpha.histogram()!=truth.getchannel('A').histogram() or IO['measure'](art)!=IO['measure'](truth)
                    or frame['encodedPixelSha256']==after['encodedPixelSha256']):
                raise ValueError(f'Native wing coverage changed {ident}/{index}')
            before,palette=palette_means(truth),palette_means(art)
            if any(abs(a-b)>10 for level in before for a,b in zip(before[level],palette[level],strict=True)):
                raise ValueError(f'Wing layer lost its native color signature {ident}/{index}')
            file=IO['png_write'](HERE/'frames'/str(ident)/f'{index:02d}.png',art,args.check)
            placement.update(index=index, art=file, size=art.size,nativeOffset=frame['frameOffset'],
                             a8andA32=IO['measure'](art),alphaHistogram=alpha.histogram(),
                             sourceRgbByOpacity=before,readbackRgbByOpacity=palette)
            pngs.append({'index':index,**file})
        if len({p['sha256'] for p in pngs})!=12:
            raise ValueError('Wing four needs twelve independent frames per layer')
        props={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
        file=IO['write'](HERE/Path(native).name,binary,args.check)
        results.append({**props,**file,'frames':pngs})
        templates.append({**props,'sourcePackageEntry':row,'sourceCompressedSha256':packed,'metadata':meta})
        evidence.append({'nativePath':native,'part':role,'colorRole':style,'frames':details})
    color,timeline=reviews(decoded,routes,args.check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'binding':routes,'ownedFeathers':source_info,
                    'resources':evidence,'review':color,'timeline':timeline},args.check)
    folder=HERE/args.overlay
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](base)},'sourceIndex':{'sha256':IO['digest'](idx)},'items':templates}
    pin=IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest=folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Fourth native forge wing plumage effects',
                    'sourceContract':pin,'items':results},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Four dedicated fourth-wing images, 48 unique frames and 18 native recipes verified.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('forge-wing4-fixture-v1','forge-wing4-live-v1'),default='forge-wing4-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    build(parser.parse_args())
