"""Fit the engraved velvet crown while preserving its shared north and south native frames."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
WORLD = HERE.parent
COMMON = runpy.run_path(str(WORLD / 'spring-native-caps-direction-final-candidates-v1/prepare.py'))
SHADE = runpy.run_path(str(WORLD / 'spring-native-caps-direction-masks-v1/paint_views.py'))
HEAD, FOLLOW, CAP, IO, CODEC, READER, WARDROBE, MOUNT, SHOP = (
    COMMON[key] for key in ('HEAD', 'FOLLOW', 'CAP', 'IO', 'CODEC', 'READER', 'WARDROBE', 'MOUNT', 'SHOP'))
ITEM = 1192
PATHS = tuple(f'object/cap/cap163_{action}.img' for action in ('stand', 'walk'))


def artwork(icon):
    source, proof = FOLLOW['cap_art'](ITEM, icon)
    front = source[3].convert('RGBa').resize((300, 300), Image.Resampling.LANCZOS).convert('RGBA')
    side, _, _, _ = SHADE['velvet_wing'](front)
    crown = Image.new('RGBA', front.size)
    SHADE['plate'](crown, front, (61, 31, 67, 35), (1, 3, 99, 66),
                   [(0, 44), (10, 18), (19, 3), (30, 0), (43, 13), (55, 14),
                    (70, 2), (84, 3), (96, 24), (100, 50), (95, 80), (86, 94),
                    (72, 73), (59, 69), (50, 64), (40, 69), (29, 76), (15, 96), (5, 82)])
    gold = ImageDraw.Draw(crown)
    ridge = [(7, 30), (14, 16), (23, 9), (31, 8), (43, 16), (50, 18),
             (58, 16), (70, 8), (79, 8), (89, 16), (94, 30)]
    gold.line([(x * 3, y * 3) for x, y in ridge], fill='#92653e', width=10, joint='curve')
    gold.line([(x * 3, y * 3 - 2) for x, y in ridge], fill='#eac37b', width=5, joint='curve')
    for x in (26, 74):
        gold.ellipse(((x - 12) * 3, 46, (x + 12) * 3, 114), outline='#af8552', width=6)
        gold.line((((x - 9) * 3, 85), (x * 3, 56), ((x + 9) * 3, 85),
                   (x * 3, 107), ((x - 9) * 3, 85)), fill='#e4b978', width=5)
        gold.ellipse(((x - 2) * 3, 73, (x + 2) * 3, 87), fill='#ecbf76')
    SHADE['feather'](crown, front, (44, 9, 58, 37), (42, 17, 58, 39))
    tassel = front.crop((29, 141, 74, 300))
    return SHADE['trim'](side), SHADE['trim'](crown), SHADE['trim'](tassel), proof


def shared_panel(crown, tassels, old, phase, rules):
    w, h = old.size
    denied = Image.new('L', old.size)
    for threshold, face, _, maximum, _ in rules:
        if threshold == 32 and maximum == 0:
            denied = ImageChops.lighter(denied, face)
    available = ImageOps.invert(denied)
    best = None
    for width_ratio in (1, .96, .92, .88):
        width = round(w * width_ratio)
        x = (w - width) // 2
        for height_ratio in (.50, .46, .54, .56, .41, .60):
            height = round(h * height_ratio)
            for y in (0, 1, 2):
                panel = Image.new('RGBA', old.size)
                crest = crown.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
                panel.alpha_composite(crest, (x, y))
                for inset in (0, 2, 4, 6):
                    picture = panel.copy()
                    start = max(0, y + height - 4)
                    cord_width = max(3, round(w * .095))
                    tail = tassels.convert('RGBa').resize((cord_width, h - start), Image.Resampling.LANCZOS).convert('RGBA')
                    picture.alpha_composite(tail, (inset, start))
                    picture.alpha_composite(ImageOps.mirror(tail), (w - inset - cord_width, start))
                    alpha = picture.getchannel('A')
                    clean = ImageChops.multiply(alpha, available)
                    authored = sum(alpha.histogram()[32:])
                    visible = sum(clean.histogram()[32:])
                    if not authored or visible < .79 * authored:
                        continue
                    picture.putalpha(clean)
                    if not CAP['matches'](picture, rules):
                        continue
                    image = ImageEnhance.Brightness(picture.convert('RGB')).enhance(CAP['STRENGTH'][phase]).convert('RGBA')
                    image.putalpha(clean)
                    cost = (1 - width_ratio) * 60 + abs(.51 - height_ratio) * 25 + (authored - visible) / 30 + y
                    fit = {'crestXYWH': [x, y, width, height], 'tasselTop': start, 'tasselInset': inset,
                           'materialPixels': visible, 'removedFacePixels': authored - visible}
                    if best is None or cost < best[0]:
                        best = cost, image, fit
    if best is None:
        raise ValueError('The carved shared panel cannot preserve all native face and hair constraints')
    return best[1:]


def fit(raw, action, art, actors, masks, order):
    side, crown, tassels, _ = art
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    slots = metadata['frames']
    if (metadata['declaredCanvas'] != [100, 100] or metadata['frameCount'] != 24 or metadata['directions'] != 4
            or any(slot['empty'] or slot['pixelMode'] != 3 for slot in slots)):
        raise ValueError('The native crown geometry is no longer four six-frame banks')
    old, aliases, mirrors = CAP['repeat_and_mirror'](raw, metadata)
    if aliases[6:12] != aliases[18:24]:
        raise ValueError('The native north and south crown frames no longer share payload aliases')
    samples = {key: value for key, value in masks.items() if key[1] == action}
    limits, readings = CAP['frame_constraints'](ITEM, old, slots, metadata, aliases, mirrors, samples)
    shapes, placements = {}, {}
    for i, anchor in enumerate(aliases):
        facing, phase = divmod(i, 6)
        if anchor != i:
            shapes[i], placements[i] = shapes[anchor], {'repeatOf': anchor}
        elif i in mirrors:
            shapes[i], placements[i] = ImageOps.mirror(shapes[mirrors[i]]), {'mirrorOf': mirrors[i]}
        elif facing == 1:
            shapes[i], placements[i] = shared_panel(crown, tassels, old[i], phase, limits[i])
        else:
            picture = side if facing == 0 else ImageOps.mirror(side)
            shapes[i], placements[i] = MOUNT['CLEARANCE']['fit'](picture, old[i], facing, phase, limits[i], ITEM)
    result, new, decoded = CODEC['replace_frames'](raw, shapes)
    if IO['framing'](raw, slots) != IO['framing'](result, new['frames']):
        raise ValueError('The engraved cap changed native frame headers or offsets')
    frames = [picture for _, picture in decoded]
    evidence = CAP['verify_pixels'](ITEM, frames, aliases, mirrors, readings)
    return result, metadata, frames, placements, evidence, CAP['native_preview'](ITEM, frames, slots, metadata, actors, order)


def build(client, check):
    catalog = IO['read'](HEAD['CATALOG'])
    item, = [row for row in catalog['items'] if row['item_id'] == ITEM]
    if FOLLOW['world_paths'](item) != list(PATHS):
        raise ValueError('The native 1192 catalog mapping changed')
    icon = FOLLOW['icon_records']()[ITEM]
    geometry = IO['read'](CAP['REGISTER'])
    proof = COMMON['actor_sources'](geometry['actorLayers'], client)
    actors = WARDROBE['load_actors'](geometry['actorLayers'])
    masks = CAP['fixed_actor_samples'](actors)
    order = geometry['registration']['layerOrders']
    art = artwork(icon)
    output, sources, originals, rendering = [], [], {}, {}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']: catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: geometry['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: geometry['compiledLayerSha256'],
                prefix + 'Client.exe': geometry['clientExeSha256']}
        if any(IO['digest'](archive.read(path)) != sha for path, sha in pins.items()):
            raise ValueError('Fixed catalog, renderer or owner ordering differs')
        if client and (IO['digest']((client / icon['nativePath']).read_bytes()) != icon['sha256']
                       or any(IO['digest']((client / path.removeprefix(prefix)).read_bytes()) != sha
                              for path, sha in pins.items() if path.startswith(prefix) and path != catalog['sourceMember'])):
            raise ValueError('The designated artwork or layer resolver differs')
        commodity = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](commodity)
        if ITEM not in offers:
            raise ValueError('Catalog no longer offers the carved crown')
        for action, path in zip(('stand', 'walk'), PATHS, strict=True):
            fixed = archive.read(prefix + path)
            if client and (client / path).read_bytes() != fixed:
                raise ValueError(f'Another batch changed the live crown at {path}')
            native, meta, frames, placements, checks, preview = fit(fixed, action, art, actors, masks, order)
            folder = HERE / action
            contact = IO['png_write'](folder / 'native-contact.png', preview, check)
            pngs = [{'index': i, **IO['png_write'](folder / f'{i:02}.png', image, check)} for i, image in enumerate(frames)]
            pin = {'nativePath':path, 'sourceSha256': IO['digest'](fixed), 'sourceLoose': True, 'sourcePacked': False}
            output.append({**pin, **IO['write'](folder / Path(path).name, native, check), 'frames': pngs})
            sources.append({**pin, 'metadata': meta})
            originals[path] = fixed
            rendering[action] = {'contact': contact, 'fit': placements, 'faceAndHair': checks}
    view = [IO['png_write'](HERE / f'source-{key}.png', part, check) for key, part in zip(('side', 'engraved', 'tassel'), art[:3])]
    report = IO['json_write'](HERE / 'render-evidence.json', {
        'itemId': ITEM, 'resourceId': 163, 'nativeRecord': 'North and south still share the same original frame aliases.',
        'originalIconSha256': icon['sha256'], 'originalArt': art[3], 'viewPaintings': view, 'actionProof': rendering,
        'faceAndHairActorSources': proof, 'nativeRuntimeVerified': False}, check)
    directory = HERE / 'overlay'
    contract = IO['json_write'](directory / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': sources}, check)
    manifest = directory / 'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': output,
        'sourceContract': contract, 'renderEvidence': report, 'nativeRuntimeVerified': False}, check)
    return manifest, record, originals, output


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--client-root', type=Path)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    args = cli.parse_args()
    result = build(args.client_root, args.check)
    if args.fixture:
        CAP['exercise'](*result, args.check)
    print('One carved crown, two native paths, 48 tested cels')


if __name__ == '__main__':
    main()
