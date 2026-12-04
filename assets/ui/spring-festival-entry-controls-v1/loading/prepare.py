"""Export and verify the transparent Spring loading trough, fill and offline preview."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TRACK_SIZE = (384, 48)
TRACK_ART_MAX = (374, 42)
FILL_SLOT = (40, 19, 304, 12)
CAP = 50
ALPHA_FLOOR = 8
RESAMPLE = Image.Resampling.LANCZOS


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Export differs from replay: {path.name}')
    else:
        path.write_bytes(data)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(data)}


def save_image(path, image, check):
    buffer = io.BytesIO()
    image.save(buffer, 'PNG', optimize=True)
    return {**record(path, buffer.getvalue(), check), 'size': list(image.size)}


def load_source(stem):
    path = HERE / f'{stem}-master-v1.png'
    meta_path = path.with_name(path.name + '.generation.json')
    metadata = json.loads(meta_path.read_bytes())
    if sha(path.read_bytes()) != metadata['sha256'] or metadata['route'] != 'builtin':
        raise ValueError(f'Master differs from original generation record: {path.name}')
    evidence = [metadata[key] for key in ('prompt', 'submission', 'returnedMetadata')]
    for entry in [*metadata['references'], *evidence]:
        if sha((ROOT / entry['file']).read_bytes()) != entry['sha256']:
            raise ValueError(f'Original evidence changed: {entry["file"]}')
    with Image.open(path) as source:
        if source.mode != 'RGBA' or source.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Expected genuine transparency: {path.name}')
        alpha = source.getchannel('A').point(lambda value: 0 if value < ALPHA_FLOOR else value)
        bounds = alpha.getbbox()
        if min(bounds[0], bounds[1], source.width - bounds[2], source.height - bounds[3]) < 4:
            raise ValueError(f'Source has insufficient transparent margin: {path.name}')
        region = source.copy()
        region.putalpha(alpha)
        region = region.crop(bounds)
    return region, {'file': metadata['file'], 'sha256': metadata['sha256'],
                    'sourceCropLTRB': bounds, 'references': metadata['references']}


def fit(piece, canvas, art_max):
    piece = piece.copy()
    piece.thumbnail(art_max, RESAMPLE)
    width, height = canvas
    result = Image.new('RGBA', canvas)
    result.paste(piece, ((width - piece.width) // 2, (height - piece.height) // 2))
    return result


def expand(track, width):
    if width < 2 * CAP + 4:
        raise ValueError('Width must fit both progress rail end caps')
    left = track.crop((0, 0, CAP, track.height))
    middle = track.crop((CAP, 0, track.width - CAP, track.height))
    right = track.crop((track.width - CAP, 0, track.width, track.height))
    output = Image.new('RGBA', (width, track.height))
    output.paste(left, (0, 0))
    output.paste(middle.resize((width - CAP * 2, track.height), RESAMPLE), (CAP, 0))
    output.paste(right, (width - CAP, 0))
    return output


def layer(fill, width, percent):
    offset_x, offset_y, slot_width, height = FILL_SLOT
    full_width = slot_width + width - TRACK_SIZE[0]
    clip = round(full_width * percent / 100)
    result = Image.new('RGBA', (width, TRACK_SIZE[1]))
    if clip:
        result.paste(fill.resize((full_width, height), RESAMPLE).crop((0, 0, clip, height)),
                     (offset_x, offset_y))
    return result


def luminance(pixel):
    def linear(value):
        channel = value / 255
        return channel / 12.92 if channel <= .04045 else ((channel + .055) / 1.055) ** 2.4
    return sum(weight * linear(channel) for weight, channel in zip((.2126, .7152, .0722), pixel[:3]))


def check_composition(rail, fill):
    full = layer(fill, rail.width, 100)
    x, y, width, height = FILL_SLOT
    width += rail.width - TRACK_SIZE[0]
    active = Image.alpha_composite(rail, full)
    ratios = []
    for ix in (x + 12, x + width // 2, x + width - 13):
        point = (ix, y + height // 2)
        foreground, background = active.getpixel(point), rail.getpixel(point)
        if min(foreground[3], background[3], full.getpixel(point)[3]) < 248:
            raise ValueError(f'Fill or underlying track has a hole at {point}')
        ratios.append((luminance(foreground) + .05) / (luminance(background) + .05))
    if min(ratios) < 3:
        raise ValueError(f'Low progress foreground contrast: {ratios}')
    return round(min(ratios), 2)


def preview_assets(track, fill):
    canvas = Image.new('RGBA', (764, 335), '#f4e8d0')
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((427, 0, 763, 334), fill='#17352f')
    font = ImageFont.load_default(size=13)
    contrasts = {}
    for x, width, color in ((21, 384, '#183c35'), (449, 288, '#fff0d1')):
        rail = expand(track, width)
        contrasts[str(width)] = check_composition(rail, fill)
        for index, percent in enumerate((0, 25, 50, 75, 100)):
            y = 18 + index * 64
            draw.text((x + 7, y), f'{percent}%', fill=color, font=font)
            artwork = Image.alpha_composite(rail, layer(fill, width, percent))
            canvas.alpha_composite(artwork, (x, y + 13))
    return canvas, contrasts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    track_source, track_record = load_source('track')
    fill_source, fill_record = load_source('fill')
    track = fit(track_source, TRACK_SIZE, TRACK_ART_MAX)
    fill_size = FILL_SLOT[2:]
    fill = fit(fill_source, fill_size, fill_size)
    for piece in (track, fill):
        if piece.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Export must have transparent and opaque pixels')
    preview, contrast = preview_assets(track, fill)
    exports = [
        {**save_image(HERE / 'progress-track.png', track, args.check), 'source': track_record},
        {**save_image(HERE / 'progress-fill.png', fill, args.check), 'source': fill_record},
    ]
    manifest = {
        'schemaVersion': 1,
        'exports': exports,
        'layout': {'trackSideCapsPx': CAP, 'fillSlotTopLeftXYWH': FILL_SLOT,
                   'fillReveal': 'left-to-right clip of the full-width fill, 0 to 1',
                   'positionAndProgressProvidedByHost': True},
        'preview': save_image(HERE / 'progress-preview.png', preview, args.check),
        'minimumFillToTroughContrastAtThreeInteriorSamples': contrast,
        'userVisualAccepted': False,
    }
    data = (json.dumps(manifest, indent=2) + '\n').encode()
    record(HERE / 'manifest.json', data, args.check)
    print(f'2 transparent loading UI sprites; 5 preview states at 2 widths; contrast {contrast}')


if __name__ == '__main__':
    main()
