"""Compose two Linghu core backgrounds from our jade and parchment kit."""

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct
import zlib

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / 'assets/native-client-ui/jade-parchment-core-v1'
BASE = ROOT / 'assets/native-client-ui/login-v1'
SKIN = ROOT / 'assets/ui/jade-parchment-v1'
CODEC = ROOT / 'scripts/native-ui-format.py'
NINE_SLICE = ROOT / 'scripts/prepare-jade-parchment-skin.py'
OLD_LAYOUT = ROOT / 'scripts/native-ui-core-art.py'
WORLD = ROOT / 'assets/qqtang-world-v2.png'
FONT = Path('C:/Windows/Fonts/simkai.ttf')
CODEC_SHA256 = '44c2643eb25b28daaaa4c0f914072bf249b8bf22c4161a5ee4e4c1d46d138508'
ARCHIVE_SHA256 = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
TARGETS = {
    'object/ui/bg/bg_room.img': 'jade-parchment-room-background',
    'object/ui/bg/bg_shop.img': 'jade-parchment-shop-background',
}
PICTURES = {
    WORLD: '原项目仙境图，作为远景降低饱和度与亮度',
    SKIN / 'parchment-frame.png': '原创新纸绢和金玉外框，九切组成整张大面板',
    SKIN / 'jade-title.png': '原创新玉石原画中部纹理，给需要浅色字的井区提供深底',
    SKIN / 'paper-grain.png': '原创新纸绢原画中部，构成浅玉和米白的空井与座位色签纹理',
}
ROOM_LAYOUT = {
    'panelsXYWH': [[5, 43, 503, 454], [5, 489, 503, 109], [516, 47, 114, 135],
                   [631, 47, 162, 153], [518, 210, 275, 116], [518, 368, 275, 144]],
    'paperWellsLTRB': [[637, 49, 787, 173]],
    'jadeWellsLTRB': [[12, 62, 501, 80], [10, 499, 501, 567], [30, 572, 393, 591],
                      [541, 217, 769, 317]],
    'colorTagOrigin': [525, 325],
    'equipmentSlotsXYWH': [[596, 385, 60, 56], [658, 385, 60, 56], [720, 385, 60, 56],
                           [534, 442, 60, 56], [597, 442, 60, 56], [658, 442, 60, 56],
                           [720, 442, 60, 56]],
}
SHOP_LAYOUT = {
    'panelsXYWH': [[3, 33, 425, 556], [434, 70, 358, 177], [435, 269, 357, 262]],
    'jadeWellsLTRB': [[471, 217, 784, 241], [700, 4, 790, 24], [700, 28, 790, 47]],
    'previewWellLTRB': [440, 98, 545, 202],
    'inventorySlotOrigins': [[x, y] for y in (285, 354, 423) for x in (441, 510, 579, 648, 717)],
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path):
    path = path.resolve(strict=True)
    data = path.read_bytes()
    return {
        'file': path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
        'absolutePath': str(path), 'sha256': sha(data), 'bytes': len(data),
    }


