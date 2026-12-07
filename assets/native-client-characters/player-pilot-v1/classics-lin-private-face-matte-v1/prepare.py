"""Verify Lin Chong's private standing face and former eyewear windows."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
NATIVE = IO['NATIVE']
SOURCE = ROOT / '.artifacts/reference-inputs'
COMPOSITE = HERE.parent / 'classics-lin-composite-v4/manifest.json'
GEOMETRY = HERE / 'source-geometry.json'
DIRECTIONS = ('right', 'back', 'left', 'front')
PRIVATE = ('face', 'cloth', 'hair', 'leg', 'mouth')
SHARED = ('head', 'body', 'foot')
MOUTH = 'object/mouth/mouth11501_stand.img'
FACE = 'object/face/face11501_stand.img'
PREFIX = 'QQTang-Local/runtime/client-patched/'


def sample(record):
    address = (ROOT / record['file']).resolve(strict=True)
    if not address.is_relative_to(ROOT) or IO['record'](address) != record:
        raise ValueError(f'Original or source registration differs: {record["file"]}')
    return address


def inputs():
    composite = IO['read'](COMPOSITE)
    registration = IO['read'](sample(composite['sourceRegistration']))
    refs = {part: row['frames'] for part, row in composite['ownedPrivateSources'].items()}
    refs.update({row['layer']: [{k: frame[k] for k in ('file', 'sha256')} for frame in row['frames']]
                 for row in composite['unboundResources']})
    owned = {part: [IO['load_image'](sample(ref)) for ref in records] for part, records in refs.items()}
    paths = {path.split('/')[1]: path for path in registration['standWindows']}
    windows = {layer: registration['standWindows'][path]['frames'] for layer, path in paths.items()}
    orders = [registration['archiveLayerIni']['stand'][direction] for direction in DIRECTIONS]
    return paths, windows, orders, refs, owned, registration


def exclusive_bindings(members):
    consumers = {name: [] for name in ('face', 'mouth')}
    count = 0
    for name, payload in members:
        match = re.fullmatch(r'player(\d+)\.ini', name, re.IGNORECASE)
        if not match:
            continue
        ini = ConfigParser(interpolation=None)
        ini.read_string(payload.decode('gb18030'))
        count += 1
        if ini.has_section('stand'):
            for key in consumers:
                if ini['stand'].get(key) == '11501':
                    consumers[key].append(int(match[1]))
    if count != 109 or consumers != {'face': [15], 'mouth': [15]}:
        raise ValueError('Exclusive Role15 default standing bindings differ')
    return {'playerIniCount': count, 'defaultStandConsumers': consumers}


def stock_art(directory, paths, registration):
    pack = (directory / 'object.pkg').read_bytes()
    index = (directory / 'object.idx').read_bytes()
    entries = {item['path'].replace('\\', '/').casefold(): item
               for item in NATIVE['reader'].parse_index(index, len(pack))['entries']}
    pictures = {}
    for part in (*SHARED, 'mouth', 'face'):
        path = paths[part]
        raw, _ = NATIVE['reader'].unpack_resource(pack, entries[path])
        if IO['digest'](raw) != registration['standWindows'][path]['sourceSha256']:
            raise ValueError(f'Unexpected shared or private stock resource at {path}')
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        pictures[part] = [NATIVE['decode_native_frame'](raw, frame) for frame in metadata['frames']]
    return pictures


def stack(frames, windows, orders, i):
    canvas = Image.new('RGBA', (100, 100))
    for part in sorted(frames, key=orders[i].__getitem__):
        canvas.alpha_composite(frames[part], tuple(windows[part][i]['offset']))
    return canvas


def frame_stack(owned, i):
    return {part: frames[i] for part, frames in owned.items()}


def forced_shared_exposure(source, windows, orders, i):
    z = orders[i]
    counts = {}
    occupied = set()
    for part in SHARED:
        original = source[part][i]
        x, y = windows[part][i]['offset']
        private_rectangles = []
        for name in PRIVATE:
            if z[name] <= z[part]:
                continue
            l, t = windows[name][i]['offset']
            w, h = windows[name][i]['size']
            private_rectangles.append((l, t, l+w, t+h))
        exposed = set()
        for p, opacity in enumerate(original.getchannel('A').get_flattened_data()):
            if opacity < 32:
                continue
            u, v = x + p % original.width, y + p // original.width
            if not any(l <= u < r and t <= v < b for l, t, r, b in private_rectangles):
                exposed.add((u, v))
        occupied.update(exposed)
        counts[part] = len(exposed)
    bounds = [min(x for x,y in occupied), min(y for x,y in occupied), max(x for x,y in occupied)+1,
              max(y for x,y in occupied)+1] if occupied else None
    return {'facing': DIRECTIONS[i], 'outsideHigherPrivateRectsA32': counts,
            'uniqueCoordinates': len(occupied), 'actorBoundsLTRB': bounds}


def capture():
    paths, windows, orders, refs, owned, registration = inputs()
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        bindings = exclusive_bindings((Path(name).name, archive.read(name)) for name in archive.namelist()
                                      if name.casefold().startswith((PREFIX + 'object/player/').casefold()))
        if any(PREFIX + path in archive.namelist() for path in (FACE, MOUTH)):
            raise ValueError('Expected exclusive packed assets without loose shadowing')
    source = stock_art(SOURCE, paths, registration)
    seen = {}
    aliases = [seen.setdefault((art.size, IO['digest'](art.tobytes())), i) for i, art in enumerate(source['mouth'])]
    if aliases != [0, 1, 2, 1]:
        raise ValueError('The back/front half of the native mouth alias contract changed')
    pure_parts = [frame_stack(owned, i) for i in range(4)]
    mixed_parts = [{part: source[part][i] if part in SHARED else art for part, art in parts.items()}
                   for i, parts in enumerate(pure_parts)]
    pure = [stack(parts, windows, orders, i) for i, parts in enumerate(pure_parts)]
    mixed = [stack(parts, windows, orders, i) for i, parts in enumerate(mixed_parts)]
    art, representatives = {}, {}
    for alias in sorted(set(aliases)):
        others = [i for i, value in enumerate(aliases) if value == alias]
        rep = next(i for i in others if DIRECTIONS[i] != 'back')
        representatives[alias] = rep
        offsets = windows['mouth'][rep]['offset']
        w, h = windows['mouth'][rep]['size']
        pose = Image.new('RGBA', (w, h))
        covered = {}
        for i in others:
            if i == rep:
                continue
            highest = []
            for parts in (pure_parts, mixed_parts):
                above = {part: img for part, img in parts[i].items() if orders[i][part] > orders[i]['mouth']}
                highest.append(stack(above, windows, orders, i).getchannel('A'))
            covered[i] = highest
        for y in range(h):
            for x in range(w):
                x0, y0 = offsets
                rgba = pure[rep].getpixel((x0+x, y0+y))
                if rgba[3] != 255 or mixed[rep].getpixel((x0+x, y0+y)) != rgba:
                    continue
                if any(any(alpha.getpixel((windows['mouth'][i]['offset'][0]+x, windows['mouth'][i]['offset'][1]+y)) != 255
                           for alpha in channels) for i, channels in covered.items()):
                    continue
                pose.putpixel((x, y), rgba)
        art[alias] = pose
    original = registration['standWindows'][MOUTH]
    _, encoded = IO['encode'](original, {i: art[group] for i, group in enumerate(aliases)})
    retained = []
    for alias, pose in art.items():
        image = encoded[representatives[alias]]
        coords = []
        for y in range(pose.height):
            for x in range(pose.width):
                if pose.getpixel((x,y))[3] == 255 and pose.getpixel((x,y)) == image.getpixel((x,y)):
                    coords.append([x,y])
        if not coords:
            raise ValueError('No opaque approved facial pixels survived native encoding')
        retained.append({'alias': alias, 'producerDirectionIndex': representatives[alias], 'ownedFaceSamplesXY': coords})
    evidence = {'schemaVersion': 1, 'roleId': 15, 'composite': IO['record'](COMPOSITE),
                'bindings': bindings, 'sourceMouthAliases': aliases, 'ownedFrames': refs, 'retained': retained,
                'sharedLayerForcedExposure': [forced_shared_exposure(source, windows, orders, i) for i in range(4)]}
    _, verified = build_mouth(evidence, windows, orders, owned, original)
    for i, patch in enumerate(verified):
        actual = stack({**mixed_parts[i], 'mouth': patch}, windows, orders, i)
        if actual.tobytes() != mixed[i].tobytes():
            raise ValueError(f'Original facial overlay leaks into live shared layers at {DIRECTIONS[i]}')
    evidence['mixedWithoutGlassesVsNewOverlayRGBAChangedPixels'] = [0] * 4
    return evidence


def build_mouth(proof, windows, orders, owned, contract):
    no_glasses = [stack(frame_stack(owned, i), windows, orders, i) for i in range(4)]
    art = {}
    for row in proof['retained']:
        alias = row['alias']
        rep = row['producerDirectionIndex']
        w, h = windows['mouth'][rep]['size']
        x0,y0 = windows['mouth'][rep]['offset']
        pose = Image.new('RGBA', (w,h))
        for x,y in row['ownedFaceSamplesXY']:
            color = no_glasses[rep].getpixel((x0+x,y0+y))
            if color[3] != 255:
                raise ValueError('Expected actual visible original facial detail')
            pose.putpixel((x,y), color)
        art[alias] = pose
    native, decoded = IO['encode'](contract, {i: art[group] for i,group in enumerate(proof['sourceMouthAliases'])})
    observed = {}
    for i, patch in enumerate(decoded):
        if not IO['alpha'](patch, 32)['visiblePixels']:
            raise ValueError('The encoded private facial overlay became empty')
        alias = observed.setdefault(IO['digest'](patch.tobytes()), i)
        if alias != proof['sourceMouthAliases'][i]:
            raise ValueError('Encoded private facial overlay no longer preserves original aliases')
        actual = stack({**frame_stack(owned, i), 'mouth': patch}, windows, orders, i)
        if actual.tobytes() != no_glasses[i].tobytes():
            raise ValueError('Layer order no longer preserves approved owned facial colors')
    return native, decoded


def export(proof, check):
    paths, windows, orders, refs, owned, registration = inputs()
    if proof['ownedFrames'] != refs or sample(proof['composite']) != COMPOSITE:
        raise ValueError('Original artist input registration differs')
    items = []
    native, decoded = build_mouth(proof, windows, orders, owned, registration['standWindows'][MOUTH])
    for layer, path, parts, data in (('mouth', MOUTH, decoded, native),
                                    ('face', FACE, owned['face'], sample(IO['read'](COMPOSITE)['ownedPrivateSources']['face']['native']).read_bytes())):
        folder = HERE / layer
        frames = [{'index': i, **IO['png_write'](folder / f'native-{i:02}.png', art, check)}
                  for i, art in enumerate(parts)]
        items.append({'nativePath': path, 'sourceSha256': registration['standWindows'][path]['sourceSha256'],
                      **IO['write'](folder / Path(path).name, data, check), 'frames': frames})
    board = Image.new('RGB', (660, 184), '#283b33')
    labels = ImageDraw.Draw(board)
    for i, patch in enumerate(decoded):
        avatar = stack({**frame_stack(owned, i), 'mouth': patch}, windows, orders, i)
        portrait = avatar.crop((25,22,75,65)).resize((150,129), Image.Resampling.NEAREST)
        board.paste(portrait, (i * 165 + 7, 34), portrait)
        labels.text((i * 165 + 10, 15), DIRECTIONS[i], fill='#fff0dd')
    review = IO['png_write'](HERE / 'owned-face-stack-review.png', board, check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'roleId': 15, 'sourceGeometry': IO['record'](GEOMETRY),
                     'scope': 'stand-only original private facial overlay fit on planned owned stack', 'items': items,
                     'originalPreview': review, 'heldForSharedBodyBinding': True,
                     'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    print('Verified two private stand resources and eight original frame positions. Shared body/foot routing still blocks full acceptance.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.capture:
        IO['json_write'](GEOMETRY, capture(), args.check)
    proof = IO['read'](GEOMETRY)
    if args.verify_source and capture() != proof:
        raise ValueError('Pinned shared/proprietary source geometry and registered outline changed')
    if args.verify_client:
        client = args.verify_client.resolve(strict=True)
        actual = exclusive_bindings((file.name,file.read_bytes()) for file in (client / 'object/player').glob('*.ini'))
        if actual != proof['bindings']:
            raise ValueError('Actual assigned private registered standing slots differ')
        paths, _, _, _, _, registration = inputs()
        if any((client / path).exists() for path in (FACE, MOUTH)):
            raise ValueError('A selected private packed path has a loose shadow')
        stock_art(client / 'data', paths, registration)
    export(proof, args.check)
