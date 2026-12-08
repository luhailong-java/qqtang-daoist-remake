"""Compose eight original equipable entrance animations in their native frame banks."""

import argparse
from io import BytesIO
import math
from pathlib import Path
import random
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOOT = runpy.run_path(str(HERE.parent / 'spring-native-letter-skull-footprints-v1/prepare.py'))
IO, CODEC, READER, STARTER = (FOOT[k] for k in ('IO', 'CODEC', 'READER', 'STARTER'))
INVENTORY = ROOT / 'assets/native-client-ui/entrance-trail-extra-v1/manifest.json'
GEOMETRY = HERE / 'source-geometry.json'
OVERLAY = HERE / 'featured-entrance-animation-loose-v1'
REGISTRIES = ('object/itemCFG.py', 'object/commodityCFG.py')
SOURCE_EXE = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'
ITEMS = {
    35: (1896, 11, 'Jade spell seal', (15, 42, 32), (109, 226, 152), (246, 203, 108)),
    36: (1897, 7, 'Orbital stardust', (9, 28, 42), (103, 224, 190), (250, 222, 153)),
    45: (2190, 4, 'Falling star night', (15, 23, 55), (125, 202, 253), (219, 248, 243)),
    46: (2191, 4, 'Twin heart lift', (61, 22, 43), (252, 123, 134), (252, 204, 124)),
    50: (2548, 12, 'Golden blessing', (84, 27, 24), (249, 111, 75), (255, 215, 95)),
    51: (2549, 10, 'Three fire comets', (49, 28, 51), (247, 98, 49), (255, 218, 112)),
    73: (3909, 12, 'Moon rabbit', (23, 42, 52), (158, 224, 208), (255, 219, 117)),
    80: (4265, 12, 'Balloon confetti', (21, 66, 56), (251, 155, 143), (251, 222, 128)),
}
SUPER = 3
STAGE = (100 * SUPER, 100 * SUPER)
FADE_PREVIEW_MS = 105


