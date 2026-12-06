"""Build the ten native chat-room scenery states from authored scenery and tiles."""

import argparse
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
CLIENT_PREFIX = 'QQTang-Local/runtime/client-patched/'
ROOM_MODULE = 'res/uiRes/uiRoom.pyc'
ART_RECEIPT = ROOT / 'assets/maps/spring-native-town-pavilion-statue-v1/installation-receipt.json'
ROOM_CONSTANTS = ROOT / 'assets/native-client-ui/chat-controls-reference/capture-source.py'
ART_REGISTRY = ROOT / 'assets/native-client-ui/spring-native-authored-map-previews-v2/prepare.py'
CODEC = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
SIZE = (491, 426)

# Ground textures, architectural elements and small props are all project-owned
# artwork from the native map series. Object locations define these new scenes.
SCENES = (
    ('玉瓦客栈', 3002, [(3003, (88, 123, 403, 426))], [
        (3019, 246, 151, 206), (3008, 58, 135, 77), (3008, 433, 135, 77),
        (3010, 43, 185, 58), (3010, 447, 185, 58), (3004, 30, 247, 37), (3004, 461, 247, 37),
        (3051, 40, 390, 34), (3051, 450, 390, 34)]),
    ('青篱包铺', 6024, [(9001, (89, 113, 402, 426))], [
        (8009, 245, 143, 118), (8008, 65, 114, 106), (8008, 426, 114, 106),
        (8005, 120, 156, 45), (8005, 371, 156, 45), (6008, 33, 225, 64), (6008, 458, 225, 64),
        (6006, 65, 365, 48), (6006, 425, 365, 48)]),
    ('石庭演武', 11001, [], [
        (11004, 245, 132, 491), (11005, 17, 426, 34), (11006, 474, 426, 34),
        (11007, 245, 426, 421), (3004, 65, 186, 47), (3004, 426, 186, 47),
        (7010, 62, 381, 28), (7010, 429, 381, 28)]),
    ('晴沙小港', 1001, [], [
        (5034, 82, 395, 133), (5009, 429, 372, 88), (5011, 39, 138, 84), (5011, 448, 141, 80),
        (1005, 85, 116, 64), (1009, 378, 119, 64), (5014, 40, 287, 30), (5012, 455, 278, 31),
        (5006, 130, 385, 42), (5018, 354, 411, 51)]),
    ('云轨游园', 13001, [(13051, (84, 120, 407, 426))], [
        (13061, 194, 125, 132), (13062, 338, 125, 130), (13056, 54, 143, 91),
        (13045, 445, 143, 81), (13076, 47, 238, 71), (13077, 443, 238, 71),
        (13058, 41, 381, 59), (13057, 448, 381, 59)]),
    ('朱灯迎春', 3059, [], [
        (3056, 245, 151, 103), (3020, 133, 133, 43), (3020, 358, 133, 43),
        (3007, 60, 145, 77), (3007, 431, 145, 77), (3050, 49, 244, 42), (3050, 442, 244, 42),
        (3010, 60, 398, 53), (3010, 428, 398, 53)]),
    ('春赛球场', 7014, [], [
        (7003, 100, 71, 197), (7004, 388, 71, 198), (7011, 244, 68, 100),
        (7007, 23, 283, 26), (7008, 467, 283, 26), (7010, 34, 400, 28), (7010, 457, 400, 28)]),
    ('花庭春宴', 6001, [(3002, (97, 90, 394, 426)), (14102, (180, 90, 311, 426))], [
        (3019, 244, 145, 204), (3010, 65, 133, 75), (3010, 425, 133, 75),
        (6011, 40, 226, 62), (6011, 451, 226, 62), (6006, 62, 341, 57), (6006, 425, 341, 57),
        (3010, 44, 413, 54), (3010, 447, 413, 54)]),
    ('暖绢茶居', 14101, [(9002, (66, 120, 425, 426))], [
        (9004, 242, 151, 125), (9013, 74, 149, 74), (9006, 417, 149, 103),
        (14122, 36, 231, 42), (14122, 459, 231, 42), (3051, 53, 394, 30), (3051, 440, 394, 30)]),
    ('松风游径', 6023, [(13001, (132, 111, 359, 426))], [
        (3058, 245, 145, 492), (3009, 246, 132, 89), (6015, 79, 166, 57), (6014, 411, 166, 57),
        (6010, 49, 253, 56), (6010, 443, 253, 56), (6008, 74, 375, 62), (6008, 420, 375, 62)]),
)


def sha(data):
    return sha256(data).hexdigest()


