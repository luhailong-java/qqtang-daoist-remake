"""Register the real Lin Chong portrait and reproduce its transparent UI export."""

from argparse import ArgumentParser
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SIZE = 512
CONTENT_SIZE = 464
RESAMPLE = Image.Resampling.LANCZOS
REFERENCES = {
    'assets/characters/classics-masters-v1/lin-chong/master-rgba.png': 'Adopted identity, appearance, clothing and spear',
    'assets/characters/classics-preview-v1/preview-three-heroes-v1.png': 'User-approved Lin Chong and shared Daoist Q-style appearance',
}


def record(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def save(path, data, verify):
    if verify:
        if path.read_bytes() != data:
            raise ValueError(f'Unexpected output bytes: {path.name}')
    else:
        path.write_bytes(data)


def png(image):
    data = BytesIO()
    image.save(data, format='PNG', optimize=True)
    return data.getvalue()


def make_portrait(source):
    image = Image.open(BytesIO(source))
    if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Expected generated RGBA with genuine transparent pixels')
    alpha = image.getchannel('A')
    content_box = alpha.point(lambda value: value if value >= 16 else 0).getbbox()
    if content_box[0] < 8 or content_box[1] < 8 or content_box[2] > image.width - 8 or content_box[3] > image.height - 4:
        raise ValueError('Visible portrait paint touches the source crop')
    image.putalpha(alpha.point(lambda value: value if value >= 4 else 0))
    image = image.crop((content_box[0] - 5, content_box[1] - 5, content_box[2] + 5,
                        min(image.height, content_box[3] + 5)))
    image.thumbnail((CONTENT_SIZE, CONTENT_SIZE), RESAMPLE)
    output = Image.new('RGBA', (SIZE, SIZE))
    output.alpha_composite(image, ((SIZE - image.width) // 2, (SIZE - image.height) // 2))
    final_alpha = output.getchannel('A')
    if final_alpha.getextrema() != (0, 255) or not final_alpha.getbbox():
        raise ValueError('Output lost transparent margin or opaque painting')
    return output, list(content_box)


def preview(portrait):
    canvas = Image.new('RGBA', (404, 308), '#193a2f')
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, canvas.width, 153), fill='#f3e4c4')
    font = ImageFont.load_default(size=12)
    for row, text_color in ((0, '#284938'), (154, '#f8edd1')):
        for size, x in ((32, 16), (64, 67), (96, 150), (120, 268)):
            canvas.alpha_composite(portrait.resize((size, size), RESAMPLE), (x, row + 26))
            draw.text((x + 2, row + 8), f'{size}px', font=font, fill=text_color)
    return canvas


def main():
    parser = ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    verify = parser.parse_args().verify
    raw_path = HERE / 'master-v1.png'
    source = raw_path.read_bytes()
    portrait, box = make_portrait(source)
    output_path = HERE / 'portrait.png'
    output_data = png(portrait)
    preview_path = HERE / 'preview.png'
    preview_data = png(preview(portrait))
    generation_path = Path(str(raw_path) + '.generation.json')
    generation_data = generation_path.read_bytes()
    generation = json.loads(generation_data)
    source_record = record(raw_path, source)
    if any(generation[key] != value for key, value in source_record.items()):
        raise ValueError('Generated source does not match its saved evidence')
    refs = generation['references']
    if [row['file'] for row in refs] != list(REFERENCES):
        raise ValueError('Generation reference order differs from the adopted reference plan')
    for row in refs:
        ref_file = ROOT / row['file']
        if record(ref_file, ref_file.read_bytes()) != {key: row[key] for key in ('file', 'sha256')}:
            raise ValueError(f'Generation reference changed: {row["file"]}')
    manifest = {
        'schemaVersion': 1,
        'id': 'lin-chong',
        'name': '林冲',
        **record(output_path, output_data),
        'size': [SIZE, SIZE],
        'source': source_record,
        'generationRecord': record(generation_path, generation_data),
        'references': [{**row, 'absolutePath': (ROOT / row['file']).as_posix(),
                        'purpose': REFERENCES[row['file']]} for row in refs],
        'qa': {'sourceBboxAtAlpha16': box, 'alphaExtrema': [0, 255], 'visualReviewSizes': [32, 64, 96, 120],
               'preview': record(preview_path, preview_data)},
    }
    save(output_path, output_data, verify)
    save(preview_path, preview_data, verify)
    save(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), verify)


if __name__ == '__main__':
    main()
