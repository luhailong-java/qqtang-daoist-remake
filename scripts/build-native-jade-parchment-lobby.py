"""Compose new original jade/parchment lobby backgrounds on two existing image slots."""

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct
import zipfile
import zlib

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'assets/native-client-ui/jade-parchment-lobby-v1'
BASE = ROOT / 'assets/native-client-ui/login-v1'
SKIN = ROOT / 'assets/ui/jade-parchment-v1'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
ARCHIVE_PREFIX = 'QQTang-Local/runtime/client-patched/'
CODEC = ROOT / 'scripts/native-ui-format.py'
CODEC_SHA = '44c2643eb25b28daaaa4c0f914072bf249b8bf22c4161a5ee4e4c1d46d138508'
SLICE_SCRIPT = ROOT / 'scripts/prepare-jade-parchment-skin.py'
FONT = Path('C:/Windows/Fonts/simkai.ttf')
WORLD = ROOT / 'assets/qqtang-world-v2.png'
DESIGN_REFS = [
    (Path('F:/work/image/designs/mail-ui-v1/01-mail-event.png'), '纸绢明度、双线描边和内容区留白'),
    (Path('F:/work/image/designs/team-ui-v2/team-ui-v2.png'), '温润玉石、暖金雕边与主次层级'),
]
TARGETS = {
    'object/ui/bg/bg_selSect.img': 'own-channel-announcements-and-districts',
    'object/ui/bg/bg_selRoom.img': 'own-room-list-and-lobby-sidebar',
}

# Half-open pixel rectangles matched to the already-authored Linghu layer layout.
PAPER_AREAS = {
    'own-channel-announcements-and-districts': ((5, 19, 355, 577), (360, 19, 793, 577)),
    'own-room-list-and-lobby-sidebar': ((3, 67, 429, 595), (432, 84, 796, 528)),
}
DARK_AREAS = {
    'own-channel-announcements-and-districts': ((19, 51, 339, 219), (24, 238, 334, 553), (376, 91, 774, 510)),
    'own-room-list-and-lobby-sidebar': ((449, 98, 774, 360), (479, 496, 773, 520), (328, 43, 790, 62)),
}
TITLE_AREAS = (((104, 24, 256, 52), '公告栏'), ((495, 24, 657, 52), '小区选择'))
MATERIAL_BOX = (125, 37, 402, 100)
ZONE_TEXT = (255, 250, 236)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def ref(path):
    path = path.resolve(strict=True)
    return {'file': path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
            'absolutePath': str(path), 'sha256': digest(path.read_bytes())}


def pinned(record):
    path = ROOT / record['file']
    require(path.resolve().is_relative_to(ROOT), 'Project evidence escaped the workspace')
    require(ref(path)['sha256'] == record['sha256'], f'Evidence changed: {path}')
    return path


