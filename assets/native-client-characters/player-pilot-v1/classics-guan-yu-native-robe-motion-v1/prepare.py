"""Build the four exclusive Guan Yu standing and walking costume layers."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
HEAD_DIR = HERE.parent / 'classics-guan-yu-native-head-motion-v1'
HEAD = runpy.run_path(str(HEAD_DIR / 'prepare.py'))
IO, FIT, NATIVE, READER, ORIGINAL = (HEAD[key] for key in ('IO', 'FIT', 'NATIVE', 'READER', 'ORIGINAL'))
ACTIONS, DIRECTIONS = HEAD['ACTIONS'], HEAD['DIRECTIONS']
PATHS = [(action, part, f'object/{part}/{part}10101_{action}.img')
         for action in ACTIONS for part in ('cloth', 'leg')]
MASTER, CUFFS = (HERE / f'{stem}-master.png' for stem in ('robe-layers', 'stride-cuffs'))
PHASES = (0, -.26, -.45, 0, .23, .47)


def capture(client):
    stock, index, rows = FIT['package'](ORIGINAL)
    entries = HEAD['record_index'](rows)
    geo = IO['capture']([path for _, _, path in PATHS])
    consumers = {f'{action}.{part}': [] for action, part, _ in PATHS}
    role_path = 'object/player/player1.ini'
    z_path = 'object/player/player_z.ini'
    with ZipFile(HEAD['PRISTINE']) as archive:
        prefix = HEAD['PREFIX']
        if archive.read(prefix + 'data/object.idx') != index:
            raise ValueError('Fixed archive and package indices differ')
        for path, expected in ((role_path, HEAD['ROLE_SHA']), (z_path, HEAD['LAYER_SHA'])):
            source = archive.read(prefix + path)
            if IO['digest'](source) != expected or (client and (client / path).read_bytes() != source):
                raise ValueError(f'Unexpected default or layer configuration: {path}')
        names = {name.casefold() for name in archive.namelist()}
        player_files = [member for member in archive.namelist() if HEAD['INI_RE'].fullmatch(member)]
        for member in player_files:
            role = int(HEAD['INI_RE'].fullmatch(member)[1])
            defaults = HEAD['ini'](archive.read(member))
            for action, part, _ in PATHS:
                if defaults.has_section(action) and defaults[action].get(part) == '10101':
                    consumers[f'{action}.{part}'].append(role)
        layers = HEAD['ini'](archive.read(prefix + z_path))
    if len(player_files) != 109 or any(roles != [1] for roles in consumers.values()):
        raise ValueError('A costume resource does not have the expected exclusive consumer')

    stock_items = {}
    for action, _, path in PATHS:
        entry = entries[path]
        raw, compressed = READER.unpack_resource(stock, entry)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        if (metadata['version'], metadata['directions'], metadata['declaredCanvas'], metadata['frameCount'],
                metadata['trailingByteLength']) != (65536, 4, [100, 100], ACTIONS[action], 0):
            raise ValueError('Unexpected standing or walking geometry: ' + path)
        if (any(frame['empty'] or frame['pixelMode'] != 3 for frame in metadata['frames'])
                or (prefix + path).casefold() in names or (client and (client / path).exists())):
            raise ValueError('Unexpected native frame or loose shadow: ' + path)
        geo['resources'][path]['aliasGroups'] = HEAD['alias_groups'](metadata['frames'])
        stock_items[path] = (entry, raw, compressed, metadata)
    geo.update({'schemaVersion': 1, 'roleId': 1, 'assignment': IO['record'](HEAD['PLAN']),
                'exclusiveConsumerIni': {'member': prefix + role_path, 'sha256': HEAD['ROLE_SHA'],
                                         'inspectedPlayerFiles': len(player_files), 'byLayer': consumers},
                'layerOrder': {action: [{part: layers.getint(action, f'{part}_z_{direction}')
                                        for part in ('hair', 'face', 'cloth', 'leg')}
                                       for direction in DIRECTIONS] for action in ACTIONS}})
    return geo, stock_items


def reviewed_cell(picture, part, direction):
    if picture.size != (1261, 1247):
        raise ValueError('Reviewed wardrobe atlas bounds changed')
    x = (0, 311, 634, 909, 1261)
    row = (0, 370) if part == 'cloth' else (370, 610)
    return x[direction], row[0], x[direction + 1], row[1]


def split_cuffs(picture, threshold):
    mask = picture.getchannel('A').point(lambda opacity: 255 if opacity >= threshold else 0)
    bounds = mask.getbbox()
    if bounds is None:
        raise ValueError('The cuff cell has no visible pixels')
    left, _, right, _ = bounds
    middle = range(left + (right-left)//3, left + 2*(right-left)//3+1)
    columns = mask.getprojection()[0]
    divide = min(middle, key=lambda x: (columns[x], abs(left + right - 2*x)))
    if columns[divide]:
        raise ValueError('The two marked cuffs must have a transparent gap')
    one = mask.crop((0, 0, divide, picture.height)).getbbox()
    two = mask.crop((divide, 0, picture.width, picture.height)).getbbox()
    if one is None or two is None:
        raise ValueError('One of the two cuffs is missing')
    return one, (two[0] + divide, two[1], two[2] + divide, two[3])


def cropped_cuff(material, size, wanted):
    """Fit the artist's component with numeric opacity targets, without a stock alpha mask."""
    width, height = size
    art = material.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    def salience(point):
        x, y = point
        alpha = art.getpixel(point)[3]
        center = abs(x - (width - 1)/2) + abs(y - (height - 1)/2)
        return 2 * alpha - center
    locations = [(x, y) for y in range(height) for x in range(width)]
    # Retain the painted support on each side of the tiny native rectangle.
    edge_points = ([(x, 0) for x in range(width)], [(x, height-1) for x in range(width)],
                   [(0, y) for y in range(height)], [(width-1, y) for y in range(height)])
    anchors = list(dict.fromkeys(max(edge, key=salience) for edge in edge_points))
    ordered = anchors + sorted(set(locations) - set(anchors), key=lambda point: (-salience(point), point))
    solid = wanted['32']['visiblePixels']
    visible = wanted['8']['visiblePixels']
    if not len(anchors) <= solid <= visible <= len(locations):
        raise ValueError('Native cuff occupancy is incompatible with the paint placement')
    rgba = Image.new('RGBA', size)
    for i, point in enumerate(ordered[:visible]):
        color = art.getpixel(point)
        if i < solid:
            rgba.putpixel(point, (*color[:3], max(88, color[3])))
        else:
            rgba.putpixel(point, (*color[:3], 16))
    return rgba


