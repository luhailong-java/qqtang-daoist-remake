
"""Bind the second forge wing effect to the project's original phoenix and flame art."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WING = runpy.run_path(str(HERE.parent / 'spring-native-forge-crane-wing-aura-v1/prepare.py'))
FORGE, SHARED, FIT, IO, CODEC, READER, STOCK = (
    WING[name] for name in ('FORGE', 'SHARED', 'FIT', 'IO', 'CODEC', 'READER', 'STOCK')
)
PROP = runpy.run_path(str(ROOT / 'assets/maps/spring-native-frequent-props-v1/prepare.py'))
CLOTH = ROOT / 'assets/native-client-world/ready-v1/manifest.json'
FLAMES = HERE.parent / 'flames-own-v1/manifest.json'
PHOENIX = 'object/fpack/fpack18_stand.img'
FLAME = 'object/flame/flame4_stand.img'
LAYERS = {
    160: ((104, 87), True, 'ember'),
    161: ((101, 85), True, 'light'),
    170: ((68, 86), False, 'ember'),
    171: ((66, 80), False, 'light'),
}
COLOR = {
    'ember': (('#4a1916', '#fff4c8', '#db581d'), (50, 28, 22)),
    'light': (('#444951', '#fff9e8', '#bab3a3'), (111, 108, 104)),
}
BEATS = (1.49, 1.86, 1.59, 1.15, .73, .29, .13, .37, .71, 1.27, 1.76, 1.91)
PREVIEW_POSITIONS = (0, 3, 6, 9, 11)


def normalized(path):
    return SHARED['normalize_path'](path)


def bindings(client):
    all_routes = WING['consumers'](client)
    active = all_routes['modes'][2]
    for path, replay in active.items():
        suffix, dye = replay['suffix'], replay['dye']
        warm = dye in ('red', 'green')
        expected = (170 if warm else 171) if suffix else (160 if warm else 161)
        if replay['nativeTrack'][0] != expected or [key[0] for key in replay['keys']] != [0, 1200]:
            raise ValueError('Wing 2 dye route or key time differed: ' + path)
    return {'registration': all_routes['registration'], 'selector': all_routes['selector'], 'form': 'wing2',
            'recipeCountChecked': sum(map(len, all_routes['modes'].values())), 'routes': active}


def read_own_manifest(path, native_path):
    item, = (row for row in IO['read'](path)['items'] if normalized(row['nativePath']) == native_path)
    if IO['record'](ROOT / item['file'])['sha256'] != item['sha256'] or item['sha256'] == item['sourceSha256']:
        raise ValueError('The proposed original effect donor did not match its art receipt: ' + native_path)
    return item


def crop_art(row, high_res=False):
    source = row['derivedFrom']['fullRegisteredOwnFrame'] if high_res else row
    f = ROOT / source['file']
    witness = IO['record'](f)
    if witness['sha256'] != source['sha256']:
        raise ValueError('Owned effect source frame has changed: ' + str(f))
    with Image.open(f) as image:
        if image.mode != 'RGBA':
            raise ValueError('Expected a transparent original effect: ' + str(f))
        region = image.getchannel('A').point(lambda a: 255 if a >= 32 else 0).getbbox()
        art = image.crop(region)
    return art, {'resourceFrame': row['index'], 'ownedArt': witness, 'cropLTRB': region}


def load_donors(base_data, client):
    phoenix = read_own_manifest(CLOTH, PHOENIX)
    flame = read_own_manifest(FLAMES, FLAME)
    if client and IO['digest']((client / PHOENIX).read_bytes()) != phoenix['sha256']:
        raise ValueError('The target client phoenix is not the project-owned artwork')
    if base_data.resolve() != STOCK.resolve():
        pkg, _, entries = FIT['package'](base_data)
        row, = (row for row in entries if normalized(row['path']) == FLAME)
        if IO['digest'](READER.unpack_resource(pkg, row)[0]) != flame['sha256']:
            raise ValueError('Proposed base does not contain the already installed original flame')
    feather_frames = {row['index']: row for row in phoenix['frames']}
    flames = {row['index']: row for row in flame['frames']}
    source = {'phoenixManifest': IO['record'](CLOTH), 'phoenixNativePath': PHOENIX,
              'phoenixInstalledSha256': phoenix['sha256'],
              'flameManifest': IO['record'](FLAMES), 'flameNativePath': FLAME,
              'flameInstalledSha256': flame['sha256']}
    return [crop_art(feather_frames[i], high_res=True) for i in (8, 9, 10)], [crop_art(flames[i]) for i in (4, 5, 6)], source


def palette(art, style):
    ends, _ = COLOR[style]
    result = ImageOps.colorize(art.convert('L'), ends[0], ends[1], mid=ends[2],
                               blackpoint=14, whitepoint=234, midpoint=122).convert('RGBA')
    result.putalpha(art.getchannel('A'))
    return result.convert('RGBa')


def wing_lobe(size, phase, fire, style, feathers, flames, mirror):
    width, height = size
    low = int(phase)
    high = min(2, low + 1)
    w, h = max(1, round(width * .9)), max(1, round(height * .88))
    motions = [palette(feathers[i][0], style).resize((w, h), Image.Resampling.LANCZOS) for i in (low, high)]
    core = Image.blend(*motions, phase - low).convert('RGBA')
    plume_width, plume_height = max(1, round(width * .73)), max(1, round(height * .83))
    plume = palette(flames[fire][0], style).resize((plume_width, plume_height), Image.Resampling.LANCZOS).convert('RGBA')
    plume.putalpha(plume.getchannel('A').point(lambda a: round(a * .68)))
    wing = Image.new('RGBA', size)
    wing.alpha_composite(plume, (width - plume_width, max(0, 2 - fire)))
    wing.alpha_composite(core, (0, height - h))
    if mirror:
        wing = ImageOps.mirror(wing)
    return wing, {'phase': phase, 'phoenixPoses': [feathers[i][1] for i in (low, high)],
                  'flamePose': flames[fire][1], 'mirroredInPaint': mirror}


def render(ident, index, original, feathers, flames):
    _, paired, style = LAYERS[ident]
    aperture = IO['measure'](original)['32']['bounds']
    x, y, right, bottom = aperture
    width, height = right - x, bottom - y
    phase = BEATS[index]
    canvas = Image.new('RGBA', original.size)
    action = (index // 2) % 3
    if paired:
        lobe_width = round(width * .46)
        left, info_left = wing_lobe((lobe_width, height - 2), BEATS[(index - 1) % 12], action,
                                    style, feathers, flames, True)
        wing, info_right = wing_lobe((lobe_width, height), phase, (action + 1) % 3,
                                     style, feathers, flames, False)
        canvas.alpha_composite(left, (x, y + 2))
        canvas.alpha_composite(wing, (right - lobe_width, y))
        evidence = [info_left, info_right]
    else:
        wing, info = wing_lobe((width, height), phase, action, style, feathers, flames, False)
        canvas.alpha_composite(wing, (x, y))
        evidence = [info]
    fitted = SHARED['fit_opacity'](canvas, original.getchannel('A'), COLOR[style][1], qi_hand=True)
    return fitted, {'authoredLobes': evidence, 'drawWindowLTRB': aperture, 'tone': style}


def multiplied(image, frame, params):
    shift, scale, _, rgb, opacity = params
    r, g, b, a = image.split()
    tinted = [channel.point(lambda value, multiplier=multiplier: round(value * multiplier / 255))
              for channel, multiplier in zip((r, g, b), rgb, strict=True)]
    layer = Image.merge('RGBA', (*tinted, a.point(lambda alpha: round(alpha * opacity))))
    x, y = frame['frameOffset']
    if scale[0] < 0:
        layer = ImageOps.mirror(layer)
        x = -x - layer.width
    return layer, (round(x + shift[0]), round(y + shift[1]))


def dye_preview(rendered, routes, check):
    contact = Image.new('RGB', (888, 618), '#2b493c')
    pen = ImageDraw.Draw(contact)
    for column, dye in enumerate(FORGE['COLORS']):
        pen.text((column * 148 + 9, 6), dye, fill='#f1e2bf')
    for row, (suffix, label) in enumerate((('', 'paired'), ('_left', 'left'), ('_right', 'right'))):
        for column, dye in enumerate(FORGE['COLORS']):
            origin_x, origin_y = column * 148, 22 + row * 198
            path = WING['EFFECTS'] + f'wing2_{dye}{suffix}.eff'
            route = routes[path]
            frm, picture = rendered[route['nativeTrack'][0]][3]
            layer, (x, y) = multiplied(picture, frm, route['keys'][0][1])
            for i, (bg, fg) in enumerate((('#284338', '#f1e4c7'), ('#c9b68e', '#334439'))):
                start = origin_y + i * 98
                pen.rectangle((origin_x, start, origin_x + 147, start + 97), fill=bg)
                contact.paste(layer, (origin_x + 74 + x, start + 95 + y), layer)
                pen.text((origin_x + 7, start + 4), label, fill=fg)
    return IO['png_write'](HERE / 'native-review.png', contact, check)


def timeline_preview(rendered, check):
    board = Image.new('RGB', (600, 444), '#263e34')
    pen = ImageDraw.Draw(board)
    for row, (ident, poses) in enumerate(rendered.items()):
        top = row * 111
        pen.text((4, top + 2), f'magic{ident:04d}', fill='#f1dfb6')
        for column, i in enumerate(PREVIEW_POSITIONS):
            frame, art = poses[i]
            x, y = frame['frameOffset']
            board.paste(art, (column * 120 + 60 + x, top + 103 + y), art)
            pen.text((column * 120 + 8, top + 100), f'{i * 100} ms', fill='#e5d3b3')
    return IO['png_write'](HERE / 'timeline-preview.png', board, check)


def build(base_data, client, check):
    registration = bindings(client)
    feathers, flames, source = load_donors(base_data, client)
    pkg, _, rows = FIT['package'](STOCK)
    indexes = {normalized(row['path']): row for row in rows}
    output, contracts, tracks, rendered = [], [], [], {}
    for ident, (size, paired, style) in LAYERS.items():
        native = f'object/magic/magic{ident:04d}.img'
        if client and (client / native).exists():
            raise ValueError('A loose resource would mask the expected native wing slot: ' + native)
        entry = indexes[native]
        raw, comp = READER.unpack_resource(pkg, entry)
        md, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (md['frameCount'], tuple(md['declaredCanvas']), md['directions']) != (12, size, 1):
            raise ValueError('Unexpected veil frame envelope: ' + native)
        pictures, before, evidence = {}, {}, {}
        for frame in md['frames']:
            if frame['empty'] or frame['pixelMode'] != 3:
                raise ValueError('Expected a visible packed A5 wing frame: ' + native)
            i = frame['index']
            before[i] = CODEC['decode_native_frame'](raw, frame)
            pictures[i], evidence[i] = render(ident, i, before[i], feathers, flames)
        result, _, readback = CODEC['replace_frames'](raw, pictures)
        if IO['framing'](raw, md['frames']) != IO['framing'](result, md['frames']):
            raise ValueError('Native frame registration changed: ' + native)
        exports, poses = [], {}
        for frame, picture in readback:
            i = frame['index']
            original = before[i]
            view = IO['measure'](picture)
            if (picture.getchannel('A').histogram() != original.getchannel('A').histogram()
                    or view != IO['measure'](original) or original.tobytes() == picture.tobytes()):
                raise ValueError(f'Unexpected readback alpha or paint identity for {native}/{i}')
            path = HERE / 'frames' / str(ident) / f'{i:02d}.png'
            exports.append({'index': i, **IO['png_write'](path, picture, check)})
            evidence[i].update(index=i, signedFrameOffset=frame['frameOffset'], opacityApertures=view)
            poses[i] = (frame, picture)
        if len({f['sha256'] for f in exports}) != 12:
            raise ValueError('Distinct native wing frame collapsed: ' + native)
        item = {'nativePath': native, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
        output.append({**item, **IO['write'](HERE / Path(native).name, result, check), 'frames': exports})
        contracts.append({**item, 'sourcePackageEntry': entry, 'sourceCompressedSha256': comp, 'metadata': md})
        rendered[ident] = poses
        tracks.append({'nativePath': native, 'paired': paired, 'tone': style, 'frames': list(evidence.values())})
    dye = dye_preview(rendered, registration['routes'], check)
    timeline = timeline_preview(rendered, check)
    witness = IO['json_write'](HERE / 'art-evidence.json', {'schemaVersion': 1, 'registration': registration,
                'sourceArt': source, 'tracks': tracks, 'dyePreview': dye, 'timeline': timeline}, check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'evidence': witness, 'items': output}, check)
    return output, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--overlay', choices=('forge-wing2-fixture-v1', 'forge-wing2-live-v1'),
                        default='forge-wing2-fixture-v1')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    items, contracts = build(args.base_data, args.verify_client, args.check)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified 18 wing-two routes and {sum(len(row['frames']) for row in items)} native frames.")


if __name__ == '__main__':
    main()
