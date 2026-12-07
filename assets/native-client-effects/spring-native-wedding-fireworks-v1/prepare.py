"""Paint the native wedding shell fireworks in the two existing shared image banks."""

import argparse
import ast
from io import BytesIO
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import runpy
from struct import iter_unpack
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = runpy.run_path(str(HERE.parent/'spring-native-qi-and-scythe-v1/prepare.py'))
FIT, IO, CODEC, READER, STOCK, PREFIX = (COMMON[key] for key in ('FIT','IO','CODEC','READER','STOCK','PREFIX'))
UI = runpy.run_path(str(ROOT/'assets/native-client-ui/spring-native-shop-vnet-tab-v1/prepare.py'))
ARCHIVE = FIT['ARCHIVE']
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
UI_PATH = 'res/uiRes/uiMain.pyc'
REGISTRATION = 'effect/lihua2.eff'
TRACKS = {187: ('heart', 80, '3cda9544b8d582df44d059d9da38745d838e37deeee4d97752551e8551a4c946'),
          186: ('flower',100, '016f310f1322748e2f87f1d5441a29290b8b8ac9cf8ccf505cb386e7b909f00f')}
CONSUMERS = {
    'lihua1.eff': (186,), 'lihua2.eff': (187,186), 'lihua3.eff': (186,186), 'lihua4.eff': (186,),
    'lihua5.eff': (186,186,187), 'lihua6.eff': (186,186,187,186), 'qiulihua.eff': (186,), 'xinlihua.eff': (187,),
}
ART = ('assets/items/icons/20063-heart-fireworks.png', 'assets/effects/spring-cloudfire-burst-v1/02-peak.png')
ART_SHA = ('1aa0ed62a94a7cf7a9ffb09e99c19fcae2351164fe539a4f7b19aaea0b12bd8f',
           '0856d16f3877ead625c1829cdfe1c07a6719957f328e1ad87aa9c917198ae6bd')
WARM = (255,177,76)
PEARL = (255,243,194)
ROSE = (255,112,167)
JADE = (122,228,197)
LILAC = (180,142,255)
AZURE = (141,209,255)
FLOWER_CUES = ((1,-8,-203,PEARL,29,15),(2,-46,-187,WARM,52,21),(4,34,-208,ROSE,55,22),
               (5,-57,-248,AZURE,53,19),(6,58,-143,JADE,57,20),(8,26,-273,LILAC,48,17),
               (10,-39,-123,WARM,51,18))


def need(ok, message):
    if not ok:
        raise ValueError(message)


def rows(items):
    return {COMMON['normalize_path'](row['path']):row for row in items}


def path_for(ident):
    return f'object/magic/magic{ident:04d}.img'


def wedding_route(raw):
    node = UI['CONST']['decode'](raw)[0]
    bindings = dict(UI['instructions'](node))
    need(bindings[638] == (100,b'effect\\lihua2.eff') and bindings[641] == (90,b'weddingEffectFile'),
         'The native wedding effect variable no longer points at lihua2.eff')
    consumer = '?.UI.children.weddingOverDlg.children.confirm.OnClick'
    action = dict(UI['code_nodes'](node))[consumer]
    entry = dict(UI['instructions'](action))
    need([entry[i] for i in (13,16,19)] == [(116,b'SetWeddingEffect'),(116,b'weddingEffectFile'),(131,1)],
         'The native wedding confirmation no longer plays the registered effect')
    return {'handler':consumer,'path':REGISTRATION,'assignmentBytecodeSha256':IO['digest'](node['bytecode'][638:644]),
            'playBytecodeSha256':IO['digest'](action['bytecode'][13:22])}