def checked(ref):
    path = (ROOT / ref['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or IO['record'](path)['sha256'] != ref['sha256']:
        raise ValueError(f'The owned entrance art changed at {ref["file"]}')
    return path


def check_registration(data, item, resource):
    route = rf'(?m)^\s*{item}\s*:\s*\(\s*[\x27\x22]enter[\x27\x22]\s*,\s*{resource}\s*,'
    lines = [line.strip() for line in data.decode('gb18030').splitlines() if re.match(route, line)]
    if len(lines) != 1:
        raise ValueError(f'The native table does not bind {item} to entrance {resource}')
    return IO['digest'](lines[0].encode('gb18030'))


def package_names(index, size):
    return {row['path'].replace('\\', '/').casefold() for row in READER.parse_index(index, size)['entries']}


def capture():
    original_catalog = IO['read'](STARTER['CATALOG'])
    catalog_rows = {row['item_id']: row for row in original_catalog['items']}
    original_icons = {row['resourceNumber']: row for row in IO['read'](INVENTORY)['items']
                      if row['category'] == 'enter'}
    items, originals = [], {}
    with ZipFile(STARTER['ARCHIVE']) as arc:
        prefix = STARTER['PREFIX']
        members = {path.casefold(): path for path in arc.namelist()}
        inv_hash = IO['digest'](arc.read(original_catalog['sourceMember']))
        executable = IO['digest'](arc.read(prefix + 'Client.exe'))
        if executable != SOURCE_EXE or inv_hash != original_catalog['sourceMemberSha256']:
            raise ValueError('The pinned native entrance source changed')
        packed = package_names(arc.read(prefix + 'data/object.idx'), arc.getinfo(prefix + 'data/object.pkg').file_size)
        registry = {name: arc.read(prefix + name) for name in REGISTRIES}
        for resource, (item, count, *_colors) in ITEMS.items():
            path = f'object/enter/enter{resource}_stand.img'
            icon = f'res/uiRes/icon/enter/enter{resource}.img'
            known = catalog_rows[item]
            art = original_icons[resource]
            artwork = art['frames'][0]['derivedFrom']
            for name in ('paintedCell', 'provenance', 'mother', 'generationRecord'):
                checked(artwork[name])
            if (known['category'], known['resource_id'], art['itemId'], art['nativePath'].casefold()) != (
                    'enter', resource, item, icon.casefold()
            ) or not {path, icon.casefold()} <= {x.casefold() for x in known['installed_files']} or path in packed:
                raise ValueError(f'Unexpected registered entrance route at {path}')
            registration = {name: check_registration(data, item, resource) for name, data in registry.items()}
            data = arc.read(members[(prefix + path).casefold()])
            meta, _ = CODEC['inspect_native'](data, metadata_only=True)
            if ((meta['version'], meta['directions'], meta['declaredCanvas'], meta['frameCount'],
                 meta['trailingByteLength']) != (65536, 1, [100, 100], count, 0)
                    or any((slot['pixelMode'], slot['frameOffset'], slot['width'], slot['height'], slot['empty'])
                           != (3, [0, 0], 100, 100, False) for slot in meta['frames'])):
                raise ValueError(f'Unexpected native frame structure for {path}')
            native_frames, aliases = [], {}
            for slot in meta['frames']:
                image = CODEC['decode_native_frame'](data, slot)
                index = slot['index']
                native_frames.append({'index': index, 'originalAlias': aliases.setdefault(slot['encodedPixelSha256'], index),
                                      'alphaExtrema': list(image.getchannel('A').getextrema()),
                                      'a32PixelCount': sum(image.getchannel('A').histogram()[32:])})
            originals[path] = data
            items.append({'itemId': item, 'resourceId': resource, 'nativePath': path,
                          'sourceName': art['sourceName'], 'sourceSha256': IO['digest'](data),
                          'sourceMetadata': meta, 'frameGeometry': native_frames,
                          'nonpixel': IO['framing'](data, meta['frames']), 'registrations': registration,
                          'sourceArt': {name: artwork[name] for name in ('paintedCell', 'provenance', 'mother', 'generationRecord')},
                          'sourceInventoryIcon': {'file': art['file'], 'sha256': art['sha256'], 'nativePath': art['nativePath']}})
    return {'schemaVersion': 1, 'sourceArchiveSha256': original_catalog['sourceArchiveSha256'],
            'sourceCatalogSha256': inv_hash, 'clientExeSha256': executable, 'items': items}, originals


def rgb(color, alpha=255):
    return (*color, max(0, min(255, round(alpha))))


def pt(x, y):
    return round(SUPER * x), round(SUPER * y)


def arc(draw, box, a, b, color, alpha=255, width=1):
    draw.arc((*pt(*box[:2]), *pt(*box[2:])), a, b, fill=rgb(color, alpha), width=max(1, round(width * SUPER)))


def line(draw, points, color, alpha=255, width=1):
    draw.line([pt(*point) for point in points], fill=rgb(color, alpha), width=max(1, round(width * SUPER)))


def star(draw, x, y, size, color, alpha):
    points = [(x, y-size), (x+size*.29, y-size*.23), (x+size, y), (x+size*.27, y+size*.21),
              (x, y+size), (x-size*.27, y+size*.2), (x-size, y), (x-size*.29, y-size*.23)]
    draw.polygon([pt(*point) for point in points], fill=rgb(color, alpha))


def heart(draw, x, y, size, color, alpha):
    points = []
    for index in range(34):
        t = 2*math.pi*index/33
        px = 16*math.sin(t)**3
        py = 13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
        points.append(pt(x+px*size/16, y-py*size/16))
    draw.polygon(points, fill=rgb(color, alpha))


def background(base, stage, brightness):
    canvas = Image.new('RGB', STAGE)
    values = []
    for yy in range(STAGE[1]):
        for xx in range(STAGE[0]):
            x, y = xx/SUPER, yy/SUPER
            distance = math.hypot((x-50)/68, (y-49)/69)
            fade = max(0, 1-distance)**1.45
            tint = .22+.37*fade+.14*brightness
            beam = .07*math.sin((x-y)*.072+stage)
            values.append(tuple(max(0, min(255, round(channel*tint+3+10*fade+beam*channel)))
                                for channel in base))
    canvas.putdata(values)
    return canvas.convert('RGBA')


def bloom(scene, shapes):
    glow = shapes.filter(ImageFilter.GaussianBlur(SUPER * 2.0))
    glow.putalpha(glow.getchannel('A').point(lambda value: round(.61*value)))
    scene.alpha_composite(glow)
    scene.alpha_composite(shapes)


def place(scene, painting, x, y, size, alpha, angle=0):
    factor = size * SUPER / max(painting.size)
    size_px = tuple(max(1, round(value * factor)) for value in painting.size)
    cel = painting.convert('RGBa').resize(size_px, Image.Resampling.LANCZOS).convert('RGBA')
    if angle:
        cel = cel.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    cel.putalpha(cel.getchannel('A').point(lambda value: round(max(0,min(1,alpha))*value)))
    scene.alpha_composite(cel, (round(x*SUPER-cel.width/2), round(y*SUPER-cel.height/2)))


def atmosphere(resource, t, bright, tint, highlight):
    decoration = Image.new('RGBA', STAGE)
    draw = ImageDraw.Draw(decoration)
    rng = random.Random(9000+resource)
    for i in range(24):
        x = rng.uniform(6, 94)
        y = (rng.uniform(8, 96)-t*(20+i%5))%92+4
        twinkle = max(0, math.sin(i*1.8+t*7+.1))
        if twinkle > .17:
            star(draw, x, y, .25+twinkle*(.7 if i%3 else 1.75), tint if i%4 else highlight,
                 32+136*twinkle*bright)
    return decoration, draw


def geometry_stage(resource, t, bright, tint, shine, draw):
    """Draw the moving layers in stage coordinates before adding the hero motif."""
    angle = t*315
    if resource in (35, 36, 45, 73):
        xc, yc = 50, 66 if resource in (35, 73) else 54
        radius = 12+25*bright
        for loop in range(3):
            rx = radius + loop*4
            ry = rx * (.34 if resource in (35,73) else .74)
            a = angle - 42*loop
            arc(draw, (xc-rx,yc-ry,xc+rx,yc+ry), a, a+175+30*bright,
                tint if loop%2 else shine, 65+142*bright-loop*23, 1.15-loop*.13)
            for tick in range(4):
                phi = math.radians(a+tick*45)
                star(draw, xc+rx*math.cos(phi), yc+ry*math.sin(phi), .95+bright*1.05, shine, 85+157*bright)
    if resource in (45, 51):
        for index in range(3 if resource == 51 else 4):
            step = (t*(1+index*.12)+index*.25)%1
            x, y = 88-66*step+index*3, 8+58*step+index*4
            line(draw, [(x,y),(x+17+index*2,y-15-index*2),(x+27,y-27)],
                 tint, 125+92*bright, 2.2-index*.2)
            line(draw, [(x-2,y+2),(x+11,y-9)], shine, 120+126*bright, 1.2)
            star(draw,x-2,y+2,2.2+bright*1.3,shine,255)
    if resource == 46:
        for index in range(9):
            step = (t+index*.133)%1
            x = 17+index*8 + 3*math.sin(t*7+index)
            heart(draw, x, 91-70*step, 2.3+1.25*(index%3),
                  shine if index%3 == 0 else tint, 200*math.sin(math.pi*step)*(.5+.5*bright))
    if resource == 50:
        for index in range(5):
            x = 22+index*14
            step = (t+index*.2)%1
            y = 21+64*step
            line(draw, [(x,y-15),(x,y-1),(x+2,y)], tint, 56+160*bright, 1.2)
            star(draw,x,y,1.4+(index%2)*1.8,shine,145+95*bright)
        arc(draw,(13,72,87,96), angle, angle+195, shine, 188*bright, 1.1)


def confetti(t, fill, tint, shine, painting):
    rounded = Image.new('RGBA', STAGE)
    glow = Image.new('RGBA', STAGE)
    draw = ImageDraw.Draw(glow)
    radius = math.sqrt(fill / math.pi)
    low = (25, 81, 66)
    x, y = 50, 50
    # The independently drawn paper bloom grows into the observed opaque-pixel occupancy.
    draw.ellipse((*pt(x-radius, y-radius), *pt(x+radius, y+radius)), fill=rgb(low,178))
    rounded.alpha_composite(glow.filter(ImageFilter.GaussianBlur(1.4*SUPER)))
    foreground = Image.new('RGBA', STAGE)
    flare = ImageDraw.Draw(foreground)
    for i in range(21):
        phi = i * 2.39996323 + t*.54
        rip = ((i*7)+t*90)%37+9
        cx, cy = 50+rip*math.cos(phi), 50+rip*math.sin(phi)*1.16
        color = (tint,shine,(118,218,174),(153,215,247),(232,143,213))[i%5]
        curl = []
        for vert in range(6):
            length = vert*.85
            curl.append((cx+length*math.cos(phi)+2*math.sin(vert*.64+t*7),
                         cy+length*math.sin(phi)+.6*vert))
        line(flare,curl,color,235,1.15+(i%3)*.25)
        if i%5==0:
            star(flare,cx,cy,2,color,242)
    # Flying paper briefly reaches each edge without creating an opaque whole frame.
    for x, y, angle in ((0,48,0),(99,61,179),(33,0,47),(66,99,242)):
        vx,vy = math.cos(math.radians(angle)),math.sin(math.radians(angle))
        line(flare, [(x,y),(x+8*vx,y+8*vy)], shine if x%2 else tint, 110+t*38,1)
    motion = math.sin(math.pi*t)
    place(rounded, painting, 50+3*math.sin(t*6), 63-17*t, 58+14*motion, .96, 3*math.sin(t*7))
    bloom(rounded,foreground)
    return rounded


def raster(resource, unique_index, count, record, painting):
    _item, _n, _name, base, tint, shine = ITEMS[resource]
    t = unique_index / max(count-1,1)
    bright = math.sin(math.pi*(.12+.83*t))
    if resource == 80:
        scene = confetti(t, record['a32PixelCount'], tint, shine, painting)
    else:
        scene = background(base, t*4, bright)
        energy, draw = atmosphere(resource,t,bright,tint,shine)
        geometry_stage(resource,t,bright,tint,shine,draw)
        bloom(scene,energy)
        x,y,size,angle = {
            35:(50,49,28+43*bright,-30+65*t),
            36:(49+11*math.sin(t*4.7),65-25*t,37+26*bright,-18+32*t),
            45:(73-39*t,54-14*t,41+24*bright,-13+20*t),
            46:(50+3*math.sin(t*5),66-26*t,33+38*bright,-10+25*t),
            50:(50,28+31*math.sin(t*1.7),32+35*bright,28*math.sin(t*5.1)),
            51:(74-46*t,28+41*t,40+29*bright,-15+21*t),
            73:(50,58-5*math.sin(t*8.5),43+33*bright,2*math.sin(t*9)),
        }[resource]
        place(scene,painting,x,y,size,.51+.49*bright,angle)
        foreground=Image.new('RGBA', STAGE)
        f=ImageDraw.Draw(foreground)
        star(f,x+size*.23,y-size*.26,1.1+2.9*bright,shine,130+bright*116)
        if resource == 73:
            arc(f,(29,75,72,88),0,174,shine,170*bright,1.1)
            for index in range(3):
                progress=(t*1.3+index*.24)%1
                star(f,46+progress*10+index*3,63-progress*18,1.1+progress,shine,220*(1-progress))
        bloom(scene,foreground)
    return scene.resize((100,100),Image.Resampling.LANCZOS)


def render(source, check):
    record = source['sourceArt']
    for entry in record.values():
        checked(entry)
    with Image.open(checked(record['paintedCell'])) as image:
        own = image.convert('RGBA')
    box = own.getchannel('A').point(lambda value: 255 if value >= 15 else 0).getbbox()
    own = own.crop(box)
    framed = bytearray(source['sourceMetadata']['byteLength'])
    for section in source['nonpixel']:
        raw = bytes.fromhex(section['hex'])
        start = section['offset']
        framed[start:start+len(raw)] = raw
    unique, replacements = {}, {}
    ordered = list(dict.fromkeys(x['originalAlias'] for x in source['frameGeometry']))
    for slot in source['frameGeometry']:
        alias, i = slot['originalAlias'], slot['index']
        if alias not in unique:
            unique[alias] = raster(source['resourceId'], ordered.index(alias), len(ordered), slot, own)
        replacements[i] = unique[alias]
    payload, _, decoded = CODEC['replace_frames'](bytes(framed), replacements)
    after, _ = CODEC['inspect_native'](payload, metadata_only=True)
    if IO['framing'](payload, after['frames']) != source['nonpixel']:
        raise ValueError(f'The non-pixel frame bank changed at {source["nativePath"]}')
    proofs, aliases = [], {}
    for (frame, image), geometry, decoded_frame in zip(decoded, source['frameGeometry'], after['frames'], strict=True):
        i = frame['index']
        alpha = image.getchannel('A')
        bins = alpha.histogram()
        count = sum(bins[32:])
        value = aliases.setdefault(decoded_frame['encodedPixelSha256'], i)
        if (i, value, list(alpha.getextrema())) != (geometry['index'], geometry['originalAlias'], geometry['alphaExtrema']):
            raise ValueError(f'The original native frame or alpha envelope changed at {source["nativePath"]}/{i}')
        if not .80 <= count / geometry['a32PixelCount'] <= 1.20:
            raise ValueError(f'Painted alpha occupancy differs at {source["nativePath"]}/{i}: {count}')
        file = HERE / str(source['resourceId']) / 'frames' / f'frame-{i:02}.png'
        proofs.append({'index': i, **IO['png_write'](file, image, check), 'alias': value, 'nativeOffset': [0, 0],
                       'alphaExtrema': list(alpha.getextrema()), 'a32PixelCount': count})
    file = HERE / str(source['resourceId']) / Path(source['nativePath']).name
    common = {'nativePath': source['nativePath'], 'sourceSha256': source['sourceSha256'],
              'sourceLoose': True, 'sourcePacked': False}
    result = {**common, **IO['write'](file, payload, check), 'frames': proofs,
              'sourceArt': record, 'sourceInventoryIcon': source['sourceInventoryIcon']}
    return result, {**common, 'metadata': source['sourceMetadata']}, [image for _, image in decoded]


def review(collection, check):
    board = Image.new('RGBA',(1260,900),'#233e33')
    labels = ImageDraw.Draw(board)
    samples = []
    longest = max(len(frames) for _, frames in collection)
    for resource, frames in collection:
        folder = HERE/str(resource)
        # Keep the native rectangular overlay over a contrasting game-floor color.
        out = []
        for frame in frames:
            composite = Image.new('RGBA',(104,104),'#426451' if resource%2 == 0 else '#7c5948')
            composite.alpha_composite(frame,(2,2))
            out.append(composite)
        buffer = BytesIO()
        out[0].save(buffer, format='PNG', save_all=True, append_images=out[1:],
                    duration=FADE_PREVIEW_MS,loop=0,disposal=0,blend=0)
        playback = buffer.getvalue()
        actual = []
        with Image.open(BytesIO(playback)) as reopened:
            for native in range(reopened.n_frames):
                reopened.seek(native)
                delay = round(reopened.info.get('duration', 0))
                if delay <= 0 or delay % FADE_PREVIEW_MS:
                    raise ValueError(f'Preview lost the exact test timing for {resource}')
                actual.extend([reopened.convert('RGBA').tobytes()] * (delay // FADE_PREVIEW_MS))
        if actual != [frame.tobytes() for frame in out]:
            raise ValueError(f'Preview pixels differ from the composited native frames for {resource}')
        motion = IO['write'](folder/'motion-preview.png',playback,check)
        y = 8+len(samples)*111
        labels.text((6,y+9),str(resource),fill='#f2d99c')
        labels.text((6,y+28),ITEMS[resource][2],fill='#c7dbc0')
        for i, frame in enumerate(out):
            x = 134+i*93
            board.alpha_composite(frame.resize((87,87),Image.Resampling.NEAREST),(x,y+4))
            labels.text((x+2,y+92),f'{i+1:02}',fill='#efd99f')
        samples.append({'resourceId': resource,'motionPreview': motion,'reviewDelayMs': FADE_PREVIEW_MS})
    if longest != 12:
        raise ValueError('The native review contact needs a larger envelope')
    return {'contact':IO['png_write'](HERE/'native-contact.png',board,check),'items':samples}


def verify_client(root, geometry, manifest):
    if IO['digest']((root/'Client.exe').read_bytes()) != geometry['clientExeSha256']:
        raise ValueError('The designated executable changed')
    data = {route: (root/route).read_bytes() for route in REGISTRIES}
    packed = package_names((root/'data/object.idx').read_bytes(),(root/'data/object.pkg').stat().st_size)
    entries = {item['nativePath']: item for item in manifest}
    for source in geometry['items']:
        item, resource, name = source['itemId'], source['resourceId'], source['nativePath']
        if source['registrations'] != {route: check_registration(data[route],item,resource) for route in REGISTRIES}:
            raise ValueError(f'Active route registration differs for entrance {resource}')
        installed = root / name
        icon = source['sourceInventoryIcon']
        current_icon = root / icon['nativePath']
        if (installed.is_symlink() or name.casefold() in packed
                or IO['digest'](installed.read_bytes()) not in (source['sourceSha256'],entries[name]['sha256'])
                or IO['digest'](current_icon.read_bytes()) != icon['sha256']):
            raise ValueError(f'The designated client source or installed own icon differs at {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    if args.capture or args.verify_source or args.fixture:
        data, originals = capture()
        IO['json_write'](GEOMETRY, data, args.check or not args.capture)
    data = IO['read'](GEOMETRY)
    items, contracts, gallery = [], [], []
    for native in data['items']:
        result, contract, frames = render(native, args.check)
        items.append(result)
        contracts.append(contract)
        gallery.append((native['resourceId'],frames))
    frame_count = sum(len(row['frames']) for row in items)
    if len(items) != 8 or frame_count != 72:
        raise ValueError('Unexpected entrance release counts')
    proof = IO['json_write'](HERE/'render-evidence.json',
        {'schemaVersion':1, 'review':review(gallery,args.check), 'nativeRuntimeVerified':False, 'userVisualAccepted':False},
        args.check)
    source = IO['json_write'](OVERLAY/'source-contract.json',
        {'schemaVersion':1, 'sourceArchiveSha256':data['sourceArchiveSha256'], 'items':contracts}, args.check)
    manifest = OVERLAY/'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion':1,'purpose':__doc__, 'sourceContract':source,
                             'sourceGeometry':IO['record'](GEOMETRY), 'review':proof, 'items':items}, args.check)
    IO['json_write'](HERE/'manifest.json', {'schemaVersion':1,'sourceGeometry':IO['record'](GEOMETRY),
                     'overlayManifest':record,'review':proof,'items':items}, args.check)
    if args.fixture:
        FOOT['fixture'](manifest, record, originals, args.check, output=OVERLAY)
    if args.verify_client:
        verify_client(args.verify_client, data, items)
    print(f'{len(items)} native entrance resources, {frame_count} occupied animation positions.')


if __name__ == '__main__':
    main()
