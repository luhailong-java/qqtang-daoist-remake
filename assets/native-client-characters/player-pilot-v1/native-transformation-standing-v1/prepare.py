
"""Bind the confirmed standing poses of three temporary transformation avatars."""

import argparse
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CART = runpy.run_path(str(ROOT / 'assets/maps/spring-native-final-carts-break-v1/prepare.py'))
FIT, PROP, MAP, UTIL, CODEC, READER, STOCK, key = (
    CART[name] for name in ('FIT', 'PROP', 'MAP', 'UTIL', 'CODEC', 'READER', 'ORIGINAL', 'key')
)
package, digest, record, read, write, write_png, write_json = (
    UTIL[name] for name in ('package', 'digest', 'record', 'read', 'write', 'write_png', 'write_json')
)
ROOT_ART = ROOT / 'assets/characters/motion-generated/transformations'
PRIOR_SOURCE = ROOT_ART / 'native-body-direction-evidence.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
FORMAT = b'../object/body/body'
FORM = {
    54: (15401, HERE / 'crab-standing-master.png', ('front',), 114),
    41: (14101, ROOT_ART / 'avatar-41-qingyu-cloud-duck/idle-four-directions-v1.png',
         ('right', 'back', 'left', 'front'), 104),
    55: (15501, ROOT_ART / 'avatar-55-jade-stone-axe-child/idle-four-directions-v2.png',
         ('right', 'back', 'left', 'front'), 115),
}
ART_CELLS = {'back': (0, 0), 'right': (1, 0), 'front': (0, 1), 'left': (1, 1)}
GLOSSARY = {'right': 'screen-right profile', 'back': 'rear view', 'left': 'screen-left profile', 'front': 'front view'}


def consumers(client):
    historical = {row['avatarRoleId']: row for row in read(PRIOR_SOURCE)['resources']}
    ids = {body: role for role, (body, _, _, _) in FORM.items()}
    by_role = {role: [] for role in FORM}
    source_paths = {}
    with ZipFile(UTIL['ARCHIVE']) as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        if FORMAT not in exe:
            raise ValueError('The fixed client no longer refers to the expected body path prefix')
        for n in archive.namelist():
            if not re.fullmatch(re.escape(PREFIX) + r'object/player/Player\d+\.ini', n, flags=re.I):
                continue
            ini = archive.read(n)
            consumers_here = {int(body) for body in re.findall(rb'(?m)^\s*body\s*=\s*(\d+)\s*$', ini)}
            for body in set(ids) & consumers_here:
                by_role[ids[body]].append(n)
        for role, (body, _, _, scene) in FORM.items():
            info = historical[role]
            file = info['nativePlayerIni']['source']['archiveEntry']
            ini = archive.read(file)
            if by_role[role] != [file] or digest(ini) != info['nativePlayerIni']['source']['sha256']:
                raise ValueError(f'The native transformation body consumer changed: {role}')
            sections = tuple(re.findall(rb'(?m)^\[(stand|walk)\]\s*\n\s*body\s*=\s*(\d+)\s*\n\s*leg\s*=\s*(\d+)',
                                        ini.replace(b'\r', b'')))
            expected = tuple((state, str(body).encode(), b'1') for state in (b'stand', b'walk'))
            if sections != expected:
                raise ValueError(f'The role does not bind the confirmed stand/body pair: {role}')
            verify_path = file.removeprefix(PREFIX)
            if client and (client / verify_path).read_bytes() != ini:
                raise ValueError(f'The target client uses a different Player{role} registration')
            source_paths[role] = {'playerIni': verify_path, 'iniSha256': digest(ini), 'bodyId': body,
                                  'legacyLegValue': 1, 'neighborWalkPath': next(row['path'] for row in info['actions']
                                                                             if row['action'] == 'walk'),
                                  'sceneObjectId': scene}
        if client and (client / 'Client.exe').read_bytes() != exe:
            raise ValueError('The target client does not match the fixed executable')
    return source_paths, historical, {'clientSha256': digest(exe), 'bodyPathStem': FORMAT.decode('ascii')}


