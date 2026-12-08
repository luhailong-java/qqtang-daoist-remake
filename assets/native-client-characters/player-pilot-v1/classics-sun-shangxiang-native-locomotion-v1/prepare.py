"""Build original four-way Sun Shangxiang locomotion for the default native Role8."""

import argparse
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
WORK = runpy.run_path(str(PILOT / 'classics-zhuge-liang-native-locomotion-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, GUAN, FIXTURE, ENGINE = (
    WORK[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'GUAN', 'FIXTURE', 'ENGINE'))
ACTIONS = {'stand': 4, 'walk': 24}
DIRECTIONS = ('right', 'up', 'left', 'down')
PRIVATE = ('hair', 'face', 'cloth', 'leg', 'cap')
BACKING = {'face': 'head', 'cloth': 'body', 'leg': 'foot'}
AVAILABLE = {'head': ('face', 'hair', 'cap'), 'body': ('cloth',), 'foot': ('leg', 'cloth')}
LAYERS = dict.fromkeys(PRIVATE, '10801') | dict.fromkeys(BACKING.values(), '1')
ROLE = 'object/player/player8.ini'
ROLE_SHA = '9c79125acfddf4210dff669d8844917032aa2e1d74b04fcfbf1ca9831b91eefa'
ROLE_CFG = 'object/player/player8.cfg'
COMPILED_SHA = 'f27b83ff660678ac3a0d8acb8f564dd1b823fe0f51f0e2437ccc92e3a7e5db33'
COMPILED_LAYERS = {'cap': 0, 'head': 4, 'hair': 5, 'face': 6, 'body': 12, 'cloth': 13, 'leg': 17, 'foot': 18}
MASTER = ROOT / 'assets/characters/classics-masters-v1/sun-shangxiang'
POSES = PILOT / 'classics-sun-hu-native-wait-trigger-v1/sun-shangxiang'


def path_for(action, part):
    return f'object/{part}/{part}{LAYERS[part]}_{action}.img'


def compiled_binds(blob):
    if len(blob) != 19 * 7 * 4:
        raise ValueError('Unexpected length of compiled player profile')
    cells = struct.unpack('<133I', blob)
    return {action: {part: cells[row * 7 + column] for part, row in COMPILED_LAYERS.items()}
            for column, action in enumerate(ACTIONS)}


def capture(client):
    settings = WORK['COMMON']['cfg']
    definitions = IO['read'](PILOT / 'source-evidence.json')['players']
    role, = [row for row in definitions if row['roleId'] == 8]
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        members = {name.casefold() for name in archive.namelist()}
        registry = {name: archive.read(PREFIX + name) for name in
                    (ROLE, ROLE_CFG, 'object/player/player_z.ini', 'object/player/player_z.cfg', 'Client.exe')}
        parsed = settings(registry[ROLE])
        compiled = compiled_binds(registry[ROLE_CFG])
        if (role['sha256'] != ROLE_SHA or IO['digest'](registry[ROLE]) != ROLE_SHA
                or IO['digest'](registry[ROLE_CFG]) != COMPILED_SHA
                or any(dict(parsed[action]) != LAYERS or compiled[action] != {k: int(v) for k, v in LAYERS.items()}
                       for action in ACTIONS)):
            raise ValueError('The original Role8 descriptor or part IDs changed')
        for row in definitions:
            if row['roleId'] == 8:
                continue
            other = settings(archive.read(row['archiveMember']))
            if any(other.get(action, part, fallback='0') == '10801' for action in ACTIONS for part in PRIVATE):
                raise ValueError(f'Private art actually shared by Role {row["roleId"]}')
            name = row['archiveMember'].removesuffix('.ini') + '.cfg'
            existing = client / name.removeprefix(PREFIX) if client else None
            if existing and existing.is_file():
                cache = compiled_binds(existing.read_bytes())
            elif name.casefold() in members:
                cache = compiled_binds(archive.read(name))
            else:
                continue
            if any(cache[action][part] == 10801 for action in ACTIONS for part in PRIVATE):
                raise ValueError(f'Private art shared by compiled Role {row["roleId"]}')
    for name in (path_for(a, p) for a in ACTIONS for p in LAYERS):
        if (PREFIX + name).casefold() in members or (client and (client / name).is_file()):
            raise ValueError(f'Unexpected loose or compiled override at {name}')
    if client and any((client / name).read_bytes() != blob for name, blob in registry.items()):
        raise ValueError('Designated native layer resolver differs')
    package_depth = settings(registry['object/player/player_z.ini'])
    depths = {action: [sorted(LAYERS, key=lambda part: package_depth.getint(action, f'{part}_z_{direction}'))
                       for direction in DIRECTIONS] for action in ACTIONS}
    receipt = IO['read'](MASTER / 'master.json')
    drawing = receipt['packagedMaster']
    sample = IO['record'](MASTER / 'diagnostic-128.png')
    if (IO['record'](ROOT / drawing['file']) != drawing
            or not any(all(row[key] == value for key, value in sample.items()) for row in receipt['diagnostics'])):
        raise ValueError('The project-owned costume reference changed')
    proof = [drawing, sample, IO['record'](POSES / 'wait-native-contact.png'),
             IO['record'](PILOT / 'classics-sun-shangxiang-native-results-v1/preview.png'),
             IO['record'](HERE / 'paint.py')]
    return depths, {'roleId': 8, 'roleDescriptor': role, 'partIds': LAYERS, 'compiledBindings': compiled,
                    'drawingReferences': proof,
                    'registrySha256': {name: IO['digest'](blob) for name, blob in registry.items()}}


def outline_backing(reference, hidden, slot, backing_slot):
    offset = tuple(a - b for a, b in zip(backing_slot['frameOffset'], slot['frameOffset'], strict=True))
    alpha = Image.new('L', reference.size)
    alpha.paste(hidden.getchannel('A'), offset)
    return alpha


def finish_edges(art, part, reference, hidden, slot, backing_slot):
    if part not in BACKING:
        return art
    support = outline_backing(reference, hidden, slot, backing_slot)
    if part == 'face':
        support = ImageChops.lighter(support, reference.getchannel('A'))
    canvas = Image.new('RGBA', art.size)
    pixels = list(art.get_flattened_data())
    width = art.width
    painted = [i for i, value in enumerate(pixels) if value[3] >= 98]
    if not painted:
        raise ValueError(f'Painted {part} frame has no swatches at {slot["index"]}')
    colors = []
    for index, (pixel, opacity) in enumerate(zip(pixels, support.tobytes(), strict=True)):
        if opacity <= pixel[3]:
            colors.append(pixel)
            continue
        x, y = index % width, index // width
        nearest = min(painted, key=lambda i: (i % width - x) ** 2 + (i // width - y) ** 2)
        rgb = pixel[:3] if pixel[3] > 96 else pixels[nearest][:3]
        colors.append((*rgb, opacity))
    canvas.putdata(colors)
    return canvas


def boots(reference, hidden, slot, backing_slot, phase):
    support = outline_backing(reference, hidden, slot, backing_slot)
    groups = WORK['boot_groups'](support)
    if not groups:
        raise ValueError(f'No boot anchor at native position {slot["index"]}')
    max_y = max(max(y for _, y in group) for group in groups)
    extents = [(group, min(x for x, _ in group), max(x for x, _ in group),
                min(y for _, y in group), max(y for _, y in group)) for group in groups]
    art = Image.new('RGBA', reference.size)
    pixels = art.load()
    alpha = ImageChops.lighter(support, reference.getchannel('A'))
    palette = {name: ImageColor.getrgb(PAINT[name]) for name in
               ('BOOT', 'BOOT_SHADE', 'SOLE', 'GOLD', 'GOLD_DARK', 'SILK_DARK', 'SILK_LIGHT', 'RED_DARK')}
    for y in range(art.height):
        for x in range(art.width):
            opacity = alpha.getpixel((x, y))
            if not opacity:
                continue
            group, left, right, top, bottom = min(
                extents, key=lambda entry: min((gx - x) ** 2 + (gy - y) ** 2 for gx, gy in entry[0]))
            if y < top:
                material = 'SILK_DARK' if y < max_y - 2 else 'RED_DARK'
                if y == top - 1 and (x + phase) % 3 != 1:
                    material = 'GOLD_DARK'
            elif y >= bottom:
                material = 'SOLE'
            elif y == bottom - 1:
                material = 'GOLD_DARK' if x in (left, right) else 'GOLD'
            else:
                material = 'BOOT_SHADE' if x in (left, right) else 'BOOT'
                if y == top and (left < x < right):
                    material = 'SILK_LIGHT'
            pixels[x, y] = (*palette[material], opacity)
    return art


def bank(action, part, original, shared, stand, check):
    raw, _, metadata, frames = original
    original_slots = metadata['frames']
    aliases = GUAN['alias_groups'](original_slots)
    span = ACTIONS[action] // 4
    outputs, seen = {}, set()
    for first in sorted(set(aliases)):
        facing, phase = divmod(first, span)
        slot = original_slots[first]
        if part == 'leg':
            art = boots(frames[first], shared[3][first], slot, shared[2]['frames'][first], phase)
        else:
            art = PAINT['render'](part, DIRECTIONS[facing], phase, slot, stand[2]['frames'][facing])
            if shared:
                art = finish_edges(art, part, frames[first], shared[3][first], slot, shared[2]['frames'][first])
        if sum(art.getchannel('A').histogram()[48:]) < 8:
            raise ValueError(f'Painted layer is too small in {action}/{part}/{first}')
        outputs[first] = WORK['unique'](art, slot, seen, phase)
    encoded, _, rebuilt = NATIVE['replace_frames'](raw, {i: outputs[alias] for i, alias in enumerate(aliases)})
    current, _ = NATIVE['inspect_native'](encoded, metadata_only=True)
    if (IO['framing'](encoded, current['frames']) != IO['framing'](raw, original_slots)
            or GUAN['alias_groups'](current['frames']) != aliases
            or any(a['encodedPixelSha256'] == b['encodedPixelSha256']
                   for a, b in zip(original_slots, current['frames'], strict=True))):
        raise ValueError(f'Unexpected framing, aliases or unchanged pixels in {action}/{part}')
    folder = HERE / 'frames' / action / part
    pngs = [{'index': slot['index'], **IO['png_write'](folder / f'{slot["index"]:02}.png', art, check)}
            for slot, art in rebuilt]
    return encoded, rebuilt, pngs, aliases


def contact(clips, depths, check, technical):
    poster = Image.new('RGBA', (7 * 118, 4 * 155), '#273d36')
    composed = poster.copy() if technical else None
    label = ImageDraw.Draw(poster)
    local = ImageDraw.Draw(composed) if composed else None
    result = {}
    for action, amount in ACTIONS.items():
        result[action] = []
        for index in range(amount):
            facing, phase = divmod(index, amount // 4)
            ordinary, together = Image.new('RGBA', (100, 100)), Image.new('RGBA', (100, 100))
            warnings = {}
            for part in reversed(depths[action][facing]):
                slot, art = clips[action, part][index]
                image = Image.new('RGBA', together.size)
                image.alpha_composite(art, tuple(slot['frameOffset']))
                if part in PRIVATE:
                    update = image.copy()
                    update.alpha_composite(ordinary)
                    ordinary = update
                else:
                    visible = ImageChops.multiply(image.getchannel('A'), ImageOps.invert(together.getchannel('A')))
                    coverage = Image.new('L', together.size)
                    windows = ImageDraw.Draw(coverage)
                    for owner in AVAILABLE[part]:
                        owner_slot, owner_ink = clips[action, owner][index]
                        left, top = owner_slot['frameOffset']
                        windows.rectangle((left, top, left + owner_ink.width - 1, top + owner_ink.height - 1), fill=255)
                    inside = ImageChops.multiply(visible, coverage)
                    outside = ImageChops.multiply(visible, ImageOps.invert(coverage))
                    warnings[part] = {'insideOwnWindows': sum(inside.histogram()[48:]),
                                      'outsideOwnWindows': sum(outside.histogram()[48:])}
                image.alpha_composite(together)
                together = image
            result[action].append(warnings)
            x, y = (phase + int(action == 'walk')) * 118, facing * 155
            name = f'{DIRECTIONS[facing]} {action} {phase + 1}'
            for board, captions, art in ((poster, label, ordinary), (composed, local, together)):
                if board is None:
                    continue
                ink = art.crop((21, 22, 80, 84)).resize((112, 118), Image.Resampling.NEAREST)
                board.alpha_composite(ink, (x + 1, y + 7))
                captions.text((x + 5, y + 132), name, fill='#efdec2')
    if technical:
        technical.parent.mkdir(parents=True, exist_ok=True)
        composed.save(technical)
    return IO['png_write'](HERE / 'native-contact.png', poster, check), result


def build(base, client, check, technical):
    depth, evidence = capture(client)
    stock, _, fixed = ENGINE['indexed'](SOURCE)
    package, index, entries = ENGINE['indexed'](base)
    records, clips, aliases, items, sources = {}, {}, {}, [], []
    for action, count in ACTIONS.items():
        for part in LAYERS:
            path = path_for(action, part)
            raw, stream = READER.unpack_resource(stock, fixed[path])
            if READER.unpack_resource(package, entries[path]) != (raw, stream) or entries[path] != fixed[path]:
                raise ValueError(f'A prior asset already overrides {path}')
            meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
            if (meta['frameCount'], meta['directions'], meta['declaredCanvas']) != (count, 4, [100, 100]):
                raise ValueError(f'Unexpected count or native frame window at {path}')
            original = [NATIVE['decode_native_frame'](raw, slot) for slot in meta['frames']]
            records[action, part] = (raw, stream, meta, original)
            if part not in PRIVATE:
                clips[action, part] = list(zip(meta['frames'], original, strict=True))
        for part in PRIVATE:
            path = path_for(action, part)
            raw, stream, meta, _ = records[action, part]
            data, clips[action, part], frames, aliases[path] = bank(
                action, part, records[action, part], records.get((action, BACKING.get(part))),
                records['stand', part], check)
            common = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](raw)}
            items.append({**common, **IO['write'](HERE / 'native' / Path(path).name, data, check), 'frames': frames})
            sources.append({**common, 'metadata': meta, 'sourcePackageEntry': entries[path], 'sourceCompressedSha256': stream})
    preview, leaks = contact(clips, depth, check, technical)
    routing = IO['json_write'](HERE / 'routing-evidence.json', {
        **evidence, 'depthOrder': depth, 'sourceAliasGroups': aliases, 'preview': preview,
        'sharedUnderlayVisiblePixelCounts': leaks, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    directory = HERE / ('sun-shangxiang-locomotion-stock-v1' if base == SOURCE else 'sun-shangxiang-locomotion-live-v1')
    source = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
              'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    contract = IO['json_write'](directory / 'source-contract.json', source, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'sourceContract': contract,
                               'routing': routing, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--technical-preview', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, source = build(base, args.client_root, args.check, args.technical_preview)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, source, args.check)
    print(f'{len(source["items"])} Role8 native DIMG paths, 140 occupied slots')


if __name__ == '__main__':
    main()