def ref(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def export(path, payload, check):
    if check:
        if path.read_bytes() != payload:
            raise ValueError(f'Byte replay differs: {path.relative_to(ROOT)}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(payload)}


def json_bytes(payload):
    return (json.dumps(payload, ensure_ascii=False, indent=2) + '\n').encode()


def png(image):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return stream.getvalue()


def ground(region, tile):
    if tile.width > 120 or tile.height > 120:
        return ImageOps.fit(tile, region, method=Image.Resampling.LANCZOS)
    board = Image.new('RGBA', region)
    for y in range(0, region[1], tile.height):
        for x in range(0, region[0], tile.width):
            board.alpha_composite(tile, (x, y))
    return board


def compose(index, recipe, images):
    _, floor, patches, props = recipe
    board = ground(SIZE, images[floor])
    for ident, (left, top, right, bottom) in patches:
        patch = ground((right - left, bottom - top), images[ident])
        board.alpha_composite(patch, (left, top))
    if index == 3:
        coastline = [(0, 345), (50, 336), (106, 344), (163, 365), (222, 373), (280, 372),
                     (328, 360), (382, 344), (435, 340), (490, 349)]
        mask = Image.new('L', SIZE)
        ImageDraw.Draw(mask).polygon(coastline + [(490, 425), (0, 425)], fill=255)
        board.paste(ground(SIZE, images[5001]), (0, 0), mask)
        ImageDraw.Draw(board).line(coastline, fill='#ccf1da', width=3)
    for ident, center, bottom, width in sorted(props, key=lambda prop: prop[2]):
        sprite = images[ident]
        if sprite.getchannel('A').getextrema() != (255, 255):
            sprite = sprite.crop(sprite.getchannel('A').getbbox())
        sprite = sprite.resize((width, round(sprite.height * width / sprite.width)), Image.Resampling.LANCZOS)
        board.alpha_composite(sprite, (center - width // 2, bottom - sprite.height))
    if board.getchannel('A').getextrema() != (255, 255):
        raise ValueError(f'Chat scenery is not full-bleed and opaque: {index}')
    return board


def binding(raw):
    reader = runpy.run_path(str(ROOM_CONSTANTS))
    static = reader['STATIC']
    root, _ = static.decode(raw)
    by_scope = dict(reader['nodes'](root))
    load_scope = '?.setChatBackground'
    names = ('?.UI_children_room.children.selChatBg.children.selLeft.OnClick',
             '?.UI_children_room.children.selChatBg.children.selRight.OnClick')
    windows = reader['instructions'](by_scope[load_scope])
    pairs = [('UI.room.selChatBg.chatBgPreview', 'res/uiRes/icon/chatBg/chat%d.img'),
             ('UI.room.chatRoomBg', 'object/chatBg/chat%d_stand.img')]
    for offset, (target, path) in zip((0, 7), pairs, strict=True):
        window = windows[offset:offset + 6]
        if ([row['opcode'] for row in window] != [116, 100, 100, 124, 22, 131]
                or window[0]['value'] != 'Win_SetImg' or window[1]['value']['text'] != target
                or window[2]['value']['text'] != path or window[3]['argument'] != 0 or window[5]['argument'] != 2):
            raise ValueError('The two live chat image bindings no longer share the background ID parameter')
    actions = []
    for scope in names:
        node = by_scope[scope]
        instructions = reader['instructions'](node)
        if not any(row['opcode'] == 116 and row['value'] == 'setChatBackground' for row in instructions):
            raise ValueError('A chat backdrop selection button no longer calls the image binding')
        actions.append({'scope': scope, 'bytecodeSha256': sha(node['bytecode']), 'firstLine': node['firstLine']})
    rectangles = {}
    for name, expected in (('chatRoomBg', [11, 62, 491, 426]), ('chatArea', [7, 478, 500, 115])):
        node = by_scope['?.UI_children_room.children.' + name]
        rect, = [row['literalValue'] for row in static.literal_assignments(node) if row['name'] == 'rect']
        dimensions = [value['value'] for value in rect['values']]
        if dimensions != expected:
            raise ValueError(f'The room layering rectangle changed: {name}')
        rectangles[name] = dimensions
    return {'module': ROOM_MODULE, 'sourceSha256': sha(raw), 'scope': load_scope,
            'bytecodeSha256': sha(by_scope[load_scope]['bytecode']), 'imageCalls': windows[:13],
            'selectorActions': actions, 'rectangles': rectangles, 'runtimeExecuted': False}


def owned_art():
    pipeline = runpy.run_path(str(ART_REGISTRY))
    pipeline['art_registry'].__globals__['BASE'] = ART_RECEIPT
    art, active = pipeline['art_registry']()
    ids = {5001}
    for _, floor, patches, props in SCENES:
        ids.add(floor)
        ids.update(row[0] for row in patches)
        ids.update(row[0] for row in props)
    pixels = {}
    for ident in sorted(ids):
        with Image.open(pipeline['checked'](art[ident]['art'])) as image:
            pixels[ident] = image.copy()
    return pixels, [art[ident] for ident in sorted(ids)], active


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    images, own, active = owned_art()
    with ARCHIVE.open('rb') as file:
        if file_digest(file, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned source archive differs')
    client = args.verify_client
    if client:
        live_package = (client / 'data/object.pkg').read_bytes()
        live_rows = CODEC['reader'].parse_index((client / 'data/object.idx').read_bytes(), len(live_package))['entries']
        live_by_path = {row['path'].replace('\\', '/').lower(): row for row in live_rows}
    with ZipFile(ARCHIVE) as archive:
        evidence = binding(archive.read(CLIENT_PREFIX + ROOM_MODULE))
        if client:
            live_evidence = binding((client / ROOM_MODULE).read_bytes())
            if any(live_evidence[key] != value for key, value in evidence.items() if key != 'sourceSha256'):
                raise ValueError('Live room chat actions or their layout differ from the source evidence')
        package = archive.read(CLIENT_PREFIX + 'data/object.pkg')
        index_data = archive.read(CLIENT_PREFIX + 'data/object.idx')
        packed = CODEC['reader'].parse_index(index_data, len(package))['entries']
        by_path = {row['path'].replace('\\', '/').lower(): row for row in packed}
        contracts, items = [], []
        contact = Image.new('RGB', (1235, 470), '#eee5d2')
        labels = ImageDraw.Draw(contact)
        for index, recipe in enumerate(SCENES):
            native = f'object/chatBg/chat{index}_stand.img'
            key = native.lower()
            if key in active or CLIENT_PREFIX + native in archive.namelist():
                raise ValueError(f'Target already active or has a loose shadow: {native}')
            original, compressed_sha = CODEC['reader'].unpack_resource(package, by_path[key])
            source_sha = sha(original)
            if client:
                actual, _ = CODEC['reader'].unpack_resource(live_package, live_by_path[key])
                if sha(actual) != source_sha or (client / native).exists():
                    raise ValueError(f'Original live packaged chat art differs: {native}')
            meta, _ = CODEC['inspect_native'](original, metadata_only=True)
            frame, = meta['frames']
            if (meta['declaredCanvas'] != list(SIZE) or meta['trailingByteLength'] or frame['pixelMode'] != 8
                    or frame['frameOffset'] != [0, 0] or frame['pixelDataOffset'] != 68
                    or CODEC['decode_native_frame'](original, frame).getchannel('A').getextrema() != (255, 255)):
                raise ValueError(f'Unexpected chat background source container: {native}')
            picture = compose(index, recipe, images)
            replacement, _, [(_, readback)] = CODEC['replace_frames'](original, {0: picture})
            if replacement[:68] != original[:68] or len(replacement) != len(original) or readback.tobytes() != picture.tobytes():
                raise ValueError(f'BGRA readback or original frame header differs: {native}')
            resource = {'nativePath': native, 'sourceSha256': source_sha, 'sourcePacked': True, 'sourceLoose': False}
            contracts.append({**resource, 'sourcePackageEntry': by_path[key],
                              'sourceCompressedSha256': compressed_sha, 'metadata': meta})
            items.append({**resource, **export(HERE / 'patch' / native, replacement, args.check),
                          'title': recipe[0], 'roomBackgroundId': index,
                          'frames': [{**export(HERE / 'decoded' / f'chat{index}.png', png(readback), args.check), 'index': 0}]})
            x, y = 5 + (index % 5) * 247, 4 + (index // 5) * 235
            contact.paste(readback.resize((237, 206), Image.Resampling.LANCZOS).convert('RGB'), (x, y + 18))
            labels.text((x, y), f'chat{index}', fill='#24483e')

    if len({row['frames'][0]['sha256'] for row in items}) != len(items):
        raise ValueError('Distinct native room states contain the same authored illustration')
    action = export(HERE / 'state-action-evidence.json', json_bytes(evidence), args.check)
    source = export(HERE / 'source-contract.json', json_bytes({'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
        'sourcePackage': {'sha256': sha(package)}, 'sourceIndex': {'sha256': sha(index_data)},
        'items': contracts, 'engineEvidence': action, 'authoredStandingArtReceipt': ref(ART_RECEIPT), 'authoredSprites': own}), args.check)
    preview = export(HERE / 'native-contact.png', png(contact), args.check)
    export(HERE / 'manifest.json', json_bytes({'schemaVersion': 1, 'purpose': 'Original selectable room scenery',
        'sourceContract': source, 'stateActionEvidence': action, 'preview': preview, 'items': items,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}), args.check)
    if client:
        export(HERE / 'client-preflight.json', json_bytes({'schemaVersion': 1, 'liveRoomModuleSha256': live_evidence['sourceSha256'],
            'sourceBinding': action, 'unchangedRoomActionsAndRectangles': True,
            'originalPackedAssets': [{'nativePath': row['nativePath'], 'sha256': row['sourceSha256']} for row in items]}), args.check)
    print(f'Verified {len(items)} distinct selectable chat-room backgrounds and two native menu actions.')


if __name__ == '__main__':
    main()
