"""Paint the red ceremonial prayer cap inside its narrow native canvas."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
WORLD = HERE.parent
BASE = runpy.run_path(str(WORLD / 'spring-native-caps-direction-final-candidates-v1/prepare.py'))
SHADE = runpy.run_path(str(WORLD / 'spring-native-caps-direction-masks-v1/paint_views.py'))
HEAD, FOLLOW, CAP, IO, CODEC, WARDROBE, MOUNT, SHOP = (
    BASE[k] for k in ('HEAD', 'FOLLOW', 'CAP', 'IO', 'CODEC', 'WARDROBE', 'MOUNT', 'SHOP'))
ITEM = 161
PATHS = tuple(f'object/cap/cap44_{action}.img' for action in ('stand', 'walk'))


def paint(icon):
    artwork, proof = FOLLOW['cap_art'](ITEM, icon)
    front = artwork[3].convert('RGBa').resize((300, 300), Image.Resampling.LANCZOS).convert('RGBA')
    cap = front.crop((0, 0, 300, 193))
    cap_mask = Image.new('L', cap.size)
    pen = ImageDraw.Draw(cap_mask)
    pen.polygon(((15, 52), (49, 35), (122, 23), (125, 0), (177, 0), (181, 24), (253, 37), (286, 56),
                 (298, 77), (293, 102), (280, 125), (253, 166), (207, 181), (168, 188), (121, 182),
                 (64, 163), (32, 142), (15, 118), (2, 85)), fill=255)
    from PIL import ImageChops
    cap.putalpha(ImageChops.multiply(cap.getchannel('A'), cap_mask))
    east = Image.new('RGBA', front.size)
    east.alpha_composite(cap.resize((294, 180), Image.Resampling.LANCZOS), (1, 0))
    SHADE['feather'](east, front, (39, 45, 64, 100), (69, 45, 98, 100))
    rear = Image.new('RGBA', front.size)
    SHADE['plate'](rear, front, (23, 43, 32, 51), (4, 30, 96, 90),
                   [(0, 18), (25, 0), (77, 0), (100, 18), (95, 50), (80, 75), (61, 95),
                    (41, 95), (22, 80), (9, 54)])
    SHADE['feather'](rear, front, (0, 0, 100, 44), (1, 0, 99, 55), True)
    SHADE['arc'](rear, (13, 27, 87, 79), '#d9b765', 3, (4, 177))
    SHADE['arc'](rear, (22, 20, 78, 86), '#665083', 2, (17, 166))
    SHADE['arc'](rear, (29, 44, 70, 70), '#a386aa', 2, (30, 157))
    east, rear = SHADE['trim'](east), SHADE['trim'](rear)
    return (east, rear, ImageOps.mirror(east), front), proof


def fit(raw, action, views, actors, masks, order):
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    slots = meta['frames']
    if (meta['declaredCanvas'] != [42, 54] or meta['frameCount'] != 24 or meta['directions'] != 4
            or any(slot['empty'] or slot['pixelMode'] != 3 for slot in slots)):
        raise ValueError('The prayer hat no longer has the 42 × 54 native canvas and four six-position banks')
    old, aliases, mirrors = CAP['repeat_and_mirror'](raw, meta)
    chosen = {key: mask for key, mask in masks.items() if key[1] == action}
    cels, placements, reads = MOUNT['register'](ITEM, meta, old, aliases, mirrors, chosen, views)
    compiled, after, decoded = CODEC['replace_frames'](raw, cels)
    if IO['framing'](raw, slots) != IO['framing'](compiled, after['frames']):
        raise ValueError('The painted cap changed native windows or framing metadata')
    pictures = [image for _, image in decoded]
    checked = CAP['verify_pixels'](ITEM, pictures, aliases, mirrors, reads)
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
    return compiled, meta, pictures, placements, checked, preview


def build(client, check):
    catalog = IO['read'](HEAD['CATALOG'])
    row, = (row for row in catalog['items'] if row['item_id'] == ITEM)
    if FOLLOW['world_paths'](row) != list(PATHS):
        raise ValueError('Prayer cap paths differ from the native shop record')
    icon = FOLLOW['icon_records']()[ITEM]
    artwork, provenance = paint(icon)
    register = IO['read'](CAP['REGISTER'])
    actor_proof = BASE['actor_sources'](register['actorLayers'], client)
    actors = WARDROBE['load_actors'](register['actorLayers'])
    masks = CAP['fixed_actor_samples'](actors)
    order = register['registration']['layerOrders']
    items, sources, originals, actions = [], [], {}, {}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        pins = {catalog['sourceMember']: catalog['sourceMemberSha256'],
                prefix + CAP['CAP']['Z_INI']: register['layerDepthConfig']['sha256'],
                prefix + CAP['CAP']['Z_CFG']: register['compiledLayerSha256'],
                prefix + 'Client.exe': register['clientExeSha256']}
        if any(IO['digest'](archive.read(name)) != digest for name, digest in pins.items()):
            raise ValueError('Fixed shop database or native depths differ')
        if client and (IO['digest']((client / icon['nativePath']).read_bytes()) != icon['sha256']
                       or any(IO['digest']((client / name.removeprefix(prefix)).read_bytes()) != digest
                              for name, digest in pins.items() if name != catalog['sourceMember'])):
            raise ValueError('The designated original painting or layer resolver differs')
        commodity = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](commodity)
        if ITEM not in offers:
            raise ValueError('The prayer cap has no fixed native offer')
        for action, path in zip(('stand', 'walk'), PATHS, strict=True):
            original = archive.read(prefix + path)
            if client and (client / path).read_bytes() != original:
                raise ValueError(f'The designated client no longer has the fixed original at {path}')
            blob, meta, pictures, placement, checks, preview = fit(original, action, artwork, actors, masks, order)
            folder = HERE / action
            pin = {'nativePath': path, 'sourceLoose': True, 'sourcePacked': False, 'sourceSha256': IO['digest'](original)}
            sources.append({**pin, 'metadata': meta})
            frames = [{'index': i, **IO['png_write'](folder / f'{i:02}.png', image, check)} for i, image in enumerate(pictures)]
            items.append({**pin, **IO['write'](folder / Path(path).name, blob, check), 'frames': frames})
            actions[action] = {'contact': IO['png_write'](folder / 'native-contact.png', preview, check),
                               'registration': placement, 'faceAndHair': checks}
            originals[path] = original
    views = [IO['png_write'](HERE / f'view-{name}.png', image, check) for name, image in zip('enws', artwork, strict=True)]
    proof = IO['json_write'](HERE / 'render-evidence.json', {
        'itemId': ITEM, 'resourceId': 44, 'nativeCanvas': [42, 54], 'originalInventoryArt': provenance,
        'originalIconSha256': icon['sha256'], 'views': views, 'commodityRoutes': offers[ITEM],
        'faceAndHairActorSources': actor_proof, 'actionProof': actions, 'nativeRuntimeVerified': False}, check)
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
    print('One painted prayer cap, two native banks, 48 visual cels')


if __name__ == '__main__':
    main()
