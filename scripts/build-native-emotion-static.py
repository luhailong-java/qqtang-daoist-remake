"""Prepare and export 25 distinct single-position original Daoist chat symbols.

The source archive is read only as image data. The host image tool supplies the
new master; this converter never invokes a model or executes original code.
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
HERE = ROOT / 'assets/native-client-ui/emotion-static-v1'
PLAN = ROOT / 'docs/NATIVE_EMOTION_PLAN_20261114.json'
PLAN_SHA = '41801873f00ee4169779d68f8f4211ffa478e46d36252b5752edd0b9b22cf88a'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
IDS = ('084', '085', '098', '100', '102',
       '103', '106', '109', '110', '112',
       '113', '116', '117', '118', '119',
       '121', '122', '123', '135', '136',
       '137', '138', '139', '140', '141')
MASTER_SHA = '5c5dd61a450d2685a8e78362e8bd2ad15e3e1c3fa04c4e997c9cdf6f56b7690c'
NAMES = ('face bomb', 'skull', 'tilted yen-shaped glyph', 'stemmed goblet', 'lightning bolt',
         'plain bomb', 'music note', 'rice and chopsticks', 'medicine capsule', 'drooping rose',
         'lips', 'flexed biceps', 'ribbon gift box', 'telephone handset', 'round clock',
         'television', 'smiling sun', 'crescent moon', 'slender brown drink bottle', 'drink can',
         'watermelon slice', 'rain cloud', 'sun behind cloud', 'whole snowman', 'single star')
spec = util.spec_from_file_location('native_emotion_symbols_base', ROOT / 'scripts/build-native-emotion-symbols.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
codec = base.codec


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path, expected=None):
    return base.ref(path, expected)


def save(path, data, check):
    destination = path.resolve()
    allowed = (HERE.resolve(), (ROOT / 'docs').resolve())
    if not any(destination.is_relative_to(folder) for folder in allowed):
        raise ValueError('Output escapes this batch or its own documentation')
    if destination.is_relative_to(allowed[1]) and destination.name not in {
            'NATIVE_EMOTION_STATIC_20261115.md', 'NATIVE_EMOTION_STATIC_20261115.json'}:
        raise ValueError('Unrelated documentation destination')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        if parent.exists() and (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()):
            raise ValueError('Output traverses a link or junction')
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, data, check):
    save(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def save_png(path, image, check):
    stream = io.BytesIO()
    image.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        if (actual.mode, actual.size, actual.tobytes()) != (image.mode, image.size, image.tobytes()):
            raise ValueError('PNG pixel replay differs')


def source_records():
    ref(PLAN, PLAN_SHA)
    plan = json.loads(PLAN.read_bytes())
    records = {item['sourceId']: item for item in plan['resources'] if item['sourceId'] in IDS}
    if set(records) != set(IDS) or plan['sourceArchive']['sha256'] != ARCHIVE_SHA:
        raise ValueError('Pinned source planning scope changed')
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned original archive changed')
    result, rasters, originals = [], {}, {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for slot, symbol in enumerate(IDS):
            planned = records[symbol]
            member = PREFIX + planned['nativePath']
            original = archive.read(member)
            if sha(original) != planned['sourceSha256']:
                raise ValueError('Source IMG identity differs from pinned planning record')
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                    or metadata['frameCount'] != 1 or len(metadata['frames']) != 1
                    or planned['sourcePositions'] != 1
                    or metadata['declaredCanvas'] != planned['declaredCanvas']):
                raise ValueError('Single-position strict DIMG precondition failed')
            native = metadata['frames'][0]
            frame = planned['frames'][0]
            if (native['index'], native['empty'], native['pixelMode'], native['width'],
                    native['height'], native['frameOffset']) != (
                    0, False, 3, frame['width'], frame['height'], frame['frameOffset']):
                raise ValueError('Original index, mode, extent or frame offset changed')
            start = native['pixelDataOffset']
            pixels = codec.reader.decode_frame_pixels(original[start:start + native['pixelByteLength']],
                                                      native['pixelMode'], native['width'], native['height'])
            if sha(pixels) != frame['rgbaSha256']:
                raise ValueError('Original decoded pixels differ from source plan')
            rasters[symbol] = Image.frombytes('RGBA', (native['width'], native['height']), pixels)
            originals[symbol] = original
            result.append({'sourceId': symbol, 'slotIndex': slot, 'slotRow': slot // 5,
                           'slotColumn': slot % 5, 'visibleStructureDescription': NAMES[slot],
                           'nativePath': planned['nativePath'], 'sourceSha256': sha(original),
                           'sourceArchiveMember': member, 'sourceLoose': True, 'sourcePacked': False,
                           'metadata': metadata, 'sourcePlanningRecord': planned,
                           'nativeRuntimeVerified': False, 'nativeTimingVerified': False})
    return result, rasters, originals


def source_contact(sources, rasters, check):
    cell = 250
    image = Image.new('RGB', (cell * 5, cell * 5), '#eee6d4')
    draw = ImageDraw.Draw(image)
    for record in sources:
        x, y = record['slotColumn'] * cell, record['slotRow'] * cell
        symbol = record['sourceId']
        frame = record['metadata']['frames'][0]
        draw.rectangle((x, y, x + cell - 1, y + cell - 1), outline='#8caa9c', width=2)
        draw.text((x + 10, y + 10), f"slot {record['slotIndex'] + 1:02} / source {symbol}", fill='#244e40')
        draw.text((x + 10, y + 30), record['visibleStructureDescription'], fill='#244e40')
        picture = rasters[symbol]
        factor = min(8, 160 // max(picture.size))
        enlarged = picture.resize((picture.width * factor, picture.height * factor), Image.Resampling.NEAREST)
        image.paste(enlarged, (x + (cell - enlarged.width) // 2, y + 62), enlarged)
        draw.text((x + 10, y + 224), f"{picture.width}x{picture.height} offset={frame['frameOffset']}", fill='#244e40')
    path = HERE / 'source-contact.png'
    save_png(path, image, check)
    save_json(Path(str(path) + '.source.json'), {
        'schemaVersion': 1, **ref(path), 'referenceOnly': True, 'notRuntimeArt': True,
        'scope': '25 original single-position symbol structures in fixed row-major 5x5 slots',
        'operation': 'Original decoded RGBA, integer nearest-neighbor enlargement, labelled contact board',
        'sourceArchiveSha256': ARCHIVE_SHA, 'sourcePlan': ref(PLAN), 'sourceIds': list(IDS),
        'items': [{'sourceId': record['sourceId'], 'sourceArchiveMember': record['sourceArchiveMember'],
                   'sourceSha256': record['sourceSha256'], 'sourceDecodedRgbaSha256':
                       record['sourcePlanningRecord']['frames'][0]['rgbaSha256'],
                   'slotIndex': record['slotIndex'], 'sourceFrame': record['metadata']['frames'][0]}
                  for record in sources],
        'sourceCodeExecuted': False, 'sourceTimingVerified': False, 'visualAccepted': False}, check)
    return ref(path)


def source_contract(sources, contact_record, check):
    path = HERE / 'source-contract.json'
    save_json(path, {'schemaVersion': 1, 'scope': '25 exact original single-position loose chat symbols',
                     'sourceArchiveSha256': ARCHIVE_SHA, 'sourceArchive': ref(ARCHIVE),
                     'sourcePlan': ref(PLAN), 'sourceContact': contact_record, 'sourceIds': list(IDS),
                     'items': sources, 'sourceTimingVerified': False, 'nativeRuntimeVerified': False,
                     'sourceArchiveExecuted': False, 'providedClientMutated': False,
                     'visualAccepted': False}, check)
    return ref(path)


def master_cells(check):
    master_path = HERE / 'mother-symbols-v1.png'
    generation_path = Path(str(master_path) + '.generation.json')
    generation = json.loads(generation_path.read_bytes())
    if generation.get('file') != master_path.relative_to(ROOT).as_posix():
        raise ValueError('Generation record must identify the actual unchanged master')
    master = ref(master_path, MASTER_SHA)
    if generation['sha256'] != MASTER_SHA:
        raise ValueError('Reviewed master identity changed')
    generated = ref(generation_path)
    verified = base.evidence({'generationRecord': generated, 'actualPrompt': generation.get('prompt')})
    with Image.open(master_path) as image:
        if image.mode != 'RGBA' or min(image.size) < 1000 or image.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Master must retain its actual RGBA pixels and transparent exterior')
        if generation.get('nativeSize', list(image.size)) != list(image.size):
            raise ValueError('Generation record dimensions differ from actual returned master')
        nominal_x = [image.width * index // 5 for index in range(6)]
        nominal_y = [image.height * index // 5 for index in range(6)]
        if image.size != (1254, 1254):
            raise ValueError('Explicitly reviewed ownership cuts only apply to the pinned 1254-square master')
        cuts_x = nominal_x
        cuts_y = [0, 253, 501, 752, 1003, 1254]
        # Every grid divider and the outer image edge must have a visible-alpha
        # gutter. Do not recover a failed grid by choosing a largest component:
        # rain drops, straw, handset wire, chopsticks and fuse are part of the art.
        alpha = image.getchannel('A')
        nominal_rect = (0, nominal_y[1] - 1, image.width, nominal_y[1] + 2)
        nominal_pixels = [{'x': x, 'y': y, 'rgba': list(image.getpixel((x, y)))}
                          for y in range(nominal_y[1] - 1, nominal_y[1] + 2)
                          for x in range(image.width) if alpha.getpixel((x, y)) >= 8]
        if len(nominal_pixels) != 10 or any(point['y'] != 249 or not 133 <= point['x'] <= 142
                                          for point in nominal_pixels):
            raise ValueError('Reviewed nominal divider exception changed')
        gutters = []
        for axis, cuts in (('x', cuts_x), ('y', cuts_y)):
            extent = image.width if axis == 'x' else image.height
            for boundary in cuts:
                low, high = max(0, boundary - 1), min(extent, boundary + 2)
                rect = (low, 0, high, image.height) if axis == 'x' else (0, low, image.width, high)
                maximum = alpha.crop(rect).getextrema()[1]
                gutters.append({'axis': axis, 'boundary': boundary, 'rectLTRB': list(rect),
                                'maximumAlpha': maximum, 'visibleThreshold': 8})
                if maximum >= 8:
                    raise ValueError(f'Visible art crosses the fixed grid gutter {axis}={boundary}; repaint master')
        cells = {}
        for index, symbol in enumerate(IDS):
            col, row = index % 5, index // 5
            rect = (cuts_x[col], cuts_y[row], cuts_x[col + 1], cuts_y[row + 1])
            cell = image.crop(rect)
            extrema = cell.getchannel('A').getextrema()
            if extrema[0] != 0 or extrema[1] < 200:
                raise ValueError(f'Cell {symbol} lacks a visible independent subject and true alpha')
            bounds = cell.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
            if bounds is None:
                raise ValueError(f'Cell {symbol} has no visible subject')
            path = HERE / 'painted-cells' / f'{symbol}.png'
            save_png(path, cell, check)
            operation = {'type': 'complete explicit 5x5 cell ownership crop',
                         'slotIndex': index, 'slotRow': row, 'slotColumn': col,
                         'sourceRectLTRB': list(rect), 'masterSize': list(image.size),
                         'visibleAlpha8BBoxWithinCell': list(bounds),
                         'allComponentsRetained': True, 'largestComponentSelection': False,
                         'subjectPartsDeleted': False, 'resampled': False, 'newModelGeneration': False}
            sidecar = Path(str(path) + '.provenance.json')
            save_json(sidecar, {'schemaVersion': 1, **ref(path), 'sourceId': symbol,
                               'derivedFrom': master, 'generationRecord': generated,
                               'operation': operation, 'visualAccepted': False,
                               'nativeRuntimeVerified': False}, check)
            cells[symbol] = (cell.copy(), {'file': path.relative_to(ROOT).as_posix(),
                                           'sha256': ref(path)['sha256'], 'provenance': ref(sidecar),
                                           'master': master, 'generationRecord': generated,
                                           'operation': operation})
    audit = {'schemaVersion': 1, 'master': master, 'generationRecord': generated,
             'selectedMasterAtlasCount': 1, 'reportedUpstreamGenerationCount': generation.get('generationCount'),
             'actualMasterSize': list(image.size), 'grid': [5, 5], 'ownershipCutsX': cuts_x,
             'ownershipCutsY': cuts_y, 'nominalEqualFractionCutsX': nominal_x,
             'nominalEqualFractionCutsY': nominal_y,
             'ownershipBoundaryOffsetsX': [actual - nominal for actual, nominal in zip(cuts_x, nominal_x)],
             'ownershipBoundaryOffsetsY': [actual - nominal for actual, nominal in zip(cuts_y, nominal_y)],
             'nominalGridGutterWarning': {
                 'id': 'nominal-row-1-divider-visible-alpha-in-neighboring-gutter',
                 'nominalBoundaryY': 250, 'testedRectLTRB': list(nominal_rect),
                 'maximumAlpha': alpha.crop(nominal_rect).getextrema()[1],
                 'visibleThreshold': 8, 'visiblePixelCount': len(nominal_pixels),
                 'visiblePixels': nominal_pixels,
                 'interpretation': 'Ten first-row face-bomb bottom antialias pixels at y249, not unidentified neighboring art.',
                 'resolution': 'Authorized explicit ownership divider y253 (+3px). Its actual 3px gutter has max alpha2; first-row subject remains whole. No pixels edited or discarded from the raw master.'},
             'masterPixelsEdited': False, 'sourceIdsInRowMajorOrder': list(IDS),
             'gutterChecks': gutters, 'allVisibleGridGuttersPassed': True,
             'largestComponentSelection': False, 'allComponentsRetained': True,
             'verifiedGenerationEvidenceFiles': verified, 'visualAccepted': False,
             'semanticCellIdentityAccepted': False, 'nativeRuntimeVerified': False}
    save_json(HERE / 'master-grid-audit.json', audit, check)
    return cells, audit


def native_contact(items, check):
    width, height = 1250, 1250
    sheet = Image.new('RGB', (width, height), '#eee6d4')
    draw = ImageDraw.Draw(sheet)
    for item in items:
        index = item['slotIndex']
        x, y = (index % 5) * 250, (index // 5) * 250
        draw.rectangle((x, y + 125, x + 249, y + 249), fill='#173e36')
        frame = item['frames'][0]
        with Image.open(ROOT / frame['file']) as image:
            image = image.convert('RGBA')
        for top, color in ((y, '#244e40'), (y + 125, '#fff4df')):
            draw.text((x + 8, top + 8), f"{item['sourceId']} / native 1x + 4x", fill=color)
            sheet.paste(image, (x + 15, top + 40), image)
            enlarged = image.resize((image.width * 4, image.height * 4), Image.Resampling.NEAREST)
            sheet.paste(enlarged, (x + 80, top + 30), enlarged)
            draw.text((x + 8, top + 108), f"{image.width}x{image.height} off={frame['frameOffset']}", fill=color)
    path = HERE / 'contact-native-light-dark.png'
    save_png(path, sheet, check)
    return ref(path)


def visible_fit_full_cell(picture, size):
    """Fit the visible subject without letting alpha1 background noise shrink it.

    The complete RGBA cell is retained as a separate PNG and transformed as a
    whole. Native-frame clipping is permitted only for resampled alpha1..7 tails.
    Every alpha>=8 pixel of the transformed cell must remain inside the frame.
    """
    alpha = picture.getchannel('A')
    visible = alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
    if visible is None:
        raise ValueError('Cell has no visible alpha>=8 subject')
    ideal_scale = min(size[0] / (visible[2] - visible[0]), size[1] / (visible[3] - visible[1]))
    scale = ideal_scale
    premultiplied = picture.convert('RGBa')
    for attempt in range(100):
        # An affine inverse uses exactly one scale on both axes. The full-cell
        # output extent is rounded outward, rather than stretching either axis.
        extent = (max(1, math.ceil(picture.width * scale)), max(1, math.ceil(picture.height * scale)))
        resized = premultiplied.transform(extent, Image.Transform.AFFINE,
                                         (1 / scale, 0, 0, 0, 1 / scale, 0),
                                         Image.Resampling.BICUBIC).convert('RGBA')
        transformed_alpha = resized.getchannel('A')
        bounds = transformed_alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
        if bounds is None:
            raise ValueError('Whole-cell uniform transform lost visible art')
        drawn_size = (bounds[2] - bounds[0], bounds[3] - bounds[1])
        if drawn_size[0] <= size[0] and drawn_size[1] <= size[1]:
            break
        # Keep the same native size and source cell; reduce the common scale
        # slightly when interpolation spreads visible alpha beyond the target.
        scale *= min(size[0] / drawn_size[0], size[1] / drawn_size[1]) * 0.99
    else:
        raise ValueError('Could not fit all transformed visible components')
    position = ((size[0] - drawn_size[0]) // 2 - bounds[0],
                (size[1] - drawn_size[1]) // 2 - bounds[1])
    clipped_visible = 0
    clipped_low = 0
    clipped_zero = 0
    for y in range(resized.height):
        for x in range(resized.width):
            if not (0 <= x + position[0] < size[0] and 0 <= y + position[1] < size[1]):
                value = transformed_alpha.getpixel((x, y))
                clipped_visible += value >= 8
                clipped_low += 0 < value < 8
                clipped_zero += value == 0
    if clipped_visible:
        raise ValueError('Native clipping would discard alpha>=8 paint; refuse export')
    result = Image.new('RGBA', size)
    intersection = (max(0, -position[0]), max(0, -position[1]),
                    min(resized.width, size[0] - position[0]),
                    min(resized.height, size[1] - position[1]))
    result.alpha_composite(resized.crop(intersection),
                           (max(0, position[0]), max(0, position[1])))
    return result, {
        'type': 'whole original RGBA cell, visible-alpha>=8 uniform fit with measured native clipping',
        'sourceCellSize': list(picture.size), 'sourceAlphaNonzeroBBox': list(alpha.getbbox()),
        'sourceVisibleAlpha8BBox': list(visible), 'idealUniformScale': ideal_scale,
        'uniformScale': scale, 'scaleRoundingAdjustmentAttempts': attempt,
        'transformedWholeCellSize': list(extent), 'transformedVisibleAlpha8BBox': list(bounds),
        'placementPx': list(position), 'resampler': 'premultiplied-alpha uniform AFFINE BICUBIC',
        'nativeFrameSize': list(size), 'nativeFrameClipSourceRectLTRB': list(intersection),
        'visibleAlpha8PixelsClipped': clipped_visible,
        'lowAlpha1To7PixelsClipped': clipped_low, 'alphaZeroPixelsOutsideNativeFrame': clipped_zero,
        'clipPolicy': 'Only resampled alpha1..7 tails may fall outside native frame. Full original mother and complete RGBA cells remain unchanged.',
        'fullOriginalCellRetained': True, 'allVisibleComponentsRetained': True,
        'largestComponentSelection': False, 'sourceAlphaReused': False,
        'sourcePixelsReused': False, 'newModelGeneration': False}


def export(sources, originals, contract, board, check):
    cells, grid = master_cells(check)
    items = []
    for source in sources:
        symbol = source['sourceId']
        native = source['metadata']['frames'][0]
        picture, origin = cells[symbol]
        fitted, operation = visible_fit_full_cell(picture, (native['width'], native['height']))
        original = originals[symbol]
        output, _, decoded = codec.replace_frames(original, {0: fitted})
        base.nonpixel_equal(original, output, native)
        if sha(output) == source['sourceSha256'] or zlib.decompress(zlib.compress(output)) != output:
            raise ValueError('Replacement identity or compression replay failed')
        metadata, _ = codec.reader.inspect_dimg(output, metadata_only=True)
        if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                or len(decoded) != 1 or metadata['frameCount'] != 1
                or metadata['version'] != source['metadata']['version']
                or metadata['directions'] != source['metadata']['directions']
                or metadata['declaredCanvas'] != source['metadata']['declaredCanvas']):
            raise ValueError('Native declaration or complete single-frame structure changed')
        encoded_frame, decoded_picture = decoded[0]
        if (encoded_frame['index'], encoded_frame['width'], encoded_frame['height'],
                encoded_frame['frameOffset'], encoded_frame['pixelMode']) != (
                0, native['width'], native['height'], native['frameOffset'], 3):
            raise ValueError('Encoded native frame geometry or offset changed')
        if decoded_picture.getchannel('A').getextrema()[0] != 0 or decoded_picture.getchannel('A').getextrema()[1] < 8:
            raise ValueError('Native quantization lost true transparent visible art')
        start = encoded_frame['pixelDataOffset']
        replay = codec.reader.decode_frame_pixels(output[start:start + encoded_frame['pixelByteLength']],
                                                  3, native['width'], native['height'])
        if replay != decoded_picture.tobytes():
            raise ValueError('Native encoded pixel roundtrip differs')
        patch = HERE / 'patch' / source['nativePath']
        preview = HERE / 'decoded' / f'{symbol}.png'
        save(patch, output, check)
        save_png(preview, decoded_picture, check)
        verified_by_name = {entry['file']: entry for entry in grid['verifiedGenerationEvidenceFiles']}
        for entry in base.evidence({'provenance': origin['provenance']}):
            previous = verified_by_name.setdefault(entry['file'], entry)
            if previous != entry:
                raise ValueError('Conflicting generated-paint evidence identity')
        verified = [verified_by_name[key] for key in sorted(verified_by_name)]
        frame = {**ref(preview), 'index': 0, 'sourceFrameIndex': 0, 'empty': False,
                 'width': native['width'], 'height': native['height'], 'pixelMode': 3,
                 'frameOffset': native['frameOffset'], 'decodedRgbaSha256': sha(decoded_picture.tobytes()),
                 'alphaExtrema': list(decoded_picture.getchannel('A').getextrema()),
                 'decodedAlpha8BBox': list(decoded_picture.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()),
                 'decodedAlpha128BBox': list(decoded_picture.getchannel('A').point(lambda value: 255 if value >= 128 else 0).getbbox()),
                 'derivedFrom': origin, 'operation': operation, 'sourceFrameDurationMs': None}
        items.append({**ref(patch), 'nativePath': source['nativePath'], 'sourceId': symbol,
                      'slotIndex': source['slotIndex'], 'sourceSha256': source['sourceSha256'],
                      'sourceLoose': True, 'sourcePacked': False,
                      'sourceDeclaredCanvas': source['metadata']['declaredCanvas'], 'frames': [frame],
                      'verifiedPaintEvidenceFiles': verified, 'technicalFormatVerified': True,
                      'nonpixelSourceBytesPreserved': True, 'sourceFrameOrderPreserved': True,
                      'nativeEncodedRoundTripVerified': True, 'packageCompressionRoundTripVerified': True,
                      'sourceAlphaReused': False, 'sourcePixelsReused': False,
                      'sourceFrameDurationMs': None, 'nativeTimingVerified': False,
                      'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    if len(items) != 25 or len({item['sha256'] for item in items}) != 25:
        raise ValueError('Expected 25 separate native resources with independent replacement art')
    manifest = {'schemaVersion': 1, 'scope': '25 separately painted original Daoist native single-frame chat symbols',
                'sourceContract': contract, 'sourceContact': board, 'items': items,
                'convertedNativeResourceCount': len(items), 'sourcePositions': len(items),
                'singleFrameNativeResources': len(items), 'sourceIds': list(IDS),
                'master': grid['master'], 'generationRecord': grid['generationRecord'],
                'masterGridAudit': ref(HERE / 'master-grid-audit.json'),
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/build-native-emotion-symbols.py'),
                                     ref(ROOT / 'scripts/native-ui-format.py'), ref(ROOT / 'scripts/inspect-reference-dimg.py')],
                'pillowVersion': PILLOW_VERSION, 'exportDensity': 1,
                'art_source': 'host_image', 'newModelGeneration': False,
                'nativeBuildInvokesImageModel': False,
                'selectedMasterAtlasCount': 1,
                'reportedUpstreamGenerationCount': grid['reportedUpstreamGenerationCount'],
                'upstreamGenerationMeaning': 'One selected actual host-generated 25-subject atlas. Model-call history belongs to its actual generation record; slicing and native export do not invoke a model.',
                'nativeFrameStructurePreserved': True, 'nonpixelSourceBytesPreserved': True,
                'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'nativeClipAudit': {
                    'visibleAlpha8PixelsClipped': sum(item['frames'][0]['operation']['visibleAlpha8PixelsClipped'] for item in items),
                    'lowAlpha1To7PixelsClipped': sum(item['frames'][0]['operation']['lowAlpha1To7PixelsClipped'] for item in items),
                    'fullOriginalMotherAndCellsRetained': True,
                    'largestComponentSelection': False},
                'preview': native_contact(items, check), 'sourceTimingVerified': False,
                'sourceFrameDurationMs': None, 'nativeRuntimeVerified': False,
                'visualAccepted': False, 'accepted': False, 'installedToClient': False,
                'providedClientMutated': False, 'allEmotionArtComplete': False,
                'allUiArtComplete': False, 'fullGameArtComplete': False}
    manifest_path = HERE / 'manifest.json'
    save_json(manifest_path, manifest, check)
    summary = {'sourceResourcesInThisBatch': 25, 'sourcePositionsInThisBatch': 25,
               'nativeCandidatesExported': 25, 'previousIndependentSymbolCandidates': 3,
               'totalPreparedNativeEmotionResources': 28, 'totalPreparedNativeEmotionPositions': 28,
               'remainingEmotionResources': 140, 'remainingEmotionPositions': 564,
               'remainingFirstSymbolBatchResources': 11, 'remainingFirstSymbolBatchPositions': 35}
    save_json(ROOT / 'docs/NATIVE_EMOTION_STATIC_20261115.json', {
        'schemaVersion': 1, 'capturedOn': '2026-11-15', 'sourcePlan': ref(PLAN),
        'sourceArchiveSha256': ARCHIVE_SHA, 'manifest': ref(manifest_path), 'sourceIds': list(IDS),
        'sourceSlotOrder': [{'index': index, 'sourceId': symbol, 'description': NAMES[index]}
                            for index, symbol in enumerate(IDS)], 'summary': summary,
        'nativeBuildInvokesImageModel': False, 'selectedMasterAtlasCount': 1,
        'reportedUpstreamGenerationCount': grid['reportedUpstreamGenerationCount'],
        'nativeClipAudit': manifest['nativeClipAudit'],
        'sourceFrameDurationMs': None, 'sourceTimingVerified': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False,
        'allEmotionArtComplete': False, 'allUiArtComplete': False,
        'fullGameArtComplete': False, 'providedClientMutated': False}, check)
    text = ['# 道家 Q 版原生静态聊天符号（25件候选）', '',
            '新增25件独立单帧候选，与上一批足球/玫瑰/信封3件互不覆盖。'
            '本目录候选已经逐字节、像素及元数据重放；实际安装以交付回执为准。'
            '用户视觉、原运行分支、时序、完整UI与整款美术均未因此通过。', '',
            '选用一张内置图像工具实际生成的母图，生成次数以真实生成记录为准。'
            '25个不同完整主体按5×5行优先分格。名义等分首条横界250的邻接沟槽存在'
            '10个Alpha8–15的炸弹底缘像素（y249/x133–142），因此经授权采用明确的'
            '横界[0,253,501,752,1003,1254]，仅首条横界+3像素；纵界仍按真实宽度五等分。'
            '实际各切界通过Alpha≥8的3像素沟槽检查，y253沟槽最大Alpha2。'
            '保留每格全部附属物，不用最大连通域丢掉雨滴、筷子、引线或听筒线。'
            '等比缩放以Alpha≥8可见包络定位，完整RGBA格原样保留；整格统一仿射缩放后，'
            '超原生帧的低Alpha1–7尾像素按每件operation计数，裁掉Alpha≥8像素必须为0，否则拒绝导出。'
            '所有原生图保留原尺寸、偏移、模式和所有非像素字节，'
            '使用原创母图自己的真实Alpha。', '',
            '每件原位单帧，合计25位；加上一批3件，现有28件/28位聊天表情候选，'
            '全部表情余140件/564位；第一批39符号还余11件/35位。', '',
            f"原生输出裁切审计：Alpha≥8裁切{manifest['nativeClipAudit']['visibleAlpha8PixelsClipped']}像素；"
            f"低Alpha1–7外围裁切{manifest['nativeClipAudit']['lowAlpha1To7PixelsClipped']}像素。"
            '完整原始母图及各RGBA切片全部保留，未删除离散附件或使用最大连通域。', '',
            '[原生浅深底1倍/4倍预览](../assets/native-client-ui/emotion-static-v1/contact-native-light-dark.png) · '
            '[25槽来源结构参考](../assets/native-client-ui/emotion-static-v1/source-contact.png) · '
            '[机器清单](NATIVE_EMOTION_STATIC_20261115.json)', '',
            '| 槽位 | 编号 | 保留的可见语义 |', '| ---: | --- | --- |']
    text.extend(f'| {index + 1} | {symbol} | {NAMES[index]} |' for index, symbol in enumerate(IDS))
    text.extend(['', '098仅确认可见倾斜¥/￥形状，精确货币或功能没有运行证据。'
                 '135为细长棕色饮料瓶，137为西瓜切片，140为完整雪人，118为电话听筒。', '',
                 '重放：`scripts/build-native-emotion-static.py --check`；该模式不写文件。'
                 '静态技术检查不能代替用户视觉或客户端运行验收。'])
    save(ROOT / 'docs/NATIVE_EMOTION_STATIC_20261115.md', ('\n'.join(text) + '\n').encode('utf-8'), check)
    save(HERE / 'README.md', (
        '# 道家 Q 版25件原生静态聊天符号\n\n'
        '本目录含实际生成母图及其真实生成记录、明确5×5归属的全主体切图、原生IMG与解码PNG、'
        '浅深底1倍/4倍预览、源合同和跨格Alpha审计。所有候选等待用户视觉及运行验收。\n\n'
        '源source-contact.png只用作结构取证参考，不是运行美术。实际安装状态以交付回执为准。\n\n'
        '[完整说明](../../../docs/NATIVE_EMOTION_STATIC_20261115.md) · '
        '[预览](contact-native-light-dark.png)\n').encode('utf-8'), check)
    print(json.dumps({'nativeResources': len(items), 'sourcePositions': len(items), 'replay': check,
                      'allVisibleGridGuttersPassed': True, 'allComponentsRetained': True,
                      'verifiedPaintEvidenceFiles': len({entry['file'] for item in items
                                                         for entry in item['verifiedPaintEvidenceFiles']}),
                      'originalProgramsExecuted': False, 'installed': False}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true', help='Prepare exact source contract and reference contact only')
    parser.add_argument('--check', action='store_true', help='Replay without writing')
    args = parser.parse_args()
    sources, rasters, originals = source_records()
    board = source_contact(sources, rasters, args.check)
    contract = source_contract(sources, board, args.check)
    if args.prepare:
        print(json.dumps({'sourceResources': len(sources), 'sourcePositions': len(sources),
                          'sourceContact': board, 'sourceContract': contract, 'replay': args.check}))
        return
    export(sources, originals, contract, board, args.check)


if __name__ == '__main__':
    main()