def checked(entry):
    path = ROOT / entry['file']
    if ref(path)['sha256'] != entry['sha256']:
        raise ValueError(f'Input bytes changed for {path}')
    return path


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def put(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Asset replay differs for {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return ref(path)


def put_json(path, value, check):
    return put(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode(), check)


def put_png(path, image, check):
    stream = io.BytesIO()
    image.save(stream, format='PNG', optimize=True)
    return put(path, stream.getvalue(), check)


def load_rgba(path):
    with Image.open(path) as source:
        return source.convert('RGBA')


def original_bytes(package, entry):
    offset = entry['packageOffset']
    inflater = zlib.decompressobj()
    wrapped = package[offset:offset + entry['compressedByteLength']]
    raw = inflater.decompress(wrapped) + inflater.flush()
    if not inflater.eof or inflater.unconsumed_tail or inflater.unused_data or len(raw) != entry['rawByteLength']:
        raise ValueError('Unexpected original package stream')
    return raw


def independent_decode(raw):
    if raw[:8] != b'QQF\x1aDIMG' or len(raw) != 68 + 800 * 600 * 4:
        raise ValueError('Unexpected rectangular DIMG length or signature')
    if struct.unpack_from('<8I', raw, 8) != (65537, 24, 1, 1, 0, 0, 800, 600):
        raise ValueError('Unexpected rectangular DIMG declaration')
    if struct.unpack_from('<7I', raw, 40) != (0, 0, 0, 8, 800, 600, 3200):
        raise ValueError('Unexpected rectangular DIMG pixel frame')
    return Image.frombytes('RGBA', (800, 600), raw[68:], 'raw', 'BGRA')


def background(world):
    fitted = ImageOps.fit(world.convert('RGB'), (800, 600), Image.Resampling.LANCZOS)
    fitted = ImageEnhance.Color(fitted).enhance(.54)
    fitted = ImageEnhance.Brightness(fitted).enhance(.81)
    return Image.blend(fitted, Image.new('RGB', fitted.size, '#b9a98a'), .13).convert('RGBA')


def well(out, texture, box, kind):
    x0, y0, x1, y1 = box
    size = x1 - x0 + 1, y1 - y0 + 1
    face = texture.resize(size, Image.Resampling.LANCZOS).convert('RGB')
    colors = {
        'dark': ('#20463a', .64, '#b5985c', '#497367'),
        'pale': ('#b9cbb0', .29, '#b4a376', '#fbf0d2'),
        'paper': ('#e1c694', .15, '#b8a16f', '#fff1d3'),
    }
    color, blend, outer, inner = colors[kind]
    face = Image.blend(face, Image.new('RGB', size, color), blend).convert('RGBA')
    corner = min(6, size[0] // 4, size[1] // 4)
    mask = Image.new('L', size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), corner, fill=255)
    face.putalpha(mask)
    draw = ImageDraw.Draw(face)
    draw.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), corner, outline=outer)
    draw.rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), max(1, corner - 1), outline=inner)
    out.alpha_composite(face, (x0, y0))


def render(native, paints, nine_slice, small, label):
    out = background(paints['world'])
    room = native.endswith('bg_room.img')
    layout = ROOM_LAYOUT if room else SHOP_LAYOUT
    for x, y, w, h in layout['panelsXYWH']:
        panel = nine_slice(paints['frame'], (w, h), (79, 96), (16, 18))
        out.alpha_composite(panel, (x, y))

    for box in layout.get('paperWellsLTRB', []):
        well(out, paints['paper'], box, 'paper')
    for box in layout['jadeWellsLTRB']:
        well(out, paints['jade'], box, 'dark')

    if room:
        x0, y = ROOM_LAYOUT['colorTagOrigin']
        inks = ('#a55049', '#456f90', '#887022', '#4b7750', '#985c78', '#a86739', '#765780', '#37797a')
        # The letters retain the earlier artwork's distinction between team colors.
        for i, color in enumerate(inks):
            x = x0 + i * 32
            base = Image.blend(paints['paper'].convert('RGB'), Image.new('RGB', paints['paper'].size, color), .83)
            field = base.resize((30, 34), Image.Resampling.LANCZOS).convert('RGBA')
            draw = ImageDraw.Draw(field)
            draw.rounded_rectangle((0, 0, 29, 33), 4, outline='#d5b673')
            draw.line((5, 3, 24, 3), fill='#e4d4a3')
            draw.text((15, 26), chr(65 + i), fill='#fff8de', font=small, anchor='mm', stroke_width=1, stroke_fill='#293b33')
            out.alpha_composite(field, (x, y))

        for number, (x, y, w, h) in enumerate(ROOM_LAYOUT['equipmentSlotsXYWH'], 1):
            well(out, paints['paper'], (x, y, x + w - 1, y + h - 1), 'pale')
            ImageDraw.Draw(out).text((x + 5, y + 4), str(number), fill='#426255', font=small)
        well(out, paints['paper'], (624, 369, 700, 383), 'paper')
        ImageDraw.Draw(out).text((662, 376), '装备道具栏', fill='#234a3c', font=label, anchor='mm')
    else:
        well(out, paints['paper'], SHOP_LAYOUT['previewWellLTRB'], 'pale')
        for x, y in SHOP_LAYOUT['inventorySlotOrigins']:
            # A shallow jade recess holds the icon. The darker footer gives pale count text contrast.
            well(out, paints['paper'], (x, y, x + 65, y + 65), 'pale')
            draw = ImageDraw.Draw(out)
            draw.rounded_rectangle((x + 4, y + 4, x + 61, y + 61), 3, outline='#98ab8d')
            well(out, paints['jade'], (x + 4, y + 49, x + 61, y + 61), 'dark')
        draw = ImageDraw.Draw(out)
        for x, y, value in ((695, 15, '灵玉'), (695, 37, '灵币'), (781, 260, '我的道具箱')):
            draw.text((x, y), value, fill='#fff4d6', font=label, anchor='rm', stroke_width=1, stroke_fill='#1b4035')
        draw.multiline_text((455, 229), '我的\n名片', fill='#234a3c', font=small, anchor='mm', spacing=0)
    return out