def own_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, data, check):
    require(path.resolve().is_relative_to(DEST), 'Output escaped the assigned component')
    if check:
        require(path.is_file() and path.read_bytes() == data, f'Check output differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return ref(path)


def json_save(path, element, check):
    return save(path, (json.dumps(element, indent=2, ensure_ascii=False) + '\n').encode('utf-8'), check)


def png_save(path, image, check):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    return save(path, buffer.getvalue(), check)


def rgba(path):
    with Image.open(path) as image:
        return image.convert('RGBA')


def size_of(box):
    return (box[2] - box[0], box[3] - box[1])


def luminance(rgb):
    channels = (component / 255 for component in rgb[:3])
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
    return sum(c * w for c, w in zip(linear, (.2126, .7152, .0722), strict=True))


def min_contrast(image, box, color):
    maximum = max(luminance(rgb) for _, rgb in image.crop(box).getcolors(800 * 600))
    return round((luminance(color) + .05) / (maximum + .05), 3)


def tile_material(paints, size):
    # Normalize the complete specified paint swatch as a continuous backing.
    # The overlay harmonizes dark areas with the thin jade trim, while keeping the paint grain.
    jade = ImageOps.fit(paints['jade-primary'].crop(MATERIAL_BOX).convert('RGB'), size,
                        method=Image.Resampling.LANCZOS)
    return Image.blend(jade, Image.new('RGB', size, '#193c34'), .47).convert('RGBA')


def dark_area(out, box, paints, nine_slice):
    w, h = size_of(box)
    panel_width = 4 if h < 30 else 11
    frame = nine_slice(paints['parchment-frame'], (w, h), (79, 96), (panel_width, panel_width))
    inset = panel_width - 1
    fill = tile_material(paints, (w - 2 * inset, h - 2 * inset))
    frame.alpha_composite(fill, (inset, inset))
    draw = ImageDraw.Draw(frame)
    draw.rectangle((inset, inset, w - inset - 1, h - inset - 1), outline='#8b7e58', width=1)
    if h >= 30:
        draw.line((inset + 1, inset + 1, w - inset - 2, inset + 1), fill='#486b55', width=1)
    out.alpha_composite(frame, box[:2])


def paper_area(out, box, paints, nine_slice):
    width, height = size_of(box)
    frame = nine_slice(paints['parchment-frame'], (width, height), (79, 96), (23, 25))
    # The original paint stays in the four corners. A swatch kept to its native aspect
    # supplies paper grain across the large writing surface without stretching the fibres.
    inset = 24
    inner_size = (width - 2 * inset, height - 2 * inset)
    texture = ImageOps.fit(paints['paper-grain'].convert('RGB'), inner_size, method=Image.Resampling.LANCZOS)
    mask = Image.new('L', inner_size, 0)
    for edge in range(6):
        bound = (edge, edge, inner_size[0] - edge - 1, inner_size[1] - edge - 1)
        ImageDraw.Draw(mask).rectangle(bound, fill=26 + edge * 27)
    texture.putalpha(mask)
    frame.alpha_composite(texture, (inset, inset))
    out.alpha_composite(frame, box[:2])


def render(purpose, paints, nine_slice):
    world = ImageOps.fit(paints['world'].convert('RGB'), (800, 600), method=Image.Resampling.LANCZOS)
    world = ImageEnhance.Color(world).enhance(.82)
    backdrop = Image.blend(world, Image.new('RGB', world.size, '#d7ccad'), .18).convert('RGBA')
    for box in PAPER_AREAS[purpose]:
        paper_area(backdrop, box, paints, nine_slice)
    for box in DARK_AREAS[purpose]:
        dark_area(backdrop, box, paints, nine_slice)

    if purpose == TARGETS['object/ui/bg/bg_selSect.img']:
        font = ImageFont.truetype(str(FONT), 18)
        for box, title in TITLE_AREAS:
            plaque = nine_slice(paints['jade-title'], size_of(box), (25, 128), (6, 27))
            backdrop.alpha_composite(plaque, box[:2])
            ImageDraw.Draw(backdrop).text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2 - 1), title,
                                          font=font, anchor='mm', fill='#fff3d2')
        sample_box = (388, 103, 762, 498)
    else:
        # Keep the existing list row heights and avoid baking in data or status values.
        draw = ImageDraw.Draw(backdrop)
        for y in range(122, 356, 24):
            draw.line((461, y, 761, y), fill='#547364', width=1)
        sample_box = (461, 110, 762, 348)
    contrast = min_contrast(backdrop, sample_box, ZONE_TEXT)
    require(contrast >= 4.5, 'Reference pale text contrast should remain above 4.5:1')
    return backdrop, {'rectangleLTRB': sample_box, 'referenceTextRgb': ZONE_TEXT,
                      'minimumContrastRatio': contrast, 'threshold': 4.5,
                      'scope': 'Working reference color sampled against baked list backing, no runtime text test'}


def independent_dimg(data):
    # Parse the exact one-frame variant in these two scoped assets without calling the codec.
    require(data[:8] == b'QQF\x1aDIMG' and len(data) == 68 + 800 * 600 * 4, 'DIMG8 framing differs')
    main_fields = struct.unpack_from('<8I', data, 8)
    frame_fields = struct.unpack_from('<7I', data, 40)
    require(main_fields == (65537, 24, 1, 1, 0, 0, 800, 600), 'Expected exact canvas header')
    require(frame_fields == (0, 0, 0, 8, 800, 600, 3200), 'Expected exact one-frame header')
    return Image.frombytes('RGBA', (800, 600), data[68:], 'raw', 'BGRA')