def register_cuffs(master, direction, phase, native):
    w, h = master.size
    row = 0 if phase in (1, 5) else 1
    cell = w*direction//4+10, h*row//2+10, w*(direction+1)//4-10, h*(row+1)//2-10
    source_tile = master.crop(cell)
    paint = split_cuffs(source_tile, 64)
    targets = split_cuffs(native, 32)
    result = Image.new('RGBA', native.size)
    registration = []
    for region, target in zip(paint, targets, strict=True):
        window = native.crop(target)
        composed = cropped_cuff(source_tile.crop(region), window.size, IO['measure'](window))
        result.alpha_composite(composed, tuple(target[:2]))
        registration.append({'atlasCrop': [value + cell[i % 2] for i, value in enumerate(region)],
                             'nativeWindow': target, 'nativeAlphaTargets': IO['measure'](window)})
    return result, {'sourceMaster': IO['record'](CUFFS), 'pieceRegistration': registration}


def installed_head(client):
    receipts = IO['read'](HEAD_DIR/'installation-receipt.json')
    if receipts['batch']['nativeResources'] != 4 or receipts['batch']['nonemptyPositions'] != 56:
        raise ValueError('The approved head bundle is required for wardrobe review')
    if client:
        stock, _, rows = FIT['package'](client/'data')
        lookup = HEAD['record_index'](rows)
        for item in receipts['resources']:
            data, _ = READER.unpack_resource(stock, lookup[item['nativePath'].casefold()])
            if IO['digest'](data) != item['installedSha256']:
                raise ValueError('Live Guan Yu head layers differ from the approved composite inputs')
    manifest = IO['read'](HEAD_DIR/'manifest.json')
    geo = IO['read'](HEAD_DIR/'source-geometry.json')
    result = {}
    for item in manifest['items']:
        path = item['nativePath']
        part = path.split('/')[1]
        action = 'stand' if path.endswith('_stand.img') else 'walk'
        for record, frame in zip(item['frames'],geo['resources'][path]['frames'],strict=True):
            art = ROOT / record['file']
            if IO['record'](art)['sha256'] != record['sha256']:
                raise ValueError('Approved derived head PNG differs: ' + record['file'])
            result[action, part, record['index']] = (IO['load_image'](art), frame['offset'])
    return result


def review(all_frames, layout, check):
    page = Image.new('RGBA', (7*136, 4*152), '#263d35')
    pen = ImageDraw.Draw(page)
    for direction, label in enumerate(DIRECTIONS):
        for step in range(7):
            action, pos = ('stand',direction) if not step else ('walk',direction*6+step-1)
            tile = Image.new('RGBA', (100, 100))
            order = layout[action][direction]
            for name in sorted(order,key=order.get):
                image, offset = all_frames[action, name, pos]
                tile.alpha_composite(image, tuple(offset))
            detail = tile.crop((14, 13, 86, 84)).resize((108, 106), Image.Resampling.NEAREST)
            x, y = step*136, direction*152
            page.alpha_composite(detail,(x+14,y+6))
            pen.text((x+9,y+122),f'{label} {step if step else "stand"}',fill='#faead0')
    return IO['png_write'](HERE/'native-composite-review.png',page,check)


