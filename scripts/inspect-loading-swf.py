"""Bounded inert-data SWF6 shape/display-list inspector; never a Flash interpreter.

The exact pinned Loading.swf is the only source accepted. Source previews use
flattened quadratic contours and supersampled Pillow masks, not Flash execution.
"""
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import struct
import zlib

import numpy as np
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/loading-movie-v1'
SOURCE = ROOT / '.artifacts/startup-surfaces-20261129/Loading.swf'
SOURCE_SHA = 'c1042c8dd4fbd31d29f65c6a3cc3edfed6b4d520ece1813938456044d44af0ea'
SPEC = 'https://open-flash.github.io/mirrors/swf-spec-19.pdf'


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def save(path, data, check=False):
    require(path.resolve().is_relative_to(HERE.resolve()), 'Inspector output escaped loading batch')
    if check:
        require(path.read_bytes() == data, 'Read-only loading source replay differs: ' + str(path))
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def json_save(path, value, check=False):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def png_save(path, picture, check=False):
    import io
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    return ref(path)


class Bits:
    def __init__(self, data, bit=0):
        self.data, self.bit = data, bit

    @property
    def pos(self):
        require(self.bit % 8 == 0, 'Unaligned byte cursor')
        return self.bit // 8

    def u(self, count):
        require(0 <= count <= 64 and self.bit + count <= len(self.data) * 8, 'Truncated bit field')
        value = 0
        for _ in range(count):
            value = (value << 1) | ((self.data[self.bit // 8] >> (7 - self.bit % 8)) & 1)
            self.bit += 1
        return value

    def s(self, count):
        value = self.u(count)
        return value - (1 << count) if count and value & (1 << (count - 1)) else value

    def align(self):
        self.bit = (self.bit + 7) // 8 * 8

    def take(self, count):
        pos = self.pos
        require(pos + count <= len(self.data), 'Truncated byte field')
        self.bit += count * 8
        return self.data[pos:pos + count]

    def byte(self):
        return self.take(1)[0]

    def word(self):
        return struct.unpack('<H', self.take(2))[0]

    def rect(self):
        n = self.u(5)
        values = [self.s(n) for _ in range(4)]
        self.align()
        return values

    def matrix(self):
        a = d = 1.0
        b = c = 0.0
        if self.u(1):
            n = self.u(5)
            a, d = self.s(n) / 65536, self.s(n) / 65536
        if self.u(1):
            n = self.u(5)
            b, c = self.s(n) / 65536, self.s(n) / 65536
        n = self.u(5)
        tx, ty = self.s(n), self.s(n)
        self.align()
        return [a, b, c, d, tx, ty]

    def cxform(self):
        add, mult, n = self.u(1), self.u(1), self.u(4)
        values = [self.s(n) for _ in range(4)] if mult else [256] * 4
        offsets = [self.s(n) for _ in range(4)] if add else [0] * 4
        self.align()
        return {'multiply256': values, 'add': offsets}


def swf_envelope(data):
    require(data[:3] == b'CWS' and data[3] == 6, 'Only bounded CWS6 is supported')
    declared = struct.unpack_from('<I', data, 4)[0]
    require(20 <= declared <= 16 * 1024 * 1024, 'Unbounded SWF declared size')
    decoder = zlib.decompressobj()
    body = decoder.decompress(data[8:], declared + 1)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
            'Incomplete zlib stream or trailing compressed data')
    require(len(body) + 8 == declared, 'SWF FileLength differs from decompressed extent')
    bits = Bits(body)
    rectangle = bits.rect()
    rect_bytes = body[:bits.pos]
    fps, frames = bits.word(), bits.word()
    tags = []
    while bits.pos < len(body):
        start = bits.pos
        head = bits.word()
        kind, size = head >> 6, head & 63
        if size == 63:
            size = struct.unpack('<I', bits.take(4))[0]
        payload_start = bits.pos
        payload = bits.take(size)
        tags.append({'type': kind, 'offset': start + 8, 'payloadOffset': payload_start + 8,
                     'length': size, 'payload': payload})
        if kind == 0:
            require(size == 0 and bits.pos == len(body), 'End tag has payload or unparsed tail')
            break
    require(tags and tags[-1]['type'] == 0, 'No final End tag')
    return {'signature': 'CWS', 'version': 6, 'fileLength': declared,
            'rectTwips': rectangle, 'rectBytesHex': rect_bytes.hex(), 'fpsRaw8_8': fps,
            'fps': fps / 256, 'frameCount': frames, 'tags': tags}


def styles(bits, shape_version, allow_bitmap=False):
    def count():
        size = bits.byte()
        return bits.word() if size == 255 and shape_version >= 2 else size

    def color():
        return [*bits.take(3), bits.byte() if shape_version == 3 else 255]

    fills = []
    for _ in range(count()):
        kind = bits.byte()
        if kind == 0:
            fills.append({'type': 0, 'color': color()})
        elif kind in (64, 65) and allow_bitmap:
            fills.append({'type': kind, 'bitmapId': bits.word(), 'matrix': bits.matrix()})
        else:
            require(kind in (16, 18), 'Unrecognized source fill style ' + str(kind))
            matrix = bits.matrix()
            flags = bits.byte()
            require(flags >> 4 == 0, 'Unexpected newer gradient mode in bounded SWF6')
            stops = [[bits.byte(), color()] for _ in range(flags & 15)]
            require(stops, 'Gradient has no stops')
            fills.append({'type': kind, 'matrix': matrix, 'stops': stops})
    lines = [{'width': bits.word(), 'color': color()} for _ in range(count())]
    return fills, lines


def shape(payload, kind, allow_bitmap=False):
    bits = Bits(payload)
    identity, bounds = bits.word(), bits.rect()
    version = {2: 1, 22: 2, 32: 3}[kind]
    fills, lines = styles(bits, version, allow_bitmap)
    fill_bits, line_bits = bits.u(4), bits.u(4)
    f0 = f1 = line = x = y = fill_base = line_base = 0
    edges, changes = [], 0
    while True:
        if bits.u(1):
            straight, n = bits.u(1), bits.u(4) + 2
            control = None
            if straight:
                if bits.u(1):
                    dx, dy = bits.s(n), bits.s(n)
                elif bits.u(1):
                    dx, dy = 0, bits.s(n)
                else:
                    dx, dy = bits.s(n), 0
                end = (x + dx, y + dy)
            else:
                control = (x + bits.s(n), y + bits.s(n))
                end = (control[0] + bits.s(n), control[1] + bits.s(n))
            require(f0 <= len(fills) and f1 <= len(fills) and line <= len(lines), 'Bad source style index')
            edges.append({'start': [x, y], 'end': list(end), 'control': control,
                          'fill0': f0, 'fill1': f1, 'line': line})
            x, y = end
        else:
            flags = bits.u(5)
            if flags == 0:
                break
            changes += 1
            if flags & 1:
                n = bits.u(5)
                x, y = bits.s(n), bits.s(n)
            if flags & 2:
                value = bits.u(fill_bits)
                f0 = value + fill_base if value else 0
            if flags & 4:
                value = bits.u(fill_bits)
                f1 = value + fill_base if value else 0
            if flags & 8:
                value = bits.u(line_bits)
                line = value + line_base if value else 0
            if flags & 16:
                require(version >= 2, 'NewStyles in old DefineShape')
                bits.align()
                new_fills, new_lines = styles(bits, version, allow_bitmap)
                fill_base, line_base = len(fills), len(lines)
                fills += new_fills
                lines += new_lines
                fill_bits, line_bits = bits.u(4), bits.u(4)
    bits.align()
    require(bits.pos == len(payload), 'Unparsed shape bytes')
    return {'id': identity, 'tagType': kind, 'bounds': bounds, 'fills': fills, 'lines': lines,
            'edges': edges, 'styleChangeCount': changes}


def place(payload, dictionary, display):
    bits = Bits(payload)
    flags, depth = bits.byte(), bits.word()
    require(not flags & 0x80, 'ClipActions are not a visual-only timeline')
    require(not flags & 0x40, 'Source clipping mask needs explicit support')
    obj = dict(display.get(depth, {})) if flags & 1 else {}
    if flags & 2:
        obj['characterId'] = bits.word()
    if flags & 4:
        obj['matrix'] = bits.matrix()
    if flags & 8:
        obj['colorTransform'] = bits.cxform()
    if flags & 16:
        obj['ratio'] = bits.word()
    if flags & 32:
        name = bytearray()
        while True:
            value = bits.byte()
            if not value:
                break
            name.append(value)
        obj['nameHex'] = name.hex()
    require(bits.pos == len(payload), 'Unparsed PlaceObject2 payload')
    require(obj.get('characterId') in dictionary and 'matrix' in obj, 'Invalid display-list placement')
    display[depth] = obj
    return {'depth': depth, 'flags': flags, **obj}


def source_parse():
    data = SOURCE.read_bytes()
    require(len(data) == 24589 and sha(data) == SOURCE_SHA, 'Pinned Loading.swf source differs')
    envelope = swf_envelope(data)
    require(envelope['rectTwips'] == [0, 8000, 0, 7000] and envelope['rectBytesHex'] == '70000fa00000dac0'
            and envelope['fpsRaw8_8'] == 1536 and envelope['frameCount'] == 15, 'Pinned source geometry/rate differs')
    counts = Counter(t['type'] for t in envelope['tags'])
    require(counts == {9: 1, 22: 3, 26: 34, 2: 15, 32: 2, 1: 15, 0: 1}, 'Pinned source tag census differs')
    dictionary, display, frames, placements = {}, {}, [], []
    background = None
    for tag in envelope['tags']:
        kind, payload = tag['type'], tag['payload']
        if kind in (2, 22, 32):
            value = shape(payload, kind)
            require(value['id'] not in dictionary, 'Duplicate source CharacterId')
            dictionary[value['id']] = value
        elif kind == 26:
            placements.append(place(payload, dictionary, display))
        elif kind == 9:
            require(len(payload) == 3, 'Bad SetBackgroundColor')
            background = list(payload)
        elif kind == 1:
            require(not payload, 'ShowFrame payload')
            frames.append(json.loads(json.dumps(display)))
    require(len(frames) == 15 and background == [255] * 3, 'Incomplete source frame/background parse')
    return envelope, dictionary, frames, placements, background


def flattened(edge):
    start, end = edge['start'], edge['end']
    if edge['control'] is None:
        return [tuple(start), tuple(end)]
    control = edge['control']
    steps = max(4, min(24, math.ceil((math.dist(start, control) + math.dist(control, end)) / 100)))
    return [((1-t)**2 * start[0] + 2*(1-t)*t*control[0] + t*t*end[0],
             (1-t)**2 * start[1] + 2*(1-t)*t*control[1] + t*t*end[1])
            for t in (i / steps for i in range(steps + 1))]


def contours(edges):
    outgoing = defaultdict(list)
    for start, points in edges:
        outgoing[tuple(start)].append(points)
    paths, unclosed = [], 0
    while outgoing:
        start = next(iter(outgoing))
        point, polygon = start, []
        while point in outgoing:
            segment = outgoing[point].pop()
            if not outgoing[point]:
                del outgoing[point]
            polygon.extend(segment[:-1])
            point = tuple(segment[-1])
            if point == start:
                break
        polygon.append(point)
        if point != start:
            unclosed += 1
        paths.append(polygon)
    return paths, unclosed


def transform(point, matrix):
    a, b, c, d, tx, ty = matrix
    return ((a*point[0] + c*point[1] + tx) / 20, (b*point[0] + d*point[1] + ty) / 20)


def tint(color, cx):
    return tuple(max(0, min(255, round(c*m/256 + n))) for c, m, n in
                 zip(color, cx['multiply256'], cx['add']))


def render_source(dictionary, display, background):
    scale = 2
    canvas = Image.new('RGBA', (800, 700), tuple(background) + (255,) if background is not None else (0,0,0,0))
    unclosed = 0
    default_cx = {'multiply256': [256]*4, 'add': [0]*4}
    for depth in sorted(display, key=int):
        obj = display[depth]
        value = dictionary[obj['characterId']]
        matrix, cx = obj['matrix'], obj.get('colorTransform', default_cx)
        by_fill = defaultdict(list)
        for edge in value['edges']:
            points = flattened(edge)
            if edge['fill1']:
                by_fill[edge['fill1']].append((edge['start'], points))
            if edge['fill0']:
                by_fill[edge['fill0']].append((edge['end'], list(reversed(points))))
        for number in sorted(by_fill):
            paths, broken = contours(by_fill[number])
            unclosed += broken
            mask = Image.new('1', canvas.size)
            for path in paths:
                part = Image.new('1', canvas.size)
                coordinates = [tuple(v*scale for v in transform(point, matrix)) for point in path]
                if len(coordinates) >= 3:
                    ImageDraw.Draw(part).polygon(coordinates, fill=1)
                    mask = ImageChops.logical_xor(mask, part)
            fill = value['fills'][number - 1]
            if fill['type'] == 0:
                texture = Image.new('RGBA', canvas.size, tint(fill['color'], cx))
            else:
                # Diagnostic gradient evaluation; not a claim of exact Flash rasterisation.
                a, b, c, d, tx, ty = matrix
                outer = np.array([[a,c,tx],[b,d,ty],[0,0,1]], dtype=float)
                a, b, c, d, tx, ty = fill['matrix']
                inner = np.array([[a,c,tx],[b,d,ty],[0,0,1]], dtype=float)
                inv = np.linalg.inv(outer @ inner)
                yy, xx = np.mgrid[0:700,0:800]
                gx = inv[0,0]*(xx+.5)*10 + inv[0,1]*(yy+.5)*10 + inv[0,2]
                gy = inv[1,0]*(xx+.5)*10 + inv[1,1]*(yy+.5)*10 + inv[1,2]
                fraction = (gx + 16384) / 32768 if fill['type'] == 16 else np.hypot(gx,gy) / 16384
                positions = [s[0] for s in fill['stops']]
                colors = [tint(s[1], cx) for s in fill['stops']]
                rgba = np.stack([np.interp(np.clip(fraction*255,0,255),positions,[c[k] for c in colors])
                                 for k in range(4)],axis=2).round().astype('uint8')
                texture = Image.fromarray(rgba)
            texture.putalpha(ImageChops.multiply(texture.getchannel('A'), mask.convert('L')))
            canvas.alpha_composite(texture)
        for edge in value['edges']:
            if edge['line']:
                line = value['lines'][edge['line']-1]
                points = [tuple(v*scale for v in transform(point, matrix)) for point in flattened(edge)]
                layer = Image.new('RGBA',canvas.size)
                width = max(1, round(line['width']*math.hypot(matrix[0],matrix[1])*scale/20))
                ImageDraw.Draw(layer).line(points, fill=tint(line['color'],cx), width=width)
                canvas.alpha_composite(layer)
    return canvas.resize((400,350),Image.Resampling.LANCZOS), unclosed


def run(check=False):
    envelope, dictionary, frames, placements, background = source_parse()
    previews, broken = [], []
    contact = Image.new('RGB',(2000,1050),'#e9e3d7')
    draw = ImageDraw.Draw(contact)
    for index, display in enumerate(frames):
        picture, unclosed = render_source(dictionary,display,background)
        path = HERE/'source-preview'/f'phase-{index:02}.png'
        previews.append({'phase':index,**png_save(path,picture,check)})
        broken.append(unclosed)
        contact.paste(picture.convert('RGB'),((index%5)*400,(index//5)*350))
        draw.text(((index%5)*400+6,(index//5)*350+6),f'source {index:02}',fill='#a44422')
    contact_ref = png_save(HERE/'source-contact-15.png',contact,check)
    summary = {k:v for k,v in envelope.items() if k!='tags'}
    summary.update({'source':ref(SOURCE),'sourceByteLength':24589,'sourceTagCounts':dict(Counter(t['type'] for t in envelope['tags'])),
        'tagRecords':[{k:v for k,v in t.items() if k!='payload'}|{'payloadSha256':sha(t['payload'])} for t in envelope['tags']],
        'shapeCount':len(dictionary),'shapeFillTypeCounts':dict(Counter(f['type'] for s in dictionary.values() for f in s['fills'])),
        'placements':placements,'frames':frames,'sourceFrames':previews,'sourceContact':contact_ref,
        'displayObjectNamesPresent':any('nameHex' in p for p in placements),'clipActionsPresent':False,
        'scriptButtonSpriteImportSoundVideoTagsPresent':False,'embeddedTimelineVisualOnly':True,
        'externalHostControlAndLoopPolicyVerified':False,'actualOriginalSpeedVerified':False,
        'diagnosticUnclosedContourCounts':broken,'sourceRasterMethod':'Pure data: flattened quadratics, even-odd Pillow masks2x; diagnostic only, exact Flash antialias/caps/gradient agreement unverified',
        'originalProgramsExecuted':False,'guiOrBrowserUsed':False,'visualAccepted':False})
    json_save(HERE/'source-inspection.json',summary,check)
    return summary


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    result=run(args.check)
    print(json.dumps({k:result[k] for k in ('rectTwips','fpsRaw8_8','fps','frameCount','shapeCount','shapeFillTypeCounts','displayObjectNamesPresent','diagnosticUnclosedContourCounts')},ensure_ascii=False))
