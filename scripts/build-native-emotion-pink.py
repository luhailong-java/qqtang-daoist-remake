"""Prepare exact original pink-emote positions for independently painted own phases.

Only source evidence is produced until the coordinator supplies real generated
atlases. This tool never executes original code or invokes an image model.
"""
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
HERE = ROOT / 'assets/native-client-ui/emotion-pink-v1'
PLAN = ROOT / 'docs/NATIVE_EMOTION_PLAN_20261114.json'
PLAN_SHA = '41801873f00ee4169779d68f8f4211ffa478e46d36252b5752edd0b9b22cf88a'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
IDS = tuple(f'{n:03}' for n in range(24, 48))
spec = util.spec_from_file_location('pink_source_codec', ROOT / 'scripts/native-ui-format.py')
codec = util.module_from_spec(spec)
spec.loader.exec_module(codec)


def sha(content):
    return hashlib.sha256(content).hexdigest()


def ref(path, expected=None):
    value = {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}
    if expected is not None and value['sha256'] != expected:
        raise ValueError(f'Pink source input changed: {path}')
    return value


def save(path, content, check):
    if path.resolve() not in {(ROOT / 'docs/NATIVE_EMOTION_PINK_20261116.json').resolve(),
                              (ROOT / 'docs/NATIVE_EMOTION_PINK_20261116.md').resolve()} and not path.resolve().is_relative_to(HERE.resolve()):
        raise ValueError('Pink output escaped its isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT.parent:
            break
        if parent.exists() and (parent.is_symlink() or getattr(parent.stat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Pink output traverses a reparse point')
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Pink source replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def save_json(path, value, check):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode(), check)


def save_png(path, picture, check):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)


def board(rows, columns, pictures, filename, check):
    cell_width, cell_height = 200, 180
    picture = Image.new('RGB', (columns * cell_width, rows * cell_height), '#eee7d5')
    draw = ImageDraw.Draw(picture)
    for ordinal, (label, raster, metadata) in enumerate(pictures):
        x, y = ordinal % columns * cell_width, ordinal // columns * cell_height
        draw.rectangle((x, y, x + cell_width - 1, y + cell_height - 1), outline='#8fa99c')
        draw.text((x + 6, y + 5), label, fill='#244c3e')
        zoomed = raster.resize((raster.width * 5, raster.height * 5), Image.Resampling.NEAREST)
        picture.paste(zoomed, (x + (cell_width - zoomed.width) // 2, y + 43), zoomed)
        draw.text((x + 6, y + 157), f"{raster.width}x{raster.height} off{tuple(metadata['frameOffset'])}", fill='#244c3e')
    target = HERE / filename
    save_png(target, picture, check)
    return ref(target)


def source_only(check):
    ref(PLAN, PLAN_SHA)
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned archive differs')
    selected = {r['sourceId']: r for r in json.loads(PLAN.read_bytes())['resources'] if r['sourceId'] in IDS}
    items, unique, key_to_phase, all_pictures = [], [], {}, []
    with zipfile.ZipFile(ARCHIVE) as archive:
        for ident in IDS:
            plan = selected[ident]
            original = archive.read(PREFIX + plan['nativePath'])
            if sha(original) != plan['sourceSha256']:
                raise ValueError('Pink original source identity changed')
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            if not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']:
                raise ValueError('Pink source framing requires explicit handling')
            if metadata['declaredCanvas'] != plan['declaredCanvas'] or metadata['frameCount'] != plan['sourcePositions']:
                raise ValueError('Pink source declaration changed')
            frames = []
            for native, planned in zip(metadata['frames'], plan['frames'], strict=True):
                if native['empty'] or native['pixelMode'] != 3 or any(native[key] != planned[key]
                        for key in ('index', 'width', 'height', 'frameOffset', 'pixelMode')):
                    raise ValueError('Unexpected pink source geometry, mode or empty slot')
                raster = codec.decode_native_frame(original, native)
                pixels_sha = sha(raster.tobytes())
                if pixels_sha != planned['rgbaSha256']:
                    raise ValueError('Pink decoded source pixels differ from fixed planning evidence')
                png = HERE / 'source' / ident / f'{native["index"]:03}.png'
                save_png(png, raster, check)
                key = (raster.width, raster.height, pixels_sha)
                if key not in key_to_phase:
                    phase_id = f'P{len(unique) + 1:03}'
                    key_to_phase[key] = phase_id
                    unique.append({'phaseId': phase_id, 'representativeSourceId': ident,
                                   'representativeFrameIndex': native['index'], 'size': list(raster.size),
                                   'sourceRgbaSha256': pixels_sha, 'sourceRaster': ref(png),
                                   'sourcePositionUses': [], 'staticDescription': None})
                phase_id = key_to_phase[key]
                phase = next(phase for phase in unique if phase['phaseId'] == phase_id)
                phase['sourcePositionUses'].append({'sourceId': ident, 'frameIndex': native['index'],
                                                    'frameOffset': native['frameOffset']})
                frames.append({**ref(png), 'index': native['index'], 'phaseId': phase_id,
                               'width': native['width'], 'height': native['height'], 'frameOffset': native['frameOffset'],
                               'pixelMode': native['pixelMode'], 'empty': False, 'sourceRgbaSha256': pixels_sha})
                all_pictures.append((f'{ident} f{native["index"]} / {phase_id}', raster, native))
            items.append({'nativePath': plan['nativePath'], 'sourceId': ident, 'sourceSha256': sha(original),
                          'sourceLoose': True, 'sourcePacked': False, 'sourceArchiveMember': PREFIX + plan['nativePath'],
                          'metadata': metadata, 'frames': frames, 'descriptionFromPreviousStaticAudit': plan['staticDescription']})
    if (len(items), len(all_pictures), len(unique)) != (24, 83, 69):
        raise ValueError(f'Pink scope changed: {len(items)}/{len(all_pictures)}/{len(unique)}')
    contacts = []
    for part in range(2):
        chosen = [record for record in all_pictures if int(record[0].split()[0]) in range(24 + part * 12, 36 + part * 12)]
        contacts.append(board((len(chosen) + 5) // 6, 6, chosen, f'source-contact-all-positions-{part + 1}.png', check))
    job_contacts = []
    for part, (start, end, columns) in enumerate(((0, 24, 6), (24, 48, 6), (48, 69, 7))):
        pictures = []
        for phase in unique[start:end]:
            with Image.open(ROOT / phase['sourceRaster']['file']) as raster:
                raster = raster.convert('RGBA')
            use = phase['sourcePositionUses'][0]
            pictures.append((f'{phase["phaseId"]} / {use["sourceId"]} f{use["frameIndex"]}', raster, use))
        job_contacts.append(board((end - start + columns - 1) // columns, columns, pictures,
                                  f'source-contact-job-{part + 1}.png', check))
    contract = {'schemaVersion': 1, 'scope': 'Only normal024-047 original pink-face source pixels and all native positions',
                'sourceArchiveSha256': ARCHIVE_SHA, 'sourceArchive': ref(ARCHIVE), 'sourcePlan': ref(PLAN),
                'items': items, 'sourcePositions': 83, 'sourceDistinctRgbaClasses': 69,
                'uniquePhases': unique, 'allPositionContacts': contacts, 'jobContacts': job_contacts,
                'referenceOnly': True, 'notRuntimeArt': True, 'originalPixelsOrAlphaAllowedInOwnOutput': False,
                'sourceProgramsExecuted': False, 'sourceTimingVerified': False, 'nativeRuntimeVerified': False,
                'visualAccepted': False, 'newImageModelCalls': 0}
    save_json(HERE / 'source-contract.json', contract, check)
    print(json.dumps({'sourceResources': 24, 'sourcePositions': 83, 'sourceDistinctRgbaClasses': 69,
                      'sourceContactSheets': len(contacts) + len(job_contacts), 'sourceReplay': check,
                      'ownArtGenerated': False, 'nativeExported': False}))


def check_jobs():
    """Validate actual source identities behind the human-written exact prompts."""
    source = json.loads((HERE / 'source-contract.json').read_bytes())
    job_path = HERE / 'prompt-jobs.json'
    if not job_path.is_file():
        return
    jobs = json.loads(job_path.read_bytes())
    ref(ROOT / jobs['sourceContractAtPreparation']['file'], jobs['sourceContractAtPreparation']['sha256'])
    for key in ('identity', 'identityProvenance', 'phaseDescriptions'):
        ref(ROOT / jobs[key]['file'], jobs[key]['sha256'])
    expected = {phase['phaseId']: phase for phase in source['uniquePhases']}
    found = []
    for job in jobs['jobs']:
        ref(ROOT / job['prompt']['file'], job['prompt']['sha256'])
        for evidence in job['referenceRecords']:
            ref(ROOT / evidence['file'], evidence['sha256'])
        if job['columns'] * job['rows'] != job['distinctPhaseCount']:
            raise ValueError('Pink prompt grid has an extra or missing phase slot')
        if job['phaseIds'] != [phase['phaseId'] for phase in job['phaseDescriptions']]:
            raise ValueError('Pink prompt phase order differs')
        for phase in job['phaseDescriptions']:
            actual = expected[phase['phaseId']]
            if (phase['sourceRgbaSha256'], phase['representativeSourceId'], phase['representativeFrameIndex']) != (
                    actual['sourceRgbaSha256'], actual['representativeSourceId'], actual['representativeFrameIndex']):
                raise ValueError('Pink phase description is associated with different source pixels')
        found.extend(job['phaseIds'])
    if len(found) != 69 or set(found) != set(expected):
        raise ValueError('Pink prompt jobs do not cover the69 unique source raster classes exactly once')
    print(json.dumps({'exactPromptJobs': len(jobs['jobs']), 'verifiedDistinctSourcePhases': len(found),
                      'allPhaseAndReferenceHashesMatch': True, 'ownArtGeneratedByThisCheck': False}))


def gated_cells(check):
    jobs = json.loads((HERE / 'prompt-jobs.json').read_bytes())['jobs']
    override_path = HERE / 'ownership-overrides.json'
    overrides = json.loads(override_path.read_bytes()) if override_path.is_file() else {}
    loaded, audits = [], []
    for job in jobs:
        master_path = ROOT / job['expectedCopiedMasterFile']
        generation_path = ROOT / job['expectedGenerationRecordFile']
        generation = json.loads(generation_path.read_bytes())
        master = ref(master_path, generation['sha256'])
        if generation['file'] != master['file']:
            raise ValueError('Pink returned mother filename differs from its generation record')
        with Image.open(master_path) as image:
            if image.mode != 'RGBA' or image.getchannel('A').getextrema()[0] != 0:
                raise ValueError('Pink mother must have genuine unchanged RGBA transparency')
            if generation['nativeSize'] != list(image.size):
                raise ValueError('Pink mother dimensions differ from actual generation metadata')
            columns, rows = job['columns'], job['rows']
            declared = overrides.get(job['jobId'], {})
            cuts_y = declared.get('cutsY', [n * image.height // rows for n in range(rows + 1)])
            default_x = [n * image.width // columns for n in range(columns + 1)]
            row_cuts = {row: declared.get('rowCutsX', {}).get(str(row), declared.get('cutsX', default_x)) for row in range(rows)}
            if len(cuts_y) != rows + 1 or cuts_y[0] != 0 or cuts_y[-1] != image.height or any(a >= b for a, b in zip(cuts_y, cuts_y[1:])):
                raise ValueError('Invalid explicit pink row ownership cuts')
            for cuts in row_cuts.values():
                if len(cuts) != columns + 1 or cuts[0] != 0 or cuts[-1] != image.width or any(a >= b for a, b in zip(cuts, cuts[1:])):
                    raise ValueError('Invalid explicit pink column ownership cuts')
            alpha = image.getchannel('A')
            nominal_warnings = []
            nominal_y = [n * image.height // rows for n in range(rows + 1)]
            for axis, boundaries in (('x', default_x), ('y', nominal_y)):
                for boundary in boundaries:
                    rect = ([max(0, boundary - 1), 0, min(image.width, boundary + 2), image.height]
                            if axis == 'x' else [0, max(0, boundary - 1), image.width, min(image.height, boundary + 2)])
                    band = alpha.crop(rect)
                    visible = sum(band.histogram()[8:])
                    if visible:
                        nominal_warnings.append({'id': 'nominal-grid-gutter-contains-visible-alpha', 'axis': axis,
                                                 'boundary': boundary, 'rectLTRB': rect, 'maximumAlpha': band.getextrema()[1],
                                                 'visibleThreshold': 8, 'visiblePixels': visible,
                                                 'resolution': 'Explicit actual ownership cuts audited independently; raw mother pixels unchanged.'})
            gutters = []
            for boundary in cuts_y:
                rect = [0, max(0, boundary - 1), image.width, min(image.height, boundary + 2)]
                band = alpha.crop(rect)
                count = sum(band.histogram()[8:])
                gutters.append({'axis': 'y', 'boundary': boundary, 'rectLTRB': rect,
                                'maximumAlpha': band.getextrema()[1], 'visibleThreshold': 8, 'visiblePixels': count})
            for row, cuts in row_cuts.items():
                for boundary in cuts:
                    rect = [max(0, boundary - 1), cuts_y[row], min(image.width, boundary + 2), cuts_y[row + 1]]
                    band = alpha.crop(rect)
                    count = sum(band.histogram()[8:])
                    gutters.append({'axis': 'x', 'row': row, 'boundary': boundary, 'rectLTRB': rect,
                                    'maximumAlpha': band.getextrema()[1], 'visibleThreshold': 8, 'visiblePixels': count})
            failed = [g for g in gutters if g['visiblePixels']]
            if failed:
                raise ValueError(f"{job['jobId']}: visible pink art crosses an ownership gutter: {failed}")
            for slot, phase in enumerate(job['phaseIds']):
                row, column = divmod(slot, columns)
                cuts = row_cuts[row]
                rect = [cuts[column], cuts_y[row], cuts[column + 1], cuts_y[row + 1]]
                cell = image.crop(rect)
                bounds = cell.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
                if bounds is None:
                    raise ValueError('A required pink painted phase is empty')
                margins = [bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]]
                if min(margins) < 4:
                    raise ValueError('Pink visible subject is too close to a cell ownership edge')
                loaded.append((phase, cell.copy(), master, ref(generation_path), rect,
                               {'minimumVisibleAlpha8MarginPx': min(margins), 'requestedMinimumMarginPx': 24,
                                'requested24pxMarginAchieved': min(margins) >= 24}))
            audits.append({'jobId': job['jobId'], 'master': master, 'generationRecord': ref(generation_path),
                           'actualMasterSize': list(image.size), 'grid': [columns, rows],
                           'ownershipCutsY': cuts_y, 'rowOwnershipCutsX': {str(row): cuts for row, cuts in row_cuts.items()},
                           'nominalEqualCutsX': default_x, 'nominalEqualCutsY': nominal_y,
                           'nominalGutterWarnings': nominal_warnings,
                           'gutterChecks': gutters, 'allVisibleOwnershipGuttersPassed': True,
                           'originalRawPixelsEdited': False, 'largestComponentSelection': False,
                           'actualModel': generation.get('actualModel'), 'actualQuality': generation.get('actualQuality'),
                           'reportedGenerationCount': generation.get('generationCount'),
                           'visualAccepted': False, 'nativeRuntimeVerified': False})
    if len(loaded) != 69:
        raise ValueError('Pink selected mothers do not have all69 independent source phase slots')
    if len({(cell.size, sha(cell.tobytes())) for _, cell, *_ in loaded}) != 69:
        raise ValueError('Different source phases have duplicate own painted cells')
    cells, origins = {}, {}
    for phase, cell, master, generation, rect, margins in loaded:
        path = HERE / 'painted-cells' / f'{phase}.png'
        save_png(path, cell, check)
        origin = {**ref(path), 'phaseId': phase, 'master': master, 'generationRecord': generation,
                  'operation': {'type': 'complete transparent ownership cell from actual pink mother',
                                'sourceRectLTRB': rect, 'allComponentsRetained': True, 'pixelsEdited': False,
                                'largestComponentSelection': False, 'resampled': False, 'newModelGeneration': False},
                  'margins': margins, 'visualAccepted': False, 'nativeRuntimeVerified': False}
        sidecar = Path(str(path) + '.provenance.json')
        save_json(sidecar, origin, check)
        cells[phase] = cell
        origins[phase] = {**origin, 'provenance': ref(sidecar)}
    gate_path = HERE / 'master-grid-audit.json'
    save_json(gate_path, {'schemaVersion': 1, 'items': audits, 'independentPaintedPhases': 69,
                         'allVisibleOwnershipGuttersPassed': True, 'originalRawMastersRetained': True,
                         'completeRgbaCellsRetained': True, 'largestComponentSelection': False,
                         'ownershipOverrides': ref(override_path) if override_path.is_file() else None,
                         'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    return cells, origins, ref(gate_path)


def register_family(source, cells):
    """One scale/placement for all independently painted phases of one source face."""
    unique = []
    first = {}
    for frame in source['frames']:
        if frame['phaseId'] not in first:
            first[frame['phaseId']] = frame['index']
            unique.append(frame)
    canvas = (max(cells[f['phaseId']].width for f in unique), max(cells[f['phaseId']].height for f in unique))
    normalized, windows, ideals = {}, {}, {}
    for frame in unique:
        index = frame['index']; cell = cells[frame['phaseId']]
        padded = Image.new('RGBA', canvas)
        padded.alpha_composite(cell, ((canvas[0] - cell.width) // 2, (canvas[1] - cell.height) // 2))
        normalized[index] = padded
        bounds = padded.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
        x, y = frame['frameOffset']
        windows[index] = (x, y, x + frame['width'], y + frame['height'])
        ideals[index] = min(frame['width'] / (bounds[2] - bounds[0]), frame['height'] / (bounds[3] - bounds[1]))
    first_scale = ideals[unique[0]['index']]
    scale = min(ideals.values())
    for attempt in range(200):
        extent = tuple(max(1, math.ceil(value * scale)) for value in canvas)
        transformed, bounds_by_index = {}, {}
        for index, cell in normalized.items():
            picture = cell.convert('RGBa').transform(extent, Image.Transform.AFFINE,
                    (1 / scale, 0, 0, 0, 1 / scale, 0), Image.Resampling.BICUBIC).convert('RGBA')
            bounds = picture.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
            if bounds is None:
                raise ValueError('Pink common registration lost a visible phase')
            transformed[index], bounds_by_index[index] = picture, bounds
        x_min = max(windows[index][0] - bounds[0] for index, bounds in bounds_by_index.items())
        x_max = min(windows[index][2] - bounds[2] for index, bounds in bounds_by_index.items())
        y_min = max(windows[index][1] - bounds[1] for index, bounds in bounds_by_index.items())
        y_max = min(windows[index][3] - bounds[3] for index, bounds in bounds_by_index.items())
        if x_min <= x_max and y_min <= y_max:
            break
        scale *= 0.98
    else:
        raise ValueError('No pink common registration retains every visible phase in its original native window')
    if scale / first_scale < 0.60:
        raise ValueError('Pink registration would shrink the face below60% of its first-phase fit; repaint placement')
    position = ((x_min + x_max) // 2, (y_min + y_max) // 2)
    pictures, operations = {}, {}
    for frame in unique:
        index = frame['index']; picture = transformed[index]; window = windows[index]
        alpha = picture.getchannel('A'); visible_clipped = low_clipped = 0
        for y in range(picture.height):
            for x in range(picture.width):
                if not (window[0] <= x + position[0] < window[2] and window[1] <= y + position[1] < window[3]):
                    value = alpha.getpixel((x, y))
                    visible_clipped += value >= 8; low_clipped += 0 < value < 8
        if visible_clipped:
            raise ValueError('Pink native window would clip visible own paint')
        crop = tuple(window[n] - position[n % 2] for n in range(4))
        pictures[index] = picture.crop(crop)
        operations[index] = {'type': 'whole RGBA phase cell, one family scale and raw-window registration',
                             'uniformScale': scale, 'sharedPlacement': list(position), 'commonCellCanvas': list(canvas),
                             'sourceRawWindowLTRB': list(window), 'nativeCropInTransformedCell': list(crop),
                             'visibleAlpha8PixelsClipped': 0, 'lowAlpha1To7PixelsClipped': low_clipped,
                             'allOriginalRgbaCellPixelsRetainedSeparately': True,
                             'largestComponentSelection': False, 'sourceAlphaReused': False,
                             'sourcePixelsReused': False, 'newModelGeneration': False}
    for frame in source['frames']:
        representative = first[frame['phaseId']]
        if representative != frame['index']:
            pictures[frame['index']] = pictures[representative].copy()
            operations[frame['index']] = {'type': 'exact own-raster reuse for identical source RGBA class',
                                          'sameOwnRasterAsFrame': representative, 'sourcePhaseId': frame['phaseId'],
                                          'originalRawOffsetRetained': frame['frameOffset'], 'newModelGeneration': False}
    return pictures, operations, {'sourceId': source['sourceId'], 'uniformScale': scale,
                                  'sharedScaleToFirstFitRatio': scale / first_scale, 'scaleReductionAttempts': attempt,
                                  'sharedPlacement': list(position), 'independentPhases': [f['phaseId'] for f in unique],
                                  'visibleAlpha8PixelsClipped': 0, 'visualAccepted': False,
                                  'nativeRuntimeVerified': False, 'originalTimingVerified': False}


def nonpixel_equal(original, output, frames):
    cursor = 0
    for frame in frames:
        if frame['empty']:
            continue
        start = frame['pixelDataOffset']
        if original[cursor:start] != output[cursor:start]:
            raise ValueError('Pink nonpixel native declaration or offset changed')
        cursor = start + frame['pixelByteLength']
    if len(original) != len(output) or original[cursor:] != output[cursor:]:
        raise ValueError('Pink native suffix or container extent changed')


def paint_evidence(origins):
    """Verify selected paint, real generation inputs/results and identity ancestry."""
    found, expanded = {}, set()
    expand_keys = {'generationRecord', 'provenance', 'identityProvenance', 'submission',
                   'returnedMetadata', 'returnedMetadataRecord'}

    def visit(node, key=None):
        if isinstance(node, dict):
            filename = node.get('file')
            if isinstance(filename, str) and isinstance(node.get('sha256'), str) and filename.startswith(('assets/', 'references/', 'docs/', 'scripts/', 'config/')):
                path = (ROOT / filename).resolve(strict=True)
                if not path.is_relative_to(ROOT):
                    raise ValueError('Pink evidence file escaped project')
                record = ref(path, node['sha256'])
                previous = found.setdefault(record['file'], record)
                if previous != record:
                    raise ValueError('Conflicting pink paint provenance hash')
                if path.suffix == '.json' and key in expand_keys and record['file'] not in expanded:
                    expanded.add(record['file'])
                    visit(json.loads(path.read_bytes()))
            for name, value in node.items():
                if name != 'file':
                    visit(value, name)
        elif isinstance(node, list):
            for value in node:
                visit(value, key)
    visit(list(origins.values()))
    jobs = json.loads((HERE / 'prompt-jobs.json').read_bytes())
    visit({'identityProvenance': jobs['identityProvenance'], 'plannedReferences': [job['referenceRecords'] for job in jobs['jobs']]})
    return [found[key] for key in sorted(found)]


def native_contacts(items, check):
    result = []
    for part in range(2):
        selected = [item for item in items if int(item['sourceId']) in range(24 + 12 * part, 36 + 12 * part)]
        board_image = Image.new('RGB', (1600, len(selected) * 240), '#eee7d5')
        draw = ImageDraw.Draw(board_image)
        for row, item in enumerate(selected):
            y = row * 240
            draw.rectangle((0, y + 120, 1599, y + 239), fill='#173e36')
            for dy, ink in ((0, '#244c3e'), (120, '#fff4df')):
                draw.text((6, y + dy + 4), f"{item['sourceId']} / all original positions /1x and3x / runtime and visual pending", fill=ink)
                for frame in item['frames']:
                    x = frame['index'] * 175 + 8
                    with Image.open(ROOT / frame['file']) as raster:
                        draw.text((x, y + dy + 23), f"f{frame['index']} off{tuple(frame['frameOffset'])}", fill=ink)
                        board_image.paste(raster, (x + 2, y + dy + 52), raster)
                        zoom = raster.resize((raster.width * 3, raster.height * 3), Image.Resampling.NEAREST)
                        board_image.paste(zoom, (x + 40, y + dy + 45), zoom)
        target = HERE / f'contact-native-light-dark-{part + 1}.png'
        save_png(target, board_image, check)
        result.append(ref(target))
    return result


def export_native(check):
    source_only(True)
    check_jobs()
    source_path = HERE / 'source-contract.json'
    source = json.loads(source_path.read_bytes())
    cells, origins, grid_audit = gated_cells(check)
    evidence = paint_evidence(origins)
    prepared, registrations = [], []
    with zipfile.ZipFile(ARCHIVE) as archive:
        for item in source['items']:
            original = archive.read(item['sourceArchiveMember'])
            if sha(original) != item['sourceSha256']:
                raise ValueError('Pink original native source hash differs')
            replacements, operations, registration = register_family(item, cells)
            output, _, decoded = codec.replace_frames(original, replacements)
            nonpixel_equal(original, output, item['metadata']['frames'])
            if output == original or zlib.decompress(zlib.compress(output)) != output:
                raise ValueError('Pink own replacement identity or compression roundtrip invalid')
            if len(decoded) != len(item['frames']):
                raise ValueError('Pink native frame count changed')
            original_to_own = {}
            for native, raster in decoded:
                frame = item['frames'][native['index']]
                if (native['width'], native['height'], native['frameOffset'], native['pixelMode']) != (
                        frame['width'], frame['height'], frame['frameOffset'], frame['pixelMode']):
                    raise ValueError('Pink native frame geometry changed')
                identity = (raster.width, raster.height, sha(raster.tobytes()))
                previous = original_to_own.setdefault(frame['phaseId'], identity)
                if previous != identity:
                    raise ValueError('Identical original pink raster class has different own native pixels')
            prepared.append((item, output, decoded, operations))
            registrations.append(registration)
    distinct_native = {(native['width'], native['height'], sha(raster.tobytes()))
                       for _, _, decoded, _ in prepared for native, raster in decoded}
    if len(distinct_native) != 69:
        raise ValueError(f'Distinct pink source phases collapsed after native quantization: {len(distinct_native)}/69')
    items = []
    for item, output, decoded, operations in prepared:
        patch = HERE / 'patch' / item['nativePath']
        save(patch, output, check)
        frames, cache = [], {}
        for native, raster in decoded:
            source_frame = item['frames'][native['index']]
            phase_id = source_frame['phaseId']
            if phase_id not in cache:
                path = HERE / 'decoded' / item['sourceId'] / f'{native["index"]:03}.png'
                save_png(path, raster, check)
                cache[phase_id] = (ref(path), native['index'])
            png, representative = cache[phase_id]
            frames.append({**png, 'index': native['index'], 'sourceFrameIndex': native['index'], 'phaseId': phase_id,
                           'empty': False, 'width': native['width'], 'height': native['height'],
                           'pixelMode': native['pixelMode'], 'frameOffset': native['frameOffset'],
                           'decodedRgbaSha256': sha(raster.tobytes()), 'alphaExtrema': list(raster.getchannel('A').getextrema()),
                           'nativeRasterAliasOfSourceFrameIndex': representative if representative != native['index'] else None,
                           'derivedFrom': origins[phase_id], 'operation': operations[native['index']],
                           'sourceFrameDurationMs': None})
        items.append({**ref(patch), 'nativePath': item['nativePath'], 'sourceId': item['sourceId'],
                      'sourceSha256': item['sourceSha256'], 'sourcePacked': False, 'sourceLoose': True,
                      'frames': frames, 'registration': registrations[len(items)],
                      'sourceFrameOrderPreserved': True, 'sourceRepeatClassesPreserved': True,
                      'sourceAlphaReused': False, 'sourcePixelsReused': False,
                      'nonpixelSourceBytesPreserved': True, 'nativeEncodedRoundTripVerified': True,
                      'packageCompressionRoundTripVerified': True, 'technicalFormatVerified': True,
                      'sourceFrameDurationMs': None, 'nativeTimingVerified': False,
                      'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    registration_path = HERE / 'registration-audit.json'
    save_json(registration_path, {'schemaVersion': 1, 'items': registrations, 'oneUniformScalePerFamily': True,
                                  'visibleAlpha8PixelsClipped': 0,
                                  'lowAlpha1To7PixelsClipped': sum(f['operation'].get('lowAlpha1To7PixelsClipped', 0) for r in items for f in r['frames']),
                                  'originalRawMastersAndCompleteCellsRetained': True,
                                  'originalTimingVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    manifest = {'schemaVersion': 1, 'scope': 'Normal024-047 independently painted Daoist pink-face native emotes',
                'sourceContract': ref(source_path), 'items': items, 'sourceResources': 24,
                'sourceFramePositions': 83, 'decodedNonemptyPositions': 83,
                'distinctSourceRgbaClasses': 69, 'distinctOwnNativeRgbaClasses': len(distinct_native),
                'identity': json.loads((HERE / 'prompt-jobs.json').read_bytes())['identity'],
                'masterGridAudit': grid_audit, 'registrationAudit': ref(registration_path),
                'promptJobs': ref(HERE / 'prompt-jobs.json'), 'previews': native_contacts(items, check),
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/native-ui-format.py')],
                'pillowVersion': PILLOW_VERSION, 'newModelGeneration': False, 'nativeBuildInvokesImageModel': False,
                'verifiedPaintEvidenceFiles': evidence, 'verifiedPaintEvidenceFileCount': len(evidence),
                'selectedUpstreamMotherCount': 3, 'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'nonpixelSourceBytesPreserved': True, 'sourceFrameOrderPreserved': True, 'sourceRepeatClassesPreserved': True,
                'sourceFrameDurationMs': None, 'nativeTimingVerified': False,
                'nativeRuntimeVerified': False, 'visualAccepted': False, 'installedToClient': False,
                'providedClientMutated': False, 'allUiArtComplete': False, 'fullGameArtComplete': False}
    margin_warnings = [{'id': 'requested-24px-cell-margin-not-achieved', 'phaseId': phase,
                       'file': record['file'], 'value': record['margins']['minimumVisibleAlpha8MarginPx'],
                       'requestedThreshold': 24, 'structuralMinimumThreshold': 4, 'visualAccepted': False}
                      for phase, record in origins.items() if not record['margins']['requested24pxMarginAchieved']]
    manifest['requestedCellMarginWarnings'] = margin_warnings
    semantic_notes = [
        {'sourceId': '027', 'sourcePositions': [1, 5], 'phaseIds': ['P008', 'P010'],
         'observation': 'The two left-looking pupil positions have a subtle difference in the new raw/native artwork; user confirmation of the intended gaze displacement remains pending.',
         'numericalAcceptanceThreshold': None, 'status': 'pending-user-visual-review'},
        {'sourceId': '037', 'sourcePositions': [0, 1], 'phaseIds': ['P043', 'P044'],
         'observation': 'The original left/right squeezed-face shift is weak in the newly painted pair at native1x; no automatic semantic acceptance follows from distinct raster hashes.',
         'numericalAcceptanceThreshold': None, 'status': 'pending-user-visual-review'}]
    manifest['staticSemanticReviewNotes'] = semantic_notes
    save_json(HERE / 'manifest.json', manifest, check)
    jobs = json.loads((HERE / 'prompt-jobs.json').read_bytes())
    generation_records = {}
    for job in jobs['jobs']:
        path = ROOT / job['expectedGenerationRecordFile']
        generation_records[path.relative_to(ROOT).as_posix()] = json.loads(path.read_bytes()).get('generationCount')
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'manifest': ref(HERE / 'manifest.json'),
              'sourceContract': ref(source_path), 'promptJobs': ref(HERE / 'prompt-jobs.json'),
              'phaseDescriptions': ref(HERE / 'phase-descriptions.json'), 'builder': ref(Path(__file__).resolve()),
              'sourceResources': 24, 'sourcePositions': 83, 'distinctSourceRgbaClasses': 69,
              'distinctOwnNativeRgbaClasses': len(distinct_native), 'selectedMasterAtlases': 3,
              'generationRecords': generation_records,
              'reportedPhaseModelCallCount': sum(generation_records.values()) if all(isinstance(v, int) for v in generation_records.values()) else None,
              'modelCallsPerformedByNativeConverter': 0, 'newPhaseArtGenerated': True, 'nativeExported': True,
              'sourceOnlyReplayPassed': True, 'allPhaseAndReferenceHashesMatch': True,
              'masterGridAudit': grid_audit, 'registrationAudit': ref(registration_path),
              'requestedCellMarginWarnings': margin_warnings, 'previews': manifest['previews'],
              'verifiedPaintEvidenceFileCount': len(evidence),
              'staticSemanticReviewNotes': semantic_notes,
              'originalRawMastersAndCompleteCellsRetained': True, 'allVisibleAlpha8ClipCounts': 0,
              'sourceAlphaReused': False, 'sourcePixelsReused': False,
              'sourceProgramsExecuted': False, 'providedClientMutated': False, 'installedToClient': False,
              'originalTimingVerified': False, 'originalMountsVerified': False, 'nativeRuntimeVerified': False,
              'visualAccepted': False, 'allUiArtComplete': False, 'mobileFullArtComplete': False, 'fullGameArtComplete': False}
    save_json(ROOT / 'docs/NATIVE_EMOTION_PINK_20261116.json', report, check)
    text = '\n'.join(['# 桃玉小团灵原生表情候选', '',
        '2026-11-16。normal024–047已完成24份原生资源、83个原位置、69种独立自有原生RGBA类。对应三张真实相位母图，所有原始图与完整69份RGBA分格保留。转换器没有调用图像模型、安装客户端或修改其他批次。', '',
        '[机器记录](NATIVE_EMOTION_PINK_20261116.json) · [清单](../assets/native-client-ui/emotion-pink-v1/manifest.json) · [024–035全部原位](../assets/native-client-ui/emotion-pink-v1/contact-native-light-dark-1.png) · [036–047全部原位](../assets/native-client-ui/emotion-pink-v1/contact-native-light-dark-2.png)', '',
        '每个原编号的相位共用一个缩放及位置，在原始raw-offset窗口中登记。83位的原尺寸、偏移、模式、顺序与14个重复位置保留；只因原RGBA完全相同才复用。原非像素字节逐段一致，不使用原RGB／Alpha蒙皮，不以静态脸填缺位。', '',
        '实际母图尺寸及3像素透明沟槽逐项检查，Alpha≥8的所有组件均保留，未只取最大连通块。原生窗口裁切的可见Alpha≥8为0，Alpha1–7尾部裁切数在注册审计明列；低透明尾部也保留于原母图与完整分格。名义格线有侵入时的原值、阈值与显式归属切线分别记录，不把请求留白不足隐藏为通过。', '',
        '[母图格边及原始警告](../assets/native-client-ui/emotion-pink-v1/master-grid-audit.json) · [注册与尾部裁切](../assets/native-client-ui/emotion-pink-v1/registration-audit.json)', '',
        '请求24像素留白的不足项：' if margin_warnings else '所有分格均达到所记录的24像素可见边距请求。', '',
        *[f"- `{r['id']}`：{r['phaseId']}／`{r['file']}`，实值{r['value']}px，请求阈值24px，完整主体最低门槛4px。" for r in margin_warnings], '',
        '源046的旧“红帽／绿帽”标签按放大图更正为红绿变色火眼；032线形细臂及045具体手指名称没有运行语义证明。新画面含眼口、亲吻心、泪、叹息白气、细臂／手势等变化，仍待用户逐图确认；技术格边和注册不能替代人审。', '',
        '静态可见的待确认项：027原位1／5的两种左视差距，以及037原位0／1的左右挤脸偏移，在新稿原生1倍下较弱；这些没有数值通过阈值，未因为69份RGBA哈希不同而记为语义验收通过。', '',
        '原时序、FPS、循环、挂点和运行分支均未知，未新增帧率声明。member及其他表情族另做，全部UI、整款美术、手游与用户视觉验收继续保持false。', '',
        '重放：使用带Pillow的Python运行 `python -B scripts/build-native-emotion-pink.py --check`，不写文件。', ''])
    save(ROOT / 'docs/NATIVE_EMOTION_PINK_20261116.md', text.encode(), check)
    save(HERE / 'README.md', ('# 桃玉小团灵原生表情候选\n\nnormal024–047：24资源／83原位置／69独立自有原生RGBA类。原始三母图、全分格、原始警告及来源保留；用户视觉、原时序及运行未通过。\n\n[交付范围](../../../docs/NATIVE_EMOTION_PINK_20261116.md) · [清单](manifest.json) · [母图检查](master-grid-audit.json) · [预览](contact-native-light-dark-1.png)\n').encode(), check)
    print(json.dumps({'nativeResources': 24, 'nativePositions': 83, 'independentOwnNativeRasters': len(distinct_native),
                      'sourceRepeatClassesPreserved': True, 'visibleAlpha8PixelsClipped': 0,
                      'pixelReplay': check, 'installed': False}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-only', action='store_true')
    parser.add_argument('--check-source', action='store_true')
    parser.add_argument('--gate-only', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.source_only or args.check_source:
        source_only(args.check_source)
        check_jobs()
    elif args.gate_only:
        check_jobs()
        gated_cells(args.check)
    else:
        export_native(args.check)
