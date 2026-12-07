"""Register the original terracotta jar on three proven NPC cloth DIMG templates."""

import argparse
from configparser import ConfigParser
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(ROOT / 'assets/native-client-world/spring-native-crane-orchid-wings-v1/prepare.py'))
M, CODEC = SHARED['MOTION'], SHARED['CODEC']
PREFIX = 'QQTang-Local/runtime/client-patched/'
ARCHIVE = M['SOURCE'] / 'QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
GEOMETRY = HERE / 'source-geometry.json'
ART = ROOT / 'assets/creatures'
FRONT = ART / 'spring-terracotta-jar-states-v1/manifest.json'
BACK = ART / 'spring-exploration-monster-rear-states-v1/manifest.json'
SIDES = ART / 'spring-exploration-monster-profile-states-v1/manifest.json'
ROLE = 'object/player/player69.ini'
LAYERS = 'object/player/player_z.ini'
EXPECTED = {'stand': (6, 1), 'walk': (24, 4), 'die': (8, 1)}
DIRECTIONS = ('right', 'back', 'left', 'front')
GROUND = 192, 361
PHASE = ('stand', 'stand', 'walk-a', 'stand', 'stand', 'walk-b')
SHADES = (1, 1.045, .975, .965, 1.045, 1.025)
DEATH_CADENCE = (80, 125, 100, 85, 105, 110, 130, 250)


def slot_name(action, i):
    return f'{action}/{i:02}'


def index_paths(index, package):
    entries = M['READER'].parse_index(index, len(package))['entries']
    return {row['path'].replace('\\', '/').casefold(): row for row in entries}


def role_evidence(raw):
    config = ConfigParser()
    config.read_string(raw.decode('ascii'))
    cells = {action: dict(config[action]) for action in config.sections()}
    if (set(cells) != {'walk', 'stand', 'trigger', 'die', 'win', 'cry', 'lose', 'wait'}
            or any(slots != {'cloth': '16901'} for slots in cells.values())):
        raise ValueError('The stock cloth-only actor registration changed')
    return {'path': ROLE, 'sha256': M['hash_bytes'](raw), 'cells': cells}


def capture():
    with ARCHIVE.open('rb') as stream:
        if file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Fixed release archive changed')
    with ZipFile(ARCHIVE) as archive:
        raw_index = archive.read(PREFIX + 'data/object.idx')
        package = archive.read(PREFIX + 'data/object.pkg')
        role, layers = (archive.read(PREFIX + path) for path in (ROLE, LAYERS))
        loose = {name.removeprefix(PREFIX).casefold() for name in archive.namelist() if name.startswith(PREFIX)}
    index = index_paths(raw_index, package)
    role_cfg = ROLE.removesuffix('.ini') + '.cfg'
    if role_cfg in index or role_cfg in loose or ROLE in index:
        raise ValueError('The reference Role69 INI route is shadowed')
    payloads, images, seen = {}, {}, {}
    for action, (count, directions) in EXPECTED.items():
        name = f'object/cloth/cloth16901_{action}.img'
        if name in loose:
            raise ValueError(f'The stock donor is shadowed by a loose file: {name}')
        row = index[name]
        raw, compressed = M['READER'].unpack_resource(package, row)
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (meta['version'] != 65536 or meta['frameCount'] != count or meta['directions'] != directions
                or meta['declaredCanvas'] != [100, 100] or not meta['strictDeclaredStructureAccepted']
                or meta['trailingByteLength']):
            raise ValueError(f'The fixed source DIMG declaration changed: {name}')
        cursor = 0
        headers, frames = [], []
        for frame in meta['frames']:
            i, offset = frame['index'], frame['pixelDataOffset']
            name_key = slot_name(action, i)
            if frame['empty'] or frame['pixelMode'] != 3:
                raise ValueError(f'Unexpected stock NPC pixel mode at {name_key}')
            headers.append({'offset': cursor, 'hex': raw[cursor:offset].hex()})
            cursor = offset + frame['pixelByteLength']
            image = CODEC['decode_native_frame'](raw, frame)
            images[name_key] = image
            appearance = (image.size, M['hash_bytes'](image.tobytes()))
            alias = seen.setdefault(appearance, name_key)
            frames.append({'index': i, 'size': list(image.size), 'offset': frame['frameOffset'],
                           'alias': alias, 'alpha': M['coverage'](image.getchannel('A'))})
        if cursor != len(raw):
            raise ValueError('Trailing donor bytes changed')
        payloads[action] = {'nativePath': name, 'sourceSha256': M['hash_bytes'](raw),
                            'compressedSourceSha256': compressed, 'sourceOrdinal': row['ordinal'],
                            'length': len(raw), 'directions': directions, 'frames': frames, 'headers': headers}
    mirrors = [[slot_name('walk', i), slot_name('walk', i + 12)] for i in range(6)]
    if any(images[a].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != images[b].tobytes() for a, b in mirrors):
        raise ValueError('Stock walking side mirror relationship changed')
    missing = [f'object/cloth/cloth16901_{state}.img' for state in ('trigger', 'win', 'cry', 'lose', 'wait')]
    if any(name in index or name in loose for name in missing):
        raise ValueError('Stock additional action route changed')
    return {'schemaVersion': 1, 'archiveSha256': ARCHIVE_SHA, 'sourceIndexSha256': M['hash_bytes'](raw_index),
            'role': role_evidence(role), 'layerConfig': {'path': LAYERS, 'sha256': M['hash_bytes'](layers)},
            'walkDirectionOrder': list(DIRECTIONS), 'stockMirroredSlots': mirrors, 'otherConfiguredAbsentBanks': missing,
            'items': payloads}