def descriptors(zip_file):
    consumers = {}
    for member in zip_file.namelist():
        path = member.removeprefix(PREFIX)
        if path == member or not path.casefold().endswith(('.eff','.eft')):
            continue
        raw = zip_file.read(member)
        if b'magic186' not in raw.lower() and b'magic187' not in raw.lower():
            continue
        version, tracks, paint_order = ast.literal_eval(raw.decode('ascii'))
        bound = [(index,h,keys) for index,(h,keys) in enumerate(tracks) if h[0] in TRACKS]
        name = Path(path).name.lower()
        need(path.startswith('effect/') and version == 9 and name in CONSUMERS and
             tuple(h[0] for _,h,_ in bound) == CONSUMERS[name], f'Unexpected shared firework descriptor {path}')
        entries = []
        for index,head,keys in bound:
            ident = head[0]
            interval = TRACKS[ident][1] if path == REGISTRATION else 100
            need(head[1][:3] == (f'magic{ident}',0,interval), f'Native firework frame interval changed at {path}')
            need(len(keys) == 2 and all(key[1][1][0] == key[1][1][1] and
                 key[1][3:] == ((255,255,255),1) for key in keys), f'Native firework composition changed at {path}')
            entries.append({'trackIndex':index,'imageId':ident,'intervalMs':head[1][2],'keys':keys})
        consumers[path] = {'sha256':IO['digest'](raw),'version':version, 'declaredPaintOrder':paint_order,'tracks':entries}
    need({Path(name).name.lower() for name in consumers} == CONSUMERS.keys(), 'Native firework shared-consumer set changed')
    primary = consumers[REGISTRATION]
    need(primary['declaredPaintOrder'] == [1,0] and
         [[key[0] for key in t['keys']] for t in primary['tracks']] == [[0,2240],[0,2800]],
         'The two native wedding tracks changed timing or composition order')
    return consumers


def artwork():
    # The existing stationery icons supply the painted gold plum and curled ember motifs.
    cutouts = []
    for index,name in enumerate(ART):
        path = ROOT/name
        record = IO['record'](path)
        need(record['sha256'] == ART_SHA[index], f'The project painting changed: {name}')
        with Image.open(path) as png:
            image = png.convert('RGBA')
        tile = image.crop((151,134,206,190) if index == 0 else (86,90,179,176))
        pixels = []
        for r,g,b,a in iter_unpack('4B',tile.tobytes()):
            mask = a if r>120 and g>92 and g*100>r*54 else 0
            pixels.append((r,g,b,mask))
        tile.putdata(pixels)
        box = tile.getchannel('A').getbbox()
        need(box is not None and box[2]>box[0]+7 and box[3]>box[1]+7, f'Original motif disappeared: {name}')
        cutouts.append((tile.crop(box), record))
    return cutouts


def mix(left, right, fraction):
    return tuple(round(a+(b-a)*fraction) for a,b in zip(left,right,strict=True))


def star(draw, x, y, radius, color, alpha):
    if alpha < 8 or radius < .35:
        return
    points = [(x,y-radius*1.5),(x+radius*.23,y-radius*.28),(x+radius,y),
              (x+radius*.23,y+radius*.28),(x,y+radius*1.5),(x-radius*.23,y+radius*.28),
              (x-radius,y),(x-radius*.23,y-radius*.28)]
    draw.polygon(points,fill=(*color,alpha))
    if radius >= 2.4:
        draw.ellipse((x-.65,y-.65,x+.65,y+.65),fill=(*PEARL,min(255,alpha+25)))


