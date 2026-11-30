"""Build four original Linghu login UI textures with preserved file framing."""

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct
import zlib

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'assets/native-client-ui/jade-parchment-login-v1'
SKIN = ROOT / 'assets/ui/jade-parchment-v1'
PREVIOUS = ROOT / 'assets/native-client-ui/login-v1'
FONT = Path('C:/Windows/Fonts/msyh.ttc')
DISPLAY_FONT = Path('C:/Windows/Fonts/simkai.ttf')
TARGETS = {
    'dlg_login': ('登录仙境', 'login-panel', 1),
    'btn_login': ('登录', 'primary-login-button', 3),
    'btn_quit': ('离开', 'secondary-quit-button', 3),
    'btn_help': ('新手帮助', 'secondary-help-button', 4),
}
SKIN_KEYS = ('parchment-frame', 'jade-title', 'jade-primary', 'parchment-secondary', 'paper-grain')
PINNED = {
    'scripts/native-ui-format.py': '44c2643eb25b28daaaa4c0f914072bf249b8bf22c4161a5ee4e4c1d46d138508',
    'assets/native-client-ui/login-v1/manifest.json': '6d789c739fdf195b7a42e57ee391765aedf132360114d088baff4326313cbfe5',
    'assets/native-client-ui/login-v1/source-contract.json': '0373891384e55730916fdb8e07c4ef2e40c149a722830af2513fccc5a496cd51',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def record(path):
    path = path.resolve(strict=True)
    return {'file': path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
            'absolutePath': path.as_posix(), 'sha256': sha(path.read_bytes()), 'bytes': path.stat().st_size}


def checked(entry):
    path = ROOT / entry['file']
    require(record(path)['sha256'] == entry['sha256'], f'Changed input {path}')
    return path


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write(path, raw, check):
    require(path.resolve().is_relative_to(OUTPUT), f'Output escaped new login UI scope: {path}')
    if check:
        require(path.read_bytes() == raw, f'Replay differs for {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return record(path)


def write_json(path, data, check):
    return write(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode(), check)


def write_png(path, image, check):
    out = io.BytesIO()
    image.save(out, format='PNG')
    return write(path, out.getvalue(), check)


def draw_panel(size, art, nine_slice):
    require(size == (346, 428), 'Unexpected login panel frame')
    panel = nine_slice(art['parchment-frame'], size, (79, 96), (60, 48))
    # The tall dialog would stretch the landscape center. Lay an aspect-fixed
    # swatch over its center, leaving the frame's painted corners untouched.
    grain = ImageOps.fit(art['paper-grain'], (288, 334), Image.Resampling.LANCZOS)
    mask = Image.new('L', grain.size)
    ImageDraw.Draw(mask).rounded_rectangle((12, 12, 275, 321), radius=18, fill=255)
    grain.putalpha(mask.filter(ImageFilter.GaussianBlur(5)))
    panel.alpha_composite(grain, (29, 47))
    plaque = nine_slice(art['jade-title'], (218, 54), (25, 128), (11, 39))
    panel.alpha_composite(plaque, (64, 22))
    draw = ImageDraw.Draw(panel)
    title = ImageFont.truetype(str(DISPLAY_FONT), 25)
    draw.text((173, 47), '登录仙境', font=title, fill='#fff3d4', anchor='mm',
              stroke_width=1, stroke_fill='#153d31')
    label = ImageFont.truetype(str(FONT), 15)
    for y, name in ((104, '账号'), (147, '密码')):
        # The existing runtime control draws shallow text at x139, y and 140×24.
        # Add a recessed bevel around that fixed box and leave an even dark well.
        draw.rounded_rectangle((133, y - 5, 285, y + 29), radius=6, fill='#94713d')
        draw.rounded_rectangle((134, y - 4, 284, y + 28), radius=5, fill='#ecd5a0', outline='#f4e2b8')
        draw.rounded_rectangle((137, y - 2, 281, y + 26), radius=4, fill='#244d40', outline='#765a30')
        draw.line((141, y, 277, y), fill='#16352d')
        draw.line((141, y + 24, 277, y + 24), fill='#477060')
        draw.text((117, y + 12), name, font=label, fill='#294c3c', anchor='rm')
    reminder_font = ImageFont.truetype(str(FONT), 11)
    rule_y = 300
    draw.line((96, rule_y, 248, rule_y), fill='#b79c62')
    draw.polygon(((169, rule_y), (173, rule_y - 3), (177, rule_y), (173, rule_y + 3)), fill='#9e7a42')
    reminders = ('抵制不良游戏  拒绝盗版游戏', '注意自我保护  谨防受骗上当',
                 '适度游戏益脑  沉迷游戏伤身', '合理安排时间  享受健康生活')
    for index, line in enumerate(reminders):
        draw.text((173, 318 + index * 16), line, font=reminder_font, fill='#375c49', anchor='mm')
    return panel


def draw_button(size, primary, label, state, art, nine_slice):
    key = 'jade-primary' if primary else 'parchment-secondary'
    paper = nine_slice(art[key], size, (29, 67), (6, 9))
    if state != 'normal':
        alpha = paper.getchannel('A')
        rgb = paper.convert('RGB')
        if state == 'alternate':
            rgb = ImageEnhance.Color(rgb).enhance(0.36)
        bright = {'alternate': 0.82, 'hover': 1.10, 'pressed': 0.86}[state]
        paper = ImageEnhance.Brightness(rgb).enhance(bright).convert('RGBA')
        paper.putalpha(alpha)
    draw = ImageDraw.Draw(paper)
    font = ImageFont.truetype(str(DISPLAY_FONT), 15 if size[0] > 50 else 14)
    x = size[0] // 2
    y = size[1] // 2 + int(state == 'pressed')
    fill = '#fff3ce' if primary else '#263f33'
    outline = '#254337' if primary else '#ebd6aa'
    draw.text((x, y), label, font=font, fill=fill, anchor='mm', stroke_width=1, stroke_fill=outline)
    return paper


def contact(pairs, theme):
    background, label_color = ('#e8dcc0', '#254738') if theme == 'light' else ('#214a40', '#fff2cf')
    result = Image.new('RGBA', (800, 575), background)
    draw = ImageDraw.Draw(result)
    caption = ImageFont.truetype(str(FONT), 13)
    label = ImageFont.truetype(str(FONT), 11)
    for column, title in enumerate(('上一版自有画稿', '新版玉绢画稿')):
        x = 11 + 400 * column
        draw.text((x + 175, 19), title, font=caption, fill=label_color, anchor='mm')
        result.alpha_composite(pairs['dlg_login'][0][column], (x, 34))
        for row, stem in enumerate(('btn_login', 'btn_quit', 'btn_help')):
            y = 466 + row * 34
            draw.text((x, y + 10), TARGETS[stem][0], font=label, fill=label_color)
            for index, pair in enumerate(pairs[stem]):
                result.alpha_composite(pair[column], (x + 49 + 85 * index, y))
    return result


def nonpixel_parts(raw, frames):
    cursor = 0
    for frame in frames:
        start = frame['pixelDataOffset']
        yield raw[cursor:start]
        cursor = start + frame['pixelByteLength']
    yield raw[cursor:]


def structure(metadata):
    return {**{key: value for key, value in metadata.items() if key not in ('sha256', 'frames')},
            'frames': [{key: value for key, value in frame.items() if key != 'encodedPixelSha256'}
                       for frame in metadata['frames']]}


def check_encoded_pixels(blob, frame, picture):
    """Check native RGB565 and 0..32 opacity against the own artwork plane."""
    start = frame['pixelDataOffset']
    count = frame['width'] * frame['height']
    colors = memoryview(blob)[start:start + 2 * count]
    alphas = memoryview(blob)[start + 2 * count:start + 3 * count]
    for (red, green, blue, opacity), (value,), alpha in zip(
            struct.iter_unpack('4B', picture.tobytes()), struct.iter_unpack('<H', colors), alphas, strict=True):
        expected = (((red * 31 + 127) // 255) << 11) + (((green * 63 + 127) // 255) << 5) + (blue * 31 + 127) // 255
        require(value == expected and alpha == (opacity * 32 + 127) // 255, 'Native quantized pixels differ from own artwork')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for file, digest in PINNED.items():
        checked({'file': file, 'sha256': digest})
    codec = load('jade_native_login_codec', 'scripts/native-ui-format.py')
    nine_slice = load('jade_skin_slicing', 'scripts/prepare-jade-parchment-skin.py').nine_slice
    old = json.loads((PREVIOUS / 'manifest.json').read_bytes())
    source = json.loads((PREVIOUS / 'source-contract.json').read_bytes())
    archive = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
    archive_digest = record(archive)['sha256']
    require(archive_digest == source['sourceArchiveSha256'], 'Fixed source archive changed')
    package = checked(source['sourcePackage']).read_bytes()
    checked(source['sourceIndex'])
    by_prior = {item['nativePath']: item for item in old['items']}
    by_source = {item['nativePath']: item for item in source['items']}
    skin_path = SKIN / 'manifest.json'
    skin = json.loads(skin_path.read_bytes())
    slices = {Path(row['file']).stem: row for row in skin['slices']}
    art_refs = {key: record(checked(slices[key])) for key in SKIN_KEYS}
    art = {}
    for key, reference in art_refs.items():
        with Image.open(checked(reference)) as opened:
            opened.load()
            art[key] = opened.convert('RGBA')
    materials_by_kind = {
        'dlg_login': ('parchment-frame', 'jade-title', 'paper-grain'),
        'btn_login': ('jade-primary',), 'btn_quit': ('parchment-secondary',),
        'btn_help': ('parchment-secondary',),
    }
    items, source_items, readback, reference_outputs = [], [], [], []
    pairs = {}
    for stem, (label, purpose, count) in TARGETS.items():
        native = f'object/ui/login/{stem}.img'
        original = by_source[native]
        previous = by_prior[native]
        entry = original['packedIndexEntry']
        start = entry['packageOffset']
        inflater = zlib.decompressobj()
        raw = inflater.decompress(package[start:start + entry['compressedByteLength']]) + inflater.flush()
        require(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail and
                len(raw) == entry['rawByteLength'] and sha(raw) == original['sourceSha256'] and
                previous['sourceSha256'] == original['sourceSha256'], f'Source differs for {native}')
        metadata, _ = codec.inspect_native(raw, metadata_only=True)
        frames = metadata['frames']
        require(metadata['strictDeclaredStructureAccepted'] and metadata['trailingByteLength'] == 0 and
                metadata['frameCount'] == count and metadata['directions'] == 1 and
                all(frame['pixelMode'] == 3 and not frame['empty'] for frame in frames),
                f'Unexpected login DIMG geometry for {native}')
        states = {1: ('panel',), 3: ('normal', 'hover', 'pressed'),
                  4: ('normal', 'alternate', 'hover', 'pressed')}[count]
        pictures = {}
        for frame, state in zip(frames, states, strict=True):
            size = (frame['width'], frame['height'])
            picture = draw_panel(size, art, nine_slice) if stem == 'dlg_login' else draw_button(
                size, stem == 'btn_login', label, state, art, nine_slice)
            pictures[frame['index']] = picture
        output, _, coupled_frames = codec.replace_frames(raw, pictures)
        output_metadata, _ = codec.inspect_native(output, metadata_only=True)
        require(len(output) == len(raw) and output != raw and
                structure(output_metadata) == structure(metadata) and
                list(nonpixel_parts(raw, frames)) == list(nonpixel_parts(output, frames)),
                f'Changed framing or absent new artwork for {native}')
        replacement = write(OUTPUT / 'patch' / native, output, args.check)
        stem_path = native.removesuffix('.img').replace('/', '__')
        previous_frames = {frame['index']: frame for frame in previous['frames']}
        material_refs = [art_refs[key] for key in materials_by_kind[stem]]
        state_digests, decoded_frames = [], []
        pairs[stem] = []
        for (frame, decoded), state in zip(coupled_frames, states, strict=True):
            index = frame['index']
            with Image.open(checked(previous_frames[index])) as old_file:
                old_pixels = old_file.convert('RGBA')
            installed_bytes = checked(replacement).read_bytes()
            check_encoded_pixels(installed_bytes, frame, pictures[index])
            verified = codec.decode_native_frame(installed_bytes, frame)
            require(decoded.tobytes() == verified.tobytes() and decoded.tobytes() != old_pixels.tobytes() and
                    decoded.getchannel('A').getextrema() == (0,255), f'Frame readback failed for {native} #{index}')
            paths = write_png(OUTPUT / 'decoded' / f'{stem_path}-{index:02}.png', decoded, args.check)
            rgba_digest = sha(decoded.tobytes())
            state_digests.append(rgba_digest)
            decoded_frames.append({**paths, 'index': index, 'width': frame['width'], 'height': frame['height'],
                                   'pixelMode': frame['pixelMode'], 'frameOffset': frame['frameOffset'],
                                   'stateInPriorOwnRenderer': state, 'decodedRgbaSha256': rgba_digest})
            pairs[stem].append((old_pixels, decoded))
            reference_outputs.append({'output': paths, 'nativePath': native, 'frameIndex': index,
                                      'state': state, 'materialInputs': material_refs,
                                      'comparisonOnly': record(checked(previous_frames[index]))})
        require(len(set(state_digests)) == count, f'Output state artwork duplicated for {native}')
        items.append({**replacement, 'nativePath': native, 'sourceSha256': sha(raw), 'sourceLoose': False,
                      'sourcePacked': True, 'supersededFile': previous['file'], 'supersededSha256': previous['sha256'],
                      'purpose': purpose, 'frames': decoded_frames, 'sourceAlphaReused': False, 'sourceRgbReused': False,
                      'visualAccepted': False, 'nativeRuntimeVerified': False})
        source_items.append({**original, 'metadata': metadata, 'sourceLoose': False, 'sourcePacked': True})
        readback.append({'nativePath': native, 'nonPixelBytesUnchanged': len(raw) - sum(f['pixelByteLength'] for f in frames),
                         'states': states, 'exactBytes': replacement, 'decodedRgbaSha256': state_digests})

    contract = write_json(OUTPUT / 'source-contract.json', {
        'schemaVersion': 1, 'scope': 'Exact four packed original login image destinations',
        'sourceArchiveSha256': archive_digest, 'sourcePackage': source['sourcePackage'],
        'sourceIndex': source['sourceIndex'], 'items': source_items, 'sourceProgramsExecuted': False,
    }, args.check)
    contacts = [write_png(OUTPUT / 'contacts' / f'old-new-{theme}.png', contact(pairs, theme), args.check)
                for theme in ('light', 'dark')]
    inputs = write_json(OUTPUT / 'reference-inputs.json', {
        'schemaVersion': 1, 'inheritedSkinManifest': record(skin_path), 'inheritedArtDirection': skin['actualImageInputs'],
        'perOutputReferences': reference_outputs, 'contacts': contacts,
        'textFont': record(FONT), 'displayFont': record(DISPLAY_FONT), 'fontsDistributed': False,
        'sourcePixelsUsed': False, 'newImageModelCalls': 0,
    }, args.check)
    proof = write_json(OUTPUT / 'readback.json', {'schemaVersion': 1, 'nativeResources': 4, 'nonemptyFrames': 11,
                      'allContainerMetadataPreserved': True, 'allRgbaReadbacksPassed': True,
                      'independentMode3PixelPlaneCheckPassed': True, 'items': readback,
                      'nativeRuntimeVerified': False}, args.check)
    manifest = write_json(OUTPUT / 'manifest.json', {'schemaVersion': 1, 'scope': 'Original Linghu jade/paper login UI',
                          'items': items, 'nativePathCount': 4, 'nonemptyFrameCount': 11, 'sourceContract': contract,
                          'referenceInputs': inputs, 'nativeContacts': contacts, 'readback': proof,
                          'sourceProgramsExecuted': False, 'installedToClientByThisBuilder': False,
                          'nativeRuntimeVerified': False, 'guiUsed': False, 'visualAccepted': False}, args.check)

    lines = ['# 玉绢登录面板及按钮的逐图来源', '',
             '本批对现有自有玉绢原画做九切和排版。邮件及组队原图用于核对氛围和材质。', '']
    for row in reference_outputs:
        lines.extend((f"## {row['output']['absolutePath']}", '', f"- 对应状态 `{row['state']}`。",))
        lines.extend(f"- `{ref['absolutePath']}` 提供新面板或按钮外形及材质。" for ref in row['materialInputs'])
        lines.extend((f"- `{row['comparisonOnly']['absolutePath']}` 提供上一版对照。", ''))
    for board in contacts:
        lines.extend((f"## {board['absolutePath']}", '', '对照图所含原图如下。', ''))
        for row in reference_outputs:
            lines.extend((f"- `{row['comparisonOnly']['absolutePath']}` 上一版。",
                          f"- `{row['output']['absolutePath']}` 新版。"))
        lines.append('')
    lines.extend(('## 继承的原画参考', ''))
    for ref in skin['actualImageInputs']:
        lines.extend((f"- `{ref['sourceAbsolutePath']}` {ref['purpose']}。",
                      f"- `{ref['attachedAbsolutePath']}` 制作原画时实际附加的同字节快照。"))
    lines.extend((f'- `{FONT.as_posix()}` 提供正文和对照图字形。',
                  f'- `{DISPLAY_FONT.as_posix()}` 提供楷书标题和按钮字形。'))
    write(OUTPUT / 'REFERENCE_IMAGES.md', ('\n'.join(lines) + '\n').encode(), args.check)
    print(json.dumps({'manifest': manifest, 'sourceContract': contract, 'nativeResources': 4,
                      'nonemptyFrames': 11, 'readback': proof, 'check': args.check}, ensure_ascii=False))


if __name__ == '__main__':
    main()
