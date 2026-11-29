"""Isolated enter70 + huanying103 static inventory production; root alone invokes IG.
Only this batch and its dated docs are writable. No original programs are executed.
"""
import argparse
from collections import Counter
import copy
from functools import lru_cache
import hashlib
from importlib import util
import inspect
import io
import json
from pathlib import Path
import re
import zipfile
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/entrance-trail-extra-v1'
PLAN = ROOT / 'docs/NATIVE_ENTRANCE_TRAIL_EXTRA_20261129.json'
DOC = PLAN.with_suffix('.md')
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
INSTALLED = ROOT / 'assets/native-client-bundle/review-v1/manifest.json'
TOTAL = 173
spec = util.spec_from_file_location('entrance_trail_frozen_primitives', ROOT / 'scripts/build-native-extra-icons.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
base.HERE, base.PLAN, base.DOC = HERE, PLAN, DOC
_raw_save = base.save

def _scoped_save(path, content, check=False):
    resolved = path.resolve()
    if not (resolved.is_relative_to(HERE.resolve()) or resolved in (PLAN.resolve(), DOC.resolve())):
        raise ValueError('Entrance/trail writer escaped its isolated asset/docs scope')
    return _raw_save(path, content, check)

base.save = _scoped_save
codec = base.codec
_verified_generation, _inspected_mother = base.verified_generation, base.inspected_mother


def immutable(path, content, check=False):
    if path.is_file():
        if path.read_bytes() != content:
            raise ValueError('Issued cladorn reference/job cannot change in place: ' + str(path))
        return
    base.save(path, content, check)

def immutable_json(path, value, check=False):
    immutable(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)

def source_selection(check=False):
    with base.ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != base.ARCHIVE_SHA:
            raise ValueError('Fixed source archive SHA differs')
    catalog = json.loads(CATALOG.read_bytes())
    installed = json.loads(INSTALLED.read_bytes())
    excluded = {r['nativePath'].casefold() for r in installed['items']}
    # Freeze the exclusion snapshot once; later aggregate changes must not change this issued batch.
    snapshot_path = HERE / 'installed-exclusion-snapshot.json'
    snapshot = {'schemaVersion':1, 'bundleAtPreparation': base.ref(INSTALLED),
        'coveredNativePaths': sorted(excluded), 'preparedOn':'2026-11-29'}
    if snapshot_path.exists():
        snapshot = json.loads(snapshot_path.read_bytes())
        excluded = set(snapshot['coveredNativePaths'])
    else:
        immutable_json(snapshot_path,snapshot,check)
    records, omitted = [], []
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        raw_catalog = archive.read(catalog['sourceMember'])
        if base.sha(raw_catalog) != catalog['sourceMemberSha256'] or catalog['sourceArchiveSha256'] != base.ARCHIVE_SHA:
            raise ValueError('Pinned inert item catalog differs')
        actual = {r['item_id']:r for r in json.loads(raw_catalog)['items']}
        source_paths = {p[len(base.PREFIX):] for p in archive.namelist() if
            any(p.startswith(base.PREFIX+'res/uiRes/icon/'+category+'/') for category in ('enter','huanying'))
            and p.lower().endswith('.img')}
        for row in sorted((r for r in catalog['items'] if r['category'] in ('enter','huanying')),
                          key=lambda r:(r['category'],r['resource_id'])):
            original = actual[row['item_id']]
            if any(original[k] != row[k] for k in ('category','resource_id','name','description','installed_files')):
                raise ValueError('Exact source catalog identity differs')
            paths = [p for p in row['installed_files'] if p.startswith('res/uiRes/icon/'+row['category']+'/') and p.lower().endswith('.img')]
            if len(paths)!=1 or paths[0] not in source_paths:
                raise ValueError('Catalog does not bind one actual inventory path')
            native = paths[0]
            if native.casefold() in excluded:
                omitted.append(native)
                continue
            records.append({'nativePath':native,'itemId':row['item_id'],'category':row['category'],
                'resourceNumber':row['resource_id'],'sourceName':row['name'],'sourceDescription':row['description'],
                'catalogRecord':{'file':CATALOG.relative_to(ROOT).as_posix(),'sha256':base.sha(CATALOG.read_bytes()),
                    'itemId':row['item_id'],'category':row['category'],'resourceNumber':row['resource_id']},
                'sourceSha256':base.sha(archive.read(base.PREFIX+native))})
    if Counter(r['category'] for r in records)!={'enter':70,'huanying':103} or len(omitted)!=1 or omitted!=['res/uiRes/icon/enter/enter32.img']:
        raise ValueError('Measured enter/huanying exclusion census differs')
    selection={'schemaVersion':1,'capturedOn':'2026-11-29','sourceArchive':base.ref(base.ARCHIVE),
        'sourceCatalog':base.ref(CATALOG),'installedExclusionSnapshot':base.ref(snapshot_path),
        'excludedAlreadyCoveredPaths':omitted,'allSourceInventoryPathCount':len(source_paths),
        'sourceResourceCount':len(records),'resources':records,'inventoryOnly':True,
        'worldNamespaceOrItemIdGuessed':False,'sourceProgramsExecuted':False,'visualAccepted':False}
    base.save_json(HERE/'source-selection.json',selection,check)
    return selection


def prepare_sources(selection,check=False):
    package_path=ROOT/'.artifacts/reference-inputs/object.pkg'
    index_path=ROOT/'.artifacts/reference-inputs/object.idx'
    package,index=package_path.read_bytes(),index_path.read_bytes()
    packed={r['path'].replace(chr(92),'/').casefold():r for r in codec.reader.parse_index(index,len(package))['entries']}
    records,classes,by_pixels=[],[],{}
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        if archive.read(base.PREFIX+'data/object.pkg')!=package or archive.read(base.PREFIX+'data/object.idx')!=index:
            raise ValueError('Source package/index inert copies differ')
        for chosen in selection['resources']:
            path=chosen['nativePath'];raw=archive.read(base.PREFIX+path)
            if base.sha(raw)!=chosen['sourceSha256']:raise ValueError('Source binary SHA differs')
            if path.casefold() in packed:
                mirror,_=codec.reader.unpack_resource(package,packed[path.casefold()])
                if mirror!=raw:raise ValueError('Loose/package mirror differs')
            metadata,_=codec.reader.inspect_dimg(raw,metadata_only=True)
            if not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']:
                raise ValueError('Unrecognized source framing/tail is not generically allowed')
            positions=[]
            for frame in metadata['frames']:
                position={'nativePath':path,'frameIndex':frame['index'],'empty':frame['empty'],
                    'frameOffset':frame.get('frameOffset'),'classIndex':None}
                if not frame['empty']:
                    picture=codec.decode_native_frame(raw,frame);key=(picture.size,base.sha(picture.tobytes()))
                    if key not in by_pixels:
                        ci=len(classes);by_pixels[key]=ci;png=HERE/'source-decoded'/f'class-{ci:03}.png'
                        base.save_png(png,picture,check)
                        classes.append({'classIndex':ci,'size':list(picture.size),'decodedRgbaSha256':key[1],
                            'sourcePng':base.ref(png),'sourceAlphaExtrema':list(picture.getchannel('A').getextrema()),'positions':[]})
                    position['classIndex']=by_pixels[key];classes[position['classIndex']]['positions'].append(position.copy())
                positions.append(position)
            records.append({**chosen,'sourceArchiveMember':base.PREFIX+path,'sourceLoose':True,
                'sourcePacked':path.casefold() in packed,'declaredFramePositions':metadata['frameCount'],
                'decodedNonemptyPositions':sum(not f['empty']for f in metadata['frames']),
                'metadata':metadata,'positions':positions})
    source={'schemaVersion':1,'sourceArchive':base.ref(base.ARCHIVE),'sourcePackage':base.ref(package_path),
        'sourceIndex':base.ref(index_path),'selection':base.ref(HERE/'source-selection.json'),
        'resources':records,'uniqueRgbaClasses':classes,'sourceContacts':[],
        'sourceResourceCount':len(records),'declaredFramePositions':sum(r['declaredFramePositions']for r in records),
        'decodedNonemptyPositions':sum(r['decodedNonemptyPositions']for r in records),'independentRgbaClasses':len(classes),
        'sourceProgramsExecuted':False,'catalogMerchandiseIdMappingInferred':False,'sourceAlphaUsedToMaskOwnArt':False,
        'nativeTimingVerified':False,'visualAccepted':False,'nativeRuntimeVerified':False,'worldAnimationIncluded':False}
    if (len(records),source['declaredFramePositions'],source['decodedNonemptyPositions'],len(classes))!=(173,173,173,173):
        raise ValueError('Complete RGBA dedup/frame census differs')
    if Counter(r['metadata']['version']for r in records)!={65536:163,65537:10} or Counter(f['pixelMode']for r in records for f in r['metadata']['frames'])!={3:163,8:10}:
        raise ValueError('Version/pixel-mode census differs')
    base.save_json(HERE/'source-records.json',source,check)
    return source


def page_layouts(count):
    """Exact grids, no unpainted placeholders; retain early 24-cell pages."""
    layouts = {25: (5, 5), 24: (6, 4), 21: (7, 3), 20: (5, 4), 18: (6, 3),
               16: (4, 4), 15: (5, 3), 14: (7, 2), 12: (4, 3), 10: (5, 2),
               9: (3, 3), 8: (4, 2), 6: (3, 2), 4: (2, 2), 3: (3, 1), 2: (2, 1), 1: (1, 1)}
    preferred = (24, 25, 21, 20, 18, 16, 15, 14, 12)
    @lru_cache(None)
    def partition(left):
        if not left:
            return ()
        choices = []
        for size in preferred:
            if size <= left:
                tail = partition(left - size)
                if tail is not None:
                    choices.append((size, *tail))
        return min(choices, key=lambda v: (len(v), tuple(preferred.index(n) for n in v))) if choices else None
    sizes = partition(count)
    if sizes is None:
        if count in layouts:
            sizes = (count,)
        else:
            raise ValueError('Cladorn complete source classes cannot fit selected exact grids')
    return [(size, *layouts[size]) for size in sizes]

def prepare_groups(source,check=False):
    by_path={r['nativePath']:r for r in source['resources']};groups=[]
    for category in ('enter','huanying'):
        members=[c for c in source['uniqueRgbaClasses'] if by_path[c['positions'][0]['nativePath']]['category']==category]
        start=0
        for page,(size,columns,rows)in enumerate(page_layouts(len(members)),1):
            classes=members[start:start+size];start+=size;job_id=f'{category}-{page:02}'
            contact=base.contact(classes,HERE/'job-source-contacts'/(job_id+'.png'),check,columns)
            cells=[]
            for slot,cls in enumerate(classes):
                originals=[by_path[p['nativePath']]for p in cls['positions']];first=originals[0]
                cells.append({'slot':slot,'classIndex':cls['classIndex'],**{k:first[k]for k in ('nativePath','itemId','category','resourceNumber','sourceName')},
                    'sourceSize':cls['size'],'sourceDecodedRgbaSha256':cls['decodedRgbaSha256'],
                    'sourcePositions':cls['positions'],'sourceCatalogBindings':[{k:r[k]for k in ('nativePath','itemId','category','resourceNumber','sourceName')}for r in originals]})
            groups.append({'jobId':job_id,'category':category,'sourceContact':contact,
                'sourceContactOriginals':[{**c['sourcePng'],'classIndex':c['classIndex'],'purpose':'Actual complete source inventory frame, type/direction/components only'}for c in classes],
                'grid':{'columns':columns,'rows':rows,'cellCount':size,'order':'row-major'},'cells':cells})
        if start!=len(members):raise ValueError('Grouping lost source classes')
    base.save_json(HERE/'source-job-groups.json',{'schemaVersion':1,'groups':groups},check)
    return groups


def style_references():
    refs, origins = [], []
    for path in [ROOT / 'references/image/current-20261127/01-mail-event.png',
                 ROOT / 'references/image/current-20261127/team-ui-v2.png',
                 ROOT / 'assets/native-client-ui/cladorn-extra-v1/references/character-calligrapher-style.png']:
        reference = base.ref(path)
        sidecar = Path(str(path) + '.source.json')
        origin = json.loads(sidecar.read_bytes())
        if (origin['file'], origin['sha256']) != (reference['file'], reference['sha256']):
            raise ValueError('Cladorn actual style snapshot differs from origin evidence')
        refs.append(reference)
        origins.append({'snapshot': reference, 'sourceRecord': base.ref(sidecar),
            'sourceAbsolutePath': origin['sourceAbsolutePath'], 'purpose': origin['role']})
    return refs, origins

def verified_generation(job):
    """Verify the exact immutable host input, never infer hidden model settings."""
    mother_ref, generation_ref, generation = _verified_generation(job)
    base.ref(ROOT / job['prompt']['file'], job['prompt']['sha256'])
    submission = generation['submission']
    submitted = json.loads((ROOT / base.ref(ROOT / submission['file'], submission['sha256'])['file']).read_bytes())
    if submitted['input'] != job['input']:
        raise ValueError('Actual entrance-trail host parameters differ from the complete immutable job input')
    if (generation.get('tool'), generation.get('route'), generation.get('actualModel'), generation.get('actualQuality')) != (
            'image_gen.imagegen', 'builtin', None, None):
        raise ValueError('Entrance/trail requires its actual builtin host record with undisclosed model/quality kept null')
    if 'actualModel' not in generation or 'actualQuality' not in generation:
        raise ValueError('Entrance/trail actual model/quality evidence must be explicitly recorded as unknown')
    if generation.get('submittedParameters') != {'model': None, 'quality': None, 'transparent_background': True}:
        raise ValueError('Entrance/trail generation record must distinguish undisclosed model/quality from actual transparency input')
    with Image.open(ROOT / mother_ref['file']) as mother:
        if (mother.format, mother.mode, list(mother.size), list(mother.getchannel('A').getextrema())
            if mother.mode == 'RGBA' else None) != (
                'PNG', 'RGBA', generation['nativeSize'], generation['alphaExtrema']):
            raise ValueError('Actual entrance-trail mother PNG/RGBA geometry/alpha differs from its real record')
        if (generation.get('width'), generation.get('height'), generation.get('format'), generation.get('mode')) != (
                mother.width, mother.height, 'PNG', 'RGBA'):
            raise ValueError('Entrance/trail generation width/height/format/mode declarations differ from its actual PNG')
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
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-29', 'items': records,
        'gateImplementationSha256': gate_id, 'sourceJobContracts': contracts,
        'plannedJobCount': len(jobs), 'returnedJobCount': sum(not r['missingOutputFields'] for r in records),
        'passedJobCount': sum(r['passed'] for r in records), 'allOwnershipPassed': all(r['passed'] for r in records),
        'actualVisibleAlphaThreshold': 8, 'minimumInternalEmptyCutGutterPx': 3,
        'rawRequestedMarginPx': 24, 'rawRequestedIntercellCorridorPx': 48,
        'outerCanvasExceptionsAllowed': False, 'failedOriginalMothersPreserved': True,
        'pixelCodeBackgroundKeyingPermitted': False, 'visualAccepted': False, 'nativeRuntimeVerified': False,
        'fullGameArtComplete': False}
    base.save_json(output_path, report, check)
    return report