def contact(before_after, font, check):
    boards = []
    for palette, color, fg in [('light', '#faf2df', '#25473c'), ('dark', '#203d36', '#faebc9')]:
        board = Image.new('RGBA', (1630, 1260), color)
        draw = ImageDraw.Draw(board)
        for row, (label, previous, fresh) in enumerate(before_after):
            y = 30 + row * 627
            for x, image, version in ((10, previous, '原自有画稿'), (820, fresh, '玉绢画稿')):
                draw.text((x + 4, y - 24), f'{label}｜{version} 800×600', font=font, fill=fg)
                board.alpha_composite(image, (x, y))
        boards.append(put_png(BATCH / 'contacts' / f'room-shop-{palette}.png', board, check))
    return boards


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    if ref(CODEC)['sha256'] != CODEC_SHA256:
        raise ValueError('Frozen native codec changed')
    codec = load_module('jade_core_codec', CODEC)
    helper = load_module('jade_core_skin_helper', NINE_SLICE)
    skin = json.loads((SKIN / 'manifest.json').read_bytes())
    base = json.loads((BASE / 'source-contract.json').read_bytes())
    if base['sourceArchiveSha256'] != ARCHIVE_SHA256:
        raise ValueError('Original source archive pin changed')
    package = checked(base['sourcePackage']).read_bytes()
    checked(base['sourceIndex'])
    skin_refs = {row['file']: row for row in skin['slices']}
    for path in (SKIN / 'parchment-frame.png', SKIN / 'jade-title.png', SKIN / 'paper-grain.png'):
        checked(skin_refs[path.relative_to(ROOT).as_posix()])
    for source in skin['actualImageInputs']:
        checked(source)

    paints = {
        'world': load_rgba(WORLD), 'frame': load_rgba(SKIN / 'parchment-frame.png'),
        'paper': load_rgba(SKIN / 'paper-grain.png'),
        'jade': load_rgba(SKIN / 'jade-title.png').crop((137, 30, 424, 107)),
    }
    small, label, headline = (ImageFont.truetype(str(FONT), size) for size in (11, 12, 17))
    old = json.loads((BASE / 'manifest.json').read_bytes())
    originals = {row['nativePath']: row for row in base['items']}
    superseded = {row['nativePath']: row for row in old['items']}
    contract_items, items, before_after, contact_members, validations = [], [], [], [], []
    references = [{'image': ref(path), 'purpose': description} for path, description in PICTURES.items()]

    for native, purpose in TARGETS.items():
        source = originals[native]
        previous = superseded[native]
        original = original_bytes(package, source['packedIndexEntry'])
        if sha(original) != source['sourceSha256'] or sha(original) != previous['sourceSha256']:
            raise ValueError('Pinned original background mismatches prior source binding')
        baseline = independent_decode(original)
        former_bytes = checked(previous).read_bytes()
        former = independent_decode(former_bytes)
        previous_png = checked(previous['frames'][0])
        if former.tobytes() != load_rgba(previous_png).tobytes() or former_bytes[:68] != original[:68]:
            raise ValueError('Previous own background pixels or header do not match the frozen inputs')
        picture = render(native, paints, helper.nine_slice, small, label)
        replacement, _, codec_readback = codec.replace_frames(original, {0: picture})
        readback = independent_decode(replacement)
        if readback.tobytes() != picture.tobytes() or readback.tobytes() != codec_readback[0][1].tobytes():
            raise ValueError('Independent native BGRA readback differs from the rendered image')
        if replacement[:68] != original[:68] or len(replacement) != len(original) or replacement == original:
            raise ValueError('Native framing differs or replacement did not change the artwork')
        if picture.getchannel('A').getextrema() != (255, 255):
            raise ValueError('Whole-screen background must stay opaque')
        stem = native[:-4].replace('/', '__')
        png_ref = put_png(BATCH / 'decoded' / f'{stem}-00.png', readback, args.check)
        container_ref = put(BATCH / 'patch' / native, replacement, args.check)
        frame = {**png_ref, 'index': 0, 'width': 800, 'height': 600, 'pixelMode': 8,
                 'frameOffset': [0, 0], 'decodedRgbaSha256': sha(readback.tobytes()), 'alphaExtrema': [255, 255]}
        items.append({**container_ref, 'nativePath': native, 'sourceSha256': source['sourceSha256'],
                      'sourceLoose': False, 'sourcePacked': True, 'supersededFile': previous['file'],
                      'supersededSha256': previous['sha256'], 'purpose': purpose, 'frames': [frame],
                      'sourceAlphaReused': False, 'sourceRgbReused': False,
                      'visualAccepted': False, 'nativeRuntimeVerified': False})
        contract_items.append(source)
        before_after.append(('房间' if native.endswith('bg_room.img') else '商城', former, readback))
        contact_members.extend((ref(previous_png), png_ref))
        validations.append({'nativePath': native, 'sourceHeader68Sha256': sha(original[:68]),
                            'independentSourceRgbaSha256': sha(baseline.tobytes()),
                            'independentOutputRgbaSha256': sha(readback.tobytes()), 'width': 800, 'height': 600,
                            'identityRgbaRoundTrip': True, 'nonPixelBytesUnchanged': True, 'originalOffsetKept': True})

    contract = {'schemaVersion': 1, 'scope': 'Two exact native backgrounds, container source only',
                'sourceArchiveSha256': ARCHIVE_SHA256, 'sourcePackage': base['sourcePackage'],
                'sourceIndex': base['sourceIndex'], 'priorSourceContract': ref(BASE / 'source-contract.json'),
                'items': contract_items}
    contract_ref = put_json(BATCH / 'source-contract.json', contract, args.check)
    contact_refs = contact(before_after, headline, args.check)
    readback_ref = put_json(BATCH / 'verification.json', {
        'originalProgramExecuted': False, 'guiUsed': False, 'nativeRuntimeVerified': False,
        'font': ref(FONT), 'layoutSource': ref(OLD_LAYOUT), 'sliceBuilder': ref(NINE_SLICE),
        'roomOwnLayout': ROOM_LAYOUT, 'shopOwnLayout': SHOP_LAYOUT, 'items': validations,
        'contacts': [{'output': image, 'memberImages': contact_members} for image in contact_refs],
    }, args.check)
    manifest_ref = put_json(BATCH / 'manifest.json', {
        'schemaVersion': 1, 'scope': 'Original Linghu jade-and-parchment room and shop backgrounds',
        'sourceContract': contract_ref, 'ownSkin': ref(SKIN / 'manifest.json'), 'items': items,
        'directImageReferences': references, 'actualUpstreamSkinInputs': skin['actualImageInputs'],
        'verification': readback_ref, 'encodingTool': ref(CODEC), 'builder': ref(Path(__file__)),
        'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'newImageModelCalls': 0,
    }, args.check)
    lines = ['# 房间与商城逐图参考', '', '两张新原生底图使用相同一套本项目画稿。']
    for entry in items:
        lines.extend(['', f'## {entry["nativePath"]}', '', f'- 成图 `{entry["frames"][0]["absolutePath"]}`'])
        for row in references:
            lines.append(f'- `{row["image"]["absolutePath"]}`，{row["purpose"]}。')
        for row in skin['actualImageInputs']:
            lines.append(f'- 原画生成曾附 `{row["attachedAbsolutePath"]}`，{row["purpose"]}。原件 `{row["sourceAbsolutePath"]}`。')
        lines.append(f'- 原布局自有成图 `{ref(ROOT / superseded[entry["nativePath"]]["frames"][0]["file"])["absolutePath"]}`，只对照区域和文字留空。')
    lines.extend(['', '## 明暗对比图', ''])
    for image in contact_refs:
        lines.append(f'- 拼图 `{image["absolutePath"]}`。')
    for member in contact_members:
        lines.append(f'- 拼图成员 `{member["absolutePath"]}`，沿用该成图的完整原生分辨率。')
    put(BATCH / 'REFERENCE_IMAGES.md', ('\n'.join(lines) + '\n').encode(), args.check)
    print(json.dumps({'manifest': manifest_ref, 'sourceContract': contract_ref,
                      'files': [{'nativePath': row['nativePath'], 'sha256': row['sha256']} for row in items],
                      'contacts': contact_refs, 'check': args.check}, ensure_ascii=False))


if __name__ == '__main__':
    main()
