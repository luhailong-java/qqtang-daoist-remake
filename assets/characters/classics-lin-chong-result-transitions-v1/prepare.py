"""Export and verify Lin Chong's two intermediate result sprites."""

import argparse
import io
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NORMALIZER = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(NORMALIZER))
ENDPOINTS = HERE.parent / 'classics-result-poses-v1' / 'lin-chong'
SIZE = SHARED['SIZE']
ANCHOR = SHARED['ANCHOR']
SCALE = 0.248
MASTER_SHA256 = '11947213c13f07fed0283aacc860e92443d6eb9be75b4f1a9b6a794264b82406'
STATES = ('victory', 'defeat')
SOURCE_CELLS = ((0, 0, 887, 887), (887, 0, 1774, 887))
SOURCE_GROUND = ((506, 809), (468, 809))
SOURCE_BOOT = ((420, 809), (384, 809))
PREVIEW_MS = (260, 220, 720)
HEADINGS = ('Start', 'New middle', 'Finish')


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](path.read_bytes())}


def export(name, data, check):
    path = HERE / name
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {name}')
    else:
        path.write_bytes(data)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](data)}


def review_panel(tracks, headings):
    side = 132
    cell_width = 156
    panel = Image.new('RGB', (96 + cell_width*len(headings), 27 + 148*len(tracks)), '#23473c')
    draw = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=14)
    for column, heading in enumerate(headings):
        draw.text((96+column*cell_width+cell_width//2, 7), heading, fill='#f4e5c5', font=font, anchor='mt')
    for row, (state, sprites) in enumerate(tracks):
        y = 30+row*148
        draw.text((12, y+59), state.title(), fill='#f4e5c5', font=font)
        for column, sprite in enumerate(sprites):
            x = 108+column*cell_width
            baseline = y+round(side*ANCHOR[1]/SIZE)
            draw.line((x, baseline, x+side, baseline), fill='#7c9183')
            thumb = sprite.resize((side, side), Image.Resampling.LANCZOS)
            panel.paste(thumb, (x, y), thumb.getchannel('A'))
    return panel


def review_gif(state, sprites):
    panels = [review_panel([(state, [sprite])], (heading,)) for heading, sprite in zip(HEADINGS, sprites, strict=True)]
    stream = io.BytesIO()
    panels[0].save(stream, 'GIF', save_all=True, append_images=panels[1:], loop=0, duration=PREVIEW_MS)
    with Image.open(io.BytesIO(stream.getvalue())) as decoded:
        if decoded.n_frames != len(PREVIEW_MS) or decoded.info.get('loop') != 0:
            raise ValueError(f'Wrong frame count or loop for {state}')
        for index, duration in enumerate(PREVIEW_MS):
            decoded.seek(index)
            if decoded.info.get('duration') != duration:
                raise ValueError(f'Wrong preview timing for {state} frame {index}')
    return stream.getvalue()


def validate_rgba(image):
    if image.mode != 'RGBA' or image.size != (SIZE, SIZE):
        raise ValueError('Expected 256x256 RGBA result sprite')
    alpha = image.getchannel('A')
    bounds = alpha.point(lambda value: 255 if value >= 16 else 0).getbbox()
    if alpha.getextrema() != (0, 255) or not bounds or not 223 <= bounds[3] <= 226:
        raise ValueError('Expected real alpha and an aligned ground at y=224')
    for boot_l, boot_r in ((96, 121), (134, 160)):
        if alpha.crop((boot_l, 218, boot_r, 224)).getextrema()[1] < 192:
            raise ValueError('Boot appears to be off its contact area')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()

    master = HERE / 'master-v1.png'
    references = SHARED['validate_master'](master, MASTER_SHA256)
    atlas = Image.new('RGBA', (2*SIZE, SIZE))
    frames = []
    tracks = []
    seam_inputs = []
    with Image.open(master) as source:
        if source.mode != 'RGBA' or source.size != (1774, 887):
            raise ValueError('Expected the two-column RGBA source')
        for index, state in enumerate(STATES):
            endpoints = []
            for phase, name in (('start', '01'), ('finish', '02')):
                path = ENDPOINTS / f'{state}-{name}.png'
                seam_input = evidence(path)
                if seam_input not in references:
                    raise ValueError(f'Preview endpoint differs from the submitted image input: {path.name}')
                seam_inputs.append({**seam_input, 'outcome': state, 'phase': phase})
                with Image.open(path) as endpoint:
                    validate_rgba(endpoint)
                    endpoints.append(endpoint.copy())
            rect = SOURCE_CELLS[index]
            sprite, source_bound, visible = SHARED['normalize'](source.crop(rect), SOURCE_GROUND[index], SOURCE_BOOT[index], SCALE)
            validate_rgba(sprite)
            if any(sprite.tobytes() == endpoint.tobytes() for endpoint in endpoints):
                raise ValueError(f'Intermediate frame duplicates an endpoint: {state}')
            x = index*SIZE
            atlas.paste(sprite, (x, 0))
            frame = export(f'{state}-mid.png', SHARED['png'](sprite), args.check)
            frames.append({**frame, 'id': f'{state}-mid', 'outcome': state, 'phase': 2, 'size': (SIZE, SIZE),
                           'anchorTopLeftPx': ANCHOR, 'sheetRectTopLeftPx': (x, 0, SIZE, SIZE),
                           'sourceRectLTRB': rect, 'sourceAlpha8BoxLTRB': source_bound,
                           'sourceAnchorXYRelativeToCell': SOURCE_GROUND[index],
                           'sourceBootXYRelativeToCell': SOURCE_BOOT[index], 'visibleTopLeftLTRB': visible})
            tracks.append((state, [endpoints[0], sprite, endpoints[1]]))

    for frame in frames:
        x, y, w, h = frame['sheetRectTopLeftPx']
        if SHARED['sha'](SHARED['png'](atlas.crop((x, y, x+w, y+h)))) != frame['sha256']:
            raise ValueError(f'Atlas does not slice back into the exact {frame["id"]} frame')
    sheet = export('result-mid-2x1.png', SHARED['png'](atlas), args.check)
    contact = export('contact.png', SHARED['png'](review_panel(tracks, HEADINGS)), args.check)
    gifs = [{**export(f'{state}-preview.gif', review_gif(state, sprites), args.check), 'outcome': state}
            for state, sprites in tracks]
    manifest = {
        'schemaVersion': 1, 'type': 'result-intermediate-poses', 'identity': 'lin-chong',
        'anchorTopLeftPx': ANCHOR, 'anchorBottomLeftNormalized': (0.5, 0.125), 'sourceScale': SCALE,
        'master': {**evidence(master), 'size': (1774, 887), 'mode': 'RGBA'},
        'imageInputs': references, 'buildDependencies': [evidence(NORMALIZER)], 'frames': frames,
        'atlas': {**sheet, 'width': 2*SIZE, 'height': SIZE, 'mode': 'RGBA'},
        'preview': {**contact, 'animated': gifs, 'seamInputs': seam_inputs, 'frameMs': PREVIEW_MS},
        'playbackDurationAssigned': False, 'userVisualAccepted': False,
    }
    export('manifest.json', (json.dumps(manifest, indent=2)+'\n').encode('utf-8'), args.check)
    print('2 distinct RGBA intermediate sprites, 2 exact atlas cuts, 4 verified endpoints, 2 three-frame previews')


if __name__ == '__main__':
    main()
