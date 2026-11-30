"""Build the Spring Festival room and shop backgrounds in their native slots."""

import argparse
import importlib.util
import json
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
PREVIOUS = ROOT / 'assets/native-client-ui/jade-parchment-core-v1'
OUTPUT = ROOT / 'assets/native-client-ui/spring-festival-room-shop-v1'
SCENES = ROOT / 'assets/ui/spring-festival-v2/scenes'
CORE_FILE = ROOT / 'scripts/build-native-jade-parchment-core.py'
SOURCE_SHA256 = 'd6059b550a63fc737a3dfd338b3dc53f320caf3b42d2348fa3ccea2dd5d32ad7'
PREVIOUS_PIXELS = {
    'room': '32807ed02a5eb9df1187b4d7568140a46a0aa01b808a851c96383c3f5cebf2c3',
    'shop': '192d78c18cc2bd1d64fe2d152191db9e2a1b0a213a31c9cca8046992aa522ad0',
}
SIZE = (800, 600)
# The inset excludes the frame and each dedicated foreground/control surface.
INSET = {'room': (13, 84, 500, 487), 'shop': (11, 41, 420, 581)}
SCENE_NAME = {'room': '结伴灯廊', 'shop': '迎春衣阁'}


def read_json(path):
    return json.loads(path.read_bytes())


