"""Normalize the two actual generated transparent form sources and verify the UI render."""

from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESAMPLE = Image.Resampling.LANCZOS
FIELD_SLICE_X = 43
FIELD_SLICE_Y = 20
FIELD_EDGE_X = 24
FIELD_EDGE_Y = 11
FIELD_TEXT = '#284938'
FIELD_DISABLED_TEXT = '#6a644f'


def digest(data):
    return sha256(data).hexdigest()


def record(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(data)}


def png(image):
    output = BytesIO()
    image.save(output, format='PNG', optimize=True)
    return output.getvalue()


def write(path, data, verify):
    if verify:
        if path.read_bytes() != data:
            raise ValueError(f'Derived output changed: {path.name}')
    else:
        path.write_bytes(data)


def normalize(name, output_width, padding):
    source = HERE / f'{name}-master-v1.png'
    data = source.read_bytes()
    image = Image.open(BytesIO(data))
    if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
        raise ValueError(f'{source.name} lacks genuine variable alpha')

    alpha = image.getchannel('A')
    alpha_floor = 4
    content = alpha.point(lambda value: 0 if value < alpha_floor else value)
    bbox = content.getbbox()
    left, top, right, bottom = bbox
    crop = (max(0, left - padding), max(0, top - padding),
            min(image.width, right + padding), min(image.height, bottom + padding))
    image.putalpha(content)
    image = image.crop(crop)
    image = image.resize((output_width, round(image.height * output_width / image.width)), RESAMPLE)
    if image.getchannel('A').getextrema() != (0, 255):
        raise ValueError(f'{source.name} lost transparency or opaque paint during sampling')
    return image, {'source': record(source, data), 'sourceSize': list(alpha.size),
                   'contentBboxAtAlpha4': list(bbox), 'crop': list(crop)}


def nine_slice(image, width, height):
    source_x = (0, FIELD_SLICE_X, image.width - FIELD_SLICE_X, image.width)
    source_y = (0, FIELD_SLICE_Y, image.height - FIELD_SLICE_Y, image.height)
    dest_x = (0, FIELD_EDGE_X, width - FIELD_EDGE_X, width)
    dest_y = (0, FIELD_EDGE_Y, height - FIELD_EDGE_Y, height)
    output = Image.new('RGBA', (width, height))
    for row in range(3):
        for column in range(3):
            region = (source_x[column], source_y[row], source_x[column + 1], source_y[row + 1])
            size = (dest_x[column + 1] - dest_x[column], dest_y[row + 1] - dest_y[row])
            output.paste(image.crop(region).resize(size, RESAMPLE), (dest_x[column], dest_y[row]))
    return output


def luminance(rgb):
    def linear(channel):
        channel /= 255
        return channel / 12.92 if channel <= .04045 else ((channel + .055) / 1.055) ** 2.4

    return sum(weight * linear(channel) for weight, channel in zip((.2126, .7152, .0722), rgb))


def minimum_contrast(image, foreground):
    foreground = luminance(ImageColor.getrgb(foreground))
    box = (FIELD_EDGE_X + 2, FIELD_EDGE_Y + 1, image.width - FIELD_EDGE_X - 2, image.height - FIELD_EDGE_Y - 1)
    pixels = image.crop(box)
    if pixels.getchannel('A').getextrema()[0] < 250:
        raise ValueError('Editable area contains non-opaque paper')
    ratios = [(luminance(pixel[:3]) + .05) / (foreground + .05) for pixel in pixels.get_flattened_data()]
    return round(min(ratios), 2)


def preview(field, close):
    canvas = Image.new('RGBA', (550, 208), '#234235')
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, canvas.width, 104), fill='#efe1c5')
    font = ImageFont.load_default(size=12)
    metrics = []
    for row, color in enumerate(('#284938', '#f3dfab')):
        y = 0 if row == 0 else 104
        for width, height, x in ((150, 36, 18), (328, 46, 188)):
            sample = nine_slice(field, width, height)
            canvas.alpha_composite(sample, (x, y + 22))
            draw.text((x + FIELD_EDGE_X + 3, y + 22 + height // 2), 'Quiet paper', anchor='lm', font=font, fill=FIELD_TEXT)
            draw.text((x, y + 5), f'{width} x {height}', font=font, fill=color)
            if row == 0:
                ratios = [minimum_contrast(sample, ink) for ink in (FIELD_TEXT, FIELD_DISABLED_TEXT)]
                if min(ratios) < 4.5:
                    raise ValueError('Editable paper lacks text contrast')
                metrics.append({'size': [width, height], 'defaultMinContrast': ratios[0], 'disabledMinContrast': ratios[1]})
        for size, x in ((18, 415), (24, 448), (32, 487)):
            canvas.alpha_composite(close.resize((size, size), RESAMPLE), (x, y + 70))
    return canvas, metrics


def main():
    parser = ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    field, field_source = normalize('field', 680, 8)
    close, close_source = normalize('close', 128, 12)
    if abs(close.width - close.height) > 2:
        raise ValueError('Close seal silhouette is too far from a square')
    square_close = Image.new('RGBA', (132, 132))
    square_close.alpha_composite(close, ((132 - close.width) // 2, (132 - close.height) // 2))
    sample, metrics = preview(field, square_close)
    specs = {
        'input-base.png': (field, 'input-base', {**field_source, 'sliceTopRightBottomLeft': [FIELD_SLICE_Y, FIELD_SLICE_X, FIELD_SLICE_Y, FIELD_SLICE_X],
                            'cssImageWidth': [FIELD_EDGE_Y, FIELD_EDGE_X], 'textPaddingInlineMinimum': FIELD_EDGE_X + 2,
                            'ink': FIELD_TEXT, 'disabledInk': FIELD_DISABLED_TEXT, 'contrastSamples': metrics}),
        'close.png': (square_close, 'close', close_source),
    }
    entries = []
    for filename, (image, key, metadata) in specs.items():
        path = HERE / filename
        data = png(image)
        write(path, data, args.verify)
        entries.append({'id': key, **record(path, data), 'size': list(image.size), 'alphaExtrema': [0, 255], **metadata})
    sheet = HERE / 'preview-forms.png'
    sheet_data = png(sample)
    write(sheet, sheet_data, args.verify)
    manifest = {'schemaVersion': 1, 'exports': entries, 'preview': record(sheet, sheet_data)}
    write(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.verify)


if __name__ == '__main__':
    main()
