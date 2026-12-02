"""Export the Spring settings controls from their transparent source atlas."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
DANGER = HERE.parent / 'danger'
RESAMPLE = Image.Resampling.LANCZOS
ALPHA_FLOOR = 4
TRACK_SLICE = 44
DANGER_SLICE_Y, DANGER_SLICE_X = 16, 82
INK = '#fff2cf'


def identity(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def persist(path, data, verify):
    if verify:
        if path.read_bytes() != data:
            raise ValueError(f'Derived file differs from replay: {path.name}')
    else:
        path.write_bytes(data)
    return identity(path, data)


def write_png(path, image, verify):
    buffer = BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return {**persist(path, buffer.getvalue(), verify), 'width': image.width, 'height': image.height}


def crop_band(image, index, size, is_square=False):
    top = index * image.height // 3
    bottom = (index + 1) * image.height // 3
    band = image.crop((0, top, image.width, bottom))
    alpha = band.getchannel('A').point(lambda value: 0 if value < ALPHA_FLOOR else value)
    left, upper, right, lower = alpha.getbbox()
    if min(left, upper, image.width - right, band.height - lower) < 4:
        raise ValueError('A piece was clipped or two atlas bands touch')
    crop = (left - 3, upper - 3, right + 3, lower + 3)
    band.putalpha(alpha)
    piece = band.crop(crop)
    if is_square:
        piece.thumbnail((size - 6, size - 6), RESAMPLE)
        padded = Image.new('RGBA', (size, size))
        padded.paste(piece, ((size - piece.width) // 2, (size - piece.height) // 2))
        piece = padded
    else:
        piece = piece.resize((size, round(piece.height * size / piece.width)), RESAMPLE)
    if piece.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Runtime controls require genuinely transparent edges and opaque interiors')
    source_crop = [crop[0], top + crop[1], crop[2], top + crop[3]]
    return piece, source_crop


def reslice(source, width, height, x, y, edge_x, edge_y):
    sx, dx = (0, x, source.width - x, source.width), (0, edge_x, width - edge_x, width)
    sy, dy = (0, y, source.height - y, source.height), (0, edge_y, height - edge_y, height)
    result = Image.new('RGBA', (width, height))
    for row in range(3):
        for col in range(3):
            size = (dx[col + 1] - dx[col], dy[row + 1] - dy[row])
            if 0 in size:
                continue
            tile = source.crop((sx[col], sy[row], sx[col + 1], sy[row + 1]))
            result.paste(tile.resize(size, RESAMPLE), (dx[col], dy[row]))
    return result


def luminance(color):
    def linear(channel):
        channel /= 255
        return channel / 12.92 if channel <= .04045 else ((channel + .055) / 1.055) ** 2.4

    return sum(weight * linear(channel) for weight, channel in zip((.2126, .7152, .0722), color))


def minimum_contrast(render, endcap):
    foreground = luminance(ImageColor.getrgb(INK))
    center = render.crop((endcap + 1, render.height // 4, render.width - endcap - 1, render.height * 3 // 4))
    if center.getchannel('A').getextrema()[0] < 250:
        raise ValueError('Danger action label region is not opaque')
    contrast = min((foreground + .05) / (luminance(pixel[:3]) + .05)
                   for pixel in center.get_flattened_data())
    if contrast < 4.5:
        raise ValueError('Danger action label lacks contrast')
    return round(contrast, 2)


def proof(track, thumb, button):
    canvas = Image.new('RGBA', (560, 164), '#f9e9ca')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=12)
    metrics = []
    for y, width, percent in ((23, 210, 25), (94, 288, 75)):
        x = 26
        rail = reslice(track, width, 12, TRACK_SLICE, 0, 14, 0)
        canvas.alpha_composite(rail, (x, y + 22))
        knob = thumb.resize((26, 26), RESAMPLE)
        canvas.alpha_composite(knob, (x + round((width - 26) * percent / 100), y + 15))
        draw.text((x, y), f'Volume {percent}%', font=font, fill='#284938')
    for x, y, width, height in ((356, 17, 132, 44), (331, 88, 206, 48)):
        endcap = min(30, round(width * .28))
        render = reslice(button, width, height, DANGER_SLICE_X, DANGER_SLICE_Y, endcap, 6)
        contrast = minimum_contrast(render, endcap)
        metrics.append({'size': [width, height], 'minimumLabelContrast': contrast})
        canvas.alpha_composite(render, (x, y))
        draw.text((x + width // 2, y + height // 2), 'Leave room', anchor='mm', font=font, fill=INK)
    return canvas, metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    master = HERE / 'master-v1.png'
    metadata_path = HERE / 'master-v1.png.generation.json'
    metadata = json.loads(metadata_path.read_bytes())
    source = identity(master, master.read_bytes())
    if source['sha256'] != metadata['sha256'] or metadata['route'] != 'builtin':
        raise ValueError('The settings atlas differs from its original generation record')
    for entry in metadata['references']:
        reference = ROOT / entry['file']
        if entry['sha256'] != identity(reference, reference.read_bytes())['sha256']:
            raise ValueError(f'Settings atlas reference changed: {reference.name}')

    with Image.open(master) as source_image:
        if source_image.mode != 'RGBA' or source_image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected a transparent painted master atlas')
        track, track_crop = crop_band(source_image, 0, 384)
        thumb, thumb_crop = crop_band(source_image, 1, 112, is_square=True)
        button, button_crop = crop_band(source_image, 2, 512)

    sample, contrast = proof(track, thumb, button)
    preview = write_png(HERE / 'settings-proofs.png', sample, args.verify)
    generation = identity(metadata_path, metadata_path.read_bytes())
    exports = (
        (HERE / 'track.png', track, 'volume-track', track_crop,
         {'sourceBorderSliceTRBL': [0, TRACK_SLICE, 0, TRACK_SLICE], 'cssBorderWidth': [0, 14]}),
        (HERE / 'thumb.png', thumb, 'volume-thumb', thumb_crop, {'cssSize': [26, 26]}),
        (DANGER / 'button.png', button, 'leave-danger', button_crop,
         {'sourceBorderSliceTRBL': [DANGER_SLICE_Y, DANGER_SLICE_X, DANGER_SLICE_Y, DANGER_SLICE_X],
          'liveLabelColor': INK, 'proofSizes': contrast}),
    )
    manifests = {HERE: [], DANGER: []}
    for path, piece, name, crop, fields in exports:
        entry = write_png(path, piece, args.verify)
        manifests[path.parent].append({'id': name, **entry, 'alphaExtrema': [0, 255],
                                       'sourceCropLTRB': crop, 'source': source,
                                       'generation': generation, **fields})

    for directory, entries in manifests.items():
        payload = {'schemaVersion': 1, 'exports': entries, 'preview': preview, 'userVisualAccepted': False}
        persist(directory / 'manifest.json', (json.dumps(payload, indent=2) + '\n').encode(), args.verify)
    print(json.dumps([entry for entries in manifests.values() for entry in entries], indent=2))


if __name__ == '__main__':
    main()
