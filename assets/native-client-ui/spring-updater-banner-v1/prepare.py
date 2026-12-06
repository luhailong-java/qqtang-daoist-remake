"""Export an original updater background and verify its native DIB envelope."""

import argparse
import json
import runpy
import struct
from math import ceil, floor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(HELPER))
STARTUP = ROOT / 'assets/ui/spring-festival-entry-controls-v1/startup/startup-4x3.png'
ARENA = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
WORDMARK = ROOT / 'assets/branding/linghu-wordmark-v1.png'
MASTER = HERE / 'master.png'
RECEIPT = HERE / 'master.png.generation.json'
CONTRACT = HERE / 'source-contract.json'
LAYOUT = (486, 305)
TITLE_BOX = (101, 9, 385, 91)
MIST_FROM = 74
QUIET_FROM = 110
EDGE_GUARD = 7
RESAMPLE = Image.Resampling.LANCZOS
PARCHMENT_START = (250, 244, 226)
PARCHMENT_END = (242, 234, 211)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def load_master():
    token = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    refs = [evidence(STARTUP), evidence(ARENA)]
    master = evidence(MASTER)
    if (token['references'] != [item['file'] for item in refs] or token['sha256'] != master['sha256']
            or token['route'] != 'openai_images_api' or token['model_requested'] != 'gpt-image-2.6-sunburst'
            or token['quality_requested'] != 'max'):
        raise ValueError('Source PNG does not match its actual generation and reference records')
    with Image.open(MASTER) as image:
        if image.width < LAYOUT[0] or image.height < LAYOUT[1]:
            raise ValueError('Master resolution is too low for the native window')
        if 'A' in image.getbands() and image.getchannel('A').getextrema() != (255, 255):
            raise ValueError('The updater background should be full-page opaque artwork')
        canvas = ImageOps.fit(image.convert('RGB'), LAYOUT, method=RESAMPLE, centering=(0.5, 0))
    return canvas, {**master, 'references': refs, 'receipt': evidence(RECEIPT),
                    'prompt': evidence(HERE / 'prompt.txt')}


def background(canvas):
    width, height = canvas.size
    matte = Image.new('RGB', canvas.size)
    rows = ImageDraw.Draw(matte)
    transition = Image.new('L', canvas.size, 0)
    mask = ImageDraw.Draw(transition)
    for y in range(height):
        blend = max(0, y - QUIET_FROM) / (height - QUIET_FROM - 1)
        color = tuple(round(first + (last - first) * blend)
                      for first, last in zip(PARCHMENT_START, PARCHMENT_END, strict=True))
        fade = max(0.0, min(1.0, (y - MIST_FROM) / (QUIET_FROM - MIST_FROM)))
        rows.line((0, y, width - 1, y), fill=color)
        mask.line((0, y, width - 1, y), fill=round(255 * fade * fade * (3 - 2 * fade)))
    return Image.composite(matte, canvas, transition)


def place_wordmark(canvas):
    with Image.open(WORDMARK) as mark:
        title = mark.convert('RGBA')
    alpha = title.getchannel('A').point(lambda n: 255 if n >= 8 else 0)
    title = title.crop(alpha.getbbox())
    left, top, right, bottom = TITLE_BOX
    title.thumbnail((right - left, bottom - top), RESAMPLE)
    x = left + (right - left - title.width) // 2
    y = top + (bottom - top - title.height) // 2
    canvas.paste(title, (x, y), title)
    return (x, y, x + title.width, y + title.height)


def inspect_quiet_area(canvas, dialog):
    width, height = LAYOUT
    _, _, dlu_width, dlu_height = dialog['templateRectDluXYWH']
    safe = []
    for statement in dialog['controls']:
        left, top, w, h = statement['dluXYWH']
        box = (max(0, floor(left * width / dlu_width) - EDGE_GUARD),
               max(0, floor(top * height / dlu_height) - EDGE_GUARD),
               min(width, ceil((left + w) * width / dlu_width) + EDGE_GUARD),
               min(height, ceil((top + h) * height / dlu_height) + EDGE_GUARD))
        variation = canvas.crop(box).convert('L').getextrema()
        if box[1] < QUIET_FROM or variation[0] < 225 or variation[1] - variation[0] > 7:
            raise ValueError(f'Control {statement["id"]} failed the matte reservation')
        safe.append({'id': statement['id'], 'canvasLTRB': box, 'lumaRange': variation,
                     'templateRectDluXYWH': statement['dluXYWH']})
    return safe