def export(geo, originals, client, check):
    masters = [IO['load_image'](name) for name in (MASTER, CUFFS)]
    sources = [name.with_suffix('.png.generation.json') for name in (MASTER, CUFFS)]
    for art, receipt in zip((MASTER, CUFFS), sources, strict=True):
        if IO['record'](art)['sha256'] != IO['read'](receipt)['sha256']:
            raise ValueError('Costume masters do not match their actual generation receipts')
    composite = installed_head(client)
    deliverables, source_rows, render_info = [], [], []
    for action, part, path in PATHS:
        contract = geo['resources'][path]
        frames, aliases = contract['frames'], contract['aliasGroups']
        entry, raw, compressed, metadata = originals[path]
        canonical, identities = {}, set()
        for pos in sorted(set(aliases)):
            direction, phase = (pos, 0) if action == 'stand' else divmod(pos, 6)
            baseline = NATIVE['decode_native_frame'](raw, metadata['frames'][pos])
            try:
                if part == 'leg' and phase not in (0,3):
                    art, note = register_cuffs(masters[1], direction, phase, baseline)
                else:
                    art, note = FIT['authored_window']((MASTER, reviewed_cell(masters[0], part, direction)), baseline)
                art, motion = HEAD['fit_stride'](art, PHASES[phase], path, frames[pos], identities)
            except ValueError as exc:
                raise ValueError(f'{path} frame {pos}: {exc}') from exc
            canonical[pos] = (art, {**note, **motion})
        file_bytes, decoded = IO['encode'](contract, {i: canonical[alias][0] for i, alias in enumerate(aliases)})
        exported, _ = NATIVE['inspect_native'](file_bytes, metadata_only=True)
        if HEAD['alias_groups'](exported['frames']) != aliases:
            raise ValueError('RGB565 replacement changed frame alias groups: ' + path)
        positions, notes = [], []
        for slot, (art, frame, alias) in enumerate(zip(decoded, frames, aliases, strict=True)):
            file = IO['png_write'](HERE / action / part / f'frame-{slot:02d}.png', art, check)
            alpha = HEAD['registered_alpha'](path, slot, frame, art)
            positions.append({'index': slot, **file})
            notes.append({'index': slot, 'nativeAlpha': alpha, 'nativeOffset': frame['offset'],
                          'alias': alias, **canonical[alias][1]})
            composite[action, part, slot] = (art, frame['offset'])
        common = {'nativePath': path, 'sourceSha256': contract['sourceSha256'],
                  'sourcePacked': True, 'sourceLoose': False}
        deliverables.append({**common, **IO['write'](HERE/action/Path(path).name,file_bytes,check),'frames': positions})
        source_rows.append({**common,'sourcePackageEntry':entry,'sourceCompressedSha256':compressed,'metadata':metadata})
        used_sources = sources if part == 'leg' and action == 'walk' else sources[:1]
        render_info.append({'nativePath':path,'frames':notes,'generationReceipts':[IO['record'](name) for name in used_sources]})
    preview = review(composite, geo['layerOrder'], check)
    evidence = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'items':render_info,'preview':preview},check)
    IO['json_write'](HERE/'manifest.json',{'schemaVersion':1,'roleId':1,'items':deliverables,
                                         'sourceGeometry':IO['record'](HERE/'source-geometry.json'),
                                         'renderEvidence':evidence,'preview':preview,
                                         'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    return deliverables, source_rows


def overlay(base, name, items, source_rows, check):
    package,index,rows = FIT['package'](base)
    table = HEAD['record_index'](rows)
    for source in source_rows:
        entry = table[source['nativePath']]
        raw, stream = READER.unpack_resource(package,entry)
        if (entry,IO['digest'](raw),stream)!=(source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError('Proposed package already changes ' + source['nativePath'])
    directory=HERE/name
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':source_rows}
    parent=IO['json_write'](directory/'source-contract.json',contract,check)
    manifest=directory/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original Guan Yu native costume layers','items':items,
                               'sourceContract':parent},check)
    return manifest, contract


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--verify-client',type=Path)
    cli.add_argument('--base-data',type=Path,default=ORIGINAL)
    cli.add_argument('--overlay',choices=('guan-robe-fixture-v1','guan-robe-live-v1'),default='guan-robe-fixture-v1')
    options=cli.parse_args()
    geo, stock_items=capture(options.verify_client)
    IO['json_write'](HERE/'source-geometry.json',geo,options.check)
    items,src=export(geo,stock_items,options.verify_client,options.check)
    manifest,contract=overlay(options.base_data,options.overlay,items,src,options.check)
    if options.fixture:
        FIT['UTIL']['fixture'](options.base_data,manifest,contract,options.check)
    print('Verified four original Guan Yu costume layers across 56 original positions.')


if __name__ == '__main__':
    main()
