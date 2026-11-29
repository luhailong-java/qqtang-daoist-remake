"""Export nineteen original chat actor stickers into their pinned native DIMG files.

The 090 pair uses one own-painted body plus seven registered heart layouts; 091
uses two genuinely different painted wing poses. No original RGB or alpha is
used as exported artwork. Original programs and the provided client stay closed.
"""
import argparse
from collections import Counter
import hashlib
from importlib import util
import json
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/emotion-actors-v1'
PLAN = ROOT / 'docs/NATIVE_EMOTION_PLAN_20261114.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
MOTHER = HERE / 'mother-actors-v1.png'
GENERATION = HERE / 'mother-actors-v1.png.generation.json'
CHINCHILLA = HERE / 'mother-chinchilla-v1.png'
CHINCHILLA_GENERATION = HERE / 'mother-chinchilla-v1.png.generation.json'
HEART_MOTHER = ROOT / 'assets/native-client-ui/emotion-props-motion-v1/mother-hearts-v1.png'
HEART_SHA = '5af7544655299d45904a772cf07e08afcecb9af8c38acf2e92c8b42661ba7dfe'
HEART_GENERATION_SHA = 'b6d1ec7a02012216d30c6192eb7c4eb8398d12bdaf248dd56139e3dcdaf6ab99'
SLOTS = [('088', 0), ('089', 0), ('090', None), ('091', 0), ('091', 1),
         ('092', 0), ('093', 0), ('094', 0), ('095', 0), ('096', 0),
         ('097', 0), ('128', 0), ('129', 0), ('130', 0), ('131', 0),
         ('132', 0), ('133', 0), ('134', 0), ('142', 0), ('143', 0)]
SELECTED = sorted({entry[0] for entry in SLOTS})
ROW_XCUTS = {0: [0, 280, 524, 841, 1122, 1402],
             1: [0, 280, 561, 841, 1100, 1402],
             2: [0, 280, 561, 841, 1122, 1402],
             3: [0, 280, 520, 841, 1122, 1402]}
