"""Slice the original project UI master and render a component proof."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SKIN = ROOT / 'assets/ui/jade-parchment-v1'
FONT = Path('C:/Windows/Fonts/simkai.ttf')
SLICES = {
    'parchment-frame': ((46, 244, 595, 513), (0, 0, 627, 627), (79, 96)),
    'jade-title': ((639, 305, 1204, 442), (627, 0, 1254, 627), (25, 128)),
    'jade-primary': ((64, 826, 591, 962), (0, 627, 627, 1254), (29, 67)),
    'parchment-secondary': ((660, 826, 1186, 962), (627, 627, 1254, 1254), (29, 67)),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reference(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())}


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Skin replay differs for {path.name}')
    else:
        path.write_bytes(data)


def png(image):
    output = io.BytesIO()
    image.save(output, format='PNG')
    return output.getvalue()


def nine_slice(image, size, source_slice, destination_slice):
    sy, sx = source_slice
    dy, dx = destination_slice
    src_x = (0, sx, image.width - sx, image.width)
    src_y = (0, sy, image.height - sy, image.height)
    dst_x = (0, dx, size[0] - dx, size[0])
    dst_y = (0, dy, size[1] - dy, size[1])
    result = Image.new('RGBA', size)
    for row in range(3):
        for col in range(3):
            pixel_box = (src_x[col], src_y[row], src_x[col + 1], src_y[row + 1])
            target = (dst_x[col + 1] - dst_x[col], dst_y[row + 1] - dst_y[row])
            tile = image.crop(pixel_box).convert('RGBa').resize(target, Image.Resampling.LANCZOS).convert('RGBA')
            result.paste(tile, (dst_x[col], dst_y[row]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    raw = SKIN / 'kit-v1.png'
    generation = SKIN / 'kit-v1.png.generation.json'
    metadata = json.loads(generation.read_bytes())
    if metadata['sha256'] != reference(raw)['sha256'] or metadata['route'] != 'builtin':
        raise ValueError('Unverified skin master bytes')
    refs = json.loads((SKIN / 'references/source-register.json').read_bytes())
    for row in refs:
        if reference(ROOT / row['file'])['sha256'] != row['sha256']:
            raise ValueError('Actual input image snapshot has changed')
    with Image.open(raw) as source:
        source.load()
        if source.mode != 'RGBA' or source.size != (1254, 1254) or source.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected transparent 1254 square UI master')
        art, output_records = {}, []
        for name, (box, cell, css_slice) in SLICES.items():
            result = source.crop(box)
            inside = result.getchannel('A').histogram()
            full_cell = source.crop(cell).getchannel('A').histogram()
            discarded = [whole - kept for whole, kept in zip(full_cell, inside, strict=True)]
            if sum(discarded[4:]) or not sum(inside[240:]):
                raise ValueError(f'Trim would discard visible {name} art')
            output = SKIN / f'{name}.png'
            save(output, png(result), args.check)
            art[name] = result
            output_records.append({**reference(output), 'sourceCellLTRB': cell, 'exportLTRB': box,
                                   'nineSliceTopBottomLeftRight': css_slice,
                                   'outsideCropAlphaSamples1to3': discarded[1:4],
                                   'insideCropRgbaUnmodified': True})
        paper_box = (234, 324, 417, 430)
        paper = source.crop(paper_box)
        paper_alpha = paper.getchannel('A').getextrema()
        if paper_alpha[0] < 248:
            raise ValueError('Paper swatch contains transparent gaps')
        paper_file = SKIN / 'paper-grain.png'
        save(paper_file, png(paper), args.check)
        output_records.append({**reference(paper_file), 'exportLTRB': paper_box,
                               'alphaExtrema': paper_alpha, 'insideCropRgbaUnmodified': True})

    # An offline component proof at common sizes, not a capture of a running app.
    proof = Image.new('RGBA', (1040, 440), '#234b40')
    draw = ImageDraw.Draw(proof)
    font = ImageFont.truetype(str(FONT), 22)
    small = ImageFont.truetype(str(FONT), 15)
    examples = ((28, '游戏大厅', ('中国城01练习房', '自由频道'), ('选择频道', '创建房间')),
                (532, '房间成员', ('孙悟空', '空余席位'), ('离开', '准备')))
    for left, heading, rows, labels in examples:
        proof.alpha_composite(nine_slice(art['parchment-frame'], (480, 346), (79, 96), (25, 27)), (left, 66))
        proof.alpha_composite(nine_slice(art['jade-title'], (264, 62), (25, 128), (12, 52)), (left + 108, 40))
        draw.text((left + 240, 70), heading, font=font, fill='#fff4d2', anchor='mm')
        paper_fill = paper.resize((406, 62), Image.Resampling.LANCZOS)
        for row, words in enumerate(rows):
            y = 125 + 77 * row
            proof.alpha_composite(paper_fill, (left + 37, y))
            draw.rounded_rectangle((left + 37, y, left + 443, y + 61), radius=7, outline='#cdb680', width=2)
            draw.text((left + 58, y + 30), words, font=font, fill='#244638', anchor='lm')
        for name, offset, label, ink in (('parchment-secondary', 72, labels[0], '#244638'), ('jade-primary', 260, labels[1], '#fff4d2')):
            proof.alpha_composite(nine_slice(art[name], (148, 45), (29, 67), (10, 24)), (left + offset, 318))
            draw.text((left + offset + 74, 340), label, font=small, fill=ink, anchor='mm')
    proof_path = SKIN / 'component-preview.png'
    save(proof_path, png(proof), args.check)
    proof_record = {**reference(proof_path), 'operation': 'Offline technical juxtaposition of own UI assets',
                    'members': [{**r, 'absolutePath': str(ROOT / r['file'])} for r in output_records],
                    'labelFont': {'absolutePath': FONT.as_posix(), 'sha256': digest(FONT.read_bytes())}}
    manifest = {'schemaVersion': 1, 'master': reference(raw), 'generation': reference(generation),
                'actualImageInputs': refs, 'slices': output_records, 'preview': proof_record,
                'userVisualAccepted': False, 'legacyClientInstalled': False}
    save(SKIN / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.check)
    print(json.dumps({'assets': len(output_records), 'review': reference(proof_path), 'check': args.check}))


if __name__ == '__main__':
    main()
