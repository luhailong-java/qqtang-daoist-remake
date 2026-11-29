"""Convert complete own-alpha effect sequences; record source-alpha skins as pending."""
import argparse
import io
import json
from collections import defaultdict
from importlib import util
from pathlib import Path
import zlib
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-effects/world-v1'
REPORT = ROOT / 'docs/NATIVE_EFFECT_WORLD_20261116.json'
DOC = ROOT / 'docs/NATIVE_EFFECT_WORLD_20261116.md'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
INPUTS = (('assets/effects/flames/manifest.json', 'resources'),
          ('assets/effects/states/manifest.json', 'resources'),
          ('assets/effects/bubbles/manifest.json', 'clips'))
spec = util.spec_from_file_location('effect_native_helpers', ROOT / 'scripts/build-native-map-art.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
codec = base.codec


def save(path, content, check):
    if path.resolve() not in (REPORT.resolve(), DOC.resolve()) and not path.resolve().is_relative_to(HERE.resolve()):
        raise ValueError('Effect output escaped its isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT.parent:
            break
        if parent.exists() and (parent.is_symlink() or getattr(parent.stat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Effect output traverses a reparse point')
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Effect byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def save_json(path, value, check):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode(), check)


def save_png(path, picture, check):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)


def reconstruct(frame):
    """Use only the declared own mother crop/scale; original alpha is not an input."""
    operation = frame['operation']
    if operation['type'] not in ('measured-cell-crop-uniform-fit-centred', 'cell-crop-uniform-fit-bottom-align'):
        raise ValueError('No supported whole-own-alpha paint reconstruction')
    mother = frame['derivedFrom']
    base.ref(ROOT / mother['file'], mother['sha256'])
    with Image.open(ROOT / mother['file']) as image:
        if image.mode != 'RGBA':
            raise ValueError('Own effect mother must be genuine RGBA')
        cell = image.crop(operation['sourceCellRect'])
    content = cell.crop(operation['contentBoxWithinCell'])
    scale = operation['uniformScale']
    fitted = content.convert('RGBa').resize((round(content.width * scale), round(content.height * scale)),
                                           Image.Resampling.LANCZOS).convert('RGBA')
    result = Image.new('RGBA', (frame['width'], frame['height']))
    result.alpha_composite(fitted, tuple(operation['placementPx']))
    return result


def original_resource(resource, package, entries):
    first = next(frame for frame in resource['frames'] if not frame.get('empty', False))
    source_filename = resource.get('sourceRecord') or first['sourceReferenceRecord']
    source_record = json.loads((ROOT / source_filename).read_bytes())
    path = source_record['packagePath'].replace('\\', '/')
    declared = resource.get('sourcePackagePath') or first.get('sourcePackagePath')
    if declared and declared.replace('\\', '/') != path:
        raise ValueError('Effect path differs from its explicit original decode record')
    entry = entries[path.casefold()]
    if 'entry' in source_record and source_record['entry'] != entry:
        raise ValueError('Effect original package entry changed')
    original, compressed_sha = codec.reader.unpack_resource(package, entry)
    if base.sha(original) != source_record['resourceSha256']:
        raise ValueError('Effect source bytes differ from the original decode record')
    recorded_compressed = source_record.get('compressedSha256', source_record.get('compressedStreamSha256'))
    if recorded_compressed and compressed_sha != recorded_compressed:
        raise ValueError('Effect source compressed stream changed')
    metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
    old = source_record['dimg']
    if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength'] or
            any(metadata[key] != old[key] for key in ('version', 'frameCount', 'directions', 'declaredCanvas'))):
        raise ValueError('Original effect framing changed or has unhandled bytes')
    for before, after in zip(old['frames'], metadata['frames'], strict=True):
        if any(before.get(key) != after.get(key) for key in ('index', 'frameOffset', 'width', 'height', 'pixelMode', 'empty', 'encodedPixelSha256')):
            raise ValueError('Effect original per-frame geometry changed')
    return path, entry, original, metadata, base.ref(ROOT / source_filename), source_record


def candidate_frames(resource, metadata):
    records = {frame['frameIndex']: frame for frame in resource['frames']}
    if len(records) != len(resource['frames']) or list(records) != [frame['index'] for frame in metadata['frames']]:
        raise ValueError('Effect requires every original position in the original order')
    if resource['frameCount'] != metadata['frameCount']:
        raise ValueError('Effect candidate/source position counts differ')
    pictures, origins, evidence = {}, {}, {}
    for native in metadata['frames']:
        frame = records[native['index']]
        if native['empty']:
            if not frame.get('empty', False):
                raise ValueError('Original structural empty was painted')
            continue
        if frame.get('empty', False) or native['pixelMode'] != 3:
            raise ValueError('Effect candidate has missing content or unsupported original mode')
        original_frame = frame['sourceFrame']
        if any(original_frame.get(key) != native.get(key) for key in ('index', 'frameOffset', 'width', 'height', 'pixelMode', 'empty', 'encodedPixelSha256')):
            raise ValueError('Effect candidate is registered to different native geometry')
        base.ref(ROOT / frame['file'], frame['sha256'])
        if (frame['exportDensity'], frame['width'], frame['height']) != (4, native['width'] * 4, native['height'] * 4):
            raise ValueError('Effect candidate is not the complete registered density4 frame')
        reconstructed = reconstruct(frame)
        with Image.open(ROOT / frame['file']) as image:
            if image.mode != 'RGBA' or image.size != reconstructed.size or image.tobytes() != reconstructed.tobytes():
                raise ValueError('Effect frame does not reconstruct from its actual own-alpha mother')
            if image.getchannel('A').getextrema()[0] != 0 or image.getchannel('A').getextrema()[1] < 8:
                raise ValueError('Effect frame has no genuine visible own alpha')
            pictures[native['index']] = image.convert('RGBa').resize((native['width'], native['height']), Image.Resampling.LANCZOS).convert('RGBA')
        provenance_path = ROOT / (frame['file'] + '.provenance.json')
        provenance = json.loads(provenance_path.read_bytes())
        if (provenance['file'], provenance['sha256'], provenance['derivedFrom']) != (frame['file'], frame['sha256'], frame['derivedFrom']):
            raise ValueError('Effect candidate provenance changed')
        proof = {'candidate': frame, 'provenanceRecord': base.ref(provenance_path),
                 'paintedProvenanceRecord': provenance,
                 'generationRecord': base.ref(ROOT / frame['derivedFrom']['generationRecord'])}
        evidence.update({entry['file']: entry for entry in base.evidence_files(proof)})
        origins[native['index']] = {'paintedCandidate': proof, 'sourceAlphaReused': False, 'sourceRgbReused': False,
                                   'ownMotherPixelsReconstructedExactly': True,
                                   'operation': {'type': 'whole registered density4 effect frame to native1x',
                                                 'uniformScale': 0.25, 'inputSize': [frame['width'], frame['height']],
                                                 'outputSize': [native['width'], native['height']],
                                                 'resampler': 'premultiplied-alpha LANCZOS', 'alphaCropPerformed': False,
                                                 'inventoryFitPerformed': False, 'newModelGeneration': False},
                                   'limitations': frame.get('limitations', []), 'warnings': frame.get('warnings', [])}
    groups = defaultdict(set)
    for frame in metadata['frames']:
        if not frame['empty']:
            groups[(frame['width'], frame['height'], frame['pixelMode'], frame['encodedPixelSha256'])].add(base.sha(pictures[frame['index']].tobytes()))
    if any(len(values) != 1 for values in groups.values()):
        raise ValueError('Original identical effect raster class was replaced with different poses')
    return pictures, origins, evidence


def contact(resources, check):
    board = Image.new('RGB', (1600, len(resources) * 360), '#eee6d4')
    draw = ImageDraw.Draw(board)
    for row, resource in enumerate(resources):
        y = row * 360
        draw.rectangle((0, y + 180, 1599, y + 359), fill='#173e36')
        for dy, ink in ((0, '#244c3e'), (180, '#fff4df')):
            draw.text((8, y + dy + 5), f"{resource['nativePath']} / original linear positions / timing and visual pending", fill=ink)
            for frame in resource['frames']:
                x = 10 + frame['index'] * 175
                draw.text((x, y + dy + 28), f"f{frame['index']} offset{tuple(frame['frameOffset'])}", fill=ink)
                if frame['empty']:
                    draw.text((x, y + dy + 50), 'structural empty', fill=ink)
                else:
                    with Image.open(ROOT / frame['file']) as picture:
                        board.paste(picture, (x + 4, y + dy + 50), picture)
    target = HERE / 'contact-native-light-dark.png'
    save_png(target, board, check)
    return base.ref(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    with ARCHIVE.open('rb') as stream:
        if base.hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned archive differs')
    package_path = ROOT / '.artifacts/reference-inputs/object.pkg'
    index_path = ROOT / '.artifacts/reference-inputs/object.idx'
    package, index = package_path.read_bytes(), index_path.read_bytes()
    with zipfile.ZipFile(ARCHIVE) as archive:
        if (archive.read(PREFIX + 'data/object.pkg'), archive.read(PREFIX + 'data/object.idx')) != (package, index):
            raise ValueError('Effect baseline differs from the fixed archive')
        loose = {member[len(PREFIX):].casefold(): member for member in archive.namelist() if member.startswith(PREFIX)}
        entries = {entry['path'].replace('\\', '/').casefold(): entry for entry in codec.reader.parse_index(index, len(package))['entries']}
        sources, resources, pending, evidence, inputs = [], [], [], {}, []
        for filename, key in INPUTS:
            inputs.append(base.ref(ROOT / filename))
            for resource in json.loads((ROOT / filename).read_bytes())[key]:
                path, entry, original, metadata, source_record, reference = original_resource(resource, package, entries)
                masked = [frame['frameIndex'] for frame in resource['frames'] if not frame.get('empty', False)
                          and frame.get('operation', {}).get('type') == 'generated-material-interior-RGB-resample-plus-original-frame-alpha']
                if masked:
                    pending.append({'nativePath': path, 'sourceResource': resource['sourceResource'],
                                    'sourceSha256': base.sha(original), 'sourceMetadata': metadata, 'sourceReference': source_record,
                                    'candidateManifest': base.ref(ROOT / filename), 'candidateFrameIndicesUsingOriginalAlpha': masked,
                                    'reason': 'existing-candidate-reuses-original-frame-alpha-skin',
                                    'requiredWork': 'Paint a complete independent own-alpha sequence; preserve original true empties and all native positions.',
                                    'exported': False})
                    continue
                try:
                    pictures, origins, item_evidence = candidate_frames(resource, metadata)
                except ValueError as error:
                    pending.append({'nativePath': path, 'sourceResource': resource['sourceResource'], 'sourceSha256': base.sha(original),
                                    'sourceReference': source_record, 'candidateManifest': base.ref(ROOT / filename),
                                    'reason': str(error), 'exported': False})
                    continue
                output, _, decoded = codec.replace_frames(original, pictures)
                base.unchanged_nonpixel(original, output, metadata['frames'])
                if output == original or zlib.decompress(zlib.compress(output)) != output:
                    raise ValueError('Effect own replacement identity or zlib roundtrip failed')
                if path.casefold() in loose and archive.read(loose[path.casefold()]) != original:
                    raise ValueError('Effect loose shadow differs from the pinned packed source')
                target = HERE / 'patch' / path
                save(target, output, check)
                frames, cache = {}, {}
                for native, picture in decoded:
                    key = (picture.size, base.sha(picture.tobytes()))
                    if key not in cache:
                        png = HERE / 'decoded' / path.removesuffix('.img') / f'{native["index"]:03}.png'
                        save_png(png, picture, check)
                        cache[key] = (base.ref(png), native['index'])
                    png_ref, alias = cache[key]
                    old = metadata['frames'][native['index']]
                    frames[native['index']] = {**png_ref, 'index': native['index'], 'sourceFrameIndex': native['index'], 'empty': False,
                                              'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                                              'frameOffset': native['frameOffset'], 'sourceEncodedPixelSha256': old['encodedPixelSha256'],
                                              'encodedPixelSha256': native['encodedPixelSha256'], 'decodedRgbaSha256': base.sha(picture.tobytes()),
                                              'alphaExtrema': list(picture.getchannel('A').getextrema()),
                                              'nativeRasterAliasOfSourceFrameIndex': alias if alias != native['index'] else None,
                                              'sourceFrameDurationMs': None, **origins[native['index']]}
                for native in metadata['frames']:
                    if native['empty']:
                        frames[native['index']] = {**{key: native[key] for key in ('index', 'width', 'height', 'pixelMode', 'frameOffset')},
                                                  'sourceFrameIndex': native['index'], 'empty': True}
                sources.append({'nativePath': path, 'sourceSha256': base.sha(original), 'sourcePackageEntry': entry,
                                'metadata': metadata, 'sourceReference': source_record, 'sourcePacked': True, 'sourceLoose': path.casefold() in loose})
                resources.append({**base.ref(target), 'nativePath': path, 'sourceResource': resource['sourceResource'],
                                  'sourceSha256': base.sha(original), 'sourcePacked': True, 'sourceLoose': path.casefold() in loose,
                                  'frames': [frames[frame['index']] for frame in metadata['frames']],
                                  'verifiedPaintEvidenceFiles': [item_evidence[key] for key in sorted(item_evidence)],
                                  'sourceFrameDurationMs': None, 'nativeTimingVerified': False, 'nativeEffectCompositionVerified': False,
                                  'mappingNotes': resource.get('mappingNotes'), 'sourceFrameOrderPreserved': True,
                                  'sourceAlphaReused': False, 'sourceRgbReused': False, 'ownMotherPixelsReconstructedExactly': True,
                                  'nonpixelSourceBytesPreserved': True, 'nativeEncodedRoundTripVerified': True,
                                  'packageCompressionRoundTripVerified': True, 'technicalFormatVerified': True,
                                  'alphaCropPerformed': False, 'inventoryFitPerformed': False,
                                  'visualAccepted': False, 'nativeRuntimeVerified': False, 'accepted': False})
                evidence.update(item_evidence)
    contract_path = HERE / 'source-contract.json'
    save_json(contract_path, {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
                             'sourcePackage': base.ref(package_path), 'sourceIndex': base.ref(index_path), 'items': sources}, check)
    visual_warnings = [
        {'nativePath': resource['nativePath'], 'sourceFrameIndex': frame['index'], 'id': warning,
         'value': frame['paintedCandidate']['candidate'].get('visibleAspectRatioRelativeError'),
         'threshold': 0.10 if warning == 'visible-proportions-differ-more-than-10-percent' else None,
         'sourcePaintedFile': frame['paintedCandidate']['candidate']['file'], 'resolved': False}
        for resource in resources for frame in resource['frames'] for warning in frame.get('warnings', [])]
    result = {'schemaVersion': 1, 'scope': 'Complete existing own-alpha native effect candidates; original-alpha skins excluded',
              'sourceContract': base.ref(contract_path), 'inputManifests': inputs, 'items': resources, 'pendingItems': pending,
              'convertedNativeResourceCount': len(resources), 'sourceFramePositions': sum(len(r['frames']) for r in resources),
              'decodedNonemptyPositions': sum(not frame['empty'] for r in resources for frame in r['frames']),
              'pendingNativeResourceCount': len(pending), 'sourceResourcesAudited': len(resources) + len(pending),
              'visualWarnings': visual_warnings,
              'verifiedPaintEvidenceFiles': [evidence[key] for key in sorted(evidence)], 'verifiedPaintEvidenceFileCount': len(evidence),
              'converterSources': [base.ref(Path(__file__).resolve()), base.ref(ROOT / 'scripts/build-native-map-art.py'), base.ref(ROOT / 'scripts/native-ui-format.py')],
              'pillowVersion': PILLOW_VERSION, 'newModelGeneration': False, 'nativeBuildInvokesImageModel': False,
              'sourceAlphaReused': False, 'sourceRgbReused': False, 'alphaCropPerformed': False, 'inventoryFitPerformed': False,
              'sourceFrameDurationMs': None, 'nativeTimingVerified': False, 'nativeEffectCompositionVerified': False,
              'visualAccepted': False, 'nativeRuntimeVerified': False, 'installedToClient': False,
              'providedClientMutated': False, 'allEffectArtComplete': False, 'preview': contact(resources, check)}
    save_json(HERE / 'manifest.json', result, check)
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'manifest': base.ref(HERE / 'manifest.json'),
              'sourceContract': base.ref(contract_path), 'convertedResources': len(resources),
              'sourcePositions': result['sourceFramePositions'], 'decodedNonemptyPositions': result['decodedNonemptyPositions'],
              'pendingItems': pending, 'verifiedPaintEvidenceFileCount': len(evidence),
              'visualWarnings': visual_warnings,
              'newImageModelCalls': 0, 'sourceProgramsExecuted': False, 'providedClientMutated': False,
              'nativeTimingVerified': False, 'nativeEffectCompositionVerified': False,
              'nativeRuntimeVerified': False, 'visualAccepted': False}
    save_json(REPORT, report, check)
    text = '\n'.join(['# 原生特效序列候选转换', '',
        f'2026-11-16。审查16组现有特效，实际导出{len(resources)}份原生资源／{result["sourceFramePositions"]}个原位置；{len(pending)}组继续待补。所有画稿、母图、来源哈希和完整帧注册逐项核对，没有新增模型调用，没有安装用户客户端或修改统一包。', '',
        '[机器记录](NATIVE_EFFECT_WORLD_20261116.json) · [原生清单](../assets/native-client-effects/world-v1/manifest.json) · [浅深底预览](../assets/native-client-effects/world-v1/contact-native-light-dark.png)', '',
        'flame1–9旧稿的operation为`generated-material-interior-RGB-resample-plus-original-frame-alpha`，明确使用原Alpha蒙皮，全部排除原生导出，须重绘完整自有Alpha。这不是缺少技术编码器；不能用包内原图轮廓冒充完整自有特效。', '',
        '成功项从真实生成母图按记录的裁片／等比缩放操作重建像素，逐字节核对既有RGBA帧，再对完整注册四倍帧整体降采样。原路径来自已记录的packagePath与原始资源SHA，未按数字推测路径。保留原帧顺序、尺寸、原偏移、模式、重复类与非像素字节，不以静态图填充缺帧，未知原时间保持null。', '',
        '原记录仍保留以下待验限制，没有数值通过阈值：', '',
        '- `alpha halo and source-relative scale not accepted`',
        '- `source frame offsets retained verbatim; renderer origin/sign not verified`',
        '- `breathing loop requires real playback and target-background review`',
        '- `shared-root projection, effect usage and timing unverified`',
        '- `actual background, decay readability and neighboring-cell overlap need playback review`', '',
        '现有候选的数值警告仍未解决：' + '\n'.join(
            f"\n- `{warning['id']}`：`{warning['nativePath']}` 原位置{warning['sourceFrameIndex']}，值{warning['value']}，阈值{warning['threshold']}，画稿`{warning['sourcePaintedFile']}`。"
            for warning in visual_warnings), '',
        'magic3／13／40／41的资源名与eff组合关联含数字名对应推断，原渲染器查找、混合、层级与时间尚未核实；两弧仅是救援的两个资源部分，不能称整套救援完成。magic13旧v2母图以及救援两弧的请求留白未全部达到，Alpha≥8格边清楚也不将留白或组合改记通过。', '',
        '完整特效、原时序、运行、手游与用户画面验收继续待证。重放使用带Pillow的Python执行 `python -B scripts/build-native-effect-art.py --check`；该模式不写文件。', ''])
    save(DOC, text.encode(), check)
    save(HERE / 'README.md', ('# 原生特效候选\n\n本目录只含通过自身RGBA与完整原位置核对的序列。原Alpha蒙皮旧稿排除；运行、时间、组合和用户视觉仍待证。\n\n[交付及限制](../../../docs/NATIVE_EFFECT_WORLD_20261116.md) · [清单](manifest.json) · [浅深底预览](contact-native-light-dark.png)\n').encode(), check)
    print(json.dumps({'nativeResources': len(resources), 'sourcePositions': result['sourceFramePositions'],
                      'pendingResources': len(pending), 'pendingReasons': [p['reason'] for p in pending],
                      'verifiedPaintEvidenceFiles': len(evidence), 'pixelReplay': check, 'installed': False}))


if __name__ == '__main__':
    main()
