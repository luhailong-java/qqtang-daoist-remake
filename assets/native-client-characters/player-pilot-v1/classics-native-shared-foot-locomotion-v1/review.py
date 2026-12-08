"""Compare original footwear in all effective consuming roles without changing their client."""

import argparse
from functools import lru_cache
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE / 'prepare.py'))
ROOT, SOURCE, IO, NATIVE, READER, ENGINE, ACTIONS, DIRECTIONS = (
    BASE[key] for key in ('ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'ENGINE', 'ACTIONS', 'DIRECTIONS')
)
ROLE = runpy.run_path(str(ROOT / 'assets/creatures/spring-native-exploration-bindings-v1/check.py'))


def feet_bounds(mask):
    return mask.crop((27, 71, 74, 88)).getbbox()


def art_only(image):
    return image.getchannel('A').point(lambda opacity: 255 if opacity >= 32 else 0)


def register(image, slot):
    tile = Image.new('RGBA', (100, 100))
    tile.alpha_composite(image, tuple(slot['frameOffset']))
    return tile


def compare_role(role, settings, mode, read_art, depth, prepared):
    pictures, details = {}, []
    bank = settings['foot']['stand']
    role_paths, auxiliary_stand = set(), []
    for action, count in ACTIONS.items():
        all_art = {}
        span = count//4
        for part, gates in settings.items():
            if gates[action] <= 0 or gates['stand'] <= 0:
                continue
            path = f'object/{part}/{part}{gates["stand"]}_{action}.img'
            role_paths.add(path)
            all_art[part] = read_art(path)
            if (action, part, len(all_art[part])) == ('stand', 'npack', 24):
                span = 6
                auxiliary_stand.append(path)
            elif len(all_art[part]) != count:
                raise ValueError(f'Role{role} has an unexpected frame count for {path}')
        for index in range(4*span):
            facing, phase = divmod(index, span)
            direction = DIRECTIONS[facing]
            order = sorted(all_art, key=lambda part: depth.getint(action, f'{part}_z_{direction}'))
            past, candidate = Image.new('RGBA', (100, 100)), Image.new('RGBA', (100, 100))
            for part in order:
                frames = all_art[part]
                old_slot, old_art = frames[index if len(frames) == 4*span else facing]
                previous_layer = register(old_art, old_slot)
                past.alpha_composite(previous_layer)
                if part == 'foot':
                    foot_index = index if action == 'walk' else facing
                    slot, art = prepared[bank, action][foot_index]
                    if (slot['frameOffset'], slot['width'], slot['height']) != (
                            old_slot['frameOffset'], old_slot['width'], old_slot['height']):
                        raise ValueError(f'The candidate moves Role{role} {direction}/{action}/{phase} feet')
                    previous_layer = register(art, slot)
                candidate.alpha_composite(previous_layer)
            before, after = art_only(past), art_only(candidate)
            lost = ImageChops.subtract(before, after).histogram()[255]
            new = ImageChops.subtract(after, before).histogram()[255]
            diff = ImageChops.lighter(ImageChops.difference(past.getchannel('R'), candidate.getchannel('R')),
                                      ImageChops.difference(past.getchannel('G'), candidate.getchannel('G')))
            diff = ImageChops.lighter(diff, ImageChops.difference(past.getchannel('B'), candidate.getchannel('B')))
            diff = ImageChops.lighter(diff, ImageChops.difference(past.getchannel('A'), candidate.getchannel('A')))
            changed = diff.getbbox()
            native_slot = all_art['foot'][foot_index][0]
            x, y = native_slot['frameOffset']
            if changed and (changed[0] < x or changed[1] < y or changed[2] > x + native_slot['width']
                            or changed[3] > y + native_slot['height']):
                raise ValueError(f'Composited changes escape the foot layer for Role{role}')
            if feet_bounds(before) != feet_bounds(after):
                raise ValueError(f'Visible contact bounds changed for Role{role} {action}/{direction}/{phase}')
            details.append({'action': action, 'direction': direction, 'phase': phase, 'lostA32': lost,
                            'newA32': new, 'alteredBox': changed})
            pictures[action, direction, phase] = past, candidate
    return pictures, {'roleId': role, 'fileType': mode, 'footBank': bank, 'paths': sorted(role_paths), 'frames': details,
                      'accessoryStandComparedAcrossSixPhases': auxiliary_stand}


def contact(pages, destination):
    cols, width, height = 14, 78, 90
    out = Image.new('RGBA', (cols*width, len(pages)*4*height), '#263b35')
    pen = ImageDraw.Draw(out)
    for group, (role, pictures) in enumerate(pages):
        for row, direction in enumerate(DIRECTIONS):
            y = (group*4+row)*height
            for column in range(7):
                action = 'stand' if column == 0 else 'walk'
                phase = max(column-1, 0)
                for after, tile in enumerate(pictures[action, direction, phase]):
                    x = (after*7+column)*width
                    pose = tile.crop((22, 17, 78, 86)).resize((62, 76), Image.Resampling.NEAREST)
                    out.alpha_composite(pose, (x+7, y))
                    if column == 0:
                        pen.text((x+2, y+76), f'{role} {direction} {"new" if after else "old"}', fill='#f0d7a3')
    out.save(destination)


def review(client):
    source = client / 'data'
    pkg, idx, entries = ENGINE['indexed'](source)
    raw_index_hash = IO['digest'](idx)
    loose_profiles = {p.relative_to(client).as_posix().casefold() for p in (client / 'object/player').glob('player*')
                      if p.is_file()}

    def read(path):
        if (client / path).is_file():
            if path in entries:
                raise ValueError(f'Player readback has a loose and packed copy of {path}')
            return (client / path).read_bytes()
        return READER.unpack_resource(pkg, entries[path])[0]

    @lru_cache(maxsize=None)
    def read_art(path):
        raw = read(path)
        shape, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        return [(slot, NATIVE['decode_native_frame'](raw, slot)) for slot in shape['frames']]

    design, stock_manifest = {}, IO['read'](HERE / 'shared-foot-stock-v1/manifest.json')
    for row in stock_manifest['items']:
        path = row['nativePath']
        if IO['digest'](read(path)) != row['sourceSha256']:
            raise ValueError('Read-only comparison requires the current unmodified common feet')
        candidate = (ROOT / row['file']).read_bytes()
        if IO['digest'](candidate) != row['sha256']:
            raise ValueError(f'Candidate differs: {path}')
        shape, _ = NATIVE['inspect_native'](candidate, metadata_only=True)
        basename = Path(path).stem
        design[int(basename[4]), basename[6:]] = [(slot, NATIVE['decode_native_frame'](candidate, slot))
                                                 for slot in shape['frames']]
    depth, layers = ROLE['parse_ini'](read('object/player/player_z.ini')), ROLE['native_labels'](read('client.exe'))
    data = ROLE['role_data'](read, entries.keys() | loose_profiles, layers)
    states, pictures = {}, {}
    for role, _, mode, config, _ in data:
        gates = config['foot']
        if gates['stand'] not in (1, 2):
            continue
        if gates['walk'] < 1:
            raise ValueError(f'Unexpected shared stand-only Role{role}')
        pictures[role], states[role] = compare_role(role, config, mode, read_art, depth, design)
    if raw_index_hash != IO['digest']((source / 'object.idx').read_bytes()):
        raise ValueError('Client index changed while reading the shared footage')
    focus = (20, 7, 6, 8)
    groups = [focus]
    for bank in (1, 2):
        groups.append(tuple(role for role in states if states[role]['footBank'] == bank and role not in focus))
    scratch = ROOT / '.artifacts/native-shared-foot-review'
    scratch.mkdir(parents=True, exist_ok=True)
    for group, roles in enumerate(groups):
        for page, start in enumerate(range(0, len(roles), 4), 1):
            contact([(role, pictures[role]) for role in roles[start:start+4]], scratch / f'review-{group}-{page}.png')
    filename = scratch / 'current-composition-readback.json'
    total_frames = [row for state in states.values() for row in state['frames']]
    metrics = {stat: {'total': sum(f[stat] for f in total_frames), 'maxPerPosition': max(f[stat] for f in total_frames)}
               for stat in ('lostA32', 'newA32')}
    report = {'activeIndexSha256': raw_index_hash, 'activePackageSha256': IO['digest'](pkg), 'testedRoles': list(states),
              'sampleCount': len(total_frames), 'selectedActors': list(focus), 'compositeA32': metrics,
              'allFinalChangesInsideRegisteredFootWindow': True, 'allVisibleFootBoundsUnchanged': True,
              'privateLocalComposites': True, 'nativeRuntimeVerified': False, 'roles': list(states.values())}
    IO['json_write'](filename, report, False)
    print(f'Compared {len(total_frames)} standing and walking poses of {len(states)} consuming roles; {metrics}.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--client-root', required=True, type=Path)
    review(cli.parse_args().client_root.resolve(strict=True))
