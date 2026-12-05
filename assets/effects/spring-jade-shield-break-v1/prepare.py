"""Export and replay the Spring Festival jade protection-ring break."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOADER = HERE.parent/'spring-bubble-break-v1'/'prepare.py'
SHARED = runpy.run_path(str(LOADER))
SOURCE = HERE/'master-v1.png'
SHIELD = HERE.parent/'spring-festival-v1'/'held-shield.png'
HERO = ROOT/'assets/characters/classics-independent-battle-v1/sun-wukong/s.png'
SIDE, POINT, SCALE, CLEAR = 256, (128, 128), 0.47, 64
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('01-impact', 'Hairline cracks', 65, (324, 275), 1.0),
    ('02-split', 'Ring splits', 80, (301, 275), 1.0),
    ('03-scatter', 'Jade scatters', 90, (321, 278), 1.0),
    ('04-fade', 'Chips fade', 140, (300, 278), 0.56),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def generation():
    record = SOURCE.with_name(SOURCE.name+'.generation.json')
    data = json.loads(record.read_bytes())
    if evidence(SOURCE)['sha256'] != data['sha256'] or data['route'] != 'builtin':
        raise ValueError('The archive master does not match the generation record')
    for item in (data['prompt'], data['submission'], data['returnedMetadata'], *data['references']):
        if evidence(ROOT/item['file'])['sha256'] != item['sha256']:
            raise ValueError('Changed generation input: '+item['file'])
    refs = [SHIELD, HERE.parent/'spring-bubble-break-v1'/'02-open.png',
            ROOT/'assets/ui/spring-festival-v4/court-props/ward-stone.png']
    if [r['file'] for r in data['references']] != [item.relative_to(ROOT).as_posix() for item in refs]:
        raise ValueError('The three actual inputs must match the original submission')
    return {**evidence(SOURCE), 'generationRecord': evidence(record), 'actualInputs': data['references']}


def register(cell, center, opacity):
    alpha = cell.getchannel('A').point(lambda pixel: pixel if pixel >= 8 else 0)
    box = alpha.getbbox()
    if not box or min(box[0], box[1], cell.width-box[2], cell.height-box[3]) < 30:
        raise ValueError('Source content is too close to a cell edge')
    cell.putalpha(alpha)
    scaled = cell.resize(tuple(round(size*SCALE) for size in cell.size), RESAMPLE)
    if opacity < 1:
        scaled.putalpha(scaled.getchannel('A').point(lambda pixel: round(pixel*opacity)))
    offset = tuple(target-round(value*SCALE) for target, value in zip(POINT, center, strict=True))
    output = Image.new('RGBA', (SIDE, SIDE))
    output.paste(scaled, offset)
    out_alpha = output.getchannel('A')
    if out_alpha.histogram()[8:] != scaled.getchannel('A').histogram()[8:]:
        raise ValueError('Visible jade pixels were clipped during centering')
    for index, alpha in enumerate(out_alpha.tobytes()):
        if alpha and (index % SIDE-POINT[0])**2+(index//SIDE-POINT[1])**2 <= CLEAR**2:
            raise ValueError('The shield center must remain fully transparent')
    down = output.resize((32, 32), RESAMPLE).getchannel('A')
    if sum(down.histogram()[32:]) < 10:
        raise ValueError('The effect disappears at 32 pixels')
    return output, {'sourceCenterXYInCell': center, 'sourceVisibleLTRBInCell': box,
                    'visibleLTRBAtAlpha8': out_alpha.point(lambda a: 255 if a >= 8 else 0).getbbox(),
                    'alpha16Coverage': sum(out_alpha.histogram()[16:]), 'peakAlpha': out_alpha.getextrema()[1]}


def panel(shield, hero, frames):
    board = Image.new('RGBA', (620, 300), '#254238')
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 131, 619, 299), fill='#f4e6c4')
    font = ImageFont.load_default(size=13)
    draw.text((10, 182), '64 px overlay', font=font, fill='#254238')
    draw.text((10, 255), '32 px overlay', font=font, fill='#254238')
    items = [('Held shield', shield), *((phase[1], frame) for phase,frame in zip(PHASES, frames, strict=True))]
    for i, (label, frame) in enumerate(items):
        x = 144+106*i
        draw.text((x, 10), label, font=font, fill='#ffefcc', anchor='mt')
        board.alpha_composite(frame.resize((104, 104), RESAMPLE), (x-52, 24))
        for tile, center in ((64, 190), (32, 261)):
            avatar = hero.resize((tile, tile), RESAMPLE)
            alpha = avatar.getchannel('A')
            height = alpha.getbbox()[3]
            board.alpha_composite(avatar, (x-tile//2, center+tile//3-height))
            board.alpha_composite(frame.resize((tile,tile), RESAMPLE), (x-tile//2, center-tile//2))
    return board.convert('RGB')


def one_shot(frames):
    output = BytesIO()
    times = [r[2] for r in PHASES]
    frames[0].save(output, 'PNG', save_all=True, append_images=frames[1:], loop=1,
                   duration=times, blend=0, disposal=0, optimize=True)
    data = output.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.info['loop'] != 1:
            raise ValueError('The preview should stop after one complete play')
        for actual, expected, time in zip(ImageSequence.Iterator(decoded), frames, times, strict=True):
            if actual.tobytes() != expected.tobytes() or actual.info['duration'] != time:
                raise ValueError('APNG changed the painted pixels or preview cadence')
    return data


def build(check):
    source = generation()
    atlas = Image.new('RGBA', (SIDE*len(PHASES), SIDE))
    exports, frames = [], []
    with Image.open(SOURCE) as original:
        if original.mode != 'RGBA' or original.size != (1261, 1247):
            raise ValueError('Original painted RGBA canvas has unexpected dimensions')
        for index, (name, _, delay, center, opacity) in enumerate(PHASES):
            x, y = index%2*631, index//2*624
            rect = (x, y, min(x+631,original.width), min(y+624,original.height))
            frame, metrics = register(original.crop(rect), center, opacity)
            dest = (index*SIDE, 0, SIDE, SIDE)
            atlas.paste(frame, dest[:2])
            output = SHARED['png'](HERE/f'{name}.png', frame, check)
            exports.append({**output, **metrics, 'atlasRectXYWH': dest, 'sourceRegionLTRB': rect,
                            'opacityMultiplier': opacity, 'previewDurationMs': delay})
            frames.append(frame)
    coverage = [item['alpha16Coverage'] for item in exports]
    if not coverage[0] > coverage[1] > coverage[2] > coverage[3] > 0 or exports[-1]['peakAlpha'] > 146:
        raise ValueError('The fragments must lose visible mass and fade on the final frame')
    atlas_result = SHARED['png'](HERE/'shield-break-atlas.png', atlas, check)
    with Image.open(HERE/'shield-break-atlas.png') as decoded:
        for entry, frame in zip(exports, frames, strict=True):
            x, y, width, height = entry['atlasRectXYWH']
            if decoded.crop((x, y, x+width, y+height)).tobytes() != frame.tobytes():
                raise ValueError('The atlas does not reslice into the standalone art')
    with Image.open(SHIELD) as shield, Image.open(HERO) as hero:
        preview = SHARED['png'](HERE/'scale-preview.png', panel(shield,hero,frames), check)
    anim = SHARED['write'](HERE/'shield-break-preview.apng', one_shot(frames), check)
    manifest = {
        'schemaVersion': 1, 'pivotTopLeftPx': POINT, 'clearCenterRadiusPx': CLEAR,
        'pivotNormalized': (0.5, 0.5), 'source': source, 'sourceScale': SCALE,
        'frames': exports, 'atlas': atlas_result, 'buildDependencies': [evidence(LOADER)],
        'preview': {'seamInputs': [evidence(SHIELD), evidence(HERO)], 'contact': preview, 'animation': anim,
                    'oneShotMs': sum(item['previewDurationMs'] for item in exports), 'sizesPx': [64, 32]},
        'userVisualAccepted': False,
    }
    SHARED['write'](HERE/'manifest.json', (json.dumps(manifest, indent=2)+'\n').encode(), check)
    print(f'4 RGBA jade shield break phases, clear radius {CLEAR}, exact atlas and 375 ms APNG. Coverage {coverage}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
