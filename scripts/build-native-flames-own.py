"""Verify real own-alpha flame paint, fixed shared registration and native export."""
import argparse
import hashlib
from importlib import util
import io
import json
import math
from pathlib import Path
import zlib
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-effects/flames-own-v1'
REPORT = ROOT / 'docs/NATIVE_FLAMES_OWN_20261116.json'
DOC = ROOT / 'docs/NATIVE_FLAMES_OWN_20261116.md'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
INPUT = ROOT / 'assets/effects/flames/manifest.json'
spec = util.spec_from_file_location('own_flame_source_helper', ROOT / 'scripts/build-native-effect-art.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
codec = base.codec


def sha(content):
    return hashlib.sha256(content).hexdigest()


def ref(path, expected=None):
    path = path.resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError('Flame evidence escaped project')
    value = {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}
    if expected is not None and value['sha256'] != expected:
        raise ValueError(f'Flame evidence hash differs: {value["file"]}')
    return value


def save(path, content, check):
    if path.resolve() not in (REPORT.resolve(), DOC.resolve()) and not path.resolve().is_relative_to(HERE.resolve()):
        raise ValueError('Own flame output escaped its isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT.parent:
            break
        if parent.exists() and (parent.is_symlink() or getattr(parent.stat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Own flame output traverses a reparse point')
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Own flame source replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def save_json(path, value, check):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode(), check)


def save_png(path, picture, check):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)


def contact(pictures, columns, filename, check):
    width, height = 200, 190
    rows = (len(pictures) + columns - 1) // columns
    output = Image.new('RGB', (columns * width, rows * height), '#eee7d5')
    draw = ImageDraw.Draw(output)
    for n, (label, image, offset) in enumerate(pictures):
        x, y = n % columns * width, n // columns * height
        draw.rectangle((x, y, x + width - 1, y + height - 1), outline='#8da79a')
        draw.text((x + 6, y + 6), label, fill='#244c3e')
        if image is None:
            draw.text((x + 25, y + 70), 'ORIGINAL STRUCTURAL EMPTY', fill='#244c3e')
        else:
            registered = Image.new('RGBA', (40, 40))
            registered.alpha_composite(image, tuple(offset))
            zoom = registered.resize((120, 120), Image.Resampling.NEAREST)
            output.paste(zoom, (x + (width - zoom.width) // 2, y + 36), zoom)
            draw.text((x + 6, y + 170), f'{image.width}x{image.height} offset{tuple(offset)}', fill='#244c3e')
    target = HERE / filename
    save_png(target, output, check)
    return ref(target)


def source_only(check):
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned archive differs')
    package_path = ROOT / '.artifacts/reference-inputs/object.pkg'
    index_path = ROOT / '.artifacts/reference-inputs/object.idx'
    package, index = package_path.read_bytes(), index_path.read_bytes()
    with zipfile.ZipFile(ARCHIVE) as archive:
        if (archive.read(PREFIX + 'data/object.pkg'), archive.read(PREFIX + 'data/object.idx')) != (package, index):
            raise ValueError('Flame source baseline differs from fixed archive')
    entries = {entry['path'].replace('\\', '/').casefold(): entry for entry in codec.reader.parse_index(index, len(package))['entries']}
    resources = [r for r in json.loads(INPUT.read_bytes())['resources'] if r['sourceResource'] != 'flame10_stand']
    if len(resources) != 9:
        raise ValueError('Expected exactly nine source-alpha-skin flame resources to replace')
    family = {key for key in entries if key.startswith('object/flame/')}
    expected_family = {f'object/flame/flame{ident}_stand.img' for ident in (*range(1, 11), 255)}
    if family != expected_family:
        raise ValueError('Complete pinned flame family differs; never silently omit a new path')
    extra_path = 'object/flame/flame255_stand.img'
    extra_entry = entries[extra_path]
    extra_raw, extra_compressed = codec.reader.unpack_resource(package, extra_entry)
    if (sha(extra_raw), extra_compressed) != (
            '7ffc5166e574cd247644e1001ece7c047fd041721d0311ebee40bfc637b7db6d',
            '4e49f87b524aa2a302ba24f60aa42dbae22ea670b177c29f6c01e315151f66f1'):
        raise ValueError('Previously uncatalogued flame255 source changed')
    extra_metadata, _ = codec.reader.inspect_dimg(extra_raw, metadata_only=True)
    extra_record_path = HERE / 'source/flame255_stand/native-source.json'
    save_json(extra_record_path, {'packagePath': extra_path, 'entry': extra_entry,
                                'resourceSha256': sha(extra_raw), 'compressedSha256': extra_compressed,
                                'dimg': extra_metadata, 'referenceOnly': True,
                                'sourceArchiveSha256': ARCHIVE_SHA,
                                'bindingEvidence': 'Exact path in pinned object.idx; gameplay purpose is unknown, not inferred from numeric ID.'}, check)
    resources.append({'sourceResource': 'flame255_stand', 'sourcePackagePath': extra_path,
                      'sourceRecord': extra_record_path.relative_to(ROOT).as_posix(),
                      'frames': [{'frameIndex': frame['index'], 'empty': frame['empty']} for frame in extra_metadata['frames']]})
    items, unique, classes, all_images = [], [], {}, []
    phase_pictures = {}
    for resource in resources:
        path, entry, original, metadata, proof, _ = base.original_resource(resource, package, entries)
        frames = []
        for native in metadata['frames']:
            if native['empty']:
                frames.append({'index': native['index'], 'empty': True, 'width': native['width'], 'height': native['height'],
                               'frameOffset': native['frameOffset'], 'pixelMode': native['pixelMode'], 'phaseId': None})
                all_images.append((f'{resource["sourceResource"]} f{native["index"]} / EMPTY', None, native['frameOffset']))
                continue
            image = codec.decode_native_frame(original, native)
            raster_sha = sha(image.tobytes())
            key = (image.width, image.height, raster_sha)
            png = HERE / 'source' / resource['sourceResource'] / f'{native["index"]:03}.png'
            save_png(png, image, check)
            if key not in classes:
                phase_id = f'F{len(unique) + 1:03}'
                classes[key] = phase_id
                alpha = image.getchannel('A')
                unique.append({'phaseId': phase_id, 'representativeNativePath': path,
                               'representativeFrameIndex': native['index'], 'sourceRaster': ref(png),
                               'width': image.width, 'height': image.height, 'pixelMode': native['pixelMode'],
                               'representativeFrameOffset': native['frameOffset'], 'sourceRgbaSha256': raster_sha,
                               'rawOffsetRegisteredWindowLTRB': [native['frameOffset'][0], native['frameOffset'][1],
                                                                native['frameOffset'][0] + image.width, native['frameOffset'][1] + image.height],
                               'sourceAlphaExtrema': list(alpha.getextrema()),
                               'sourceVisibleAlpha8BBox': list(alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()),
                               'sourcePositionUses': [], 'visibleRoleAndPhaseDescription': None})
                phase_pictures[phase_id] = image.copy()
            phase_id = classes[key]
            unique[int(phase_id[1:]) - 1]['sourcePositionUses'].append({'nativePath': path, 'frameIndex': native['index'],
                                                                       'frameOffset': native['frameOffset']})
            frames.append({**ref(png), 'index': native['index'], 'phaseId': phase_id, 'empty': False,
                           'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                           'frameOffset': native['frameOffset'], 'sourceRgbaSha256': raster_sha})
            all_images.append((f'{resource["sourceResource"]} f{native["index"]} / {phase_id}', image.copy(), native['frameOffset']))
        items.append({'nativePath': path, 'sourceResource': resource['sourceResource'], 'sourceSha256': sha(original),
                      'sourcePackageEntry': entry, 'sourcePacked': True, 'sourceLoose': False,
                      'sourceReference': proof, 'metadata': metadata, 'frames': frames})
    if (len(items), sum(len(r['frames']) for r in items), len(unique)) != (10, 66, 40):
        raise ValueError('Flame source resource, declared-position or distinct-RGBA count changed')
    empty = [(r['sourceResource'], f['index']) for r in items for f in r['frames'] if f['empty']]
    if empty != [('flame1_stand', 4), ('flame1_stand', 5), ('flame1_stand', 6)]:
        raise ValueError('Original flame structural empty positions changed')
    mirrored = []
    by_image = {(image.size, sha(image.tobytes())): ident for ident, image in phase_pictures.items()}
    for phase_id, image in phase_pictures.items():
        reflected = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        other = by_image.get((reflected.size, sha(reflected.tobytes())))
        if other and phase_id < other:
            mirrored.append([phase_id, other])
    all_contact = contact(all_images, 7, 'source-contact-all-positions.png', check)
    job_contacts = []
    for n, (start, end, columns) in enumerate(((0, 24, 6), (24, 40, 8)), 1):
        pictures = [(f'{phase["phaseId"]} / {phase["representativeNativePath"].split("/")[-1]} f{phase["representativeFrameIndex"]}',
                     phase_pictures[phase['phaseId']], phase['representativeFrameOffset']) for phase in unique[start:end]]
        job_contacts.append(contact(pictures, columns, f'source-contact-job-{n}.png', check))
    contract = {'schemaVersion': 1, 'scope': 'Nine ordinary flame containers plus previously uncatalogued flame255; original reference pixels are not own-alpha output',
                'sourceArchiveSha256': ARCHIVE_SHA, 'sourcePackage': ref(package_path), 'sourceIndex': ref(index_path),
                'sourceCandidateManifest': ref(INPUT), 'items': items, 'uniquePhases': unique,
                'sourceResources': 10, 'sourceDeclaredPositions': 66, 'sourceNonemptyPositions': 63,
                'sourceDistinctRgbaClasses': 40, 'structuralEmptyPositions': empty,
                'sourceFamilyCoverage': {'allPinnedNativePaths': sorted(family),
                                         'frozenOwnAlphaResourceExcluded': 'object/flame/flame10_stand.img',
                                         'previouslyUncataloguedResource': extra_path,
                                         'allOtherSourceFamilyPathsIncluded': True},
                'exactHorizontalMirrorRgbaPairs': mirrored, 'softwareMirrorProductionAllowed': False,
                'allPositionContact': all_contact, 'jobContacts': job_contacts,
                'contactRegistration': 'Literal raw offset added to a40x40 reference canvas; source frame is not centered independently. Native renderer origin/sign remains unverified.',
                'originalRgbOrAlphaAllowedInOwnOutput': False, 'referenceOnly': True, 'notRuntimeArt': True,
                'sourceFrameDurationMs': None, 'originalTimingVerified': False, 'nativeRuntimeVerified': False,
                'sourceProgramsExecuted': False, 'providedClientMutated': False, 'newImageModelCalls': 0}
    save_json(HERE / 'source-contract.json', contract, check)
    print(json.dumps({'sourceResources': 10, 'declaredPositions': 66, 'nonemptyPositions': 63,
                      'distinctSourceRgbaClasses': 40, 'exactMirrorPairs': len(mirrored),
                      'sourceReplay': check, 'ownArtGenerated': False, 'nativeExported': False}))


def check_jobs():
    path = HERE / 'prompt-jobs.json'
    if not path.is_file():
        return
    jobs = json.loads(path.read_bytes())
    source = json.loads((HERE / 'source-contract.json').read_bytes())
    expected = {phase['phaseId']: phase for phase in source['uniquePhases']}
    for key in ('sourceContract', 'phaseDescriptions'):
        if ref(ROOT / jobs[key]['file']) != jobs[key]:
            raise ValueError('Own-flame job source evidence changed')
    found = []
    for job in jobs['jobs']:
        if job['columns'] * job['rows'] != job['distinctPhaseCount']:
            raise ValueError('Own-flame prompt grid has missing or extra phase slots')
        for evidence in [job['prompt'], *job['referenceRecords']]:
            if ref(ROOT / evidence['file']) != evidence:
                raise ValueError('Own-flame exact prompt or actual image reference changed')
        if job['phaseIds'] != [phase['phaseId'] for phase in job['phaseDescriptions']]:
            raise ValueError('Own-flame prompt phase order differs')
        for phase in job['phaseDescriptions']:
            original = expected[phase['phaseId']]
            if any(phase[key] != original[key] for key in ('sourceRgbaSha256', 'width', 'height', 'pixelMode',
                                                          'representativeFrameOffset', 'sourcePositionUses')):
                raise ValueError('Own-flame phase description no longer matches its source raster class')
        selected_ids = job.get('selectedPhaseIds', job['phaseIds'])
        if len(set(selected_ids)) != len(selected_ids) or not set(selected_ids).issubset(job['phaseIds']):
            raise ValueError('Selected flame job requests missing or repeated painted slots')
        found.extend(selected_ids)
    if len(found) != 40 or len(set(found)) != 40 or set(found) != set(expected):
        raise ValueError('Own-flame prompt jobs do not cover40 distinct source classes exactly once')
    print(json.dumps({'exactPromptJobs': len(jobs['jobs']), 'verifiedDistinctSourcePhases': 40,
                      'allPhaseAndReferenceHashesMatch': True, 'ownArtGeneratedByThisCheck': False}))
    selected_jobs()


def selected_jobs():
    original = json.loads((HERE / 'prompt-jobs.json').read_bytes())
    selection_path = HERE / 'selected-layout.json'
    if not selection_path.is_file():
        return original['jobs']
    selected = json.loads(selection_path.read_bytes())
    if selected['basePromptJobs'] != ref(HERE / 'prompt-jobs.json'):
        raise ValueError('Selected flame layout no longer binds the frozen original jobs')
    expected = {phase['phaseId']: phase for phase in json.loads((HERE / 'source-contract.json').read_bytes())['uniquePhases']}
    found = []
    for job in selected['selectedJobs']:
        if len(job['phaseIds']) != job['distinctPhaseCount'] or job['columns'] * job['rows'] != job['distinctPhaseCount']:
            raise ValueError('Selected flame layout phase count differs from actual grid')
        for record in [job['prompt'], *job['referenceRecords']]:
            ref(ROOT / record['file'], record['sha256'])
        if job['phaseIds'] != [phase['phaseId'] for phase in job['phaseDescriptions']]:
            raise ValueError('Selected flame layout phase descriptions/order differ')
        for phase in job['phaseDescriptions']:
            if any(phase[key] != expected[phase['phaseId']][key] for key in
                   ('width', 'height', 'pixelMode', 'representativeFrameOffset', 'sourceRgbaSha256', 'sourcePositionUses')):
                raise ValueError('Selected flame layout differs from exact original phase class')
        selected_ids = job.get('selectedPhaseIds', job['phaseIds'])
        if len(set(selected_ids)) != len(selected_ids) or not set(selected_ids).issubset(job['phaseIds']):
            raise ValueError('Selected flame job requests missing or repeated painted slots')
        found.extend(selected_ids)
    if len(found) != 40 or len(set(found)) != 40 or set(found) != set(expected):
        raise ValueError('Selected flame layout must cover all40 source classes exactly once')
    for candidate in selected.get('preservedRejectedCandidates', []):
        for key in ('master', 'generationRecord', 'diagnostic'):
            record = candidate[key]
            ref(ROOT / record['file'], record['sha256'])
    return selected['selectedJobs']


def native_exclusions():
    path = HERE / 'native-exclusions.json'
    if not path.is_file():
        return [], set()
    data = json.loads(path.read_bytes())
    if data['excludedNativePaths'] != ['object/flame/flame255_stand.img'] or data['excludedPhaseIds'] != ['F039', 'F040']:
        raise ValueError('Only explicitly reviewed flame255 may be excluded from this complete flame batch')
    for record in data['evidence']:
        ref(ROOT / record['file'], record['sha256'])
    return data['excludedNativePaths'], set(data['excludedPhaseIds'])


def family_generation_records():
    """Count real stored family invocations, including all preserved failed edits."""
    found = {}
    for path in sorted(HERE.rglob('*.generation.json')):
        data = json.loads(path.read_bytes())
        if data.get('tool') != 'image_gen.imagegen' or type(data.get('generationCount')) is not int or data['generationCount'] <= 0:
            raise ValueError('Family generation record lacks an actual host invocation count')
        ref(ROOT / data['file'], data['sha256'])
        for key in ('prompt', 'submission', 'returnedMetadata'):
            record = data[key]
            ref(ROOT / record['file'], record['sha256'])
        submitted = json.loads((ROOT / data['submission']['file']).read_bytes())
        if submitted.get('tool') != 'image_gen.imagegen' or submitted['input']['prompt'] != (ROOT / data['prompt']['file']).read_text(encoding='utf-8'):
            raise ValueError('Preserved family actual prompt differs from its real submission')
        found[path.relative_to(ROOT).as_posix()] = data['generationCount']
    return found


def evidence_files(origins):
    """Verify actual returned metadata, prompt/submission and earlier style identity."""
    found, expanded = {}, set()
    expand = {'generationRecord', 'provenance', 'submission', 'returnedMetadata', 'returnedMetadataRecord', 'masterGridAudit', 'editSourceCropProvenance'}

    def visit(value, key=None):
        if isinstance(value, dict):
            filename = value.get('file')
            if isinstance(filename, str) and isinstance(value.get('sha256'), str):
                record = ref(ROOT / filename, value['sha256'])
                previous = found.setdefault(record['file'], record)
                if previous != record:
                    raise ValueError('Conflicting own-flame evidence hashes')
                if key in expand and filename.endswith('.json') and filename not in expanded:
                    expanded.add(filename)
                    visit(json.loads((ROOT / filename).read_bytes()))
            for name, child in value.items():
                if name != 'file':
                    visit(child, name)
        elif isinstance(value, list):
            for child in value:
                visit(child, key)
    visit(list(origins.values()))
    for filename in family_generation_records():
        visit({'generationRecord': ref(ROOT / filename)})
    visit({'masterGridAudit': ref(HERE / 'master-grid-audit.json')})
    visit(selected_jobs())
    selection_path = HERE / 'selected-layout.json'
    if selection_path.is_file():
        visit(json.loads(selection_path.read_bytes()).get('preservedRejectedCandidates', []))
    prior_path = ROOT / 'assets/effects/flame-ten-burst-v1.png.generation.json'
    prior = json.loads(prior_path.read_bytes())
    ref(ROOT / prior['file'], prior['sha256'])
    visit({'generationRecord': ref(prior_path)})
    if isinstance(prior.get('prompt'), str):
        visit(ref(ROOT / prior['prompt']))
    for row in prior.get('references', []):
        suffix = row['path'].replace('\\', '/').split('/references/', 1)
        if len(suffix) != 2:
            raise ValueError('Earlier own-flame reference has no exact project mapping')
        visit(ref(ROOT / ('references/' + suffix[1]), row['sha256']))
    return [found[key] for key in sorted(found)]


def gated_cells(check, jobs_override=None, output_root=None):
    jobs = jobs_override if jobs_override is not None else selected_jobs()
    destination = output_root if output_root is not None else HERE
    expected_selected_count = sum(len(job.get('selectedPhaseIds', job['phaseIds'])) for job in jobs)
    _, excluded_phases = native_exclusions()
    override_path = HERE / 'ownership-overrides.json'
    overrides = json.loads(override_path.read_bytes()) if override_path.is_file() else {}
    loaded, audits = [], []
    for job in jobs:
        path = ROOT / job['expectedCopiedMasterFile']
        generation_path = ROOT / job['expectedGenerationRecordFile']
        generation = json.loads(generation_path.read_bytes())
        master = ref(path, generation['sha256'])
        if generation['file'] != master['file']:
            raise ValueError('Own-flame mother differs from actual generation filename')
        actual_prompt = generation.get('prompt')
        if not isinstance(actual_prompt, dict) or ref(ROOT / actual_prompt['file'], actual_prompt['sha256'])['sha256'] != job['prompt']['sha256']:
            raise ValueError('Own-flame submitted actual prompt differs from exact frozen job')
        actual_refs = [(r['file'], r['sha256']) for r in generation['references']]
        if actual_refs != [(r['file'], r['sha256']) for r in job['referenceRecords']]:
            raise ValueError('Own-flame actual references differ from exact job order')
        for required in ('submission', 'returnedMetadata'):
            if not isinstance(generation.get(required), dict):
                raise ValueError('Own-flame real submission/result record is missing')
            ref(ROOT / generation[required]['file'], generation[required]['sha256'])
        submitted = json.loads((ROOT / generation['submission']['file']).read_bytes())
        parameters = submitted.get('input')
        if (submitted.get('tool') != 'image_gen.imagegen' or not isinstance(parameters, dict)
                or parameters.get('prompt') != (ROOT / actual_prompt['file']).read_text(encoding='utf-8')
                or parameters.get('referenced_image_paths') != job['referenced_image_paths']
                or parameters.get('transparent_background') is not True):
            raise ValueError('Own-flame actual submission differs from frozen prompt/reference arguments')
        returned = json.loads((ROOT / generation['returnedMetadata']['file']).read_bytes())
        if 'output' in returned and returned['output'] != master['file']:
            raise ValueError('Own-flame return metadata points to a different copied master')
        if 'phaseCount' in returned and returned['phaseCount'] != job['distinctPhaseCount']:
            raise ValueError('Own-flame return metadata phase count differs from exact job')
        with Image.open(path) as image:
            if image.mode != 'RGBA' or image.getchannel('A').getextrema()[0] != 0:
                raise ValueError('Own-flame master must have genuine unchanged RGBA transparency')
            if generation['nativeSize'] != list(image.size):
                raise ValueError('Own-flame actual dimensions differ from generation record')
            columns, rows = job['columns'], job['rows']
            if abs(image.width * rows - image.height * columns) > max(columns, rows):
                raise ValueError(f'{job["jobId"]}: actual atlas does not provide square nominal phase cells: {image.size} / {columns}x{rows}')
            declared = overrides.get(job['jobId'], {})
            cuts_y = declared.get('cutsY', [n * image.height // rows for n in range(rows + 1)])
            nominal_x = [n * image.width // columns for n in range(columns + 1)]
            row_cuts = {r: declared.get('rowCutsX', {}).get(str(r), declared.get('cutsX', nominal_x)) for r in range(rows)}
            if len(cuts_y) != rows + 1 or cuts_y[0] != 0 or cuts_y[-1] != image.height or any(a >= b for a, b in zip(cuts_y, cuts_y[1:])):
                raise ValueError('Invalid explicit flame ownership row cuts')
            for cuts in row_cuts.values():
                if len(cuts) != columns + 1 or cuts[0] != 0 or cuts[-1] != image.width or any(a >= b for a, b in zip(cuts, cuts[1:])):
                    raise ValueError('Invalid explicit flame ownership column cuts')
            alpha = image.getchannel('A')
            nominal, gutters = [], []
            for axis, boundaries in (('x', nominal_x), ('y', [n * image.height // rows for n in range(rows + 1)])):
                for boundary in boundaries:
                    rect = ([max(0, boundary - 1), 0, min(image.width, boundary + 2), image.height] if axis == 'x'
                            else [0, max(0, boundary - 1), image.width, min(image.height, boundary + 2)])
                    band = alpha.crop(rect)
                    visible = sum(band.histogram()[8:])
                    if visible:
                        nominal.append({'id': 'nominal-grid-gutter-contains-visible-alpha', 'axis': axis, 'boundary': boundary,
                                        'rectLTRB': rect, 'maximumAlpha': band.getextrema()[1], 'value': visible, 'threshold': 0,
                                        'visibleAlphaThreshold': 8, 'resolution': 'Explicit transparent ownership corridor separately checked; raw mother unchanged.'})
            for boundary in cuts_y:
                rect = [0, max(0, boundary - 1), image.width, min(image.height, boundary + 2)]
                band = alpha.crop(rect)
                gutters.append({'axis': 'y', 'boundary': boundary, 'rectLTRB': rect, 'maximumAlpha': band.getextrema()[1],
                                'visiblePixels': sum(band.histogram()[8:]), 'visibleAlphaThreshold': 8})
            for row, cuts in row_cuts.items():
                for boundary in cuts:
                    rect = [max(0, boundary - 1), cuts_y[row], min(image.width, boundary + 2), cuts_y[row + 1]]
                    band = alpha.crop(rect)
                    gutters.append({'axis': 'x', 'row': row, 'boundary': boundary, 'rectLTRB': rect,
                                    'maximumAlpha': band.getextrema()[1], 'visiblePixels': sum(band.histogram()[8:]), 'visibleAlphaThreshold': 8})
            failed = [record for record in gutters if record['visiblePixels']]
            if failed:
                raise ValueError(f'{job["jobId"]}: visible own-flame art crosses ownership gutter: {failed}')
            for slot, phase in enumerate(job['phaseIds']):
                row, col = divmod(slot, columns)
                cuts = row_cuts[row]
                rect = [cuts[col], cuts_y[row], cuts[col + 1], cuts_y[row + 1]]
                cell = image.crop(rect)
                bounds = cell.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
                if bounds is None:
                    raise ValueError(f'Own-flame phase is empty: {phase}')
                margins = [bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]]
                if min(margins) < 4:
                    raise ValueError(f'Own-flame visible subject margin below4px: {phase} {margins}')
                anchor = {'nominalCellSidePx': math.ceil(max(image.width / columns, image.height / rows)),
                          'nominalCellCenterInMaster': [(col + .5) * image.width / columns, (row + .5) * image.height / rows]}
                selected_by_layout = phase in job.get('selectedPhaseIds', job['phaseIds'])
                loaded.append((phase, cell.copy(), master, ref(generation_path), rect,
                               {'minimumVisibleAlpha8MarginPx': min(margins), 'requestedMinimumMarginPx': 24,
                                'requested24pxMarginAchieved': min(margins) >= 24}, job['jobId'], anchor, selected_by_layout))
            audits.append({'jobId': job['jobId'], 'master': master, 'generationRecord': ref(generation_path),
                           'actualMasterSize': list(image.size), 'grid': [columns, rows], 'ownershipCutsY': cuts_y,
                           'rowOwnershipCutsX': {str(row): cuts for row, cuts in row_cuts.items()},
                           'nominalEqualCutsX': nominal_x, 'nominalGutterWarnings': nominal, 'gutterChecks': gutters,
                           'allVisibleOwnershipGuttersPassed': True, 'originalRawPixelsEdited': False,
                           'largestComponentSelection': False, 'actualModel': generation.get('actualModel'),
                           'actualQuality': generation.get('actualQuality'), 'reportedGenerationCount': generation.get('generationCount'),
                           'visualAccepted': False, 'nativeRuntimeVerified': False})
    selected_loaded = [row for row in loaded if row[-1]]
    if len(selected_loaded) != expected_selected_count or len({(cell.size, sha(cell.tobytes())) for _, cell, *_ in selected_loaded}) != expected_selected_count:
        raise ValueError('Selected mothers do not have all required distinct complete own painted cells')
    cells, origins, candidate_records = {}, {}, []
    for phase, cell, master, generation, rect, margins, job_id, anchor, selected_by_layout in loaded:
        candidate = destination / 'painted-cells-candidates' / job_id / f'{phase}.png'
        save_png(candidate, cell, check)
        path = destination / 'painted-cells' / f'{phase}.png' if selected_by_layout else candidate
        save_png(path, cell, check)
        origin = {**ref(path), 'phaseId': phase, 'jobId': job_id, 'master': master, 'generationRecord': generation,
                  'completeCandidateCell': ref(candidate),
                  'nominalGridAnchor': anchor,
                  'selectedByLayout': selected_by_layout,
                  'selectedForNative': selected_by_layout and phase not in excluded_phases,
                  'operation': {'type': 'complete transparent ownership cell from actual own-flame master',
                                'sourceRectLTRB': rect, 'allComponentsRetained': True, 'pixelsEdited': False,
                                'largestComponentSelection': False, 'resampled': False, 'newModelGeneration': False},
                  'margins': margins, 'visualAccepted': False, 'nativeRuntimeVerified': False}
        sidecar = Path(str(path) + '.provenance.json')
        save_json(sidecar, origin, check)
        candidate_records.append({'phaseId': phase, 'jobId': job_id, **ref(candidate),
                                  'provenance': ref(sidecar), 'selectedByLayout': selected_by_layout,
                                  'selectedForNative': selected_by_layout and phase not in excluded_phases})
        if selected_by_layout and phase not in excluded_phases:
            cells[phase] = cell
            origins[phase] = {**origin, 'provenance': ref(sidecar)}
    gate_path = destination / 'master-grid-audit.json'
    save_json(gate_path, {'schemaVersion': 1, 'items': audits, 'independentPaintedPhases': expected_selected_count,
                         'allCandidateOwnershipCellsRetained': len(loaded),
                         'completeCandidateCells': candidate_records,
                         'allVisibleOwnershipGuttersPassed': True, 'originalRawMastersRetained': True,
                         'completeRgbaCellsRetained': True, 'largestComponentSelection': False,
                         'selectedIndependentPaintedPhases': len(cells), 'excludedPhaseIds': sorted(excluded_phases),
                         'selectedLayout': ref(HERE / 'selected-layout.json') if jobs_override is None and (HERE / 'selected-layout.json').is_file() else None,
                         'nativeExclusions': ref(HERE / 'native-exclusions.json') if (HERE / 'native-exclusions.json').is_file() else None,
                         'ownershipOverrides': ref(override_path) if override_path.is_file() else None,
                         'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    return cells, origins, ref(gate_path)


def gate_single_phases(check):
    plan_path = HERE / 'single-phase-repair-jobs.json'
    plan = json.loads(plan_path.read_bytes())
    available = []
    for job in plan['jobs']:
        if (ROOT / job['expectedCopiedMasterFile']).is_file() and (ROOT / job['expectedGenerationRecordFile']).is_file():
            for record in [job['prompt'], *job['referenceRecords'], job['editSourceCropProvenance']]:
                ref(ROOT / record['file'], record['sha256'])
            proof = json.loads((ROOT / job['editSourceCropProvenance']['file']).read_bytes())
            ref(ROOT / proof['master']['file'], proof['master']['sha256'])
            ref(ROOT / proof['generationRecord']['file'], proof['generationRecord']['sha256'])
            with Image.open(ROOT / proof['master']['file']) as image, Image.open(ROOT / proof['file']) as cell:
                exact = image.crop(proof['operation']['sourceRectLTRB'])
                if cell.mode != 'RGBA' or cell.size != exact.size or cell.tobytes() != exact.tobytes():
                    raise ValueError('Single-phase edit reference does not match its unchanged full RGBA mother crop')
            available.append(job)
    if not available:
        raise ValueError('No actual single-phase images and true generation records have been received')
    output_root = HERE / 'single-phase-gates'
    cells, origins, grid = gated_cells(check, available, output_root)
    source = json.loads((HERE / 'source-contract.json').read_bytes())
    rasters, _, registration = global_registration(source, cells, origins)
    phases = {p['phaseId']: p for p in source['uniquePhases']}
    decoded_refs = []
    for ident, image in rasters.items():
        phase = phases[ident]
        encoded = codec.encode_pixels(image, phase['pixelMode'])
        rgba = codec.reader.decode_frame_pixels(encoded, phase['pixelMode'], phase['width'], phase['height'])
        decoded = Image.frombytes('RGBA', (phase['width'], phase['height']), rgba)
        if decoded.getchannel('A').getextrema()[1] < 8:
            raise ValueError('A single-phase own native raster became visually empty at native quantization')
        path = output_root / 'native-decoded' / f'{ident}.png'
        save_png(path, decoded, check)
        decoded_refs.append({'phaseId': ident, **ref(path), 'decodedRgbaSha256': sha(decoded.tobytes()),
                             'nativeSize': list(decoded.size), 'pixelMode': phase['pixelMode'],
                             'sourceFrameOffset': phase['representativeFrameOffset']})
    audit = {'schemaVersion': 1, 'jobPlan': ref(plan_path), 'actualReceivedSinglePhaseCount': len(available),
             'actualPhaseIds': [j['phaseIds'][0] for j in available], 'masterGridAudit': grid,
             'fixedSharedRegistration': registration, 'nativeQuantizedPhases': decoded_refs,
             'sourceProgramsExecuted': False, 'modelCallsPerformedByConverter': 0,
             'completeResourceExported': False, 'selectedForMainNativeExportYet': False,
             'providedClientMutated': False, 'installedToClient': False,
             'nativeRuntimeVerified': False, 'originalTimingVerified': False, 'visualAccepted': False}
    save_json(output_root / 'audit.json', audit, check)
    print(json.dumps({'receivedSinglePhases': len(available), 'passedFixedRegistrationAndNativeQuantization': audit['actualPhaseIds'],
                      'completeResourceExported': False, 'audit': ref(output_root / 'audit.json')}))


def global_registration(source, cells, origins):
    """One common logical affine transform, with per-job sampling-density only."""
    phases = {phase['phaseId']: phase for phase in source['uniquePhases']}
    job_sides, maximum_half_extent = {}, .5
    for ident, cell in cells.items():
        origin = origins[ident]
        job = origin['jobId']
        density_side = origin['nominalGridAnchor']['nominalCellSidePx']
        previous = job_sides.setdefault(job, density_side)
        if previous != density_side:
            raise ValueError('Own-flame job nominal grid sampling density changed within one atlas')
        rect = origin['operation']['sourceRectLTRB']
        cx, cy = origin['nominalGridAnchor']['nominalCellCenterInMaster']
        maximum_half_extent = max(maximum_half_extent, *(abs(value) / density_side for value in
                                  (rect[0] - cx, rect[2] - cx, rect[1] - cy, rect[3] - cy)))
    # Extend every normalized phase equally, so an explicit transparent corridor
    # never recenters the painted subject when an ownership cell is asymmetric.
    common_padding_factor = 2 * math.ceil(maximum_half_extent)
    padded = {}
    for ident, cell in cells.items():
        origin = origins[ident]
        side = job_sides[origin['jobId']] * common_padding_factor
        rect = origin['operation']['sourceRectLTRB']
        cx, cy = origin['nominalGridAnchor']['nominalCellCenterInMaster']
        place = (round(side / 2 + rect[0] - cx), round(side / 2 + rect[1] - cy))
        if not (0 <= place[0] and 0 <= place[1] and place[0] + cell.width <= side and place[1] + cell.height <= side):
            raise ValueError('Common nominal-grid padding would omit any complete ownership-cell pixels')
        picture = Image.new('RGBA', (side, side))
        picture.alpha_composite(cell, place)
        padded[ident] = picture
    # The prompt reserves70% of each shared square for the40logical-unit area.
    # This fixed registration is never reduced to conceal an out-of-window cap.
    requested_side = round(160 / 0.70)
    side = requested_side
    padded_target_side = side * common_padding_factor
    placement = ((160 - padded_target_side) // 2, (160 - padded_target_side) // 2)
    resized = {ident: picture.convert('RGBa').resize((padded_target_side, padded_target_side), Image.Resampling.LANCZOS).convert('RGBA')
               for ident, picture in padded.items()}
    failed = []
    for ident, picture in resized.items():
        bounds = picture.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
        window = phases[ident]['rawOffsetRegisteredWindowLTRB']
        if bounds is None or any((bounds[0] + placement[0] < window[0] * 4,
                                  bounds[1] + placement[1] < window[1] * 4,
                                  bounds[2] + placement[0] > window[2] * 4,
                                  bounds[3] + placement[1] > window[3] * 4)):
            failed.append({'phaseId': ident, 'visibleAlpha8LogicalBBox': [(value + placement[n % 2]) / 4 for n, value in enumerate(bounds)] if bounds else None,
                           'originalLogicalWindow': window, 'threshold': 8})
    if failed:
        raise ValueError('Fixed common40 registration fails; artist repair required, no global shrinking permitted: ' + json.dumps(failed))
    rasters, operations = {}, {}
    for ident, picture in resized.items():
        phase = phases[ident]
        window = [value * 4 for value in phase['rawOffsetRegisteredWindowLTRB']]
        alpha = picture.getchannel('A')
        visible, low = 0, 0
        for y in range(picture.height):
            for x in range(picture.width):
                tx, ty = x + placement[0], y + placement[1]
                if not (window[0] <= tx < window[2] and window[1] <= ty < window[3]):
                    value = alpha.getpixel((x, y))
                    visible += value >= 8
                    low += 0 < value < 8
        if visible:
            raise ValueError('Common flame registration clips visible own art')
        # Translate the original raw-offset crop window into the whole-cell image.
        # Pillow crop pads outside with transparency; no source Alpha is consulted.
        relative = [window[0] - placement[0], window[1] - placement[1],
                    window[2] - placement[0], window[3] - placement[1]]
        registered = picture.crop(relative)
        rasters[ident] = registered.convert('RGBa').resize((phase['width'], phase['height']), Image.Resampling.LANCZOS).convert('RGBA')
        operations[ident] = {'type': 'one shared40logical-unit own-alpha registration followed by exact original raw-offset window',
                             'sharedRegisteredCanvas4x': [160, 160], 'commonWholeCellSide4x': side,
                             'commonLogicalPaddingFactor': common_padding_factor,
                             'resizedPaddedCanvasSide4x': side * common_padding_factor,
                             'commonPlacement4x': list(placement), 'commonRequestedWholeCellSide4x': requested_side,
                             'jobPixelDensityCanvasSide': job_sides[origins[ident]['jobId']],
                             'sourceCellPaddedAroundNominalGridAnchorWithoutComponentRemoval': True,
                             'nominalGridAnchor': origins[ident]['nominalGridAnchor'],
                             'sourceWindowLTRB': phase['rawOffsetRegisteredWindowLTRB'],
                             'nativeOutputSize': [phase['width'], phase['height']],
                             'resampler': 'premultiplied-alpha LANCZOS', 'visibleAlpha8PixelsClipped': visible,
                             'lowAlpha1To7PixelsClipped4x': low, 'originalAlphaUsed': False,
                             'perPhaseBoundingBoxFit': False, 'softwareMirrorOrRotation': False}
    if len({(picture.size, sha(picture.tobytes())) for picture in rasters.values()}) != len(cells):
        raise ValueError('Distinct flame phases collapsed after shared registration')
    record = {'schemaVersion': 1, 'commonLogicalCanvas': [40, 40], 'commonRegisteredCanvas4x': [160, 160],
              'commonWholeCellSide4x': side, 'commonPlacement4x': list(placement),
              'commonLogicalPaddingFactor': common_padding_factor,
              'resizedPaddedCanvasSide4x': side * common_padding_factor,
              'requestedWholeCellSide4x': requested_side, 'requested70PercentWorkspaceRegistrationAchieved': side == requested_side,
              'globalShrinkingToFitPerformed': False,
              'globalScaleRelativeToRequested': side / requested_side, 'perJobPixelDensityCanvasSides': job_sides,
              'allSelectedPhasesShareLogicalScaleAndOrigin': True, 'selectedIndependentPhaseCount': len(cells), 'perPhaseBoundingBoxFit': False,
              'sourceWindowOnlyUsedForGeometricRegistration': True, 'sourceAlphaUsed': False,
              'visibleAlpha8PixelsClipped': 0, 'lowAlpha1To7PixelsClipped4xByUniquePhase': sum(op['lowAlpha1To7PixelsClipped4x'] for op in operations.values()),
              'allRawMastersAndCompleteRgbaCellsRetained': True, 'operations': operations,
              'originalOffsetRendererSignVerified': False, 'originalTimingVerified': False,
              'nativeRuntimeVerified': False, 'visualAccepted': False}
    return rasters, operations, record


def own_anchor_registration(source, cells, origins, check):
    """One shared art density, then explicit full-RGBA translations into raw windows.

    This independently authorized registration profile does not pass or alter
    the failed initial70% placement contract and never uses original image Alpha.
    """
    phases = {phase['phaseId']: phase for phase in json.loads((HERE / 'phase-descriptions.json').read_bytes())['phases']}
    padded, density_sides, limits = {}, {}, []
    padding_factor = 2
    for ident, cell in cells.items():
        origin = origins[ident]
        density = origin['nominalGridAnchor']['nominalCellSidePx']
        density_sides[origin['jobId']] = density
        raw_bounds = cell.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
        phase = phases[ident]
        limits.extend([{'phaseId': ident, 'axis': 'x', 'maximumCommonCellSide4x':
                        (phase['width'] * 4 - 2) * density / (raw_bounds[2] - raw_bounds[0])},
                       {'phaseId': ident, 'axis': 'y', 'maximumCommonCellSide4x':
                        (phase['height'] * 4 - 2) * density / (raw_bounds[3] - raw_bounds[1])}])
        picture = Image.new('RGBA', (density * padding_factor, density * padding_factor))
        rect = origin['operation']['sourceRectLTRB']
        cx, cy = origin['nominalGridAnchor']['nominalCellCenterInMaster']
        placement = (round(density + rect[0] - cx), round(density + rect[1] - cy))
        if min(placement) < 0 or placement[0] + cell.width > picture.width or placement[1] + cell.height > picture.height:
            raise ValueError('Own-anchor input padding would omit complete ownership-cell pixels')
        picture.alpha_composite(cell, placement)
        padded[ident] = picture
    requested = round(160 / .7)
    initial = min(requested, math.floor(min(row['maximumCommonCellSide4x'] for row in limits)))
    chosen = None
    for common_side in range(initial, 0, -1):
        resized = {ident: picture.convert('RGBa').resize((common_side * 2, common_side * 2), Image.Resampling.LANCZOS).convert('RGBA')
                   for ident, picture in padded.items()}
        bounds = {ident: picture.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
                  for ident, picture in resized.items()}
        if all(box and box[2] - box[0] <= phases[ident]['width'] * 4 - 2
               and box[3] - box[1] <= phases[ident]['height'] * 4 - 2 for ident, box in bounds.items()):
            chosen = (common_side, resized, bounds)
            break
    if chosen is None:
        raise ValueError('No shared art density can preserve the complete visible envelopes')
    common_side, resized, bounds = chosen
    rasters, operations, anchors = {}, {}, []
    for ident, picture in resized.items():
        phase = phases[ident]
        window = phase['rawOffsetRegisteredWindowLTRB']
        window4 = [value * 4 for value in window]
        box = bounds[ident]
        own_anchor = [(box[0] + box[2]) / 2, (box[1] + box[3]) / 2]
        target_anchor = [(window4[0] + window4[2]) / 2, (window4[1] + window4[3]) / 2]
        placement = [round(target_anchor[n] - own_anchor[n]) for n in range(2)]
        nominal_placement = (160 - common_side * 2) / 2
        translation = [placement[n] - nominal_placement for n in range(2)]
        crop = [window4[0] - placement[0], window4[1] - placement[1],
                window4[2] - placement[0], window4[3] - placement[1]]
        alpha = picture.getchannel('A')
        registered = picture.crop(crop)
        clipped_visible = sum(alpha.histogram()[8:]) - sum(registered.getchannel('A').histogram()[8:])
        clipped_low = sum(alpha.histogram()[1:8]) - sum(registered.getchannel('A').histogram()[1:8])
        if clipped_visible != 0:
            raise ValueError('Own-anchor registration removed a visible complete-RGBA component')
        rasters[ident] = registered.convert('RGBa').resize((phase['width'], phase['height']), Image.Resampling.LANCZOS).convert('RGBA')
        operation = {'type': 'one common own-art density plus explicit full-RGBA anchor translation into exact native window',
                     'registrationProfileId': 'one-shared-density-explicit-own-anchor-v1',
                     'commonNormalizedCellSide4x': common_side, 'commonNormalizedCellNativeSpan': common_side / 4,
                     'initial70PercentLayoutCellSide4x': requested, 'relativeDensityToInitial70PercentLayout': common_side / requested,
                     'inputJobDensitySidePx': density_sides[origins[ident]['jobId']],
                     'logicalSourceWindowLTRB': window, 'ownVisibleEnvelope4x': list(box),
                     'ownMeasuredAnchor4x': own_anchor, 'sourceGeometricWindowCenter4x': target_anchor,
                     'wholePaddedRgbaPlacement4x': placement,
                     'translationRelativeToCenteredCommonCanvas4x': translation,
                     'translationRelativeToCenteredCommonCanvasNativeUnits': [value / 4 for value in translation],
                     'targetAnchorRoundingErrorNativeUnits': [(own_anchor[n] + placement[n] - target_anchor[n]) / 4 for n in range(2)],
                     'visibleAlpha8PixelsClipped': clipped_visible, 'lowAlpha1To7PixelsClipped4x': clipped_low,
                     'allVisibleComponentsMeasuredTogether': True, 'largestComponentSelection': False,
                     'allRawCellPixelsPreservedInEvidence': True, 'perPhaseScaleFit': False,
                     'sourceAlphaUsed': False, 'sourceRgbUsed': False, 'softwareMirrorOrRotation': False,
                     'resampler': 'complete padded RGBA with premultiplied-alpha LANCZOS',
                     'originalMountOrRendererAnchorVerified': False}
        operations[ident] = operation
        anchors.append({'phaseId': ident, 'sourceNativePath': phase['representativeNativePath'],
                        'sourceFrameIndex': phase['representativeFrameIndex'], 'sourcePositionUses': phase['sourcePositionUses'],
                        'sourcePhaseRole': phase['visibleRole'], 'sourcePhaseDescription': phase['visibleRoleAndPhaseDescription'],
                        'sourceWindowAnchorBasis': 'Verified raw frame window geometric center, adapted to complete own visible envelope; not a proven runtime attachment point.',
                        'ownPaint': origins[ident], 'operation': operation})
    if len({(image.size, sha(image.tobytes())) for image in rasters.values()}) != len(cells):
        raise ValueError('Own-anchor registration collapsed distinct independently painted phase classes')
    profile = {'schemaVersion': 1, 'id': 'one-shared-density-explicit-own-anchor-v1',
               'authorization': 'Root explicitly authorized one common density plus per-phase documented fullRGBA translations after the real four-pilot trial.',
               'selectedLayout': ref(HERE / 'selected-layout.json'), 'sourceContract': ref(HERE / 'source-contract.json'),
               'phaseDescriptions': ref(HERE / 'phase-descriptions.json'), 'commonNormalizedCellSide4x': common_side,
               'commonNormalizedCellNativeSpan': common_side / 4, 'commonPlacement4x': None,
               'requestedWholeCellSide4x': requested, 'commonWholeCellSide4x': common_side,
               'perJobPixelDensityCanvasSides': density_sides, 'commonGlobalDensityConstraintInputs': limits,
               'requested70PercentWorkspaceRegistrationAchieved': False,
               'old70PercentPlacementContractPassed': False, 'globalScaleRelativeToRequested': common_side / requested,
               'sourceFrameGeometryAndWindowCentersUsed': True, 'ownVisibleAlphaThreshold': 8,
               'oneCommonDensityForAllSelectedPhases': True, 'perPhaseScalingOrBoundingBoxFit': False,
               'perPhaseExplicitAnchorTranslations': anchors, 'visibleAlpha8PixelsClipped': 0,
               'lowAlpha1To7PixelsClipped4xByUniquePhase': sum(row['lowAlpha1To7PixelsClipped4x'] for row in operations.values()),
               'originalRawMastersAndCompleteRgbaCellsRetained': True, 'sourceAlphaUsed': False, 'sourceRgbUsed': False,
               'originalOffsetRendererSignVerified': False, 'originalTimingVerified': False,
               'originalMountsVerified': False, 'nativeEffectCompositionVerified': False,
               'nativeRuntimeVerified': False, 'visualAccepted': False,
               'warnings': [{'id': 'own-art-density-differs-from-initial70percent-layout',
                             'value': common_side / requested, 'initialReferenceValue': 1.0,
                             'review': 'New independent technical registration, not a pass of the old image placement requirement.'},
                            {'id': 'own-art-anchor-translations-are-not-original-mount-verification',
                             'value': len(anchors), 'referenceValue': 0,
                             'review': 'All translations are explicit, same-scale own-RGBA registration against source windows; source runtime attachment semantics remain unknown.'}]}
    path = HERE / 'registration-profile-v1.json'
    save_json(path, profile, check)
    return rasters, operations, {**profile, 'registrationProfile': ref(path)}


def native_grid_pulse_audit(pictures):
    """Check400 genuinely separate native points, exact20x20 layout and pulse order."""
    if 'F039' not in pictures or 'F040' not in pictures:
        return {'status': 'pending-explicitly-excluded', 'nativeExported': False,
                'expectedComponents': 400, 'expectedGrid': [20, 20],
                'nativeExclusions': ref(HERE / 'native-exclusions.json')}
    results = []
    for phase in ('F039', 'F040'):
        image = pictures[phase]
        alpha = image.getchannel('A')
        values = alpha.tobytes()
        mask = bytearray(value >= 8 for value in values)
        width, height = image.size
        groups = []
        for start in range(len(mask)):
            if not mask[start]:
                continue
            mask[start] = 0
            queue, points = [start], []
            while queue:
                position = queue.pop()
                y, x = divmod(position, width)
                points.append((x, y))
                for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= xx < width and 0 <= yy < height and mask[yy * width + xx]:
                        mask[yy * width + xx] = 0
                        queue.append(yy * width + xx)
            groups.append(points)
        centers = [(min(p[0] for p in group) + max(p[0] for p in group),
                    min(p[1] for p in group) + max(p[1] for p in group)) for group in groups]
        xs, ys = sorted({p[0] for p in centers}), sorted({p[1] for p in centers})
        cartesian = len(groups) == 400 and len(xs) == len(ys) == 20 and set(centers) == {(x, y) for x in xs for y in ys}
        results.append({'phaseId': phase, 'nativeSize': list(image.size), 'visibleAlphaThreshold': 8,
                        'componentConnectivity': 4, 'componentCount': len(groups),
                        'expectedComponentCount': 400, 'largestComponentPixelCount': max(map(len, groups), default=0),
                        'distinctComponentCenterColumns': len(xs), 'distinctComponentCenterRows': len(ys),
                        'complete20x20CartesianPointGrid': cartesian, 'alphaExtrema': list(alpha.getextrema()),
                        'sumNativeAlpha': sum(values), 'decodedRgbaSha256': sha(image.tobytes())})
    ratio = results[1]['sumNativeAlpha'] / results[0]['sumNativeAlpha'] if results[0]['sumNativeAlpha'] else 0
    pulse = ratio >= 1.5 and results[1]['alphaExtrema'][1] > results[0]['alphaExtrema'][1]
    return {'status': 'passed' if all(row['complete20x20CartesianPointGrid'] for row in results) and pulse else 'failed',
            'items': results, 'brightToWeakSumAlphaRatio': ratio, 'brightnessRatioProductionMinimum': 1.5,
            'brightnessRatioCriterionOrigin': 'Production semantic check for clearly weaker/brighter pulse; source exactAlpha48/128 is evidence, never an output mask.',
            'brightPulseOrderPassed': pulse, 'allComponentsRetained': True,
            'componentCleanupOrAlphaThresholdIncreasePerformed': False, 'visualAccepted': False}


def native_contact(items, check):
    board = Image.new('RGB', (1400, len(items) * 320), '#eee7d5')
    draw = ImageDraw.Draw(board)
    for row, item in enumerate(items):
        baseline = row * 320
        draw.rectangle((0, baseline + 160, 1399, baseline + 319), fill='#173e36')
        for shift, ink in ((0, '#244c3e'), (160, '#fff4df')):
            draw.text((6, baseline + shift + 4), item['nativePath'] + ' / original linear positions; timing and visual pending', fill=ink)
            for frame in item['frames']:
                x, y = frame['index'] * 200, baseline + shift
                draw.text((x + 5, y + 23), f'f{frame["index"]} offset{tuple(frame["frameOffset"])}', fill=ink)
                if frame['empty']:
                    draw.text((x + 10, y + 70), 'ORIGINAL EMPTY', fill=ink)
                else:
                    with Image.open(ROOT / frame['file']) as picture:
                        registered = Image.new('RGBA', (40, 40))
                        registered.alpha_composite(picture, tuple(frame['frameOffset']))
                        zoom = registered.resize((108, 108), Image.Resampling.NEAREST)
                        board.paste(zoom, (x + 46, y + 42), zoom)
                    draw.text((x + 5, y + 143), frame['phaseId'], fill=ink)
    path = HERE / 'contact-native-light-dark.png'
    save_png(path, board, check)
    return ref(path)


def export_native(check):
    source_only(True)
    check_jobs()
    source_path = HERE / 'source-contract.json'
    source = json.loads(source_path.read_bytes())
    excluded_paths, _ = native_exclusions()
    selected_items = [item for item in source['items'] if item['nativePath'] not in excluded_paths]
    pending_items = [{'nativePath': item['nativePath'], 'sourceSha256': item['sourceSha256'],
                      'declaredPositions': len(item['frames']), 'distinctPhaseIds': sorted({f['phaseId'] for f in item['frames']}),
                      'reason': 'new-own-grid-paint-failed-strict-native400-independent20x20-points-or-pulse-order',
                      'nativeExclusions': ref(HERE / 'native-exclusions.json'), 'exported': False}
                     for item in source['items'] if item['nativePath'] in excluded_paths]
    cells, origins, grid_audit = gated_cells(check)
    evidence = evidence_files(origins)
    layout = json.loads((HERE / 'selected-layout.json').read_bytes()) if (HERE / 'selected-layout.json').is_file() else {}
    if layout.get('registrationPolicy') == 'one-shared-density-explicit-own-anchor-v1':
        rasters, operations, registration = own_anchor_registration(source, cells, origins, check)
    else:
        rasters, operations, registration = global_registration(source, cells, origins)
    package = (ROOT / source['sourcePackage']['file']).read_bytes()
    ref(ROOT / source['sourcePackage']['file'], source['sourcePackage']['sha256'])
    prepared, phase_native_classes, phase_native_pictures = [], {}, {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        loose = {name[len(PREFIX):].casefold(): name for name in archive.namelist()
                 if name.startswith(PREFIX) and not name.endswith('/')}
        for item in selected_items:
            original, compressed_sha = codec.reader.unpack_resource(package, item['sourcePackageEntry'])
            if sha(original) != item['sourceSha256'] or item['nativePath'].casefold() in loose:
                raise ValueError('Own-flame source preimage or packed-only baseline changed')
            replacements = {frame['index']: rasters[frame['phaseId']] for frame in item['frames'] if not frame['empty']}
            output, _, _ = codec.replace_frames(original, replacements)
            base.base.unchanged_nonpixel(original, output, item['metadata']['frames'])
            if output == original or zlib.decompress(zlib.compress(output)) != output:
                raise ValueError('Own-flame replacement identity or compression roundtrip invalid')
            after, _ = codec.inspect_native(output, metadata_only=True)
            if len(after['frames']) != len(item['frames']):
                raise ValueError('Own-flame native declared position count changed')
            decoded = []
            for native, before in zip(after['frames'], item['frames'], strict=True):
                if any(native[key] != before[key] for key in ('index', 'empty', 'width', 'height', 'pixelMode', 'frameOffset')):
                    raise ValueError('Own-flame original empty or native geometry changed')
                if native['empty']:
                    continue
                picture = codec.decode_native_frame(output, native)
                if picture.getchannel('A').getextrema()[1] < 8:
                    raise ValueError('Own-flame nonempty source position became visibly empty')
                identity = (picture.size, sha(picture.tobytes()))
                existing = phase_native_classes.setdefault(before['phaseId'], identity)
                if existing != identity:
                    raise ValueError('Exact source cross-resource alias has different own native raster')
                phase_native_pictures[before['phaseId']] = picture
                decoded.append((native, picture))
            prepared.append((item, output, after, decoded))
    if len(phase_native_classes) != len(rasters) or len(set(phase_native_classes.values())) != len(rasters):
        raise ValueError('Source phase classes collapsed after actual native quantization')
    grid_pulse = native_grid_pulse_audit(phase_native_pictures)
    if grid_pulse['status'] == 'failed':
        raise ValueError('Own flame255 paint failed strict native grid/pulse semantic gate: ' + json.dumps(grid_pulse))
    items = []
    for item, output, after, decoded in prepared:
        target = HERE / 'patch' / item['nativePath']
        save(target, output, check)
        by_index = {native['index']: (native, picture) for native, picture in decoded}
        frames, cache = [], {}
        for before, native in zip(item['frames'], after['frames'], strict=True):
            if native['empty']:
                frames.append({**{key: native[key] for key in ('index', 'width', 'height', 'pixelMode', 'frameOffset')},
                               'sourceFrameIndex': native['index'], 'phaseId': None, 'empty': True})
                continue
            _, picture = by_index[native['index']]
            phase = before['phaseId']
            if phase not in cache:
                png = HERE / 'decoded' / item['sourceResource'] / f'{native["index"]:03}.png'
                save_png(png, picture, check)
                cache[phase] = (ref(png), native['index'])
            png, representative = cache[phase]
            frames.append({**png, 'index': native['index'], 'sourceFrameIndex': native['index'], 'phaseId': phase,
                           'empty': False, 'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                           'frameOffset': native['frameOffset'], 'sourceEncodedPixelSha256': item['metadata']['frames'][native['index']]['encodedPixelSha256'],
                           'encodedPixelSha256': native['encodedPixelSha256'], 'decodedRgbaSha256': sha(picture.tobytes()),
                           'alphaExtrema': list(picture.getchannel('A').getextrema()),
                           'nativeRasterAliasOfSourceFrameIndex': representative if representative != native['index'] else None,
                           'derivedFrom': origins[phase], 'operation': operations[phase], 'sourceFrameDurationMs': None})
        items.append({**ref(target), 'nativePath': item['nativePath'], 'sourceResource': item['sourceResource'],
                      'sourceSha256': item['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False, 'frames': frames,
                      'verifiedPaintEvidenceFiles': evidence, 'sourceFrameOrderPreserved': True,
                      'sourceRepeatAndCrossResourceRgbaClassesPreserved': True,
                      'sourceAlphaReused': False, 'sourceRgbReused': False, 'nonpixelSourceBytesPreserved': True,
                      'nativeEncodedRoundTripVerified': True, 'packageCompressionRoundTripVerified': True,
                      'technicalFormatVerified': True, 'inventoryFitPerformed': False,
                      'sourceFrameDurationMs': None, 'nativeTimingVerified': False, 'nativeEffectCompositionVerified': False,
                      'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    registration_path = HERE / 'registration-audit.json'
    save_json(registration_path, registration, check)
    margin_warnings = [{'id': 'requested-24px-cell-margin-not-achieved', 'phaseId': phase,
                       'value': row['margins']['minimumVisibleAlpha8MarginPx'], 'threshold': 24,
                       'structuralMinimumThreshold': 4, 'visualAccepted': False}
                      for phase, row in origins.items() if not row['margins']['requested24pxMarginAchieved']]
    scale_warnings = ([] if registration['requested70PercentWorkspaceRegistrationAchieved'] else
                      [{'id': 'own-art-common-density-differs-from-initial70percent-layout', 'level': 'WARN',
                        'value': registration['globalScaleRelativeToRequested'], 'threshold': 1.0,
                        'commonDensity4x': registration['commonWholeCellSide4x'],
                        'initial70PercentReference4x': registration['requestedWholeCellSide4x'],
                        'resolution': 'Independently authorized shared own-art density and explicit whole-RGBA anchors; the failed original70percent layout is not marked passed.',
                        'visualAccepted': False}])
    positions = sum(len(item['frames']) for item in items)
    nonempty = sum(not frame['empty'] for item in items for frame in item['frames'])
    selected_count = len(rasters)
    preview = native_contact(items, check)
    review_path = HERE / 'static-preview-review.json'
    review_verified = False
    if review_path.is_file():
        review = json.loads(review_path.read_bytes())
        review_verified = (review['selectedLayout'] == ref(HERE / 'selected-layout.json')
                           and review['registrationProfile'] == registration.get('registrationProfile')
                           and review['preview'] == preview and review['technicalCandidateIntegrationPermitted'] is True
                           and review['userVisualAccepted'] is False)
    manifest = {'schemaVersion': 1, 'scope': 'Genuinely new own-alpha native flames; any failed grid pulse explicitly pending',
                'sourceContract': ref(source_path), 'items': items, 'convertedNativeResourceCount': len(items),
                'sourceFramePositions': positions, 'decodedNonemptyPositions': nonempty, 'structuralEmptyPositions': source['structuralEmptyPositions'],
                'distinctSourceRgbaClasses': selected_count, 'distinctOwnNativeRgbaClasses': selected_count,
                'auditedSourceResourceCount': 10, 'auditedSourceDeclaredPositions': 66, 'auditedSourceDistinctRgbaClasses': 40,
                'pendingItems': pending_items, 'nativeGridPulseAudit': grid_pulse,
                'sourceFamilyCoverage': source['sourceFamilyCoverage'], 'masterGridAudit': grid_audit,
                'registrationAudit': ref(registration_path), 'promptJobs': ref(HERE / 'prompt-jobs.json'),
                'phaseDescriptions': ref(HERE / 'phase-descriptions.json'), 'preview': preview,
                'selectedLayout': ref(HERE / 'selected-layout.json') if (HERE / 'selected-layout.json').is_file() else None,
                'nativeExclusions': ref(HERE / 'native-exclusions.json') if (HERE / 'native-exclusions.json').is_file() else None,
                'verifiedPaintEvidenceFiles': evidence, 'verifiedPaintEvidenceFileCount': len(evidence),
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/build-native-effect-art.py'),
                                     ref(ROOT / 'scripts/build-native-map-art.py'), ref(ROOT / 'scripts/native-ui-format.py')],
                'pillowVersion': PILLOW_VERSION, 'selectedUpstreamMotherCount': len(selected_jobs()),
                'requestedCellMarginWarnings': margin_warnings, 'commonScaleWarnings': scale_warnings,
                'rootStaticPreviewReviewed': review_verified, 'rootApprovedTechnicalCandidateIntegration': review_verified,
                'staticPreviewReview': ref(review_path) if review_path.is_file() else None,
                'newModelGeneration': False, 'nativeBuildInvokesImageModel': False,
                'sourceAlphaReused': False, 'sourceRgbReused': False, 'softwareMirrorProductionPerformed': False,
                'nonpixelSourceBytesPreserved': True, 'sourceFrameOrderPreserved': True,
                'sourceRepeatAndCrossResourceRgbaClassesPreserved': True,
                'originalRawMastersAndCompleteRgbaCellsRetained': True,
                'sourceFrameDurationMs': None, 'nativeTimingVerified': False, 'nativeEffectCompositionVerified': False,
                'nativeRuntimeVerified': False, 'visualAccepted': False, 'installedToClient': False,
                'providedClientMutated': False, 'allEffectArtComplete': False, 'fullGameArtComplete': False}
    save_json(HERE / 'manifest.json', manifest, check)
    jobs = selected_jobs()
    generation_records = {job['expectedGenerationRecordFile']: json.loads((ROOT / job['expectedGenerationRecordFile']).read_bytes()).get('generationCount') for job in jobs}
    rejected_records = {}
    if (HERE / 'selected-layout.json').is_file():
        for candidate in json.loads((HERE / 'selected-layout.json').read_bytes()).get('preservedRejectedCandidates', []):
            filename = candidate['generationRecord']['file']
            rejected_records[filename] = json.loads((ROOT / filename).read_bytes()).get('generationCount')
    actual_family_records = family_generation_records()
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'manifest': ref(HERE / 'manifest.json'),
              'sourceContract': ref(source_path), 'promptJobs': ref(HERE / 'prompt-jobs.json'),
              'phaseDescriptions': ref(HERE / 'phase-descriptions.json'), 'builder': ref(Path(__file__).resolve()),
              'sourceResources': len(items), 'sourceDeclaredPositions': positions, 'sourceNonemptyPositions': nonempty,
              'sourceDistinctRgbaClasses': selected_count, 'distinctOwnNativeRgbaClasses': selected_count,
              'auditedSourceResources': 10, 'auditedSourceDeclaredPositions': 66, 'auditedSourceRgbaClasses': 40,
              'pendingItems': pending_items, 'nativeGridPulseAudit': grid_pulse,
              'sourceFamilyCoverage': source['sourceFamilyCoverage'], 'structuralEmptyPositions': source['structuralEmptyPositions'],
              'masterGridAudit': grid_audit, 'registrationAudit': ref(registration_path), 'preview': manifest['preview'],
              'generationRecords': generation_records,
              'preservedRejectedGenerationRecords': rejected_records,
              'allActualFamilyGenerationRecords': actual_family_records,
              'reportedSelectedModelCallCount': sum(generation_records.values()) if all(type(v) is int for v in generation_records.values()) else None,
              'reportedTotalFamilyModelCallCount': sum(actual_family_records.values()),
              'verifiedPaintEvidenceFileCount': len(evidence), 'newModelCallsPerformedByConverter': 0,
              'newPhaseArtGenerated': True, 'nativeExported': True, 'sourceOnlyReplayPassed': True,
              'allPhaseAndReferenceHashesMatch': True, 'requestedCellMarginWarnings': margin_warnings,
              'commonScaleWarnings': scale_warnings, 'visibleAlpha8PixelsClipped': 0,
              'registrationProfile': registration.get('registrationProfile'),
              'rootStaticPreviewReviewed': review_verified, 'rootApprovedTechnicalCandidateIntegration': review_verified,
              'staticPreviewReview': manifest['staticPreviewReview'],
              'independentNativeDiskAuditFile': (HERE / 'native-disk-audit.json').relative_to(ROOT).as_posix(),
              'lowAlpha1To7PixelsClipped4xByUniquePhase': registration['lowAlpha1To7PixelsClipped4xByUniquePhase'],
              'sourceAlphaReused': False, 'sourceRgbReused': False, 'softwareMirrorProductionPerformed': False,
              'originalRawMastersAndCompleteRgbaCellsRetained': True, 'sourceProgramsExecuted': False,
              'providedClientMutated': False, 'installedToClient': False, 'originalTimingVerified': False,
              'originalMountsVerified': False, 'nativeEffectCompositionVerified': False, 'nativeRuntimeVerified': False,
              'visualAccepted': False, 'allUiArtComplete': False, 'allEffectArtComplete': False,
              'mobileFullArtComplete': False, 'fullGameArtComplete': False}
    save_json(REPORT, report, check)
    text = '\n'.join(['# 云火完整自有 Alpha 原生候选', '',
        f'2026-11-16。实际导出{len(items)}份原生资源／{positions}个声明位置／{nonempty}个非空位置／{selected_count}类独立自有原生RGBA。保留flame1的4、5、6三个真实空位，所有原重复及跨资源确证RGBA类精确共享新像素。源审查包含flame1–9与新增确认的flame255；冻结world-v1中的flame10及其余六特效未修改，完整源family共11路径75位。', '',
        '[机器记录](NATIVE_FLAMES_OWN_20261116.json) · [清单](../assets/native-client-effects/flames-own-v1/manifest.json) · [浅深底全部原位](../assets/native-client-effects/flames-own-v1/contact-native-light-dark.png)', '',
        f'原始两张真实内置生成母图及实际编辑母图均保留，最终选择{len(selected_jobs())}张绘画来源、40个候选完整RGBA相位，其中{selected_count}个实际导出。所有离散组件参与注册，没有原Alpha蒙皮、源RGB复制、软件镜像或相位静态填充。来源涵盖真实prompt／submission／result与既有flame10画法母图的证据；actualModel与actualQuality按真实返回保留null，目标配置不当作实际型号证明。', '',
        f'{selected_count}个实际导出独立相位使用同一统一美术密度，归一化整格4倍侧长{registration["commonWholeCellSide4x"]}，对应原生跨度{registration["commonWholeCellSide4x"]/4}。原70%图集约定为229，现比例{registration["globalScaleRelativeToRequested"]:.12f}，差{(registration["globalScaleRelativeToRequested"]-1)*100:.6f}%，明确记WARN，原约定没有改记通过。每母图只换算采样密度，没有逐相缩放fit。', '',
        '完整自有RGBA仅作逐相显式锚点平移：完整可见组件包围范围中心对准对应原生raw窗口的几何中心。锚点依据原相位结构、原size及offset窗口；不是原挂点已验。所有平移量和依据逐相写入registration-profile-v1.json，原生单位x范围−3.75至3.75，y范围−2.75至4.25。没有原Alpha蒙皮、删除可见组件、只取最大组件或软件镜像。', '',
        f'裁切使用每个原size/offset窗口，所有Alpha≥8被裁切数为0；Alpha1–7在4倍注册空间的唯一相位裁切计{registration["lowAlpha1To7PixelsClipped4xByUniquePhase"]}，其中包含生成低透明背景／尾部，不把它称为原生像素数。全部原母图、完整RGBA分格和低透明数据保留。原帧顺序、mode、尺寸、offset、空位及全部非像素字节逐段一致，原生编码后全{nonempty}位解码验证。', '',
        '原B8×2母图虽通过透明沟槽，却返回2172×724长方格，末期端帽共同注册及两格点阵语义失败，未追认通过。选择v2严格4×4方形布局重新绘制，原B及其真实prompt／submission／result和失败诊断完整保留。A棕色采样仅Alpha1，保留原像素，没有程序去底。', '',
        '原A在固定70%共同40工作区中同样越界，整图注册编辑及四张真实单相试画仍未精确遵从该图集约定，没有因沟槽通过或更换图号而认可原约定。root明确授权新独立技术注册：一套共同密度＋完整RGBA锚点平移。全部失败母图、量化记录和实际编辑调用证据保留，未请求其余22次重复IG。', '',
        '[新独立锚点注册及全部平移](../assets/native-client-effects/flames-own-v1/registration-profile-v1.json) · [四张真实单相旧约定实测](../assets/native-client-effects/flames-own-v1/single-phase-pilots-old70-audit.json)', '',
        '[独立磁盘原生全回读／原非像素字节／别名检查](../assets/native-client-effects/flames-own-v1/native-disk-audit.json)', '',
        '[母图沟槽与警告](../assets/native-client-effects/flames-own-v1/master-grid-audit.json) · [共同注册与尾部](../assets/native-client-effects/flames-own-v1/registration-audit.json)', '',
        *[f'- `{w["id"]}`：{w.get("phaseId", "all-selected-phases")}，实值{w["value"]}，阈值{w["threshold"]}，视觉未通过。' for w in [*margin_warnings, *scale_warnings]], '',
        'flame255实际是20×20稀疏方点弱／亮脉冲，不是flame11，也没有证据证明它的游戏用途。其源首尾完全同RGBA、两类无其他火焰别名；新稿保留格阵及强弱意图，具体可读性与原生点数仍需用户确认。其他端帽上下左右仅按静态画面描述，未证明运行方向分派。', '',
        ('flame255本轮原生400独立点／20×20矩阵／弱亮顺序严格检查未通过，明确排除其3位、保留2独立绘画类pending；没有用原图、代码点阵或Alpha蒙皮凑齐。' if pending_items else 'flame255经原生编码后通过400独立4连通点、20×20完整矩阵及明确弱／亮顺序检查；未把自动检查当作用户视觉验收。'), '',
        f'本family共有{sum(actual_family_records.values())}次真实内置IG调用（包括保留的失败生成／编辑），当前选择{len(selected_jobs())}张母图。转换器调用模型0次。'+('root已静态查看全部9资源63槽浅深底，允许作为技术候选并入后续安装；精确图源／profile／预览哈希绑定在static-preview-review.json。' if review_verified else '当前精确图源／profile／预览没有匹配的root静态候选整合记录。')+'这不是用户视觉批准，也不是原速／挂点／运行验收。', '',
        '原fps／时间／循环、renderer offset符号、组合层级、运行、挂点与用户画面验收均未知。完整UI、整款美术及手游完成仍false。转换器未启动或修改用户客户端，未修改统一包。', '',
        '重放：使用带Pillow的Python运行 `python -B scripts/build-native-flames-own.py --check`，不写文件。', ''])
    save(DOC, text.encode(), check)
    save(HERE / 'README.md', (f'# 完整自有Alpha云火原生候选\n\n实际{len(items)}资源／{positions}声明位／{nonempty}非空／{selected_count}独立自有原生RGBA类；另flame255的3位、2类明确pending。原真实空位、原重复和跨资源RGBA alias保留，冻结flame10不改。统一密度211对原70%约定229为WARN，逐相完整RGBA锚点平移不逐相缩放fit、不删组件；不是原挂点验收。原母图、失败试画、全部RGBA cells和11次实际IG记录保留。root允许技术候选后续整合，用户视觉／原时序／运行／整款完成仍false。\n\n[交付及限制](../../../docs/NATIVE_FLAMES_OWN_20261116.md) · [清单](manifest.json) · [完整平移](registration-profile-v1.json) · [浅深底预览](contact-native-light-dark.png)\n').encode(), check)
    print(json.dumps({'nativeResources': len(items), 'declaredPositions': positions, 'nonemptyPositions': nonempty,
                      'distinctOwnNativeRasters': selected_count, 'pendingResources': len(pending_items), 'sourceEmptiesAndCrossResourceAliasesPreserved': True,
                      'visibleAlpha8PixelsClipped': 0, 'pixelReplay': check, 'installed': False}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-only', action='store_true')
    parser.add_argument('--check-source', action='store_true')
    parser.add_argument('--gate-only', action='store_true')
    parser.add_argument('--single-phase-gate', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.source_only or args.check_source:
        source_only(args.check_source)
        check_jobs()
    elif args.single_phase_gate:
        gate_single_phases(args.check)
    elif args.gate_only:
        check_jobs()
        gated_cells(args.check)
    else:
        export_native(args.check)
