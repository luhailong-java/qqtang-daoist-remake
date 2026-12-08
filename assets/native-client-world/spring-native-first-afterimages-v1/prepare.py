"""Paint three original native motion phases for the four earliest trail registrations."""

import argparse
from math import cos, pi, sin
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
TOOLS = runpy.run_path(str(HERE.parent / 'spring-native-letter-skull-footprints-v1/prepare.py'))
ROOT, IO, CODEC, READER, STARTER, HEART = (
    TOOLS[name] for name in ('ROOT', 'IO', 'CODEC', 'READER', 'STARTER', 'HEART'))
OVERLAY = HERE / 'first-afterimages-loose-transaction-v1'
GEOMETRY = HERE / 'source-geometry.json'
ART = ROOT / 'assets/native-client-ui/entrance-trail-extra-v1/manifest.json'
ITEMS = {120: (1, 'dawn'), 231: (2, 'stars'), 329: (3, 'snow'), 330: (4, 'flame')}
CONFIG = 'object/itemCFG.py'
PALETTES = {'dawn': ('#d57573', '#ffc1a3', '#fff3cf'),
            'stars': ('#b98238', '#fabc55', '#fff4b4'),
            'snow': ('#6cb4cb', '#b1eaf5', '#ecffff')}


def registered(data):
    source = data.decode('gb18030')
    for item, (resource, _) in ITEMS.items():
        regexp = rf'(?m)^\s*{item}\s*:\s*\(\s*[\x22\x27]huanying[\x22\x27]\s*,\s*{resource}\s*,'
        if len(re.findall(regexp, source)) != 1:
            raise ValueError(f'The active afterimage registration changed at {item}')


def source_geometry():
    ui = IO['read'](ART)
    items, originals = [], {}
    with ZipFile(STARTER['ARCHIVE']) as archive:
        prefix = STARTER['PREFIX']
        registered(archive.read(prefix + CONFIG))
        raw_index = archive.read(prefix + 'data/object.idx')
        size = archive.getinfo(prefix + 'data/object.pkg').file_size
        packed = {row['path'].replace('\\', '/').casefold() for row in READER.parse_index(raw_index, size)['entries']}
        for item, (resource, identity) in ITEMS.items():
            key = f'object/huanying/huanying{resource}_stand.img'
            if key in packed:
                raise ValueError(f'Unexpected indexed copy of the original trail {key}')
            own_icon, = (row for row in ui['items'] if row['category'] == 'huanying'
                         and row['itemId'] == item and row['resourceNumber'] == resource)
            record = {key: own_icon[key] for key in ('file', 'sha256')}
            if IO['record'](ROOT / record['file']) != record:
                raise ValueError(f'The authored inventory design changed for item {item}')
            source = archive.read(prefix + key)
            meta, _ = CODEC['inspect_native'](source, metadata_only=True)
            if ((meta['version'], meta['directions'], meta['declaredCanvas'], meta['frameCount']) !=
                    (65536, 1, [25, 50], 3) or len({slot['encodedPixelSha256'] for slot in meta['frames']}) != 3
                    or any(slot['empty'] or slot['pixelMode'] != 3 for slot in meta['frames'])):
                raise ValueError(f'Unexpected native trail layout at {key}')
            slots = []
            for slot in meta['frames']:
                picture = CODEC['decode_native_frame'](source, slot)
                strength = picture.getchannel('A')
                slots.append({'index': slot['index'], 'size': list(picture.size), 'offset': slot['frameOffset'],
                              'peakAlpha': strength.getextrema()[1], 'occupancy': IO['measure'](picture),
                              'sparkWindows': [] if identity == 'flame' else HEART['clusters'](strength)})
            items.append({'nativePath': key, 'nativePaths': [key], 'itemId': item, 'identity': identity,
                          'sourceSha256': IO['digest'](source), 'metadata': meta,
                          'nonPixelChunks': IO['framing'](source, meta['frames']), 'originalIcon': record, 'slots': slots})
            originals[key] = source
        exe = IO['digest'](archive.read(prefix + 'Client.exe'))
    return {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'clientExeSha256': exe,
            'items': items}, originals