def fix_registry():
    path = HERE / 'fix-generation-jobs.json'
    return json.loads(path.read_bytes())['jobs'] if path.is_file() else []

def repair_choices():
    choices, pending = {}, [(p, json.loads(p.read_bytes())) for p in sorted((HERE / 'repair-request-selections').glob('*.json'))]
    while pending:
        remaining, progressed = [], False
        for path, row in pending:
            prior = choices.get(row['paintJobId'])
            if row.get('supersedesRequest') != (prior['request'] if prior else None):
                remaining.append((path, row))
                continue
            base.ref(ROOT / row['request']['file'], row['request']['sha256'])
            choices[row['paintJobId']] = {**row, 'selectionRecord': base.ref(path)}
            progressed = True
        if not progressed:
            raise ValueError('Entrance/trail repair choices have a conflicting/missing explicit predecessor')
        pending = remaining
    return choices

def validate_repairs(jobs):
    originals = {j['jobId']: j for j in jobs}
    fixes = {}
    for fix in fix_registry():
        original = originals[fix['repairsJobId']]
        if fix['jobId'] in fixes or not re.fullmatch(re.escape(original['jobId']) + '-fix-[0-9]{2}', fix['jobId']):
            raise ValueError('Entrance/trail repair duplicate/unknown identity')
        if json.loads((HERE / ('imagegen-job-' + fix['jobId'] + '.json')).read_bytes()) != fix:
            raise ValueError('Entrance/trail repair registry differs from its immutable issued request')
        if fix['cells'] != original['cells'] or fix['grid'] != original['grid']:
            raise ValueError('Entrance/trail repair changed source classes, slots or grid')
        actual_refs = fix['referencesInActualAttachmentOrder']
        if not 1 <= len(actual_refs) <= 5 or fix['input']['referenced_image_paths'] != [
                str((ROOT / row['file']).resolve()) for row in actual_refs]:
            raise ValueError('Entrance/trail repair exceeds five actual image inputs or attachment order differs')
        for reference in actual_refs:
            base.ref(ROOT / reference['file'], reference['sha256'])
        if (fix['originalFailedMother'], fix['originalGenerationRecord']) != (
                base.ref(ROOT / original['motherOutput']), base.ref(ROOT / original['generationRecordOutput'])):
            raise ValueError('Entrance/trail repair differs from its actual initial output')
        initial_ref = fix['initialFailureAudit']
        initial_path = ROOT / base.ref(ROOT / initial_ref['file'], initial_ref['sha256'])['file']
        initial = json.loads(initial_path.read_bytes())['actualInitialMotherMeasurement']
        if (initial['mother'], initial['generationRecord']) != (fix['originalFailedMother'], fix['originalGenerationRecord']):
            raise ValueError('Entrance/trail repair initial measurement differs from its actual original mother')
        target = fix.get('actualEditTargetMother', fix['originalFailedMother'])
        if fix['referencesInActualAttachmentOrder'][0] != target:
            raise ValueError('Entrance/trail real edit target must be first actual image input')
        if fix.get('priorActualFailedRepairJob'):
            prior_ref = fix['priorActualFailedRepairJob']
            prior = json.loads((ROOT / base.ref(ROOT / prior_ref['file'], prior_ref['sha256'])['file']).read_bytes())
            if target != base.ref(ROOT / prior['motherOutput']):
                raise ValueError('Entrance/trail repeated repair does not target its actual preceding return')
        for correction in fix.get('semanticCorrections', []):
            matches = [c for c in original['cells'] if c['classIndex'] == correction['classIndex']]
            if len(matches) != 1 or matches[0]['slot'] + 1 != correction['slot'] or matches[0]['nativePath'] != correction['nativePath']:
                raise ValueError('Entrance/trail semantic correction ordinal/class/native binding differs')
        fixes[fix['jobId']] = fix
    for paint_id, choice in repair_choices().items():
        fix = fixes[choice['fixJobId']]
        if fix['repairsJobId'] != paint_id or choice['request'] != base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')):
            raise ValueError('Entrance/trail explicit selected repair differs from immutable request')
    return fixes

