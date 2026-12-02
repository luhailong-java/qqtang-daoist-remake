"""Export and verify the independent Spring battle effect textures."""

from argparse import ArgumentParser
import hashlib
from io import BytesIO
import json
from math import isqrt
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIZE = 256
RESAMPLE = Image.Resampling.LANCZOS
EFFECTS = {
    'burst': (
        'assets/effects/flames/flame10/00.png',
        'assets/ui/spring-festival-v1/ornaments/lantern.png',
    ),
    'held-shield': (
        'assets/effects/states/protection-bubble/02.png',
        'assets/ui/spring-festival-v4/court-props/ward-stone.png',
    ),
}
FLOOR = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'


def record(path, content):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(content).hexdigest()}


def read_record(path):
    return record(path, path.read_bytes())


def write(path, content, check):
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Effect replay differs: {path.name}')
    else:
        path.write_bytes(content)


def png(image):
    output = BytesIO()
    image.save(output, 'PNG', optimize=True)
    return output.getvalue()


def clear_center_radius(alpha):
    center_x, center_y = alpha.width // 2, alpha.height // 2
    distance = min(
        (x - center_x) ** 2 + (y - center_y) ** 2
        for y in range(alpha.height)
        for x in range(alpha.width)
        if alpha.getpixel((x, y))
    )
    return isqrt(max(0, distance - 1))


def export_effect(effect, references, check):
    source = HERE / f'{effect}-master-v1.png'
    evidence_path = HERE / f'{source.name}.generation.json'
    evidence = json.loads(evidence_path.read_bytes())
    submission = json.loads((HERE / f'{effect}-submission-v1.json').read_bytes())
    paths = tuple(Path(path).resolve() for path in submission['input']['referenced_image_paths'])
    expected_paths = tuple((ROOT / ref).resolve() for ref in references)
    reference_records = [read_record(path) for path in expected_paths]
    logged = [{key: entry[key] for key in ('file', 'sha256')} for entry in evidence['references']]
    if paths != expected_paths or logged != reference_records:
        raise ValueError(f'Effect reference chain differs: {effect}')
    if evidence.get('route') != 'builtin' or evidence.get('sha256') != read_record(source)['sha256']:
        raise ValueError(f'Expected unchanged built-in master: {effect}')

    with Image.open(source) as image:
        if image.mode != 'RGBA' or image.width != image.height or image.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'Expected a square master with real transparency: {effect}')
        master_size = list(image.size)
        sprite = image.resize((SIZE, SIZE), RESAMPLE)
    sprite.putalpha(sprite.getchannel('A').point(lambda a: a if a >= 4 else 0))
    alpha = sprite.getchannel('A')
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], SIZE - bounds[2], SIZE - bounds[3]) < 3:
        raise ValueError(f'Visible effect reaches the sprite edge: {effect}')
    if alpha.getextrema() != (0, 255):
        raise ValueError(f'Expected visible and transparent pixels: {effect}')
    entry = {
        'id': effect, 'width': SIZE, 'height': SIZE, 'source': read_record(source),
        'masterSize': master_size, 'alphaExtrema': list(alpha.getextrema()),
        'alphaBoundsLTRB': bounds, 'centerXY': [SIZE // 2, SIZE // 2],
        'generationRecord': evidence_path.relative_to(ROOT).as_posix(),
        'actualImageInputs': reference_records,
    }
    if effect == 'held-shield':
        radius = clear_center_radius(alpha)
        if radius < 30:
            raise ValueError(f'Shield center is not sufficiently clear: {radius}px')
        entry['clearCenterRadiusPx'] = radius

    path = HERE / f'{effect}.png'
    data = png(sprite)
    write(path, data, check)
    return {**entry, **record(path, data)}, sprite


def scale_preview(sprites):
    preview = Image.new('RGBA', (442, 476), '#f2e7ce')
    draw = ImageDraw.Draw(preview)
    font = ImageFont.load_default(size=13)
    with Image.open(FLOOR) as floor:
        bright = floor.crop((675, 450, 777, 552)).convert('RGBA')
    dark = Image.new('RGBA', bright.size, '#243e33')
    for row, (title, sprite) in enumerate(zip(('Cloud-flame burst', 'Jade held shield'), sprites, strict=True)):
        top = 12 + row * 233
        draw.text((13, top), title, font=font, fill='#354a3a')
        for col, size in enumerate((40, 64, 84)):
            left = 13 + col * 142
            draw.text((left, top + 21), f'{size}px', font=font, fill='#354a3a')
            fx = sprite.resize((size, size), RESAMPLE)
            for offset, ground in enumerate((bright, dark)):
                card = ground.resize((124, 88), RESAMPLE)
                card.alpha_composite(fx, ((card.width-size)//2, (card.height-size)//2))
                preview.alpha_composite(card, (left, top + 41 + offset * 96))
    return preview.convert('RGB')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    exports, sprites = zip(
        *(export_effect(effect, refs, args.check) for effect, refs in EFFECTS.items()), strict=True,
    )
    proof = HERE / 'scale-preview.png'
    data = png(scale_preview(sprites))
    write(proof, data, args.check)
    manifest = {'schemaVersion': 1, 'exports': exports, 'preview': {**record(proof, data), 'floor': read_record(FLOOR)},
                'userVisualAccepted': False}
    write(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(json.dumps(exports))


if __name__ == '__main__':
    main()