def spark(shape, identity, budget):
    w, h = shape
    image = Image.new('RGBA', shape)
    draw = ImageDraw.Draw(image)
    border, light, core = PALETTES[identity]
    cx, cy = (w - 1) / 2, (h - 1) / 2
    if min(w, h) <= 2:
        draw.rectangle((0, 0, w - 1, h - 1), fill=light)
    elif identity == 'snow' and w >= 7:
        for i in range(6):
            angle = i * pi / 3 + pi / 6
            x, y = cx + cx * cos(angle), cy + cy * sin(angle)
            draw.line((cx, cy, x, y), fill=light)
            for side in (-1, 1):
                xx, yy = x - max(2.0, cx * .45) * cos(angle + side * pi / 3), y - max(2.0, cy * .45) * sin(angle + side * pi / 3)
                draw.line((x, y, xx, yy), fill=border)
        draw.point((round(cx), round(cy)), fill=core)
    else:
        small_x = max(.5, w * (.23 if identity == 'dawn' else .16))
        small_y = max(.5, h * (.12 if identity == 'dawn' else .18))
        draw.polygon([(cx, 0), (cx + small_x, cy - small_y), (w - 1, cy),
                      (cx + small_x, cy + small_y), (cx, h - 1), (cx - small_x, cy + small_y),
                      (0, cy), (cx - small_x, cy - small_y)], fill=border)
        draw.line((cx, 1, cx, h - 2), fill=light)
        draw.line((1, cy, w - 2, cy), fill=light)
        draw.point((round(cx), round(cy)), fill=core)
    pixels = [(x,y) for y in range(h) for x in range(w) if image.getpixel((x,y))[3]]
    keep = max(budget, min(len(pixels), round(budget * 1.12)))
    ordered = sorted(pixels, key=lambda p: ((p[0] - cx) / w)**2 + ((p[1] - cy) / h)**2)
    for point in ordered[keep:]:
        draw.point(point, fill=(*image.getpixel(point)[:3], 24))
    return image


def shape(points):
    vertices = []
    for i, a in enumerate(points):
        p = points[i - 1]
        b = points[(i + 1) % len(points)]
        q = points[(i + 2) % len(points)]
        for step in range(9):
            t = step / 9
            vertices.append(tuple(0.5 * (2*x + (-w+y)*t + (2*w-5*x+4*y-z)*t*t
                                         + (-w+3*x-3*y+z)*t*t*t)
                                  for w, x, y, z in zip(p, a, b, q, strict=True)))
    return vertices


def fire(row):
    phase = row['index']
    w, h = row['size']
    area = Image.new('RGBA', (w * 4, h * 4))
    canvas = ImageDraw.Draw(area)
    tongue = (0.34, 0.58, 0.49)[phase]
    stages = [
        ((.03,.73),(.27,.40),(.29,.18),(tongue,.01),(.62,.38),(.86,.21),(.80,.45),(.99,.58),(.95,.87),(.68,.99),(.29,.97)),
        ((.05,.76),(.31,.55),(.46,.18),(.57,.49),(.77,.34),(.72,.51),(.93,.69),(.83,.91),(.58,.97),(.28,.88)),
        ((.22,.80),(.41,.59),(.45,.38),(.58,.61),(.74,.52),(.78,.70),(.67,.89),(.44,.93)),
        ((.34,.83),(.44,.70),(.56,.60),(.64,.75),(.60,.86),(.47,.89)),
    ]
    colors = ((177,57,43,103), (238,113,40,151), (255,181,69,183), (255,237,157,183))
    for points, color in zip(stages, colors, strict=True):
        canvas.polygon([(x * (w * 4 - 1), y * (h * 4 - 1)) for x, y in shape(points)], fill=color)
    result = area.convert('RGBa').resize((w, h), Image.Resampling.LANCZOS).convert('RGBA')
    result.putalpha(result.getchannel('A').point(lambda value: min(value, row['peakAlpha'])))
    return result


def palette_frame(entry, row):
    if entry['identity'] == 'flame':
        return fire(row)
    canvas = Image.new('RGBA', tuple(row['size']))
    for cluster in row['sparkWindows']:
        left, top, right, bottom = cluster['box']
        glyph = spark((right - left, bottom - top), entry['identity'], cluster['pixels'])
        canvas.alpha_composite(glyph, (left, top))
    return canvas