def load_art():
    metadata = {path: M['load'](path) for path in (FRONT, BACK, SIDES)}
    if any(data['groundAnchorTopLeftPx'] != list(GROUND) for data in metadata.values()):
        raise ValueError('The shared project-owned ground anchor changed')
    front = metadata[FRONT]
    wanted = {'idle': 'stand', 'walk-a': 'walk-a', 'walk-b': 'walk-b', 'hurt': 'hit', 'defeat': 'defeated'}
    views, art = {'front': {}}, {'front': []}
    for frame in front['frames']:
        if frame['state'] in wanted:
            pose = wanted[frame['state']]
            refs = {key: frame[key] for key in ('file', 'sha256')}
            with Image.open(M['checked'](refs)) as picture:
                views['front'][pose] = picture.convert('RGBA')
            art['front'].append({'state': pose, **refs})
    for path in (BACK, SIDES):
        creature = next(row for row in metadata[path]['creatures'] if row['projectArtworkId'] == 30005)
        authored = [('back', creature)] if path == BACK else [(row['view'].split('-')[0], row) for row in creature['views']]
        for view, row in authored:
            contract = {key: row['atlas'][key] for key in ('file', 'sha256')}
            views[view], entries = {}, []
            with Image.open(M['checked'](contract)) as source:
                atlas = source.convert('RGBA')
            for frame in row['frames']:
                if frame['state'] not in PHASE:
                    continue
                x, y, w, h = frame['atlasRectXYWH']
                views[view][frame['state']] = atlas.crop((x, y, x+w, y+h))
                entries.append({'state': frame['state'], 'atlasRectXYWH': [x, y, w, h],
                                'sourceContactXY': frame['visibleContactXY']})
            art[view] = {'atlas': contract, 'frames': entries}
    if set(views) != set(DIRECTIONS) or any(p.size != (384, 384) for poses in views.values() for p in poses.values()):
        raise ValueError('Expected four authored views on the shared 384×384 canvas')
    return views, {'manifests': [M['evidence'](path) for path in metadata], 'art': art, 'sourceGroundAnchor': list(GROUND)}


def trim(picture):
    area = picture.getchannel('A').point(lambda a: 255 if a >= 24 else 0).getbbox()
    if not area:
        raise ValueError('Original Jar artwork is empty')
    return picture.crop(area), area


