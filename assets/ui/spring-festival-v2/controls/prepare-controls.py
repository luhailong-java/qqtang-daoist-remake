"""Trim the two Spring button masters and verify nine-slice readability."""

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
from struct import iter_unpack

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).resolve().parent
ROOT = OUTPUT.parents[3]
CASES = {
    'jade-primary': ((64, 140, 2098, 560), '#fff2cf', '#ffffff', '主要操作', 'Enter'),
    'silk-secondary': ((57, 155, 2113, 569), '#253c30', '#000000', '次要操作', 'Back'),
}
HEIGHT = 112
SLICE_Y = 16
SLICE_X = 78


def record(file):
    return {'file': file.relative_to(ROOT).as_posix(),
            'sha256': hashlib.sha256(file.read_bytes()).hexdigest()}


def save(file, data, check):
    if check:
        if file.read_bytes() != data:
            raise ValueError(f'Replay differs for {file.name}')
    else:
        file.write_bytes(data)
    return record(file)


def save_image(file, image, check):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    return save(file, buffer.getvalue(), check)


def luminance(rgb):
    components = []
    for value in rgb:
        channel = value / 255
        components.append(channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4)
    return sum(channel * weight for channel, weight in zip(components, (0.2126, 0.7152, 0.0722), strict=True))


def contrast(image, region, ink, backdrop):
    crop = image.crop(region)
    painted = Image.alpha_composite(Image.new('RGBA', crop.size, backdrop), crop).convert('RGB')
    text_luminance = luminance(Image.new('RGB', (1, 1), ink).getpixel((0, 0)))
    surfaces = (luminance(pixel) for pixel in iter_unpack('BBB', painted.tobytes()))
    ratios = ((max(surface, text_luminance) + 0.05) / (min(surface, text_luminance) + 0.05)
              for surface in surfaces)
    return round(min(ratios), 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('jade_slices', ROOT / 'scripts/prepare-jade-parchment-skin.py')
    slicing = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(slicing)

    proof = Image.new('RGBA', (650, 245), '#efe2c6')
    draw = ImageDraw.Draw(proof)
    caption = ImageFont.load_default(size=12)
    button_font = ImageFont.load_default(size=19)
    exports = []
    for index, (name, (crop, ink, contrast_backdrop, role, proof_label)) in enumerate(CASES.items()):
        master = OUTPUT / name / 'master-v1.png'
        provenance = master.with_suffix('.png.generation.json')
        generation = json.loads(provenance.read_bytes())
        if generation['sha256'] != record(master)['sha256'] or generation['route'] != 'builtin':
            raise ValueError(f'Unverified builtin master for {name}')
        with Image.open(master) as opened:
            if opened.mode != 'RGBA' or opened.getchannel('A').getextrema() != (0, 255):
                raise ValueError(f'Expected true master transparency for {name}')
            alpha = opened.getchannel('A')
            retained_bbox = alpha.point(lambda value: 255 if value > 1 else 0).getbbox()
            if not (crop[0] < retained_bbox[0] and crop[1] < retained_bbox[1] and
                    crop[2] > retained_bbox[2] and crop[3] > retained_bbox[3]):
                raise ValueError(f'Crop boundary intersects authored button pixels for {name}')
            trimmed = opened.crop(crop)
        alpha = trimmed.getchannel('A')
        removed_noise = alpha.histogram()[1]
        trimmed.putalpha(alpha.point(lambda value: value if value > 1 else 0))
        width = round(trimmed.width * HEIGHT / trimmed.height)
        button = trimmed.convert('RGBa').resize((width, HEIGHT), Image.Resampling.LANCZOS).convert('RGBA')
        if button.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Export lost true transparency or opacity for {name}')
        label_roi = (SLICE_X, 34, width - SLICE_X, HEIGHT - 34)
        base_ratio = contrast(button, label_roi, ink, contrast_backdrop)
        texture = save_image(OUTPUT / f'{name}.png', button, args.check)
        proof_sizes = []
        for x, size in ((145, (150, 44)), (331, (280, 56))):
            dst_y = round(SLICE_Y * size[1] / HEIGHT)
            dst_x = round(SLICE_X * size[1] / HEIGHT)
            rendered = slicing.nine_slice(button, size, (SLICE_Y, SLICE_X), (dst_y, dst_x))
            region = (dst_x, size[1] // 3, size[0] - dst_x, size[1] - size[1] // 3)
            ratio = contrast(rendered, region, ink, contrast_backdrop)
            if ratio < 4.5:
                raise ValueError(f'Preview label contrast below 4.5 for {name} at {size}')
            y = 52 + index * 92
            proof.alpha_composite(rendered, (x, y))
            draw.text((x + size[0] // 2, y + size[1] // 2), proof_label, font=button_font,
                      fill=ink, anchor='mm')
            proof_sizes.append({'size': size, 'destinationInsetsTRBL': [dst_y,dst_x,dst_y,dst_x],
                                'labelContrastRatioLowerBound': ratio})
        draw.text((24, 71 + index * 92), name, font=caption, fill='#263d32')
        exports.append({
            **texture, 'role': role, 'size': [width, HEIGHT], 'sourceCropLTRB': crop,
            'removedCropAlphaOneSamples': removed_noise, 'alphaExtrema': [0, 255],
            'sourceSlicesTRBL': [SLICE_Y, SLICE_X, SLICE_Y, SLICE_X],
            'liveLabelColor': ink, 'sourceLabelSafeLTRB': label_roi,
            'normalLabelContrastRatioLowerBound': base_ratio, 'proofSizes': proof_sizes,
            'master': record(master), 'generation': record(provenance),
            'runtimeApproved': False,
        })
    proof_record = save_image(OUTPUT / 'nine-slice-proof.png', proof.convert('RGB'), args.check)
    manifest = {'schemaVersion': 1, 'controls': exports, 'proof': proof_record,
                'productionTexturesHaveBakedText': False, 'userVisualAccepted': False}
    save(OUTPUT / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.check)
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == '__main__':
    main()
