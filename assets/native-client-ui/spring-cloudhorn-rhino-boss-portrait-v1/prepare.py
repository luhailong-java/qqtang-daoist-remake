"""Replace the native 55 px boss portrait with the already owned cloudhorn rhino art."""

import argparse
from hashlib import file_digest
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
NATIVE = IO['NATIVE']
READER = NATIVE['reader']
PORTRAIT_PROOF = runpy.run_path(str(ROOT / 'scripts/build-native-classics-portraits.py'))
PARSER = PORTRAIT_PROOF['PARSER']
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
TARGET = 'object/ui/room/char/icon_85.img'
BOSS_WIDGET = 'res/uiRes/uiGame.pyc'
SOURCE_SHA = 'eeff77d617877ff4a181bb89254559c9034a12fe46447ffa227af169ffb06226'
ACTIVE_BEFORE_SHA = '76882d6a3112fbf3a83e3d28e9284944f9bc3f8bf8b84fd82ca19d5db2b862eb'
ACTIVE_BEFORE = HERE.parent / 'login-v1/patch' / TARGET
MONSTER = ROOT / 'assets/creatures/spring-cloudhorn-rhino-states-v1/manifest.json'
LINK = ROOT / 'assets/creatures/spring-native-cloudhorn-rhino-role85-v1/imageid-evidence.json'
SEMANTICS = HERE.parent / 'room-extra-reference/extra-icon-source-semantics.json'
STOCK_CONTRACT = HERE / 'source-contract.json'
INTERIOR = (5, 4, 50, 51)
ART_CROP = (83, 66, 319, 303)
PORTRAIT_PASTE = (6, 5)
PORTRAIT_SIZE = (43, 44)
EXPECTED_GEOMETRY = (65536, 1, 1, [55, 55], [0, 0], 55, 55, 3, 9143)


def resolve_packed(index, package):
    entries = READER.parse_index(index, len(package))['entries']
    entry, = [item for item in entries if item['path'].replace('\\', '/').casefold() == TARGET]
    aliases = [item['path'] for item in entries if item['packageOffset'] == entry['packageOffset']]
    if len(aliases) != 1:
        raise ValueError('The numeric boss portrait unexpectedly shares its packed payload')
    return READER.unpack_resource(package, entry)[0], entry['packageOffset']


def only_frame(raw):
    meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    frame, = meta['frames']
    actual = (meta['version'], meta['directions'], meta['frameCount'], meta['declaredCanvas'],
              frame['frameOffset'], frame['width'], frame['height'], frame['pixelMode'], len(raw))
    if actual != EXPECTED_GEOMETRY or frame['empty']:
        raise ValueError('Boss portrait changed its DIMG framing or pixel mode')
    return frame


def capture_portrait_route(archive):
    modules = [member for member in archive.namelist()
               if member.startswith(PREFIX) and member.casefold().endswith('.pyc')]
    trees = {member: PARSER.decode(archive.read(member))[0] for member in modules}
    dynamic, literals = [], []
    for member, tree in sorted(trees.items()):
        for scope in PARSER.collect(tree):
            texts = [item.get('text') or '' for item in scope['constants'] if item['type'] == 'bytes']
            if any('icon_85.img' in string.casefold() for string in texts):
                literals.append({'module': member, 'scope': scope['scope']})
            for formatter in (string for string in texts if 'object/ui/room/char/icon_%' in string.casefold()):
                dynamic.append({'module': member, 'scope': scope['scope'], 'formatter': formatter,
                                'bytecodeSha256': scope['bytecodeSha256']})
    numeric = [row for row in dynamic if row['formatter'].endswith('icon_%d.img')]
    if literals or len(numeric) != 1 or not numeric[0]['scope'].endswith('.ui_InitPVEBoss'):
        raise ValueError('Unexpected direct or numeric portrait consumer in the pinned UI modules')
    route = numeric[0]
    game = trees[PREFIX + BOSS_WIDGET]
    node, = [item for item in game['consts'] if isinstance(item, dict)
             and PARSER.text_value(item['name'])[0] == 'ui_InitPVEBoss']
    body = node['bytecode']
    sites = ((187, 116, 'name', 'Win_SetImg'), (193, 100, 'const', '.BossPortrait'),
             (197, 100, 'const', 'object/ui/room/char/icon_%d.img'), (207, 105, 'name', 'm_iImageID'))
    for offset, opcode, kind, value in sites:
        arg = int.from_bytes(body[offset + 1:offset + 3], 'little')
        table = node['names'] if kind == 'name' else node['consts']
        if body[offset] != opcode or PARSER.text_value(table[arg])[0] != value:
            raise ValueError(f'Unexpected boss formatter bytecode at {offset}')
    if body[210:214] != bytes((22, 131, 2, 0)) or IO['digest'](body) != route['bytecodeSha256']:
        raise ValueError('Boss formatter result no longer feeds Win_SetImg')
    game_aliases = PORTRAIT_PROOF['literal_stores'](game)['g_RoleNameList']['value']
    room = trees[PREFIX + 'res/uiRes/uiRoom.pyc']
    room_aliases = [item for group in PORTRAIT_PROOF['literal_stores'](room)['RoleNameList']['value'] for item in group]
    if '85' in game_aliases or '85' in room_aliases or len(dynamic) != 3:
        raise ValueError('Another checked portrait selector may use the numeric slot')
    return {'staticModuleCount': len(modules), 'numericConsumer': route,
            'sourceModuleSha256': IO['digest'](archive.read(PREFIX + BOSS_WIDGET)),
            'constantAndAttributeOffsets': {value: offset for offset, _, _, value in sites},
            'formatAndCallOffset': 210, 'otherExactLiteralConsumers': literals,
            'otherRoomSelectors': [row for row in dynamic if row not in numeric],
            'rosterAliasIncludes85': False, 'stockPortraitPayloadAliases': 1}


