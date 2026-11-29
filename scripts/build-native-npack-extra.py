"""Plan remaining explicitly catalog-bound npack inventory icons from full sources.

Inventory icons are separate stored resources from world stand/walk sequences;
this batch never infers or exports world animation from an inventory drawing.
"""
import argparse
import hashlib
from importlib import util
import json
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/npack-extra-v1'
PLAN = ROOT / 'docs/native-npack-extra-plan-20261116.json'
DOC = ROOT / 'docs/NATIVE_NPACK_EXTRA_20261116.md'
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
PREVIOUS = ROOT / 'assets/native-client-ui/inventory-v1/manifest.json'
spec = util.spec_from_file_location('npack_inventory_pipeline', ROOT / 'scripts/build-native-extra-icons.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
base.HERE, base.PLAN, base.DOC = HERE, PLAN, DOC
codec = base.codec
OUTER_EDGE_WHITELIST = {
    '96d2df4b20bd43761fc3577a1da2542a607d33a431f6ee834a3a5d02173d03df': {
        'jobId': 'npack-05', 'slot': 17, 'classIndex': 113,
        'nativePath': 'res/uiRes/icon/npack/npack190.img', 'side': 'right',
        'rawOwnershipRectLTRB': [1280, 512, 1536, 766],
        'exactEdgeAlpha8PlusSamplesGlobalXYA': [[1535, 665, 8], [1535, 666, 9], [1535, 667, 9], [1535, 668, 9],
                                             [1535, 669, 9], [1535, 670, 9], [1535, 671, 8], [1535, 672, 8]],
        'diagnosticAlpha128BBoxWithinOwnershipCell': [5, 21, 250, 214],
        'initialStrictRawBoundaryGatePassed': False,
        'initialStrictRawBoundaryFailure': 'Own visible subject touches its actual ownership boundary',
        'rootApprovedTechnicalPackagingException': True,
    },
    'fae016878980c892a7524090dcd142d7b029ea9647083d3158d8e4551c7a0be5': {
        'jobId': 'npack-07', 'slot': 23, 'classIndex': 167,
        'nativePath': 'res/uiRes/icon/npack/npack274.img', 'side': 'bottom',
        'rawOwnershipRectLTRB': [1280, 768, 1536, 1024],
        'exactEdgeAlpha8PlusSamplesGlobalXYA': [[1410, 1023, 8], [1411, 1023, 8], [1412, 1023, 8], [1413, 1023, 8]],
        'diagnosticAlpha128BBoxWithinOwnershipCell': [51, 12, 216, 244],
        'edgeConnectedAlpha8ComponentPixelCount': 9,
        'initialStrictRawBoundaryGatePassed': False,
        'initialStrictRawBoundaryFailure': 'Own visible subject touches its actual ownership boundary',
        'rootApprovedTechnicalPackagingException': True,
    },
}


def source_selection(check):
    with base.ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != base.ARCHIVE_SHA:
            raise ValueError('Pinned original archive changed before catalog selection')
    catalog = json.loads(CATALOG.read_bytes())
    previous = json.loads(PREVIOUS.read_bytes())
    old = [i for i in previous['items'] if i['nativePath'].casefold().startswith('res/uires/icon/npack/')]
    old_paths = {i['nativePath'].casefold(): i for i in old}
    if len(old_paths) != 11:
        raise ValueError('Expected exactly eleven already prepared npack inventory resources')
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        raw_index = archive.read(catalog['sourceMember'])
        if base.sha(raw_index) != catalog['sourceMemberSha256'] or catalog['sourceArchiveSha256'] != base.ARCHIVE_SHA:
            raise ValueError('Catalog original restoration-index bytes differ')
        archive_index = {i['item_id']: i for i in json.loads(raw_index)['items']}
        all_paths = {n[len(base.PREFIX):] for n in archive.namelist()
                     if n.startswith(base.PREFIX + 'res/uiRes/icon/npack/') and n.lower().endswith('.img')}
        resources = []
        for row in sorted((r for r in catalog['items'] if r['category'] == 'npack'), key=lambda r: r['resource_id']):
            original_row = archive_index[row['item_id']]
            if any(original_row[key] != row[key] for key in ('category', 'resource_id', 'name', 'description', 'installed_files')):
                raise ValueError('Catalog identity/installed path differs from fixed archive index')
            paths = [p for p in row['installed_files'] if p.startswith('res/uiRes/icon/npack/') and p.lower().endswith('.img')]
            if len(paths) != 1 or paths[0] not in all_paths:
                raise ValueError('npack merchandise has no single explicit original inventory path')
            path = paths[0]
            source_sha = base.sha(archive.read(base.PREFIX + path))
            if path.casefold() in old_paths:
                if old_paths[path.casefold()]['sourceSha256'] != source_sha:
                    raise ValueError('Excluded old inventory source no longer matches fixed archive')
                continue
            resources.append({'nativePath': path, 'category': 'npack', 'resourceNumber': row['resource_id'],
                'itemId': row['item_id'], 'sourceName': row['name'], 'sourceDescription': row['description'],
                'sourceSha256': source_sha, 'catalogRecord': row})
        if len(all_paths) != 197 or len(resources) != 186 or len({r['nativePath'] for r in resources}) != 186:
            raise ValueError('Expected 197 original paths, eleven exclusions and 186 explicit remaining resources')
        if {r['nativePath'].casefold() for r in resources} | set(old_paths) != {p.casefold() for p in all_paths}:
            raise ValueError('Explicit catalog/excluded mapping does not account for every original npack icon')
    selection = {'schemaVersion': 1, 'scope': 'Remaining catalog-bound npack inventory icons only',
        'catalog': base.ref(CATALOG), 'alreadyPreparedInventoryManifest': base.ref(PREVIOUS),
        'sourceArchiveRestorationIndex': {'member': catalog['sourceMember'], 'sha256': catalog['sourceMemberSha256']},
        'originalPathCount': 197, 'excludedAlreadyPreparedCount': 11,
        'excludedNativePaths': sorted(i['nativePath'] for i in old), 'resources': resources,
        'worldAnimationIncluded': False, 'sourceOfficialAuthenticity': catalog['officialOriginalAuthenticity']}
    base.save_json(HERE / 'source-selection.json', selection, check)
    return selection


def prepare_jobs(source, check):
    semantics_path = HERE / 'source-semantics.json'
    semantics = json.loads(semantics_path.read_bytes()) if semantics_path.is_file() else {'classes': {}}
    resources = {r['nativePath']: r for r in source['resources']}
    groups, jobs = [], []
    for job_index in range((len(source['uniqueRgbaClasses']) + 23) // 24):
        classes = source['uniqueRgbaClasses'][job_index * 24:(job_index + 1) * 24]
        columns, rows = 6, (len(classes) + 5) // 6
        if columns * rows != len(classes):
            raise ValueError('No filler or placeholder cells are allowed in an npack job')
        source_contact = base.contact(classes, HERE / 'job-source-contacts' / f'npack-{job_index + 1:02}.png', check, columns)
        cells = []
        for slot, own_class in enumerate(classes):
            if len(own_class['positions']) != 1:
                raise ValueError('Unexpected alias or multi-position npack state needs explicit handling')
            resource = resources[own_class['positions'][0]['nativePath']]
            cells.append({'slot': slot, 'classIndex': own_class['classIndex'], 'nativePath': resource['nativePath'],
                'itemId': resource['itemId'], 'category': resource['category'], 'resourceNumber': resource['resourceNumber'],
                'sourceName': resource['sourceName'], 'sourceSize': own_class['size'],
                'sourceDecodedRgbaSha256': own_class['decodedRgbaSha256'], 'sourcePositions': own_class['positions']})
        groups.append({'jobId': f'npack-{job_index + 1:02}', 'sourceContact': source_contact, 'cells': cells})
        if any(str(cell['classIndex']) not in semantics['classes'] for cell in cells):
            continue
        prompt = (f'为原创游戏《灵葫大作战》绘制道家Q版高清手绘背饰库存图标母图，精确{columns}列×{rows}行，'
            f'恰好{len(cells)}格，严格横向逐行顺序，没有多余格、空位、占位图、网格线、标签、数字、文字或水印。'
            '这是独立库存物品，不画装备人物、不画角色身体、不画世界动作、不画场景或UI大面板。'
            '全部是真正RGBA透明背景，物品外Alpha0，没有白底、棋盘、彩雾、底座、地面投影或连接格子的背景带。'
            '每件物品含全部配件完整居中在自己的等分格，四周尽量至少24px真正透明，相邻物品至少48px透明间隔。'
            '绳带、飘带、尖端、穗、羽、叶、小挂件和附属小物都必须留在自己的格里，不跨格、不截断。'
            '附件1邮件与附件2组队图只参考我们的道家Q版画法：圆润饱满、细腻温润手绘，玉绿、米白、暖金，适量朱砂、桃粉，'
            '柔和材质明暗、清楚轮廓，不是照片、塑料3D、像素风、模糊贴图或噪点拼贴。'
            '附件3是每格真实旧客户端图标，仅参考物品类型、数量、组合、朝向、长度比例和细节归属；'
            '不能复制旧RGB、旧Alpha轮廓或旧品牌/IP标识，必须按下述分别重新绘制为我们的原创道家身份。'
            '不同源RGBA的每一件都独立绘制，不可复用一张通用包袱、翅膀或披风填满所有格。\n\n')
        for cell in cells:
            note = semantics['classes'][str(cell['classIndex'])]
            cell.update(note)
            prompt += (f'第{cell["slot"] + 1}格（行{cell["slot"] // columns + 1}列{cell["slot"] % columns + 1}，'
                       f'npack资源{cell["resourceNumber"]}）：{note["ownArtworkRequest"]}\n')
        prompt_path = HERE / 'prompts' / f'npack-{job_index + 1:02}.txt'
        base.save(prompt_path, prompt.encode('utf-8'), check)
        jobs.append({'jobId': f'npack-{job_index + 1:02}', 'category': 'npack',
            'motherOutput': (HERE / f'mother-npack-{job_index + 1:02}-v1.png').relative_to(ROOT).as_posix(),
            'generationRecordOutput': (HERE / f'mother-npack-{job_index + 1:02}-v1.png.generation.json').relative_to(ROOT).as_posix(),
            'grid': {'columns': columns, 'rows': rows, 'cellCount': len(cells), 'order': 'row-major'},
            'prompt': base.ref(prompt_path), 'referencesInActualAttachmentOrder': [base.ref(ROOT / 'references/image/01-mail-event.png'),
                base.ref(ROOT / 'references/image/team-ui-v2.png'), source_contact],
            'transparentBackground': True, 'minimumTransparentMarginPx': 24, 'visibleAlphaGateThreshold': 8,
            'cells': cells, 'worldAnimationIncluded': False})
    base.save_json(HERE / 'source-job-groups.json', {'schemaVersion': 1, 'groups': groups}, check)
    base.save_json(HERE / 'generation-jobs.json', {'schemaVersion': 1, 'sourceRecords': base.ref(HERE / 'source-records.json'),
        'sourceSemantics': base.ref(semantics_path) if semantics_path.is_file() else None,
        'jobs': jobs, 'readyJobCount': len(jobs), 'plannedJobCount': len(groups),
        'plannedCellCounts': [len(g['cells']) for g in groups],
        'allSourceClassesIndividuallyDescribed': len(jobs) == len(groups),
        'imageModelInvokedByConverter': False, 'nativeWorldAnimationIncluded': False,
        'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    return groups, jobs


def native_contacts(source, resources, check=False):
    by_path = {r['nativePath']: r for r in resources}
    groups = json.loads((HERE / 'source-job-groups.json').read_bytes())['groups']
    classes = {c['classIndex']: c for c in source['uniqueRgbaClasses']}
    contacts = []
    for group in groups:
        columns, cell_w, cell_h = 6, 224, 360
        sheet = Image.new('RGB', (columns * cell_w, ((len(group['cells']) + columns - 1) // columns) * cell_h), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for ordinal, cell in enumerate(group['cells']):
            original = classes[cell['classIndex']]
            item = by_path[cell['nativePath']]
            frame = item['frames'][0]
            x, y = ordinal % columns * cell_w, ordinal // columns * cell_h
            for row, (filename, background, label) in enumerate([
                (original['sourcePng']['file'], '#eee8dc', 'source'),
                (frame['file'], '#eee8dc', 'own-light'), (frame['file'], '#173e36', 'own-dark')]):
                top = y + row * 120
                draw.rectangle((x, top, x + cell_w - 1, top + 119), fill=background)
                with Image.open(ROOT / filename) as image:
                    picture = image.convert('RGBA')
                scale = min(2, 204 / picture.width, 92 / picture.height)
                picture = picture.resize((max(1, round(picture.width * scale)), max(1, round(picture.height * scale))), Image.Resampling.NEAREST)
                sheet.paste(picture, (x + (cell_w - picture.width) // 2, top + 23 + (92 - picture.height) // 2), picture)
                draw.text((x + 4, top + 4), f'{label} C{cell["classIndex"]:03} r{cell["resourceNumber"]}',
                          fill='#f7efd8' if row == 2 else '#243d3a')
        path = HERE / 'native-contacts' / (group['jobId'] + '.png')
        base.save_png(path, sheet, check)
        contacts.append({'jobId': group['jobId'], **base.ref(path)})
    return contacts


def inspect_mother(job):
    """Keep whole raw cells, including faint samples at the PNG canvas edge.

    Internal ownership cuts still require three real alpha>=8 empty pixels.
    Only the two hash/pixel-bound outer-edge exceptions above are retained with
    explicit warnings; unknown edge contact is rejected. No pixel is
    keyed, deleted, alpha-adjusted or relabelled as below the visible threshold.
    """
    mother_ref, generation_ref, generation = base.verified_generation(job)
    entries, proofs, cuts, nominal_proofs = [], [], [], []
    cols, rows = job['grid']['columns'], job['grid']['rows']
    with Image.open(ROOT / mother_ref['file']) as mother:
        if mother.mode != 'RGBA' or list(mother.size) != generation['nativeSize']:
            raise ValueError('npack mother native RGBA geometry differs from actual record')
        extrema = mother.getchannel('A').getextrema()
        if extrema[0] != 0 or extrema[1] < 200:
            raise ValueError('npack mother lacks transparent/visible alpha')
        visible = mother.getchannel('A').point(lambda value: 255 if value >= 8 else 0)

        def choose(length, nominal, radius, empty_band, empty_pixel, axis, row=None):
            candidates = range(max(24, nominal - radius), min(length - 24, nominal + radius) + 1)
            preferred = [c for c in candidates if empty_band(c, 24, 24)]
            permitted = preferred or [c for c in candidates if empty_band(c, 1, 2)]
            if not permitted:
                raise ValueError(f'No true three-pixel alpha>=8 empty {axis} ownership corridor near {nominal}')
            actual = min(permitted, key=lambda c: (abs(c - nominal), c))
            low, high = actual, actual
            while low > 0 and empty_pixel(low - 1):
                low -= 1
            while high < length and empty_pixel(high):
                high += 1
            cuts.append({'axis': axis, 'row': row, 'nominal': nominal, 'actual': actual,
                'verifiedEmptyCutGutterOnAxis': [actual - 1, actual + 2], 'requiredTrueEmptyCutGutterPx': 3,
                'completeActualEmptyRunOnAxis': [low, high], 'completeActualEmptyRunLengthPx': high - low,
                'requested48PixelCorridorAchieved': bool(preferred), 'threshold': 8, 'visibleComponentPixelsDeleted': 0})
            return actual

        ycuts = [0]
        for row in range(1, rows):
            ycuts.append(choose(mother.height, mother.height * row // rows, max(4, mother.height // rows // 5),
                lambda c, left, right: visible.crop((0, c - left, mother.width, c + right)).getbbox() is None,
                lambda p: visible.crop((0, p, mother.width, p + 1)).getbbox() is None, 'y'))
        ycuts.append(mother.height)
        if ycuts != sorted(set(ycuts)):
            raise ValueError('npack row ownership overlaps')
        row_xcuts = []
        for row in range(rows):
            xcuts = [0]
            for col in range(1, cols):
                xcuts.append(choose(mother.width, mother.width * col // cols, max(4, mother.width // cols // 5),
                    lambda c, left, right: visible.crop((c - left, ycuts[row], c + right, ycuts[row + 1])).getbbox() is None,
                    lambda p: visible.crop((p, ycuts[row], p + 1, ycuts[row + 1])).getbbox() is None, 'x', row))
            xcuts.append(mother.width)
            if xcuts != sorted(set(xcuts)):
                raise ValueError('npack column ownership overlaps')
            row_xcuts.append(xcuts)
        reconstructed = Image.new('RGBA', mother.size)
        for slot, expected in enumerate(job['cells']):
            col, row = slot % cols, slot // cols
            xcuts = row_xcuts[row]
            rect = [xcuts[col], ycuts[row], xcuts[col + 1], ycuts[row + 1]]
            raw = mother.crop(rect)
            reconstructed.paste(raw, (rect[0], rect[1]))
            alpha = raw.getchannel('A')
            bounds = alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
            if bounds is None:
                raise ValueError(f'npack slot {slot} is empty')
            margins = [bounds[0], bounds[1], raw.width - bounds[2], raw.height - bounds[3]]
            outer_contacts = []
            edges = [(0, rect[0] == 0, (0, 0, 1, raw.height), 'left'),
                     (1, rect[1] == 0, (0, 0, raw.width, 1), 'top'),
                     (2, rect[2] == mother.width, (raw.width - 1, 0, raw.width, raw.height), 'right'),
                     (3, rect[3] == mother.height, (0, raw.height - 1, raw.width, raw.height), 'bottom')]
            for side, at_canvas_edge, strip_rect, label in edges:
                if margins[side] != 0:
                    continue
                strip = alpha.crop(strip_rect)
                histogram = strip.histogram()
                if label in ('left', 'right'):
                    px = 0 if label == 'left' else raw.width - 1
                    samples = [[rect[0] + px, rect[1] + py, alpha.getpixel((px, py))]
                               for py in range(raw.height) if alpha.getpixel((px, py)) >= 8]
                else:
                    py = 0 if label == 'top' else raw.height - 1
                    samples = [[rect[0] + px, rect[1] + py, alpha.getpixel((px, py))]
                               for px in range(raw.width) if alpha.getpixel((px, py)) >= 8]
                approved = OUTER_EDGE_WHITELIST.get(mother_ref['sha256'])
                if (not at_canvas_edge or approved is None or
                        (job['jobId'], slot, expected['classIndex'], expected['nativePath'], label, rect, samples) !=
                        (approved['jobId'], approved['slot'], approved['classIndex'], approved['nativePath'],
                         approved['side'], approved['rawOwnershipRectLTRB'], approved['exactEdgeAlpha8PlusSamplesGlobalXYA'])):
                    raise ValueError(f'npack slot {slot} has an unknown/unapproved raw or internal edge contact at {label}')
                diagnostic_bbox = alpha.point(lambda value: 255 if value >= 128 else 0).getbbox()
                if list(diagnostic_bbox) != approved['diagnosticAlpha128BBoxWithinOwnershipCell']:
                    raise ValueError('Whitelisted raw cell registration differs from its measured diagnostic bbox')
                outer_contacts.append({'side': label, 'rawSourceCanvasEdge': True,
                    'alpha8PlusPixelCount': sum(histogram[8:]), 'maximumAlpha': strip.getextrema()[1],
                    'approvedOriginalMotherSha256': mother_ref['sha256'],
                    'exactEdgeAlpha8PlusSamplesGlobalXYA': samples,
                    'initialStrictRawBoundaryGatePassed': False,
                    'diagnosticAlpha128BBoxWithinOwnershipCell': list(diagnostic_bbox),
                    'alpha128IsDiagnosticOnlyNotTheOwnershipGate': True,
                    'allOriginalSamplesRetained': True, 'visibleThresholdRemains8': True,
                    'rawEmptyMarginOrCompleteHaloOutsideCanvasNotClaimed': True})
            packaged = Image.new('RGBA', (raw.width + 48, raw.height + 48))
            packaged.paste(raw, (24, 24))
            if packaged.crop((24, 24, raw.width + 24, raw.height + 24)).tobytes() != raw.tobytes():
                raise ValueError('npack transparent canvas extension changed original RGBA')
            content = raw.crop(bounds)
            before = sum(alpha.histogram()[8:])
            after = sum(content.getchannel('A').histogram()[8:])
            if before != after:
                raise ValueError('npack content crop lost visible original components')
            low_tail = sum(alpha.histogram()[1:8]) - sum(content.getchannel('A').histogram()[1:8])
            operation = {'type': 'complete own mother ownership cell plus explicit transparent canvas extension',
                'sourceCellRectLTRB': rect, 'contentRectWithinCellLTRB': list(bounds),
                'rawContentRectWithinOwnershipCellLTRB': list(bounds),
                'contentRectWithinPackagedCellLTRB': [v + 24 for v in bounds],
                'actualVisibleAlphaThreshold': 8, 'minimumVisibleTransparentMarginsPx': margins,
                'rawRequested24PxMarginsAchieved': min(margins) >= 24,
                'rawSourceCanvasEdgeContacts': outer_contacts, 'packagedCanvasPaddingLTRB': [24] * 4,
                'packagedVisibleTransparentMarginsPx': [v + 24 for v in margins],
                'canvasPasteUsedAlphaMask': False, 'cropBackStraightRgbaExactlyMatchesOriginalCell': True,
                'canvasPaddingAffectsNativeSubjectFit': False, 'backgroundKeyingPerformed': False,
                'ownVisiblePixelsBeforeAndAfterCrop': [before, after], 'ownAlpha1To7TailPixelsOutsideContentCrop': low_tail,
                'wholeUnfilteredCellPreserved': True, 'largestComponentSelectionPerformed': False,
                'sourceAlphaUsedToMaskOwnArt': False, 'sourceRgbReused': False, 'newModelGeneration': False}
            entries.append({'classIndex': expected['classIndex'], 'wholeCell': packaged, 'rawOwnershipCell': raw,
                'content': content, 'mother': mother_ref, 'generationRecord': generation_ref, 'operation': operation})
            proofs.append({'classIndex': expected['classIndex'], 'slot': slot, 'sourceCellRectLTRB': rect,
                'alpha8BBox': list(bounds), 'visibleTransparentMarginsPx': margins,
                'rawRequested24PxMarginsAchieved': min(margins) >= 24, 'rawSourceCanvasEdgeContacts': outer_contacts,
                'packagedCanvasPaddingLTRB': [24] * 4, 'packagedVisibleTransparentMarginsPx': [v + 24 for v in margins],
                'cropBackOriginalRgbaVerified': True, 'lowAlphaTailCropPixels': low_tail, 'passed': True})
            nominal = [mother.width * col // cols, mother.height * row // rows,
                       mother.width * (col + 1) // cols, mother.height * (row + 1) // rows]
            nominal_bbox = visible.crop(nominal).getbbox()
            nominal_proofs.append({'slot': slot, 'nominalRectLTRB': nominal, 'rawAlpha8BBox': list(nominal_bbox),
                'rawVisibleMarginsPx': [nominal_bbox[0], nominal_bbox[1], nominal[2] - nominal[0] - nominal_bbox[2],
                                       nominal[3] - nominal[1] - nominal_bbox[3]]})
        if reconstructed.tobytes() != mother.tobytes():
            raise ValueError('npack whole mother RGBA did not reconstruct from complete ownership cells')
    warnings = []
    if any(not p['rawRequested24PxMarginsAchieved'] for p in proofs):
        warnings.append('raw-requested-24px-per-side-not-achieved-complete-cell-canvas-padded')
    if any(p['rawSourceCanvasEdgeContacts'] for p in proofs):
        warnings.append('raw-alpha8-or9-outer-canvas-contact-retained-complete-cell-padded-no-extra-halo-claimed')
    return entries, {'jobId': job['jobId'], 'mother': mother_ref, 'generationRecord': generation_ref,
        'nativeSize': generation['nativeSize'], 'alphaExtrema': list(extrema), 'cells': proofs,
        'ownershipCuts': cuts, 'equalGridCutsAdjusted': any(c['nominal'] != c['actual'] for c in cuts),
        'rawNominalCellMargins': nominal_proofs, 'originalEntireMotherRgbaReconstructedExactly': True,
        'rawRequested24pxMarginWarning': any(not p['rawRequested24PxMarginsAchieved'] for p in proofs),
        'artworkWarnings': warnings, 'requestedMotherMarginPx': 24, 'requestedMotherInterCellCorridorPx': 48,
        'actualOwnershipCutEmptyGutterPx': 3, 'packagedCanvasPaddingPerSidePx': 24,
        'sourceAlphaMaskUsed': False, 'passed': True}


def export_native(source, jobs, check):
    by_path = {r['nativePath']: r for r in source['resources']}
    semantics = json.loads((HERE / 'source-semantics.json').read_bytes())['classes']
    selected = base.selected_jobs(jobs)
    edge_exception_path = HERE / 'approved-raw-edge-contact-exceptions.json'
    base.save_json(edge_exception_path, {'schemaVersion': 1, 'whitelistByOriginalMotherSha256': OUTER_EDGE_WHITELIST,
        'approvalScope': 'Only these two original PNG hashes and exact border coordinate/alpha samples; no generic edge allowance',
        'actualOwnershipVisibleAlphaThreshold': 8, 'requiredInternalEmptyCutGutterPx': 3,
        'allOriginalBorderSamplesRetained': True, 'unknownPixelsOrHaloOutsideOriginalCanvasProvable': False,
        'alpha128BBoxesAreDiagnosticOnlyNotAGateThreshold': True,
        'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    distributions = []
    for job in selected:
        mother, generation, _ = base.verified_generation(job)
        with Image.open(ROOT / mother['file']) as image:
            if image.mode != 'RGBA':
                raise ValueError('npack own mother must have real RGBA')
            histogram = image.getchannel('A').histogram()
        distributions.append({'jobId': job['jobId'], 'mother': mother, 'generationRecord': generation,
            'alpha0Pixels': histogram[0], 'alpha1To7Pixels': sum(histogram[1:8]),
            'alpha8To199Pixels': sum(histogram[8:200]), 'alpha200To255Pixels': sum(histogram[200:]),
            'actualOwnershipVisibleAlphaThreshold': 8, 'rawBackgroundNotAssumedAllAlpha0': True,
            'allLowAlphaRgbaPreservedInCompleteRawAndPackagedCells': True,
            'backgroundKeyingOrAlphaThresholdIncreasePerformed': False})
    distribution_path = HERE / 'mother-alpha-distribution.json'
    base.save_json(distribution_path, {'schemaVersion': 1, 'items': distributions,
        'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    original_save, original_contacts, original_inspector = base.save, base.native_contacts, base.inspected_mother

    def npack_save(path, content, replay=False):
        if path.resolve() in (PLAN.resolve(), DOC.resolve(), (HERE / 'README.md').resolve()):
            return
        if path.resolve() == (HERE / 'manifest.json').resolve():
            manifest = json.loads(content)
            for item in manifest['items']:
                source_item = by_path[item['nativePath']]
                for key in ('itemId', 'category', 'resourceNumber', 'sourceName'):
                    item[key] = source_item[key]
                description = semantics[str(source_item['positions'][0]['classIndex'])]
                item['sourceVisualObservation'] = description['sourceVisualObservation']
                item['ownArtworkDescription'] = description['ownArtworkRequest']
                item['inventoryOnly'] = True
                item['worldAnimationIncluded'] = False
                if any(json.loads((ROOT / f['derivedFrom']['provenance']['file']).read_bytes())
                       ['cellExtraction'].get('rawSourceCanvasEdgeContacts')
                       for f in item['frames'] if not f.get('empty')):
                    item['artworkWarnings'].append('raw-alpha8-or9-outer-canvas-contact-retained-complete-cell-padded-no-extra-halo-claimed')
                for frame in item['frames']:
                    if frame.get('empty'):
                        continue
                    with Image.open(ROOT / frame['file']) as decoded:
                        alpha = decoded.getchannel('A')
                        histogram = alpha.histogram()
                        frame['nativeAlphaExtrema'] = list(alpha.getextrema())
                        frame['nativeAlpha1To7Pixels'] = sum(histogram[1:8])
                        frame['nativeAlpha8To15Pixels'] = sum(histogram[8:16])
            manifest.update({'scope': '186 remaining explicitly catalog-bound npack inventory icons; world states excluded',
                'sourceSelection': base.ref(HERE / 'source-selection.json'), 'originalNativeResourceCount': 197,
                'excludedAlreadyPreparedNativeResourceCount': 11, 'inventoryOnly': True, 'worldAnimationIncluded': False,
                'sourceFramePositions': source['declaredFramePositions'], 'convertedNativeResourceCount': len(manifest['items']),
                'motherAlphaDistribution': base.ref(distribution_path),
                'rawEdgeContactExceptions': base.ref(edge_exception_path),
                'sourceCatalog': base.ref(CATALOG), 'entrypoint': base.ref(Path(__file__).resolve())})
            manifest['converterSources'] = [base.ref(Path(__file__).resolve()), *manifest['converterSources']]
            if manifest['independentOwnNativeRgbaClasses'] != 186:
                raise ValueError('Every one of the 186 original independent icons needs distinct own native RGBA')
            content = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        original_save(path, content, replay)

    try:
        # Reuse the frozen byte/ownership/encoding implementation only with
        # this new module's destinations. It never writes the frozen batch.
        base.save, base.native_contacts, base.inspected_mother = npack_save, native_contacts, inspect_mother
        base.export_native(source, selected, check)
    finally:
        base.save, base.native_contacts, base.inspected_mother = original_save, original_contacts, original_inspector
    manifest_path = HERE / 'manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    base.save_json(PLAN, {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'manifest': base.ref(manifest_path),
        'sourceContract': manifest['sourceContract'], 'sourceSelection': base.ref(HERE / 'source-selection.json'),
        'sourceRecords': base.ref(HERE / 'source-records.json'), 'generationJobs': base.ref(HERE / 'generation-jobs.json'),
        'originalNativeResources': 197, 'excludedAlreadyPreparedResources': 11, 'convertedNativeResources': 186,
        'declaredFramePositions': 186, 'decodedNonemptyPositions': 186, 'independentSourceRgbaClasses': 186,
        'independentOwnNativeRgbaClasses': 186, 'inventoryOnly': True, 'worldAnimationIncluded': False,
        'rawMarginWarningsRetained': True, 'visualAccepted': False, 'nativeRuntimeVerified': False,
        'providedClientMutated': False, 'installedToClient': False, 'fullGameArtComplete': False}, check)
    text = ('# npack余量库存原生候选\n\n'
        '固定源197条npack库存路径中，旧inventory-v1已接入11条（19–23、82、94–96、107、224），本批仅余186条。'
        '186资源、186完整非空单帧、186类独立源RGBA与186类独立自有原生RGBA，没有真别名可少画。'
        '每个itemId/category/resourceNumber与installed_files均从ZIP实际patch index核验，不按文件数字猜商品ID。\n\n'
        '八个真实image_gen任务为7×24+18件，八页源联系图逐项静态查看后写独立新道家设计。'
        '旧蓝边框、旧人物装备示意与旧IP面部没有作为新库存画面；每件商品本体保留类型、完整组件和朝向关系，'
        '改为自有道家Q版原画。母图、真实prompt/提交/返回、三张实际附件PNG的哈希可追溯，未披露的实际型号/质量保持未知。\n\n'
        '只在真实Alpha≥8至少3像素空走廊内决定整格归属，优先采用请求的48像素走廊；raw每侧24像素未实现时保留WARN。'
        '母图并非全背景Alpha0，部分有大量Alpha1–7残色；mother-alpha-distribution记录完整分布，未抬阈值、未抠色，'
        'mode3和mode8的最终原生Alpha小值也逐帧统计。'
        '完整ownership格含全部低Alpha原RGBA，用无mask paste四边外加24像素透明canvas，裁回逐字节等于原格；'
        '全部格拼回逐字节等于整母图，不抠色、不删组件、不抬阈值。最终静态图标fit根据自有可见主体bbox，padding不会缩小主体。\n\n'
        '05页资源190右母图边缘有8个Alpha8–9样本，实体Alpha≥128仍内缩6像素；07页资源274底边有4个Alpha8样本，'
        '其主体仍内缩12像素。仅这类低透明原PNG外边接触允许完整格原样扩canvas并保留WARN，'
        '不声称原raw外侧有空白或画外光晕完整。例外严格绑定这两张原PNG的SHA与每个边缘坐标/Alpha值，原严格边界FAIL证据保留；'
        '不是任何Alpha8/9外边都允许。Alpha128只作实体bbox诊断，ownership阈值始终8；内部所有切界仍严格3像素真空，'
        '任何未知边缘接触会拦截要求真实修图。\n\n'
        '原DIMG全部位置、mode、尺寸、raw offset与非像素字节保留，原生重新解码后保持186种独立画面。'
        '这些仅为库存图标；本批没有导出任何world stand/walk，也不把静态icon计作世界披挂动画完成。'
        'source/own浅底/own深底静态对照与逐项raw边距在八页native-contacts和gutter审计，视觉与运行仍未通过。\n\n'
        'source-selection/source-records保存197路径census和11排除理由。运行脚本--check重放源、实际母图、完整格、原生编码和清单字节，'
        '不写文件。本批未改冻结旧批、统一包、实际客户端、地图碰撞、原程序或Git，整款仍未完成。\n')
    base.save(DOC, text.encode('utf-8'), check)
    base.save(HERE / 'README.md', ('# 剩余npack库存图标\n\n186资源/186完整单帧/186独立自有原生画面，明确排除旧11条。'
        '真实母图与严格ownership、完整RGBA包装、原生非pixel检查可核。仅库存，不计世界动画；视觉/运行待验，尚未安装，整款未完成。\n\n'
        '[详细说明](../../../docs/NATIVE_NPACK_EXTRA_20261116.md)\n').encode('utf-8'), check)
    return manifest


def audit_available_mothers(jobs, check):
    audits = []
    for job in base.selected_jobs(jobs):
        if not (ROOT / job['motherOutput']).is_file() or not (ROOT / job['generationRecordOutput']).is_file():
            continue
        try:
            _, audit = inspect_mother(job)
            with Image.open(ROOT / job['motherOutput']) as mother:
                histogram = mother.getchannel('A').histogram()
            audit['alpha0Pixels'] = histogram[0]
            audit['alpha1To7Pixels'] = sum(histogram[1:8])
            audit['alpha8PlusPixels'] = sum(histogram[8:])
            audits.append(audit)
        except (ValueError, KeyError) as exc:
            audits.append({'jobId': job['jobId'], 'mother': base.ref(ROOT / job['motherOutput']),
                           'generationRecord': base.ref(ROOT / job['generationRecordOutput']), 'passed': False, 'error': str(exc)})
    base.save_json(HERE / 'mother-gutter-preflight.json', {'schemaVersion': 1, 'items': audits,
        'actualVisibleAlphaThreshold': 8, 'requestedRawMarginsPerSidePx': 24, 'requestedRawCorridorPx': 48,
        'requiredActualCutEmptyGutterPx': 3, 'completeRgbaCanvasPaddingPerSidePx': 24,
        'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    return audits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--source-only', action='store_true')
    parser.add_argument('--audit-mothers', action='store_true')
    args = parser.parse_args()
    selection = source_selection(args.check)
    source = base.prepare_sources(selection, args.check)
    if (source['sourceResourceCount'], source['declaredFramePositions'], source['decodedNonemptyPositions'], source['independentRgbaClasses']) != (186, 186, 186, 186):
        raise ValueError('Remaining npack source census differs from inspected single-frame, unique-RGBA scope')
    groups, jobs = prepare_jobs(source, args.check)
    stage_plan = {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'sourceRecords': base.ref(HERE / 'source-records.json'),
        'sourceSelection': base.ref(HERE / 'source-selection.json'), 'generationJobs': base.ref(HERE / 'generation-jobs.json'),
        'originalNativeResources': 197, 'excludedAlreadyPreparedResources': 11, 'remainingNativeResources': 186,
        'declaredFramePositions': 186, 'decodedNonemptyPositions': 186, 'independentSourceRgbaClasses': 186,
        'plannedJobCount': len(groups), 'readyJobCount': len(jobs), 'worldAnimationIncluded': False,
        'visualAccepted': False, 'nativeRuntimeVerified': False, 'providedClientMutated': False, 'fullGameArtComplete': False}
    base.save_json(HERE / 'source-plan.json', stage_plan, args.check)
    if not (HERE / 'manifest.json').is_file():
        base.save_json(PLAN, stage_plan, args.check)
        base.save(HERE / 'README.md', ('# npack余量库存：源与绘图任务\n\n'
            '原QQTang-Local固定ZIP共197库存路径，按实际catalog/category/resourceNumber与installed_files核对，'
            '旧11路径已排除，剩186个完整非空单帧、186类独立源RGBA，无别名可少画。'
            '八页源联系图与186项实际观察/新道家设计已齐，真实绘图jobs为7×24+18。'
            '原件官方身份仍未确认，仅作当前固定社区客户端参照；只库存，不把图标算成世界动画。'
            '新母图/原生导出状态见manifest，未在本批安装，视觉和运行待验，整款未完成。\n').encode('utf-8'), args.check)
    all_mothers_ready = len(jobs) == len(groups) and all((ROOT / job['motherOutput']).is_file()
                        and (ROOT / job['generationRecordOutput']).is_file() for job in jobs)
    if args.audit_mothers:
        audits = audit_available_mothers(jobs, args.check)
        print(json.dumps({'availableMothers': len(audits), 'passed': sum(a['passed'] for a in audits),
                          'failed': [a for a in audits if not a['passed']]}))
    elif all_mothers_ready and not args.source_only:
        export_native(source, jobs, args.check)
    print(json.dumps({'remainingResources': 186, 'declaredPositions': 186, 'nonemptyPositions': 186,
                      'uniqueRgbaClasses': 186, 'plannedJobs': len(groups), 'readyJobs': len(jobs),
                      'nativeExported': all_mothers_ready and not args.source_only and not args.audit_mothers}))


if __name__ == '__main__':
    main()
