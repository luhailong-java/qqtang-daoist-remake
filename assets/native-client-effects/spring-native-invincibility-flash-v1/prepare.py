"""Build the original celadon invincibility flash in its native timed slot."""

import argparse
import ast
from math import cos, pi, sin
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-ground-lightning-v1/prepare.py'))
FIT, IO, CODEC, READER, PREFIX = (SHARED[key] for key in ('FIT', 'IO', 'CODEC', 'READER', 'PREFIX'))
ROOT = HERE.parents[2]
RANK = SHARED['place_opacity']
LANCZOS = Image.Resampling.LANCZOS
FLASH = {
    'id': 139, 'label': 'invincibility-flash', 'count': 15, 'version': 65536, 'mode': 3,
    'period': 100, 'duration': 1500, 'origin': (0, 0, 0), 'control': -1,
    'consumers': ('flash2', 'wudi2'), 'direct': ('flash2',),
}
SHELL = ROOT / 'assets/effects/states/protection-bubble/03.png'
GLINTS = ROOT / 'assets/effects/spring-sky-bubble-landing-v1/01-cue.png'


def effects(spec, target):
    uses = []
    with ZipFile(FIT['ARCHIVE']) as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        pattern = rb"['\"]magic%d['\"]" % spec['id']
        for member in archive.namelist():
            if not (member.startswith(PREFIX + 'effect/') and member.endswith('.eff')):
                continue
            raw = archive.read(member)
            if not re.search(pattern, raw):
                continue
            path = member.removeprefix(PREFIX)
            stem = Path(path).stem
            if stem not in spec['consumers']:
                raise ValueError(f'Unsupported consumer for {spec["label"]}: {path}')
            direct = path.replace('/', '\\').encode('ascii') + b'\0' in exe
            if direct != (stem in spec['direct']):
                raise ValueError('Fixed Client.exe effect selection differs: ' + path)
            version, tracks, initial = ast.literal_eval(raw.decode('ascii'))
            if version != 9 or len(tracks) != 1:
                raise ValueError('Expected one native visual track: ' + path)
            (slot, keys), = tracks
            change = (spec['origin'], (1, 1), 0, (255, 255, 255), 1)
            if (slot[0], slot[1], keys) != (spec['id'], (f'magic{spec["id"]}', 0, spec['period'], spec['control']),
                                          [[0, change], [spec['duration'], change]]):
                raise ValueError('Original timing, options or attachment differs: ' + path)
            if target and (target / path).read_bytes() != raw:
                raise ValueError('Target client descriptor differs: ' + path)
            uses.append({'file': path, 'sha256': IO['digest'](raw), 'archiveMember': member, 'clientExeDirect': direct,
                         'version': version, 'slot': slot, 'keys': keys, 'initial': initial})
    if {Path(use['file']).stem for use in uses} != set(spec['consumers']):
        raise ValueError('Expected source descriptor is missing')
    if len({use['sha256'] for use in uses}) != 1:
        raise ValueError('Previously identical effect consumer bytes now differ')
    return {'fixedClientExeSha256': IO['digest'](exe), 'consumers': uses}


def art_crop(image, rect, threshold):
    cell = image.crop(rect)
    below = [a if a >= threshold else 0 for a in range(256)]
    alpha = cell.getchannel('A').point(below)
    bounds = alpha.getbbox()
    if not bounds:
        raise ValueError('The selected original art has no visible crop')
    cell.putalpha(alpha)
    return cell.crop(bounds), [rect[0]+bounds[0], rect[1]+bounds[1], rect[0]+bounds[2], rect[1]+bounds[3]]


def color_grade(tile, gain, lift):
    lut = [max(0,min(255,round(i*a+b))) for a,b in zip(gain,lift,strict=True) for i in range(256)]
    revised = tile.convert('RGB').point(lut)
    revised.putalpha(tile.getchannel('A'))
    return revised.convert('RGBa')


def flash_art():
    provenance = []
    parts = []
    with Image.open(SHELL) as shell:
        tile, bbox = art_crop(shell, (0,0,*shell.size), 10)
    gain, lift = (0.94,0.86,0.70), (28,24,23)
    parts.append(color_grade(tile,gain,lift))
    provenance.append({'use':'orb shell', 'asset':IO['record'](SHELL),
                       'sourceReceipt':IO['record'](SHELL.with_suffix('.png.provenance.json')),
                       'crop':bbox, 'threshold':10, 'rgbGain':gain, 'rgbLift':lift})
    with Image.open(GLINTS) as texture:
        for index, rect in enumerate(((201,155,217,174),(52,220,64,236),(190,164,198,173))):
            tile,bbox = art_crop(texture,rect,24)
            gain, lift = (0.90,0.99,1.10), (4,6,10) if index == 2 else (12,5,2)
            parts.append(color_grade(tile,gain,lift))
            provenance.append({'use':'orb glint', 'asset':IO['record'](GLINTS),
                               'sourceReceipt':IO['record'](GLINTS.parent/'master-v1.png.generation.json'),
                               'crop':bbox, 'threshold':24, 'rgbGain':gain, 'rgbLift':lift})
    return parts, {'type':'adaptation of existing original project art','paintedParts':provenance}


