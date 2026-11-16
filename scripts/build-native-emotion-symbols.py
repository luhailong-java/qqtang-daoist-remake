"""Export three existing original painted symbols into pinned single-frame native IMGs.

No new image-model call, source alpha reuse, original-code execution or client mutation.
"""
import argparse
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import zlib
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/emotion-symbols-v1'
PLAN = ROOT / 'docs/NATIVE_EMOTION_PLAN_20261114.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
SELECTED = {
    '105': ('assets/native-client-ui/emblems-reference/cutouts/mode-specials-v1-01.png',
            'c51f8780c3aad32f0e2be1622678251155a7386a9507093bbec72122bc9d4379', 0),
    '111': ('assets/items/eye-adornments/icons/4422-single-crimson-rose.png',
            '9ed98b52e9185f71d77e495413f40468abf622d49bf3230030a512c1d3752bd3', 45),
    '120': ('assets/items/cards-currency/icons/1580-celadon-letter-stage5.png',
            'b0e9a1d32a844bf9a98e548dc106c561607ff93f3627512bd33b21ad069d7649', 0),
}
SOURCE_SHAS = {
    '105': '5cba24dd249e7af982ceec78491672193cf7fb1b9293ca557336c3f3d38f9376',
    '111': '82e3a21bf54031939997fafe593863de21854d7e6cdb0c168aecb785f0db7f4b',
    '120': 'b031fa7abd792bf9e9fa40625acadb722774dcfa8df8ad6443d1b14eb6ea4248',
}
spec = util.spec_from_file_location('emotion_symbol_codec', ROOT / 'scripts/native-ui-format.py')
codec = util.module_from_spec(spec)
spec.loader.exec_module(codec)


def sha(content):
    return hashlib.sha256(content).hexdigest()


def ref(path, expected=None):
    path = path.resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError('Input escapes project')
    record = {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}
    if expected is not None and record['sha256'] != expected:
        raise ValueError(f'Input identity changed: {path}')
    return record


