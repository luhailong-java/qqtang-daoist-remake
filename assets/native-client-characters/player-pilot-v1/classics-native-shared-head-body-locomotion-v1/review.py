"""Compare the original head and body colors across all effective users of the shared banks."""

import argparse
from functools import lru_cache
from pathlib import Path
import runpy

from PIL import Image, ImageChops


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
BASE = runpy.run_path(str(HERE / 'prepare.py'))
ROOT, IO, NATIVE, READER, ENGINE, PARTS, ACTIONS, DIRECTIONS = (
    BASE[key] for key in ('ROOT', 'IO', 'NATIVE', 'READER', 'ENGINE', 'PARTS', 'ACTIONS', 'DIRECTIONS')
)
PROOF = runpy.run_path(str(PILOT / 'classics-native-shared-foot-locomotion-v1/review.py'))
ROLE = PROOF['ROLE']


def declare_roles(client, entries, read, types):
    loose = {p.relative_to(client).as_posix().casefold() for p in (client / 'object/player').glob('player*')
             if p.is_file()}
    users = {}
    for role, _, mode, cfg, _ in ROLE['role_data'](read, entries.keys() | loose, types):
        shared = {name for name in PARTS if cfg[name]['stand'] == 1 and cfg[name]['walk'] > 0}
        if shared:
            users[role] = mode, cfg, shared
    return users


def compare(role, settings, targets, depth, read_art, prepared):
    panels, rows = {}, []
    resources, multiplestand = set(), []
    for action, count in ACTIONS.items():
        active, span = {}, count//4
        for part, flags in settings.items():
            if flags[action] <= 0 or flags['stand'] <= 0:
                continue
            path = f'object/{part}/{part}{flags["stand"]}_{action}.img'
            all_frames = read_art(path)
            if (action, part, len(all_frames)) == ('stand', 'npack', 24):
                span = 6
                multiplestand.append(path)
            elif len(all_frames) != count:
                raise ValueError(f'Unexpected {len(all_frames)} frames for Role{role} {path}')
            active[part] = all_frames
            resources.add(path)
        for offset in range(4*span):
            facing, phase = divmod(offset, span)
            direction = DIRECTIONS[facing]
            parts = sorted(active, key=lambda x: depth.getint(action, f'{x}_z_{direction}'))
            old, new = Image.new('RGBA', (100, 100)), Image.new('RGBA', (100, 100))
            windows = Image.new('L', (100, 100))
            for part in parts:
                bank = active[part]
                index = offset if len(bank) == 4*span else facing
                slot, art = bank[index]
                old.alpha_composite(PROOF['register'](art, slot))
                if part in targets:
                    updated, new_art = prepared[part, action][index]
                    if (slot['frameOffset'],slot['width'],slot['height']) != (
                            updated['frameOffset'],updated['width'],updated['height']):
                        raise ValueError(f'Candidate changes the live {part} undershirt or head position for Role{role}')
                    x, y = updated['frameOffset']
                    windows.paste(255, (x, y, x+updated['width'], y+updated['height']))
                    art = new_art
                new.alpha_composite(PROOF['register'](art, slot))
            if old.getchannel('A').tobytes() != new.getchannel('A').tobytes():
                raise ValueError(f'Visible opacity changed on Role{role} {action} {direction} {phase}')
            difference = ImageChops.difference(old.convert('RGB'), new.convert('RGB'))
            outside = ImageChops.invert(windows)
            if any(ImageChops.multiply(channel, outside).getbbox() for channel in difference.split()):
                raise ValueError(f'An RGB change escapes the native head/body windows on Role{role}')
            count_changed = sum(pixel != (0,0,0) for pixel in difference.get_flattened_data())
            rows.append({'action': action, 'direction': direction, 'phase': phase, 'changedColorPositions': count_changed})
            panels[action, direction, phase] = old, new
    return panels, {'frames': rows, 'resources': sorted(resources), 'sixPositionAccessoryStand': multiplestand}


def review(client):
    package, idx, active = ENGINE['indexed'](client/'data')
    index_hash = IO['digest'](idx)

    def read(path):
        loose = client/path
        if loose.is_file():
            if path in active:
                raise ValueError(f'Found both loose and packaged {path}')
            return loose.read_bytes()
        return READER.unpack_resource(package, active[path])[0]

    def decode(data):
        shape, _ = NATIVE['inspect_native'](data, metadata_only=True)
        return [(f, NATIVE['decode_native_frame'](data, f)) for f in shape['frames']]

    @lru_cache(maxsize=None)
    def read_art(path):
        return decode(read(path))

    main_manifest = HERE/'shared-head-body-stock-v1/manifest.json'
    candidate = {}
    for resource in IO['read'](main_manifest)['items']:
        path = resource['nativePath']
        if IO['digest'](read(path)) != resource['sourceSha256']:
            raise ValueError(f'Before/after comparison needs the unmodified shared path {path}')
        art = (ROOT/resource['file']).read_bytes()
        if IO['digest'](art) != resource['sha256']:
            raise ValueError(f'The comparison candidate differs for {path}')
        parent = Path(path)
        candidate[parent.parent.name, parent.stem.rsplit('_',1)[1]] = decode(art)

    depth = ROLE['parse_ini'](read('object/player/player_z.ini'))
    users = declare_roles(client, active, read, ROLE['native_labels'](read('Client.exe')))
    figures, evidence = {}, {}
    for role, (mode, settings, targets) in users.items():
        pictures, proof = compare(role, settings, targets, depth, read_art, candidate)
        figures[role] = pictures
        evidence[role] = {'profileKind': mode, 'sharedParts': sorted(targets), **proof}
    if index_hash != IO['digest']((client/'data/object.idx').read_bytes()):
        raise ValueError('Client index changed during read-only review')
    output = ROOT/'.artifacts/native-shared-head-body-review'
    output.mkdir(parents=True,exist_ok=True)
    priority = (20,7,6,8,12)
    rest = tuple(role for role in users if role not in priority)
    assigned = [priority[:4], (12,*rest[:3]), rest[3:7], rest[7:11], rest[11:]]
    for i, page in enumerate(assigned,1):
        if page:
            PROOF['contact']([(role, figures[role]) for role in page], output/f'review-{i}.png')
    frames = [f for role in evidence.values() for f in role['frames']]
    report = {'activeIndexSha256':index_hash,'activePackageSha256':IO['digest'](package),
              'snapshotManifest': IO['record'](main_manifest),
              'testedRoleCount':len(users),'totalPositions':len(frames),
              'changedCompositeAlphaPositions':0,'changesOutsideHeadOrBodyWindow':0,
              'maximumChangedColorPositions':max(f['changedColorPositions'] for f in frames),
              'roleProofs':evidence,'nativeRuntimeVerified':False,'userVisualAccepted':False}
    IO['json_write'](output/'current-composition-readback.json',report,False)
    print(f'{len(users)} effective roles, {len(frames)} composed positions, exact original opacity throughout.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root',type=Path,required=True)
    review(parser.parse_args().client_root.resolve(strict=True))