def load_core():
    spec = importlib.util.spec_from_file_location('spring_festival_room_shop_core', CORE_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rectangle(x, y, w, h):
    return (x, y, x + w, y + h)


def inclusive(box):
    x0, y0, x1, y1 = box
    return (x0, y0, x1 + 1, y1 + 1)


def protected_regions(core, name):
    if name == 'room':
        layout = core.ROOM_LAYOUT
        x0, y0 = layout['colorTagOrigin']
        return {
            'roomTitleChatAndRightJade': [inclusive(box) for box in layout['jadeWellsLTRB']],
            'roomMapAndInformation': [rectangle(*box) for box in layout['panelsXYWH'][2:5]],
            'teamColors': [rectangle(x0 + i * 32, y0, 30, 34) for i in range(8)],
            'equipmentSlots': [rectangle(*box) for box in layout['equipmentSlotsXYWH']],
            'equipmentCaption': [(624, 369, 701, 384)],
        }
    layout = core.SHOP_LAYOUT
    return {
        'shopCardAndCurrencyJade': [inclusive(box) for box in layout['jadeWellsLTRB']],
        'shopCharacterCard': [inclusive(layout['previewWellLTRB'])],
        'shopInventorySlots': [rectangle(x, y, 66, 66) for x, y in layout['inventorySlotOrigins']],
    }


def scene_background(scene, name):
    # Room art is very wide. Bias the back wall crop toward the lanterns on its right.
    centering = (.71, .47) if name == 'room' else (.50, .30)
    source = ImageOps.fit(scene.convert('RGB'), SIZE, Image.Resampling.LANCZOS, centering=centering)
    source = ImageEnhance.Color(source).enhance(.84)
    return ImageEnhance.Brightness(source).enhance(.83).convert('RGBA')


def scene_inset(board, scene, name):
    x0, y0, x1, y1 = INSET[name]
    size = (x1 - x0, y1 - y0)
    prior = board.crop(INSET[name])
    art = ImageOps.fit(scene.convert('RGB'), size, Image.Resampling.LANCZOS, centering=(.73, .50) if name == 'room' else (.50, .48))
    # Preserve the pale control field by bounding each channel's change, then feather the seam.
    strength = 20 if name == 'room' else 23
    scene_tones = ImageOps.grayscale(art).point(lambda level: round(127 + strength * (level - 166) / 166))
    face = ImageChops.add(prior.convert('RGB'), Image.merge('RGB', [scene_tones] * 3), offset=-127).convert('RGBA')
    fade = Image.new('L', size)
    ImageDraw.Draw(fade).rectangle((13, 13, size[0] - 14, size[1] - 14), fill=255)
    fade = fade.filter(ImageFilter.GaussianBlur(9))
    face.putalpha(fade)
    board.alpha_composite(face, (x0, y0))
    return strength


def make_board(core, name, native, paints, helper, font_small, font_label):
    scene = paints['world']
    with patch.object(core, 'background', side_effect=lambda art: scene_background(art, name)):
        board = core.render(native, paints, helper.nine_slice, font_small, font_label)
    before = board.crop(INSET[name])
    limit = scene_inset(board, scene, name)
    change = ImageChops.difference(before.convert('RGB'), board.crop(INSET[name]).convert('RGB'))
    observed = max(high for _, high in change.getextrema())
    if not 0 < observed <= limit:
        raise ValueError(f'Unexpected stage contrast change {name}: {observed}')
    return board, observed


def make_contacts(core, rows, check):
    contacts = []
    font = ImageFont.truetype(str(core.FONT), 17)
    for name, before, after, members in rows:
        board = Image.new('RGBA', (1640, 642), '#f7ecd1')
        draw = ImageDraw.Draw(board)
        draw.text((12, 5), f'{SCENE_NAME[name]}｜原玉绢版', font=font, fill='#2d4e3d')
        draw.text((826, 5), f'{SCENE_NAME[name]}｜春节版', font=font, fill='#2d4e3d')
        board.alpha_composite(before, (10, 30))
        board.alpha_composite(after, (824, 30))
        contact = core.put_png(OUTPUT / 'contacts' / f'{name}-before-after.png', board, check)
        contacts.append({'output': contact, 'members': members, 'scale': 1})
    return contacts


def prepare_scene(core, name):
    directory = SCENES / name
    evidence = read_json(directory / 'master-v1.png.generation.json')
    master = core.checked(evidence)
    attached = read_json(directory / 'submission-v1.json')['input']['referenced_image_paths']
    return master, [core.ref(Path(path)) for path in attached]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    check = cli.parse_args().check
    core = load_core()
    source_contract = PREVIOUS / 'source-contract.json'
    if core.ref(core.CODEC)['sha256'] != core.CODEC_SHA256 or core.ref(source_contract)['sha256'] != SOURCE_SHA256:
        raise ValueError('Frozen codec or source contract changed')
    codec = core.load_module('spring_festival_core_codec', core.CODEC)
    helper = core.load_module('spring_festival_core_nine_slice', core.NINE_SLICE)
    prior_manifest = read_json(PREVIOUS / 'manifest.json')
    source = read_json(source_contract)
    package = core.checked(source['sourcePackage']).read_bytes()
    core.checked(source['sourceIndex'])
    prior = {item['nativePath']: item for item in prior_manifest['items']}
    source_by_path = {item['nativePath']: item for item in source['items']}
    prior_paints = {Path(row['image']['file']).name: row['image'] for row in prior_manifest['directImageReferences']}
    kit = {key: core.checked(prior_paints[file]) for key, file in (
        ('frame', 'parchment-frame.png'), ('paper', 'paper-grain.png'), ('jade', 'jade-title.png'))}
    paints = {key: core.load_rgba(file) for key, file in kit.items()}
    paints['jade'] = paints['jade'].crop((137, 30, 424, 107))
    font_small, font_label = (ImageFont.truetype(str(core.FONT), n) for n in (11, 12))
    items, verifications, before_after, references = [], [], [], []

    for name in ('room', 'shop'):
        native = f'object/ui/bg/bg_{name}.img'
        previous, original = prior[native], source_by_path[native]
        source_bytes = core.original_bytes(package, original['packedIndexEntry'])
        previous_bytes = core.checked(previous).read_bytes()
        previous_png = core.checked(previous['frames'][0])
        previous_art = core.independent_decode(previous_bytes)
        if (core.sha(source_bytes) != original['sourceSha256'] or original['sourceSha256'] != previous['sourceSha256']
                or core.sha(previous_bytes) != PREVIOUS_PIXELS[name] or previous_bytes[:68] != source_bytes[:68]
                or previous_art.tobytes() != core.load_rgba(previous_png).tobytes()):
            raise ValueError(f'Original or prior own asset mismatch: {native}')

        master, attached = prepare_scene(core, name)
        board, ink_change = make_board(core, name, native, {**paints, 'world': core.load_rgba(master)},
                                       helper, font_small, font_label)
        guarded = protected_regions(core, name)
        compared = {}
        for group, boxes in guarded.items():
            # Rounded edges can expose the new backdrop. Compare the dynamic surface inside each trim.
            trim = {'roomMapAndInformation': 16, 'teamColors': 0, 'equipmentCaption': 4}.get(group, 5)
            max_group_delta = 2 if group == 'roomMapAndInformation' else 0
            compared[group] = {'boxesLTRB': [], 'maxRgbDelta': 0}
            for box in boxes:
                compare = (box[0] + trim, box[1] + trim, box[2] - trim, box[3] - trim)
                change = ImageChops.difference(board.crop(compare).convert('RGB'), previous_art.crop(compare).convert('RGB'))
                observed_delta = max(high for _, high in change.getextrema())
                if observed_delta > max_group_delta:
                    raise ValueError(f'Protected {group} foreground changed at {compare}: {observed_delta}')
                compared[group]['boxesLTRB'].append(compare)
                compared[group]['maxRgbDelta'] = max(compared[group]['maxRgbDelta'], observed_delta)

        native_bytes, _, decoded = codec.replace_frames(source_bytes, {0: board})
        readback = core.independent_decode(native_bytes)
        rgba_hash = core.sha(readback.tobytes())
        alpha = readback.getchannel('A').getextrema()
        if (native_bytes[:68] != source_bytes[:68] or len(native_bytes) != len(source_bytes)
                or readback.tobytes() != board.tobytes() or readback.tobytes() != decoded[0][1].tobytes()
                or alpha != (255, 255) or rgba_hash == previous['frames'][0]['decodedRgbaSha256']):
            raise ValueError(f'Invalid opaque native image round trip: {native}')

        frame_file = OUTPUT / 'decoded' / f'object__ui__bg__bg_{name}-00.png'
        frame_ref = core.put_png(frame_file, readback, check)
        frame = {**frame_ref, 'index': 0, 'width': 800, 'height': 600, 'pixelMode': 8,
                 'frameOffset': [0, 0], 'decodedRgbaSha256': rgba_hash, 'alphaExtrema': list(alpha)}
        replacement = core.put(OUTPUT / 'patch' / native, native_bytes, check)
        items.append({**replacement, 'nativePath': native, 'sourceSha256': original['sourceSha256'],
                      'sourceLoose': False, 'sourcePacked': True, 'supersededFile': previous['file'],
                      'supersededSha256': previous['sha256'], 'purpose': f'spring-festival-{name}-background',
                      'frames': [frame], 'sourceAlphaReused': False, 'sourceRgbReused': False,
                      'visualAccepted': False, 'nativeRuntimeVerified': False})
        references.append({'output': frame_ref, 'nativeOutput': replacement, 'directBackground': core.ref(master),
                           'directFrameInputs': {key: core.ref(file) for key, file in kit.items()},
                           'comparisonOnly': core.ref(previous_png), 'upstreamActualImageReferences': attached})
        before_after.append((name, previous_art, readback, [core.ref(previous_png), frame_ref]))
        verifications.append({'nativePath': native, 'alphaExtrema': list(alpha), 'nonPixelHeaderBytesEqual': 68,
                              'nativeRgbaRoundTrip': True, 'protectedRegionsLTRB': guarded,
                              'previousPixelsPreservedByRectGroup': compared,
                              'stageInsetLTRB': INSET[name], 'stageMaxObservedRgbChange': ink_change})

    contacts = make_contacts(core, before_after, check)
    verification = core.put_json(OUTPUT / 'verification.json', {'items': verifications, 'nativeRuntimeVerified': False}, check)
    refs = core.put_json(OUTPUT / 'reference-inputs.json', {'newImageModelCalls': 0, 'items': references, 'contacts': contacts}, check)
    contract = core.put_json(OUTPUT / 'source-contract.json', {**source, 'priorSourceContract': core.ref(source_contract)}, check)
    manifest = core.put_json(OUTPUT / 'manifest.json', {
        'schemaVersion': 1, 'scope': 'Original Linghu Spring Festival room and shop backgrounds',
        'sourceContract': contract, 'supersededManifest': core.ref(PREVIOUS / 'manifest.json'),
        'referenceInputs': refs, 'verification': verification, 'items': items,
        'encodingTool': core.ref(core.CODEC), 'builder': core.ref(Path(__file__)),
        'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'newImageModelCalls': 0,
    }, check)
    print(json.dumps({'manifest': manifest, 'items': [{k: row[k] for k in ('nativePath', 'sha256')} for row in items],
                      'readback': verifications, 'check': check}, ensure_ascii=False))


if __name__ == '__main__':
    main()
