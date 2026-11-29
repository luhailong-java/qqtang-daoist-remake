"""Verify immutable host cap artwork and export all remaining inventory icons.

No original program, image model, client, package composer or Git operation is
invoked here. Complete source frames and raw own RGBA cells are preserved;
inventory headgear never counts as a character world animation. --check only
replays and compares existing bytes, including the actual native/PNG disk files.
"""
import argparse
from collections import Counter
import copy
import hashlib
from importlib import util
import inspect
import json
from pathlib import Path
import re
import zipfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/cap-extra-v1'
PLAN = ROOT / 'docs/native-cap-extra-plan-20261116.json'
DOC = ROOT / 'docs/NATIVE_CAP_EXTRA_20261116.md'
STATUS = HERE / 'native-export-status-20261127.json'
STATUS_DOC = HERE / 'NATIVE_EXPORT_20261127.md'
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
PREVIOUS = ROOT / 'assets/native-client-ui/inventory-v1/manifest.json'
spec = util.spec_from_file_location('cap_inventory_source_helpers', ROOT / 'scripts/build-native-extra-icons.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
base.HERE, base.PLAN, base.DOC = HERE, PLAN, DOC
codec = base.codec
_verified_generation = base.verified_generation
_inspected_mother = base.inspected_mother


def immutable(path, data, check):
    if path.is_file():
        if path.read_bytes() != data:
            raise ValueError(f'An already issued cap job/prompt cannot be changed in place: {path}')
        return
    base.save(path, data, check)


def immutable_json(path, value, check):
    immutable(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def source_selection(check):
    with base.ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != base.ARCHIVE_SHA:
            raise ValueError('Fixed cap source archive changed')
    catalog = json.loads(CATALOG.read_bytes())
    previous = json.loads(PREVIOUS.read_bytes())
    excluded = {i['nativePath'].casefold(): i for i in previous['items']
                if i['nativePath'].casefold().startswith('res/uires/icon/cap/')}
    if len(excluded) != 42:
        raise ValueError('Cap old prepared inventory exclusion must contain exactly 42 native paths')
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        raw_index = archive.read(catalog['sourceMember'])
        if base.sha(raw_index) != catalog['sourceMemberSha256'] or catalog['sourceArchiveSha256'] != base.ARCHIVE_SHA:
            raise ValueError('Cap actual archive catalog index differs from pinned restoration metadata')
        by_item = {i['item_id']: i for i in json.loads(raw_index)['items']}
        all_paths = {n[len(base.PREFIX):] for n in archive.namelist()
                     if n.startswith(base.PREFIX + 'res/uiRes/icon/cap/') and n.lower().endswith('.img')}
        records = []
        for row in sorted((i for i in catalog['items'] if i['category'] == 'cap'), key=lambda i: i['resource_id']):
            actual = by_item[row['item_id']]
            if any(row[k] != actual[k] for k in ('category', 'resource_id', 'name', 'description', 'installed_files')):
                raise ValueError('Cap catalog/source item identity fields disagree')
            paths = [p for p in row['installed_files'] if p.startswith('res/uiRes/icon/cap/') and p.lower().endswith('.img')]
            if len(paths) != 1 or paths[0] not in all_paths:
                raise ValueError('Cap item does not have one explicit source inventory IMG')
            native_path = paths[0]
            source_sha = base.sha(archive.read(base.PREFIX + native_path))
            if native_path.casefold() in excluded:
                if excluded[native_path.casefold()]['sourceSha256'] != source_sha:
                    raise ValueError('Previously adopted cap source SHA differs from fixed archive')
                continue
            records.append({'nativePath': native_path, 'category': 'cap', 'resourceNumber': row['resource_id'],
                'itemId': row['item_id'], 'sourceName': row['name'], 'sourceDescription': row['description'],
                'sourceSha256': source_sha, 'catalogRecord': row})
        if len(all_paths) != 447 or len(records) != 405 or len({r['nativePath'] for r in records}) != 405:
            raise ValueError('Cap census is not 447 originals minus 42 prepared equals 405 remaining')
        if {r['nativePath'].casefold() for r in records} | set(excluded) != {p.casefold() for p in all_paths}:
            raise ValueError('Cap explicit source/exclusion paths do not close over all 447 originals')
    selection = {'schemaVersion': 1, 'scope': '405 remaining cap inventory IMG paths only; world character parts excluded',
        'catalog': base.ref(CATALOG), 'alreadyPreparedInventoryManifest': base.ref(PREVIOUS),
        'sourceArchiveRestorationIndex': {'member': catalog['sourceMember'], 'sha256': catalog['sourceMemberSha256']},
        'originalNativePathCount': 447, 'excludedAlreadyPreparedCount': 42,
        'excludedNativePaths': sorted(i['nativePath'] for i in excluded.values()), 'resources': records,
        'worldAnimationIncluded': False, 'sourceOfficialAuthenticity': catalog['officialOriginalAuthenticity']}
    base.save_json(HERE / 'source-selection.json', selection, check)
    return selection


def prepare_jobs(source, check):
    by_path = {r['nativePath']: r for r in source['resources']}
    groups, jobs, pending = [], [], []
    for page in range((len(source['uniqueRgbaClasses']) + 23) // 24):
        classes = source['uniqueRgbaClasses'][page * 24:(page + 1) * 24]
        cols, rows = (6, 4) if len(classes) == 24 else (7, 3)
        if cols * rows != len(classes):
            raise ValueError('Cap job must have exact complete cells without empty filler')
        job_id = f'cap-{page + 1:02}'
        contact = base.contact(classes, HERE / 'job-source-contacts' / (job_id + '.png'), check, cols)
        cells = []
        for slot, cls in enumerate(classes):
            if len(cls['positions']) != 1:
                raise ValueError('Unexpected cap alias requires explicit complete-state handling')
            record = by_path[cls['positions'][0]['nativePath']]
            cells.append({'slot': slot, 'classIndex': cls['classIndex'], 'nativePath': record['nativePath'],
                'itemId': record['itemId'], 'category': 'cap', 'resourceNumber': record['resourceNumber'],
                'sourceName': record['sourceName'], 'sourceSize': cls['size'],
                'sourceDecodedRgbaSha256': cls['decodedRgbaSha256'], 'sourcePositions': cls['positions']})
        group = {'jobId': job_id, 'sourceContact': contact, 'grid': {'columns': cols, 'rows': rows,
                  'cellCount': len(cells), 'order': 'row-major'}, 'cells': cells}
        groups.append(group)
        notes_path = HERE / 'semantic-parts' / (job_id + '.json')
        if not notes_path.is_file():
            pending.append(job_id)
            continue
        notes = json.loads(notes_path.read_bytes())
        if notes['jobId'] != job_id or set(notes['classes']) != {str(c['classIndex']) for c in cells}:
            raise ValueError('Cap page descriptions do not exactly cover its source classes')
        prompt = (f'为原创游戏《灵葫大作战》绘制道家Q版高清手绘头饰库存母图，精确{cols}列×{rows}行，恰好{len(cells)}格，'
            '严格横向逐行顺序，不增加空位、占位图、格线、标签、编号、文字或水印。'
            '每格是独立完整的商品图标，不能复制一顶冠、一个面具或同一张脸给不同编号。'
            '帽子仍是帽子，面具仍是面具，头套/玩偶头仍是该类型，发型仍保留发型身份与原角度；不要把所有物品改成道冠。'
            '若本体是发型或人偶头，可绘下述全新Q脸/头形，完全原创、无现实人物相似性，不复制任何旧IP五官、标记或专属服饰细节。'
            '不要画完整人物身体、四肢、世界角色动作、场景、地面投影或旧展示角色；也不要给纯帽子强加人脸。'
            '附件1邮件图与附件2组队图只参考我们的圆润精细道家Q手绘：温润玉绿、象牙白、暖金，适量朱砂和桃粉，'
            '同时保留每件自己明确的颜色材质、形状与身份；软绢、绒毛、木、玉、金属有区别，不变成统一金冠材质。'
            '附件3是本页真实源图，只参考商品类型、方向、形状关系和组件位置；旧蓝框/示意脸/商标不照搬，'
            '不复制旧RGB或旧Alpha轮廓，不描摹旧动漫或真人头像。所有新图必须是独立重新手绘。'
            '真正RGBA透明背景，主体外Alpha0，不能米白底、灰底、彩雾、棋盘或连格背景。'
            '每格完整部件全部留在本格，四周尽量至少24px真透明、相邻物至少48px透明间隔；'
            '帽尖、长耳、角、羽、穗、长发、鬓发、蝴蝶结和小附属件完整不跨格，不截断。\n\n')
        for cell in cells:
            note = notes['classes'][str(cell['classIndex'])]
            if not note.get('sourceVisualObservation') or not note.get('ownArtworkRequest'):
                raise ValueError('Each cap class requires an actual observation and individual new design')
            cell.update(note)
            prompt += (f'第{cell["slot"] + 1}格（行{cell["slot"] // cols + 1}列{cell["slot"] % cols + 1}，'
                       f'cap资源{cell["resourceNumber"]}）：{note["ownArtworkRequest"]}\n')
        prompt_path = HERE / 'prompts' / (job_id + '.txt')
        immutable(prompt_path, prompt.encode('utf-8'), check)
        references = [base.ref(ROOT / 'references/image/01-mail-event.png'), base.ref(ROOT / 'references/image/team-ui-v2.png'), contact]
        actual_input = {'prompt': prompt, 'referenced_image_paths': [str((ROOT / r['file']).resolve()) for r in references],
                        'transparent_background': True}
        job = {'schemaVersion': 1, 'jobId': job_id, 'category': 'cap', 'grid': group['grid'],
            'motherOutput': (HERE / ('mother-' + job_id + '-v1.png')).relative_to(ROOT).as_posix(),
            'generationRecordOutput': (HERE / ('mother-' + job_id + '-v1.png.generation.json')).relative_to(ROOT).as_posix(),
            'prompt': base.ref(prompt_path), 'referencesInActualAttachmentOrder': references,
            'sourceSemanticPage': base.ref(notes_path), 'cells': cells, 'input': actual_input,
            'transparentBackground': True, 'minimumTransparentMarginPx': 24, 'visibleAlphaGateThreshold': 8,
            'worldAnimationIncluded': False, 'sourceOnly': True, 'modelInvokedByThisScript': False,
            'npackOuterCanvasExceptionsDoNotApply': True}
        job_path = HERE / ('imagegen-job-' + job_id + '.json')
        immutable_json(job_path, job, check)
        jobs.append({'jobId': job_id, **base.ref(job_path), 'cellCount': len(cells), 'toolInputField': 'input'})
    base.save_json(HERE / 'source-job-groups.json', {'schemaVersion': 1, 'groups': groups}, check)
    base.save_json(HERE / 'generation-jobs.json', {'schemaVersion': 1, 'sourceRecords': base.ref(HERE / 'source-records.json'),
        'jobs': jobs, 'readyJobCount': len(jobs), 'plannedJobCount': len(groups), 'pendingSemanticPages': pending,
        'plannedCellCounts': [g['grid']['cellCount'] for g in groups], 'jobInputsImmutableAfterFirstIssue': True,
        'sourceOnly': True, 'nativeWorldAnimationIncluded': False, 'modelInvokedByThisScript': False}, check)
    return groups, jobs


def source_stage(check=False, documentation=True):
    source = base.prepare_sources(source_selection(check), check)
    if (source['sourceResourceCount'], source['declaredFramePositions'], source['decodedNonemptyPositions'], source['independentRgbaClasses']) != (405, 405, 405, 405):
        raise ValueError('Cap source census differs from inspected 405 unique single-frame scope')
    if any(r['declaredFramePositions'] != 1 or r['decodedNonemptyPositions'] != 1
           or len(r['metadata']['frames']) != 1 or len(r['positions']) != 1
           for r in source['resources']):
        raise ValueError('Every cap inventory resource must contain exactly one complete nonempty frame')
    versions = dict(sorted(Counter(str(r['metadata']['version']) for r in source['resources']).items()))
    modes = dict(sorted(Counter(str(f['pixelMode']) for r in source['resources']
                               for f in r['metadata']['frames']).items()))
    if versions != {'65536': 366, '65537': 39} or modes != {'3': 366, '8': 39}:
        raise ValueError('Actual cap DIMG version/pixel-mode census differs from independently inspected source')
    if any(r['sourcePacked'] or not r['sourceLoose'] for r in source['resources']):
        raise ValueError('Cap source scope unexpectedly gained packed or missing loose resources')
    groups, jobs = prepare_jobs(source, check)
    if not documentation:
        return source, groups, [json.loads((ROOT / row['file']).read_bytes()) for row in jobs]
    base.save_json(PLAN, {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'sourceRecords': base.ref(HERE / 'source-records.json'),
        'sourceSelection': base.ref(HERE / 'source-selection.json'), 'generationJobs': base.ref(HERE / 'generation-jobs.json'),
        'originalNativePathCount': 447, 'excludedAlreadyPreparedCount': 42, 'remainingNativeResourceCount': 405,
        'declaredFramePositions': 405, 'decodedNonemptyPositions': 405, 'independentSourceRgbaClasses': 405,
        'sourceDimgVersionCounts': versions, 'sourcePixelModeCounts': modes,
        'sourceSingleNonemptyFramePerResourceVerified': True, 'allSourceFramesFullyDecoded': True,
        'sourceLooseResourceCount': 405, 'sourcePackedResourceCount': 0,
        'catalogResourceNumberRange': [min(r['resourceNumber'] for r in source['resources']),
                                       max(r['resourceNumber'] for r in source['resources'])],
        'catalogItemIdRange': [min(r['itemId'] for r in source['resources']), max(r['itemId'] for r in source['resources'])],
        'observedCatalogNameMismatchExamples': [
            {'resourceNumber': 275, 'sourceName': '校服裙摆套装', 'observedInventoryType': 'black baseball cap, not skirt'},
            {'resourceNumber': 334, 'sourceName': '那美克星怪兽头', 'observedInventoryType': 'black-gray full helmet with white teeth guard'},
            {'resourceNumber': 335, 'sourceName': '木乃伊博士头部', 'observedInventoryType': 'purple-green wide brim asymmetric hat'},
            {'resourceNumber': 592, 'sourceName': '雨伞', 'observedInventoryType': 'gold round-ear animal hood, not umbrella'}],
        'plannedJobCount': len(groups), 'readyJobCount': len(jobs), 'sourceOnly': True, 'worldAnimationIncluded': False,
        'nativeExported': False, 'providedClientMutated': False, 'visualAccepted': False, 'fullGameArtComplete': False}, check)
    base.save(DOC, ('# cap头饰库存：源与不可变绘图任务\n\n'
        '固定原QQTang-Local ZIP中447条cap库存路径，明确排除旧inventory-v1已准备的42条，剩405资源/405完整非空单帧/405独立RGBA，'
        '没有真别名可少画。366个65536/mode3、39个65537/mode8，按实际catalog category/resourceNumber/itemId/installed_files与ZIP原索引逐项核验，'
        '不按文件数字猜商品ID。实际剩余resourceNumber范围26–632、itemId范围234–13029，均405个loose原件、0个packed；范围不表示连续或版本号。'
        '原件官方身份仍未确认，只作为当前固定社区客户端参考，DIMG容器版本不等于QQ堂发行版本。\n\n'
        '17页源联系图为16×24+21件；逐页实际查看后，每件有实际观察与独立道家Q头饰设计，保持帽/面具/头套/玩偶/冠/发型的类型、朝向和完整组件。'
        '旧IP或真人形象完全原创重设，不能各ID同顶冠。每页semantic-parts、prompt和imagegen-job-cap-NN.json一经发出不可原地改写；'
        '该JSON的input字段就是root实际内置图像工具的完整参数，仍待真实调用/返回记录。\n\n'
        '按图核对的名称错位示例：cap275名“校服裙摆套装”实际为黑鸭舌帽；cap334名“那美克星怪兽头”实际为黑灰齿口全盔；'
        'cap335名“木乃伊博士头部”实际为紫绿异形宽檐帽；cap592名“雨伞”实际为金色圆耳兽帽。绘图按实际可见本体，未用名称编造形状。\n\n'
        '本脚本只准备源证据与绘图任务，不调用模型、不导出native、不运行原程序/GUI、不改客户端或Git。'
        '后续原画需要实际Alpha8空走廊检查、完整RGBA格加24透明canvas、raw留白WARN诚实保留；'
        'npack曾批准的两个原PNG外边例外完全不适用于cap，未知可见边缘接触仍须修复。'
        '这里只库存图标，不计人物世界动画，视觉/运行与整款完成仍未通过。\n').encode('utf-8'), check)
    base.save(HERE / 'README.md', ('# cap余量库存源计划\n\n447−旧42=405条完整单帧路径，405独立RGBA；17页真实源联系图，逐件原创头饰设计。'
        '不可变imagegen-job-cap-NN.json的input可直接交root内置图像工具，来源和原位置完整记录。'
        '本阶段只源与任务、不生成、不导出或安装；不计人物世界动画，整款未完成。\n\n'
        '[范围与限制](../../../docs/NATIVE_CAP_EXTRA_20261116.md)\n').encode('utf-8'), check)
    return source, groups, [json.loads((ROOT / row['file']).read_bytes()) for row in jobs]


def verified_generation(job):
    """Verify the exact immutable host input, never infer hidden model settings."""
    mother_ref, generation_ref, generation = _verified_generation(job)
    base.ref(ROOT / job['prompt']['file'], job['prompt']['sha256'])
    submission = generation['submission']
    submitted = json.loads((ROOT / base.ref(ROOT / submission['file'], submission['sha256'])['file']).read_bytes())
    if submitted['input'] != job['input']:
        raise ValueError('Actual cap host parameters differ from the complete immutable job input')
    if (generation.get('tool'), generation.get('route'), generation.get('actualModel'), generation.get('actualQuality')) != (
            'image_gen.imagegen', 'builtin', None, None):
        raise ValueError('Cap requires its actual builtin host record with undisclosed model/quality kept null')
    if 'actualModel' not in generation or 'actualQuality' not in generation:
        raise ValueError('Cap actual model/quality evidence must be explicitly recorded as unknown')
    if generation.get('submittedParameters') != {'model': None, 'quality': None, 'transparent_background': True}:
        raise ValueError('Cap generation record must distinguish undisclosed model/quality from actual transparency input')
    with Image.open(ROOT / mother_ref['file']) as mother:
        if (mother.format, mother.mode, list(mother.size), list(mother.getchannel('A').getextrema())
            if mother.mode == 'RGBA' else None) != (
                'PNG', 'RGBA', generation['nativeSize'], generation['alphaExtrema']):
            raise ValueError('Actual cap mother PNG/RGBA geometry/alpha differs from its real record')
        if (generation.get('width'), generation.get('height'), generation.get('format'), generation.get('mode')) != (
                mother.width, mother.height, 'PNG', 'RGBA'):
            raise ValueError('Cap generation width/height/format/mode declarations differ from its actual PNG')
    return mother_ref, generation_ref, generation


def inspect_mother(job):
    # The frozen generic inspector has no npack outer-edge exceptions. It keeps
    # every raw RGBA sample, chooses only real Alpha8 three-pixel empty cuts,
    # rejects any visible ownership edge contact, and proves full reassembly.
    entries, audit = _inspected_mother(job)
    for cut in audit['ownershipCuts']:
        cut['rawRequested48PxCorridorWarning'] = not cut['requested48PixelCorridorAchieved']
    if any(c['rawRequested48PxCorridorWarning'] for c in audit['ownershipCuts']):
        audit['artworkWarnings'].append('raw-requested-48px-intercell-corridor-not-achieved-true-3px-cut-retained')
    mother = ROOT / audit['mother']['file']
    with Image.open(mother) as image:
        histogram = image.getchannel('A').histogram()
    audit.update({'alphaHistogram256': histogram, 'alpha0Pixels': histogram[0],
        'alpha1To7Pixels': sum(histogram[1:8]), 'alpha8To199Pixels': sum(histogram[8:200]),
        'alpha200To255Pixels': sum(histogram[200:]), 'rawBackgroundNotAssumedAllAlpha0': True,
        'outerEdgeExceptionsAllowed': False, 'backgroundKeyingPerformed': False,
        'largestComponentSelectionPerformed': False, 'visibleAlphaGateThreshold': 8})
    return entries, audit


def gate_implementation_id():
    frozen = base.ref(ROOT / 'scripts/build-native-extra-icons.py')['sha256']
    own = inspect.getsource(verified_generation) + inspect.getsource(inspect_mother)
    return base.sha((frozen + '\n' + own).encode('utf-8'))


def audit_mothers(jobs, check=False, output_path=None):
    gate_id = gate_implementation_id()
    contracts = [{'jobId': job['jobId'], **base.ref(HERE / ('imagegen-job-' + job['jobId'] + '.json'))}
                 for job in jobs]
    output_path = output_path or HERE / 'master-grid-audit.json'
    reusable = {}
    cache_paths = list(dict.fromkeys([output_path, HERE / 'master-grid-audit.json', HERE / 'repair-grid-audit.json']))
    if not check:
        for cache_path in cache_paths:
            if not cache_path.is_file():
                continue
            previous = json.loads(cache_path.read_bytes())
            previous_contracts = {row['jobId']: row for row in previous.get('sourceJobContracts', [])}
            for row in previous.get('items', []):
                reusable.setdefault(row['jobId'], []).append((previous.get('gateImplementationSha256'),
                    previous_contracts.get(row['jobId']), row))
    records = []
    for job, contract in zip(jobs, contracts, strict=True):
        missing = [name for name in ('motherOutput', 'generationRecordOutput') if not (ROOT / job[name]).is_file()]
        record = {'jobId': job['jobId'], 'missingOutputFields': missing,
                  'nativeWorldAnimationIncluded': False, 'visualAccepted': False, 'nativeRuntimeVerified': False}
        if missing:
            record.update({'state': 'awaiting-real-host-generation', 'passed': False})
        else:
            try:
                mother, generation, _ = verified_generation(job)
            except (ValueError, KeyError, OSError) as exc:
                record.update({'state': 'invalid-generation-evidence', 'passed': False, 'failure': str(exc),
                               'mother': base.ref(ROOT / job['motherOutput']),
                               'generationRecord': base.ref(ROOT / job['generationRecordOutput'])})
            else:
                cached = next((row for prior_gate, prior_contract, row in reusable.get(job['jobId'], [])
                    if prior_gate == gate_id and prior_contract == contract and
                    row.get('state') in ('technical-gate-passed', 'requires-real-host-image-edit') and
                    row.get('mother') == mother and row.get('generationRecord') == generation), None)
                if cached is not None:
                    # Submission, attachments and actual PNG metadata were
                    # reverified above. Reuse only the unchanged raw geometry
                    # measurement; --check deliberately never uses this cache.
                    records.append(copy.deepcopy(cached))
                    continue
                try:
                    _, measured = inspect_mother(job)
                    record.update({'state': 'technical-gate-passed', **measured})
                except (ValueError, KeyError, OSError) as exc:
                    record.update({'state': 'requires-real-host-image-edit', 'passed': False, 'failure': str(exc),
                                   'mother': base.ref(ROOT / job['motherOutput']),
                                   'generationRecord': base.ref(ROOT / job['generationRecordOutput'])})
            if record['state'] != 'technical-gate-passed':
                try:
                    with Image.open(ROOT / job['motherOutput']) as image:
                        if image.mode == 'RGBA':
                            hist = image.getchannel('A').histogram()
                            record.update({'alphaExtrema': list(image.getchannel('A').getextrema()),
                                'alphaHistogram256': hist, 'alpha0Pixels': hist[0], 'alpha1To7Pixels': sum(hist[1:8]),
                                'alpha8To199Pixels': sum(hist[8:200]), 'alpha200To255Pixels': sum(hist[200:]),
                                'rawBackgroundNotAssumedAllAlpha0': True})
                except (ValueError, OSError) as exc:
                    record['imageDiagnosticFailure'] = str(exc)
        records.append(record)
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-27', 'items': records,
        'gateImplementationSha256': gate_id, 'sourceJobContracts': contracts,
        'plannedJobCount': len(jobs), 'returnedJobCount': sum(not r['missingOutputFields'] for r in records),
        'passedJobCount': sum(r['passed'] for r in records), 'allOwnershipPassed': all(r['passed'] for r in records),
        'actualVisibleAlphaThreshold': 8, 'minimumInternalEmptyCutGutterPx': 3,
        'rawRequestedMarginPx': 24, 'rawRequestedIntercellCorridorPx': 48,
        'capOuterCanvasExceptionsAllowed': False, 'failedOriginalMothersPreserved': True,
        'pixelCodeBackgroundKeyingPermitted': False, 'visualAccepted': False, 'nativeRuntimeVerified': False,
        'fullGameArtComplete': False}
    base.save_json(output_path, report, check)
    return report


def prepare_fix_jobs(jobs, check=False):
    paint_jobs = style_selected_jobs(jobs)
    audit = audit_mothers(paint_jobs, check)
    by_id = {j['jobId']: j for j in paint_jobs}
    registry_path = HERE / 'fix-generation-jobs.json'
    registry = json.loads(registry_path.read_bytes()) if registry_path.is_file() else {'schemaVersion': 1, 'jobs': []}
    known = {j['jobId']: j for j in registry['jobs']}
    selection_path = HERE / 'selected-fix-requests.json'
    chosen = {'overrides': repair_request_choices()}
    requests = []
    for measured in audit['items']:
        if measured['state'] != 'requires-real-host-image-edit':
            continue
        original = by_id[measured['jobId']]
        job_id = original['jobId'] + '-fix-01'
        immutable_json(HERE / 'initial-mother-audits' / (original['jobId'] + '.json'),
            {'schemaVersion': 1, 'jobId': original['jobId'], 'immutableSourceJob':
                base.ref(HERE / ('imagegen-job-' + original['jobId'] + '.json')),
             'actualInitialMotherMeasurement': measured, 'failedOriginalMotherPreserved': True,
             'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
        selection = chosen['overrides'].get(original['jobId'])
        if selection is not None:
            request_path = ROOT / selection['request']['file']
            base.ref(request_path, selection['request']['sha256'])
            selected = json.loads(request_path.read_bytes())
            if (selected['jobId'], selected['repairsJobId']) != (selection['fixJobId'], original['jobId']) or known.get(selected['jobId']) != selected:
                raise ValueError('Cap selected repair request differs from its issued registry entry')
            requests.append(selected)
            continue
        prompt = ('编辑附件1这张已经绘好的原创道家Q版头饰库存母图。必须保留各格独立设计、'
            '商品类型、朝向、发型/帽子/面罩/头套的区别、完整附属组件与原来的横向逐行顺序。'
            f'严格{original["grid"]["columns"]}列×{original["grid"]["rows"]}行、恰好{len(original["cells"])}件，'
            '没有多余空格、标签、文字或网格线。附件2与3参考已验收的道家Q版画法，附件4只核对商品类型、格序与朝向。'
            '将每件完整头饰连同长耳、发丝、冠尖、角、羽毛、结带和小配件适当等比缩小并完整置于本格内，'
            '四边至少24px实际Alpha0透明留白，格间至少48px实际透明沟槽；外母图边缘也不能碰到任何可见主体。'
            '真正RGBA透明背景，主体外Alpha0，移除连接格子的米白底、彩色雾和背景残带；白毛、白绢和高光仍是主体。'
            '这是一次真实图像编辑，不能以抠色、删除小组件、抬高Alpha阈值或裁掉边缘代替。'
            f'本张实测技术问题：{measured["failure"]}。\n')
        prompt_path = HERE / 'prompts' / (job_id + '.txt')
        immutable(prompt_path, prompt.encode('utf-8'), check)
        references = [measured['mother'], *original['referencesInActualAttachmentOrder']]
        request = {**original, 'jobId': job_id, 'repairsJobId': original['jobId'],
            'originalJobId': original.get('originalJobId', original['jobId']),
            'motherOutput': (HERE / ('mother-' + job_id + '-v1.png')).relative_to(ROOT).as_posix(),
            'generationRecordOutput': (HERE / ('mother-' + job_id + '-v1.png.generation.json')).relative_to(ROOT).as_posix(),
            'prompt': base.ref(prompt_path), 'referencesInActualAttachmentOrder': references,
            'input': {'prompt': prompt, 'referenced_image_paths': [str((ROOT / r['file']).resolve()) for r in references],
                      'transparent_background': True}, 'sourceOnly': False,
            'originalFailedMother': measured['mother'], 'originalGenerationRecord': measured['generationRecord'],
            'measuredInitialFailure': measured['failure'], 'rootVisualReviewRequired': True}
        if 'styleReferenceRevision' in original:
            request['inheritedStyleSnapshotSources'] = original['styleReferenceRevision']['styleSnapshotSources']
            request.pop('styleReferenceRevision', None)
            request.pop('priorUnsubmittedRequest', None)
        request['repairsPaintRequest'] = base.ref(HERE / ('imagegen-job-' + original['jobId'] + '.json'))
        immutable_json(HERE / ('imagegen-job-' + job_id + '.json'), request, check)
        known[job_id] = request
        choice_path = HERE / 'repair-request-selections' / (job_id + '.json')
        immutable_json(choice_path, {'schemaVersion': 1, 'selectedOn': '2026-11-27',
            'selectionAuthority': 'Actual measured failed mother in the authorized cap completion pipeline',
            'paintJobId': original['jobId'], 'fixJobId': job_id,
            'request': base.ref(HERE / ('imagegen-job-' + job_id + '.json')),
            'supersedesRequest': None, 'imageModelInvokedByConverter': False}, check)
        requests.append(request)
    base.save_json(HERE / 'initial-mother-audit.json', audit, check)
    base.save_json(HERE / 'fix-generation-jobs.json', {'schemaVersion': 1, 'jobs': [known[k] for k in sorted(known)],
        'imageModelInvokedByConverter': False, 'requiresRealHostImageEdit': True,
        'selectedRequests': base.ref(selection_path) if selection_path.is_file() else None,
        'additionalSelectedRequestRecords': [base.ref(p) for p in sorted((HERE / 'repair-request-selections').glob('*.json'))],
        'initialMotherAudit': base.ref(HERE / 'initial-mother-audit.json')}, check)
    return requests


def current_style_snapshots():
    refs, origins = [], []
    for name in ('01-mail-event.png', 'team-ui-v2.png'):
        path = ROOT / 'references/image/current-20261127' / name
        reference = base.ref(path)
        sidecar = Path(str(path) + '.source.json')
        origin = json.loads(sidecar.read_bytes())
        if (origin['file'], origin['sha256']) != (reference['file'], reference['sha256']):
            raise ValueError('Cap current style snapshot differs from its original-path source record')
        refs.append(reference)
        origins.append({'snapshot': reference, 'sourceRecord': base.ref(sidecar),
                        'sourceAbsolutePath': origin['sourceAbsolutePath'], 'purpose': origin['role']})
    return refs, origins


def style_selected_jobs(jobs):
    path = HERE / 'selected-style-requests-20261127.json'
    if not path.is_file():
        return jobs
    selection = json.loads(path.read_bytes())
    if not set(selection['overrides']).issubset(j['jobId'] for j in jobs):
        raise ValueError('Cap style selection includes an unknown original source job')
    style_refs, origins = current_style_snapshots()
    if selection['styleSnapshotSources'] != origins:
        raise ValueError('Cap style request selection source snapshot provenance changed')
    result = []
    allowed_changes = {'jobId', 'originalJobId', 'motherOutput', 'generationRecordOutput',
                       'referencesInActualAttachmentOrder', 'input', 'priorUnsubmittedRequest', 'styleReferenceRevision'}
    for original in jobs:
        override = selection['overrides'].get(original['jobId'])
        if override is None:
            result.append(original)
            continue
        original_ref = base.ref(HERE / ('imagegen-job-' + original['jobId'] + '.json'))
        request_ref = base.ref(ROOT / override['request']['file'], override['request']['sha256'])
        revised = json.loads((ROOT / request_ref['file']).read_bytes())
        if override['replacesUnsubmittedRequest'] != original_ref or revised['priorUnsubmittedRequest'] != original_ref:
            raise ValueError('Cap style revision is not bound to its exact original immutable request')
        if (revised['jobId'], revised['originalJobId']) != (override['jobId'], original['jobId']):
            raise ValueError('Cap style request/source job identity differs')
        if request_ref != base.ref(HERE / ('imagegen-job-' + revised['jobId'] + '.json')):
            raise ValueError('Cap style revision is not its separately issued immutable job file')
        if set(revised) - set(original) - allowed_changes or any(revised.get(k) != v for k, v in original.items() if k not in allowed_changes):
            raise ValueError('Cap style revision changed source cells, prompt, grid or another non-style contract')
        expected_refs = [*style_refs, *original['referencesInActualAttachmentOrder'][2:]]
        expected_input = copy.deepcopy(original['input'])
        expected_input['referenced_image_paths'] = [str((ROOT / r['file']).resolve()) for r in expected_refs]
        if revised['referencesInActualAttachmentOrder'] != expected_refs or revised['input'] != expected_input:
            raise ValueError('Cap style revision must replace only its two actual style attachments')
        if revised['styleReferenceRevision']['styleSnapshotSources'] != origins:
            raise ValueError('Cap style revision current snapshot/F-path evidence differs')
        expected_output = (HERE / ('mother-' + revised['jobId'] + '-v1.png')).relative_to(ROOT).as_posix()
        if (revised['motherOutput'], revised['generationRecordOutput']) != (expected_output, expected_output + '.generation.json'):
            raise ValueError('Cap style revision must have its own mother and generation output paths')
        result.append(revised)
    return result


def repair_request_choices():
    """Merge append-only explicit choices without invalidating prior indexes."""
    base_path = HERE / 'selected-fix-requests.json'
    result = copy.deepcopy(json.loads(base_path.read_bytes())['overrides']) if base_path.is_file() else {}
    pending = [(path, json.loads(path.read_bytes())) for path in
               sorted((HERE / 'repair-request-selections').glob('*.json'))]
    while pending:
        progressed, remaining = False, []
        for path, selection in pending:
            paint_id = selection['paintJobId']
            prior = result.get(paint_id)
            supersedes = selection.get('supersedesRequest')
            if (prior is None and supersedes is not None) or (prior is not None and supersedes != prior['request']):
                remaining.append((path, selection))
                continue
            base.ref(ROOT / selection['request']['file'], selection['request']['sha256'])
            result[paint_id] = {'fixJobId': selection['fixJobId'], 'request': selection['request'],
                                'selectionRecord': base.ref(path)}
            progressed = True
        if not progressed:
            raise ValueError('Cap repair selection has conflicting choices or a missing explicit predecessor')
        pending = remaining
    return result


def validate_fix_jobs(jobs):
    path = HERE / 'fix-generation-jobs.json'
    if not path.is_file():
        return
    originals = {j['jobId']: j for j in style_selected_jobs(jobs)}
    registry = json.loads(path.read_bytes())
    fixes = registry['jobs']
    expected_choices = [base.ref(p) for p in sorted((HERE / 'repair-request-selections').glob('*.json'))]
    if registry.get('additionalSelectedRequestRecords', []) != expected_choices:
        raise ValueError('Cap append-only repair choice record paths/SHAs differ from the issued registry')
    ids = set()
    for fix in fixes:
        original = originals.get(fix.get('repairsJobId'))
        if original is None or re.fullmatch(re.escape(original['jobId']) + r'-fix-[0-9]{2}', fix['jobId']) is None or fix['jobId'] in ids:
            raise ValueError('Cap fix has an unknown original, duplicate identity or unsupported issue version')
        ids.add(fix['jobId'])
        immutable_path = HERE / ('imagegen-job-' + fix['jobId'] + '.json')
        if json.loads(immutable_path.read_bytes()) != fix:
            raise ValueError('Cap aggregate repair differs from its individually issued immutable imagegen job')
        if fix['cells'] != original['cells'] or fix['grid'] != original['grid']:
            raise ValueError('Cap repair changed the complete source slot/class/grid contract')
        for correction in fix.get('semanticCorrections', []):
            matches = [cell for cell in original['cells'] if cell['classIndex'] == correction['classIndex']]
            if (len(matches) != 1 or matches[0]['nativePath'] != correction['nativePath'] or
                    matches[0]['slot'] + 1 != correction['slot']):
                raise ValueError('Cap semantic repair human slot ordinal/class/native path differs from its source cell')
        if fix['originalFailedMother'] != base.ref(ROOT / original['motherOutput']) or fix['originalGenerationRecord'] != base.ref(ROOT / original['generationRecordOutput']):
            raise ValueError('Cap repair original mother/generation hash no longer matches its actual initial output')
        target_ref = fix.get('actualEditTargetMother', fix['originalFailedMother'])
        if fix['referencesInActualAttachmentOrder'][0] != target_ref:
            raise ValueError('Cap repair actual edit target must be its first actual image attachment')
        if 'actualEditTargetMother' in fix:
            target_job_ref = fix['priorActualFailedRepairJob']
            base.ref(ROOT / target_job_ref['file'], target_job_ref['sha256'])
            target_job = json.loads((ROOT / target_job_ref['file']).read_bytes())
            if target_job['jobId'] == fix['jobId'] or target_job['cells'] != fix['cells'] or target_job['grid'] != fix['grid']:
                raise ValueError('Cap repeated repair changed its actual predecessor source/grid contract')
            if target_ref != base.ref(ROOT / target_job['motherOutput']) or fix['priorActualFailedRepairGenerationRecord'] != base.ref(ROOT / target_job['generationRecordOutput']):
                raise ValueError('Cap repeated repair target does not match its actual failed predecessor return')
            base.ref(ROOT / fix['priorActualFailedRepairAudit']['file'], fix['priorActualFailedRepairAudit']['sha256'])
        if 'priorUnsubmittedRequest' in fix:
            prior_ref = fix['priorUnsubmittedRequest']
            base.ref(ROOT / prior_ref['file'], prior_ref['sha256'])
            prior = json.loads((ROOT / prior_ref['file']).read_bytes())
            style_refs, origins = current_style_snapshots()
            allowed = {'jobId', 'originalJobId', 'motherOutput', 'generationRecordOutput',
                       'referencesInActualAttachmentOrder', 'input', 'priorUnsubmittedRequest', 'styleReferenceRevision'}
            if set(fix) - set(prior) - allowed or any(fix.get(k) != v for k, v in prior.items() if k not in allowed):
                raise ValueError('Cap repair style revision changed another issued repair contract field')
            expected_refs = [prior['referencesInActualAttachmentOrder'][0], *style_refs,
                             *prior['referencesInActualAttachmentOrder'][3:]]
            expected_input = copy.deepcopy(prior['input'])
            expected_input['referenced_image_paths'] = [str((ROOT / r['file']).resolve()) for r in expected_refs]
            if fix['referencesInActualAttachmentOrder'] != expected_refs or fix['input'] != expected_input or fix['styleReferenceRevision']['styleSnapshotSources'] != origins:
                raise ValueError('Cap repair style revision must retain failed mother first and source contact fourth')
    selection_path = HERE / 'selected-fix-requests.json'
    if selection_path.is_file() or (HERE / 'repair-request-selections').is_dir():
        selected = repair_request_choices()
        known = {fix['jobId']: fix for fix in fixes}
        for paint_id, chosen in selected.items():
            fix = known[chosen['fixJobId']]
            if paint_id not in originals or fix['repairsJobId'] != paint_id or chosen['request'] != base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')):
                raise ValueError('Cap explicit repair request selection differs from its immutable issued job')


def selected_jobs(jobs):
    validate_fix_jobs(jobs)
    jobs = style_selected_jobs(jobs)
    path = HERE / 'selected-mothers.json'
    if not path.is_file():
        return jobs
    selection = json.loads(path.read_bytes())
    if not set(selection['overrides']).issubset(j['jobId'] for j in jobs):
        raise ValueError('Cap selected mothers includes an unknown source job')
    fixes = {j['jobId']: j for j in json.loads((HERE / 'fix-generation-jobs.json').read_bytes())['jobs']}
    selected_requests = repair_request_choices()
    result = []
    for original in jobs:
        override = selection['overrides'].get(original['jobId'])
        if override is None:
            result.append(original)
            continue
        fix = fixes[override['fixJobId']]
        if selected_requests[original['jobId']]['fixJobId'] != fix['jobId']:
            raise ValueError('Cap returned mother selection does not match the explicitly chosen repair request')
        expected_choice = selected_requests[original['jobId']].get('selectionRecord') or base.ref(HERE / 'selected-fix-requests.json')
        if override.get('requestSelectionRecord') != expected_choice:
            raise ValueError('Cap returned mother selection differs from its immutable request-choice record')
        expected_semantic_review = semantic_repair_review(fix, required=bool(fix.get('semanticCorrections')))
        if override.get('semanticCorrectionReview') != expected_semantic_review:
            raise ValueError('Cap returned semantic repair selection differs from its actual-image criterion review')
        expected = base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json'))
        if override['repairJobFile'] != expected or fix['repairsJobId'] != original['jobId']:
            raise ValueError('Cap selected repair differs from the actual issued immutable fix job path/SHA')
        initial_audit = base.ref(HERE / 'initial-mother-audits' / (original['jobId'] + '.json'))
        if override.get('initialMotherAudit') != initial_audit:
            raise ValueError('Cap selected repair initial failure snapshot path/SHA differs')
        snapshot = json.loads((ROOT / initial_audit['file']).read_bytes())['actualInitialMotherMeasurement']
        if snapshot['mother'] != fix['originalFailedMother'] or snapshot['generationRecord'] != fix['originalGenerationRecord']:
            raise ValueError('Cap selected repair does not match its own immutable initial failure snapshot')
        for key in ('mother', 'generationRecord'):
            base.ref(ROOT / override[key]['file'], override[key]['sha256'])
        if (fix['motherOutput'], fix['generationRecordOutput']) != (override['mother']['file'], override['generationRecord']['file']):
            raise ValueError('Cap selected repair is not its actual immutable job output')
        result.append({**original, **fix, 'originalJobId': original.get('originalJobId', original['jobId']), 'selection': base.ref(path)})
    return result


def semantic_repair_review(job, required=False):
    if not job.get('semanticCorrections'):
        return None
    path = HERE / 'semantic-repair-reviews' / (job['jobId'] + '.json')
    if not path.is_file():
        if required:
            raise ValueError('Cap semantic repair still needs an actual returned-image criterion review: ' + job['jobId'])
        return None
    review = json.loads(path.read_bytes())
    expected_classes = sorted(c['classIndex'] for c in job['semanticCorrections'])
    if (review.get('actualReturnedImageOpened') is not True or review.get('criterionChecksPassed') is not True or
            review.get('reviewedClassIndexes') != expected_classes or
            review.get('mother') != base.ref(ROOT / job['motherOutput']) or
            review.get('generationRecord') != base.ref(ROOT / job['generationRecordOutput'])):
        raise ValueError('Cap semantic correction review does not match the actual selected return and source classes')
    return base.ref(path)


def select_fixes(jobs, check=False):
    validate_fix_jobs(jobs)
    registry = {j['jobId']: j for j in json.loads((HERE / 'fix-generation-jobs.json').read_bytes())['jobs']}
    request_selection = {'overrides': repair_request_choices()}
    fixes = []
    for paint_id, chosen in request_selection['overrides'].items():
        fix = registry[chosen['fixJobId']]
        if chosen['request'] != base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')) or fix['repairsJobId'] != paint_id:
            raise ValueError('Cap chosen repair request path/SHA/paint-source contract differs')
        fixes.append(fix)
    repair_audit = audit_mothers(fixes, check, HERE / 'repair-grid-audit.json')
    measured_repairs = {row['jobId']: row for row in repair_audit['items']}
    overrides, pending, pending_technical, pending_semantic, initial_audits = {}, [], [], [], []
    for fix in fixes:
        if not all((ROOT / fix[k]).is_file() for k in ('motherOutput', 'generationRecordOutput')):
            pending.append(fix['jobId'])
            continue
        measured = measured_repairs[fix['jobId']]
        if not measured['passed']:
            pending_technical.append({'jobId': fix['jobId'], 'state': measured['state'], 'failure': measured.get('failure')})
            continue
        mother, generation = measured['mother'], measured['generationRecord']
        semantic_review = semantic_repair_review(fix)
        if fix.get('semanticCorrections') and semantic_review is None:
            pending_semantic.append(fix['jobId'])
            continue
        initial_audit = base.ref(HERE / 'initial-mother-audits' / (fix['repairsJobId'] + '.json'))
        snapshot = json.loads((ROOT / initial_audit['file']).read_bytes())['actualInitialMotherMeasurement']
        if snapshot['mother'] != fix['originalFailedMother'] or snapshot['generationRecord'] != fix['originalGenerationRecord']:
            raise ValueError('Cap selected fix initial failure snapshot does not match its immutable original mother')
        initial_audits.append(initial_audit)
        overrides[fix['repairsJobId']] = {'mother': mother, 'generationRecord': generation,
            'fixJobId': fix['jobId'], 'repairJobFile': base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')),
            'initialMotherAudit': initial_audit,
            'requestSelectionRecord': request_selection['overrides'][fix['repairsJobId']].get('selectionRecord') or
                base.ref(HERE / 'selected-fix-requests.json'), 'semanticCorrectionReview': semantic_review}
    base.save_json(HERE / 'selected-mothers.json', {'schemaVersion': 1, 'overrides': overrides,
        'pendingReturnedRepairs': pending, 'failedOriginalMothersRemainRecorded': True,
        'pendingTechnicalRepairs': pending_technical,
        'pendingSemanticReviews': pending_semantic,
        'initialAudits': initial_audits, 'selectionVisualAccepted': False}, check)
    selected_jobs(jobs)


def native_contacts(source, resources, check=False):
    by_path = {r['nativePath']: r for r in resources}
    classes = {c['classIndex']: c for c in source['uniqueRgbaClasses']}
    groups = json.loads((HERE / 'source-job-groups.json').read_bytes())['groups']
    contacts = []
    for group in groups:
        columns, cell_w, cell_h = group['grid']['columns'], 224, 360
        sheet = Image.new('RGB', (columns * cell_w, group['grid']['rows'] * cell_h), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for ordinal, cell in enumerate(group['cells']):
            original, item = classes[cell['classIndex']], by_path[cell['nativePath']]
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
        contacts.append({'jobId': group['jobId'], **base.ref(path), 'sourceOwnLightOwnDark': True})
    return contacts


def delivery_references(source, jobs, manifest, check=False):
    classes = {c['classIndex']: c for c in source['uniqueRgbaClasses']}

    def actual_mother_record(job):
        mother_ref, generation_ref, generation = verified_generation(job)
        references = []
        for attached in job['referencesInActualAttachmentOrder']:
            row = {**base.ref(ROOT / attached['file'], attached['sha256']),
                   'absolutePath': str((ROOT / attached['file']).resolve())}
            name = Path(attached['file']).name
            if name == '01-mail-event.png':
                row['purpose'] = '已验收道家Q版界面风格：玉绿、象牙白、暖金配色、圆润手绘与材质层次'
            elif name == 'team-ui-v2.png':
                row['purpose'] = '已验收道家Q版面板/控件的精细画法、金玉材质与轮廓完成度'
            elif 'job-source-contacts/' in attached['file']:
                row['purpose'] = '本页真实源物件类型、朝向、形状关系与组件归属；不复制原RGB/Alpha或旧IP'
                row['compositeContainsOriginalImages'] = [
                    {**base.ref(ROOT / classes[c['classIndex']]['sourcePng']['file']),
                     'absolutePath': str((ROOT / classes[c['classIndex']]['sourcePng']['file']).resolve()),
                     'classIndex': c['classIndex'], 'nativePath': c['nativePath']}
                    for c in job['cells']]
            else:
                row['purpose'] = '本页已生成原画的真实图像编辑输入：保留各格独立身份、画法、完整组件和格序'
            if name in ('01-mail-event.png', 'team-ui-v2.png'):
                row['referenceSnapshotVersion'] = ('current-20261127' if '/current-20261127/' in attached['file']
                                                   else 'historical actual submitted snapshot')
                sidecar = Path(str(ROOT / attached['file']) + '.source.json')
                if sidecar.is_file():
                    origin = json.loads(sidecar.read_bytes())
                    if (origin['file'], origin['sha256']) != (attached['file'], attached['sha256']):
                        raise ValueError('Cap delivered style reference differs from its snapshot source record')
                    row.update({'snapshotSourceRecord': base.ref(sidecar),
                        'sourceAbsolutePath': origin['sourceAbsolutePath'], 'sourcePurpose': origin['role'],
                        'snapshotCopiedOn': origin['copiedOn'],
                        'sourceTrace': '实际附图是仓库快照；此来源记录将其逐字节追溯至F盘原路径'})
                else:
                    row['sourceTrace'] = '历史真实提交的仓库附件；保留旧路径与SHA，不倒填当前F盘新版本'
            references.append(row)
        return {'jobId': job['jobId'], 'sourceJobId': job.get('originalJobId', job['jobId']),
            'outputRole': 'actual-host-generated-mother', 'image': mother_ref,
            'absolutePath': str((ROOT / job['motherOutput']).resolve()), 'referencesActuallyAttached': references,
            'referencesWereActualImageInputs': True, 'referenceOpeningEvidenceNotFabricatedByConverter': True,
            'immutableRequest': base.ref(HERE / ('imagegen-job-' + job['jobId'] + '.json')),
            'generationRecord': generation_ref, 'actualSubmission': generation['submission'],
            'actualReturnedMetadata': generation['returnedMetadata'], 'actualPrompt': generation['prompt'],
            'actualModel': generation['actualModel'], 'actualQuality': generation['actualQuality'],
            'requestPrompt': job['prompt'], 'derivedNativePaths': [c['nativePath'] for c in job['cells']]}

    records = [actual_mother_record(job) for job in jobs]
    selected_outputs = {row['image']['file'] for row in records}
    history_by_output = {}
    for request_path in sorted(HERE.glob('imagegen-job-*.json')):
        job = json.loads(request_path.read_bytes())
        if not all((ROOT / job[key]).is_file() for key in ('motherOutput', 'generationRecordOutput')):
            continue
        record = actual_mother_record(job)
        record['selectedForNativeExport'] = record['image']['file'] in selected_outputs
        record['sourceNativePaths'] = record.pop('derivedNativePaths')
        if record['image']['file'] in history_by_output:
            raise ValueError('Cap actual generation history must have one immutable request per actual output')
        history_by_output[record['image']['file']] = record
    history = list(history_by_output.values())
    if not selected_outputs.issubset(history_by_output):
        raise ValueError('Cap selected native mothers must all belong to verified actual generation history')
    by_class = {cell['classIndex']: row for job, row in zip(jobs, records, strict=True) for cell in job['cells']}
    by_source_job = {row['sourceJobId']: row for row in records}
    derived, contacts, emitted = [], [], set()
    for item in manifest['items']:
        for frame in item['frames']:
            if frame.get('empty'):
                continue
            row = by_class[frame['classIndex']]
            inherited_refs = []
            for original_ref in row['referencesActuallyAttached']:
                reference = {k: v for k, v in original_ref.items() if k != 'compositeContainsOriginalImages'}
                if 'compositeContainsOriginalImages' in original_ref:
                    reference['compositeOriginalsListedUnderMotherJobId'] = row['jobId']
                inherited_refs.append(reference)
            origin = frame['derivedFrom']
            provenance = json.loads((ROOT / origin['provenance']['file']).read_bytes())
            candidates = [
                ('unmodified-raw-ownership-cell', provenance['rawUnmodifiedOwnershipCell'],
                 '完整母图ownership矩形裁切；全部原RGBA、低Alpha尾部与组件原样保留'),
                ('transparent-canvas-packaged-cell', origin['paintedCell'],
                 '完整raw格无mask添加四边24px Alpha0透明canvas；不是新模型生成'),
                ('native-decoded-png', {k: frame[k] for k in ('file', 'sha256')},
                 '自有可见主体等比居中fit后编码到原DIMG，再从磁盘IMG解码；不是新模型生成')]
            for role, picture, purpose in candidates:
                if picture['file'] in emitted:
                    continue
                emitted.add(picture['file'])
                output = {'outputRole': role, 'image': base.ref(ROOT / picture['file'], picture['sha256']),
                    'absolutePath': str((ROOT / picture['file']).resolve()), 'nativePath': item['nativePath'],
                    'classIndex': frame['classIndex'], 'motherJobId': row['jobId'],
                    'derivedFromActualMother': row['image'], 'motherAbsolutePath': row['absolutePath'],
                    'derivationPurpose': purpose, 'inheritedActualGenerationReferences': inherited_refs,
                    'generationRecord': origin['generationRecord'], 'newModelGeneration': False}
                if role == 'native-decoded-png':
                    output['nativeImg'] = {k: item[k] for k in ('file', 'sha256')}
                    output['nativeImgAbsolutePath'] = str((ROOT / item['file']).resolve())
                derived.append(output)
    by_native = {item['nativePath']: item for item in manifest['items']}
    for contact in manifest['previews']:
        row = by_source_job[contact['jobId']]
        job = next(job for job in jobs if job.get('originalJobId', job['jobId']) == contact['jobId'])
        inputs = []
        for cell in job['cells']:
            original = classes[cell['classIndex']]['sourcePng']
            native = by_native[cell['nativePath']]['frames'][0]
            for picture, purpose in [(original, 'source行：原客户端完整单帧静态解码，仅作类型/方向对照'),
                                     (native, 'own-light与own-dark行：同一磁盘原生IMG解码PNG，仅改变展示底色')]:
                inputs.append({**base.ref(ROOT / picture['file'], picture['sha256']),
                    'absolutePath': str((ROOT / picture['file']).resolve()), 'purpose': purpose})
        contacts.append({'outputRole': 'native-source-light-dark-contact',
            'image': base.ref(ROOT / contact['file'], contact['sha256']),
            'absolutePath': str((ROOT / contact['file']).resolve()), 'motherJobId': row['jobId'],
            'directCompositionInputImages': inputs,
            'inheritedActualGenerationReferences': row['referencesActuallyAttached'],
            'newModelGeneration': False, 'nativeRuntimeVerified': False, 'visualAccepted': False})
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-27', 'images': records,
        'actualGenerationHistory': history, 'actualReturnedGenerationCount': len(history),
        'nonselectedActualMotherCount': sum(not row['selectedForNativeExport'] for row in history),
        'derivedImages': derived, 'nativeContacts': contacts,
        'actualMotherCount': len(records), 'derivedImageCount': len(derived), 'nativeContactCount': len(contacts),
        'actualMotherCountScope': 'One selected real mother per original grid job; earlier edit-source mothers are listed in the actual attached references',
        'nativeDecodedImageCount': sum(row['outputRole'] == 'native-decoded-png' for row in derived),
        'sourceCompositeIsGeometryOnly': True, 'imageModelInvokedByConverter': False,
        'allDeliveredPngOutputsHaveAbsoluteReferencePathsAndPurposes': True}
    path = HERE / 'delivery-reference-list.json'
    base.save_json(path, report, check)
    lines = ['# cap成图实际参考图清单', '', '逐张列出宿主提交时实际附上的图片；源拼图仅用于商品类型、朝向和组件归属。', '',
        f'最终原生导出采用{len(records)}张母图；真实返回共{len(history)}张，其中'
        f'{sum(not row["selectedForNativeExport"] for row in history)}张保留为未采用的初稿或修稿证据。'
        '各次调用的model/quality均未由宿主披露，保持null。', '']
    for row in [*records, *(row for row in history if not row['selectedForNativeExport'])]:
        lines.extend([f'## {row["jobId"]}', '', f'成图：`{row["absolutePath"]}`', ''])
        if row.get('selectedForNativeExport') is False:
            lines.extend(['此图是保留的真实历史返回；未用于最终原生导出。', ''])
        for reference in row['referencesActuallyAttached']:
            lines.append(f'- `{reference["absolutePath"]}`：{reference["purpose"]}')
            if reference.get('sourceAbsolutePath'):
                lines.append(f'  来源原路径：`{reference["sourceAbsolutePath"]}`；快照来源记录：`{(ROOT / reference["snapshotSourceRecord"]["file"]).resolve()}`')
            elif reference.get('referenceSnapshotVersion'):
                lines.append('  ' + reference['sourceTrace'])
            if reference.get('compositeContainsOriginalImages'):
                lines.append('  拼图所含原图：' + '、'.join('`' + f['absolutePath'] + '`' for f in reference['compositeContainsOriginalImages']))
        lines.append('')
    lines.extend(['# 每张派生图的实际参考与用途', '',
        '以下是可复核的裁切、透明canvas包装、原生解码和对照拼图；均不是额外模型生成。完整拼图原图已在各母图条目列明。', ''])
    for row in [*derived, *contacts]:
        lines.extend([f'## {row["outputRole"]}：{row["absolutePath"]}', ''])
        if row.get('derivedFromActualMother'):
            lines.append(f'- 直接原画：`{row["motherAbsolutePath"]}`；{row["derivationPurpose"]}')
        for reference in row.get('inheritedActualGenerationReferences', []):
            lines.append(f'- 原画实际附图：`{reference["absolutePath"]}`；{reference["purpose"]}')
            if reference.get('sourceAbsolutePath'):
                lines.append(f'  来源原路径：`{reference["sourceAbsolutePath"]}`；快照来源记录：`{(ROOT / reference["snapshotSourceRecord"]["file"]).resolve()}`')
            elif reference.get('referenceSnapshotVersion'):
                lines.append('  ' + reference['sourceTrace'])
        if row.get('directCompositionInputImages'):
            lines.append('- 本拼图实际输入原图：')
            lines.extend(f'  - `{reference["absolutePath"]}`：{reference["purpose"]}'
                         for reference in row['directCompositionInputImages'])
        lines.append('')
    base.save(HERE / 'REFERENCE_IMAGES.md', ('\n'.join(lines) + '\n').encode('utf-8'), check)
    return base.ref(path)


def disk_readback(source, manifest, check=False):
    originals = {r['nativePath']: r for r in source['resources']}
    rows, classes, unique = [], {}, {}
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        for item in manifest['items']:
            original = originals[item['nativePath']]
            raw = archive.read(original['sourceArchiveMember'])
            native = (ROOT / item['file']).read_bytes()
            if base.sha(raw) != original['sourceSha256'] or base.sha(native) != item['sha256'] or raw == native:
                raise ValueError('Cap on-disk native source/hash/actual replacement differs')
            actual_metadata, _ = codec.reader.inspect_dimg(native, metadata_only=True)
            expected_metadata = copy.deepcopy(original['metadata'])
            expected_metadata['sha256'] = base.sha(native)
            cursor, preserved_ranges = 0, []
            for source_frame, expected_frame in zip(original['metadata']['frames'], expected_metadata['frames'], strict=True):
                start = source_frame['pixelDataOffset']
                end = start + source_frame['pixelByteLength']
                if raw[cursor:start] != native[cursor:start]:
                    raise ValueError('Cap actual on-disk native nonpixel declarations or raw frame offset changed')
                preserved_ranges.append([cursor, start])
                expected_frame['encodedPixelSha256'] = base.sha(native[start:end])
                cursor = end
            if len(native) != len(raw) or native[cursor:] != raw[cursor:] or actual_metadata != expected_metadata:
                raise ValueError('Cap disk native complete metadata/nonpixel byte extent differs')
            preserved_ranges.append([cursor, len(raw)])
            frames = []
            for frame, actual_frame, binding in zip(item['frames'], actual_metadata['frames'], original['positions'], strict=True):
                if binding['empty']:
                    if not frame['empty'] or not actual_frame['empty']:
                        raise ValueError('Cap source empty position changed')
                    continue
                decoded = codec.decode_native_frame(native, actual_frame)
                with Image.open(ROOT / frame['file']) as png:
                    if png.mode != 'RGBA' or png.size != decoded.size or png.tobytes() != decoded.tobytes():
                        raise ValueError('Cap actual on-disk IMG decode does not match on-disk PNG RGBA')
                if decoded.size != (actual_frame['width'], actual_frame['height']) or base.sha(decoded.tobytes()) != frame['decodedRgbaSha256']:
                    raise ValueError('Cap on-disk decoded size/RGBA hash differs')
                histogram = decoded.getchannel('A').histogram()
                if histogram[0] == 0 or sum(histogram[8:]) == 0:
                    raise ValueError('Cap own native frame lacks visible art or real transparent samples')
                key = (decoded.size, base.sha(decoded.tobytes()))
                index = binding['classIndex']
                if classes.setdefault(index, key) != key or unique.setdefault(key, index) != index:
                    raise ValueError('Cap source aliases changed or independent own rasters collapsed')
                frames.append({'index': frame['index'], 'classIndex': index, 'size': list(decoded.size),
                    'pixelMode': actual_frame['pixelMode'], 'rawFrameOffset': actual_frame['frameOffset'],
                    'decodedPng': base.ref(ROOT / frame['file']), 'decodedRgbaSha256': key[1],
                    'alphaExtrema': list(decoded.getchannel('A').getextrema()), 'alpha0Pixels': histogram[0],
                    'alpha1To7Pixels': sum(histogram[1:8]), 'alpha8To15Pixels': sum(histogram[8:16]),
                    'onDiskNativeDecodedRgbaEqualsOnDiskPng': True})
            rows.append({'nativePath': item['nativePath'], 'nativeImg': base.ref(ROOT / item['file']),
                'completeMetadataComparedToSource': True, 'onlyPixelHashAndContainerHashDiffer': True,
                'sourceSizeModeOrderRawOffsetAndNonpixelBytesPreserved': True,
                'exactNonpixelByteRangesHalfOpen': preserved_ranges, 'frames': frames, 'passed': True})
    if (len(rows), len(classes), len(unique)) != (405, 405, 405):
        raise ValueError('Cap disk readback must verify 405 native resources and 405 independent own rasters')
    path = HERE / 'native-byte-readback.json'
    base.save_json(path, {'schemaVersion': 1, 'capturedOn': '2026-11-27', 'items': rows,
        'nativeResourceCount': len(rows), 'decodedPngCount': sum(len(r['frames']) for r in rows),
        'independentOwnNativeRgbaClasses': len(unique), 'actualDiskFilesReadBack': True,
        'sourceExactRgbaAliasesPreserved': True, 'sourceProgramsExecuted': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'fullGameArtComplete': False, 'passed': True}, check)
    return base.ref(path)


def export_native(source, jobs, check=False):
    selected = selected_jobs(jobs)
    selected_ids = {job['jobId'] for job in selected}
    pending_choices = [choice['fixJobId'] for choice in repair_request_choices().values()
                       if choice['fixJobId'] not in selected_ids]
    if pending_choices:
        raise ValueError('Cap explicitly selected repairs are not yet returned, reviewed and selected: ' + ', '.join(pending_choices))
    semantic_reviews = [semantic_repair_review(job, required=True) for job in selected if job.get('semanticCorrections')]
    if len(selected) != 17 or sum(len(j['cells']) for j in selected) != 405:
        raise ValueError('Cap export needs all 17 actual mothers and all 405 independent classes')
    distributions, warnings_by_path = [], {}
    for job in selected:
        _, measured = inspect_mother(job)
        proofs = {r['slot']: r for r in measured['cells']}
        for cell in job['cells']:
            rect = proofs[cell['slot']]['sourceCellRectLTRB']
            row = cell['slot'] // job['grid']['columns']
            short_adjacent_cuts = [c for c in measured['ownershipCuts']
                if not c['requested48PixelCorridorAchieved'] and
                ((c['axis'] == 'y' and c['actual'] in (rect[1], rect[3])) or
                 (c['axis'] == 'x' and c['row'] == row and c['actual'] in (rect[0], rect[2])))]
            warnings_by_path[cell['nativePath']] = (
                ['raw-requested-48px-intercell-corridor-not-achieved-true-3px-cut-retained']
                if short_adjacent_cuts else [])
        distributions.append({k: measured[k] for k in ('jobId', 'mother', 'generationRecord', 'nativeSize',
            'alphaExtrema', 'alphaHistogram256', 'alpha0Pixels', 'alpha1To7Pixels', 'alpha8To199Pixels',
            'alpha200To255Pixels', 'rawBackgroundNotAssumedAllAlpha0')})
    base.save_json(HERE / 'mother-alpha-distribution.json', {'schemaVersion': 1, 'items': distributions,
        'actualOwnershipVisibleAlphaThreshold': 8, 'allLowAlphaRgbaPreservedInCompleteRawAndPackagedCells': True,
        'backgroundKeyingOrAlphaThresholdIncreasePerformed': False, 'visualAccepted': False,
        'nativeRuntimeVerified': False}, check)
    by_path = {r['nativePath']: r for r in source['resources']}
    semantics = {str(c['classIndex']): c for j in jobs for c in j['cells']}
    corrected_semantics = {}
    for job in selected:
        if not job.get('semanticCorrections'):
            continue
        review_ref = semantic_repair_review(job, required=True)
        review = json.loads((ROOT / review_ref['file']).read_bytes())
        request_ref = base.ref(HERE / ('imagegen-job-' + job['jobId'] + '.json'))
        for correction in job['semanticCorrections']:
            description = correction.get('ownArtworkDescriptionAfterCorrection')
            if description is None:
                description = ' '.join(review['observations'][:3])
            if not isinstance(description, str) or not description.strip():
                raise ValueError('Cap selected semantic correction needs its actual final artwork description')
            corrected_semantics[str(correction['classIndex'])] = {
                'ownArtworkDescription': description,
                'semanticCorrection': {'request': request_ref, 'criterionReview': review_ref,
                    'classIndex': correction['classIndex'], 'prompt': job['prompt'],
                    'slotOrdinal1Based': correction['slot'],
                    'sourceCellSlotZeroBased': correction['slot'] - 1,
                    'actualReturnedImageOpened': True, 'criterionChecksPassed': True,
                    'visualAccepted': False}}
    original_save, original_contacts = base.save, base.native_contacts

    def cap_save(path, content, replay=False):
        if path.resolve() in (PLAN.resolve(), DOC.resolve(), (HERE / 'README.md').resolve()):
            return
        if path.resolve() == (HERE / 'manifest.json').resolve():
            manifest = json.loads(content)
            reference_list = delivery_references(source, selected, manifest, replay)
            for item in manifest['items']:
                original = by_path[item['nativePath']]
                for field in ('itemId', 'category', 'resourceNumber', 'sourceName'):
                    item[field] = original[field]
                note = semantics[str(original['positions'][0]['classIndex'])]
                item.update({'sourceVisualObservation': note['sourceVisualObservation'],
                    'ownArtworkDescription': note['ownArtworkRequest'], 'inventoryOnly': True, 'worldAnimationIncluded': False})
                correction = corrected_semantics.get(str(original['positions'][0]['classIndex']))
                if correction is not None:
                    item['initialOwnArtworkRequest'] = note['ownArtworkRequest']
                    item.update(correction)
                item['artworkWarnings'] = sorted(set(item['artworkWarnings']) | set(warnings_by_path[item['nativePath']]))
                for frame in item['frames']:
                    if frame.get('empty'):
                        continue
                    with Image.open(ROOT / frame['file']) as image:
                        hist = image.getchannel('A').histogram()
                        frame.update({'nativeAlphaExtrema': list(image.getchannel('A').getextrema()),
                            'nativeAlpha1To7Pixels': sum(hist[1:8]), 'nativeAlpha8To15Pixels': sum(hist[8:16])})
            manifest.update({'scope': '405 remaining explicitly catalog-bound cap inventory IMG paths; world animation excluded',
                'sourceSelection': base.ref(HERE / 'source-selection.json'), 'sourceCatalog': base.ref(CATALOG),
                'originalNativeResourceCount': 447, 'excludedAlreadyPreparedNativeResourceCount': 42,
                'convertedNativeResourceCount': len(manifest['items']), 'inventoryOnly': True, 'worldAnimationIncluded': False,
                'motherAlphaDistribution': base.ref(HERE / 'mother-alpha-distribution.json'),
                'deliveryReferenceList': reference_list, 'nativeDiskReadback': disk_readback(source, manifest, replay),
                'styleRequestSelection': base.ref(HERE / 'selected-style-requests-20261127.json')
                    if (HERE / 'selected-style-requests-20261127.json').is_file() else None,
                'repairRequestSelection': base.ref(HERE / 'selected-fix-requests.json')
                    if (HERE / 'selected-fix-requests.json').is_file() else None,
                'additionalRepairRequestSelections': [base.ref(path) for path in
                    sorted((HERE / 'repair-request-selections').glob('*.json'))],
                'semanticRepairCriterionReviews': semantic_reviews,
                'semanticReviewChecklist': base.ref(HERE / 'semantic-review-checklist-20261127.json')
                    if (HERE / 'semantic-review-checklist-20261127.json').is_file() else None,
                'semanticReviewChecklistIsPendingTextContractNotReturnedArtworkAcceptance': True,
                'initialMotherSemanticSpotChecks': base.ref(HERE / 'mother-semantic-observations-20261127.json')
                    if (HERE / 'mother-semantic-observations-20261127.json').is_file() else None,
                'additionalMotherSemanticSpotChecks': [base.ref(path) for path in
                    sorted(HERE.glob('mother-semantic-observations-*-20261127.json'))],
                'sourceFramePositions': 405, 'capOuterCanvasExceptionsAllowed': False,
                'actualModel': None, 'actualQuality': None, 'entrypoint': base.ref(Path(__file__).resolve())})
            manifest['converterSources'] = [base.ref(Path(__file__).resolve()), *manifest['converterSources']]
            if manifest['independentOwnNativeRgbaClasses'] != 405 or len(manifest['previews']) != 17:
                raise ValueError('Cap needs 405 distinct native own rasters and 17 native source/light/dark contacts')
            content = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        original_save(path, content, replay)

    try:
        base.save, base.native_contacts = cap_save, native_contacts
        base.export_native(source, selected, check)
    finally:
        base.save, base.native_contacts = original_save, original_contacts
    manifest_path = HERE / 'manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    reference_list = manifest['deliveryReferenceList']
    base.save_json(STATUS, {'schemaVersion': 1, 'capturedOn': '2026-11-27', 'manifest': base.ref(manifest_path),
        'historicalSourcePreparationPlan': base.ref(PLAN), 'historicalSourcePreparationDocument': base.ref(DOC),
        'sourceContract': manifest['sourceContract'], 'sourceSelection': base.ref(HERE / 'source-selection.json'),
        'sourceRecords': base.ref(HERE / 'source-records.json'), 'generationJobs': base.ref(HERE / 'generation-jobs.json'),
        'originalNativeResources': 447, 'excludedAlreadyPreparedResources': 42, 'convertedNativeResources': 405,
        'declaredFramePositions': 405, 'decodedNonemptyPositions': 405, 'independentSourceRgbaClasses': 405,
        'independentOwnNativeRgbaClasses': 405, 'nativeDiskReadback': manifest['nativeDiskReadback'],
        'deliveryReferenceList': reference_list, 'inventoryOnly': True, 'worldAnimationIncluded': False,
        'rawMarginWarningsRetained': True, 'visualAccepted': False, 'nativeRuntimeVerified': False,
        'providedClientMutated': False, 'installedToClient': False, 'fullGameArtComplete': False}, check)
    text = ('# cap余量库存原生候选\n\n'
        '固定ZIP原447条cap库存路径，明确排除旧inventory-v1的42条，本批405资源、405完整非空单帧、'
        '405类独立源RGBA与405类独立自有原生RGBA；没有真别名可少画。'
        '366个65536/mode3与39个65537/mode8，itemId/category/resourceNumber及installed_files均从实际ZIP原索引核验。\n\n'
        '17个源分组为16×24+21件；每组明确选择一张真实宿主母图，必要时采用真实编辑返回。'
        '初次图和修稿的逐次调用证据分别保留，不把选中母图数当作所有实际调用数。'
        '每件保留帽/冠/面罩/头套/发型的类型、方向和完整组件，'
        '有逐源观察与独立原创道家设计，不用一顶通用冠填充405资源。真实prompt、提交、返回记录和实际附件PNG逐项核验，'
        '宿主未披露的实际model/quality保持null。最初8张真实历史如实保留旧仓库附件；'
        '后续显式ref-revision与新修稿使用current-20261127快照，来源JSON逐字节追溯用户F盘原路径，不倒填旧历史。'
        '参考清单逐成图列出实际绝对路径、用途和源拼图包含的原图。\n\n'
        '可见ownership阈值固定8：内部切界优先48px透明走廊，最低仅允许至少3px实际空走廊；'
        'raw每侧24px或格间48px不足逐格逐cut保留WARN。任何外母图可见触边都会拦截，不继承npack特定PNG例外。'
        '完整raw格保留全部RGBA与Alpha1–7样本，无mask paste四边添加24px Alpha0 canvas，裁回逐RGBA相同；'
        '整母图重拼逐RGBA相同。不抠色、不删组件、不选最大组件、不抬阈值。mother-alpha-distribution保存256档真实Alpha分布，'
        'minAlpha0不被当作全底透明证明。\n\n'
        '只对完整静态库存主体做等比居中fit。405个磁盘原生IMG及405个磁盘decoded PNG实际回读比较；'
        '容器大小、mode、帧顺序、raw offset和全部非像素字节保留，完整metadata仅容器及像素哈希改变。'
        '--check重放所有来源、真实记录、裁切、缩放、编码、预览与磁盘回读，仅读取比较、不写文件。\n\n'
        '17页source/own浅底/own深底原生对照供候选检查。仅库存图标，不代表人物世界动作；'
        '视觉接受、原时序、运行及整款完成仍为false。本批不改实际客户端、统一包或Git。\n')
    text += '\n[逐成图实际参考图](REFERENCE_IMAGES.md) · [原生导出状态](native-export-status-20261127.json)\n'
    base.save(STATUS_DOC, text.encode('utf-8'), check)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--source', action='store_true', help='Replay source census and historical source-stage documentation only')
    mode.add_argument('--jobs', action='store_true', help='Replay immutable source jobs without native export')
    mode.add_argument('--audit', action='store_true', help='Measure available actual returned mothers; missing ones stay pending')
    mode.add_argument('--fix-jobs', action='store_true', help='Prepare true host edit jobs only for actual measured blockers')
    mode.add_argument('--select-fixes', action='store_true', help='Select verified returned fixes after their strict gates pass')
    parser.add_argument('--check', action='store_true', help='Read-only deterministic byte replay; never writes')
    args = parser.parse_args()
    # Live host calls may read these frozen PNG attachments concurrently.
    # Audits, repairs and native exports only compare source/job bytes; they
    # never truncate/rewrite even a byte-identical issued reference image.
    source_check = args.check or (HERE / 'generation-jobs.json').is_file()
    source, groups, jobs = source_stage(source_check, documentation=args.source or args.jobs or not (HERE / 'manifest.json').is_file())
    base.verified_generation, base.inspected_mother = verified_generation, inspect_mother
    result = {'sourceResources': 405, 'declaredPositions': 405, 'nonemptyPositions': 405,
        'independentRgbaClasses': 405, 'plannedJobs': len(groups), 'readyJobs': len(jobs)}
    if args.audit:
        audit = audit_mothers(selected_jobs(jobs), args.check)
        result.update({'returnedJobs': audit['returnedJobCount'], 'passedJobs': audit['passedJobCount'],
                       'allOwnershipPassed': audit['allOwnershipPassed']})
    elif args.fix_jobs:
        result['fixJobs'] = [j['jobId'] for j in prepare_fix_jobs(jobs, args.check)]
    elif args.select_fixes:
        select_fixes(jobs, args.check)
        selection = json.loads((HERE / 'selected-mothers.json').read_bytes())
        result.update({'selectedFixesVerified': True,
            'selectedFixJobIds': [row['fixJobId'] for row in selection['overrides'].values()],
            'pendingRepairReturns': selection['pendingReturnedRepairs'],
            'pendingTechnicalRepairs': selection['pendingTechnicalRepairs'],
            'pendingSemanticReviews': selection['pendingSemanticReviews']})
    elif not (args.source or args.jobs):
        manifest = export_native(source, jobs, args.check)
        result.update({'nativeResources': len(manifest['items']), 'nativeDiskReadbackPassed': True,
            'nativeRuntimeVerified': False, 'visualAccepted': False, 'fullGameArtComplete': False})
    else:
        result['sourceOnly'] = True
    print(json.dumps(result))


if __name__ == '__main__':
    main()