spec = util.spec_from_file_location('emotion_actor_base', ROOT / 'scripts/build-native-emotion-symbols.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
base.HERE = HERE
codec = base.codec


def components(points):
    points, groups = set(points), []
    while points:
        stack = [min(points)]
        points.remove(stack[0])
        group = []
        while stack:
            x, y = stack.pop()
            group.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    point = (x + dx, y + dy)
                    if point in points:
                        points.remove(point)
                        stack.append(point)
        groups.append({'bbox': [min(x for x, y in group), min(y for x, y in group),
                                 max(x for x, y in group) + 1, max(y for x, y in group) + 1],
                       'sourceRedPixelCountForStructuralAuditOnly': len(group)})
    return sorted(groups, key=lambda group: group['bbox'])


def register_090(pictures, metadata, classify_source=True):
    offsets = [f['frameOffset'] for f in metadata['frames']]
    origin = [min(p[axis] for p in offsets) for axis in (0, 1)]
    extent = [max(f['frameOffset'][axis] + f[('width', 'height')[axis]] for f in metadata['frames'])
              - origin[axis] for axis in (0, 1)]
    registered = []
    for picture, frame in zip(pictures, metadata['frames'], strict=True):
        result = Image.new('RGBA', tuple(extent))
        result.alpha_composite(picture, tuple(frame['frameOffset'][axis] - origin[axis] for axis in (0, 1)))
        registered.append(result)
    if origin != [1, 0] or extent != [19, 18]:
        raise ValueError('090 raw registered extent differs')
    body_rect = [0, 6, 19, 18]
    bodies = [base.sha(p.crop(tuple(body_rect)).tobytes()) for p in registered]
    if len(set(bodies)) != 1:
        raise ValueError('090 source body is not identical after raw-offset registration')
    body_proof = {'registeredBodyRgbaSha256': bodies[0],
                  'registeredRasterSha256ByPosition': [base.sha(image.tobytes()) for image in registered]}
    if not classify_source:
        own_components = []
        for index, image in enumerate(registered):
            points = {(x, y) for y in range(6) for x in range(19) if image.getpixel((x, y))[3] >= 8}
            found = components(points)
            own_components.append({'sourceFrameIndex': index, 'components': [
                {'bbox': group['bbox'], 'ownAlphaAtLeast8PixelCount': group['sourceRedPixelCountForStructuralAuditOnly']}
                for group in found]})
        body_proof['ownTopAlpha8ComponentsByPosition'] = own_components
        return body_proof
    phases = []
    for index, image in enumerate(registered):
        visible = {(x, y) for y in range(6) for x in range(19) if image.getpixel((x, y))[3] >= 8}
        red = {(x, y) for x, y in visible
               if (lambda c: c[0] > 80 and c[0] > 1.3 * c[1] and c[0] > 1.3 * c[2])(image.getpixel((x, y)))}
        if red != visible:
            raise ValueError('090 top region contains visible non-heart artwork')
        hearts = components(red)
        if len(hearts) != 2:
            raise ValueError('090 source phase does not have two independently measured red components')
        phases.append({'sourceFrameIndex': index, 'heartComponents': hearts,
                       'sourceBodyRgbaSha256AfterRegistration': bodies[index]})
    if len({json.dumps(phase['heartComponents'], sort_keys=True) for phase in phases}) != 7:
        raise ValueError('090 source heart phase structure collapsed')
    return {'sourceId': '090', 'commonRawOffsetOrigin': origin, 'commonRegisteredSize': extent,
            'sourceBodyRegisteredRectLTRB': body_rect, 'sourceBodyRgbaIdenticalAcrossSevenPositions': True,
            'allVisibleTopPixelsBelongToRedHeartComponents': True, 'sourceDifferencesConfinedToTopRectLTRB': [0, 0, 19, 6],
            'redClassifier': 'alpha>=8, R>80, R>1.3*G, R>1.3*B; eight-connected components',
            'sourceRgbOrAlphaCopiedIntoOwnArt': False, 'componentPixelsUsedForOwnShape': False,
            'componentMeasurementsUsedOnlyForCountSizePosition': True,
            'registrationIsRuntimeAnchorProof': False, 'phases': phases, **body_proof}


def sources():
    plan = json.loads(PLAN.read_bytes())
    selected = {r['sourceId']: r for r in plan['resources'] if r['sourceId'] in SELECTED}
    if sorted(selected) != SELECTED or plan['sourceArchive']['sha256'] != ARCHIVE_SHA:
        raise ValueError('Source actor plan changed')
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned ZIP identity changed')
    result = {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for source_id in SELECTED:
            record = selected[source_id]
            member = PREFIX + record['nativePath']
            raw = archive.read(member)
            if base.sha(raw) != record['sourceSha256']:
                raise ValueError('Original actor source differs from source plan')
            metadata, _ = codec.reader.inspect_dimg(raw, metadata_only=True)
            if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                    or metadata['frameCount'] != record['sourcePositions']
                    or metadata['declaredCanvas'] != record['declaredCanvas']):
                raise ValueError('Actor DIMG declaration changed')
            pictures = []
            for frame, expected in zip(metadata['frames'], record['frames'], strict=True):
                if frame['empty'] or (frame['index'], frame['width'], frame['height'], frame['frameOffset'], frame['pixelMode']) != (
                        expected['index'], expected['width'], expected['height'], expected['frameOffset'], 3):
                    raise ValueError('Actor source frame structure changed')
                image = codec.decode_native_frame(raw, frame)
                if base.sha(image.tobytes()) != expected['rgbaSha256']:
                    raise ValueError('Actor decoded RGBA differs from source plan')
                pictures.append(image)
            result[source_id] = {'raw': raw, 'metadata': metadata, 'record': record,
                                 'sourceArchiveMember': member, 'pictures': pictures}
    if sum(len(s['pictures']) for s in result.values()) != 26:
        raise ValueError('Expected nineteen resources / twenty-six source positions')
    return result


def alpha_bbox(image, threshold=8):
    return image.getchannel('A').point(lambda a: 255 if a >= threshold else 0).getbbox()


def cutouts(check):
    generation = json.loads(GENERATION.read_bytes())
    if (generation['file'], generation['sha256']) != (base.ref(MOTHER)['file'], base.ref(MOTHER)['sha256']):
        raise ValueError('Actor raw mother generation identity differs')
    if generation.get('actualModel') is not None or generation.get('actualQuality') is not None:
        raise ValueError('Host currently discloses no actual model/quality; do not infer them')
    subjects, records = {}, []
    with Image.open(MOTHER) as mother:
        if mother.mode != 'RGBA' or mother.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Actor mother lacks genuine RGBA transparency')
        if [mother.width, mother.height] != generation['nativeSize'] or mother.size != (1402, 1122):
            raise ValueError('Actor mother dimensions differ from generation record')
        for slot, key in enumerate(SLOTS):
            column, row = slot % 5, slot // 5
            nominal = (round(column * mother.width / 5), round(row * mother.height / 4),
                       round((column + 1) * mother.width / 5), round((row + 1) * mother.height / 4))
            rect = (ROW_XCUTS[row][column], nominal[1], ROW_XCUTS[row][column + 1], nominal[3])
            cell = mother.crop(rect)
            if key[0] == '128':
                # The raw atlas is retained exactly; its grey beast is not used.
                continue
            bbox = alpha_bbox(cell)
            if bbox is None or min(bbox[0], bbox[1], cell.width - bbox[2], cell.height - bbox[3]) < 2:
                raise ValueError(f'Actor slot {slot} has visible gutter spill or no subject')
            cropped = cell.crop(bbox)
            path = HERE / 'cutouts' / f'slot-{slot:02}-{key[0]}-{key[1] if key[1] is not None else "body"}.png'
            base.save_png(path, cropped, check)
            histogram = cell.getchannel('A').histogram()
            cropped_histogram = cropped.getchannel('A').histogram()
            record = {**base.ref(path), 'slot': slot, 'sourceId': key[0], 'sourceFrameIndex': key[1],
                      'mother': base.ref(MOTHER), 'generationRecord': base.ref(GENERATION),
                      'nominalMotherCellRectLTRB': list(nominal), 'motherCellRectLTRB': list(rect),
                      'sliceOwnershipBoundaryAdjusted': rect != nominal,
                      'boundaryRule': 'Per-row cuts through measured fully empty alpha>=8 corridors; all visible components retained',
                      'contentRectWithinCellLTRB': list(bbox),
                      'storedMode': cropped.mode, 'size': list(cropped.size),
                      'contentBoundThreshold': 8, 'visibleAlphaAtLeast8DiscardedPixels': sum(histogram[8:]) - sum(cropped_histogram[8:]),
                      'below8AlphaPixelCountOutsideContent': sum(histogram[1:8]) - sum(cropped_histogram[1:8]),
                      'visibleComponentsFilteredOrMoved': False, 'newModelGeneration': False}
            if record['visibleAlphaAtLeast8DiscardedPixels']:
                raise ValueError('Actor cutout discards visible components')
            subjects[key], records = cropped, [*records, record]
    chinchilla_generation = json.loads(CHINCHILLA_GENERATION.read_bytes())
    if (chinchilla_generation['file'], chinchilla_generation['sha256']) != (
            base.ref(CHINCHILLA)['file'], base.ref(CHINCHILLA)['sha256']):
        raise ValueError('Original chinchilla override generation identity differs')
    with Image.open(CHINCHILLA) as mother:
        if mother.mode != 'RGBA' or mother.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Original chinchilla override lacks genuine alpha')
        bbox = alpha_bbox(mother)
        if bbox is None or min(bbox[0], bbox[1], mother.width - bbox[2], mother.height - bbox[3]) < 2:
            raise ValueError('Original chinchilla override has visible edge spill')
        cropped = mother.crop(bbox)
        original_histogram = mother.getchannel('A').histogram()
        cropped_histogram = cropped.getchannel('A').histogram()
        path = HERE / 'cutouts' / '128-original-chinchilla.png'
        base.save_png(path, cropped, check)
        record = {**base.ref(path), 'sourceId': '128', 'sourceFrameIndex': 0,
                  'mother': base.ref(CHINCHILLA), 'generationRecord': base.ref(CHINCHILLA_GENERATION),
                  'motherCellRectLTRB': [0, 0, mother.width, mother.height], 'contentRectWithinCellLTRB': list(bbox),
                  'storedMode': cropped.mode, 'size': list(cropped.size), 'contentBoundThreshold': 8,
                  'visibleAlphaAtLeast8DiscardedPixels': 0, 'visibleComponentsFilteredOrMoved': False,
                  'below8AlphaPixelCountOutsideContent': sum(original_histogram[1:8]) - sum(cropped_histogram[1:8]),
                  'replacesUnusedActorAtlasSlot': 11, 'newModelGeneration': False}
        subjects[('128', 0)] = cropped
        records.append(record)
    base.save_json(HERE / 'cutouts.json', {'schemaVersion': 1, 'mother': base.ref(MOTHER),
                    'generationRecord': base.ref(GENERATION), 'grid': [5, 4], 'subjects': records,
                    'unusedRawAtlasSlots': [{'slot': 11, 'sourceId': '128',
                         'reason': 'Resembles an existing character identity; original independently painted chinchilla override used'}],
                    'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    return subjects, {tuple((r['sourceId'], r['sourceFrameIndex'])): r for r in records}


def heart(check):
    mother_ref = base.ref(HEART_MOTHER, HEART_SHA)
    generation_ref = base.ref(Path(str(HEART_MOTHER) + '.generation.json'), HEART_GENERATION_SHA)
    with Image.open(HEART_MOTHER) as mother:
        if mother.mode != 'RGBA' or mother.size != (1774, 887):
            raise ValueError('Pinned own heart mother changed')
        cell = mother.crop((0, 0, 443, 443))
        bbox = alpha_bbox(cell)
        if bbox != (88, 117, 355, 358):
            raise ValueError('Pinned complete heart content bounds changed')
        artwork = cell.crop(bbox)
        original_histogram = cell.getchannel('A').histogram()
        cropped_histogram = artwork.getchannel('A').histogram()
    path = HERE / 'cutouts' / 'own-complete-heart.png'
    base.save_png(path, artwork, check)
    return artwork, {**base.ref(path), 'mother': mother_ref, 'generationRecord': generation_ref,
                      'motherCellRectLTRB': [0, 0, 443, 443], 'contentRectWithinCellLTRB': list(bbox),
                      'contentBoundThreshold': 8, 'visibleAlphaAtLeast8DiscardedPixels': 0,
                      'below8AlphaPixelCountOutsideContent': sum(original_histogram[1:8]) - sum(cropped_histogram[1:8]),
                      'sourceRgbReused': False, 'sourceAlphaReused': False,
                      'newModelGeneration': False}


def fit(painting, size):
    scale = min(size[0] / painting.width, size[1] / painting.height)
    extent = tuple(max(1, round(axis * scale)) for axis in painting.size)
    result = Image.new('RGBA', size)
    placement = tuple((axis - used) // 2 for axis, used in zip(size, extent, strict=True))
    result.alpha_composite(painting.convert('RGBa').resize(extent, Image.Resampling.LANCZOS).convert('RGBA'), placement)
    return result, {'type': 'uniform own painted complete-subject fit', 'sourceSize': list(painting.size),
                    'targetSize': list(size), 'uniformScale': scale, 'scaledSize': list(extent),
                    'placementPx': list(placement), 'resampler': 'premultiplied-alpha LANCZOS',
                    'sourceAlphaReused': False, 'sourceRgbReused': False, 'newModelGeneration': False}


def pictures_for(source_id, source, subjects, cutout_records, structure, heart_image, heart_record):
    if source_id != '090':
        fitted, lineage = {}, {}
        for frame in source['metadata']['frames']:
            key = (source_id, frame['index'])
            picture, operation = fit(subjects[key], (frame['width'], frame['height']))
            fitted[frame['index']] = picture
            lineage[frame['index']] = {'cutout': cutout_records[key], 'operation': operation}
        return fitted, lineage
    width, height = structure['commonRegisteredSize']
    body, operation = fit(subjects[('090', None)], (width, height - 6))
    own_body = Image.new('RGBA', (width, height))
    own_body.alpha_composite(body, (0, 6))
    fitted, lineage = {}, {}
    for frame, phase in zip(source['metadata']['frames'], structure['phases'], strict=True):
        registered = own_body.copy()
        hearts = []
        for component in phase['heartComponents']:
            left, top, right, bottom = component['bbox']
            painted, transform = fit(heart_image, (right - left, bottom - top))
            registered.alpha_composite(painted, (left, top))
            hearts.append({'registeredTargetRectLTRB': component['bbox'], 'operation': transform,
                           'sourceComponentUsedOnlyAsBoundingCoordinates': True})
        offset = [frame['frameOffset'][axis] - structure['commonRawOffsetOrigin'][axis] for axis in (0, 1)]
        fitted[frame['index']] = registered.crop((offset[0], offset[1], offset[0] + frame['width'], offset[1] + frame['height']))
        lineage[frame['index']] = {'bodyCutout': cutout_records[('090', None)], 'bodyOperation': operation,
                                  'bodyRegisteredPlacementPx': [0, 6], 'ownHeart': heart_record,
                                  'ownHeartPlacements': hearts, 'sourceStructurePhase': phase,
                                  'registeredOutputCropLTRB': [*offset, offset[0] + frame['width'], offset[1] + frame['height']],
                                  'sourceRgbReused': False, 'sourceAlphaReused': False}
    return fitted, lineage


def nonpixel_equal(original, output, frames):
    cursor = 0
    for frame in frames:
        start = frame['pixelDataOffset']
        if original[cursor:start] != output[cursor:start]:
            raise ValueError('Actor nonpixel bytes changed')
        cursor = start + frame['pixelByteLength']
    if len(original) != len(output) or original[cursor:] != output[cursor:]:
        raise ValueError('Actor source extent or suffix changed')


def contact(items, check):
    columns, cell_w, cell_h = 7, 180, 150
    frames = [(item, frame) for item in items for frame in item['frames']]
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new('RGB', (columns * cell_w, rows * cell_h * 2), '#eee6d4')
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((0, rows * cell_h, sheet.width, sheet.height), fill='#173e36')
    for index, (item, frame) in enumerate(frames):
        with Image.open(ROOT / frame['file']) as picture:
            image = picture.convert('RGBA')
        for base_y, color in ((0, '#173e36'), (rows * cell_h, '#fff4df')):
            x, y = index % columns * cell_w, index // columns * cell_h + base_y
            draw.text((x + 4, y + 5), f'{item["sourceId"]} f{frame["index"]}', fill=color)
            sheet.paste(image, (x + 8, y + 35), image)
            large = image.resize((image.width * 4, image.height * 4), Image.Resampling.NEAREST)
            sheet.paste(large, (x + 60, y + 25), large)
            draw.text((x + 4, y + 120), f'{image.width}x{image.height} off{frame["frameOffset"]}', fill=color)
    path = HERE / 'contact-native-light-dark.png'
    base.save_png(path, sheet, check)
    return base.ref(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--source-only', action='store_true', help='Verify ZIP source structure without requiring generated mother')
    args = parser.parse_args()
    source_records = sources()
    structure = register_090(source_records['090']['pictures'], source_records['090']['metadata'])
    base.save_json(HERE / 'source-structure-090.json', structure, args.check)
    if args.source_only:
        print(json.dumps({'sourceResources': 19, 'sourcePositions': 26, 'source090BodyIdentical': True,
                          'source090IndependentHeartLayouts': 7, 'generationRequiredBeforeExport': True}))
        return
    subjects, cutout_records = cutouts(args.check)
    heart_image, heart_record = heart(args.check)
    verified = base.evidence({'actorMother': base.ref(MOTHER), 'generationRecord': base.ref(GENERATION),
                              'chinchillaMother': base.ref(CHINCHILLA), 'provenance': base.ref(CHINCHILLA_GENERATION),
                              'ownHeartMother': base.ref(HEART_MOTHER, HEART_SHA),
                              'sourceRecord': base.ref(Path(str(HEART_MOTHER) + '.generation.json'), HEART_GENERATION_SHA)})
    sources_out, items = [], []
    decoded_by_source = {}
    for source_id in SELECTED:
        source = source_records[source_id]
        pictures, lineage = pictures_for(source_id, source, subjects, cutout_records, structure, heart_image, heart_record)
        output, _, decoded = codec.replace_frames(source['raw'], pictures)
        nonpixel_equal(source['raw'], output, source['metadata']['frames'])
        if base.sha(output) == base.sha(source['raw']):
            raise ValueError('Actor replacement equals original bytes')
        patch = HERE / 'patch' / source['record']['nativePath']
        base.save(patch, output, args.check)
        frames = []
        for native, image in decoded:
            path = HERE / 'decoded' / source_id / f'frame-{native["index"]:03}.png'
            base.save_png(path, image, args.check)
            frames.append({**base.ref(path), 'index': native['index'], 'sourceFrameIndex': native['index'], 'empty': False,
                           'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                           'frameOffset': native['frameOffset'], 'decodedRgbaSha256': base.sha(image.tobytes()),
                           'alphaExtrema': list(image.getchannel('A').getextrema()), 'derivedFrom': lineage[native['index']],
                           'sourceFrameDurationMs': None})
        decoded_by_source[source_id] = [image for native, image in decoded]
        sources_out.append({'nativePath': source['record']['nativePath'], 'sourceId': source_id,
                            'sourceSha256': base.sha(source['raw']), 'sourceLoose': True, 'sourcePacked': False,
                            'sourceArchiveMember': source['sourceArchiveMember'], 'metadata': source['metadata'],
                            'sourcePlanningRecord': source['record'], 'verifiedPaintEvidenceFiles': verified})
        items.append({**base.ref(patch), 'nativePath': source['record']['nativePath'], 'sourceId': source_id,
                      'sourceSha256': base.sha(source['raw']), 'sourceLoose': True, 'sourcePacked': False,
                      'sourceDeclaredCanvas': source['metadata']['declaredCanvas'], 'frames': frames,
                      'verifiedPaintEvidenceFiles': verified, 'technicalFormatVerified': True,
                      'nonpixelSourceBytesPreserved': True, 'sourceFrameOrderPreserved': True,
                      'sourceAlphaReused': False, 'sourcePixelsReused': False, 'sourceFrameDurationMs': None,
                      'nativeTimingVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    registered_proof = register_090(decoded_by_source['090'], source_records['090']['metadata'], classify_source=False)
    # The exported top region is pink crystal artwork, so prove shared body and
    # uniqueness directly instead of applying the reference-only red classifier.
    unique_090 = len(set(registered_proof['registeredRasterSha256ByPosition']))
    if any(len(phase['components']) != 2 for phase in registered_proof['ownTopAlpha8ComponentsByPosition']):
        raise ValueError('Native 090 must retain two distinct visible own heart components per position')
    if unique_090 != 7 or decoded_by_source['091'][0].tobytes() == decoded_by_source['091'][1].tobytes():
        raise ValueError('Own actor phases collapsed to duplicate static pictures')
    contract_path = HERE / 'source-contract.json'
    base.save_json(contract_path, {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
                    'sourceArchive': base.ref(ARCHIVE), 'sourcePlan': base.ref(PLAN), 'items': sources_out,
                    'source090Structure': base.ref(HERE / 'source-structure-090.json'),
                    'sourceArchiveExecuted': False, 'providedClientMutated': False,
                    'nativeRuntimeVerified': False, 'visualAccepted': False}, args.check)
    manifest = {'schemaVersion': 1, 'scope': 'Nineteen original Daoist chibi chat actor stickers / twenty-six native states',
                'sourceContract': base.ref(contract_path), 'items': items, 'sourceIds': SELECTED,
                'convertedNativeResourceCount': 19, 'sourcePositions': 26, 'exportDensity': 1,
                'sourceArtworkGeneration': [base.ref(GENERATION), base.ref(CHINCHILLA_GENERATION),
                                            base.ref(Path(str(HEART_MOTHER) + '.generation.json'))],
                'nativeBuildInvokesImageModel': False, 'art_source': 'host_image',
                'source090BodyRegisteredRectLTRB': [0, 6, 19, 18], 'own090UniqueRasterPositions': unique_090,
                'own090IdenticalBodyAfterOriginalOffsetRegistration': True, 'own091TwoDistinctPaintedWingPoses': True,
                'own090RegisteredBodyRgbaSha256': registered_proof['registeredBodyRgbaSha256'],
                'own090TopAlpha8ComponentsByPosition': registered_proof['ownTopAlpha8ComponentsByPosition'],
                'own090TwoVisibleHeartComponentsPerPosition': True,
                'converterSources': [base.ref(Path(__file__).resolve()), base.ref(ROOT / 'scripts/build-native-emotion-symbols.py'),
                                     base.ref(ROOT / 'scripts/native-ui-format.py'), base.ref(ROOT / 'scripts/inspect-reference-dimg.py')],
                'pillowVersion': PILLOW_VERSION, 'nativeFrameStructurePreserved': True,
                'nonpixelSourceBytesPreserved': True, 'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'preview': contact(items, args.check), 'sourceTimingVerified': False, 'sourceFrameDurationMs': None,
                'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False,
                'allEmotionArtComplete': False, 'allUiArtComplete': False, 'fullGameArtComplete': False,
                'installedToClient': False, 'providedClientMutated': False}
    base.save_json(HERE / 'manifest.json', manifest, args.check)
    base.save(HERE / 'README.md', (
        '# 道家 Q 版原生聊天贴纸：19 件、26 位候选\n\n'
        '088–097、128–134、142–143沿用原DIMG尺寸、帧顺序、模式、原始偏移和所有非像素字节，'
        '使用新绘制的鹤灵、小动物、花精和道家Q版人物。此处是UI贴纸，不建立worldRoleId或物品ID绑定。'
        '原始ZIP只读核验，原始EXE/DLL/PYC和客户端未运行。\n\n'
        'mother-actors-v1.png完整保留5列4行原图。其slot11灰兽与既有角色身份过近，导出不使用该槽；'
        '128改用mother-chinchilla-v1.png中的独立原创灰栗鼠。真实提示词、提交、返回及generation记录均保留。'
        '实际模型和质量按宿主证据记录，未披露仍为空；裁切、等比缩放与原生编码不是新的模型生成。\n\n'
        '090的7个原始位置以各自raw offset注册到共同19×18坐标后，y6..18的双角色RGBA完全相同，'
        '所有差异限于上方y0..6。脚本以同一张自有双鹤绘画作为身体，保持共同注册；'
        '上方每位测得2个红色连通分量，仅借用其数量、尺寸和位置，将自有粉晶主心分别缩入对应矩形。'
        '源红心Alpha和RGB均未用于导出。末位原19×17、offset[1,1]的尺寸偏移逐字节保留。'
        '7位编码后的共同画布各不相同，身体在原偏移注册后仍逐像素一致。'
        '独立主心来自已保存mother-hearts-v1.png第1格，不含9020两侧附心。\n\n'
        '091两位采用各自独立绘制的左右抬翼姿势，原生解码后像素不同，不复制静态图填充动作。'
        '其他17件各有独立原画。切片按明确格归属及Alpha≥8内容界限裁出完整主体，'
        '不使用最大连通分量删除道具，透明沟槽和丢弃可见像素数由cutouts.json核验。\n\n'
        'contact-native-light-dark.png同时展示浅色、深色底的原生1倍与4倍最近邻预览。'
        '尚待用户视觉确认、原始运行时序、客户端分支与真实显示验收；UI、表情总集及整款美术未完成。'
        '批内installed=false描述独立候选导出，实际安装请看统一交付回执。\n\n'
        '使用带Pillow的Python运行 `scripts/build-native-emotion-actors.py --check` 可重放所有来源、'
        '切片、编码、PNG像素和清单字节；该模式不写文件。'
        '`--source-only`仅核验ZIP和090结构，不需要生图母图。\n'
    ).encode('utf-8'), args.check)
    print(json.dumps({'nativeResources': 19, 'sourcePositions': 26, 'own090UniquePositions': unique_090,
                      'own091TwoDistinctPaintedPoses': True, 'replay': args.check,
                      'verifiedPaintEvidenceFiles': len(verified), 'installed': False}))


if __name__ == '__main__':
    main()