def semantic_review(job, required=False):
    if not job.get('semanticCorrections'):
        return None
    path = HERE / 'semantic-repair-reviews' / (job['jobId'] + '.json')
    if not path.is_file():
        if required:
            raise ValueError('Entrance/trail semantic correction needs actual returned-image review')
        return None
    row = json.loads(path.read_bytes())
    if (row.get('actualReturnedImageOpened') is not True or row.get('criterionChecksPassed') is not True or
            row.get('reviewedClassIndexes') != sorted(c['classIndex'] for c in job['semanticCorrections']) or
            row.get('mother') != base.ref(ROOT / job['motherOutput']) or
            row.get('generationRecord') != base.ref(ROOT / job['generationRecordOutput'])):
        raise ValueError('Entrance/trail narrow semantic review differs from actual immutable return')
    return base.ref(path)

def selected_jobs(jobs):
    fixes = validate_repairs(jobs)
    path = HERE / 'selected-mothers.json'
    if not path.is_file():
        return jobs
    selection, result = json.loads(path.read_bytes()), []
    choices = repair_choices()
    if not set(selection['overrides']).issubset(j['jobId'] for j in jobs):
        raise ValueError('Entrance/trail selected mother has an unknown original page')
    for original in jobs:
        chosen = selection['overrides'].get(original['jobId'])
        if not chosen:
            result.append(original)
            continue
        fix = fixes[chosen['fixJobId']]
        choice = choices[original['jobId']]
        if (choice['fixJobId'], choice['selectionRecord']) != (fix['jobId'], chosen['requestSelectionRecord']):
            raise ValueError('Entrance/trail selected return differs from explicit latest repair choice')
        if chosen['semanticCorrectionReview'] != semantic_review(fix, required=bool(fix.get('semanticCorrections'))):
            raise ValueError('Entrance/trail selected semantic repair differs from actual review')
        for key, target in [('mother', fix['motherOutput']), ('generationRecord', fix['generationRecordOutput'])]:
            if chosen[key] != base.ref(ROOT / target):
                raise ValueError('Entrance/trail selected repair output changed')
        if chosen['repairJobFile'] != base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')):
            raise ValueError('Entrance/trail selected repair request changed')
        if chosen.get('initialMotherAudit') != fix['initialFailureAudit']:
            raise ValueError('Entrance/trail selected repair lost its immutable initial measurement')
        result.append({**fix, 'originalJobId': original['jobId'], 'selection': base.ref(path)})
    return result

