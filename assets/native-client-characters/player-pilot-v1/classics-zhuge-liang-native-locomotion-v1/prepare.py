"""Register Zhuge Liang's original directional drawings as native stand and walk layers."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
COMMON = runpy.run_path(str(PILOT / 'classics-wukong-native-locomotion-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, WALK, FIXTURE, ENGINE = (
    COMMON[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'WALK', 'FIXTURE', 'ENGINE')
)
GUAN = WALK['GUAN']
ACTIONS = {'stand': 4, 'walk': 24}
DIRECTIONS = ('right', 'up', 'left', 'down')
CAMERAS = ('e', 'n', 'w', 's')
PARTS = ('hair', 'face', 'cloth', 'leg')
BACKING = {'face': 'head', 'cloth': 'body', 'leg': 'foot'}
LAYERS = dict.fromkeys(PARTS, '12001') | dict.fromkeys(BACKING.values(), '1')
ROLE = 'object/player/player20.ini'
ROLE_SHA = 'b3e373e75528f4de4d31dd73d5160f80b69446b41053fe23b29f349a36d1f8a1'
ART = ROOT / 'assets/characters'
STAND = ART / 'classics-zhuge-liang-stand-directions-v1'
RUN = ART / 'classics-zhuge-liang-run-v1'
DRAWINGS = (0, 1, 1, 0, 2, 2)
FAN = {
    'e': ((153, 101, 187, 153), (153, 110, 187, 153), (156, 123, 187, 159)),
    'n': ((72, 100, 112, 148), (63, 99, 108, 148), (66, 99, 107, 149)),
    'w': ((70, 105, 108, 154), (58, 116, 101, 161), (56, 124, 98, 165)),
    's': ((150, 102, 188, 152), (148, 103, 188, 156), (149, 103, 185, 155)),
}
BOOTS = {
    'e': (((110, 194, 155, 225),), ((141, 201, 176, 225), (65, 171, 93, 198)),
          ((116, 202, 154, 225), (66, 159, 89, 186))),
    'n': (((99, 199, 125, 225), (129, 199, 156, 225)), ((120, 201, 150, 225), (99, 173, 125, 198)),
          ((96, 201, 128, 225), (125, 172, 153, 198))),
    'w': (((99, 194, 151, 225),), ((83, 201, 113, 225), (167, 174, 187, 201)),
          ((100, 201, 129, 225), (159, 164, 184, 190))),
    's': (((95, 201, 125, 225), (136, 201, 160, 225)), ((102, 200, 131, 225), (126, 177, 149, 201)),
          ((117, 200, 146, 225), (93, 168, 121, 195))),
}

# Source drawing windows in 256px art space in stand, leading step, and trailing step order.
# The white feather fan belongs to the tunic slot along with the hand holding it.
WINDOWS = {
    'e': (
        ((72, 48, 153, 144), (108, 77, 158, 127), (85, 102, 188, 205)),
        ((55, 54, 150, 142), (108, 83, 159, 133), (64, 109, 188, 203)),
        ((63, 59, 155, 143), (116, 87, 167, 134), (73, 121, 188, 209)),
    ),
    'n': (
        ((93, 48, 166, 151), (96, 85, 162, 126), (72, 100, 168, 207)),
        ((87, 52, 164, 154), (94, 88, 160, 125), (63, 96, 178, 202)),
        ((91, 52, 168, 154), (95, 88, 161, 124), (63, 98, 178, 202)),
    ),
    'w': (
        ((100, 49, 188, 141), (99, 80, 146, 130), (70, 102, 171, 207)),
        ((91, 54, 186, 141), (90, 83, 140, 132), (58, 115, 184, 202)),
        ((87, 58, 178, 141), (84, 87, 134, 134), (56, 121, 176, 204)),
    ),
    's': (
        ((87, 51, 173, 151), (94, 81, 158, 141), (87, 102, 188, 205)),
        ((75, 54, 163, 144), (94, 82, 157, 144), (74, 103, 188, 209)),
        ((69, 54, 164, 143), (96, 83, 156, 144), (72, 102, 185, 210)),
    ),
}


def resource(action, part):
    return f'object/{part}/{part}{LAYERS[part]}_{action}.img'


def capture(client):
    evidence = IO['read'](PILOT / 'source-evidence.json')
    role, = (record for record in evidence['players'] if record['roleId'] == 20)
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        members = {name.casefold() for name in archive.namelist()}
        registry = {path: archive.read(PREFIX + path) for path in (
            ROLE, 'object/player/player_z.ini', 'object/player/player_z.cfg', 'Client.exe')}
        profile = COMMON['cfg'](registry[ROLE])
        if (role['archiveMember'] != PREFIX + ROLE or role['sha256'] != ROLE_SHA
                or IO['digest'](registry[ROLE]) != ROLE_SHA
                or any(dict(profile[action]) != LAYERS for action in ACTIONS)):
            raise ValueError('Role20 native layer assignments changed')
        for row in evidence['players']:
            if row['roleId'] == 20:
                continue
            other = COMMON['cfg'](archive.read(row['archiveMember']))
            if any(other.get(action, part, fallback='0') == '12001' for action in ACTIONS for part in PARTS):
                raise ValueError(f'Role {row["roleId"]} shares a private Role20 layer')
    for path in (ROLE.removesuffix('.ini') + '.cfg', *(resource(a, p) for a in ACTIONS for p in LAYERS)):
        if (PREFIX + path).casefold() in members or (client and (client / path).is_file()):
            raise ValueError(f'Loose override shadows Role20 registration at {path}')
    if client and any((client / path).read_bytes() != data for path, data in registry.items()):
        raise ValueError('Live Role20 registration differs from the pinned native client')
    depth = COMMON['cfg'](registry['object/player/player_z.ini'])
    order = {action: [sorted(LAYERS, key=lambda part: depth.getint(action, f'{part}_z_{direction}'))
                     for direction in DIRECTIONS] for action in ACTIONS}
    return role, order, {path: IO['digest'](data) for path, data in registry.items()}


def drawings():
    receipts = {row['file']: row['sha256'] for folder in (STAND, RUN)
                for row in IO['read'](folder / 'manifest.json')['frames']}
    entries = {}
    for camera in CAMERAS:
        for pose in range(3):
            path = STAND / f'{camera}.png' if not pose else RUN / f'run-{camera}-{pose:02}.png'
            proof = IO['record'](path)
            picture = IO['load_image'](path)
            if (receipts.get(proof['file']) != proof['sha256'] or picture.size != (256, 256)
                    or picture.getchannel('A').getbbox() is None):
                raise ValueError(f'Unexpected directional drawing {path}')
            entries[camera, pose] = picture, proof
    return entries


def drawing_part(picture, camera, pose, part):
    hair, face, cloth = WINDOWS[camera][pose]
    box = WINDOWS[camera][pose][PARTS.index(part)]
    ink = picture.copy()
    mask = Image.new('L', ink.size)
    pen = ImageDraw.Draw(mask)
    pen.rectangle(box, fill=255)
    x0, y0, x1, y1 = face
    if part == 'hair':
        if camera == 'e':
            pen.polygon(((x0 + 16, y0), (x1, y0 - 4), (x1, y1 + 15), (x0 - 8, y1 + 15),
                         (x0 + 3, y1 - 10)), fill=0)
        elif camera == 'w':
            pen.polygon(((x0, y0 - 4), (x1 - 13, y0), (x1 - 4, y1 - 10), (x1 + 4, y1 + 16),
                         (x0, y1 + 16)), fill=0)
        elif camera == 's':
            pen.polygon(((x0 + 14, y0 + 7), (x1 - 12, y0 + 7), (x1, y0 + 22), (x1 - 1, y1 + 14),
                         (x0, y1 + 14), (x0, y0 + 23)), fill=0)
    if part == 'cloth':
        if camera == 'e':
            pen.polygon(((cloth[0], cloth[1]), (x1 - 6, cloth[1]), (x1 - 4, y1 - 2),
                         (x0 + 4, y1), (x0 - 5, y1 + 11), (cloth[0], y1 + 9)), fill=0)
        elif camera == 'n':
            pen.polygon(((hair[0] + 1, cloth[1]), (cloth[2], cloth[1]), (cloth[2], y1 + 8),
                         (x0 + 5, y1 + 6)), fill=0)
        elif camera == 'w':
            pen.polygon(((x0 + 1, cloth[1]), (cloth[2], cloth[1]), (cloth[2], y1 + 9),
                         (x1, y1 + 7), (x1 - 2, y1), (x0 + 4, y1 - 2)), fill=0)
        else:
            pen.polygon(((cloth[0], cloth[1]), (x1 - 3, cloth[1]), (x1 - 4, y1 - 9),
                         (x0 + 11, y1 - 4), (cloth[0], y1 - 8)), fill=0)
    if part == 'face' and camera == 'e':
        pen.rectangle((x1 - 2, y1 - 22, x1, y1), fill=0)
    ink.putalpha(ImageChops.multiply(ink.getchannel('A'), mask))
    return ink.crop(box)


def fit(ink, reference, backing, slot, backing_slot, part, fan, camera):
    left, top, right, bottom = IO['alpha'](reference, 8)['bounds']
    bounds = ink.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
    if bounds is None:
        raise ValueError('An authored layer has no visible pixels')
    core = ink.crop(bounds).convert('RGBa').resize((right - left, bottom - top), Image.Resampling.LANCZOS)
    art = Image.new('RGBA', reference.size)
    art.paste(core.convert('RGBA'), (left, top))
    if fan is not None:
        # Keep the pale fan legible at native scale, within the registered sleeve window.
        width = round((right - left) * (.32 if camera in ('e', 'w') else .24))
        tip = fan.convert('RGBa').resize((width, bottom - top - 4), Image.Resampling.LANCZOS).convert('RGBA')
        x = left if camera in ('n', 'w') else right - width
        art.alpha_composite(tip, (x, top))
    if backing is not None:
        # Use coverage from the shared geometry only. Pixel colors remain those in the painted layer.
        registered = Image.new('L', reference.size)
        offset = tuple(a - b for a, b in zip(backing_slot['frameOffset'], slot['frameOffset'], strict=True))
        registered.paste(backing.getchannel('A'), offset)
        own = art.getchannel('A').tobytes()
        colors = list(art.get_flattened_data())
        width = art.width
        painted = [index for index, color in enumerate(colors) if color[3] >= 48]
        for index, amount in enumerate(registered.tobytes()):
            if amount < 48 or own[index] >= 224:
                continue
            x, y = index % width, index // width
            if not (left <= x < right and top <= y < bottom):
                continue
            near = min(painted, key=lambda p: (p % width - x) ** 2 + (p // width - y) ** 2)
            rgb = colors[index][:3] if colors[index][3] >= 48 else colors[near][:3]
            colors[index] = (*rgb, max(colors[index][3], amount))
        art.putdata(colors)
    fitted = WALK['budget_alpha'](art, reference)
    if part == 'hair':
        # Trim weak coverage introduced at an empty corner by the opacity budget.
        capped = art.getchannel('A').point(lambda value: min(255, max(32, value * 3)))
        fitted.putalpha(ImageChops.darker(fitted.getchannel('A'), capped))
    if part == 'face':
        # The original support fits the same interchangeable head contour.
        # Carry through the drawn alpha where it is strong and prefer that support at its edges.
        colors = list(fitted.get_flattened_data())
        width = fitted.width
        inked = [index for index, color in enumerate(colors) if color[3] >= 48]
        for index, support in enumerate(reference.getchannel('A').tobytes()):
            if support <= colors[index][3]:
                continue
            nearest = min(inked, key=lambda p: (p % width - index % width) ** 2 + (p // width - index // width) ** 2)
            rgb = colors[index][:3] if colors[index][3] >= 8 else colors[nearest][:3]
            colors[index] = (*rgb, support)
        fitted.putdata(colors)
    return fitted


def boot_groups(alpha):
    width, height = alpha.size
    remaining = {(x, y) for y in range(height) for x in range(width) if alpha.getpixel((x, y)) >= 64}
    components = []
    while remaining:
        pixel = min(remaining)
        visited = [pixel]
        remaining.remove(pixel)
        for x, y in visited:
            for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if near in remaining:
                    remaining.remove(near)
                    visited.append(near)
        if len(visited) >= 3:
            components.append(visited)
    return sorted(components, key=lambda component: sum(x for x, _ in component) / len(component))


def boot_fit(drawing, camera, pose, reference, backing, slot, backing_slot):
    """Paint each boot on its own root, using only coverage and positions from the native skeleton."""
    offset = tuple(a - b for a, b in zip(backing_slot['frameOffset'], slot['frameOffset'], strict=True))
    support = Image.new('L', reference.size)
    support.paste(backing.getchannel('A'), offset)
    alpha = ImageChops.lighter(support, reference.getchannel('A'))
    groups = boot_groups(support)
    soles = BOOTS[camera][pose]
    if len(groups) == 1:
        paintings = (soles[0],)
    elif len(groups) == 2 and len(soles) == 2:
        paintings = sorted(soles)
    elif len(groups) == 2:
        paintings = (soles[0], soles[0])
    else:
        raise ValueError(f'Unexpected native boot grouping in frame {slot["index"]}: {len(groups)}')
    colors = []
    for group, box in zip(groups, paintings, strict=True):
        left, top = (min(point[axis] for point in group) for axis in (0, 1))
        right, bottom = (max(point[axis] for point in group) for axis in (0, 1))
        boot = drawing.crop(box)
        painted = boot.convert('RGBa').resize(
            ((right - left + 1) * 3, (bottom - top + 1) * 3), Image.Resampling.LANCZOS).convert('RGBA')
        samples = [(x, y, (red, green, blue))
                   for y in range(painted.height) for x in range(painted.width)
                   for red, green, blue, opacity in (painted.getpixel((x, y)),)
                   if opacity >= 96]
        if not samples:
            raise ValueError(f'Missing authored boot painting {camera}/{pose} {box}')
        colors.append((group, left, top, samples))
    output = Image.new('RGBA', reference.size)
    pixels = output.load()
    for y in range(output.height):
        for x in range(output.width):
            opacity = alpha.getpixel((x, y))
            if not opacity:
                continue
            _, left, top, samples = min(
                colors, key=lambda entry: min((a - x) ** 2 + (b - y) ** 2 for a, b in entry[0]))
            _, _, color = min(samples, key=lambda p: (p[0] - 3 * (x - left) - 1) ** 2
                                                   + (p[1] - 3 * (y - top) - 1) ** 2)
            pixels[x, y] = (*color, opacity)
    return output


def unique(art, frame, used, phase):
    for level in (1.0, 1.015, .985, 1.03, .97, 1.045, .955, 1.06, .94, 1.075, .925):
        art_variant = ImageEnhance.Brightness(art).enhance(level * (1 + (phase % 3 - 1) * .006))
        key = (art.size, IO['digest'](NATIVE['encode_pixels'](art_variant, frame['pixelMode'])))
        if key not in used:
            used.add(key)
            return art_variant
    raise ValueError(f'Cannot preserve distinct native cel {frame["index"]}')


def layers(base, check):
    stock, _, definitions = ENGINE['indexed'](SOURCE)
    package, index, active = ENGINE['indexed'](base)
    originals, sources, composed, items, poses = {}, [], {}, [], {}
    painted = drawings()
    for action, count in ACTIONS.items():
        for part in LAYERS:
            path = resource(action, part)
            raw, packed = READER.unpack_resource(stock, definitions[path])
            if READER.unpack_resource(package, active[path]) != (raw, packed):
                raise ValueError(f'The pinned original slot differs from active {path}')
            meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
            if (meta['frameCount'], meta['directions'], meta['declaredCanvas']) != (count, 4, [100, 100]):
                raise ValueError(f'Unexpected native layer geometry {path}')
            originals[action, part] = (raw, packed, meta,
                                        [NATIVE['decode_native_frame'](raw, slot) for slot in meta['frames']])
        for part in PARTS:
            path = resource(action, part)
            raw, stream, meta, source_frames = originals[action, part]
            span = count // 4
            aliases = GUAN['alias_groups'](meta['frames'])
            replacements, used = {}, set()
            for first in sorted(set(aliases)):
                direction, phase = divmod(first, span)
                camera = CAMERAS[direction]
                pose = 0 if action == 'stand' else DRAWINGS[phase]
                basis = originals.get((action, BACKING.get(part)))
                reference = meta['frames'][first]
                drawing = painted[camera, pose][0]
                if part == 'leg':
                    art = boot_fit(drawing, camera, pose, source_frames[first], basis[3][first],
                                   reference, basis[2]['frames'][first])
                else:
                    ink = drawing_part(drawing, camera, pose, part)
                    fan = drawing.crop(FAN[camera][pose]) if part == 'cloth' else None
                    art = fit(ink, source_frames[first], basis[3][first] if basis else None,
                              reference, basis[2]['frames'][first] if basis else None, part, fan, camera)
                replacements[first] = unique(art, reference, used, phase)
            binary, _, decoded = NATIVE['replace_frames'](raw, {
                i: replacements[alias] for i, alias in enumerate(aliases)})
            rebuilt, _ = NATIVE['inspect_native'](binary, metadata_only=True)
            if (GUAN['alias_groups'](rebuilt['frames']) != aliases
                    or IO['framing'](binary, rebuilt['frames']) != IO['framing'](raw, meta['frames'])):
                raise ValueError(f'Native framing or pose aliases changed at {path}')
            exported = []
            for (slot, picture), original in zip(decoded, meta['frames'], strict=True):
                i = slot['index']
                if rebuilt['frames'][i]['encodedPixelSha256'] == original['encodedPixelSha256']:
                    raise ValueError(f'Stock pixels remain at {path}[{i}]')
                composed[action, part, i] = picture
                exported.append({'index': i, **IO['png_write'](HERE / 'frames' / action / part / f'{i:02}.png',
                                                               picture, check)})
            common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True,
                      'sourceLoose': False}
            items.append({**common, **IO['write'](HERE / 'native' / Path(path).name, binary, check),
                          'frames': exported})
            sources.append({**common, 'sourcePackageEntry': active[path], 'sourceCompressedSha256': stream,
                            'metadata': meta})
            poses[path] = aliases
    return package, index, originals, composed, items, sources, poses, painted


def review(originals, composed, order, check, technical_path):
    panel = Image.new('RGBA', (7 * 116, 4 * 154), '#263b35')
    technical = panel.copy() if technical_path else None
    label = ImageDraw.Draw(panel)
    diagnostic_label = ImageDraw.Draw(technical) if technical else None
    uncovered = {}
    for action, count in ACTIONS.items():
        span = count // 4
        uncovered[action] = []
        for i in range(count):
            direction, phase = divmod(i, span)
            tile = Image.new('RGBA', (100, 100))
            original_only = Image.new('RGBA', tile.size)
            backing_pixels = {}
            for part in reversed(order[action][direction]):
                entry = originals[action, part]
                slot = entry[2]['frames'][i]
                art = composed.get((action, part, i), entry[3][i])
                layer = Image.new('RGBA', (100, 100))
                layer.alpha_composite(art, tuple(slot['frameOffset']))
                if part in BACKING.values():
                    diff = ImageChops.multiply(layer.getchannel('A'), ImageOps.invert(tile.getchannel('A')))
                    backing_pixels[part] = sum(diff.histogram()[48:])
                else:
                    private_layer = layer.copy()
                    private_layer.alpha_composite(original_only)
                    original_only = private_layer
                layer.alpha_composite(tile)
                tile = layer
            uncovered[action].append(backing_pixels)
            x, y = (phase + int(action == 'walk')) * 116, direction * 154
            panel.alpha_composite(original_only.crop((23, 18, 78, 83)).resize((110, 130), Image.Resampling.NEAREST),
                                  (x, y))
            name = f'{DIRECTIONS[direction]} {action} {phase + 1}'
            label.text((x + 3, y + 134), name, fill='#f1e0c7')
            if technical:
                technical.alpha_composite(tile.crop((23, 18, 78, 83)).resize(
                    (110, 130), Image.Resampling.NEAREST), (x, y))
                diagnostic_label.text((x + 3, y + 134), name, fill='#f1e0c7')
    if technical:
        technical_path.parent.mkdir(parents=True, exist_ok=True)
        technical.save(technical_path)
    return IO['png_write'](HERE / 'native-contact.png', panel, check), uncovered


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--technical-preview', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    role, order, registry = capture(args.client_root)
    package, index, originals, composed, items, sources, aliases, painted = layers(base, args.check)
    preview, underlay = review(originals, composed, order, args.check, args.technical_preview)
    routing = IO['json_write'](HERE / 'routing-evidence.json', {
        'roleId': 20, 'roleDescriptor': role, 'partIds': LAYERS, 'layerOrder': order, 'registrySha256': registry,
        'directionalPaintings': {camera: [painted[camera, pose][1] for pose in range(3)] for camera in CAMERAS},
        'walkDrawingPhases': DRAWINGS, 'sourceAliasGroups': aliases, 'preview': preview,
        'sharedUnderlayVisiblePixelCounts': underlay, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, args.check)
    name = 'zhuge-locomotion-stock-v1' if base == SOURCE else 'zhuge-locomotion-live-v1'
    folder = HERE / name
    proof = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
             'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    contract = IO['json_write'](folder / 'source-contract.json', proof, args.check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'routing': routing, 'sourceContract': contract,
                               'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': items}, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, proof, args.check)
    print(f'{len(items)} Role20 DIMG resources, {sum(len(item["frames"]) for item in items)} native cels')


if __name__ == '__main__':
    main()
