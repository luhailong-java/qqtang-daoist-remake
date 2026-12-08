"""Build Sun Er Niang's stand and walk artwork for the native Role14."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import runpy
from struct import unpack_from
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
DIAO = runpy.run_path(str(HERE.parent / 'classics-diao-chan-native-locomotion-v1/prepare.py'))
ART = runpy.run_path(str(HERE / 'paint.py'))
IO, FIT, NATIVE, READER, GUAN, WALK = (DIAO[name] for name in ('IO', 'FIT', 'NATIVE', 'READER', 'GUAN', 'WALK'))
ROOT, ORIGINAL, PRISTINE, PREFIX = (DIAO[name] for name in ('ROOT', 'ORIGINAL', 'PRISTINE', 'PREFIX'))
ACTIONS, DIRECTIONS, PARTS = (DIAO[name] for name in ('ACTIONS', 'DIRECTIONS', 'PARTS'))
SHARED = {'head': '1', 'body': '1', 'foot': '2'}


@dataclass(frozen=True)
class Motion:
    directory: Path
    slug: str
    role: int
    role_hash: str
    private: dict
    painter: object
    purpose: str
    active_cfg_hash: str | None = None

    @property
    def master(self):
        return ROOT / 'assets/characters/classics-masters-v1' / self.slug / 'master.json'

    @property
    def bindings(self):
        return self.private | SHARED

    def native_path(self, action, part):
        return f'object/{part}/{part}{self.bindings[part]}_{action}.img'


SUN_ER_NIANG = Motion(HERE, 'sun-er-niang', 14, '9d3c646643c972657e37c4509975d192671d7369c9c2b71d9264c45be0fa74bf',
                      dict.fromkeys(PARTS, '11401'), ART['draw'], __doc__)


def registration(motion, client):
    role_path = f'object/player/player{motion.role}.ini'
    compiled_path = role_path.removesuffix('.ini') + '.cfg'
    with ZipFile(PRISTINE) as archive:
        names = {name.casefold() for name in archive.namelist()}
        profiles = [name for name in archive.namelist() if GUAN['INI_RE'].fullmatch(name)]
        role = archive.read(PREFIX + role_path)
        ini = GUAN['ini'](role)
        if IO['digest'](role) != motion.role_hash or any(dict(ini[action]) != motion.bindings for action in ACTIONS):
            raise ValueError(f'Role{motion.role} no longer selects the verified stand and walk banks')
        for profile in profiles:
            if profile != PREFIX + role_path:
                other = GUAN['ini'](archive.read(profile))
                if any(other.get(action, part, fallback='0') == ident
                       for action in ACTIONS for part, ident in motion.private.items()):
                    raise ValueError(f'Role{motion.role} shares a private layer with {profile}')
        for path in (motion.native_path(action, part) for action in ACTIONS for part in motion.private):
            if (PREFIX + path).casefold() in names or client and (client / path).exists():
                raise ValueError(f'Another native file shadows the fixed registration for {path}')
        if (PREFIX + compiled_path).casefold() in names:
            raise ValueError(f'A compiled source key shadows the native text route: {compiled_path}')
        authorities = {path: archive.read(PREFIX + path)
                       for path in (role_path, 'Client.exe', 'object/player/player_z.ini', 'object/player/player_z.cfg')}
        if client and any((client / path).read_bytes() != data for path, data in authorities.items()):
            raise ValueError('Live client differs from the captured role or renderer configuration')
        if client:
            compiled = client / compiled_path
            if motion.active_cfg_hash:
                check_compiled_role(compiled, motion)
            elif compiled.exists():
                raise ValueError(f'An unverified compiled file shadows the native text route: {compiled_path}')
    depth = GUAN['ini'](authorities['object/player/player_z.ini'])
    z_order = {action: [sorted(motion.bindings, key=lambda part: depth.getint(action, f'{part}_z_{facing}'))
                        for facing in DIRECTIONS] for action in ACTIONS}
    reference = IO['read'](motion.master)['packagedMaster']
    if IO['record'](ROOT / reference['file']) != reference:
        raise ValueError(f'Project master bytes changed for {motion.slug}')
    evidence = {'roleId': motion.role, 'partRegistry': motion.bindings, 'profileCount': len(profiles), 'zOrder': z_order,
                'sourceHashes': {path: IO['digest'](data) for path, data in authorities.items()},
                'projectArt': [IO['record'](motion.master), reference, IO['record'](motion.directory / 'paint.py')]}
    if motion.active_cfg_hash:
        evidence['activeRoleCfg'] = {'nativePath': compiled_path, 'sha256': motion.active_cfg_hash,
                                     'actions': list(ACTIONS), 'sameLayerIdsAsFixedIni': True}
    return evidence


def check_compiled_role(path, motion):
    binary = path.read_bytes()
    if len(binary) != 532 or IO['digest'](binary) != motion.active_cfg_hash:
        raise ValueError(f'The verified compiled player profile changed: {path.name}')
    rows = {'cap': 0, 'head': 4, 'hair': 5, 'face': 6, 'body': 12, 'cloth': 13, 'leg': 17, 'foot': 18}
    for part, row in rows.items():
        expected = (int(motion.bindings.get(part, 0)),) * len(ACTIONS)
        if unpack_from('<2I', binary, 28 * row) != expected:
            raise ValueError(f'Compiled {part} differs from the pinned stand and walk registration')


def fit(motion, part, direction, phase, frame, source):
    painted = motion.painter(part, direction, phase)
    cropped = painted.crop(painted.getchannel('A').getbbox())
    left, top, right, bottom = frame['alpha']['8']['bounds']
    tile = Image.new('RGBA', tuple(frame['size']))
    scaled = cropped.convert('RGBa').resize((right-left, bottom-top), Image.Resampling.LANCZOS).convert('RGBA')
    tile.paste(scaled, (left, top))
    registered = WALK['budget_alpha'](tile, source)
    softened = DIAO['XIAO']['polish_edge'](registered, tile, fade=True)
    if part == 'cap':
        edge = tile.getchannel('A').filter(ImageFilter.MaxFilter(3))
        softened.putalpha(ImageChops.multiply(softened.getchannel('A'), edge))
    return softened


def draw_resource(motion, action, part, raw, geometry):
    metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    slots = metadata['frames']
    if ((metadata['directions'], metadata['declaredCanvas'], len(slots)) != (4, [100, 100], ACTIONS[action])
            or any(slot['empty'] or slot['pixelMode'] != 3 for slot in slots)):
        raise ValueError(f'Unexpected frame bank for {action}/{part}')
    originals = [NATIVE['decode_native_frame'](raw, slot) for slot in slots]
    aliases = GUAN['alias_groups'](slots)
    span = ACTIONS[action] // 4
    mirrors = {}
    for right in range(span):
        left = right + 2 * span
        if originals[left].size == originals[right].size and ImageOps.mirror(originals[right]).tobytes() == originals[left].tobytes():
            mirrors[left] = right
    drawings, used = {}, set()
    for index in sorted(set(aliases)):
        facing, phase = divmod(index, span)
        direction = DIRECTIONS[facing]
        frame = geometry['frames'][index]
        painted = (ImageOps.mirror(drawings[aliases[mirrors[index]]]) if index in mirrors
                   else fit(motion, part, direction, phase, frame, originals[index]))
        drawings[index], _ = DIAO['XIAO']['separate_aliases'](painted, used, part, direction, phase, frame)
    native, decoded = IO['encode'](geometry, {index: drawings[leader] for index, leader in enumerate(aliases)})
    packaged, _ = NATIVE['inspect_native'](native, metadata_only=True)
    if (GUAN['alias_groups'](packaged['frames']) != aliases
            or any(slot['encodedPixelSha256'] == now['encodedPixelSha256']
                   for slot, now in zip(slots, packaged['frames'], strict=True))
            or any(ImageOps.mirror(decoded[right]).tobytes() != decoded[left].tobytes() for left, right in mirrors.items())):
        raise ValueError(f'Authored framing, source cels or source mirror contract differed for {action}/{part}')
    return native, metadata, list(zip(packaged['frames'], decoded, strict=True))


def proof_image(registered, clips, output, check, technical=False):
    board = Image.new('RGBA', (756, 528), '#273a32')
    labels = ImageDraw.Draw(board)
    for facing, direction in enumerate(DIRECTIONS):
        for column in range(7):
            action = 'walk' if column else 'stand'
            index = 6*facing + column - 1 if column else facing
            tile = Image.new('RGBA', (100, 100))
            for part in registered['zOrder'][action][facing]:
                if part in SHARED and not technical:
                    continue
                slot, picture = clips[action, part][index]
                tile.alpha_composite(picture, tuple(slot['frameOffset']))
            x, y = 108 * column, 132 * facing
            board.alpha_composite(tile.crop((19, 17, 83, 89)).resize((102, 113), Image.Resampling.NEAREST), (x+3, y+2))
            labels.text((x+9, y+116), f'{direction} {action} {max(0, column-1)}', fill='#f6dec0')
    return IO['png_write'](output, board, check)


def build(motion, base, client, check, technical):
    registered = registration(motion, client)
    shape = IO['capture'](motion.native_path(action, part) for action in ACTIONS for part in motion.private)['resources']
    stock, _, stock_rows = FIT['package'](ORIGINAL)
    package, index, active_rows = FIT['package'](base)
    fixed, active = (GUAN['record_index'](rows) for rows in (stock_rows, active_rows))
    clips, items, sources = {}, [], []
    for action in ACTIONS:
        for part in motion.bindings:
            path = motion.native_path(action, part)
            raw, stream = READER.unpack_resource(package, active[path])
            if part in SHARED:
                metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
                clips[action, part] = [(slot, NATIVE['decode_native_frame'](raw, slot)) for slot in metadata['frames']]
                continue
            if READER.unpack_resource(stock, fixed[path]) != (raw, stream) or fixed[path] != active[path]:
                raise ValueError(f'Another pack already replaced the original private layer at {path}')
            new, metadata, frames = draw_resource(motion, action, part, raw, shape[path])
            clips[action, part] = frames
            directory = motion.directory / action / part
            previews = [{'index': slot['index'], **IO['png_write'](directory / f'{slot["index"]:02}.png', picture, check)}
                        for slot, picture in frames]
            record = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
            items.append({**record, **IO['write'](directory / Path(path).name, new, check), 'frames': previews})
            sources.append({**record, 'sourcePackageEntry': active[path], 'sourceCompressedSha256': stream, 'metadata': metadata})
    registered['preview'] = proof_image(registered, clips, motion.directory / 'native-contact.png', check)
    if technical:
        proof_image(registered, clips, ROOT / '.artifacts/online-art-20261206' / f'{motion.slug}-shared-composite.png',
                    False, technical=True)
    route = IO['json_write'](motion.directory / 'routing-evidence.json', registered, check)
    bank = 'stock' if base == ORIGINAL else 'live'
    folder = motion.directory / f'{motion.slug}-{bank}-v1'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    manifest = folder / 'manifest.json'
    checked_source = IO['json_write'](folder / 'source-contract.json', contract, check)
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': motion.purpose, 'sourceContract': checked_source,
                               'routing': route, 'items': items}, check)
    return manifest, contract


def main(motion=SUN_ER_NIANG):
    cli = argparse.ArgumentParser(description=motion.purpose)
    cli.add_argument('--base-data', type=Path, default=ORIGINAL)
    cli.add_argument('--client-root', type=Path)
    cli.add_argument('--technical-preview', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(motion, base, args.client_root, args.check, args.technical_preview)
    if args.fixture:
        FIT['UTIL']['fixture'](base, manifest, contract, args.check)
    paths = len(motion.private) * len(ACTIONS)
    positions = len(motion.private) * sum(ACTIONS.values())
    print(f'Role{motion.role}: {paths} native layers and {positions} occupied stand and walk positions.')


if __name__ == '__main__':
    main()