def set_window(pose, frame, shade):
    own, area = trim(pose)
    out, adjustments = SHARED['fit'](own, frame, shade)
    w, h = frame['size']
    x, y = frame['offset']
    l, t, r, b = area
    ground = [round(x+(GROUND[0]-l)*w/(r-l), 2), round(y+(GROUND[1]-t)*h/(b-t), 2)]
    return out, {'ownedCropLTRB': list(area), 'transformedGroundAnchor': ground, **adjustments}


def ceramic_shards(frame, stage, defeated):
    """Dissolve project-owned clay and scarf colours into independently painted shards."""
    width, height = frame['size']
    high = 4
    canvas = Image.new('RGBA', (high*width, high*height))
    core = {3: (9, 12, 43, 39), 4: (14, 14, 29, 19)}.get(stage)
    if core:
        x, y, w, h = core
        body, _ = trim(defeated)
        body = body.convert('RGBa').resize((w*high, h*high), Image.Resampling.LANCZOS).convert('RGBA')
        canvas.alpha_composite(body, (x*high, y*high))
    draw = ImageDraw.Draw(canvas)
    # Native dimensions only constrain the overall window. The silhouettes and palette are original.
    layouts = {
        3: ((0,.48,.19,.26),(.22,0,.18,.26),(.43,.04,.22,.22),(.79,.21,.21,.31),(.08,.76,.19,.24),(.65,.78,.20,.22)),
        4: ((0,.32,.22,.39),(.19,0,.20,.25),(.41,.03,.26,.31),(.78,.22,.22,.33),(.04,.70,.18,.30),(.69,.70,.22,.30)),
        5: ((0,.31,.20,.29),(.13,0,.18,.29),(.37,.36,.24,.38),(.62,.27,.15,.29),(.83,.44,.17,.26),(.24,.77,.19,.23),(.68,.64,.14,.33)),
        6: ((0,.50,.12,.30),(.17,0,.10,.26),(.38,.47,.16,.33),(.64,.31,.12,.29),(.91,.54,.09,.26),(.49,.80,.14,.20)),
        7: ((0,.50,.075,.25),(.18,0,.065,.23),(.39,.55,.10,.26),(.66,.30,.075,.24),(.94,.56,.06,.28),(.50,.76,.08,.24)),
    }
    palettes = (('#bd5834','#efa871'),('#aa512e','#e0a66d'),('#b16a38','#efbb79'),
                ('#a45432','#e8975d'),('#a77243','#d8a46b'),('#5c6745','#9fac76'),('#a96334','#dfaa5b'))
    shrink = {3: .92, 4: .70, 5: .92, 6: .86, 7: .72}[stage]
    for index, (x, y, w, h) in enumerate(layouts[stage]):
        fill, rim = palettes[index]
        if x:
            x += w*(1-shrink)*(1 if x+w >= .999 else .5)
        if y:
            y += h*(1-shrink)*(1 if y+h >= .999 else .5)
        w, h = w*shrink, h*shrink
        def point(dx, dy):
            return min(canvas.width-1, round((x+w*dx)*canvas.width)), min(canvas.height-1, round((y+h*dy)*canvas.height))
        shell = [point(0,.46), point(.22,0), point(.66,.16), point(1,.64), point(.61,1), point(.19,.77)]
        draw.polygon(shell, fill=fill)
        draw.polygon((point(0,.46),point(.22,0),point(.66,.16),point(.78,.30),point(.34,.29)), fill=rim)
    fitted, evidence = SHARED['fit'](canvas, frame, 1)
    return fitted, {'dissolvePhase': stage, 'transformedGroundAnchor': None, **evidence}