def prepare_fix_jobs(jobs, check=False):
    audit = audit_mothers(jobs, check)
    choices, known = repair_choices(), {j['jobId']: j for j in fix_registry()}
    originals = {j['jobId']: j for j in jobs}
    for measured in audit['items']:
        if measured['state'] != 'requires-real-host-image-edit' or measured['jobId'] in choices:
            continue
        original = originals[measured['jobId']]
        snapshot = HERE / 'initial-mother-audits' / (original['jobId'] + '.json')
        immutable_json(snapshot, {'schemaVersion': 1, 'actualInitialMotherMeasurement': measured,
            'visualAccepted': False, 'programmaticBackgroundRemovalPerformed': False}, check)
        fix_id = original['jobId'] + '-fix-01'
        prompt = ('编辑附件1这张真实返回的入场/幻影库存母图，保留每格独立物件类型、主色、材料、方向、数量和完整组件，'
            '不能把整页改成同款符牌或加入重复人物。技术实测失败为：' + measured['failure'] + '。'
            f'仍精确{original["grid"]["columns"]}列×{original["grid"]["rows"]}行、'
            f'{original["grid"]["cellCount"]}件横向逐行，保持原格序。'
            '清除全部纸底/白底/彩雾/投影/连格光，主体外真正Alpha0；不能把白纸或半透明薄雾当透明。'
            '每件按自身中心等比缩小至本格宽高约65%，完整双袖、下摆、裤腿、手足、长尾、披风和分离附件全部留本格，'
            '四边至少48px真正透明，行列之间至少96px空带。不截组件、不按白色抠掉白衣料，不改变物件类型或增加头。'
            '其余附件的mail/team保持道家Q手绘金玉绢料，人物风格图只参考比例；若有自有身份板必须锁定既有脸与服装，'
            '本页源contact仅核物件类型/方向/数量/组合。不加编号、标签、文字、网格或水印。')
        prompt_path = HERE / 'prompts' / (fix_id + '.txt')
        immutable(prompt_path, prompt.encode('utf-8'), check)
        original_refs = original['referencesInActualAttachmentOrder']
        references = [measured['mother'], *original_refs[:2], *original_refs[3:]]
        if len(references) == 4:
            references.insert(3, original_refs[2])
        fix = {**copy.deepcopy(original), 'jobId': fix_id, 'originalJobId': original['jobId'],
            'repairsJobId': original['jobId'], 'originalFailedMother': measured['mother'],
            'originalGenerationRecord': measured['generationRecord'], 'measuredInitialFailure': measured['failure'],
            'initialFailureAudit': base.ref(snapshot),
            'motherOutput': (HERE / ('mother-' + fix_id + '-v1.png')).relative_to(ROOT).as_posix(),
            'generationRecordOutput': (HERE / ('mother-' + fix_id + '-v1.png.generation.json')).relative_to(ROOT).as_posix(),
            'prompt': base.ref(prompt_path), 'referencesInActualAttachmentOrder': references,
            'input': {'prompt': prompt, 'referenced_image_paths': [str((ROOT / r['file']).resolve()) for r in references],
                'transparent_background': True}, 'sourceOnly': False}
        path = HERE / ('imagegen-job-' + fix_id + '.json')
        immutable_json(path, fix, check)
        immutable_json(HERE / 'repair-request-selections' / (fix_id + '.json'), {'schemaVersion': 1,
            'paintJobId': original['jobId'], 'fixJobId': fix_id, 'request': base.ref(path),
            'selectionAuthority': 'Real edit explicitly selected for the actual measured blocker; no synthetic pixel repair'}, check)
        known[fix_id] = fix
    base.save_json(HERE / 'fix-generation-jobs.json', {'schemaVersion': 1,
        'jobs': [known[k] for k in sorted(known)], 'allIssuedRequestsRetained': True}, check)
    return list(known.values())