def art_regions(source, order):
    receipt = source.with_suffix('.png.generation.json')
    art = record(source)
    if read(receipt)['sha256'] != art['sha256']:
        raise ValueError(f'Original pose artwork no longer matches its record: {source}')
    with Image.open(source) as master:
        alpha = master.getchannel('A')
        if master.mode != 'RGBA' or alpha.getextrema()[0] != 0:
            raise ValueError(f'Expected an original matte in {source}')
        if len(order) == 1:
            regions = [master.getbbox()]
        else:
            w, h = master.width // 2, master.height // 2
            lines = [alpha.crop(box) for box in ((w-1,0,w+1,master.height),(0,h-1,master.width,h+1))]
            if any(b.getextrema()[1] >= 8 for b in lines):
                raise ValueError(f'Orientation cells touch the central crop: {source}')
            regions = [(x*w,y*h,(x+1)*w,(y+1)*h) for x,y in (ART_CELLS[v] for v in order)]
    return regions, {'source': art, 'generation': record(receipt)}



def register_pose(source, bounds, reference, torso_width=None):
    if torso_width is None:
        picture, trace = FIT['authored_window'](
            (source, bounds), reference, additional_radii=(12,16,20,25,32,-12,-16,-20)
        )
    else:
        with Image.open(source) as master:
            cell = master.crop(bounds)
            visible = FIT['visible_alpha'](cell).getbbox()
            paint = cell.crop(visible).convert('RGBa')
        width, height = reference.size
        w, h = paint.size
        border = round(w * (1 - torso_width) / 2)
        center = w - 2 * border
        scale = 4
        native_center = round(scale * height * center / h)
        left = (scale * width - native_center) // 2
        right = left + native_center
        left_regions = ((0, border, 0, left), (border, border + center, left, right),
                        (border + center, w, right, scale * width))
        mesh = [((px0, 0, px1, scale * height), (x0, 0, x0, h, x1, h, x1, 0))
                for x0, x1, px0, px1 in left_regions]
        canvas = paint.transform((scale * width, scale * height), Image.Transform.MESH, mesh,
                                 Image.Resampling.BICUBIC)
        picture = canvas.resize(reference.size, Image.Resampling.LANCZOS).convert('RGBA')
        trace = {'source': record(source), 'sourceRegion': bounds, 'cropInRegion': visible,
                 'targetXYWH': [0, 0, width, height],
                 'projection': 'maintain chest and face aspect, fit side weapon spans to the frame width',
                 'sourceToSupersampleSegmentsX': left_regions}

    target = MAP['coverage'](reference.getchannel('A'))[0]['box']
    actual = MAP['coverage'](picture.getchannel('A').point(CART['ALPHA_LUT']))[0]['box']
    shift = target[3] - actual[3]
    if abs(shift) > 1:
        raise ValueError('Standing artwork does not reach the native ground edge')
    if shift:
        aligned = Image.new('RGBA', picture.size)
        aligned.paste(picture, (0, shift))
        picture = aligned
    trace['footRegistrationShiftY'] = shift
    return picture, trace