def aggregate(alpha):
    return FIT['coverage'](alpha), alpha.histogram()


def opacity_fit(paint, metrics, hue, *, soft_shell=False):
    """Retain alpha counts and bounds without transferring any stock pixel positions."""
    windows, histogram = metrics
    visible, core = windows
    source = list(paint.get_flattened_data())
    authored = paint.getchannel('A')
    fringe = authored.filter(ImageFilter.GaussianBlur(max(0.6, paint.width*.026)))
    primary = [a*0.78 + n*0.17 + a*(r+g+b)*0.05/765
               for (r,g,b,a), n in zip(source, fringe.tobytes(), strict=True)]
    halo = [(a+n*3)/4 for a,n in zip(authored.tobytes(), fringe.tobytes(), strict=True)]
    if soft_shell:
        # The diffuse shell has many low-alpha pixels. Rank the zero/near-zero tail by
        # the painted halo and elliptical distance so equal scores cannot form scanlines.
        blur = authored.filter(ImageFilter.GaussianBlur(paint.width*0.064)).tobytes()
        width, height = paint.size
        halo = [score*.45+glow*.55 - .12*(((2*(i%width)+1-width)/width)**2 + ((2*(i//width)+1-height)/height)**2)
                for i, (score,glow) in enumerate(zip(halo, blur, strict=True))]
    out = bytearray(paint.width*paint.height)
    if core['pixels']:
        core_budget = [a for a in range(255, 31, -1) for _ in range(histogram[a])]
        RANK(out, paint.width, core['box'], primary, core_budget)
    halo_budget = [a for a in range(31, 7, -1) for _ in range(histogram[a])]
    RANK(out, paint.width, visible['box'], halo, halo_budget)
    pixels = []
    for (r,g,b,a), opacity in zip(source, out, strict=True):
        weight = min(1.0, a/64)
        color = tuple(round(primary*weight+edge*(1-weight)) for primary,edge in zip((r,g,b), hue, strict=True))
        pixels.append((*color, opacity) if opacity else (0,0,0,0))
    picture = Image.new('RGBA', paint.size)
    picture.putdata(pixels)
    return picture


def paint_flash(frame, template, parts):
    shell, *sparks = parts
    alpha = template.getchannel('A')
    metrics = aggregate(alpha)
    width, height = template.size
    left, top, right, bottom = metrics[0][1]['box']
    inside_width, inside_height = right-left, bottom-top
    paint = Image.new('RGBA', template.size)
    paint.alpha_composite(shell.resize((inside_width, inside_height), LANCZOS).convert('RGBA'), (left,top))
    # One authored shell and three original glints keep the identifying silhouette steady.
    x0, y0 = (left+right)*.5, (top+bottom)*.5
    emitted = []
    for spark in range(10):
        angle = pi*2*(spark/10 + frame/112 + 0.022*sin(spark*3.3))
        pulse = .5 + .5*cos(frame*1.07 - spark*1.55)
        size = 4+round(8*pulse)
        art = sparks[spark%len(sparks)]
        h = max(3, round(size*art.height/art.width))
        x = round(x0 + inside_width*.471*cos(angle) - size*.5)
        y = round(y0 + inside_height*.448*sin(angle) - h*.5)
        glint = art.resize((size,h), LANCZOS).convert('RGBA')
        glint.putalpha(glint.getchannel('A').point([round(a*(.54 + .46*pulse)) for a in range(256)]))
        paint.alpha_composite(glint, (x,y))
        emitted.append({'artCell': 1+spark%len(sparks), 'window': [x,y,size,h]})
    return opacity_fit(paint, metrics, (166,213,198), soft_shell=True), {
        'shellWindow': [left,top,inside_width,inside_height], 'glints': emitted}


def contact_sheet(spec, timeline, cells):
    columns = 5 if spec['count'] == 15 else 9
    rows = (spec['count'] + columns - 1) // columns
    width, height = cells
    contact = Image.new('RGBA', (columns*width, 2*rows*height), '#223a35')
    contact.paste('#d9c39a', (0, rows*height, columns*width, 2*rows*height))
    draw = ImageDraw.Draw(contact)
    origin_y = height - (40 if spec['count'] == 15 else 18)
    for frame, picture in timeline:
        i = frame['index']
        dx, dy = frame['frameOffset']
        world_x, world_y, _ = spec['origin']
        for band, tint in ((0,'#fff2cf'),(rows,'#2b3d37')):
            x, y = i%columns*width, (band+i//columns)*height
            contact.alpha_composite(picture, (x+width//2+dx+world_x, y+origin_y+dy+world_y))
            draw.text((x+4,y+height-15), f'{i * spec["period"]} ms', fill=tint)
    return contact.convert('RGB')


def build(directory, spec, source_art, render, cells, args):
    definition = effects(spec, args.verify_effect_root)
    parts, art = source_art()
    native = f'object/magic/magic{spec["id"]:04d}.img'
    stock_package, _, rows = FIT['package'](FIT['ORIGINAL'])
    row = next(entry for entry in rows if entry['path'].replace('\\','/').casefold() == native)
    stock, compressed = READER.unpack_resource(stock_package, row)
    base_package, base_index, rows = FIT['package'](args.base_data)
    current = next(entry for entry in rows if entry['path'].replace('\\','/').casefold() == native)
    if row != current or READER.unpack_resource(base_package, current) != (stock, compressed):
        raise ValueError('Target package slot differs from the fixed source for ' + native)
    metadata, _ = CODEC['inspect_native'](stock, metadata_only=True)
    frames = metadata['frames']
    if (metadata['version'] != spec['version'] or metadata['directions'] != 1 or metadata['trailingByteLength']
            or len(frames) != spec['count'] or any(f['empty'] or f['pixelMode'] != spec['mode'] for f in frames)):
        raise ValueError('Original native effect container differs: ' + native)
    pictures = {}
    measurements = []
    for frame in frames:
        i = frame['index']
        original = CODEC['decode_native_frame'](stock, frame)
        pictures[i], placement = render(i, original, parts)
        measurements.append({'index':i, 'offset':frame['frameOffset'], 'size':original.size,
                             'sourceAlpha':FIT['coverage'](original.getchannel('A')), 'placement':placement})
    prepared, _, decoded = CODEC['replace_frames'](stock, pictures)
    encoded, _ = CODEC['inspect_native'](prepared, metadata_only=True)
    if (len(stock) != len(prepared) or IO['framing'](stock, frames) != IO['framing'](prepared, encoded['frames'])):
        raise ValueError('Native bitmap framing changed')
    paths, hashes = [], set()
    for before, after, (_, image), record in zip(frames, encoded['frames'], decoded, measurements, strict=True):
        alpha = FIT['coverage'](image.getchannel('A'))
        pixel_hash = after['encodedPixelSha256']
        if (alpha != record['sourceAlpha'] or before['frameOffset'] != after['frameOffset']
                or image.size != tuple(record['size']) or pixel_hash == before['encodedPixelSha256']):
            raise ValueError(f'Native art or visibility changed at {native} {after["index"]}: {alpha}')
        hashes.add(pixel_hash)
        path = IO['png_write'](directory / 'frames' / f'frame-{record["index"]:02d}.png', image, args.check)
        paths.append({'index':record['index'], **path})
        record.update(readbackAlpha=alpha, decoded=path)
    if len(hashes) != spec['count']:
        raise ValueError('Expected every original motion frame to remain individually distinguishable')
    proof = IO['png_write'](directory / 'native-contact.png', contact_sheet(spec, decoded, cells), args.check)
    IO['json_write'](directory / 'render-evidence.json', {'schemaVersion':1, 'nativePath':native,
                     'effects':definition, 'alphaThresholds':[8,32], 'artProvenance':art,
                     'frames':measurements, 'review':proof}, args.check)
    original = {'nativePath':native, 'sourceSha256':IO['digest'](stock), 'sourcePacked':True, 'sourceLoose':False}
    replacement = IO['write'](directory / Path(native).name, prepared, args.check)
    contract = {'schemaVersion':1, 'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage':{'sha256':IO['digest'](base_package)}, 'sourceIndex':{'sha256':IO['digest'](base_index)},
                'items':[{**original, 'sourcePackageEntry':current, 'sourceCompressedSha256':compressed, 'metadata':metadata}]}
    target = directory / args.overlay
    pin = IO['json_write'](target / 'source-contract.json', contract, args.check)
    manifest = target / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion':1, 'purpose':spec['label'], 'sourceContract':pin,
                     'items':[{**original, **replacement, 'frames':paths}]}, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print(f'{native}: {spec["count"]} original frames and their unchanged native effect registration verified.')


def command(directory, spec, source_art, render, cells):
    parser = argparse.ArgumentParser(description=__doc__)
    default = spec['label'] + '-fixture-v1'
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--base-data', type=Path, default=FIT['ORIGINAL'])
    parser.add_argument('--verify-effect-root', type=Path)
    parser.add_argument('--overlay', choices=(default, spec['label']+'-live-v1'), default=default)
    build(directory, spec, source_art, render, cells, parser.parse_args())


if __name__ == '__main__':
    command(HERE, FLASH, flash_art, paint_flash, (121,140))