def select_fixes(jobs, check=False):
    known = validate_repairs(jobs)
    choices = repair_choices()
    fixes = [known[c['fixJobId']] for c in choices.values()]
    audit = audit_mothers(fixes, check, HERE / 'repair-grid-audit.json')
    measured = {r['jobId']: r for r in audit['items']}
    overrides, pending, failed, unreviewed = {}, [], [], []
    for fix in fixes:
        row = measured[fix['jobId']]
        if row['state'] == 'awaiting-real-host-generation':
            pending.append(fix['jobId'])
            continue
        if not row['passed']:
            failed.append({'jobId': fix['jobId'], 'failure': row.get('failure')})
            continue
        review = semantic_review(fix)
        if fix.get('semanticCorrections') and review is None:
            unreviewed.append(fix['jobId'])
            continue
        overrides[fix['repairsJobId']] = {'fixJobId': fix['jobId'], 'mother': row['mother'],
            'generationRecord': row['generationRecord'],
            'repairJobFile': base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')),
            'requestSelectionRecord': choices[fix['repairsJobId']]['selectionRecord'],
            'initialMotherAudit': fix['initialFailureAudit'],
            'semanticCorrectionReview': review}
    base.save_json(HERE / 'selected-mothers.json', {'schemaVersion': 1, 'overrides': overrides,
        'pendingReturnedRepairs': pending, 'pendingTechnicalRepairs': failed, 'pendingSemanticReviews': unreviewed,
        'failedOriginalMothersRemainRecorded': True, 'selectionVisualAccepted': False}, check)
    selected_jobs(jobs)