def build(check, client):
    registrations, historical, selector = consumers(client)
    pkg, _, pinned = package(STOCK)
    entries = {key(row['path']): row for row in pinned}
    board = Image.new('RGBA', (600, 405), '#2d443a')
    labels = ImageDraw.Draw(board)
    items, contracts, evidence = [], [], []
    for line, (role, (body, source, directions, _)) in enumerate(FORM.items()):
        native = f'object/body/body{body}_stand.img'
        if client and (client / native).exists():
            raise ValueError(f'A loose asset would mask the packed transformation frame: {native}')
        pinned_source = next(entry for entry in historical[role]['actions'] if entry['action'] == 'stand')
        row = entries[native]
        raw, compressed = READER.unpack_resource(pkg, row)
        if (row, compressed, raw[:40].hex()) != (pinned_source['index'], pinned_source['compressedSha256'],
                                                    pinned_source['headerHex']):
            raise ValueError(f'The standing asset differs from the previously fixed native entry: {role}')
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (tuple(metadata['declaredCanvas']), metadata['frameCount'], metadata['directions']) != (
                (100, 100), len(directions), len(directions)):
            raise ValueError(f'Unexpected body window or direction count: {role}')
        regions, figure = art_regions(source, directions)
        pictures, frames, artwork = {}, [], []
        for native_frame, bounds, facing in zip(metadata['frames'], regions, directions, strict=True):
            if native_frame['pixelMode'] != 3 or native_frame['empty']:
                raise ValueError(f'Expected a visible original body slot: {role}')
            n = native_frame['index']
            reference = CODEC['decode_native_frame'](raw, native_frame)
            center_width = {'back': .26, 'front': .33}.get(facing) if role == 55 else None
            owned, fit = register_pose(source, bounds, reference, center_width)
            pictures[n] = owned
            artwork.append((reference, {**fit, 'facing': GLOSSARY[facing]}))
        filled, _, render = CODEC['replace_frames'](raw, pictures)
        previous = 0
        checks = []
        for (frame, pixels), original_frame, (before, fit) in zip(render, metadata['frames'], artwork, strict=True):
            n, start = frame['index'], frame['pixelDataOffset']
            if (filled[previous:start] != raw[previous:start]
                    or frame['frameOffset'] != original_frame['frameOffset'] or pixels.size != before.size):
                raise ValueError(f'Native role anchor or nonpixel content changed: {role}/{n}')
            previous = start + frame['pixelByteLength']
            original_matte = MAP['coverage'](before.getchannel('A'))
            native_matte = MAP['coverage'](pixels.getchannel('A'))
            edge, area = CART['alpha_error'](original_matte, pixels.getchannel('A'))
            if (edge > 1 or area > .12 or pixels.tobytes() == before.tobytes()
                    or native_matte[0]['box'][3] != original_matte[0]['box'][3]):
                raise ValueError(f'Predicted body matte or original art did not decode: {role}/{n}')
            pose = write_png(HERE / str(role) / f'stand-{n:02d}.png', pixels, check)
            frames.append({'index': n, **pose})
            dx, dy = frame['frameOffset']
            checks.append({'index': n, 'frameOffset': frame['frameOffset'],
                           'nativeSize': pixels.size, 'frame': pose, 'windowStock': original_matte,
                           'windowReadback': native_matte, 'bodyGroundWorldY': dy + native_matte[0]['box'][3],
                           'edgeDeltaMax': edge, 'areaDeltaMax': area, **fit})
            x, y = n * 150, line * 135
            board.alpha_composite(pixels, (x + 25 + dx, y + 15 + dy))
            labels.text((x + 8, y + 5), f'{role} / {fit["facing"]}', fill='#f3dfb7')
        if len(filled) != len(raw) or filled[previous:] != raw[previous:] or len({f['sha256'] for f in frames}) != len(frames):
            raise ValueError(f'Unexpected trailer or repeated standing pose: {role}')
        scope = {'nativePath': row['path'].replace('\\','/'), 'sourceSha256': digest(raw),
                 'sourcePacked': True, 'sourceLoose': False}
        path = write(HERE / str(role) / Path(native).name, filled, check)
        items.append({**scope, **path, 'frames': frames})
        contracts.append({**scope, 'sourcePackageEntry': row, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        evidence.append({'role': role, 'matteThresholds': [8,32], 'nativePath': scope['nativePath'],
                         'registration': registrations[role], 'artistSource': figure, 'frames': checks,
                         'visualDirectionProof': 'fixed native stand pixels observed by slot; independent owned matching views'})
    contact = write_png(HERE / 'native-contact.png', board, check)
    art = write_json(HERE / 'art-evidence.json', {'schemaVersion':1,'roles':evidence, 'historicalSource':record(PRIOR_SOURCE),
                     'clientPathEvidence':selector, 'contact':contact}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1,'evidence':art,'items':items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('temporary-standing-fixture-v1','temporary-standing-live-v1'),
                        default='temporary-standing-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} temporary standing bodies and {sum(len(item['frames']) for item in items)} poses.")


if __name__ == '__main__':
    main()
