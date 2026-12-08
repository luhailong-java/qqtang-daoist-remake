"""Paint the original mint glass helmet as hardware worn over the live actor."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
WORLD = HERE.parent
COMMON = runpy.run_path(str(WORLD / 'spring-native-caps-direction-final-candidates-v1/prepare.py'))
HEAD, FOLLOW, CAP, IO, CODEC, WARDROBE, SHOP = (
    COMMON[key] for key in ('HEAD', 'FOLLOW', 'CAP', 'IO', 'CODEC', 'WARDROBE', 'SHOP'))
ITEM = 1303
PATHS = tuple(f'object/cap/cap183_{action}.img' for action in ('stand', 'walk'))


def paint(facing, phase):
    """Three equipment views. The fixed west bank shares the north payloads."""
    canvas = Image.new('RGBA', (288, 300))
    glass = ImageDraw.Draw(canvas)
    glass.ellipse((3, 2, 284, 267), fill='#a0d1bc12')
    glass.ellipse((6, 6, 281, 263), outline='#6b9b8ca1', width=13)
    glass.ellipse((15, 15, 272, 253), outline='#aad1b75f', width=9)
    glass.arc((21, 19, 267, 249), 14, 155, fill='#86b9a671', width=4)
    glass.arc((15, 14, 272, 252), 188, 336, fill='#dcead2b8', width=7)
    glass.arc((31, 25, 255, 244), 196, 252, fill='#b8d8bf64', width=4)
    shine = Image.new('RGBA', canvas.size)
    light = ImageDraw.Draw(shine)
    drift = (-8, -8, -2, 5, 5, 12)[phase]
    if facing == 0:
        light.arc((22 + drift, 13, 261 + drift, 217), 284, 324, fill='#f6f4d9ff', width=13)
        light.arc((26, 19, 252, 212), 331, 341, fill='#e7efcea8', width=7)
    else:
        light.arc((23 + drift, 15, 264 + drift, 220), 197, 235, fill='#f6f4d9ff', width=13)
        light.arc((24, 21, 262, 217), 240, 249, fill='#e7efcea8', width=7)
    canvas.alpha_composite(shine.filter(ImageFilter.GaussianBlur(.9)))
    hardware = ImageDraw.Draw(canvas)
    hub_x, hub_y = ((245, 201), (41, 209), (245, 208))[facing]
    hardware.ellipse((hub_x - 30, hub_y - 34, hub_x + 29, hub_y + 27), fill='#744b36', outline='#6a5041', width=4)
    hardware.ellipse((hub_x - 26, hub_y - 30, hub_x + 27, hub_y + 24), fill='#c1874e')
    hardware.arc((hub_x - 24, hub_y - 29, hub_x + 27, hub_y + 23), 173, 336, fill='#fbe19b', width=9)
    hardware.ellipse((hub_x - 14, hub_y - 19, hub_x + 16, hub_y + 14), fill='#5c9d87', outline='#795f45', width=4)
    hardware.arc((hub_x - 10, hub_y - 16, hub_x + 12, hub_y + 11), 175, 322, fill='#bde3bc', width=5)
    hardware.polygon(((69, 250), (114, 261), (176, 261), (222, 246), (215, 279), (186, 293),
                      (112, 297), (78, 283)), fill='#4c776c')
    hardware.line(((73, 252), (112, 269), (179, 269), (219, 248)), fill='#d8dec0', width=9, joint='curve')
    hardware.line(((84, 279), (120, 287), (180, 284), (210, 271)), fill='#88b59c', width=8, joint='curve')
    chip_x = (157, 117, 143)[facing]
    hardware.rounded_rectangle((chip_x - 26, 267, chip_x + 26, 294), radius=12,
                               fill='#d7ac7c', outline='#785f47', width=4)
    hardware.ellipse((chip_x - 8, 273, chip_x + 8, 288), fill='#719b75', outline='#fae4ad', width=3)
    return canvas


def clearance(picture, stock, rules):
    """Keep the new visor transparent anywhere an actor would gain face coverage."""
    new = picture.getchannel('A')
    fixed = stock.getchannel('A')
    for level, face, _, _, _ in rules:
        forbidden = ImageChops.multiply(face, fixed.point(lambda alpha: 255 if alpha < level else 0))
        safer = new.point(lambda alpha: min(alpha, level - 10))
        new = Image.composite(safer, new, forbidden)
    for level, _, hair, _, mounted in rules:
        if not mounted or WARDROBE['overlap'](new.point(lambda a: 255 if a >= level else 0), hair):
            continue
        permitted = ImageChops.multiply(hair, fixed.point(lambda a: 255 if a >= level else 0))
        for check_level, face, _, _, _ in rules:
            if check_level <= level:
                forbidden = ImageChops.multiply(face, fixed.point(lambda a: 255 if a < check_level else 0))
                permitted = ImageChops.subtract(permitted, forbidden)
        strength = ImageChops.multiply(new, permitted)
        bright = strength.getextrema()[1]
        options = strength.point(lambda a: 255 if a == bright else 0) if bright else permitted
        locations = [(x, y) for y in range(new.height) for x in range(new.width) if options.getpixel((x, y))]
        if not locations:
            raise ValueError('The original glass contact cannot be safely maintained')
        x, y = locations[0]
        new.putpixel((x, y), level)
        if picture.getpixel((x, y))[3] == 0:
            picture.putpixel((x, y), (162, 202, 172, level))
    picture.putalpha(new)
    return picture


def fit(raw, action, actors, samples, order):
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    slots = meta['frames']
    if (meta['declaredCanvas'] != [100, 100] or meta['frameCount'] != 24 or meta['directions'] != 4
            or any(slot['empty'] or slot['pixelMode'] != 3 for slot in slots)):
        raise ValueError('The visor no longer has four six-frame glass banks')
    originals, aliases, mirrors = CAP['repeat_and_mirror'](raw, meta)
    if aliases[6:12] != aliases[12:18] or mirrors:
        raise ValueError('The visor north and west no longer share their fixed frame payloads')
    limits, reads = CAP['frame_constraints'](ITEM, originals, slots, meta, aliases, mirrors,
        {key: mask for key, mask in samples.items() if key[1] == action})
    cels = {}
    for index, alias in enumerate(aliases):
        if index != alias:
            cels[index] = cels[alias]
            continue
        direction, phase = divmod(index, 6)
        stock = originals[index]
        facing = {0: 0, 1: 1, 3: 2}[direction]
        picture = paint(facing, phase).convert('RGBa').resize(stock.size, Image.Resampling.LANCZOS).convert('RGBA')
        picture = clearance(picture, stock, limits[index])
        alpha = picture.getchannel('A')
        if not CAP['matches'](picture, limits[index]) or sum(alpha.histogram()[32:]) < 500:
            raise ValueError(f'Frame {index}: visible shell or actor clearance did not pass')
        cels[index] = picture
    compiled, after, decoded = CODEC['replace_frames'](raw, cels)
    if IO['framing'](raw, slots) != IO['framing'](compiled, after['frames']):
        raise ValueError('The painted glass changed native window or framing metadata')
    pictures = [image for _, image in decoded]
    checks = CAP['verify_pixels'](ITEM, pictures, aliases, mirrors, reads)
    preview = Image.new('RGBA', (428, 112 * len(actors)), '#263d32')
    labels = ImageDraw.Draw(preview)
    phase = 2 if action == 'walk' else 0
    for row, (actor, layers) in enumerate(actors.items()):
        for direction, name in enumerate('ENWS'):
            index = direction * 6 + phase
            tiles = WARDROBE['at_camera'](layers[action], direction, phase, action)
            tiles['cap'] = pictures[index], slots[index]['frameOffset']
            canvas = Image.new('RGBA', (100, 100), '#46634e')
            for layer in order[action][direction]:
                if layer in tiles:
                    image, origin = tiles[layer]
                    canvas.alpha_composite(image, tuple(origin))
            x, y = 3 + direction * 106, row * 112
            labels.text((x, y + 1), f'{actor} {action} {name}', fill='#f0e1bc')
            preview.alpha_composite(canvas, (x, y + 11))
    return compiled, meta, pictures, checks, preview


def build(client, check):
    catalog = IO['read'](HEAD['CATALOG'])
    row, = (row for row in catalog['items'] if row['item_id'] == ITEM)
    if FOLLOW['world_paths'](row) != list(PATHS):
        raise ValueError('Visor paths differ from the native shop record')
    icon = FOLLOW['icon_records']()[ITEM]
    _, provenance = FOLLOW['cap_art'](ITEM, icon)
    registration = IO['read'](CAP['REGISTER'])
    evidence_actors = COMMON['actor_sources'](registration['actorLayers'], client)
    actors = WARDROBE['load_actors'](registration['actorLayers'])
    masks = CAP['fixed_actor_samples'](actors)
    order = registration['registration']['layerOrders']
    items, sources, originals, actions = [], [], {}, {}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']: catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: registration['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: registration['compiledLayerSha256'],
                prefix + 'Client.exe': registration['clientExeSha256']}
        if any(IO['digest'](archive.read(name)) != digest for name, digest in pins.items()):
            raise ValueError('Fixed shop database or native depth resolver differs')
        if client and (IO['digest']((client / icon['nativePath']).read_bytes()) != icon['sha256']
                       or any(IO['digest']((client / name.removeprefix(prefix)).read_bytes()) != digest
                              for name, digest in pins.items() if name != catalog['sourceMember'])):
            raise ValueError('The designated original painting or layer resolver differs')
        commodity = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](commodity)
        if ITEM not in offers:
            raise ValueError('The visor has no fixed native offer')
        for action, path in zip(('stand', 'walk'), PATHS, strict=True):
            original = archive.read(prefix + path)
            if client and (client / path).read_bytes() != original:
                raise ValueError(f'The designated client no longer has the fixed native bank at {path}')
            result, meta, pictures, checks, preview = fit(original, action, actors, masks, order)
            folder = HERE / action
            pin = {'nativePath': path, 'sourceLoose': True, 'sourcePacked': False, 'sourceSha256': IO['digest'](original)}
            sources.append({**pin, 'metadata': meta})
            frames = [{'index': i, **IO['png_write'](folder / f'{i:02}.png', image, check)} for i, image in enumerate(pictures)]
            items.append({**pin, **IO['write'](folder / Path(path).name, result, check), 'frames': frames})
            actions[action] = {'contact': IO['png_write'](folder / 'native-contact.png', preview, check), 'faceAndHair': checks}
            originals[path] = original
    views = [IO['png_write'](HERE / f'view-{facing}.png', paint(index, 0), check)
             for index, facing in enumerate(('east', 'north-west', 'south'))]
    proof = IO['json_write'](HERE / 'render-evidence.json', {
        'itemId': ITEM, 'resourceId': 183, 'originalInventoryArt': provenance,
        'originalIconSha256': icon['sha256'], 'views': views, 'commodityRoutes': offers[ITEM],
        'faceAndHairActorSources': evidence_actors, 'actionProof': actions, 'nativeRuntimeVerified': False}, check)
    overlay = HERE / 'overlay'
    contract = IO['json_write'](overlay / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': sources}, check)
    manifest = overlay / 'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
        'sourceContract': contract, 'renderEvidence': proof, 'nativeRuntimeVerified': False}, check)
    return manifest, record, originals, items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    result = build(args.client_root, args.check)
    if args.fixture:
        CAP['exercise'](*result, args.check)
    print('One glass visor, two native paths, 48 retained or repainted cels')


if __name__ == '__main__':
    main()
