"""Prepare verified full-source wall-brick texture repairs, without generating art.

This isolated batch never alters the frozen PVE/family batches, bundle, client
or source alpha. Native export requires a real own mother image and metadata.
"""
import argparse
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-maps/pve-brick-repair-v1'
PLAN = ROOT / 'docs/native-map-pve-brick-repair-plan-20261116.json'
DOC = ROOT / 'docs/NATIVE_PVE_BRICK_REPAIR_20261116.md'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PRODUCTION = ROOT / 'assets/maps/production-index.json'
PRODUCTION_SHA = 'b13b26b3ad21a4ce4d30e84806a3adadb0f1cd9278f207f7b81ce432ffe8709f'
PREFIX = 'QQTang-Local/runtime/client-patched/'
IDS = tuple(range(18217, 18229))
spec = util.spec_from_file_location('pve_brick_codec', ROOT / 'scripts/native-ui-format.py')
codec = util.module_from_spec(spec)
spec.loader.exec_module(codec)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path, expected=None):
    path = path.resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError('PVE repair input escaped checkout')
    record = {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}
    if expected is not None and record['sha256'] != expected:
        raise ValueError('PVE repair input SHA differs')
    return record


def save(path, data, check):
    if path.resolve() not in (PLAN.resolve(), DOC.resolve()) and not path.resolve().is_relative_to(HERE.resolve()):
        raise ValueError('PVE repair output escaped new isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        if parent.exists() and (parent.is_symlink() or parent.is_junction()):
            raise ValueError('PVE repair output traverses link')
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'PVE repair byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, value, check):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def save_png(path, picture, check):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)


def export_native(records, check):
    job = json.loads((HERE / 'generation-jobs.json').read_bytes())['jobs'][0]
    mother_ref, generation_ref = ref(ROOT / job['motherOutput']), ref(ROOT / job['generationRecordOutput'])
    generation = json.loads((ROOT / generation_ref['file']).read_bytes())
    if (generation['file'], generation['sha256']) != (mother_ref['file'], mother_ref['sha256']):
        raise ValueError('Opaque brick mother differs from actual generation record')
    prompt = generation['prompt']
    ref(ROOT / prompt['file'], prompt['sha256'])
    submitted = generation['submission']
    ref(ROOT / submitted['file'], submitted['sha256'])
    submission = json.loads((ROOT / submitted['file']).read_bytes())
    if (submission['tool'] != 'image_gen.imagegen' or submission['input']['transparent_background'] is not False
            or submission['input']['prompt'] != (ROOT / prompt['file']).read_text('utf-8')):
        raise ValueError('Actual opaque brick job prompt/transparent parameter differs')
    if [ref(Path(name)) for name in submission['input']['referenced_image_paths']] != job['referencesInActualAttachmentOrder']:
        raise ValueError('Actual brick source/style PNG attachment hashes/order differ')
    if [{k: row[k] for k in ('file', 'sha256')} for row in generation['references']] != job['referencesInActualAttachmentOrder']:
        raise ValueError('Brick generation references differ from actual submission')
    ref(ROOT / generation['returnedMetadata']['file'], generation['returnedMetadata']['sha256'])
    evidence_spec = util.spec_from_file_location('pve_brick_evidence', ROOT / 'scripts/build-native-ready-world.py')
    helper = util.module_from_spec(evidence_spec)
    evidence_spec.loader.exec_module(helper)
    # The global production index is source data for all 773 elements, including
    # unrelated retired reference PNGs. Hash it without pretending those other
    # elements are paint inputs to this twelve-cell generation.
    verified = {r['file']: r for r in helper.paint_evidence({'generationRecord': generation_ref,
                'actualPromptRecord': generation['prompt']})}
    expanded_generations = set()
    while True:
        additions = []
        for row in list(verified.values()):
            if row['file'].lower().endswith('.png'):
                sidecar = ROOT / (row['file'] + '.generation.json')
                if sidecar.is_file() and sidecar not in expanded_generations:
                    expanded_generations.add(sidecar)
                    additions.extend(helper.paint_evidence({'generationRecord': ref(sidecar)}))
            elif row['file'].endswith('.generation.json'):
                record = json.loads((ROOT / row['file']).read_bytes())
                if isinstance(record.get('prompt'), dict):
                    additions.append(ref(ROOT / record['prompt']['file'], record['prompt']['sha256']))
        fresh = [row for row in additions if row['file'] not in verified]
        if not fresh:
            break
        verified.update({row['file']: row for row in fresh})
    evidence = [verified[key] for key in sorted(verified)]
    package_path, index_path = ROOT / '.artifacts/reference-inputs/object.pkg', ROOT / '.artifacts/reference-inputs/object.idx'
    package = package_path.read_bytes()
    resources, native_sources, native_hashes = [], [], set()
    comparison = Image.new('RGB', (4 * 400, 3 * 215), '#eee4cf')
    draw = ImageDraw.Draw(comparison)
    with Image.open(ROOT / mother_ref['file']) as mother:
        if (mother.mode not in ('RGB', 'RGBA') or list(mother.size) != generation['nativeSize']
                or mother.width % 4 or mother.height % 3 or mother.width // 4 != mother.height // 3):
            raise ValueError('Opaque wall mother needs exact 4x3 square-cell native geometry')
        own_mother = mother.convert('RGBA')
        if own_mother.getchannel('A').getextrema() != (255, 255):
            raise ValueError('Wall artwork must itself be fully opaque; never fill from source alpha')
        unit = mother.width // 4
        for slot, source in enumerate(records):
            element_id = source['elementId']
            original, _ = codec.reader.unpack_resource(package, source['sourcePackageEntry'])
            if sha(original) != source['sourceSha256']:
                raise ValueError('Original wall source changed before encoding')
            before = source['metadata']
            frame = before['frames'][0]
            width, height = frame['width'], frame['height']
            rect = [slot % 4 * unit, slot // 4 * unit, (slot % 4 + 1) * unit, (slot // 4 + 1) * unit]
            cell = own_mother.crop(rect)
            cell_path = HERE / 'painted-cells' / f'{element_id}.png'
            save_png(cell_path, cell, check)
            density4 = cell.convert('RGBa').resize((width * 4, height * 4), Image.Resampling.LANCZOS).convert('RGBA')
            full_path = HERE / 'full-frames-density4' / f'{element_id}-000.png'
            save_png(full_path, density4, check)
            replacement = density4.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
            encoded, _, _ = codec.replace_frames(original, {0: replacement})
            start, length = frame['pixelDataOffset'], frame['pixelByteLength']
            if (len(original) != len(encoded) or original[:start] != encoded[:start]
                    or original[start + length:] != encoded[start + length:] or original == encoded):
                raise ValueError('Wall source nonpixel metadata changed or original art was retained')
            after, _ = codec.reader.inspect_dimg(encoded, metadata_only=True)
            result = codec.decode_native_frame(encoded, after['frames'][0])
            source_decoded = codec.decode_native_frame(original, frame)
            source_alpha, own_alpha = source_decoded.getchannel('A'), result.getchannel('A')
            source_bbox = source_alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
            own_bbox = own_alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
            alpha_matches = (source_alpha.getextrema() == own_alpha.getextrema() == (255, 255)
                             and source_bbox == own_bbox == (0, 0, width, height))
            if not alpha_matches:
                raise ValueError('Encoded own wall alpha class/envelope differs from opaque full original frame')
            native_hashes.add(sha(result.tobytes()))
            patch_path = HERE / 'patch' / source['nativePath']
            save(patch_path, encoded, check)
            decoded_path = HERE / 'decoded' / f'{element_id}-000.png'
            save_png(decoded_path, result, check)
            provenance = {'schemaVersion': 1, **ref(full_path), 'elementId': element_id, 'sourceFrameIndex': 0,
                'mother': mother_ref, 'generationRecord': generation_ref, 'paintedCell': ref(cell_path),
                'operation': {'type': 'complete opaque own wall cell, full density4 registration then native downsample',
                    'sourceCellRectLTRB': rect, 'motherCellSize': list(cell.size), 'motherActualMode': mother.mode,
                    'ownOpaqueAlphaComesFromPngRgbSemantics': mother.mode == 'RGB', 'sourceAlphaPlaneCopied': False,
                    'density4FullSize': [width * 4, height * 4], 'density4UniformScale': width * 4 / unit,
                    'nativeUniformScale': .25, 'sourceFrameSize': [width, height], 'sourceFrameOffsetRaw': frame['frameOffset'],
                    'placementPx': [0, 0], 'resampler': 'premultiplied-alpha LANCZOS', 'fitOrMaskApplied': False,
                    'sourceMapElemOffsetRaw': source['mapElemOffsetRaw'], 'sourceFootprintCells': source['footprintCells'],
                    'sourceGridAttr': source['gridAttr'], 'newModelGeneration': False},
                'visualAccepted': False, 'textureJoinsVerified': False}
            proof = Path(str(full_path) + '.provenance.json')
            save_json(proof, provenance, check)
            warnings = ['source-region-classification-not-visually-accepted', 'texture-joins-not-yet-verified',
                        'map-family-path-is-candidate-not-runtime-lookup-proof']
            resources.append({**ref(patch_path), 'elementId': element_id, 'family': 'pve', 'nativePath': source['nativePath'],
                'sourceSha256': source['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False,
                'sourceDeclaredCanvas': before['declaredCanvas'], 'declaredFramePositions': 1, 'decodedNonemptyPositions': 1,
                'mapElemOffsetRaw': source['mapElemOffsetRaw'], 'footprintCells': source['footprintCells'], 'gridAttr': source['gridAttr'],
                'frames': [{**ref(decoded_path), 'index': 0, 'empty': False, 'width': width, 'height': height,
                    'pixelMode': after['frames'][0]['pixelMode'], 'frameOffset': after['frames'][0]['frameOffset'],
                    'decodedRgbaSha256': sha(result.tobytes()), 'encodedPixelSha256': after['frames'][0]['encodedPixelSha256'],
                    'derivedFrom': {'fullRegisteredOwnFrame': ref(full_path), 'provenance': ref(proof),
                                    'mother': mother_ref, 'generationRecord': generation_ref}, 'sourceFrameDurationMs': None}],
                'sourceAlphaClassAndEnvelopeVerified': True, 'nonpixelSourceBytesPreserved': True,
                'nativeDecodedAlphaAudit': {'sourceAlphaExtrema': list(source_alpha.getextrema()),
                    'nativeDecodedAlphaExtrema': list(own_alpha.getextrema()), 'threshold': 8,
                    'sourceAlpha8BoundingBox': list(source_bbox), 'nativeAlpha8BoundingBox': list(own_bbox),
                    'originalFullFrameSize': [width, height], 'classAndEnvelopeMatch': alpha_matches},
                'visualAlphaWarnings': [], 'nativeDecodedAlphaClassAndEnvelopeMatchSource': alpha_matches,
                'defaultInstallEligibilityVerifiedAfterNativeEncoding': alpha_matches,
                'knownMaterialClassificationIssues': [],
                'sourceRgbReused': False, 'sourceAlphaReused': False, 'oldSamePathCandidateSuperseded': True,
                'supersededCandidateKnownIssue': source['oldCandidateKnownIssue'],
                'supersededCandidateWarnings': ['source-region-classification-not-visually-accepted',
                    'original-alpha-resolution-resampled-not-native-HD-contour', 'texture-joins-not-yet-verified'],
                'artworkWarnings': warnings, 'defaultInstallEligible': True, 'nativeRuntimeVerified': False,
                'worldAttachmentVerified': False, 'sourceTimingVerified': False, 'visualAccepted': False, 'accepted': False})
            native_sources.append({**source, 'sourcePacked': True, 'sourceLoose': False})
            x, y = slot % 4 * 400, slot // 4 * 215
            with Image.open(ROOT / source['sourcePng']['file']) as source_picture:
                comparison.paste(source_picture.convert('RGB').resize((160, 160), Image.Resampling.NEAREST), (x + 12, y + 28))
            comparison.paste(result.convert('RGB').resize((160, 160), Image.Resampling.NEAREST), (x + 210, y + 28))
            draw.text((x + 8, y + 7), f'{element_id} source / own native40', fill='#3a3125')
            draw.text((x + 8, y + 195), f'off{frame["frameOffset"]} grid{source["gridAttr"]}', fill='#3a3125')
    if len(native_hashes) != 12:
        raise ValueError('Different original wall texture states collapsed to identical own native pixels')
    preview = HERE / 'candidate-contact.png'
    save_png(preview, comparison, check)
    native_contract = HERE / 'native-source-contract.json'
    save_json(native_contract, {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA, 'sourceArchive': ref(ARCHIVE),
        'sourcePackage': ref(package_path), 'sourceIndex': ref(index_path), 'sourceRecords': ref(HERE / 'source-contract.json'),
        'items': native_sources, 'sourceResources': 12, 'declaredFramePositions': 12, 'decodedNonemptyPositions': 12,
        'verifiedPaintEvidenceFiles': evidence, 'sourceAlphaReused': False, 'sourceRgbReused': False,
        'providedClientMutated': False, 'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    manifest = {'schemaVersion': 1, 'scope': 'Twelve same-path PVE wall-texture corrections replacing misclassified floor candidates',
        'sourceContract': ref(native_contract), 'items': resources, 'convertedNativeResources': 12,
        'declaredFramePositions': 12, 'decodedNonemptyPositions': 12, 'independentSourceRgbaClasses': 12,
        'independentOwnNativeRgbaClasses': 12, 'logicalSourceResourceDenominatorIncrease': 0,
        'defaultInstallNativePaths': [r['nativePath'] for r in resources], 'defaultInstallNativeResourceCount': 12,
        'previews': [ref(preview)], 'verifiedPaintEvidenceFiles': evidence,
        'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/native-ui-format.py'),
                            ref(ROOT / 'scripts/inspect-reference-dimg.py'), ref(ROOT / 'scripts/build-native-ready-world.py')],
        'sourceAlphaClassAndEnvelopeVerified': True, 'sourceAlphaReused': False, 'sourceRgbReused': False,
        'nonpixelSourceBytesPreserved': True, 'imageModelInvokedByConverter': False,
        'frozenPveBatchEdited': False, 'frozenFamiliesBatchEdited': False, 'collisionOrIdEdited': False,
        'textureJoinsVerified': False, 'worldAttachmentVerified': False, 'nativeRuntimeVerified': False,
        'sourceTimingVerified': False, 'visualAccepted': False, 'accepted': False,
        'providedClientMutated': False, 'installedToClient': False, 'fullGameArtComplete': False}
    save_json(HERE / 'manifest.json', manifest, check)
    save_json(PLAN, {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'manifest': ref(HERE / 'manifest.json'),
        'sourceContract': ref(native_contract), 'sourceRecords': ref(HERE / 'source-contract.json'),
        'generationJobs': ref(HERE / 'generation-jobs.json'), 'sourceResources': 12,
        'declaredFramePositions': 12, 'decodedNonemptyPositions': 12, 'logicalSourceResourceDenominatorIncrease': 0,
        'newOwnMothersReceived': True, 'frozenPveBatchEdited': False, 'frozenFamiliesBatchEdited': False,
        'collisionOrIdEdited': False, 'sourceAlphaMaskPermitted': False, 'familyRuntimeLookupVerified': False,
        'textureJoinsVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False,
        'providedClientMutated': False, 'fullGameArtComplete': False}, check)
    save(DOC, ('# PVE十二张错分墙砖修复候选\n\n'
        '18217–18228原来是12张40×40完整不透明正面错缝陶砖墙纹理，旧候选误画为同一蓝石地。'
        '新真实image_gen母图1448×1086 RGB、4列3行，每格362×362完整不透明陶砖墙；'
        'RGB PNG自身表示完全不透明，转RGBA255来自自有PNG格式，不复制原Alpha。\n\n'
        '每格完整等比缩为160×160自有密度4帧，再整帧缩到原40×40；不蒙皮、不fit或删组件。'
        '全部12种自有原生RGBA仍独立；原DIMG全非像素字节、mode、raw offset、mapElemOffset、1×1 footprint和gridAttr3855均保留。'
        '这12项替代旧同native路径候选，不增加原地图逻辑资源分母；冻结pve-v1与families-v1均未修改。\n\n'
        'source-contract.json保留绘图时源证据，native-source-contract.json供统一包引用。'
        '新母图prompt、真实提交/返回、四张实际附件PNG的哈希与完整递归自有画稿来源可核。'
        '773元素production-index按全文件SHA核验，不将无关其他761元素的已退役中间PNG误列为本批绘图输入；本批12源完整解码重核。'
        '旧误分及三项旧警告分别保留为被替代候选证据，不把旧source-alpha-resampled问题伪装成新自有Alpha流程。'
        '新候选继续保留分类/接缝/路径运行证据警告，视觉、接缝、挂点、原时序和运行仍未验收。\n\n'
        '运行脚本--check只比较源、母图、完整4倍帧、native字节、PNG与清单，不写文件。'
        '本批未动统一包、实际客户端、碰撞数据、ID或Git，安装以统一包回执为准，整款仍未完成。\n').encode('utf-8'), check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--source-only', action='store_true')
    args = parser.parse_args()
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned archive changed')
    ref(PRODUCTION, PRODUCTION_SHA)
    production = json.loads(PRODUCTION.read_bytes())
    selected = [e for e in production['elements'] if e['elementId'] in IDS]
    if tuple(e['elementId'] for e in selected) != IDS:
        raise ValueError('Explicit twelve-element PVE scope differs')
    package_path, index_path = ROOT / '.artifacts/reference-inputs/object.pkg', ROOT / '.artifacts/reference-inputs/object.idx'
    package, index = package_path.read_bytes(), index_path.read_bytes()
    entries = {e['path'].replace(chr(92), '/').casefold(): e
               for e in codec.reader.parse_index(index, len(package))['entries']}
    records, source_hashes = [], set()
    contact = Image.new('RGB', (960, 792), '#e9e0ce')
    draw = ImageDraw.Draw(contact)
    with zipfile.ZipFile(ARCHIVE) as archive:
        if archive.read(PREFIX + 'data/object.pkg') != package or archive.read(PREFIX + 'data/object.idx') != index:
            raise ValueError('PVE original pkg/idx copies differ from pinned ZIP')
        for ordinal, element in enumerate(selected):
            native_path = element['candidatePath'].replace(chr(92), '/')
            entry = entries[native_path.casefold()]
            original, compressed_sha = codec.reader.unpack_resource(package, entry)
            if (entry, sha(original), compressed_sha) != (element['packageEntry'], element['dimgSha256'], element['compressedStreamSha256']):
                raise ValueError('PVE selected native entry/hash differs')
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                    or metadata['frameCount'] != 1 or metadata['directions'] != 1):
                raise ValueError('PVE repair requires every complete stored single state')
            frame = metadata['frames'][0]
            if (frame['empty'] or [frame['width'], frame['height']] != element['selectedFrameSize']
                    or frame['frameOffset'] != element['selectedFrameOffsetRaw']):
                raise ValueError('PVE original frame geometry/offset differs')
            source = codec.decode_native_frame(original, frame)
            rgba_sha = sha(source.tobytes())
            if rgba_sha != element['decodedRgbaSha256'] or source.getchannel('A').getextrema() != (255, 255):
                raise ValueError('PVE source RGBA/full-opacity proof differs')
            source_hashes.add(rgba_sha)
            source_path = HERE / 'source-decoded' / f'{element["elementId"]}-000.png'
            save_png(source_path, source, args.check)
            x, y = ordinal % 4 * 240, ordinal // 4 * 264
            contact.paste(source.resize((200, 200), Image.Resampling.NEAREST).convert('RGB'), (x + 20, y + 32))
            draw.text((x + 7, y + 6), f'{element["elementId"]} f0 40x40 off{frame["frameOffset"]}', fill='#3a3125')
            draw.text((x + 7, y + 240), f'grid={element["gridAttr"]} footprint={element["footprintCells"]}', fill='#3a3125')
            records.append({'elementId': element['elementId'], 'nativePath': native_path, 'sourcePackageEntry': entry,
                'sourceSha256': sha(original), 'compressedSha256': compressed_sha, 'metadata': metadata,
                'decodedRgbaSha256': rgba_sha, 'sourcePng': ref(source_path), 'sourceAlphaExtrema': [255, 255],
                'declaredFramePositions': 1, 'decodedNonemptyPositions': 1, 'sourceFrameOffsetRaw': frame['frameOffset'],
                'mapElemOffsetRaw': element['mapElemOffsetRaw'], 'footprintCells': element['footprintCells'],
                'gridAttr': element['gridAttr'], 'usedBySourceMaps': element['usedByMaps'],
                'sourceVisualDescription': 'Opaque front-facing staggered small rectangular fired-clay brick/mortar wall texture; not slate floor, not a freestanding 3D crate.',
                'oldCandidateKnownIssue': 'source-brick-object-classified-as-blue-slate-ground',
                'oldCandidateEligibleForDefaultSelection': False, 'sourceAlphaMayBeUsedAsOwnMask': False,
                'visualAccepted': False, 'nativeRuntimeVerified': False})
    source_contact = HERE / 'source-contact.png'
    save_png(source_contact, contact, args.check)
    contract_path = HERE / 'source-contract.json'
    save_json(contract_path, {'schemaVersion': 1, 'sourceArchive': ref(ARCHIVE), 'sourcePackage': ref(package_path),
        'sourceIndex': ref(index_path), 'productionIndex': ref(PRODUCTION), 'items': records,
        'sourceResourceCount': 12, 'declaredFramePositions': 12, 'decodedNonemptyPositions': 12,
        'independentSourceRgbaClasses': len(source_hashes), 'sourceProgramsExecuted': False,
        'sourceContact': ref(source_contact), 'collisionOrIdEdited': False, 'sourceAlphaMaskPermitted': False,
        'familyRuntimeLookupVerified': False, 'textureJoinsVerified': False, 'visualAccepted': False}, args.check)
    prompt = ('为原创《灵葫大作战》绘制道家Q版地图的砖墙贴图母图，精确4列×3行，共12格、行优先，'
        '整张画布4:3，每格正方形、等大、直接相接，不画沟槽、边框、编号、文字、标签或网格线。'
        '这是12张完整不透明的正面墙砖纹理，不是库存图标，不是斜视地板，不是道路，不是青蓝石地，'
        '不是单块立体箱子或凸起的独立障碍物。每格的墙砖材质必须从左上填满到右下，四边完全不透明Alpha255，'
        '无圆角、无透明角、无外围空白、不补背景风景。不要出现人物、建筑轮廓、草、阴影底盘。\n\n'
        '附件1是原12块逐源静态解码图，严格按4列3行对应，只参考横排错缝小长砖的排布、边缘接缝位置和完整方形范围。'
        '不要复制旧RGB、旧像素边、原Alpha或直接做旧图滤镜。12格分别独立重新手绘，不能同一张地板贴满12格。'
        '附件2是我们已有地图画稿，仅参考细腻圆润、明亮干净的手绘完成度，不采用其中的石地材质；'
        '附件3和4只参考我们统一道家Q版的温润手绘画法，不能画入UI框或装饰。\n\n'
        '全部采用朴素暖陶土与浅赭金的砖墙，柔和小倒角、清楚深暖褐灰浆缝，'
        '砖面有少量细砂和温和手绘明暗，不用照片纹理，不加金框、不加密集符文或浮雕。'
        '正面平视、无透视收缩，横排错缝的小长方砖约八行，保留源各格左右/顶部的接边砖与灰浆关系。'
        '相邻源格的结构不同，按对应格分别画，切片与边缘接缝仍需后续静态/客户端验证。\n\n')
    cells = []
    for slot, record in enumerate(records):
        prompt += (f'第{slot + 1}格（行{slot // 4 + 1}列{slot % 4 + 1}，源{record["elementId"]}）：'
                   '按附件1对应格的横砖错缝、截边砖和细小接缝结构重绘暖陶砖墙，整个方格填实，不得画石地或透明物件。\n')
        cells.append({'slot': slot, 'elementId': record['elementId'], 'nativePath': record['nativePath'],
            'sourceFrameIndex': 0, 'sourceFrameSize': [40, 40], 'sourceFrameOffsetRaw': record['sourceFrameOffsetRaw'],
            'sourceDecodedRgbaSha256': record['decodedRgbaSha256'], 'mapElemOffsetRaw': record['mapElemOffsetRaw'],
            'footprintCells': record['footprintCells'], 'gridAttr': record['gridAttr'],
            'requiredOwnAlphaClass': 'fully-opaque-full-square', 'sourceAlphaMaskAllowed': False})
    prompt_path = HERE / 'prompt-bricks-01.txt'
    save(prompt_path, prompt.encode('utf-8'), args.check)
    references = [ref(source_contact), ref(ROOT / 'assets/maps/pve/cliff-textures-v1.png'),
                  ref(ROOT / 'references/image/01-mail-event.png'), ref(ROOT / 'references/image/team-ui-v2.png')]
    jobs_path = HERE / 'generation-jobs.json'
    save_json(jobs_path, {'schemaVersion': 1, 'sourceContract': ref(contract_path), 'jobs': [{
        'jobId': 'pve-bricks-01', 'motherOutput': (HERE / 'mother-bricks-v1.png').relative_to(ROOT).as_posix(),
        'generationRecordOutput': (HERE / 'mother-bricks-v1.png.generation.json').relative_to(ROOT).as_posix(),
        'grid': {'columns': 4, 'rows': 3, 'cellCount': 12, 'order': 'row-major', 'content': 'opaque wall textures'},
        'prompt': ref(prompt_path), 'referencesInActualAttachmentOrder': references,
        'transparentBackground': False, 'cells': cells, 'sourceRgbOrAlphaCopied': False}],
        'imageModelInvokedByConverter': False, 'actualModel': None, 'actualQuality': None,
        'visualAccepted': False, 'textureJoinsVerified': False}, args.check)
    stage_plan = {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'sourceContract': ref(contract_path),
        'generationJobs': ref(jobs_path), 'sourceResources': 12, 'declaredFramePositions': 12,
        'decodedNonemptyPositions': 12, 'independentRgbaClasses': len(source_hashes),
        'actualSourceStructure': 'fully opaque front-facing staggered clay-brick wall texture, not blue slate floor or 3D crate',
        'newOwnMothersReceived': False, 'frozenPveBatchEdited': False, 'frozenFamiliesBatchEdited': False,
        'collisionOrIdEdited': False, 'sourceAlphaMaskPermitted': False, 'familyRuntimeLookupVerified': False,
        'textureJoinsVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False,
        'providedClientMutated': False, 'fullGameArtComplete': False}
    save_json(HERE / 'source-plan.json', stage_plan, args.check)
    if not (HERE / 'manifest.json').is_file():
        save_json(PLAN, stage_plan, args.check)
    save(HERE / 'README.md', ('# PVE错分墙砖修复候选\n\n'
        '18217–18228是12张完整40×40、Alpha255的正面错缝陶砖墙纹理；不是青蓝石地，亦不是立体箱子。'
        '源ZIP/pkg/idx、每个DIMG和完整单帧、原offset、mapElemOffset、gridAttr、1×1 footprint逐项核实。'
        '原候选误分仍记录，本批未修改任何冻结地图、碰撞或ID。\n\n'
        '12格真实绘图请求保留完整原源联系图与自有地图/UI画法参考，要求重新手绘完整不透明方砖纹理，'
        '不用原Alpha蒙皮。实际已收到母图/已导出与否见manifest.json；本批未安装，接缝、挂点与运行仍待验。\n').encode('utf-8'), args.check)
    if not args.source_only:
        export_native(records, args.check)
    print(json.dumps({'sourceResources': len(records), 'sourcePositions': 12,
                      'independentRgbaClasses': len(source_hashes), 'sourceOnly': args.source_only}))


if __name__ == '__main__':
    main()