def read_source(package, source):
    entry = source['packedIndexEntry']
    start = entry['packageOffset']
    compressed = package[start:start + entry['compressedByteLength']]
    decoder = zlib.decompressobj()
    raw = decoder.decompress(compressed, entry['rawByteLength'] + 1)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
            and len(raw) == entry['rawByteLength'], 'Source resource has unexpected compressed boundaries')
    require(digest(raw) == source['sourceSha256'], 'Packed source digest differs')
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    with ARCHIVE.open('rb') as file:
        require(hashlib.file_digest(file, 'sha256').hexdigest() == ARCHIVE_SHA, 'Pinned source archive differs')
    require(ref(CODEC)['sha256'] == CODEC_SHA, 'Pinned codec differs')
    codec = own_module(CODEC, 'jade_lobby_native_codec')
    nine_slice = own_module(SLICE_SCRIPT, 'jade_lobby_slice').nine_slice

    base_manifest = json.loads((BASE / 'manifest.json').read_bytes())
    source_path = pinned(base_manifest['sourceContract'])
    base_contract = json.loads(source_path.read_bytes())
    source_by_path = {item['nativePath']: item for item in base_contract['items']}
    previous_by_path = {item['nativePath']: item for item in base_manifest['items']}
    kit = json.loads((SKIN / 'manifest.json').read_bytes())
    kit_refs = {Path(r['file']).stem: r for r in kit['slices']}
    used = {'parchment-frame': '外层纸绢和雕边的九切底材', 'jade-title': '公告和小区的空白金玉题牌',
            'paper-grain': '纸绢内容区等比纹理，与边角手绘纹理柔和衔接',
            'jade-primary': '按钮内侧无文字玉石取样，调深后用于列表背衬'}
    references = [{**ref(pinned(kit_refs[key])), 'purpose': use} for key, use in used.items()]
    references += [{**ref(WORLD), 'purpose': '项目自有无人仙境，统一减饱和与低对比作陪衬'}]
    style_sources = [{**ref(path), 'purpose': purpose} for path, purpose in DESIGN_REFS]
    paints = {key: rgba(pinned(kit_refs[key])) for key in used}
    paints['world'] = rgba(WORLD)
    package = pinned(base_contract['sourcePackage']).read_bytes()
    index = pinned(base_contract['sourceIndex']).read_bytes()
    entries = {entry['path'].replace('\\', '/').casefold(): entry
               for entry in codec.reader.parse_index(index, len(package))['entries']}

    items = []
    sources = []
    contacts = []
    provenance = []
    independent_items = []
    with zipfile.ZipFile(ARCHIVE) as archive:
        for native, purpose in TARGETS.items():
            name = Path(native).stem
            old = previous_by_path[native]
            source = source_by_path[native]
            require(old['sourcePacked'] and not old['sourceLoose'] and source['sourceArchiveMember'] is None,
                    'Expected exact packed-only base art')
            require(source['packedIndexEntry'] == entries[native.casefold()], 'Pinned package index binding differs')
            require(ARCHIVE_PREFIX + native not in archive.namelist(), 'Unexpected loose alias in pinned archive')
            old_path = pinned(old)
            old_frame = pinned(old['frames'][0])
            original = read_source(package, source)
            require(source['sourceSha256'] == old['sourceSha256'], 'Original source SHA mismatch')
            independent_source = independent_dimg(original)
            source_frame = source['metadata']['frames'][0]
            require(digest(independent_source.tobytes()) == source_frame['decodedRgbaSha256'], 'Source RGBA check failed')

            picture, contrast = render(purpose, paints, nine_slice)
            result, metadata, decoded = codec.replace_frames(original, {0: picture})
            require(result[:68] == original[:68] and result != original and result != old_path.read_bytes(),
                    'Replacement failed to preserve header or change the selected artwork')
            result_rgba = independent_dimg(result)
            require(result_rgba.tobytes() == picture.tobytes() == decoded[0][1].tobytes(),
                    'Independent DIMG8 decode does not match design and codec roundtrip')
            require(result_rgba.getchannel('A').getextrema() == (255, 255), 'Full canvas must remain opaque')
            native_out = save(DEST / 'patch' / native, result, args.check)
            png_out = png_save(DEST / 'decoded' / f'{name}.png', result_rgba, args.check)
            frame = {**png_out, 'index': 0, 'width': 800, 'height': 600, 'pixelMode': 8,
                     'frameOffset': [0, 0], 'decodedRgbaSha256': digest(result_rgba.tobytes())}
            item = {**native_out, 'nativePath': native, 'sourceSha256': source['sourceSha256'],
                    'sourceLoose': False, 'sourcePacked': True, 'frames': [frame], 'purpose': purpose,
                    'supersededFile': old['file'], 'supersededSha256': old['sha256'],
                    'visualAccepted': False, 'nativeRuntimeVerified': False}
            items.append(item)
            sources.append({**source, 'sourceLoose': False, 'sourcePacked': True})
            independent_items.append({'nativePath': native, 'sourceHeaderSha256': digest(original[:68]),
                                      'outputHeaderSha256': digest(result[:68]), 'metadataReadback': {
                                          'declaredCanvas': metadata['declaredCanvas'], 'frameCount': metadata['frameCount'],
                                          'preservedHeaderBytes': 68, 'unparsedTailBytes': 0, 'pixelMode': 8},
                                      'independentDecodedRgbaSha256': frame['decodedRgbaSha256'], 'contrast': contrast})

            prev = independent_dimg(old_path.read_bytes())
            require(prev.tobytes() == rgba(old_frame).tobytes(), 'Previous own comparison decode differs')
            for theme, outer in [('light', '#f4ead5'), ('dark', '#1c3229')]:
                contact = Image.new('RGBA', (1636, 646), outer)
                contact.alpha_composite(prev, (12, 34))
                contact.alpha_composite(result_rgba, (824, 34))
                ink = '#184639' if theme == 'light' else '#fff2cc'
                draw = ImageDraw.Draw(contact)
                label_font = ImageFont.truetype(str(FONT), 18)
                draw.text((12, 8), '旧自有界面', font=label_font, fill=ink)
                draw.text((824, 8), '新自有玉绢界面', font=label_font, fill=ink)
                contact_out = png_save(DEST / 'contacts' / f'{name}-{theme}.png', contact, args.check)
                contacts.append({**contact_out, 'members': [ref(old_frame), png_out],
                                 'placement': [[12, 34], [824, 34]], 'scale': 1, 'theme': theme})
            provenance.append({'nativePath': native, 'newContainer': native_out, 'newRgba': png_out,
                               'directPaintInputs': references, 'styleReviewReferences': style_sources,
                               'previousOwnLayoutReviewOnly': ref(old_frame), 'nativeTextFont': ref(FONT),
                               'activeRectangles': {'paperLTRB': PAPER_AREAS[purpose], 'darkLTRB': DARK_AREAS[purpose]},
                               'styleOperations': {'sourceFrameNineSliceTB_LR': [79, 96],
                                                   'paperFrameExtentTB_LR': [23, 25],
                                                   'sourceTitleNineSliceTB_LR': [25, 128],
                                                   'jadePaintCropLTRB': MATERIAL_BOX, 'jadeFillToneBlend': .47,
                                                   'surfaceMaterialScale': 'Aspect-preserving cover for both jade and paper swatches',
                                                   'backgroundSaturationFactor': .82, 'backgroundPaperBlend': .18}})

    contract = {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
                'sourcePackage': base_contract['sourcePackage'], 'sourceIndex': base_contract['sourceIndex'],
                'geometryReference': ref(source_path), 'items': sources}
    contract_record = json_save(DEST / 'source-contract.json', contract, args.check)
    derivations = json_save(DEST / 'derivations.json', {'references': provenance, 'contactSheets': contacts}, args.check)
    independent_record = json_save(DEST / 'independent-readback.json', {'decoder': 'Exact DIMG8 headers and BGRA data plane verified using struct and Pillow raw decoder',
        'paths': independent_items, 'newModelGeneration': False, 'runtimeVerified': False}, args.check)
    manifest = {'schemaVersion': 1, 'scope': 'Two original Linghu jade/parchment lobby backgrounds',
                'sourceContract': contract_record, 'items': items, 'derivations': derivations,
                'independentReadback': independent_record, 'skinManifest': ref(SKIN / 'manifest.json'),
                'builder': ref(Path(__file__)), 'layoutEvidence': ref(ROOT / 'scripts/native-ui-postlogin-art.py'),
                'nineSliceBuilder': ref(SLICE_SCRIPT), 'contactSheets': contacts,
                'sourceArtCopiedToReplacement': False, 'newModelGeneration': False, 'nativeRuntimeVerified': False,
                'visualAccepted': False, 'fullGameArtComplete': False}
    manifest_record = json_save(DEST / 'manifest.json', manifest, args.check)

    lines = ['# 大厅玉绢候选逐图参考', '', '本批是自有原画的九切与排版，生图调用 0 次。', '']
    for entry in provenance:
        lines.extend((f'## {entry["nativePath"]}', '', f'- 原生文件 `{entry["newContainer"]["absolutePath"]}`。',
                      f'- 解码成图 `{entry["newRgba"]["absolutePath"]}`。'))
        for entry_ref in entry['directPaintInputs'] + entry['styleReviewReferences']:
            lines.append(f'- `{entry_ref["absolutePath"]}`。{entry_ref["purpose"]}。SHA256 `{entry_ref["sha256"]}`。')
        prior = entry['previousOwnLayoutReviewOnly']
        lines.append(f'- `{prior["absolutePath"]}`。旧自有窗体位置和留白的对照，输出像素未取自此图。')
        lines.append(f'- `{entry["nativeTextFont"]["absolutePath"]}`。本机用于两个静态题牌，未分发字体文件。')
        lines.append('')
    for sheet in contacts:
        lines.extend((f'## {sheet["absolutePath"]}', '', '以下两图为 1× 对照拼图的全部成员。'))
        lines.extend(f'- `{member["absolutePath"]}`。SHA256 `{member["sha256"]}`。' for member in sheet['members'])
        lines.append('')
    save(DEST / 'REFERENCE_IMAGES.md', ('\n'.join(lines).rstrip() + '\n').encode(), args.check)
    print(json.dumps({'manifest': manifest_record, 'resources': len(items), 'frames': len(items),
                      'contrastRatios': [i['contrast']['minimumContrastRatio'] for i in independent_items],
                      'readonlyReplay': args.check}, ensure_ascii=False))


if __name__ == '__main__':
    main()