def art_for(action, frame, views):
    i = frame['index']
    if action == 'die' and i >= 3:
        result, entry = ceramic_shards(frame, i, views['front']['defeated'])
        return result, {'view': 'front', 'state': 'ceramic-dissolve', **entry}
    if action == 'die':
        view, state, scale = 'front', ('stand', 'hit', 'defeated')[i], (1, 1.035, .975)[i]
    else:
        view = DIRECTIONS[i//6] if action == 'walk' else 'front'
        state, scale = PHASE[i%6], SHADES[i%6]
    result, entry = set_window(views[view][state], frame, scale)
    return result, {'view': view, 'state': state, 'brightness': scale, **entry}


def alpha_fit(expected, image):
    current = M['coverage'](image.getchannel('A'))
    if any(not row['box'] for row in current):
        raise ValueError('Decoded actor frame is empty')
    edge = max(abs(a-b) for first, second in zip(expected, current, strict=True)
               for a, b in zip(first['box'], second['box'], strict=True))
    area = max(abs(second['pixels']/first['pixels']-1) for first, second in zip(expected, current, strict=True))
    return current, edge, area


def pack_action(action, spec, draw, fits, classes, check):
    native = bytearray(spec['length'])
    for item in spec['headers']:
        start, data = item['offset'], bytes.fromhex(item['hex'])
        native[start:start+len(data)] = data
    replacement = {row['index']: draw[row['alias']] for row in spec['frames']}
    output, _, decoded = CODEC['replace_frames'](bytes(native), replacement)
    for part in spec['headers']:
        start, data = part['offset'], bytes.fromhex(part['hex'])
        if output[start:start+len(data)] != data:
            raise ValueError(f'Non-pixel NPC bytes changed in {action}')
    target = f'object/cloth/cloth28601_{action}.img'
    choices, checks, readback = [], [], []
    for meta, image in decoded:
        i = meta['index']
        frame = spec['frames'][i]
        appearance = (image.size, M['hash_bytes'](image.tobytes()))
        alias = classes.setdefault(appearance, slot_name(action, i))
        alpha, edge, area = alpha_fit(frame['alpha'], image)
        if alias != frame['alias'] or list(image.size) != frame['size'] or meta['frameOffset'] != frame['offset']:
            raise ValueError(f'NPC packed window or exact alias changed at {action}/{i}: {alias}')
        if edge > 1 or area > .12:
            raise ValueError(f'NPC authored footprint outside its donor envelope at {action}/{i}: {edge}px {area:.4f}')
        choices.append({'index': i, **M['persist_png'](HERE/action/f'frame-{i:02}.png', image, check)})
        checks.append({'index': i, 'alias': alias, 'frameOffset': frame['offset'], 'frameSize': frame['size'],
                       'alpha': alpha, 'maximumAlphaBoundError': edge, 'maximumAlphaCoverageDifference': area, **fits[alias]})
        readback.append((image, frame['offset']))
    binary = M['persist'](HERE/'patch'/target, output, check)
    return {'nativePath': target, 'sourcePath': spec['nativePath'], 'sourceSha256': spec['sourceSha256'],
            'directions': spec['directions'], **binary, 'frames': choices}, checks, readback


def tile(image_offset):
    image, offset = image_offset
    scene = Image.new('RGBA', (100, 100), '#263a34')
    guide = ImageDraw.Draw(scene)
    guide.line((13, 77, 87, 77), fill='#496055')
    scene.alpha_composite(image, tuple(offset))
    return scene


def preview(decoded, check):
    sheet = Image.new('RGBA', (888, 760), '#21312b')
    captions = ImageDraw.Draw(sheet)
    rows = [('stand front', decoded['stand']), *((f'walk {name}', decoded['walk'][i*6:(i+1)*6])
            for i, name in enumerate(DIRECTIONS)), ('die front', decoded['die'])]
    for row, (label, frames) in enumerate(rows):
        group_y = 10+row*124
        captions.text((12, group_y), label, fill='#f3d9ab')
        for i, frame in enumerate(frames):
            x = 10+i*110
            sheet.alpha_composite(tile(frame), (x,group_y+17))
            captions.text((x+5,group_y+20), str(i), fill='#f3d9ab')
    contact = M['persist_png'](HERE/'native-contact.png',sheet,check)
    previews = {}
    for state, phase_count, durations, loops in (('walk',6,(140,)*6,0), ('die',8,DEATH_CADENCE,1)):
        frames = []
        directions = 4 if state == 'walk' else 1
        for i in range(phase_count):
            strip = Image.new('RGBA', (100*directions, 118), '#21312b')
            labels = ImageDraw.Draw(strip)
            for direction in range(directions):
                label = DIRECTIONS[direction] if state == 'walk' else 'die'
                labels.text((direction*100+5, 2), f'{label}  {i+1}/{phase_count}', fill='#f3d9ab')
                strip.alpha_composite(tile(decoded[state][direction*phase_count+i]), (direction*100, 18))
            frames.append(strip)
        handle = BytesIO()
        frames[0].save(handle, 'PNG', save_all=True, append_images=frames[1:], duration=durations, loop=loops,
                       disposal=0, blend=0, optimize=True)
        apng = handle.getvalue()
        with Image.open(BytesIO(apng)) as playback:
            if playback.n_frames != phase_count or playback.info['loop'] != loops:
                raise ValueError(f'Unexpected {state} preview frame order')
            for i, target in enumerate(frames):
                playback.seek(i)
                if playback.info['duration'] != durations[i] or playback.convert('RGBA').tobytes() != target.tobytes():
                    raise ValueError(f'Round-trip playback differs at {state}/{i}')
        previews[state] = {'sampleDurationMs': list(durations), **M['persist'](HERE/f'{state}-preview.apng', apng, check)}
    return contact, previews


def build(source, check):
    views, owned = load_art()
    draw, fits, classes, assets, geometry, decoded = {}, {}, {}, [], {}, {}
    for action, spec in source['items'].items():
        for frame in spec['frames']:
            name = slot_name(action, frame['index'])
            if frame['alias'] == name:
                draw[name], fits[name] = art_for(action, frame, views)
        item, proofs, images = pack_action(action,spec,draw,fits,classes,check)
        assets.append(item)
        geometry[action], decoded[action] = proofs, images
    contact, previews = preview(decoded, check)
    M['persist_json'](HERE/'render-evidence.json', {'schemaVersion': 1,'ownedInputs': owned,'items': geometry,
        'nativeCanvasContact': contact,'sampleCadence': previews,'nativeActorStateTimingVerified': False}, check)
    manifest = {'schemaVersion': 1,'artworkId': 30005,'sourceGeometry': M['evidence'](GEOMETRY), 'items': assets,
                'nativeRuntimeVerified': False,'userVisualAccepted': False}
    M['persist_json'](HERE/'manifest.json',manifest,check)
    print(f'Registered {len(assets)} Jar action banks across {sum(len(x["frames"]) for x in assets)} original slots.')


def verify_donor(source, client):
    if role_evidence((client/ROLE).read_bytes()) != source['role']:
        raise ValueError('The active stock Role69 layer assignment changed')
    if M['hash_bytes']((client/LAYERS).read_bytes()) != source['layerConfig']['sha256']:
        raise ValueError('The active stock actor layer order changed')
    package = (client/'data/object.pkg').read_bytes()
    packed = index_paths((client/'data/object.idx').read_bytes(),package)
    role_cfg = ROLE.removesuffix('.ini') + '.cfg'
    if ROLE in packed or role_cfg in packed or (client/role_cfg).exists():
        raise ValueError('The active Role69 INI route is shadowed')
    for spec in source['items'].values():
        name = spec['nativePath']
        data,_ = M['READER'].unpack_resource(package,packed[name])
        if (client/name).exists() or M['hash_bytes'](data) != spec['sourceSha256']:
            raise ValueError(f'Active stock donor differs: {name}')
    print('Read-only verification matched the live stock role and all three stock donor payloads.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.capture or args.verify_source:
        M['persist_json'](GEOMETRY,capture(),args.check or args.verify_source)
    source = M['load'](GEOMETRY)
    build(source,args.check or args.verify_source or args.verify_client is not None)
    if args.verify_client:
        verify_donor(source,args.verify_client)