def stamp(tile, art, x, y, radius, alpha):
    size = max(2,round(radius*2.2))
    rendered = art.convert('RGBa').resize((size,size),Image.Resampling.LANCZOS).convert('RGBA')
    rendered.putalpha(rendered.getchannel('A').point(lambda a: a*alpha//255))
    tile.alpha_composite(rendered,(round(x-size/2),round(y-size/2)))


def launch(draw,x,y,phase,seed,scale,color):
    random = Random(seed)
    length = 155+21*phase
    for index in range(42):
        position = (index + random.random())/42
        tail = length*position
        jitter = (2+4*position)*sin(position*10+phase*.4)
        drift = jitter+random.uniform(-2,2)*position
        alpha = round(224*(1-position)**1.9*(1-phase*.09)+18)
        star(draw,x+drift,y+tail,(1.55-position*.95)*scale,color,alpha)
    star(draw,x,y,3.5*scale,PEARL,238)


def heart(tile, origin, phase, art):
    draw = ImageDraw.Draw(tile,'RGBA')
    x0,y0 = origin
    cx = x0+round(7+5*sin(phase*.33))
    cy = y0-218 + min(24,phase*1.2)
    if phase < 6:
        launch(draw,cx if phase else x0-5,cy,phase,876,1,WARM)
    if phase == 0:
        return
    radius = min(85,40+phase*3.7)
    depth = min(75,44+phase*2.5)
    fade = max(.055,((28-phase)/15)**1.7) if phase>=13 else 1
    tone = mix(WARM,ROSE,min(1,max(0,phase-4)/11))
    previous = None
    for pos in range(76):
        t = tau*pos/76 + phase*.036
        shape_x = sin(t)**3
        shape_y = -(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/17
        x = cx+shape_x*radius
        y = cy+shape_y*depth
        pulse = (.64+.36*sin(t*4-phase*.43)**2) * fade
        amount = round(246*pulse)
        if previous is not None and pos % 5 != 0:
            draw.line((*previous,x,y),fill=(*tone,round(amount*.83)),width=3)
        if pos % 5 == 0 and phase < 18:
            star(draw,x,y,3.5+1.3*sin(t*2)**2,mix(tone,PEARL,.57),amount)
        else:
            draw.ellipse((x-1.7,y-1.7,x+1.7,y+1.7), fill=(*tone,amount))
        if pos % 4 == 0:
            inner = .78 + .05*sin(t*8+phase*.15)
            point_x,point_y = cx+shape_x*radius*inner,cy+shape_y*depth*inner
            star(draw,point_x,point_y,1.1,ROSE,round(135*pulse))
        previous = x,y
    for index in range(12):
        t = index*tau/12+phase*.19
        x = cx+radius*.44*cos(t)
        y = cy+depth*.44*sin(t)+phase*.75
        opacity = round(177*fade*(.5+.5*sin(t*2+phase)**2))
        star(draw,x,y,1.9+1.2*sin(t*3)**2,PEARL,opacity)
    if phase<19:
        stamp(tile,art,cx,cy+4,4.8+2*sin(phase*pi/17)**2,round(228*fade))


def flower(tile, origin, phase, art):
    draw = ImageDraw.Draw(tile,'RGBA')
    x0,y0 = origin
    if phase < 13:
        launch(draw,x0-4-phase*1.3,y0-208-phase*.96,phase,617,.85,AZURE if phase<2 else WARM)
    for index,(birth,cx,cy,color,radius,count) in enumerate(FLOWER_CUES):
        age = phase-birth
        if not 0 <= age <= 26:
            continue
        rand = Random(881+index)
        spread = radius*(1-.82/(1+.26*age))
        fade = max(.027,1-age/(26 if index in (1,6) else 21))**1.65
        if age < 4:
            star(draw,x0+cx,y0+cy,8.7+age*.37,mix(color,PEARL,.28),round(225*fade))
            stamp(tile,art,x0+cx,y0+cy,4.6+age*.72,round(220*fade))
        for part in range(count):
            angle = tau*part/count+rand.uniform(-.16,.16)+.045*age
            reach = rand.uniform(.73,1.23)
            x = x0+cx+cos(angle)*spread*reach
            y = y0+cy+sin(angle)*spread*reach+age*age*.095
            light = rand.uniform(.54,1)
            tint = mix(color,PEARL,rand.uniform(.08,.56))
            alpha = round(248*fade*light)
            if age < 14 and part % 2 == 0 and alpha>=12:
                length = (4+age*.5)*reach
                draw.line((x-cos(angle)*length,y-sin(angle)*length,x,y),fill=(*tint,alpha//2),width=1)
            star(draw,x,y,(3.2 if part%3==0 else 1.6) + .34*sin(age+part),tint,alpha)
        if age >= 11:
            star(draw,x0+cx+5*sin(age*.38),y0+cy+age*age*.095,1.4,color,max(9,round(72*fade)))


def draw_frame(ident,frame,motif):
    width,height = frame['width'],frame['height']
    picture = Image.new('RGBA',(width,height))
    origin = tuple(-amount for amount in frame['frameOffset'])
    renderer = heart if ident == 187 else flower
    renderer(picture,origin,frame['index'],motif)
    glow = picture.convert('RGBa').filter(ImageFilter.GaussianBlur(3.5)).convert('RGBA')
    glow.putalpha(glow.getchannel('A').point(lambda a: min(130,round(a*1.65))))
    glow.alpha_composite(picture)
    return glow


def build(original_data, package_rows, art, check):
    items,sources,proofs,decoded = [],[],[],{}
    for ident,(name,interval,expected) in TRACKS.items():
        path = path_for(ident)
        bank, compressed = READER.unpack_resource(original_data,package_rows[path])
        need(IO['digest'](bank) == expected, f'Fixed original art changed at {path}')
        info,_ = CODEC['inspect_native'](bank,metadata_only=True)
        frames = info['frames']
        need((info['version'],info['directions'],info['frameCount'],info['trailingByteLength']) == (65536,1,28,0)
             and all(f['pixelMode']==3 and not f['empty'] for f in frames), f'Unexpected native firework frames at {path}')
        pictures = {frame['index']:draw_frame(ident,frame,art[ident][0]) for frame in frames}
        output,_,review = CODEC['replace_frames'](bank,pictures)
        after,_ = CODEC['inspect_native'](output,metadata_only=True)
        need(IO['framing'](bank,frames) == IO['framing'](output,after['frames']) and
             len({f['encodedPixelSha256'] for f in after['frames']}) == 28,
             f'Native geometry or independent phase positions changed at {path}')
        frame_proof = []
        for old,new,(_,picture) in zip(frames,after['frames'],review,strict=True):
            alpha = picture.getchannel('A')
            need(alpha.getbbox() and old['encodedPixelSha256'] != new['encodedPixelSha256'],
                 f'Missing original or distinct readable phase at {path}/{old["index"]}')
            frame_proof.append({'index':old['index'],'offset':old['frameOffset'],'canvas':[old['width'],old['height']],
                                'alphaBounds':list(alpha.getbbox()),'alphaMaximum':alpha.getextrema()[1],
                                'rgbaSha256':IO['digest'](picture.tobytes())})
        common = {'nativePath':path,'sourceSha256':expected,'sourcePacked':True,'sourceLoose':False}
        record = IO['write'](HERE/f'magic{ident:04d}.img',output,check)
        items.append({**common,**record,'frames':frame_proof})
        sources.append({**common,'sourcePackageEntry':package_rows[path],
                        'sourceCompressedSha256':compressed,'metadata':info})
        proofs.append({'imageId':ident,'motif':name,'intervalMs':interval,'ownedPaint':art[ident][1],'frames':frame_proof})
        decoded[ident] = review
    return items,sources,proofs,decoded


def transform_frame(picture, x, y, scale, rotation):
    scaled = picture.resize((round(picture.width*scale),round(picture.height*scale)),Image.Resampling.BILINEAR)
    canvas = Image.new('RGBA',(1136,1136))
    canvas.alpha_composite(scaled,(round(568+x*scale),round(568+y*scale)))
    return canvas.rotate(rotation,resample=Image.Resampling.BICUBIC,center=(568,568)) if rotation else canvas


def stage(decoded, registration, millis, order=None):
    screen = Image.new('RGBA',(650,450),'#193631')
    for track in order or registration['tracks']:
        keys = track['keys']
        start,end = keys[0][0],keys[-1][0]
        index = (millis-start)//track['intervalMs']
        if not start <= millis < end or not 0 <= index < len(decoded[track['imageId']]):
            continue
        fraction = (millis-start)/(end-start)
        a,b = keys[0][1],keys[-1][1]
        x = round(a[0][0]+(b[0][0]-a[0][0])*fraction)
        y = round(a[0][1]+(b[0][1]-a[0][1])*fraction)
        scale = a[1][0]+(b[1][0]-a[1][0])*fraction
        rotation = a[2]+(b[2]-a[2])*fraction
        frame,picture = decoded[track['imageId']][index]
        transformed = transform_frame(picture,*frame['frameOffset'],scale,rotation)
        screen.alpha_composite(transformed,(-243,-153))
    return screen


def previews(decoded, routes, check):
    first = routes[REGISTRATION]
    ordered = [first['tracks'][idx] for idx in first['declaredPaintOrder']]
    only_flower = [ordered[0]]
    heart_end = stage(decoded,first,2240,ordered).tobytes() == stage(decoded,first,2240,only_flower).tobytes()
    heart_visible_before_end = stage(decoded,first,2239,ordered).tobytes() != stage(decoded,first,2239,only_flower).tobytes()
    flower_end = stage(decoded,first,2800,ordered).tobytes() == Image.new('RGBA',(650,450),'#193631').tobytes()
    flower_visible_before_end = stage(decoded,first,2799,ordered).tobytes() != stage(decoded,first,2800,ordered).tobytes()
    need(heart_visible_before_end and heart_end and flower_visible_before_end and flower_end,
         'The two combined tracks do not end at the exact registered millisecond')
    marks = (0,240,640,1120,1600,2000,2240,2500,2760,2800)
    board = Image.new('RGBA',(1100,354),'#193631')
    captions = ImageDraw.Draw(board)
    for i,t in enumerate(marks):
        x,y = (i%5)*220,(i//5)*177
        picture = stage(decoded,first,t,ordered).crop((65,68,585,442))
        board.alpha_composite(picture.resize((220,157),Image.Resampling.LANCZOS),(x,y+18))
        captions.text((x+6,y+4),f'{t} ms',fill='#f6e6b8')
    board_record = IO['png_write'](HERE/'native-combined.png',board,check)
    moments = sorted({0,2240,2800,3000,*range(0,2240,80),*range(0,2800,100)})
    playback = [stage(decoded,first,t,ordered).crop((65,68,585,442)).resize((390,280),Image.Resampling.LANCZOS)
                for t in moments[:-1]]
    durations = [b-a for a,b in zip(moments,moments[1:])]
    buffer = BytesIO()
    playback[0].save(buffer,format='PNG',save_all=True,append_images=playback[1:],duration=durations,
                     loop=0,disposal=0,blend=0)
    motion = IO['write'](HERE/'native-motion.png',buffer.getvalue(),check)
    coverage = Image.new('RGBA',(4*250,2*194),'#193631')
    labels = ImageDraw.Draw(coverage)
    for i,(name,route) in enumerate(sorted(routes.items())):
        end = max(track['keys'][-1][0] for track in route['tracks'])
        sample = int(end*.36)
        x,y = i%4*250,i//4*194
        preview = stage(decoded,route,sample).crop((65,60,585,446))
        coverage.alpha_composite(preview.resize((250,176),Image.Resampling.LANCZOS),(x,y+18))
        labels.text((x+8,y+3),f'{Path(name).stem} / {sample} ms',fill='#f6e6b8')
    siblings = IO['png_write'](HERE/'native-shared-consumers.png',coverage,check)
    return {'timeline':board_record,'animatedTimeline':motion,'sharedRecipeSampling':siblings,
            'combinedTimelineFrameDelaysMs':durations,'sampleFocusMs':list(marks),
            'visibleUntilExclusiveTrackEndpoints':[2240,2800],
            'presentation':'Renderer layout approximation using exact native offsets, keys and slot intervals'}


def check_client(root, items, source, route_proof):
    need(wedding_route((root/UI_PATH).read_bytes()) == route_proof['weddingUI'],
         'The designated wedding UI route changed')
    for path,registration in route_proof['descriptors'].items():
        need(IO['digest']((root/path).read_bytes()) == registration['sha256'], f'Shared effect changed: {path}')
    package,_,records = FIT['package'](root/'data')
    packed = rows(records)
    authored = {item['nativePath']:item['sha256'] for item in items}
    for item in source['items']:
        path = item['nativePath']
        digest = IO['digest'](READER.unpack_resource(package,packed[path])[0])
        need(not (root/path).exists() and digest in (item['sourceSha256'],authored[path]),
             f'Unexpected current native art or loose shadow at {path}')
        print(path,'authored' if digest == authored[path] else 'fixed original',digest)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--verify-client',type=Path)
    cli.add_argument('--base-data',type=Path,default=STOCK)
    cli.add_argument('--overlay',choices=('wedding-fireworks-fixture-v1','wedding-fireworks-live-v1'),
                     default='wedding-fireworks-fixture-v1')
    args = cli.parse_args()
    fixed,_,entries = FIT['package'](STOCK)
    fixed_rows = rows(entries)
    with ZipFile(ARCHIVE) as arc:
        route_proof = {'schemaVersion':1,'weddingUI':wedding_route(arc.read(PREFIX+UI_PATH)),
                       'descriptors':descriptors(arc)}
    petals, burst = artwork()
    items,sources,drawing,decoded = build(fixed,fixed_rows,{187:petals,186:burst},args.check)
    package,index,active = FIT['package'](args.base_data)
    current = rows(active)
    for item in sources:
        path = item['nativePath']
        resource,compressed = READER.unpack_resource(package,current[path])
        need(current[path] == fixed_rows[path] and IO['digest'](resource) == item['sourceSha256'] and
             compressed == item['sourceCompressedSha256'], f'The proposed pack already changed the native bank {path}')
    source = {'schemaVersion':1,'sourceArchiveSha256':ARCHIVE_SHA,'sourcePackage':{'sha256':IO['digest'](package)},
              'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    proof = IO['json_write'](HERE/'source-routing.json',route_proof,args.check)
    previews_record = previews(decoded,route_proof['descriptors'],args.check)
    IO['json_write'](HERE/'render-evidence.json',
        {'schemaVersion':1,'routes':proof,'review':previews_record,'items':drawing,
         'nativeRuntimeVerified':False,'userVisualAccepted':False},args.check)
    overlay = HERE/args.overlay
    contract = IO['json_write'](overlay/'source-contract.json',source,args.check)
    manifest = overlay/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,'items':items},args.check)
    verification = []
    for item, (ident, painted) in zip(items, decoded.items(), strict=True):
        records = []
        for frame, (slot, image) in zip(item['frames'], painted, strict=True):
            if frame['index'] != slot['index'] or frame['rgbaSha256'] != IO['digest'](image.tobytes()):
                raise ValueError('Firework preview differs from the native pixel proof')
            exported = IO['png_write'](HERE / f'magic{ident:04d}' / f'frame-{slot["index"]:02}.png', image, args.check)
            records.append({**frame, **exported})
        verification.append({**item, 'frames': records})
    IO['json_write'](overlay / 'verification-manifest.json', {'schemaVersion': 1, 'purpose': __doc__,
                     'sourceContract': contract, 'items': verification, 'installerManifest': IO['record'](manifest)}, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,source,args.check)
    if args.verify_client:
        check_client(args.verify_client,items,source,route_proof)
    print('Two native wedding firework image banks, eight recipes and 56 occupied positions verified.')


if __name__ == '__main__':
    main()
