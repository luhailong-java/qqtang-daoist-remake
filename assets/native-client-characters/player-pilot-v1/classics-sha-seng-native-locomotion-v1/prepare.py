"""Build Sha Seng's original native four-way stand and walk color layers."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
PREVIOUS = runpy.run_path(str(PILOT / 'classics-liu-bei-native-locomotion-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
SUN, ROOT, SOURCE, PREFIX, IO, NATIVE, READER, GUAN, FIXTURE, ENGINE, ACTIONS, DIRECTIONS = (
    PREVIOUS[key] for key in ('SUN', 'ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'GUAN',
                              'FIXTURE', 'ENGINE', 'ACTIONS', 'DIRECTIONS'))
PRIVATE = ('hair', 'face', 'cloth')
SHARED = ('head', 'body', 'foot')
OWNERS = {'head': ('hair', 'face'), 'body': ('cloth',), 'foot': ('cloth',)}
LAYERS = dict.fromkeys(PRIVATE, '12101') | dict.fromkeys(SHARED, '1')
ROLE = 'object/player/player21.ini'
ROLE_SHA = '73dba92c18d4edfb401cda57d441e1d0cfd9212aac455f60fc9d1bb75a9a0d22'
MASTER = ROOT / 'assets/characters/classics-masters-v1/sha-seng'
ACTION_ART = PILOT / 'classics-sha-seng-native-actions-v1'
SHOE_COLORS = {ImageColor.getrgb(SUN['PAINT'][key]): ImageColor.getrgb(color)
               for key, color in PAINT['SHOE_COLORS'].items()}


def resource(action, part):
    return f'object/{part}/{part}{LAYERS[part]}_{action}.img'


def capture(client):
    cfg = SUN['WORK']['COMMON']['cfg']
    role_bank = IO['read'](PILOT / 'source-evidence.json')['players']
    record, = (row for row in role_bank if row['roleId'] == 21)
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        members = {name.casefold(): name for name in archive.namelist()}
        files = {path: archive.read(PREFIX + path) for path in
                 (ROLE, 'object/player/player_z.ini', 'object/player/player_z.cfg', 'Client.exe')}
        setup = cfg(files[ROLE])
        if (record['archiveMember'] != PREFIX + ROLE or IO['digest'](files[ROLE]) != ROLE_SHA
                or any(dict(setup[action]) != LAYERS for action in ACTIONS)):
            raise ValueError('Sha Seng native registrations changed')
        for path in (ROLE.removesuffix('.ini') + '.cfg', *(resource(a, p) for a in ACTIONS for p in LAYERS)):
            if (PREFIX + path).casefold() in members or (client and (client / path).exists()):
                raise ValueError(f'Unexpected compiled or loose override at {path}')
        for row in role_bank:
            if row['roleId'] == 21:
                continue
            path = row['archiveMember']
            ini = cfg(archive.read(path))
            if any(ini.get(action, part, fallback='0') == '12101' for action in ACTIONS for part in PRIVATE):
                raise ValueError(f'The private layer is shared by Role {row["roleId"]}')
            compiled = path.removesuffix('.ini') + '.cfg'
            active_cache = client / compiled.removeprefix(PREFIX) if client else None
            if active_cache and active_cache.is_file():
                fields = SUN['compiled_binds'](active_cache.read_bytes())
            elif compiled.casefold() in members:
                fields = SUN['compiled_binds'](archive.read(members[compiled.casefold()]))
            else:
                continue
            if any(fields[action][part] == 12101 for action in ACTIONS for part in PRIVATE):
                raise ValueError(f'The private layer is shared by compiled Role {row["roleId"]}')
    if client and any((client / path).read_bytes() != payload for path, payload in files.items()):
        raise ValueError('The designated client differs from the fixed native resolver')
    depth = cfg(files['object/player/player_z.ini'])
    order = {action: [sorted(LAYERS, key=lambda part: depth.getint(action, f'{part}_z_{direction}'))
                     for direction in DIRECTIONS] for action in ACTIONS}
    receipt = IO['read'](MASTER / 'master.json')
    original_art = receipt['packagedMaster']
    proof = IO['record'](MASTER / 'diagnostic-128.png')
    if (IO['record'](ROOT / original_art['file']) != original_art
            or not any(all(row[k] == v for k, v in proof.items()) for row in receipt['diagnostics'])):
        raise ValueError('The project-owned Sha Seng art reference changed')
    evidence = {'roleId': 21, 'roleDescriptor': record, 'effectiveDescriptor': ROLE, 'compiledRoleOverridePresent': False,
                'partIds': LAYERS, 'layerOrder': order, 'registrySha256': {path: IO['digest'](data) for path, data in files.items()},
                'artReferences': [original_art, proof, IO['record'](ACTION_ART / 'wait-preview.png'),
                                  IO['record'](ACTION_ART / 'win-preview.png'), IO['record'](HERE / 'paint.py')]}
    return order, evidence


def fill_coverage(ink, coverage):
    values = list(ink.get_flattened_data())
    valid = [i for i, pixel in enumerate(values) if pixel[3] >= 100]
    width = ink.width
    for i, alpha in enumerate(coverage.tobytes()):
        red, green, blue, current = values[i]
        if alpha <= current:
            continue
        if current < 92:
            nearest = min(valid, key=lambda j: (j % width - i % width) ** 2 + (j // width - i // width) ** 2)
            red, green, blue = values[nearest][:3]
        values[i] = red, green, blue, alpha
    ink.putdata(values)
    return ink


def boot_ink(slot, shared, shared_slot, phase):
    bare = Image.new('RGBA', (slot['width'], slot['height']))
    alpha = SUN['outline_backing'](bare, shared, slot, shared_slot)
    if alpha.getbbox() is None:
        return bare
    base = SUN['boots'](bare, shared, slot, shared_slot, phase)
    bare.putdata([(*SHOE_COLORS[pixel[:3]], pixel[3]) if pixel[3] else pixel for pixel in base.get_flattened_data()])
    return bare


def bank(action, part, banks):
    raw, _, metadata, baselines = banks[action, part]
    slots = metadata['frames']
    aliases = GUAN['alias_groups'](slots)
    pictures, seen = {}, set()
    owners = {'face': 'head', 'cloth': 'body'}
    span = len(slots) // 4
    for anchor in sorted(set(aliases)):
        slot = slots[anchor]
        direction, phase = divmod(anchor, span)
        facing = DIRECTIONS[direction]
        stand_slot = banks['stand', part][2]['frames'][direction]
        art = PAINT['render'](part, facing, phase, slot, stand_slot)
        neighbor = owners.get(part, 'head' if part == 'hair' and facing == 'up' else None)
        if neighbor:
            support = banks[action, neighbor]
            mask = SUN['outline_backing'](baselines[anchor], support[3][anchor], slot, support[2]['frames'][anchor])
            art = fill_coverage(art, mask)
        if part == 'cloth':
            foot = banks[action, 'foot']
            shoes = boot_ink(slot, foot[3][anchor], foot[2]['frames'][anchor], phase)
            shoes.alpha_composite(art)
            art = shoes
        if sum(art.getchannel('A').histogram()[48:]) < 8:
            raise ValueError(f'Drawing missed native window at {action}/{part}/{anchor}')
        pictures[anchor] = SUN['WORK']['unique'](art, slot, seen, phase)
    data, _, authored = NATIVE['replace_frames'](raw, {i: pictures[key] for i, key in enumerate(aliases)})
    produced, _ = NATIVE['inspect_native'](data, metadata_only=True)
    if (IO['framing'](raw, slots) != IO['framing'](data, produced['frames'])
            or GUAN['alias_groups'](produced['frames']) != aliases
            or any(a['encodedPixelSha256'] == b['encodedPixelSha256'] for a, b in zip(slots, produced['frames'], strict=True))):
        raise ValueError(f'Unexpected captured or unchanged frame at {action}/{part}')
    return data, authored, aliases


def render_review(clips, order, technical, check):
    sheet = Image.new('RGBA', (826, 604), '#263c34')
    shared = sheet.copy() if technical else None
    label = ImageDraw.Draw(sheet)
    local_label = ImageDraw.Draw(shared) if shared else None
    stats = {}
    for action, count in ACTIONS.items():
        span = count // 4
        stats[action] = []
        for i in range(count):
            face, phase = divmod(i, span)
            own = Image.new('RGBA', (100, 100))
            all_layers = Image.new('RGBA', own.size)
            leaks = {}
            for part in reversed(order[action][face]):
                slot, content = clips[action, part][i]
                tile = Image.new('RGBA', own.size)
                tile.alpha_composite(content, tuple(slot['frameOffset']))
                if part in PRIVATE:
                    merged = tile.copy()
                    merged.alpha_composite(own)
                    own = merged
                else:
                    visible = ImageChops.multiply(tile.getchannel('A'), ImageOps.invert(all_layers.getchannel('A')))
                    window = Image.new('L', own.size)
                    region = ImageDraw.Draw(window)
                    for layer in OWNERS[part]:
                        record, sprite = clips[action, layer][i]
                        x, y = record['frameOffset']
                        region.rectangle((x, y, x + sprite.width - 1, y + sprite.height - 1), fill=255)
                    leaks[part] = {'insideOwnWindows': sum(ImageChops.multiply(visible, window).histogram()[48:]),
                                   'outsideOwnWindows': sum(ImageChops.multiply(visible, ImageOps.invert(window)).histogram()[48:])}
                tile.alpha_composite(all_layers)
                all_layers = tile
            stats[action].append(leaks)
            x, y = (phase + int(action == 'walk')) * 118, face * 151
            for panel, caption, rendered in ((sheet, label, own), (shared, local_label, all_layers)):
                if panel:
                    picture = rendered.crop((23, 21, 77, 85)).resize((108, 128), Image.Resampling.NEAREST)
                    panel.alpha_composite(picture, (x + 4, y))
                    caption.text((x + 6, y + 132), f'{DIRECTIONS[face]} {action} {phase + 1}', fill='#f4e3c8')
    if technical:
        technical.parent.mkdir(parents=True, exist_ok=True)
        shared.save(technical)
    return IO['png_write'](HERE / 'native-contact.png', sheet, check), stats


def build(base, client, technical, check):
    order, evidence = capture(client)
    original, _, fixed = ENGINE['indexed'](SOURCE)
    package, index, entries = ENGINE['indexed'](base)
    banks, clips, reuse, items, sources = {}, {}, {}, [], []
    underlays = {}
    for action, count in ACTIONS.items():
        for part in LAYERS:
            path = resource(action, part)
            raw, stream = READER.unpack_resource(original, fixed[path])
            active, active_stream = READER.unpack_resource(package, entries[path])
            if part in PRIVATE and ((raw, stream) != (active, active_stream) or fixed[path] != entries[path]):
                raise ValueError(f'A different packed source is installed at {path}')
            meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
            if ((meta['frameCount'], meta['declaredCanvas'], meta['directions']) != (count, [100, 100], 4)
                    or any(slot['empty'] or slot['pixelMode'] != 3 for slot in meta['frames'])):
                raise ValueError(f'Native frame geometry or mode differs at {path}')
            stock = [NATIVE['decode_native_frame'](raw, slot) for slot in meta['frames']]
            banks[action, part] = raw, stream, meta, stock
            if part in SHARED:
                layers = stock
                if active != raw:
                    after, _ = NATIVE['inspect_native'](active, metadata_only=True)
                    if IO['framing'](active, after['frames']) != IO['framing'](raw, meta['frames']):
                        raise ValueError(f'Shared geometry differs at {path}')
                    layers = [NATIVE['decode_native_frame'](active, slot) for slot in after['frames']]
                    if any(a.getchannel('A').tobytes() != b.getchannel('A').tobytes()
                           for a, b in zip(stock, layers, strict=True)):
                        raise ValueError(f'Shared coverage differs at {path}')
                clips[action, part] = list(zip(meta['frames'], layers, strict=True))
                underlays[path] = {'fixedSha256': IO['digest'](raw), 'activeSha256': IO['digest'](active),
                                   'exactFixedFramingAndAlpha': True}
        for part in PRIVATE:
            path = resource(action, part)
            raw, stream, meta, _ = banks[action, part]
            result, frames, reuse[path] = bank(action, part, banks)
            clips[action, part] = frames
            folder = HERE / 'frames' / action / part
            exported = [{'index': slot['index'], **IO['png_write'](folder / f'{slot["index"]:02}.png', art, check)}
                        for slot, art in frames]
            common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
            items.append({**common, **IO['write'](HERE / 'native' / Path(path).name, result, check), 'frames': exported})
            sources.append({**common, 'sourcePackageEntry': entries[path], 'sourceCompressedSha256': stream, 'metadata': meta})
    contact, coverage = render_review(clips, order, technical, check)
    evidence = IO['json_write'](HERE / 'routing-evidence.json', {
        **evidence, 'originalFrameAliases': reuse, 'originalArtContact': contact, 'sharedUnderlayVisiblePixelCounts': coverage,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    directory = HERE / ('sha-seng-locomotion-stock-v1' if base == SOURCE else 'sha-seng-locomotion-live-v1')
    source = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
              'readOnlySharedUnderlays': underlays, 'sourcePackage': {'sha256': IO['digest'](package)},
              'sourceIndex': {'sha256': IO['digest'](index)}}
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'routing': evidence,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', source, check),
                               'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--technical-preview', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, source = build(base, args.client_root, args.technical_preview, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, source, args.check)
    print(f'{len(source["items"])} Sha Seng native layers, 84 occupied positions')


if __name__ == '__main__':
    main()
