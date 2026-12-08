"""Register original Daoist festival ornaments in their native nPack banks."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-npack-folded-backs-v1/prepare.py'))
ITEMS = (2286, 2289, 2381, 2644, 2649, 2932, 3030, 4146)
EFFECT_COLORS = {
    2286: ('#287357', '#92be72'),
    2289: ('#e9bd67', '#bd5741'),
    2381: ('#bdce67', '#347965'),
    2644: ('#c8a35f', '#edbd63'),
    2649: ('#63c9bb', '#e29c69'),
    2932: ('#b16a47', '#bb533d'),
    3030: ('#d0698f', '#ffd486'),
    4146: ('#ab8865', '#b49b74'),
}
RIBBON_LIGHT = (
    ('#e684a6', '#ffcd83'), ('#e69599', '#ffdc86'), ('#edab75', '#f9c984'),
    ('#bcbb76', '#fee787'), ('#dd7496', '#ffd889'), ('#ef9b7d', '#ffe58e'),
)


def separate(sheet, item):
    if item == 3030 and sheet.mode == 'RGBA' and sheet.getchannel('A').getextrema() == (0, 253):
        sheet = sheet.copy()
        sheet.putalpha(sheet.getchannel('A').point(lambda value: min(255, round(value * 255 / 253))))
    return BASE['separate'](sheet, item)


def lit_turn(cel, old, row, item, direction, phase, limits, cache):
    # Register the rigid ornament to its high-alpha body. The varying light has its own paint layer.
    mask = BASE['MASK']
    fit = BASE['FIT']
    alpha = old.getchannel('A')
    solid = mask(old, 247)
    core = solid.filter(ImageFilter.MedianFilter(3)).getbbox() or solid.getbbox()
    window = mask(old, 32).getbbox()
    x0, y0, x1, y1 = core or window
    width, height = x1 - x0, y1 - y0
    key = 'rigid turn', direction
    if key not in cache:
        angle = BASE['PROFILES']['principal_angle']
        rotation = round((angle(mask(cel, 128)) - angle(solid) + 90) % 180 - 90)
        if item in (2286, 2644, 2932, 3030):
            rotation = 0
        trials = []
        for degrees in (rotation, rotation - 8, rotation + 8):
            turned = fit['transform'](cel, degrees, False).convert('RGBa')
            for grow in (.90, 1, 1.08, 1.17):
                size = (max(1, round(width * grow)), max(1, round(height * grow)))
                art = turned.resize(size, Image.Resampling.LANCZOS).convert('RGBA')
                for dx, dy in ((0, 0), (-2, 0), (2, 0), (0, -2), (0, 2)):
                    layer = Image.new('RGBA', old.size)
                    at = (x0 + (width - art.width) // 2 + dx, y0 + (height - art.height) // 2 + dy)
                    layer.alpha_composite(art, at)
                    ink = mask(layer, 128)
                    hit = ImageChops.darker(ink, solid).histogram()[255]
                    union = ImageChops.lighter(ink, solid).histogram()[255]
                    score = hit / max(1, union) - abs(degrees - rotation) * .002
                    trials.append((score, art, dx, dy, degrees))
        _, art, dx, dy, degrees = max(trials, key=lambda trial: trial[0])
        cache[key] = art, dx, dy, degrees
    art, dx, dy, degrees = cache[key]

    color_ramp = Image.linear_gradient('L').resize(old.size, Image.Resampling.BILINEAR)
    ribbon = item == 3030
    colors = RIBBON_LIGHT[phase] if ribbon else EFFECT_COLORS[item]
    light = ImageOps.colorize(color_ramp, *colors).convert('RGBA')
    native = [mask(old, level) for level in BASE['VISIBLE']]
    body = Image.new('RGBA', old.size)
    body.alpha_composite(art, (x0 + (width - art.width) // 2 + dx, y0 + (height - art.height) // 2 + dy))
    if ribbon:
        body.putalpha(ImageChops.darker(body.getchannel('A'), alpha.filter(ImageFilter.MaxFilter(3))))
    solid_halo = alpha.filter(ImageFilter.GaussianBlur(.65 if ribbon else 1.6))
    for strength in (.77, .88, .98):
        wash = light.copy()
        falloff = solid_halo.point(lambda value: round(value * strength))
        wash.putalpha(ImageChops.darker(alpha, falloff))
        wash.alpha_composite(body)
        if limits:
            protected = Image.new('L', old.size)
            for _, _, face, _ in limits:
                protected = ImageChops.lighter(protected, face)
            coverage = wash.getchannel('A')
            wash.putalpha(Image.composite(ImageChops.darker(coverage, alpha), coverage, protected))
        score = fit['evaluate'](wash, native, limits, row['pixelMode'])
        if score is not None and score >= .43:
            return wash, {'mount': 'rigid independent turn with a separately shaded light envelope',
                          'angle': degrees, 'lightStrength': strength, 'silhouetteScore': round(score, 4)}
    raise ValueError(f'Frame {row["index"]}: rigid body and light envelope needed a better native fit')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(
        HERE=HERE, ITEMS=ITEMS, fit=lit_turn, separate=separate, __doc__=__doc__,
    )
    product = build(args.from_readback, args.check)
    if args.fixture and product[3]:
        BASE['WORLD']['exercise'](*product, args.check)
