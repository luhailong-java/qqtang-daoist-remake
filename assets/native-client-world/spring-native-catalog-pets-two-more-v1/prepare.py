"""Bind two more owned companion paintings to their original native movement."""

import argparse
from math import cos, hypot, sin
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-pets-next-v1/prepare.py'))
IO, CODEC, WORLD, FIRST, AUDIT = (BASE[k] for k in ('IO', 'CODEC', 'WORLD', 'FIRST', 'AUDIT'))
FOLDER = 'assets/native-client-ui/extra-icons-v1/painted-cells'
ART = {
    4: (23, '5d72935531af7afe26c28209d6ce44bcd13b476438a1bdfd67d6db1371643eaa'),
    6: (24, '172dd5b164d1e2f8f4f6a867a05378b16edb54ab71f59f9ed3e8a0662d003787'),
}
SIDES = BASE['SIDES']


def normalized_box(image, box):
    w, h = image.size
    return tuple(round(v * (w if i % 2 == 0 else h)) for i, v in enumerate(box))


def own_front(model):
    cell, pin = ART[model]
    path = WORLD['verified']({'file': f'{FOLDER}/class-{cell:03}.png', 'sha256': pin})
    with Image.open(path) as image:
        alpha = image.getchannel('A').point(lambda a: max(0, (a-28)*255//227))
        copy = image.copy()
        copy.putalpha(alpha)
        return copy.crop(alpha.getbbox()), IO['record'](path)


def rotated_material(front, model):
    """Turn the rounded portrait volume using the original fur's swatch."""
    width, height = front.size
    box = (.22,.53,.28,.65) if model == 4 else (.155,.475,.24,.665)
    swatch = front.crop(normalized_box(front, box)).filter(ImageFilter.GaussianBlur(.85))
    src = swatch.load()
    neutral = ImageStat.Stat(swatch).mean[:3]
    projected = Image.new('RGBA', front.size)
    out = projected.load()
    for y in range(height):
        v = y / (height-1)
        for x in range(width):
            u = x / (width-1)
            tx = int((x*.59+y*.17+5*sin(y/7)) % swatch.width)
            ty = int((y*.77+x*.14+4*cos(x/9)) % swatch.height)
            rgb = src[tx,ty][:3]
            highlight = max(0, 1 - hypot((u-.34)*1.70, (v-.36)*1.8))
            shadow = max(0, hypot((u-.48)*1.55, (v-.41)*1.42)-.44)
            brightness = int((32 if model == 4 else 38)*highlight - 25*shadow)
            grain = .65 if model == 4 else .38
            out[x,y] = tuple(max(0,min(255,round(v*grain + base*(1-grain) + brightness)))
                             for v,base in zip(rgb,neutral,strict=True)) + (255,)
    return projected.filter(ImageFilter.GaussianBlur(1.05))


def projection(model):
    front, art = own_front(model)
    w, h = front.size
    back = front.copy()
    base_alpha = front.getchannel('A')
    material = rotated_material(front, model)
    area = (.24,.24,1.04,.92) if model == 4 else (.22,.335,.79,.895)
    cover = BASE['smooth_mask'](front.size, normalized_box(front, area), 4)
    material.putalpha(ImageChops.multiply(base_alpha, cover))
    back.alpha_composite(material)
    if model == 4:
        arc_mask = Image.new('L', front.size)
        ImageDraw.Draw(arc_mask).arc(normalized_box(front, (.08,.575,.96,.84)), 16, 164, fill=215, width=7)
        arc = Image.new('RGBA', front.size, (44,86,52,255))
        arc.putalpha(ImageChops.multiply(arc_mask.filter(ImageFilter.GaussianBlur(.85)), base_alpha))
        back.alpha_composite(arc)
    back.putalpha(base_alpha)
    side = back.copy()
    face = front.copy()
    window = (.49,.25,.96,.74) if model == 4 else (.44,.38,.78,.84)
    face_mask = BASE['smooth_mask'](front.size, normalized_box(front, window), 4)
    face.putalpha(ImageChops.multiply(base_alpha, face_mask))
    x,y,xx,yy = face.getchannel('A').getbbox()
    near = face.crop((x,y,xx,yy))
    narrowed = near.convert('RGBa').resize((round(near.width*.78), near.height), Image.Resampling.LANCZOS).convert('RGBA')
    side.alpha_composite(narrowed, (round(w*.57), y))
    side.putalpha(base_alpha)
    return {'east': side, 'north': back, 'south': front}, art


def render(raw, native, cels, model, action, check):
    n = 16 if model == 4 and action == 'stand' else 24
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (meta['version'], meta['frameCount'], meta['directions'], meta['declaredCanvas'],
        meta['trailingByteLength']) != (65536, n, 4, [100, 100], 0):
        raise ValueError('Fixed companion geometry changed')
    if any(frame['empty'] or frame['pixelMode'] != 3 for frame in meta['frames']):
        raise ValueError('Unexpected companion pixel mode or empty position')
    original = [CODEC['decode_native_frame'](raw, f) for f in meta['frames']]
    aliases = FIRST['aliases'](original)
    stride = n//4
    visuals = {}
    for i, img in enumerate(original):
        direction, phase = divmod(i, stride)
        if aliases[i] < i:
            visuals[i] = visuals[aliases[i]]
        elif direction == 2:
            mate = i - stride * 2
            if img.size != original[mate].size or img.tobytes() != ImageOps.mirror(original[mate]).tobytes():
                raise ValueError('The fixed side mirror contract changed')
            visuals[i] = ImageOps.mirror(visuals[mate])
        else:
            visuals[i] = BASE['fit'](cels[SIDES[direction]], img, phase if phase<4 else phase-1)
    output, adapted, decoded = CODEC['replace_frames'](raw, visuals)
    if FIRST['aliases']([img for _, img in decoded]) != aliases:
        raise ValueError(f'Pet {model} {action}: original pose aliases changed')
    if IO['framing'](raw, meta['frames']) != IO['framing'](output, adapted['frames']):
        raise ValueError('Companion nonpixel headers changed')
    folder = HERE / str(model) / action
    contact = Image.new('RGB', (stride*112, 4*116), '#324739')
    draw = ImageDraw.Draw(contact)
    poses = []
    for i, (slot, image) in enumerate(decoded):
        panel = Image.new('RGBA', (100, 100), '#456352')
        panel.alpha_composite(image, tuple(slot['frameOffset']))
        x,y = i%stride*112, i//stride*116
        contact.paste(panel, (x+4,y+14))
        draw.text((x+5,y+3), f'{model} {SIDES[i//stride]} {i}', fill='#fff2cf')
        poses.append({'index': i, **IO['png_write'](folder / f'{i:02}.png', image, check)})
    native_info = {'nativePath': native, 'sourceSha256': IO['digest'](raw), 'sourcePacked': False, 'sourceLoose': True}
    rec = IO['write'](folder / Path(native).name, output, check)
    preview = IO['png_write'](folder / 'contact.png', contact, check)
    return {**native_info, **rec, 'frames': poses, 'contact': preview}, {**native_info, 'metadata': meta}


def build(check):
    items, contracts, originals, evidence = [], [], {}, []
    prefix = AUDIT['PREFIX']
    catalog = IO['read'](ROOT / 'references/qqtang-item-data/catalog.json')
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        inputs = AUDIT['audited_inputs'](archive)
        levels = AUDIT['levels'](inputs['config/PetCfg.ini'])
        routes = {type_id: row for type_id,row in levels.items() if row.get(7) in ART}
        sources = {row['modelId']: row for row in AUDIT['world_records'](archive, routes, {})}
        for model in ART:
            cels, art = projection(model)
            proof = {'modelId': model, 'originalArt': art, 'provenance': IO['record'](ROOT/(art['file']+'.provenance.json')),
                     'routes': {pet_type: level for pet_type,level in routes.items() if level.get(7) == model}}
            for action, info in zip(('stand', 'walk'), sources[model]['paths'], strict=True):
                native = f'object/pet/pet{model}_{action}.img'
                if info['nativePath'] != native or tuple(info['sourceSha256ByLane']) != ('loose',):
                    raise ValueError('Fixed native companion render path changed')
                stock = archive.read(prefix + native)
                output, source = render(stock, native, cels, model, action, check)
                items.append(output)
                originals[native] = stock
                contracts.append(source)
            evidence.append(proof)
    overlay = HERE / 'overlay'
    source = IO['json_write'](overlay / 'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': contracts}, check)
    art = IO['json_write'](overlay / 'art-evidence.json',
        {'items': evidence, 'inputs': AUDIT['PINS'],
         'method': 'Stand and walk with original model-indexed material, matching projection and shadow.'}, check)
    manifest = overlay / 'manifest.json'
    rec = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': source,
                                    'renderEvidence': art, 'items': items}, check)
    WORLD['exercise'](manifest, rec, originals, items, check)
    print(f'{len(items)} companion paths, {sum(len(i["frames"]) for i in items)} positions verified')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    build(args.check)
