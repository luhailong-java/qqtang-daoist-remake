"""Fit Role22's existing stand and walk dye planes to the original Princess Iron Fan artwork."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
COLOR_HOME = PILOT / 'classics-iron-fan-native-locomotion-v1'
COLOR_MANIFEST = COLOR_HOME / 'tie-shan-gong-zhu-stock-v1/manifest.json'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
MOTION = COLOR['PRINCESS']
DIRECTIONS = COLOR['NATIVE']['DIRECTIONS']
DIAO = runpy.run_path(str(PILOT / 'classics-diao-chan-native-locomotion-dye-v1/prepare.py'))
GZ, DYE, SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, ACTIONS = (
    DIAO[key] for key in ('GZ', 'DYE', 'SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE', 'ACTIONS')
)
TYPES = {'hair': 13, 'cloth': 22}
MATERIALS = {'hair': ('hairLight', 'red', 'pink'), 'cloth': ('scarlet', 'red', 'cream')}


def registration(stock, active, client):
    role = COLOR['NATIVE']['registration'](MOTION, client)
    depth, registry = role['zOrder'], role['sourceHashes']
    donors = {row['nativePath']: row for row in IO['read'](COLOR_MANIFEST)['items']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        renderer = GZ['registered_art'](exe, client)
        loose = {name.removeprefix(PREFIX).casefold() for name in archive.namelist() if name.startswith(PREFIX)}
    routes, absent = [], []
    for action in ACTIONS:
        for part in COLOR['PARTS']:
            normal = MOTION.native_path(action, part)
            path = normal.removesuffix('.img') + '_m.img'
            is_declared = part in TYPES
            if path in loose or (client and (client / path).is_file()):
                raise ValueError(f'A loose resource shadows the Role22 dye path: {path}')
            if (path in stock[2], path in active[2]) != (is_declared, is_declared):
                raise ValueError(f'Packed Role22 dye inventory differs: {path}')
            row = {'roleId': 22, 'layer': part, 'action': action, 'nativePath': path, 'normalPath': normal}
            if not is_declared:
                absent.append({**row, 'fixedArchivePacked': False, 'activePackageEntry': False})
                continue
            if normal not in donors or normal not in stock[2] or normal not in active[2]:
                raise ValueError(f'Role22 color donor is missing at {normal}')
            key = (TYPES[part] << 24) | (12201 << 8) | ACTIONS[action][0]
            donor = {key: donors[normal][key] for key in ('nativePath', 'file', 'sha256')}
            routes.append({**row, 'normalArtwork': donor, 'resourceKey': key, 'dyeKey': key | 128})
    return role, depth, registry, renderer, donors, routes, absent


def load(data, action):
    meta, aliases, framing = DYE['signature'](data)
    if ((meta['version'], meta['declaredCanvas'], meta['directions'], meta['frameCount'], meta['trailingByteLength'])
            != (65536, [100, 100], 4, ACTIONS[action][1], 0)
            or any(frame['empty'] or frame['pixelMode'] != 3 for frame in meta['frames'])):
        raise ValueError(f'Unexpected four-direction DIMG geometry for {action}')
    return meta, aliases, framing, [NATIVE['decode_native_frame'](data, slot) for slot in meta['frames']]


def pigments(donor, part, palette):
    allowed = MATERIALS[part]
    selected = tuple(palette[name] for name in allowed)
    protected = tuple(color for name, color in palette.items() if name not in allowed)

    def distance(pixel, group):
        return min(sum((a - b) ** 2 for a, b in zip(pixel, color, strict=True)) for color in group)

    rows, retained = [], 0
    for r, g, b, alpha in donor.get_flattened_data():
        pixel = (r, g, b)
        # Garment silk uses red and ivory. The greens and metallic fan ribs
        # use separate swatches even though they occupy the same cloth layer.
        red_silk = r > g * 1.35 and r > b * 1.18 and b > g * .63
        pale_silk = r >= 200 and r * .83 <= g <= r * .93 and r * .53 < b < r * .71
        silk = part != 'cloth' or red_silk or pale_silk
        if alpha < 8 or not silk or distance(pixel, selected) + 35 >= distance(pixel, protected):
            rows.append((0, 0, 0, 0))
            retained += alpha >= 32
            continue
        value = round(.2126 * r + .7152 * g + .0722 * b)
        rows.append((value, value, value, round(alpha * (.58 if part == 'hair' else .90))))
    matte = Image.new('RGBA', donor.size)
    matte.putdata(rows)
    return matte, retained


def encode(route, source, normal, palette, check):
    action, part, path = (route[key] for key in ('action', 'layer', 'nativePath'))
    meta, aliases, framing, baseline = load(source, action)
    color_meta, _, _, original = load(normal, action)
    span = ACTIONS[action][1] // 4
    registered = []
    for artwork, before, target in zip(original, color_meta['frames'], meta['frames'], strict=True):
        matte, reserved = pigments(artwork, part, palette)
        registered.append((GZ['at_coordinates'](matte, before, target), reserved))
    allowed = [DIAO['support'](matte) for matte, _ in registered]
    masks, shades, mirrors = DIAO['encode_masks']([matte for matte, _ in registered], baseline, aliases, span)
    payload, _, decoded = NATIVE['replace_frames'](source, masks)
    _, next_aliases, next_framing = DYE['signature'](payload)
    if (len(payload), next_aliases, next_framing) != (len(source), aliases, framing):
        raise ValueError(f'DIMG framing or existing repeat group changed at {path}')
    if any(ImageOps.mirror(decoded[a][1]).tobytes() != decoded[b][1].tobytes() for a, b in mirrors):
        raise ValueError(f'Native left-right mirror groups changed at {path}')
    frames, preview = [], []
    output = HERE / 'planes' / part / action
    for index, (slot, art) in enumerate(decoded):
        before, after = GZ['area'](baseline[index]), GZ['area'](art)
        leaked = ImageChops.subtract(DIAO['support'](art), allowed[index]).histogram()[255]
        chroma = max((max(pixel[:3]) - min(pixel[:3]) for pixel in art.get_flattened_data() if pixel[3] >= 8),
                     default=0)
        if leaked or chroma > 8 or not 0 < after <= before * 1.30:
            raise ValueError(f'{path}/{index}: A32 {after}/{before}; material leakage {leaked}; chroma {chroma}')
        if NATIVE['encode_pixels'](art, 3) == NATIVE['encode_pixels'](baseline[index], 3):
            raise ValueError(f'Original dye pixels survive at {path}/{index}')
        record = IO['png_write'](output / f'{index:02}.png', art, check)
        frames.append({'index': index, **record, 'sourceVisibleA32': before, 'dyeVisibleA32': after,
                       'protectedColorA32': registered[index][1], 'outsideMaterialA8': leaked, 'maximumChroma': chroma,
                       'dyeOffset': slot['frameOffset'], 'colorOffset': color_meta['frames'][index]['frameOffset'],
                       'sourcePhase': aliases[index], 'phaseShade': shades[aliases[index]]})
        preview.append((art, tuple(slot['frameOffset'])))
    return payload, meta, frames, preview, mirrors


def contact(depth, donors, masks, check):
    clips = {}
    for action in ACTIONS:
        for part in COLOR['PARTS']:
            data = DYE['checked'](donors[MOTION.native_path(action, part)]).read_bytes()
            meta, _, _, pictures = load(data, action)
            clips[action, part] = [(art, tuple(slot['frameOffset'])) for art, slot in zip(pictures, meta['frames'], strict=True)]
    board = Image.new('RGBA', (7 * 106, 4 * 235), '#283b34')
    pen = ImageDraw.Draw(board)
    for facing, direction in enumerate(DIRECTIONS):
        for column in range(7):
            action = 'stand' if column == 0 else 'walk'
            index = facing if column == 0 else facing * 6 + column - 1
            for dyed in (False, True):
                tile = Image.new('RGBA', (100, 100))
                for part in depth[action][facing]:
                    if part not in COLOR['PARTS']:
                        continue
                    art, offset = clips[action, part][index]
                    tile.alpha_composite(art, offset)
                    if dyed and part in TYPES:
                        matte, offset = masks[action, part][index]
                        tile.alpha_composite(GZ['sample_tint'](matte), offset)
                x, y = 106 * column, 235 * facing + 116 * dyed
                sample = tile.crop((21, 17, 79, 87)).resize((94, 108), Image.Resampling.NEAREST)
                board.alpha_composite(sample, (x + 5, y))
                pen.text((x+3, y+106), f'{direction} {action} {max(0, column-1)} {"tint" if dyed else "base"}',
                         fill='#f0ddad')
    return IO['png_write'](HERE / 'native-contact.png', board, check)


def build(base, client, check):
    stock = INDEXED(SOURCE)
    active = stock if base == SOURCE else INDEXED(base)
    if not active[0].startswith(stock[0]):
        raise ValueError('The chosen package lacks the fixed native prefix')
    role, depth, registry, renderer, donors, routes, absent = registration(stock, active, client)
    palette = {name: ImageColor.getrgb(value) for name, value in COLOR['ART']['COLORS'].items()}
    items, sources, traces, masks = [], [], [], {}
    for route in routes:
        path, normal = route['nativePath'], route['normalPath']
        entry = stock[2][path]
        source, packed = READER.unpack_resource(stock[0], entry)
        if active[2][path] != entry or READER.unpack_resource(active[0], active[2][path]) != (source, packed):
            raise ValueError(f'The chosen package already changes {path}')
        color = DYE['checked'](route['normalArtwork']).read_bytes()
        if color == READER.unpack_resource(stock[0], stock[2][normal])[0]:
            raise ValueError(f'Project color artwork is required for {normal}')
        if active is not stock and color != READER.unpack_resource(active[0], active[2][normal])[0]:
            raise ValueError(f'Project color artwork is missing in the package: {normal}')
        data, geometry, frames, samples, mirrors = encode(route, source, color, palette, check)
        item = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](source)}
        output = HERE / 'planes' / route['layer'] / route['action'] / Path(path).name
        items.append({**item, **IO['write'](output, data, check), 'frames': frames})
        sources.append({**item, 'sourcePackageEntry': entry, 'sourceCompressedSha256': packed, 'metadata': geometry})
        traces.append({**route, 'mirrorFramePairs': mirrors})
        masks[route['action'], route['layer']] = samples
    if (len(items), sum(len(row['frames']) for row in items), len(absent)) != (4, 56, 4):
        raise ValueError('Role22 fixed dye path census changed')
    folder = HERE / ('iron-fan-role22-dye-stock-v1' if base == SOURCE else 'iron-fan-role22-dye-snapshot-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])},
                'items': sources}
    routing = IO['json_write'](HERE / 'routing-evidence.json', {'schemaVersion': 1, 'role': role, 'roleHashes': registry,
                               'normalManifest': IO['record'](COLOR_MANIFEST), 'nativeRenderer': renderer,
                               'dyeMaterials': MATERIALS, 'routes': traces, 'absentDyePaths': absent}, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'route': routing,
                               'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                               'preview': contact(depth, donors, masks, check), 'nativeRuntimeVerified': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path, help='Check the candidate registry read-only')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print('Role22 locomotion dye: 4 fixed native material files and 56 validated frame positions.')


if __name__ == '__main__':
    main()
