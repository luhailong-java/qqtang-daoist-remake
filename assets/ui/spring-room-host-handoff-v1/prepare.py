"""Normalize, register and replay the Spring Festival room host handoff art."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
MASTER = HERE / 'master-v1.png'
RECEIPT = MASTER.with_name(MASTER.name + '.generation.json')
STILL = HERE.parent / 'spring-player-readiness-v1/host.png'
SIZE = 160
PIVOT = (80, 80)
SOURCE_PIVOT = (362, 338)
SCALE = 0.224
NAMES = ('arrival', 'contact', 'settle', 'host-still')
DURATIONS = (85, 105, 110, 160)
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def verify_source():
    meta = json.loads(RECEIPT.read_bytes())
    source = evidence(MASTER)
    if source['sha256'] != meta['sha256'] or meta['route'] != 'builtin':
        raise ValueError('Current master does not match the built-in image receipt')
    for item in (meta['prompt'], meta['submission'], meta['returnedMetadata'], *meta['references']):
        if evidence(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Image input or source record changed: {item["file"]}')
    return {**source, 'receipt': evidence(RECEIPT), 'nativeSize': meta['nativeSize'],
            'prompt': meta['prompt'], 'references': meta['references']}


def export_phase(source, index):
    width = source.width // 3
    box = (index*width, 0, (index+1)*width, source.height)
    sprite = source.crop(box)
    clean_alpha = sprite.getchannel('A').point(lambda n: max(0, min(255, round((n-44)*255/184))))
    bounds = clean_alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], sprite.width-bounds[2], sprite.height-bounds[3]) < 18:
        raise ValueError(f'Isolated source artwork reaches the phase {index} crop')
    sprite.putalpha(clean_alpha)
    sprite = sprite.resize((round(sprite.width*SCALE), round(sprite.height*SCALE)), RESAMPLE)
    offset = tuple(target-round(point*SCALE) for target, point in zip(PIVOT, SOURCE_PIVOT, strict=True))
    frame = Image.new('RGBA', (SIZE,SIZE))
    frame.paste(sprite, offset)
    alpha = frame.getchannel('A')
    if alpha.getextrema() != (0,255) or alpha.histogram()[8:] != sprite.getchannel('A').histogram()[8:]:
        raise ValueError(f'Phase {index} lost transparency or clipped visible pixels')
    return frame, {'sourceRegionLTRB': box, 'sourcePivotInRegionXY': SOURCE_PIVOT,
                   'sourceContentLTRB': bounds, 'exportContentLTRB': alpha.getbbox()}


def host_still():
    with Image.open(STILL) as host:
        if host.mode != 'RGBA' or host.size != (128,128):
            raise ValueError('The existing room host icon has an incompatible canvas')
        rendered = host.resize((106,106), RESAMPLE)
    canvas = Image.new('RGBA', (SIZE,SIZE))
    canvas.paste(rendered, ((SIZE-rendered.width)//2, (SIZE-rendered.height)//2))
    return canvas, {'sourceFrame': evidence(STILL), 'exportContentLTRB': canvas.getchannel('A').getbbox()}


def preview(frames):
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:],
                   duration=DURATIONS, loop=1, blend=0, disposal=0)
    data = buffer.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info['loop'] != 1:
            raise ValueError('Room handoff animation must replay exactly once')
        for i, (frame, duration) in enumerate(zip(frames, DURATIONS, strict=True)):
            decoded.seek(i)
            if decoded.tobytes() != frame.tobytes() or decoded.info['duration'] != duration:
                raise ValueError(f'Preview motion or pixels differ in phase {i}')
    return data


def composite(frame, size, color):
    board = Image.new('RGBA', (size,size), color)
    board.alpha_composite(frame.resize((size,size), RESAMPLE))
    return board.convert('RGB')


def changed(first, second, size, color):
    before, after = (composite(frame, size, color) for frame in (first, second))
    difference = ImageChops.difference(before, after).convert('L')
    return sum(difference.histogram()[16:])


def contact_sheet(frames):
    ivory, jade = '#f5ecd4', '#244939'
    board = Image.new('RGB', (426,242), ivory)
    draw = ImageDraw.Draw(board)
    fonts = [ImageFont.load_default(size=12), ImageFont.load_default(size=11)]
    styles = ((20,60,ivory),(100,36,jade),(153,36,ivory),(206,28,jade))
    for top, size, bg in styles:
        draw.rectangle((3,top,422,top+size), fill=bg)
        draw.text((9,top+size//2), f'{size} px', anchor='lm', font=fonts[1], fill=ivory if bg==jade else jade)
        for index, frame in enumerate(frames):
            middle = 98+92*index
            board.paste(composite(frame,size,bg), (middle-size//2,top))
            if top == 20:
                draw.text((middle,9), NAMES[index], anchor='mm', font=fonts[0], fill=jade)
    return board


def build(check):
    source_record = verify_source()
    with Image.open(MASTER) as source:
        if source.size != (2172,724) or source.mode != 'RGBA' or source.getchannel('A').getextrema() != (0,255):
            raise ValueError('Expected three genuine transparent 724-pixel source cells')
        parts = [export_phase(source, i) for i in range(3)]
    parts.append(host_still())
    frames, info = zip(*parts, strict=True)
    deltas = [changed(a,b,36,bg) for bg in ('#f5ecd4','#244939') for a,b in zip(frames,frames[1:])]
    if min(deltas) < 9:
        raise ValueError(f'An adjacent handoff phase disappears at room badge scale: {deltas}')
    atlas = Image.new('RGBA', (4*SIZE,SIZE))
    records = {}
    for index, (name, frame, metadata) in enumerate(zip(NAMES, frames, info, strict=True)):
        atlas.paste(frame, (index*SIZE,0))
        records[name] = {**SHARED['png'](HERE / f'{name}.png', frame, check), **metadata,
                         'atlasRectXYWH': (index*SIZE,0,SIZE,SIZE)}
    atlas_path = HERE / 'handoff-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for record, frame in zip(records.values(),frames,strict=True):
            x,y,w,h = record['atlasRectXYWH']
            if decoded.crop((x,y,x+w,y+h)).tobytes() != frame.tobytes():
                raise ValueError('Re-cut atlas differs from the individual pose')
    animation_record = SHARED['write'](HERE / 'handoff-preview.apng', preview(frames), check)
    manifest = {'schemaVersion': 1, 'source': source_record, 'stateKey': 'room.ownerId',
                'sourceCodeEvidence': ['server/app.mjs:124', 'src/app.js:203', 'src/festival-hub.css:196'],
                'exportAnchorTopLeftPx': PIVOT, 'sharedSpritesAt160Canvas': records,
                'atlas': atlas_record, 'preview': {**animation_record, 'frames': tuple(zip(NAMES,DURATIONS,strict=True)),
                    'durationMs': sum(DURATIONS), 'playCount': 1, 'reducedMotionFrame': 'host-still'},
                'smallSizeCheck': {'previewCanvasDisplayPx': 36, 'existingRoomIconBoxPx': 19,
                    'visibleGeneratedHostWidthAt36Px': 19, 'crossFrameGrayDeltaPixels': deltas,
                    'scalePreview': SHARED['png'](HERE / 'scale-preview.png', contact_sheet(frames), check)},
                'exportDependencies': [evidence(WRITER)], 'runtimeAdopted': False, 'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest,indent=2)+'\n').encode(), check)
    print(f'3 authored RGBA phases + existing host still, exact atlas and {sum(DURATIONS)} ms APNG; adjacent room-scale differences {deltas}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
