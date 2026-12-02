"""Replay the independent Spring Court monster stills and their scale preview."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIZE = 384
ANCHOR_Y = 361
RESAMPLE = Image.Resampling.LANCZOS
MONSTERS = {
    'normal': {
        'name': '团子灯灵',
        'label': 'Lantern dumpling',
        'width': 295,
        'height': 327,
        'references': {
            'assets/maps/exploration/creatures/30000-master-v1.png': '自有小怪的亲和比例、表情与干净边缘',
            'assets/ui/spring-festival-v1/ornaments/lantern.png': '朱砂灯芯、暖金云纹与玉珠材质',
        },
    },
    'boss': {
        'name': '盘龙铜灯兽',
        'label': 'Coiled lantern guardian',
        'width': 352,
        'height': 342,
        'references': {
            'assets/maps/exploration/creatures/boss-extension/30006-master-v1.png': '自有大型怪物的道家Q版比例、玉金与木铜材质分层',
            'assets/ui/spring-festival-v1/ornaments/lantern.png': '节庆暖红色与灯腹的丝绢折痕',
            'assets/ui/spring-festival-v4/court-props/ward-stone.png': '首选道场障碍的深玉、金线及压纹',
        },
    },
}


def record(file, content=None):
    if content is None:
        content = file.read_bytes()
    return {'file': file.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(content).hexdigest()}


def save(file, content, check):
    if check:
        if file.read_bytes() != content:
            raise ValueError(f'Unexpected replay bytes: {file.name}')
    else:
        file.write_bytes(content)


def png(image):
    output = io.BytesIO()
    image.save(output, format='PNG', optimize=True)
    return output.getvalue()


def export(raw, spec):
    if raw.mode != 'RGBA' or raw.width != raw.height or raw.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Expected one square real-transparent RGBA master')
    alpha = raw.getchannel('A')
    silhouette = alpha.point(lambda value: 255 if value >= 4 else 0).getbbox()
    x1, y1, x2, y2 = silhouette
    if min(x1, y1, raw.width - x2, raw.height - y2) < 8:
        raise ValueError('Subject may be clipped, need a clear source margin')
    raw.putalpha(alpha.point(lambda value: value if value >= 4 else 0))
    art = raw.crop(silhouette)
    art.thumbnail((spec['width'], spec['height']), RESAMPLE)
    image = Image.new('RGBA', (SIZE, SIZE))
    image.alpha_composite(art, ((SIZE - art.width) // 2, ANCHOR_Y - art.height))
    output_alpha = image.getchannel('A')
    if output_alpha.getextrema() != (0, 255):
        raise ValueError('Game art alpha must retain transparent and opaque pixels')
    bounds = output_alpha.getbbox()
    if min(bounds[0], bounds[1], SIZE - bounds[2], SIZE - bounds[3]) < 8:
        raise ValueError('Output edge margin is smaller than 8 pixels')
    return image, silhouette, bounds, alpha.histogram()[1:4]


def draw_preview(images):
    canvas = Image.new('RGBA', (526, 362), '#1e4537')
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, 0, canvas.width, 180), fill='#f1e1bc')
    font = ImageFont.load_default(size=11)
    for index, (monster, spec) in enumerate(MONSTERS.items()):
        for row, foreground in ((0, '#3e4635'), (181, '#f3e2bd')):
            x = 14 + index * 263
            d.text((x, row + 10), spec['label'], fill=foreground, font=font)
            for size, dx in ((32, 4), (48, 46), (64, 103), (96, 163)):
                image = images[monster].resize((size, size), RESAMPLE)
                canvas.alpha_composite(image, (x + dx, row + 139 - size))
                d.text((x + dx, row + 146), f'{size}px', fill=foreground, font=font)
    return canvas.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    exports = []
    preview_images = {}
    for monster, spec in MONSTERS.items():
        folder = HERE / monster
        source = folder / 'master-v1.png'
        evidence_file = folder / 'master-v1.png.generation.json'
        evidence = json.loads(evidence_file.read_bytes())
        submission = json.loads((folder / 'submission-v1.json').read_bytes())['input']
        master = record(source)
        if evidence['sha256'] != master['sha256'] or evidence['route'] != 'builtin' or not submission['transparent_background']:
            raise ValueError(f'Inconsistent generation or input record: {monster}')
        inputs = [(ROOT / filename).resolve() for filename in spec['references']]
        actual = [Path(filename).resolve() for filename in submission['referenced_image_paths']]
        if actual != inputs:
            raise ValueError(f'Unexpected attachment identities: {monster}')
        references = []
        for path, purpose in zip(inputs, spec['references'].values(), strict=True):
            references.append({**record(path), 'actualInputAbsolutePath': str(path), 'purpose': purpose})
        if [{key: row[key] for key in ('file', 'sha256')} for row in references] != [
            {key: row[key] for key in ('file', 'sha256')} for row in evidence['references']
        ]:
            raise ValueError(f'Reference file bytes differ: {monster}')
        with Image.open(source) as raw:
            image, source_bounds, bounds, discarded = export(raw, spec)
        out = HERE / f'{monster}.png'
        content = png(image)
        save(out, content, args.check)
        exports.append({'id': monster, **record(out, content), 'width': SIZE, 'height': SIZE,
                        'displayName': spec['name'], 'alphaRange': [0, 255], 'sourceBoundsLTRB': source_bounds,
                        'exportBoundsLTRB': bounds, 'groundAnchorXY': [SIZE // 2, ANCHOR_Y],
                        'discardedLowAlpha1to3': discarded, 'master': master,
                        'generation': record(evidence_file), 'actualReferences': references})
        preview_images[monster] = image
    preview = HERE / 'scale-preview.png'
    content = png(draw_preview(preview_images))
    save(preview, content, args.check)
    manifest = {'schemaVersion': 1, 'exports': exports, 'scalePreview': record(preview, content),
                'runtimeRoles': 'Spring Lantern Court synthetic adventure ordinary and Boss roles',
                'userVisualAccepted': False, 'standStillOnly': True}
    save(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.check)
    print(json.dumps(exports, ensure_ascii=False))


if __name__ == '__main__':
    main()