def capture():
    with ARCHIVE.open('rb') as source:
        if file_digest(source, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Unexpected pinned release archive')
    contract = IO['capture']([TARGET])
    with ZipFile(ARCHIVE) as archive:
        index = archive.read(PREFIX + 'data/object.idx')
        package = archive.read(PREFIX + 'data/object.pkg')
        stock, offset = resolve_packed(index, package)
        if (IO['digest'](index) != contract['sourceIndexSha256']
                or IO['digest'](package) != contract['sourcePackageSha256']
                or PREFIX + TARGET in archive.namelist()
                or SOURCE_SHA != IO['digest'](stock)):
            raise ValueError('Unexpected source release DIMG or loose shadow')
        route = capture_portrait_route(archive)
        native_literal_matches = []
        native_members = [name for name in archive.namelist() if name.startswith(PREFIX)
                          and name.casefold().endswith(('.exe', '.dll'))]
        for name in native_members:
            raw = archive.read(name).lower()
            if b'icon_85.img' in raw or 'icon_85.img'.encode('utf-16-le') in raw:
                native_literal_matches.append(name)
        route['scannedNativeBinaries'] = len(native_members)
        route['nativeExactLiteralMatches'] = native_literal_matches
        if native_literal_matches:
            raise ValueError('A native executable also refers literally to the numeric icon')
        npc = next(item for item in IO['read'](LINK)['targetSources'] if item['npcId'] == 30014)
        map_dat = archive.read(PREFIX + f'config/battlefield_map{npc["mapId"]}.dat')
        if npc['imageId'] != 85 or IO['digest'](map_dat) != npc['sourceDatSha256']:
            raise ValueError('The previously decoded Boss ImageID input changed')
    only_frame(stock)
    return {**contract, 'sourceArchiveSha256': ARCHIVE_SHA, 'originalPackageOffset': offset,
            'route': route, 'priorRouteAudit': IO['record'](SEMANTICS), 'imageIdEvidence': IO['record'](LINK),
            'resolvedBossRow': {'mapId': 1606, 'npcId': 30014, 'imageId': 85, 'isBoss': True, 'matchingRows': 1},
            'stockImageSource': {'nativePath': TARGET, 'sha256': SOURCE_SHA},
            'approvedActiveBefore': IO['record'](ACTIVE_BEFORE)}


def accepted_base(contract, client_root):
    base = ACTIVE_BEFORE.read_bytes()
    if IO['digest'](base) != ACTIVE_BEFORE_SHA or IO['record'](ACTIVE_BEFORE) != contract['approvedActiveBefore']:
        raise ValueError('The approved predecessor portrait changed')
    frame = only_frame(base)
    if IO['framing'](base, [frame]) != contract['resources'][TARGET]['framing']:
        raise ValueError('The approved predecessor did not preserve the native envelope')
    if client_root:
        active, _ = resolve_packed((client_root / 'data/object.idx').read_bytes(),
                                   (client_root / 'data/object.pkg').read_bytes())
        if (client_root / TARGET).exists() or active != base:
            raise ValueError('Active portrait differs from the expected packed predecessor')
    return NATIVE['decode_native_frame'](base, frame)


def owned_portrait(base):
    manifest = IO['read'](MONSTER)
    pose, = [item for item in manifest['frames'] if item['state'] == 'stand']
    art = ROOT / pose['file']
    if manifest['catalogEntityId'] != 30014 or IO['record'](art)['sha256'] != pose['sha256']:
        raise ValueError('The accepted rhino standing art changed')
    bust = IO['load_image'](art).crop(ART_CROP)
    alpha = bust.getchannel('A')
    fade_start = 205
    for y in range(fade_start, bust.height):
        opacity = (bust.height - 1 - y) / (bust.height - 1 - fade_start)
        mask = alpha.crop((0, y, bust.width, y + 1)).point(lambda value: round(value * opacity))
        alpha.paste(mask, (0, y))
    bust.putalpha(alpha)
    bust = bust.convert('RGBa').resize(PORTRAIT_SIZE, Image.Resampling.LANCZOS).convert('RGBA')
    sharp = bust.convert('RGB').filter(ImageFilter.UnsharpMask(radius=.65, percent=82, threshold=3)).convert('RGBA')
    sharp.putalpha(bust.getchannel('A'))
    if sharp.getchannel('A').getbbox() is None or IO['alpha'](sharp, 128)['visiblePixels'] < 800:
        raise ValueError('The 55 px portrait silhouette lost readability')
    portrait = base.copy()
    background = base.getpixel((6, 6))
    if background != (32, 76, 65, 255):
        raise ValueError('Unexpected authored frame background')
    portrait.paste(background, INTERIOR)
    portrait.alpha_composite(sharp, PORTRAIT_PASTE)
    portrait.putalpha(base.getchannel('A'))
    return portrait, IO['record'](art)


def validate_raster(base, decoded):
    if decoded.getchannel('A').tobytes() != base.getchannel('A').tobytes():
        raise ValueError('The numeric portrait transparency changed')
    left, top, right, bottom = INTERIOR
    changed = 0
    for y in range(55):
        for x in range(55):
            if base.getpixel((x, y)) != decoded.getpixel((x, y)):
                if not (left <= x < right and top <= y < bottom):
                    raise ValueError('Candidate altered the approved outer frame')
                changed += 1
    if changed < 700:
        raise ValueError('Expected a fully authored portrait replacement')
    return changed


def review(before, after):
    board = Image.new('RGBA', (244, 222), '#263b34')
    draw = ImageDraw.Draw(board)
    for index, (label, portrait) in enumerate((('Previous', before), ('Cloudhorn rhino', after))):
        x = index * 122
        draw.text((x + 8, 7), label, fill='#f8e9ce')
        board.alpha_composite(portrait, (x + 34, 27))
        board.alpha_composite(portrait.resize((110, 110), Image.Resampling.NEAREST), (x + 6, 99))
    return board.convert('RGB')


def build(contract, client_root, check):
    before = accepted_base(contract, client_root)
    pixels, original = owned_portrait(before)
    stock_contract = contract['resources'][TARGET]
    native, (decoded,) = IO['encode'](stock_contract, {0: pixels})
    only_frame(native)
    changed = validate_raster(before, decoded)
    frame = IO['png_write'](HERE / 'decoded/icon_85-00.png', decoded, check)
    out = IO['write'](HERE / 'patch' / TARGET, native, check)
    preview = IO['png_write'](HERE / 'portrait-review.png', review(before, decoded), check)
    item = {'nativePath': TARGET, 'sourceSha256': SOURCE_SHA, 'activeBeforeSha256': ACTIVE_BEFORE_SHA, **out,
            'frames': [{'index': 0, **frame}], 'changedPixelsInsideFrame': changed, 'originalStandingArt': original}
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'mapId': 1606, 'npcId': 30014, 'imageId': 85,
                    'items': [item], 'sourceContract': IO['record'](STOCK_CONTRACT), 'preview': preview,
                    'nativeRuntimeVerified': False}, check)
    print(f'Verified original Boss icon 85, 55×55, one frame, alpha and outside pixels preserved, {changed} interior changes.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-active-before', type=Path)
    args = parser.parse_args()
    if args.verify_source or not args.check:
        registration = capture()
        IO['json_write'](STOCK_CONTRACT, registration, args.check)
    else:
        registration = IO['read'](STOCK_CONTRACT)
    build(registration, args.verify_active_before, args.check)
