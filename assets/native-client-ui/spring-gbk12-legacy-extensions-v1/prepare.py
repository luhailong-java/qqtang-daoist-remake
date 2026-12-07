"""Rebuild the licensed glyphs for the documented legacy GBK12 slots."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / 'spring-gbk12-font-v1'
PRIOR = HERE.parent / 'spring-gbk12-native-overlay-v1'
FONT = runpy.run_path(str(BASE / 'prepare.py'))
digest = FONT['digest']
BASE_SHA = '455ceb20858fa271ec1a4416f32a34ed8217e6526dfe0b473c354e0f4d4f405d'
LAYOUT_SHA = '9a6c781cb48d9477022e58a6625a9b233ad0f34d8c9a4b83a2c467c796a9f7df'
MAPPINGS = {
    'A8BC': (0x1E3F, 'gb18030-2000-evidence'),
    'FE51': (0x20087, 'gb18030-2000-evidence'),
    'FE52': (0x20089, 'gb18030-2000-evidence'),
    'FE53': (0x200CC, 'gb18030-2000-evidence'),
    'FE59': (0x9FB4, 'gb18030-2022-annex-a'),
    'FE61': (0x9FB5, 'gb18030-2022-annex-a'),
    'FE66': (0x9FB6, 'gb18030-2022-annex-a'),
    'FE67': (0x9FB7, 'gb18030-2022-annex-a'),
    'FE6C': (0x215D7, 'gb18030-2000-evidence'),
    'FE6D': (0x9FB8, 'gb18030-2022-annex-a'),
    'FE76': (0x2298F, 'gb18030-2000-evidence'),
    'FE7E': (0x9FB9, 'gb18030-2022-annex-a'),
    'FE90': (0x9FBA, 'gb18030-2022-annex-a'),
    'FE91': (0x241FE, 'gb18030-2000-evidence'),
    'FEA0': (0x9FBB, 'gb18030-2022-annex-a'),
}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def pinned(path, expected):
    data = path.read_bytes()
    require(digest(data) == expected, f'Input hash differs: {path.name}')
    return data


def tile(atlas, code):
    return FONT['tile'](atlas, *FONT['slot'](int(code, 16)))


def glyphs_from_font(path):
    from fontTools.ttLib import TTFont

    data = pinned(path, FONT['FONT_SHA'])
    with TTFont(BytesIO(data)) as opentype:
        cmap = opentype.getBestCmap()
    require(all(scalar in cmap for scalar, _ in MAPPINGS.values()), 'A source glyph is absent from the font cmap')
    font = ImageFont.truetype(BytesIO(data), FONT['CELL'] * FONT['OVERSAMPLE'])
    return {code: FONT['make_glyph'](font, chr(scalar), 12).tobytes().hex()
            for code, (scalar, _) in MAPPINGS.items()}


def review(before, after, codes):
    paper, ink, accent = '#f0e4c5', '#244537', '#a45225'
    sheet = Image.new('RGB', (646, 414), paper)
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), 'LINGHU / GBK12', fill=ink)
    draw.text((18, 32), 'Legacy byte pairs    /    previous   new   native size', fill=accent)
    for index, code in enumerate(codes):
        row, column = divmod(index, 5)
        x, y = 18 + column * 125, 66 + row * 111
        scalar = MAPPINGS[code][0]
        draw.line((x, y, x + 109, y), fill='#cbb38b')
        draw.text((x, y + 10), f'{code}  U+{scalar:04X}', fill=ink)
        old, new = tile(before, code), tile(after, code)
        sheet.paste('#ae9872', (x, y + 35), old.resize((36, 36), Image.Resampling.NEAREST))
        sheet.paste(ink, (x + 41, y + 35), new.resize((36, 36), Image.Resampling.NEAREST))
        sheet.paste(ink, (x + 92, y + 48), new)
    return FONT['image_bytes'](sheet)


def materialize(glyphs):
    require(list(glyphs) == list(MAPPINGS), 'Raster list differs from the evidenced slot list')
    base = pinned(BASE / 'GBK12.bmp', BASE_SHA)
    pinned(BASE / 'OFL-Noto-Sans-CJK.txt', FONT['OFL_SHA'])
    layout = json.loads(pinned(BASE / 'source-layout.json', LAYOUT_SHA))
    available = layout['privateUseInkCodepointsUnverified']
    require(set(glyphs) <= set(available), 'Glyph would overwrite a previously supported slot')
    with Image.open(BytesIO(base)) as decoded:
        require(decoded.mode == '1', 'Previous atlas must remain one-bit')
        before = decoded.copy()
    after = before.copy()
    fallback = FONT['fallback']().tobytes()
    records = {}
    for code, (scalar, evidence) in MAPPINGS.items():
        pixels = bytes.fromhex(glyphs[code])
        glyph = Image.frombytes('1', (12, 12), pixels)
        require(glyph.tobytes() == pixels and glyph.getbbox() and pixels != fallback, f'Invalid raster: {code}')
        require(tile(before, code).tobytes() == fallback, f'Previous slot is already authored: {code}')
        FONT['paste'](after, int(code, 16), glyph)
        records[code] = {'scalar': f'U+{scalar:04X}', 'evidence': evidence, 'glyphSha256': digest(pixels)}
    data = FONT['encode_bmp'](after)
    require(len(data) == len(base) and data[:62] == base[:62], 'Native BMP envelope differs')
    with Image.open(BytesIO(data)) as emitted:
        require(emitted.mode == '1' and emitted.tobytes() == after.tobytes(), 'BMP readback differs')
    for code in glyphs:
        FONT['paste'](after, int(code, 16), FONT['fallback']())
    require(FONT['encode_bmp'](after) == base, 'Change outside the documented glyph slots')
    with Image.open(BytesIO(data)) as emitted:
        preview = review(before, emitted, glyphs)
    prior = json.loads((PRIOR / 'install-plan.json').read_bytes())
    require(prior['after']['sha256'] == BASE_SHA and prior['target'] == 'res/GBK12.bmp', 'Previous install contract differs')
    manifest = {
        'schemaVersion': 1, 'target': prior['target'], 'beforeSha256': BASE_SHA, 'bmpSha256': digest(data),
        'previewSha256': digest(preview), 'fontSha256': FONT['FONT_SHA'], 'licenseSha256': FONT['OFL_SHA'],
        'layoutSha256': LAYOUT_SHA, 'dimensions': list(before.size), 'advancePx': [6, 12],
        'verifiedClientComponents': prior['verifiedClientComponents'], 'filledLegacySlots': records,
        'remainingUnidentifiedSlots': sorted(set(available) - glyphs.keys()),
        'sourceMaskPixelsIncluded': False,
        'evidence': {
            'gb18030-2000-evidence': 'https://www.unicode.org/L2/L2003/03411-gbhkscs.pdf#page=1',
            'gb18030-2022-annex-a': 'https://www.unicode.org/L2/L2022/22274r-disruptive-changes.pdf#page=5',
        },
    }
    return data, preview, manifest


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Replay the frozen raster and compare outputs')
    parser.add_argument('--font', type=Path, help='Pinned OFL OpenType file used for independent rasterization')
    args = parser.parse_args()
    if not args.check and args.font is None:
        parser.error('--font is required to rebuild the glyphs')
    rasters_path = HERE / 'glyphs.json'
    frozen = json.loads(rasters_path.read_bytes()) if args.check else None
    glyphs = glyphs_from_font(args.font) if args.font else frozen
    require(not args.check or frozen == glyphs, 'Rasterization from the pinned font differs')
    bitmap, preview, manifest = materialize(glyphs)
    outputs = {'glyphs.json': json_bytes(glyphs), 'GBK12.bmp': bitmap,
               'review.png': preview, 'manifest.json': json_bytes(manifest)}
    for name, data in outputs.items():
        path = HERE / name
        if args.check:
            require(path.read_bytes() == data, f'Frozen output differs: {name}')
        else:
            path.write_bytes(data)
    print(f"{len(glyphs)} patched glyphs, {len(manifest['remainingUnidentifiedSlots'])} unknown, {manifest['bmpSha256']}")


if __name__ == '__main__':
    main()