def native_dib(art, contract):
    head = struct.pack('<IiiHHIIiiII', contract['headerBytes'], contract['width'], contract['height'],
                       contract['planes'], contract['bitsPerPixel'], contract['compression'],
                       contract['declaredImageBytes'], contract['xPixelsPerMeter'], contract['yPixelsPerMeter'],
                       contract['colorsUsed'], contract['importantColors'])
    raster = art.tobytes('raw', 'BGRX', contract['strideBytes'], -1)
    if len(raster) != contract['pixelBytes'] or any(raster[3::4]):
        raise ValueError('DIB pixel bytes or reserved fourth channel changed')
    data = head + raster + bytes(contract['trailingPaddingBytes'])
    restored = Image.frombytes('RGB', art.size, raster, 'raw', 'BGRX', contract['strideBytes'], -1)
    if (len(data) != contract['resourceBytes'] or restored.tobytes() != art.tobytes()
            or data[-contract['trailingPaddingBytes']:] != bytes(contract['trailingPaddingBytes'])):
        raise ValueError('Exact native DIB payload or raster round-trip failed')
    return data


def contact(canvas, safe, title):
    width, height = LAYOUT
    margin, top = 10, 34
    panel = Image.new('RGB', (2 * width + margin * 3, height + top + margin), '#23463d')
    text = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=13)
    offset = width + 2 * margin
    text.text((margin, 10), 'Original artwork / 486 x 305', fill='#f4efe0', font=font)
    text.text((offset, 10), 'Dialog 102 / proportional control reservation', fill='#f4efe0', font=font)
    panel.paste(canvas, (margin, top))
    panel.paste(canvas, (offset, top))
    boxes = [(title, '#14715b', 'wordmark')]
    boxes.extend((row['canvasLTRB'], '#52635d', str(row['id'])) for row in safe)
    for (left, upper, right, lower), color, name in boxes:
        text.rectangle((offset+left, top+upper, offset+right-1, top+lower-1), outline=color, width=1)
        text.text((offset+left+5, top+upper+4), name, fill=color, font=font)
    return panel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    contract = json.loads(CONTRACT.read_bytes())
    bitmap = contract['bitmap']
    if (tuple(bitmap['resourcePath']) != (2, 130, 2052)
            or LAYOUT != (bitmap['width'], bitmap['height'])
            or bitmap['unusedByteValue'] != 0 or bitmap['trailingPaddingValue'] != 0):
        raise ValueError('Unexpected contract for the updater bitmap')
    if contract['runtimeBitmapOriginVerified'] or contract['proprietaryExecutableIsBuildInput']:
        raise ValueError('This pack uses the source only for fixed metadata')
    canvas, source = load_master()
    canvas = background(canvas)
    title = place_wordmark(canvas)
    safe = inspect_quiet_area(canvas, contract['dialog'])
    data = native_dib(canvas, bitmap)
    outputs = [
        SHARED['png'](HERE / 'background-486x305.png', canvas, check),
        {**SHARED['write'](HERE / 'updater-background.dib', data, check), 'size': list(LAYOUT),
         'nativeBitmapBytes': len(data), 'roundTripRgbVerified': True},
        SHARED['png'](HERE / 'layout-preview.png', contact(canvas, safe, title), check),
    ]
    manifest = {'schemaVersion': 1, 'purpose': 'Asset-only QQTLiveUpdate bitmap candidate',
                'sourceContract': evidence(CONTRACT), 'artwork': source,
                'buildDependencies': [evidence(HELPER), evidence(WORDMARK)],
                'wordmarkCanvasLTRB': title, 'quietBodyStartsAtY': QUIET_FROM,
                'nativeControls': safe, 'controlProjectionIsStaticOnly': True,
                'exports': outputs, 'runtimeVerified': False, 'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'486x305 BGRX DIB: {len(data)} bytes, exact RGB round-trip, {len(safe)} reserved control zones')


if __name__ == '__main__':
    main()