def native_contacts(source, resources, check=False):
    by_path = {r['nativePath']: r for r in resources}
    classes = {c['classIndex']: c for c in source['uniqueRgbaClasses']}
    groups = json.loads((HERE / 'source-job-groups.json').read_bytes())['groups']
    contacts = []
    for group in groups:
        display_sources = {p['classIndex']: p for p in group['sourceContactOriginals']}
        columns, cell_w, cell_h = group['grid']['columns'], 224, 360
        sheet = Image.new('RGB', (columns * cell_w, group['grid']['rows'] * cell_h), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for ordinal, cell in enumerate(group['cells']):
            original, item = classes[cell['classIndex']], by_path[cell['nativePath']]
            frame = item['frames'][0]
            x, y = ordinal % columns * cell_w, ordinal // columns * cell_h
            for row, (filename, background, label) in enumerate([
                (display_sources[cell['classIndex']]['file'], '#eee8dc',
                 'source'),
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
    groups = json.loads((HERE / 'source-job-groups.json').read_bytes())['groups']
    contact_originals = {g['sourceContact']['file']: g['sourceContactOriginals'] for g in groups}
    groups_by_id = {g['jobId']: g for g in groups}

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
            elif name == 'character-calligrapher-style.png':
                row['purpose'] = '用户指定Q版短身体比例、宽袖/交领服装、绢料与金玉材质完成度；不复制人物身份或法器'
            elif 'own-identity-board' in attached['file']:
                origin_path = Path(str(ROOT / attached['file']) + '.source.json')
                origin = json.loads(origin_path.read_bytes())
                row['purpose'] = '沿用项目既有静态角色的脸、发型、衣料、发饰；不猜原role/world身份'
                row['compositeContainsOriginalImages'] = origin['originalImages']
                row['compositionSourceRecord'] = base.ref(origin_path)
            elif 'job-source-contacts/' in attached['file']:
                row['purpose'] = '本页真实源物件类型、朝向、形状关系与组件归属；不复制原RGB/Alpha或旧IP'
                row['compositeContainsOriginalImages'] = [
                    {**base.ref(ROOT / picture['file'], picture['sha256']),
                     'absolutePath': str((ROOT / picture['file']).resolve()),
                     'classIndex': picture['classIndex'], 'purpose': picture['purpose']}
                    for picture in contact_originals[attached['file']]]
                if any('source-body-supplements/' in p['file'] for p in row['compositeContainsOriginalImages']):
                    row['bodyGeometrySupplementEvidence'] = base.ref(HERE / 'source-body-supplements/entrance-trail5-body-evidence.json')
            else:
                row['purpose'] = '本页已生成原画的真实图像编辑输入：保留各格独立身份、画法、完整组件和格序'
            if name in ('01-mail-event.png', 'team-ui-v2.png', 'character-calligrapher-style.png'):
                row['referenceSnapshotVersion'] = ('user-character-current-20261127' if name == 'character-calligrapher-style.png'
                                                   else 'current-20261127')
                sidecar = Path(str(ROOT / attached['file']) + '.source.json')
                if sidecar.is_file():
                    origin = json.loads(sidecar.read_bytes())
                    if (origin['file'], origin['sha256']) != (attached['file'], attached['sha256']):
                        raise ValueError('Entrance/trail delivered style reference differs from its snapshot source record')
                    row.update({'snapshotSourceRecord': base.ref(sidecar),
                        'sourceAbsolutePath': origin['sourceAbsolutePath'], 'sourcePurpose': origin['role'],
                        'snapshotCopiedOn': origin['copiedOn'],
                        'sourceTrace': '实际附图是仓库逐字节快照；此来源记录追溯实际F盘UI原路径或E盘人物原路径'})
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
            raise ValueError('Entrance/trail actual generation history must have one immutable request per actual output')
        history_by_output[record['image']['file']] = record
    history = list(history_by_output.values())
    if not selected_outputs.issubset(history_by_output):
        raise ValueError('Entrance/trail selected native mothers must all belong to verified actual generation history')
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
            original = next(p for p in groups_by_id[contact['jobId']]['sourceContactOriginals']
                            if p['classIndex'] == cell['classIndex'])
            native = by_native[cell['nativePath']]['frames'][0]
            for picture, purpose in [(original, 'source行：实际库存帧或明确标记的本物品body补充帧，仅作类型/方向对照'),
                                     (native, 'own-light与own-dark行：同一磁盘原生IMG解码PNG，仅改变展示底色')]:
                inputs.append({**base.ref(ROOT / picture['file'], picture['sha256']),
                    'absolutePath': str((ROOT / picture['file']).resolve()), 'purpose': purpose})
        contacts.append({'outputRole': 'native-source-light-dark-contact',
            'image': base.ref(ROOT / contact['file'], contact['sha256']),
            'absolutePath': str((ROOT / contact['file']).resolve()), 'motherJobId': row['jobId'],
            'directCompositionInputImages': inputs,
            'inheritedActualGenerationReferences': row['referencesActuallyAttached'],
            'newModelGeneration': False, 'nativeRuntimeVerified': False, 'visualAccepted': False})
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-29', 'images': records,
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
    lines = ['# entrance-trail成图实际参考图清单', '', '逐张列出宿主提交时实际附上的图片；源拼图仅用于商品类型、朝向和组件归属。', '',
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

def prepare_jobs(groups,check=False):
    styles,origins=style_references();jobs=[];pending=[];reference_pages=[]
    for group in groups:
        job_id=group['jobId'];notes_path=HERE/'semantic-parts'/(job_id+'.json')
        if not notes_path.exists():pending.append(job_id);continue
        notes=json.loads(notes_path.read_bytes())
        if notes.get('actualSourceContactOpened') is not True or notes['sourceContact']!=group['sourceContact'] or set(notes['classes'])!={str(c['classIndex'])for c in group['cells']}:
            raise ValueError('Every immutable job needs exact actually viewed source semantics')
        cols,rows,count=(group['grid'][k]for k in ('columns','rows','cellCount'))
        prompt=(f'Use case: stylized-concept. 为原创游戏《灵葫大作战》绘制道家Q版高清手绘入场/幻影库存静图母图，精确{cols}列×{rows}行，'
            f'恰好{count}件完整独立图标，横向逐行，没有空格占位。每格是一个原生库存图标的完整组合，并非世界动画帧。'
            '附件1邮件/2组队锁精致圆润手绘、玉绿象牙白暖金、朱砂桃粉点缀、绢料/金玉/木器细腻材质；'
            '附件3是Q版人物服装画法和短身比例参考，不能用附件3人物替换本项目已有角色。'
            '附件4本页原件仅核类型、朝向、数量、完整组件关系；绝不抄旧IP人物、旧徽标、旧文字、蓝框、投影或像素线。'
            '所有主体重新原创，逐格保持其独立用途和不同形状，不用通用葫芦/太极牌填满。'
            '原图有幕布/天幕/方底时仅保具体灯束、物件和局部绢云，不把整个格子画成有色矩形。'
            '所有格真正RGBA透明，主体外Alpha0；不画纸/白/灰/彩雾/棋盘底，不画编号、标签、字母、商标、水印或网格。'
            '每件居中适度缩小、完整落本格，四边至少24px真透明、件间尽量48px；长尾、翅、灯穗、绢带、弓枪、衣袖、轮子、分离粒子都不得截断或跨格。')
        refs=[*styles,group['sourceContact']]
        if notes.get('ownIdentityBoard'):
            refs.append(notes['ownIdentityBoard'])
            prompt+=('附件5是本项目既有身份板：左上道童=棕刺发金带玉绿白衣葫芦；右上月影=银短发紫眼深蓝围巾；'
                '左下莲花=棕髻长发莲饰粉白衣莲灯药瓶；右下山岳=棕髻玉带木珠金玉甲环杖圆盾。'
                '条目指定的角色严格沿用其脸、发型、发饰、衣料和服装主色，只改变本条要求的姿态或手持用途。'
                '同类幻影中的道童必须每格同一身份，侧面统一朝左，身后效果在右。身份板只锁我们自己的静态示范身份，不代表原头像的roleID或世界挂点已查明。')
        prompt+='\n\n';cells=[]
        for cell in group['cells']:
            note=notes['classes'][str(cell['classIndex'])]
            if not note.get('sourceVisualObservation')or not note.get('ownArtworkRequest'):raise ValueError('Missing independent source observation/design')
            cells.append({**cell,**note});prompt+=f'第{cell["slot"]+1}格(行{cell["slot"]//cols+1}列{cell["slot"]%cols+1}，{cell["category"]}资源{cell["resourceNumber"]})：{note["ownArtworkRequest"]}\n'
        fp=HERE/'prompts'/(job_id+'.txt');immutable(fp,prompt.encode('utf-8'),check)
        job={'schemaVersion':1,'jobId':job_id,'category':group['category'],'grid':group['grid'],
            'motherOutput':(HERE/('mother-'+job_id+'-v1.png')).relative_to(ROOT).as_posix(),
            'generationRecordOutput':(HERE/('mother-'+job_id+'-v1.png.generation.json')).relative_to(ROOT).as_posix(),
            'prompt':base.ref(fp),'referencesInActualAttachmentOrder':refs,'styleSnapshotSources':origins,
            'sourceSemanticPage':base.ref(notes_path),'cells':cells,
            'input':{'prompt':prompt,'referenced_image_paths':[str((ROOT/r['file']).resolve())for r in refs],'transparent_background':True},
            'transparentBackground':True,'minimumTransparentMarginPx':24,'visibleAlphaGateThreshold':8,
            'worldAnimationIncluded':False,'sourceOnly':True,'modelInvokedByThisScript':False,'outerCanvasExceptionsAllowed':False}
        if len(refs)>5:raise ValueError('More than5 actual image inputs')
        jp=HERE/('imagegen-job-'+job_id+'.json');immutable_json(jp,job,check);jobs.append(job)
        page_refs=[]
        for reference in refs:
            row={**reference,'absolutePath':str((ROOT/reference['file']).resolve())}
            if reference==group['sourceContact']:
                row.update(purpose='Actual complete source objects: type/direction/components/count only; no original pixel reuse',compositeContainsOriginalImages=[{**x,'absolutePath':str((ROOT/x['file']).resolve())}for x in group['sourceContactOriginals']])
            elif 'own-identity-board' in reference['file']:
                evidence=json.loads(Path(str(ROOT/reference['file'])+'.source.json').read_bytes());row.update(purpose='Preserve existing own character identities only; no claim of source role/world mapping',compositeContainsOriginalImages=evidence['originalImages'],compositionSourceRecord=base.ref(Path(str(ROOT/reference['file'])+'.source.json')))
            else:
                origin=next(x for x in origins if x['snapshot']==reference);row.update(purpose=origin['purpose'],sourceAbsolutePath=origin['sourceAbsolutePath'],snapshotSourceRecord=origin['sourceRecord'])
            page_refs.append(row)
        reference_pages.append({'jobId':job_id,'expectedMotherAbsolutePath':str((ROOT/job['motherOutput']).resolve()),'actualGenerationClaimed':False,'referencesToAttach':page_refs})
    rows=[{'jobId':j['jobId'],**base.ref(HERE/('imagegen-job-'+j['jobId']+'.json')),'cellCount':len(j['cells']),'toolInputField':'input'}for j in jobs]
    base.save_json(HERE/'generation-jobs.json',{'schemaVersion':1,'jobs':rows,'readyJobCount':len(jobs),'plannedJobCount':len(groups),'pendingSemanticPages':pending,'jobInputsImmutableAfterFirstIssue':True,'sourceOnly':True},check)
    base.save_json(HERE/'ready-generation-requests-20261129.json',{'schemaVersion':1,'readyJobs':rows,'rootReadsExactInputFieldFromEachImmutableFile':True,'sourceOnly':True,'actualGenerationClaimed':False},check)
    base.save_json(HERE/'request-reference-plan.json',{'schemaVersion':1,'pages':reference_pages,'actualGenerationClaimed':False},check)
    lines=['# 入场与幻影库存逐页请求参考图','','这是不可变请求的实际附图计划，尚不冒称工具已调用。']
    for page in reference_pages:
        lines+=['','## '+page['jobId'],'','预定成图：`'+page['expectedMotherAbsolutePath']+'`']
        for row in page['referencesToAttach']:
            lines+=['- `'+row['absolutePath']+'`：'+row['purpose']]
            if row.get('sourceAbsolutePath'):lines+=['  快照原路径：`'+row['sourceAbsolutePath']+'`']
            for original in row.get('compositeContainsOriginalImages',[]):lines+=['  - 拼图原图：`'+original['absolutePath']+'`：'+original.get('purpose','Type/direction only')]
    base.save(HERE/'REQUEST_REFERENCE_IMAGES.md',('\n'.join(lines)+'\n').encode('utf-8'),check)
    return jobs


def export_native(source,jobs,check=False):
    selected=selected_jobs(jobs)
    if len(selected)!=8 or sum(len(j['cells'])for j in selected)!=TOTAL:
        raise ValueError('Export requires all8 complete mother pages')
    pending=[x['fixJobId']for x in repair_choices().values() if x['fixJobId']not in {j['jobId']for j in selected}]
    if pending:raise ValueError('Explicit latest repairs not yet returned/selected: '+str(pending))
    audit=audit_mothers(selected,check)
    if not audit['allOwnershipPassed']:raise ValueError('Actual mothers are missing or fail strict alpha/ownership gate')
    actual_by_native={c['nativePath']:c for j in jobs for c in j['cells']}
    original_save,original_contacts=base.save,base.native_contacts
    original_verified,original_inspected=base.verified_generation,base.inspected_mother
    def save(path,content,replay=False):
        if path.resolve()in (PLAN.resolve(),DOC.resolve(),(HERE/'README.md').resolve()):return
        if path.resolve()==(HERE/'manifest.json').resolve():
            manifest=json.loads(content)
            for item in manifest['items']:
                note=actual_by_native[item['nativePath']]
                for frame in item['frames']:
                    with Image.open(ROOT/frame['file']) as image:
                        hist=image.getchannel('A').histogram()
                        frame.update(nativeAlphaExtrema=list(image.getchannel('A').getextrema()),nativeAlpha1To7Pixels=sum(hist[1:8]),nativeAlpha8To15Pixels=sum(hist[8:16]))
                item.update({'itemId':note['itemId'],'resourceNumber':note['resourceNumber'],'category':note['category'],'sourceName':note['sourceName'],
                    'sourceVisualObservation':note['sourceVisualObservation'],'initialOwnArtworkRequest':note['ownArtworkRequest'],'ownArtworkDescription':note['ownArtworkRequest'],'ownArtworkDescriptionScope':'Initial immutable request; actual returned observations and disclosed nonblocking deviations are separately bound in additionalMotherSemanticSpotChecks',
                    'inventoryOnly':True,'worldAnimationIncluded':False})
            manifest.update({'scope':'173 exact catalog-bound remaining enter/huanying inventory IMG paths; static inventory only',
                'sourceSelection':base.ref(HERE/'source-selection.json'),'sourceJobGroups':base.ref(HERE/'source-job-groups.json'),
                'requestReferencePlan':base.ref(HERE/'request-reference-plan.json'),
                'inventoryOnly':True,'worldAnimationIncluded':False,'sourceRoleAndWorldNamespaceGuessed':False,
                'entrypoint':base.ref(Path(__file__).resolve()),'outerCanvasExceptionsAllowed':False,'semanticRepairCriterionReviews':[semantic_review(j,required=True)for j in selected if j.get('semanticCorrections')],
                'originalNativeResourceCount':174,'excludedAlreadyPreparedNativeResourceCount':1,
                'convertedNativeResourceCount':len(manifest['items']),
                'additionalRepairRequestSelections':[base.ref(x)for x in sorted((HERE/'repair-request-selections').glob('*.json'))],
                'additionalMotherSemanticSpotChecks':[base.ref(x)for x in sorted(HERE.glob('actual-mother-observations-*.json'))]})
            manifest['converterSources']=[base.ref(Path(__file__).resolve()),*manifest['converterSources']]
            if len(manifest['items'])!=173 or manifest['independentOwnNativeRgbaClasses']!=173 or len(manifest['previews'])!=8:
                raise ValueError('173 distinct native own RGBA and8 contacts required')
            manifest['deliveryReferenceList']=delivery_references(source,selected,manifest,replay)
            content=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        original_save(path,content,replay)
    try:
        base.save,base.native_contacts=save,native_contacts
        base.verified_generation,base.inspected_mother=verified_generation,inspect_mother
        base.export_native(source,selected,check)
    finally:
        base.save,base.native_contacts=original_save,original_contacts
        base.verified_generation,base.inspected_mother=original_verified,original_inspected
    return json.loads((HERE/'manifest.json').read_bytes())


def document(source,groups,jobs,check=False):
    final=HERE/'manifest.json';native=final.exists()
    report={'schemaVersion':1,'capturedOn':'2026-11-29','sourceRecords':base.ref(HERE/'source-records.json'),
        'sourceSelection':base.ref(HERE/'source-selection.json'),'generationJobs':base.ref(HERE/'generation-jobs.json'),
        'requestReferencePlan':base.ref(HERE/'request-reference-plan.json'),
        'sourceResources':173,'categoryCounts':{'enter':70,'huanying':103},'sourceIndependentRgbaClasses':173,
        'sourceCompleteRgbaAliases':0,'sourceEmptyPositions':0,'sourceDeclaredPositions':173,
        'versionAndModeCounts':{'65536/mode3':163,'65537/mode8':10},'sourceOpaqueTailResources':0,
        'readyJobCount':len(jobs),'plannedJobCount':len(groups),'nativeExported':native,
        'nativeTimingVerified':False,'nativeRuntimeVerified':False,'visualAccepted':False,'fullGameArtComplete':False}
    if native:report.update(manifest=base.ref(final),sourceContract=base.ref(HERE/'source-contract.json'),deliveryReferenceList=base.ref(HERE/'delivery-reference-list.json'))
    base.save_json(PLAN,report,check)
    text=('# 入场70与幻影103库存资源\n\n'
        '173路径／173非空单帧／173独立完整RGBA；没有同像素别名、结构空位或未知尾缀。163份65536/mode3、10份65537/mode8。'
        '仅排除当前统一包已经覆盖的enter32。按真实catalog的itemID/category/resourceID及installed_files绑定，不猜world namespace。\n\n'
        '8页源联系图已逐页实际打开，173格分别记录物件类型、朝向、组件与独立原创设计。原图只作语义几何参照，不复制旧IP像素、原字标或旧人物。'
        '同类人物示范沿用项目既有道童、月影、莲花、山岳；真实自有身份板作为第5张图输入，非原人物roleID桥接证明。'
        '原生尺寸、mode、raw offset和全部非像素字节保持；世界动作、时序与挂点不在本批。\n\n'
        '[不可变请求及绝对参考图/全部拼图成员]('+str((HERE/'REQUEST_REFERENCE_IMAGES.md').resolve())+')。\n\n')
    if native:text+='173份原生文件已导出；每格完整raw及加24px真透明canvas的内区逐RGBA不变并重拼母图。A>=8内容框作.96名义等比居中fit，框外A1..7尾不进入native但raw/pad完整保留，不能冒称整格仿射或无省略。\n\n[逐成图实际参考]('+str((HERE/'REFERENCE_IMAGES.md').resolve())+')。\n\n'
    else:text+='当前为准备就绪的不可变8请求；未收到全部真实原画时不宣称导出或美术完成。\n\n'
    text+='用户视觉验收、原客户端运行、完整人物动作、时序、挂点、整款美术及手游交付仍未通过。本批未改客户端、统一包或Git。\n'
    base.save(DOC,text.encode('utf-8'),check)
    base.save(HERE/'README.md',text.encode('utf-8'),check)


def source_stage(check=False):
    selection=source_selection(check);source=prepare_sources(selection,check);groups=prepare_groups(source,check)
    jobs=prepare_jobs(groups,check)
    return source,groups,jobs


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',action='store_true');parser.add_argument('--jobs',action='store_true')
    parser.add_argument('--audit',action='store_true');parser.add_argument('--fix-jobs',action='store_true')
    parser.add_argument('--select-fixes',action='store_true');parser.add_argument('--check',action='store_true')
    args=parser.parse_args();source,groups,jobs=source_stage(args.check)
    result={'sourceResources':source['sourceResourceCount'],'independentRgbaClasses':source['independentRgbaClasses'],
        'groups':[(g['jobId'],g['grid']['cellCount'])for g in groups],'readyJobs':len(jobs),'sourceOnly':True,'fullGameArtComplete':False}
    if args.audit:
        a=audit_mothers(selected_jobs(jobs),args.check);result.update(returned=a['returnedJobCount'],passed=a['passedJobCount'])
    elif args.fix_jobs:result['fixJobs']=[j['jobId']for j in prepare_fix_jobs(jobs,args.check)]
    elif args.select_fixes:select_fixes(jobs,args.check)
    elif not (args.source or args.jobs):
        m=export_native(source,jobs,args.check);result.update(nativeExported=True,nativeResources=len(m['items']),sourceOnly=False)
    document(source,groups,jobs,args.check)
    print(json.dumps(result))

if __name__=='__main__':main()
