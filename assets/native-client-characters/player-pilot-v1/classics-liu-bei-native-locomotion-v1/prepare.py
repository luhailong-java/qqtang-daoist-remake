"""Build the project-owned Liu Bei stand and walk paintings for native Role13."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
SUN = runpy.run_path(str(PILOT / 'classics-sun-shangxiang-native-locomotion-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, GUAN, FIXTURE, ENGINE, ACTIONS, DIRECTIONS, BACKING = (
    SUN[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'GUAN', 'FIXTURE',
                         'ENGINE', 'ACTIONS', 'DIRECTIONS', 'BACKING'))
PRIVATE = ('hair', 'face', 'cloth', 'leg')
LAYERS = dict.fromkeys(PRIVATE, '11301') | dict.fromkeys(BACKING.values(), '1')
ROLE = 'object/player/player13.ini'
ROLE_SHA = 'bd4d941ba3657928f518cdd9170a0c607dddea6478723754e9cce57a29237764'
MASTER = ROOT / 'assets/characters/classics-masters-v1/liu-bei'
WAIT = PILOT / 'classics-liu-bei-sun-erniang-native-wait-trigger-v1/liu-bei/wait/contact.png'
RESULT = PILOT / 'classics-liu-bei-native-results-v1/win/preview.png'
PRIVATE_WINDOWS = {'head': ('hair', 'face'), 'body': ('cloth',), 'foot': ('leg', 'cloth')}
BOOT_COLORS = {ImageColor.getrgb(SUN['PAINT'][name]): ImageColor.getrgb(value)
               for name, value in PAINT['BOOT_PEAKS'].items()}


def resource(action, part):
    return f'object/{part}/{part}{LAYERS[part]}_{action}.img'


def capture(client):
    decode = SUN['WORK']['COMMON']['cfg']
    players = IO['read'](PILOT / 'source-evidence.json')['players']
    role, = [record for record in players if record['roleId'] == 13]
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        valid = {name.casefold(): name for name in archive.namelist()}
        config = {name: archive.read(PREFIX + name) for name in
                  (ROLE, 'object/player/player_z.ini', 'object/player/player_z.cfg', 'Client.exe')}
        profile = decode(config[ROLE])
        if (role['archiveMember'] != PREFIX + ROLE or IO['digest'](config[ROLE]) != ROLE_SHA
                or any(dict(profile[action]) != LAYERS for action in ACTIONS)):
            raise ValueError('Unexpected fixed Role13 registration')
        paths = (ROLE.removesuffix('.ini') + '.cfg', *(resource(a, p) for a in ACTIONS for p in LAYERS))
        if any((PREFIX + path).casefold() in valid or (client and (client / path).is_file()) for path in paths):
            raise ValueError('A compiled or loose file shadows the verified Role13 routing')
        for other in players:
            if other['roleId'] == 13:
                continue
            ini_path = other['archiveMember']
            ini = decode(archive.read(ini_path))
            if any(ini.get(action, part, fallback='0') == '11301' for action in ACTIONS for part in PRIVATE):
                raise ValueError(f'Role13 art shared by profile {other["roleId"]}')
            name = ini_path.removesuffix('.ini') + '.cfg'
            active_cfg = client / name.removeprefix(PREFIX) if client else None
            if active_cfg and active_cfg.is_file():
                table = SUN['compiled_binds'](active_cfg.read_bytes())
            elif name.casefold() in valid:
                table = SUN['compiled_binds'](archive.read(valid[name.casefold()]))
            else:
                continue
            if any(table[action][part] == 11301 for action in ACTIONS for part in PRIVATE):
                raise ValueError(f'Role13 art shared by compiled profile {other["roleId"]}')
    if client and any((client / name).read_bytes() != bits for name, bits in config.items()):
        raise ValueError('The active Liu Bei resolver or drawing order differs')
    depth = decode(config['object/player/player_z.ini'])
    order = {action: [sorted(LAYERS, key=lambda part: depth.getint(action, f'{part}_z_{direction}'))
                     for direction in DIRECTIONS] for action in ACTIONS}
    master = IO['read'](MASTER / 'master.json')
    drawing = master['packagedMaster']
    sample = IO['record'](MASTER / 'diagnostic-128.png')
    if (drawing != IO['record'](ROOT / drawing['file'])
            or not any(all(row[k] == v for k, v in sample.items()) for row in master['diagnostics'])):
        raise ValueError('Project original master or scale proof changed')
    evidence = {'roleId': 13, 'profile': role, 'partIds': LAYERS, 'effectiveDescriptor': ROLE,
                'compiledRoleOverridePresent': False, 'layerOrder': order,
                'registrySha256': {name: IO['digest'](bits) for name, bits in config.items()},
                'artReferences': [drawing, sample, IO['record'](WAIT), IO['record'](RESULT), IO['record'](HERE / 'paint.py')]}
    return order, evidence


def boot_frame(reference, shared, slot, backing_slot, phase):
    base = SUN['boots'](reference, shared, slot, backing_slot, phase)
    art = Image.new('RGBA', base.size)
    art.putdata([(*BOOT_COLORS[pixel[:3]], pixel[3]) if pixel[3] else pixel for pixel in base.get_flattened_data()])
    return art


def bank(action, part, original, shared, stand):
    raw, _, metadata, decoded = original
    slots = metadata['frames']
    aliases = GUAN['alias_groups'](slots)
    span = len(slots) // 4
    authored, seen = {}, set()
    for first in sorted(set(aliases)):
        slot = slots[first]
        facing, phase = divmod(first, span)
        if part == 'leg':
            art = boot_frame(decoded[first], shared[3][first], slot, shared[2]['frames'][first], phase)
        else:
            art = PAINT['render'](part, DIRECTIONS[facing], phase, slot, stand[2]['frames'][facing])
            if shared:
                art = SUN['finish_edges'](art, part, decoded[first], shared[3][first],
                                          slot, shared[2]['frames'][first])
        if sum(art.getchannel('A').histogram()[48:]) < 8:
            raise ValueError(f'Original drawing falls outside the native window for {action}/{part}/{first}')
        authored[first] = SUN['WORK']['unique'](art, slot, seen, phase)
    encoded, _, changes = NATIVE['replace_frames'](raw, {i: authored[key] for i, key in enumerate(aliases)})
    final, _ = NATIVE['inspect_native'](encoded, metadata_only=True)
    if (IO['framing'](encoded, final['frames']) != IO['framing'](raw, slots)
            or GUAN['alias_groups'](final['frames']) != aliases
            or any(a['encodedPixelSha256'] == b['encodedPixelSha256'] for a, b in zip(slots, final['frames'], strict=True))):
        raise ValueError(f'Framing, aliases or stock pixels differ unexpectedly in {action}/{part}')
    return encoded, changes, aliases


def coverage(part, exposed, clips, action, index):
    field = Image.new('L', exposed.size)
    outline = ImageDraw.Draw(field)
    for owner in PRIVATE_WINDOWS[part]:
        slot, ink = clips[action, owner][index]
        x, y = slot['frameOffset']
        outline.rectangle((x, y, x + ink.width - 1, y + ink.height - 1), fill=255)
    inside = sum(ImageChops.multiply(exposed, field).histogram()[48:])
    outside = sum(ImageChops.multiply(exposed, ImageOps.invert(field)).histogram()[48:])
    return {'insideOwnWindows': inside, 'outsideOwnWindows': outside}


def review(clips, order, technical, check):
    original = Image.new('RGBA', (826, 600), '#263b33')
    complete = original.copy() if technical else None
    label = ImageDraw.Draw(original)
    local = ImageDraw.Draw(complete) if complete else None
    proof = {}
    for action, count in ACTIONS.items():
        span = count // 4
        proof[action] = []
        for i in range(count):
            direction, phase = divmod(i, span)
            pure = Image.new('RGBA', (100, 100))
            rendered = Image.new('RGBA', (100, 100))
            residual = {}
            for part in reversed(order[action][direction]):
                slot, art = clips[action, part][i]
                layer = Image.new('RGBA', (100, 100))
                layer.alpha_composite(art, tuple(slot['frameOffset']))
                if part in PRIVATE:
                    new = layer.copy()
                    new.alpha_composite(pure)
                    pure = new
                else:
                    exposed = ImageChops.multiply(layer.getchannel('A'), ImageOps.invert(rendered.getchannel('A')))
                    residual[part] = coverage(part, exposed, clips, action, i)
                layer.alpha_composite(rendered)
                rendered = layer
            proof[action].append(residual)
            x, y = (phase + int(action == 'walk')) * 118, direction * 150
            for panel, text, scene in ((original, label, pure), (complete, local, rendered)):
                if panel:
                    crop = scene.crop((22, 19, 79, 85)).resize((106, 123), Image.Resampling.NEAREST)
                    panel.alpha_composite(crop, (x + 4, y + 3))
                    text.text((x + 6, y + 131), f'{DIRECTIONS[direction]} {action} {phase + 1}', fill='#f4e2c4')
    if technical:
        technical.parent.mkdir(parents=True, exist_ok=True)
        complete.save(technical)
    return IO['png_write'](HERE / 'native-contact.png', original, check), proof


def build(base, client, check, technical):
    order, evidence = capture(client)
    stock, _, fixed = ENGINE['indexed'](SOURCE)
    package, index, entries = ENGINE['indexed'](base)
    records, clips, aliases, items, sources = {}, {}, {}, [], []
    underlays = {}
    for action, count in ACTIONS.items():
        for part in LAYERS:
            path = resource(action, part)
            raw, stream = READER.unpack_resource(stock, fixed[path])
            current, packed = READER.unpack_resource(package, entries[path])
            if part in PRIVATE and ((current, packed) != (raw, stream) or entries[path] != fixed[path]):
                raise ValueError(f'The selected private source differs at {path}')
            meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
            if ((meta['frameCount'], meta['declaredCanvas'], meta['directions']) != (count, [100, 100], 4)
                    or any(slot['empty'] or slot['pixelMode'] != 3 for slot in meta['frames'])):
                raise ValueError(f'Unexpected native frame formats at {path}')
            original = [NATIVE['decode_native_frame'](raw, slot) for slot in meta['frames']]
            records[action, part] = raw, stream, meta, original
            if part not in PRIVATE:
                pixels = original
                if current != raw:
                    layer, _ = NATIVE['inspect_native'](current, metadata_only=True)
                    if IO['framing'](current, layer['frames']) != IO['framing'](raw, meta['frames']):
                        raise ValueError(f'The shared layer geometry differs at {path}')
                    pixels = [NATIVE['decode_native_frame'](current, slot) for slot in layer['frames']]
                    if any(a.getchannel('A').tobytes() != b.getchannel('A').tobytes()
                           for a, b in zip(original, pixels, strict=True)):
                        raise ValueError(f'The shared layer coverage differs at {path}')
                clips[action, part] = list(zip(meta['frames'], pixels, strict=True))
                underlays[path] = {'fixedSha256': IO['digest'](raw), 'activeSha256': IO['digest'](current),
                                   'exactFixedFramingAndAlpha': True}
        for part in PRIVATE:
            path = resource(action, part)
            raw, stream, meta, _ = records[action, part]
            result, decoded, aliases[path] = bank(action, part, records[action, part],
                                                   records.get((action, BACKING.get(part))), records['stand', part])
            clips[action, part] = decoded
            refs = [{'index': slot['index'], **IO['png_write'](HERE / 'frames' / action / part /
                                                              f'{slot["index"]:02}.png', art, check)}
                    for slot, art in decoded]
            common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
            items.append({**common, **IO['write'](HERE / 'native' / Path(path).name, result, check), 'frames': refs})
            sources.append({**common, 'sourcePackageEntry': entries[path], 'sourceCompressedSha256': stream, 'metadata': meta})
    contact, residual = review(clips, order, technical, check)
    routing = IO['json_write'](HERE / 'routing-evidence.json', {
        **evidence, 'nativeAliasGroups': aliases, 'originalArtContact': contact, 'sharedUnderlayVisiblePixelCounts': residual,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    directory = HERE / ('liu-bei-locomotion-stock-v1' if base == SOURCE else 'liu-bei-locomotion-live-v1')
    source = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
              'readOnlySharedUnderlays': underlays,
              'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'routing': routing,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', source, check),
                               'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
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
    print(f'{len(source["items"])} Liu Bei native layers, 112 occupied cels')


if __name__ == '__main__':
    main()