def save(path, content, check):
    if not path.resolve().is_relative_to(HERE.resolve()):
        raise ValueError('Output escapes isolated symbol batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        if parent.exists() and (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()):
            raise ValueError('Output traverses a link or junction')
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def save_json(path, data, check):
    save(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def save_png(path, image, check):
    stream = io.BytesIO()
    image.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as decoded:
        if (decoded.mode, decoded.size, decoded.tobytes()) != (image.mode, image.size, image.tobytes()):
            raise ValueError('PNG decoded pixels differ')


def evidence(start):
    """Follow local provenance, generation, prompt and reference-image sidecars.

    Historical absolute asset/reference paths are mapped into this checkout.
    Historical external config/host-output paths are retained in the generation
    record but are not relabelled as verified local evidence.
    """
    files, expanded = {}, set()

    def filename(value):
        if not isinstance(value, str):
            return None
        value = value.replace('\\', '/').split('#', 1)[0]
        for folder in ('assets/', 'references/', 'docs/'):
            offset = value.find(folder)
            if offset >= 0:
                return value[offset:]
        return None

    def add(value, expected=None, expand=True):
        name = filename(value)
        if name is None:
            return
        path = ROOT / name
        record = ref(path, expected)
        name = record['file']
        previous = files.setdefault(name, record)
        if previous != record:
            raise ValueError('Conflicting provenance hash')
        if not expand or name in expanded:
            return
        expanded.add(name)
        if path.suffix == '.json':
            visit(json.loads(path.read_bytes()))
        elif path.suffix.lower() == '.png':
            for suffix in ('.source.json', '.provenance.json'):
                sidecar = Path(str(path) + suffix)
                if sidecar.is_file():
                    add(sidecar.relative_to(ROOT).as_posix())

    def visit(node):
        if isinstance(node, dict):
            for key in ('file', 'source', 'path'):
                if isinstance(node.get(key), str) and filename(node[key]):
                    add(node[key], node.get('sha256'))
            if isinstance(node.get('prompt'), str) and filename(node['prompt']):
                add(node['prompt'], node.get('promptFileSha256'))
            for key, child in node.items():
                if key not in {'file', 'source', 'path', 'prompt'}:
                    if key == 'cutoutRegistry':
                        add(child['file'], child['sha256'], expand=False)
                    elif isinstance(child, str) and key in {
                        'generationRecord', 'sourceRecord', 'sourceReference', 'provenance',
                        'sourceProvenanceRecord', 'processor'}:
                        add(child)
                    else:
                        visit(child)
        elif isinstance(node, list):
            for child in node:
                visit(child)

    visit(start)
    return [files[key] for key in sorted(files)]


def own_art(symbol):
    filename, expected, angle = SELECTED[symbol]
    candidate = ref(ROOT / filename, expected)
    if symbol == '105':
        proof_path = ROOT / 'assets/native-client-ui/emblems-reference/cutouts.json'
        proof = next(record for record in json.loads(proof_path.read_bytes())['subjects']
                     if record['file'] == filename)
        if proof['sha256'] != expected:
            raise ValueError('Football cutout identity changed')
        origin = {'artwork': candidate, 'selectedCutoutRecord': proof, 'cutoutRegistry': ref(proof_path)}
        mother = ROOT / proof['source']['file']
        ref(mother, proof['source']['sha256'])
        x, y, _, _ = proof['sourceCell']
        a, b, c, d = proof['contentCropWithinCell']
        with Image.open(mother) as image:
            reconstructed = image.crop((x + a, y + b, x + c, y + d))
    else:
        proof_path = ROOT / (filename + '.provenance.json')
        proof = json.loads(proof_path.read_bytes())
        if (proof['file'], proof['sha256']) != (filename, expected):
            raise ValueError('Painted icon identity changed')
        origin = {'artwork': candidate, 'provenance': ref(proof_path), 'provenanceRecord': proof}
        mother = ROOT / proof['derivedFrom']['file']
        ref(mother, proof['derivedFrom']['sha256'])
        operation = proof['operation']
        with Image.open(mother) as image:
            content = image.crop(operation['sourceContentRect'])
            size = tuple(round(axis * operation['uniformScale']) for axis in content.size)
            reconstructed = Image.new('RGBA', (proof['width'], proof['height']))
            reconstructed.alpha_composite(content.convert('RGBa').resize(size, Image.Resampling.LANCZOS)
                                           .convert('RGBA'), tuple(operation['placementPx']))
    verified = evidence(origin)
    with Image.open(ROOT / filename) as image:
        extrema = image.getchannel('A').getextrema() if image.mode == 'RGBA' else None
        if image.mode != 'RGBA' or extrema[0] != 0 or extrema[1] < 200:
            raise ValueError('Own art must contain genuine transparent alpha')
        if (image.mode, image.size, image.tobytes()) != (
                reconstructed.mode, reconstructed.size, reconstructed.tobytes()):
            raise ValueError('Own painted candidate does not reconstruct from its actual mother')
        painted = image.copy()
    rotation = None
    if angle:
        painted = painted.convert('RGBa').rotate(angle, Image.Resampling.BICUBIC, expand=True).convert('RGBA')
        rotation = {'angleDegreesCounterclockwise': angle, 'expand': True,
                    'resampler': 'premultiplied-alpha BICUBIC',
                    'purpose': 'Turn the complete original rose so its bloom is above its downward stem',
                    'subjectPartsDeleted': False, 'componentRedrawn': False}
    return painted, origin, verified, rotation


def fit(picture, size):
    # Use every nonzero alpha pixel of our artwork, not the reference silhouette.
    bounds = picture.getchannel('A').getbbox()
    if bounds is None:
        raise ValueError('Own art is empty')
    cropped = picture.crop(bounds)
    scale = min(size[0] / cropped.width, size[1] / cropped.height)
    extent = tuple(max(1, round(axis * scale)) for axis in cropped.size)
    position = tuple((total - part) // 2 for total, part in zip(size, extent, strict=True))
    result = Image.new('RGBA', size)
    result.alpha_composite(cropped.convert('RGBa').resize(extent, Image.Resampling.LANCZOS).convert('RGBA'), position)
    return result, {'type': 'complete nonzero own-alpha subject, uniform centered native-frame fit',
                    'sourceAlphaNonzeroBBox': list(bounds), 'uniformScale': scale,
                    'scaledSize': list(extent), 'placementPx': list(position),
                    'resampler': 'premultiplied-alpha LANCZOS', 'sourceAlphaReused': False,
                    'sourcePixelsReused': False, 'subjectClipped': False, 'newModelGeneration': False}


def nonpixel_equal(original, output, frame):
    start, length = frame['pixelDataOffset'], frame['pixelByteLength']
    if (len(original) != len(output) or original[:start] != output[:start]
            or original[start + length:] != output[start + length:]):
        raise ValueError('Native declaration, offsets, mode or nonpixel bytes changed')


def contact(items, check):
    sheet = Image.new('RGB', (700, 330), '#eee6d4')
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((0, 165, 699, 329), fill='#173e36')
    for index, item in enumerate(items):
        frame = item['frames'][0]
        with Image.open(ROOT / frame['file']) as source:
            rgba = source.convert('RGBA')
        for y, color in ((0, '#244c3e'), (165, '#fff4df')):
            x = 20 + index * 230
            draw.text((x, y + 10), f"{item['sourceId']} / 1x + 4x / review pending", fill=color)
            # Individual raw frames are shown without assuming the declared canvas
            # is a proven render clipping window; raw source offsets are labelled.
            sheet.paste(rgba, (x + 4, y + 48), rgba)
            enlarged = rgba.resize((rgba.width * 4, rgba.height * 4), Image.Resampling.NEAREST)
            sheet.paste(enlarged, (x + 66, y + 40), enlarged)
            draw.text((x, y + 132), f"{rgba.width}x{rgba.height} offset={frame['frameOffset']}", fill=color)
    path = HERE / 'contact-native-light-dark.png'
    save_png(path, sheet, check)
    return ref(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Replay bytes and pixels without writing')
    check = parser.parse_args().check
    plan = json.loads(PLAN.read_bytes())
    planned = {record['sourceId']: record for record in plan['resources'] if record['sourceId'] in SELECTED}
    if set(planned) != set(SELECTED) or plan['sourceArchive']['sha256'] != ARCHIVE_SHA:
        raise ValueError('Pinned source plan scope changed')
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned source archive changed')
    sources, items = [], []
    with zipfile.ZipFile(ARCHIVE) as archive:
        for symbol in SELECTED:
            record = planned[symbol]
            member = PREFIX + record['nativePath']
            original = archive.read(member)
            if sha(original) != SOURCE_SHAS[symbol] or record['sourceSha256'] != SOURCE_SHAS[symbol]:
                raise ValueError('Original expression IMG differs from pinned source')
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                    or metadata['frameCount'] != 1 or len(metadata['frames']) != 1
                    or metadata['declaredCanvas'] != record['declaredCanvas']):
                raise ValueError('Unexpected single-frame DIMG declaration')
            native = metadata['frames'][0]
            source_frame = record['frames'][0]
            if (native['index'], native['width'], native['height'], native['frameOffset'], native['pixelMode'], native['empty']) != (
                    0, source_frame['width'], source_frame['height'], source_frame['frameOffset'], 3, False):
                raise ValueError('Source geometry, index, offset or mode differs from source plan')
            start = native['pixelDataOffset']
            source_pixels = codec.reader.decode_frame_pixels(original[start:start + native['pixelByteLength']],
                                                           native['pixelMode'], native['width'], native['height'])
            if sha(source_pixels) != source_frame['rgbaSha256']:
                raise ValueError('Source decoded frame differs from source plan')
            painted, origin, verified, rotation = own_art(symbol)
            fitted, operation = fit(painted, (native['width'], native['height']))
            output, _, decoded = codec.replace_frames(original, {0: fitted})
            nonpixel_equal(original, output, native)
            if sha(output) == sha(original) or zlib.decompress(zlib.compress(output)) != output:
                raise ValueError('Replacement identity or compression roundtrip invalid')
            out_meta, _ = codec.reader.inspect_dimg(output, metadata_only=True)
            if (out_meta['version'], out_meta['directions'], out_meta['declaredCanvas']) != (
                    metadata['version'], metadata['directions'], metadata['declaredCanvas']):
                raise ValueError('Encoded source declaration changed')
            if len(decoded) != 1:
                raise ValueError('Replacement frame count changed')
            _, picture = decoded[0]
            if picture.getchannel('A').getextrema()[0] != 0 or picture.getchannel('A').getextrema()[1] < 8:
                raise ValueError('Decoded native symbol has no genuine visible alpha')
            patch = HERE / 'patch' / record['nativePath']
            preview = HERE / 'decoded' / f'{symbol}.png'
            save(patch, output, check)
            save_png(preview, picture, check)
            frame = {**ref(preview), 'index': 0, 'sourceFrameIndex': 0, 'empty': False,
                     'width': native['width'], 'height': native['height'], 'pixelMode': 3,
                     'frameOffset': native['frameOffset'], 'decodedRgbaSha256': sha(picture.tobytes()),
                     'alphaExtrema': list(picture.getchannel('A').getextrema()), 'derivedFrom': origin,
                     'operation': operation, 'rigidRotation': rotation, 'sourceFrameDurationMs': None}
            source = {'nativePath': record['nativePath'], 'sourceId': symbol, 'sourceSha256': sha(original),
                      'sourceLoose': True, 'sourcePacked': False, 'sourceArchiveMember': member,
                      'metadata': metadata, 'sourcePlanningRecord': record, 'ownArtwork': origin,
                      'verifiedPaintEvidenceFiles': verified}
            item = {**ref(patch), 'nativePath': record['nativePath'], 'sourceId': symbol,
                    'sourceSha256': sha(original), 'sourceLoose': True, 'sourcePacked': False,
                    'sourceDeclaredCanvas': metadata['declaredCanvas'], 'frames': [frame],
                    'verifiedPaintEvidenceFiles': verified, 'technicalFormatVerified': True,
                    'nonpixelSourceBytesPreserved': True, 'sourceFrameOrderPreserved': True,
                    'sourceAlphaReused': False, 'sourcePixelsReused': False,
                    'sourceFrameDurationMs': None, 'nativeTimingVerified': False,
                    'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False}
            sources.append(source)
            items.append(item)
    contract_path = HERE / 'source-contract.json'
    save_json(contract_path, {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
                             'sourceArchive': ref(ARCHIVE), 'sourcePlan': ref(PLAN), 'items': sources,
                             'sourceArchiveExecuted': False, 'providedClientMutated': False,
                             'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    manifest = {'schemaVersion': 1, 'scope': 'Three original painted native chat symbols: football, upright rose, envelope',
                'sourceContract': ref(contract_path), 'items': items, 'convertedNativeResourceCount': 3,
                'sourcePositions': 3, 'singleFrameNativeResources': 3, 'exportDensity': 1,
                'sourceIds': list(SELECTED), 'newModelGeneration': False, 'art_source': 'existing',
                'nativeBuildInvokesImageModel': False, 'converterSources': [ref(Path(__file__).resolve()),
                    ref(ROOT / 'scripts/native-ui-format.py'), ref(ROOT / 'scripts/inspect-reference-dimg.py')],
                'pillowVersion': PILLOW_VERSION, 'nativeFrameStructurePreserved': True,
                'nonpixelSourceBytesPreserved': True, 'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'preview': contact(items, check), 'sourceTimingVerified': False, 'sourceFrameDurationMs': None,
                'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False,
                'allEmotionArtComplete': False, 'allUiArtComplete': False, 'fullGameArtComplete': False,
                'installedToClient': False, 'providedClientMutated': False}
    save_json(HERE / 'manifest.json', manifest, check)
    save(HERE / 'README.md', (
        '# 道家 Q 版原生聊天符号（三件候选）\n\n'
        '已将现有原创足球、单枝玫瑰、信封分别转换为原生表情105、111、120。'
        '保留固定ZIP中的原DIMG非像素字节、尺寸、模式、位置顺序和原始偏移；'
        '使用自己的真实Alpha。玫瑰完整逆时针旋转45度，使花头朝上、花茎朝下，'
        '然后等比缩入原10×19帧。没有删除花或叶，没有复用原画Alpha。\n\n'
        '所有来源、母图、生成记录、历史提示词和中间参考记录由source-contract.json中的'
        'verifiedPaintEvidenceFiles记录和逐项核验；各候选已从真实母图重建像素核对。'
        '本次没有模型生成调用。实际模型/质量以历史记录为准，未知仍为空。\n\n'
        '预览同时提供浅色/深色底的1倍和4倍原生解码结果。'
        '三件皆为单帧；原运行时序、运行分支和用户视觉确认仍待验。'
        '本目录的安装状态只描述独立候选导出，实际安装以交付回执为准。'
        '其余165个表情路径与589个原位置尚未因此补齐，完整UI与整款美术未完成。\n\n'
        '重放：使用带Pillow的Python运行 `scripts/build-native-emotion-symbols.py --check`；'
        '该模式不写文件。\n').encode('utf-8'), check)
    print(json.dumps({'nativeResources': len(items), 'sourcePositions': 3, 'replay': check,
                      'verifiedPaintEvidenceFiles': len({e['file'] for item in items for e in item['verifiedPaintEvidenceFiles']}),
                      'originalProgramsExecuted': False, 'installed': False}))


if __name__ == '__main__':
    main()