def render(entry, check):
    if IO['record'](ROOT / entry['originalIcon']['file']) != entry['originalIcon']:
        raise ValueError('The project art reference has changed')
    source = bytearray(entry['metadata']['byteLength'])
    for header in entry['nonPixelChunks']:
        start = header['offset']
        data = bytes.fromhex(header['hex'])
        source[start:start + len(data)] = data
    pictures = {row['index']: palette_frame(entry, row) for row in entry['slots']}
    payload, _, decoded = CODEC['replace_frames'](bytes(source), pictures)
    meta, _ = CODEC['inspect_native'](payload, metadata_only=True)
    if (IO['framing'](payload, meta['frames']) != entry['nonPixelChunks']
            or len({frame['encodedPixelSha256'] for frame in meta['frames']}) != 3):
        raise ValueError(f'Trail framing or phase identity changed at {entry["nativePath"]}')
    folder = HERE / str(entry['itemId'])
    frames = []
    for (slot, picture), evidence in zip(decoded, entry['slots'], strict=True):
        if (slot['frameOffset'] != evidence['offset'] or
                picture.getchannel('A').getextrema()[1] != evidence['peakAlpha']):
            raise ValueError(f'Trail offset or peak alpha changed at {entry["nativePath"]}/{slot["index"]}')
        measured = IO['measure'](picture)['32']
        stock = evidence['occupancy']['32']
        if measured['bounds'] is None or not .56 <= measured['visiblePixels'] / stock['visiblePixels'] <= 1.32:
            raise ValueError(f'Trail strong extent changed at {entry["nativePath"]}/{slot["index"]}: {measured}')
        frame = IO['png_write'](folder / f'frame-{slot["index"]:02}.png', picture, check)
        frames.append({'index': slot['index'], **frame, 'nativeOffset': slot['frameOffset'], 'strongAlpha': measured})
    native = IO['write'](folder / Path(entry['nativePath']).name, payload, check)
    common = {'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'],
              'sourcePacked': False, 'sourceLoose': True}
    return {**common, **native, 'frames': frames}, {**common, 'metadata': entry['metadata']}, decoded


def review(items, check):
    board = Image.new('RGBA', (772, 470), '#243e37')
    draw = ImageDraw.Draw(board)
    for i, (label, bank) in enumerate(items):
        for slot, picture in bank:
            screen = Image.new('RGBA', (25, 50))
            screen.alpha_composite(picture, tuple(slot['frameOffset']))
            x, y = i * 190 + 39, slot['index'] * 150 + 3
            board.alpha_composite(screen.resize((75, 150), Image.Resampling.NEAREST), (x, y))
            draw.text((x + 81, y + 84), f'{label} {slot["index"] + 1}', fill='#ffedc3')
    return IO['png_write'](HERE / 'native-contact.png', board, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--client-root', type=Path)
    args = parser.parse_args()
    if args.capture or args.fixture:
        geometry, originals = source_geometry()
        IO['json_write'](GEOMETRY, geometry, args.check or not args.capture)
    geometry = IO['read'](GEOMETRY)
    items, contracts, gallery = [], [], []
    for entry in geometry['items']:
        item, contract, bank = render(entry, args.check)
        items.append(item)
        contracts.append(contract)
        gallery.append((entry['identity'], bank))
    contract = IO['json_write'](OVERLAY / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': geometry['sourceArchiveSha256'], 'items': contracts}, args.check)
    manifest = OVERLAY / 'manifest.json'
    output = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
                             'sourceContract': contract, 'sourceGeometry': IO['record'](GEOMETRY),
                             'preview': review(gallery, args.check), 'items': items}, args.check)
    if args.fixture:
        TOOLS['fixture'](manifest, output, originals, args.check, output=OVERLAY)
    if args.client_root:
        registered((args.client_root / CONFIG).read_bytes())
        HEART['verify_client'](args.client_root, geometry, items)
    print('Four native trails and 12 occupied phases.')


if __name__ == '__main__':
    main()
