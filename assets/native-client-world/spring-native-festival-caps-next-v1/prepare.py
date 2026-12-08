"""Fit original festival headwear to fixed native cap layers and animation windows."""

import argparse
import json
import runpy
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAP = runpy.run_path(str(HERE.parent / 'spring-native-sun-dawn-cap-motion-v1/prepare.py'))
HEAD, IO, CODEC, READER, WARDROBE = (CAP[key] for key in ('HEAD', 'IO', 'CODEC', 'READER', 'WARDROBE'))
SHOP = runpy.run_path(str(ROOT / 'scripts/audit-native-wardrobe-routes.py'))
REGISTER = HERE.parent / 'spring-native-sun-dawn-cap-motion-v1/source-geometry.json'
ICONS = ROOT / 'assets/native-client-ui/inventory-v1/manifest.json'
ITEMS = {19: 1, 21: 3, 22: 4, 23: 5, 35: 7, 36: 8, 38: 10, 45: 17, 46: 18, 51: 21, 58: 20}
LEVELS = (32, 128)
ALPHA32 = [(((value * 32 + 127) // 255) * 255 + 16) // 32 for value in range(256)]
LEAN = (0, -1.25, -2.25, 0.55, 1.7, 2.65)
STRENGTH = (1, .984, 1.055, .961, .975, 1.035)


def checked_path(reference):
    file = ROOT / reference['file']
    if IO['record'](file) != reference:
        raise ValueError(f'Original project file changed: {file}')
    return file


def inspect_grid(image, item):
    mask = image.getchannel('A').point(lambda a: 255 if a >= 122 else 0)
    horizontal = mask.getprojection()[1]
    mid = image.height // 2
    row_split = min(range(mid-image.height//14, mid+image.height//14), key=lambda y: (horizontal[y], abs(y-mid)))
    cels, ranges = [], []
    for ya, yb in ((0, row_split), (row_split, image.height)):
        projection = mask.crop((0, ya, image.width, yb)).getprojection()[0]
        mid = image.width // 2
        split = min(range(mid-image.width//14, mid+image.width//14), key=lambda x: (projection[x], abs(x-mid)))
        for xa, xb in ((0, split), (split, image.width)):
            shape = mask.crop((xa, ya, xb, yb)).getbbox()
            if not shape or min(shape[0], shape[1], xb-xa-shape[2], yb-ya-shape[3]) < 2:
                raise ValueError(f'{item}: no independent generated sprite inside cell {(xa, ya, xb, yb)}: {shape}')
            tile = image.crop((xa, ya, xb, yb))
            alpha = tile.getchannel('A').point(lambda a: 0 if a < 36 else a)
            trim = alpha.getbbox()
            tile.putalpha(alpha)
            ranges.append([xa+trim[0], ya+trim[1], xa+trim[2], ya+trim[3]])
            cels.append(tile.crop(trim))
    return cels, ranges


def load_art(item, source_icon):
    folder = HERE / str(item)
    receipt = folder / 'master.png.generation.json'
    if not receipt.is_file():
        return project_existing(item, source_icon)
    generation = IO['read'](receipt)
    if (generation['provider'] != 'built-in image_gen' or len(generation['references']) != 2
        or generation['references'][0] != source_icon
        or not generation['transparentBackgroundRequested']):
        raise ValueError(f'{item}: generation does not prove both actual project references')
    for record in [generation['prompt'], *generation['references']]:
        checked_path(record)
    image_path = checked_path({key: generation[key] for key in ('file', 'sha256')})
    with Image.open(image_path) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'{item}: true transparent source art required')
        cels, windows = inspect_grid(image, item)
    return cels, {'actualGeneration': IO['record'](receipt), 'artworkCellBounds': windows}


def project_existing(item, source_icon):
    path = checked_path(source_icon)
    provenance = path.with_suffix('.png.provenance.json')
    if IO['read'](provenance)['sha256'] != source_icon['sha256']:
        raise ValueError(f'{item}: exact source cap and its provenance disagree')
    with Image.open(path) as file:
        image = file.convert('RGBA')
    alpha = image.getchannel('A').point(lambda a: 0 if a < 36 else a)
    bounds = alpha.getbbox()
    if not bounds:
        raise ValueError(f'{item}: original cap art is transparent')
    image.putalpha(alpha)
    front = image.crop(bounds)

    # Compress the cheek farthest from the camera and retain the near brim at full width.
    side = frontal_to_side(front, item)
    back = rear_projection(front, item)
    return [side,back,ImageOps.mirror(side),front], {
        'artSource': source_icon, 'sourceProvenance': IO['record'](provenance),
        'visualTechnique': 'Existing original rendered PNG used as textured headwear, with directional side and rear projection',
        'newImageGeneration': False,
    }


def frontal_to_side(source, item):
    width, height = source.size
    extended = Image.new('RGBa', (width + 40, height))
    picture = source.convert('RGBa')
    for y in range(height):
        row = picture.crop((0, y, width, y+1))
        line = y/(height-1)
        axis = .57 if item in (22, 38, 46) else .52
        anchor = round(width * axis)
        wing = row.crop((0,0,anchor,1))
        remaining = row.crop((anchor,0,width,1))
        gain = .56 if item==38 else .68
        scaled = wing.resize((round(anchor*gain),1),Image.Resampling.BICUBIC)
        dx = 20+round(width * (.07 + .06*line))
        extended.paste(scaled,(dx,y))
        extended.paste(remaining,(dx+scaled.width,y))
    alpha = extended.getchannel('a')
    return extended.crop(alpha.getbbox()).convert('RGBA')


def rear_projection(source, item):
    # The rear view uses unadorned parts of the same original cloth, lacquer, or curls.
    # Coordinates identify the source texture and the area occupied by front-only ornaments.
    patches = {
        21: ((.36,.24,.65,.49),(.29,.47,.71,.77)),
        36: ((.34,.57,.51,.72),(.31,.75,.69,.96)),
        45: ((.31,.30,.69,.66),(.20,.71,.81,1)),
        46: ((.35,.44,.46,.61),(.25,.48,.75,.76)),
        51: ((.33,.22,.57,.31),(.26,.34,.74,.61)),
        58: ((.39,.48,.63,.56),(.25,.54,.73,.81)),
    }
    back = ImageOps.mirror(source)
    if item not in patches:
        return back
    width,height = source.size
    sample, frame = ([round(v*d) for v,d in zip(rect,(width,height,width,height),strict=True)]
                     for rect in patches[item])
    a,b,c,d = frame
    texture = back.crop(sample).convert('RGBa').resize((c-a,d-b),Image.Resampling.BICUBIC).convert('RGBA')
    base = back.crop(frame)
    matte = Image.new('L',base.size)
    edge = max(3, round(min(matte.size)*.14))
    ImageDraw.Draw(matte).rounded_rectangle((edge//2, edge//2, matte.width-edge//2-1, matte.height-edge//2-1),
                                           radius=edge,fill=255)
    matte = matte.filter(ImageFilter.GaussianBlur(edge*.34))
    if item==45:
        # The lower edge of the goggles is on the texture boundary.
        ImageDraw.Draw(matte).rectangle((edge,edge*2,matte.width-edge-1,matte.height-1),fill=255)
    merged = Image.composite(texture.convert('RGB'),base.convert('RGB'),matte).convert('RGBA')
    merged.putalpha(base.getchannel('A'))
    back.paste(merged,(a,b))
    return back


def camera_slots(direction, phase, metadata, action):
    if action == 'stand':
        return (0,)
    stride = metadata['frameCount'] // metadata['directions']
    if stride == 6:
        return (phase,)
    # The older 4-position banks can encounter a different 6-position actor cycle.
    return tuple(range(6))


def measurements(image, frame, maskset):
    x, y = frame['frameOffset']
    dims = (x, y, x + image.width, y + image.height)
    return [[face.crop(dims), hair.crop(dims), near] for face, hair, near in maskset]


def fixed_actor_samples(actors):
    samples = {}
    for actor, actions in actors.items():
        for action, parts in actions.items():
            for direction in range(4):
                for phase in (range(6) if action == 'walk' else (0,)):
                    camera = WARDROBE['at_camera'](parts, direction, phase, action)
                    levels = []
                    for value in LEVELS:
                        face = WARDROBE['mask'](*camera['face'], value)
                        hair = WARDROBE['mask'](*camera['hair'], value)
                        levels.append((face, hair.filter(ImageFilter.MaxFilter(3)), value))
                    samples[actor, action, direction, phase] = levels
    return samples


def frame_constraints(item, originals, frames, meta, alias, mirrored, samples):
    groups, checks = {}, []
    stride = meta['frameCount'] // meta['directions']
    for idx, (old, frame) in enumerate(zip(originals, frames, strict=True)):
        direction, phase = divmod(idx, stride)
        facings = range(4) if meta['directions'] == 1 else (direction,)
        root, flip = alias[idx], False
        if root in mirrored:
            root, flip = mirrored[root], True
        own_rules = []
        for (actor, action, facing, cam_phase), masks in samples.items():
            if facing not in facings or cam_phase not in camera_slots(facing, phase, meta, action):
                continue
            read = measurements(old, frame, masks)
            for face, hair, level in read:
                stock = old.getchannel('A').point(lambda a: 255 if a >= level else 0)
                face_max = WARDROBE['overlap'](stock, face)
                had_contact = WARDROBE['overlap'](stock, hair) > 0
                own_rules.append((actor, action, facing, cam_phase, level, face, hair, face_max, had_contact))
                if flip:
                    face, hair = ImageOps.mirror(face), ImageOps.mirror(hair)
                groups.setdefault(root, []).append((level, face, hair, face_max, had_contact))
        if not own_rules:
            raise ValueError(f'{item}: frame {idx} has no representative actor check')
        checks.append(own_rules)
    for group, checks_for_group in groups.items():
        unique = {}
        for level, face, hair, face_max, had_contact in checks_for_group:
            key = (level, face.tobytes(), hair.tobytes(), face_max, had_contact)
            unique[key] = (level, face, hair, face_max, had_contact)
        groups[group] = tuple(unique.values())
    return groups, checks


def matches(candidate, rules):
    alpha = candidate.getchannel('A').point(ALPHA32)
    masks = {level: alpha.point(lambda a: 255 if a >= level else 0) for level in LEVELS}
    for level, face, hair, max_face, contact in rules:
        own = masks[level]
        if WARDROBE['overlap'](own, face) > max_face or contact and WARDROBE['overlap'](own, hair) == 0:
            return False
    return True


def art_phase(sprite, phase, direction):
    angle = LEAN[phase] * (-1 if direction == 2 else 1)
    base = sprite.convert('RGBa').rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    trim = base.getchannel('a').point(lambda a: 255 if a >= 48 else 0).getbbox()
    return base.crop(trim)


def fit(sprite, old, phase, direction, rules, item, slot):
    left, top, right, bottom = old.getchannel('A').point(lambda a: 255 if a >= 32 else 0).getbbox()
    box_w, box_h = right - left, bottom - top
    phase_image = art_phase(sprite, phase, direction)
    # Fill the original item envelope first, then look for a better mount inside that frame.
    offsets = sorted(((x, y) for x in range(-8, 9) for y in range(-13, 9)),
                     key=lambda v: (abs(v[0]) + abs(v[1]), abs(v[0]), v[1]))
    for shrink_x, shrink_y in ((1,1),(.98,.93),(.94,.89),(.93,.83),(.89,.84),(.89,.77),
                                (.84,.84),(.84,.72),(.80,.78),(.78,.70),(.74,.74),(.68,.63)):
        w, h = max(1, round(box_w*shrink_x)), max(1, round(box_h*shrink_y))
        scaled = phase_image.resize((w,h), Image.Resampling.LANCZOS).convert('RGBA')
        if phase:
            a = scaled.getchannel('A')
            scaled = ImageEnhance.Brightness(scaled.convert('RGB')).enhance(STRENGTH[phase]).convert('RGBA')
            scaled.putalpha(a)
        aim_x = left + (box_w - w) // 2
        aim_y = bottom - h
        for dx, dy in offsets:
            x, y = aim_x + dx, aim_y + dy
            if x < 0 or y < 0 or x + w > old.width or y + h > old.height:
                continue
            result = Image.new('RGBA', old.size)
            result.alpha_composite(scaled, (x, y))
            if matches(result, rules):
                return result, {'placedXYWH': [x,y,w,h], 'derivedView': direction, 'cyclePhase': phase}
    raise ValueError(f'{item}/{slot}: authored motif cannot meet original face overlap and hair contact together')


def repeat_and_mirror(data, metadata):
    old = [CODEC['decode_native_frame'](data, row) for row in metadata['frames']]
    seen, mirrors, reps = {}, {}, []
    stride = metadata['frameCount'] // metadata['directions']
    for i, image in enumerate(old):
        rep = seen.setdefault((image.size, image.tobytes()), i)
        reps.append(rep)
        if metadata['directions'] == 4 and i // stride == 2 and rep == i:
            opposite = i - 2 * stride
            if image.size == old[opposite].size and image.tobytes() == ImageOps.mirror(old[opposite]).tobytes():
                mirrors[i] = reps[opposite]
    return old, reps, mirrors


def output_pictures(item, images, frames, meta, reps, mirrors, samples, cels):
    constraints, verify = frame_constraints(item, images, frames, meta, reps, mirrors, samples)
    authored, poses = {}, {}
    stride = meta['frameCount'] // meta['directions']
    for i, (old, rep) in enumerate(zip(images, reps, strict=True)):
        if rep != i:
            authored[i] = authored[rep]
            poses[i] = {'repeatOf': rep}
        elif i in mirrors:
            authored[i] = ImageOps.mirror(authored[mirrors[i]])
            poses[i] = {'mirrorOf': mirrors[i]}
        else:
            direction, phase = divmod(i, stride)
            if meta['directions'] == 1:
                direction = 3
            authored[i], poses[i] = fit(cels[direction], old, phase, direction, constraints[i], item, i)
    return authored, poses, verify


def verify_pixels(item, images, expected_repeats, expected_mirrors, checks_by_frame):
    output, seen = [], {}
    for idx, (img, checks) in enumerate(zip(images, checks_by_frame, strict=True)):
        key = img.size, img.tobytes()
        if seen.setdefault(key, idx) != expected_repeats[idx]:
            raise ValueError(f'{item}/{idx}: repeat relationship changed')
        if idx in expected_mirrors and img.tobytes() != ImageOps.mirror(images[expected_mirrors[idx]]).tobytes():
            raise ValueError(f'{item}/{idx}: side mirror relationship changed')
        alpha = img.getchannel('A')
        world = {}
        for actor, action, direction, phase, level, face, hair, max_face, requires_contact in checks:
            if level not in world:
                world[level] = alpha.point(lambda a: 255 if a >= level else 0)
            authored = world[level]
            cover = WARDROBE['overlap'](authored, face)
            touches = bool(WARDROBE['overlap'](authored, hair))
            if cover > max_face or requires_contact and not touches:
                raise ValueError(f'{item}/{idx}: native cap overlap or hair contact changed for {actor}/{action}/{direction}')
            output.append({'frame':idx, 'actor':actor, 'action':action, 'direction':direction, 'bodyPhase':phase,
                           'threshold':level, 'stockFacePixels':max_face, 'facePixels':cover,
                           'stockHairContact':requires_contact, 'hairContact':touches})
    return output


def native_preview(item, images, frames, meta, actors, layer_order):
    stride = meta['frameCount'] // meta['directions']
    board = Image.new('RGB', (842, 115*len(actors)), '#25392f')
    pen = ImageDraw.Draw(board)
    for row, (actor, actions) in enumerate(actors.items()):
        for move, (action, parts) in enumerate(actions.items()):
            for direction in range(4):
                phase = min((2 if move else 0), stride - 1)
                i = (direction*stride if meta['directions'] == 4 else 0) + phase
                parts_at = WARDROBE['at_camera'](parts, direction, phase, action)
                parts_at['cap'] = images[i], frames[i]['frameOffset']
                canvas = Image.new('RGBA', (100, 100), '#557257' if move else '#42604d')
                for layer in layer_order[action][direction]:
                    if layer in parts_at:
                        picture, offset = parts_at[layer]
                        canvas.alpha_composite(picture, tuple(offset))
                x, y = (move*4+direction)*104+4, 115*row+14
                pen.text((x+1,y-13),f'{item} {actor} {action}' if direction == 0 else str(i),fill='#ffefd2')
                board.paste(canvas, (x, y))
    return board


def construct(selected, check):
    store = IO['read'](HEAD['CATALOG'])
    known = {row['item_id']: row for row in store['items']}
    expected = IO['read'](REGISTER)
    roster = WARDROBE['load_actors'](expected['actorLayers'])
    samples = fixed_actor_samples(roster)
    choices = {entry['itemId']: entry for entry in IO['read'](ICONS)['items'] if entry['category']=='cap'}
    all_items, contracts, originals, art_records = [], [], {}, []
    subset = HERE if tuple(selected) == tuple(ITEMS) else HERE / ('selection-'+'-'.join(map(str,selected)))
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        checks = {store['sourceMember']:expected['catalogMemberSha256'], prefix+'Client.exe':expected['clientExeSha256'],
                  prefix+CAP['Z_INI']:expected['layerDepthConfig']['sha256'], prefix+CAP['Z_CFG']:expected['compiledLayerSha256']}
        if any(IO['digest'](archive.read(path)) != digest for path, digest in checks.items()):
            raise ValueError('Original pinned native world layer proof does not fit the distribution')
        index = archive.read(prefix + 'data/object.idx')
        packed = {row['path'].replace('\\', '/').casefold() for row in
                  READER.parse_index(index, archive.getinfo(prefix+'data/object.pkg').file_size)['entries']}
        shop = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](shop)
        for item in selected:
            rid = ITEMS[item]
            out = HERE / str(item)
            paths = [f'object/cap/cap{rid}_{action}.img' for action in ('stand','walk')]
            record = known[item]
            exact = sorted(p for p in record['installed_files'] if p.lower().startswith(f'object/cap/cap{rid}_'))
            if (record['category'], record['resource_id']) != ('cap',rid) or sorted(paths)!=exact or set(paths)&packed or item not in offers:
                raise ValueError(f'{item}: native cap registration differs with the shop')
            still, moving = (archive.read(prefix+path) for path in paths)
            meta, _ = CODEC['inspect_native'](still, metadata_only=True)
            if (still != moving or meta['version'] != 65536 or meta['trailingByteLength']
                or meta['directions'] not in (1,4) or meta['frameCount'] % meta['directions']
                or any(f['empty'] or f['pixelMode'] != 3 for f in meta['frames'])):
                raise ValueError(f'{item}: unanticipated stand/walk or package framing')
            icon = choices[item]['derivedFrom']
            source = {key: icon[key] for key in ('file','sha256')}
            cels, evidence = load_art(item, source)
            old, reps, mirrors = repeat_and_mirror(still, meta)
            painted, poses, constraints = output_pictures(item, old, meta['frames'], meta, reps, mirrors, samples, cels)
            dimg, verified, decoded = CODEC['replace_frames'](still, painted)
            if IO['framing'](still, meta['frames']) != IO['framing'](dimg, verified['frames']):
                raise ValueError(f'{item}: native nonpixel bytes changed')
            images = [image for _, image in decoded]
            overlap = verify_pixels(item, images, reps, mirrors, constraints)
            contact = native_preview(item, images, meta['frames'], meta, roster, expected['registration']['layerOrders'])
            preview = IO['png_write'](out/'native-contact.png', contact, check)
            frames = [{'index':i, **IO['png_write'](out/'frames'/f'{i:02}.png',image,check)}
                      for i,image in enumerate(images)]
            for native in paths:
                common = {'nativePath': native, 'sourceSha256': IO['digest'](still), 'sourceLoose': True, 'sourcePacked': False}
                all_items.append({**common, **IO['write'](out/Path(native).name,dimg,check), 'frames':frames})
                contracts.append({**common, 'metadata':meta})
                originals[native] = still
            art_records.append({'itemId':item, 'resourceId':rid, 'offers':offers[item], 'originalInventoryArt':source,
                                'nativePreview':preview, 'poses':poses, 'faceAndHair':overlap, **evidence})
    overlay = subset / 'overlay'
    contract = IO['json_write'](overlay/'source-contract.json', {'schemaVersion':1,
        'sourceArchiveSha256': store['sourceArchiveSha256'], 'items':contracts}, check)
    report = IO['json_write'](subset/'render-evidence.json', {'schemaVersion':1, 'sourceCommoditySha256': IO['digest'](shop),
        'layerProof': IO['record'](REGISTER), 'items':art_records, 'nativeRuntimeVerified':False},check)
    manifest = overlay / 'manifest.json'
    entry = IO['json_write'](manifest, {'schemaVersion':1, 'purpose':__doc__, 'sourceContract':contract,
        'renderEvidence':report, 'items':all_items}, check)
    return manifest, entry, originals, all_items


def exercise(manifest, entry, originals, items, check):
    with TemporaryDirectory(prefix='linghu-rolling-headwear-') as tmp:
        root = Path(tmp)
        sentinel = b'Fixture sentinel. Never executed.'
        (root/'Client.exe').write_bytes(sentinel)
        for path, raw in originals.items():
            dest = root/path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        command = [sys.executable, '-B', 'scripts/install-native-ui.py', '--client-root', str(root), '--manifest', str(manifest)]

        def install(*args):
            return json.loads(subprocess.check_output([*command,*args],cwd=ROOT).splitlines()[-1])

        preflight = install()
        apply = install('--apply')
        readback = {p: IO['digest']((root/p).read_bytes()) for p in originals}
        again = install('--apply')
        restore = install('--restore')
        if (preflight['patchedLooseResources']!=len(originals) or not apply['applied'] or not again.get('alreadyInstalled')
            or restore['restoredFiles']!=len(originals) or readback!={p['nativePath']:p['sha256'] for p in items}
            or any((root/name).read_bytes()!=raw for name,raw in originals.items()) or (root/'Client.exe').read_bytes()!=sentinel):
            raise ValueError('Native cap files failed exact installer round-trip')
    IO['json_write'](manifest.parent/'fixture-receipt.json', {'schemaVersion':1, 'manifest':entry,
        'installedSha256ByPath':readback, 'preflightApplyIdempotencyAndRestorationVerified':True,
        'nativeRuntimeVerified':False}, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--item', type=int, choices=ITEMS, action='append')
    args = parser.parse_args()
    selection = args.item or list(ITEMS)
    if len(set(selection)) != len(selection):
        parser.error('Each cap can be selected once')
    result = construct(selection, args.check)
    if args.fixture:
        exercise(*result, args.check)
    print(f'{len(result[3])} native cap paths and {sum(len(row["frames"]) for row in result[3])} positions verified')
