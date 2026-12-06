"""Compose original mine masonry in native grid windows and validate wall contacts."""

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import runpy
from statistics import median_low
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.with_name('spring-native-mine-practice-floor-v1') / 'prepare.py'))
UTIL = PARENT['UTILITY']
ROOT, ARCHIVE, PREFIX, ORIGINAL = (PARENT[k] for k in ('ROOT', 'ARCHIVE', 'PREFIX', 'ORIGINAL'))
CODEC, READER = (PARENT[k] for k in ('CODEC', 'READER'))
read, digest, record, package, write_json, write_png = (
    PARENT[k] for k in ('read', 'digest', 'record', 'package', 'write_json', 'write_png'))
write = UTIL['write']
FIXED = {4041, 4042}
TARGETS = {4040, 4043, 4044, 4045, 4046, 4047, 4048, 4049, 4050, 4059, 4060}
GROUP = FIXED | TARGETS
FIXED_MANIFEST = HERE.with_name('spring-native-mine-practice-floor-v1') / 'manifest.json'
LAYOUT_AUDIT = HERE.with_name('spring-native-mine-boundary-junctions-v1') / 'adjacency-audit.json'
SIZE = 40
CUTAWAYS = {4047, 4048}


def key(path):
    return path.replace('\\', '/').lower()


def trusted(ref):
    file = ROOT / ref['file']
    if digest(file.read_bytes()) != ref['sha256']:
        raise ValueError(f'Changed pinned art: {file}')
    return file


def native_sources(catalog):
    package_data, _, rows = package(ORIGINAL)
    entries = {key(row['path']): row for row in rows}
    installed = {item['elementId']: item for item in read(FIXED_MANIFEST)['items'] if item['elementId'] in FIXED}
    raw, frames, shape, sources, sides = {}, {}, {}, {}, {}
    for ident in sorted(GROUP):
        row = catalog[ident]
        path = row['candidatePath'].replace('\\', '/')
        entry = entries[key(path)]
        original, compressed_digest = READER.unpack_resource(package_data, entry)
        metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
        frame, = metadata['frames']
        decoded = CODEC['decode_native_frame'](original, frame)
        if (digest(original) != row['dimgSha256'] or frame['pixelDataOffset'] != 68 or frame['pixelMode'] != 3
                or frame['frameOffset'] != [0, 0] or row['mapElemOffsetRaw'] != [0, 0]
                or decoded.size != tuple(SIZE * extent for extent in row['footprintCells'])
                or set(decoded.getchannel('A').get_flattened_data()) - {0, 255}):
            raise ValueError(f'Wall source no longer occupies the transparent or solid grid window: {path}')
        raw[ident], frames[ident], shape[ident] = original, decoded, frame
        sources[ident] = {'elementId': ident, 'nativePath': path, 'sourceSha256': digest(original),
                          'sourcePacked': True, 'sourceLoose': False, 'sourcePackageEntry': entry,
                          'sourceCompressedSha256': compressed_digest, 'metadata': metadata}
        if ident in FIXED:
            art, = installed[ident]['frames']
            binary = trusted(installed[ident]).read_bytes()
            fixed_frame, = CODEC['inspect_native'](binary, metadata_only=True)[0]['frames']
            fixed_decoded = CODEC['decode_native_frame'](binary, fixed_frame)
            with Image.open(trusted(art)) as png:
                if fixed_decoded.tobytes() != png.tobytes():
                    raise ValueError(f'Installed boundary decode differs from original reviewed art: {ident}')
            if decoded.getchannel('A').tobytes() != fixed_decoded.getchannel('A').tobytes():
                raise ValueError(f'Fixed boundary alpha differs from the stock geometry: {ident}')
            sides[ident] = fixed_decoded
    return raw, frames, shape, sources, sides, installed


def collect_layout(catalog, client):
    joints, placements, neighbors = Counter(), Counter(), Counter()
    layouts = []
    with ZipFile(ARCHIVE) as archive:
        for evidence in sorted(PARENT['FLOOR']['MAPS'].glob('*.json')):
            doc = read(evidence)
            width, height = (doc['header'][name] for name in ('width', 'height'))
            for layer in doc['layers']:
                cells = layer['values']
                if not TARGETS.intersection(cells):
                    continue
                name = 'map/' + evidence.stem + '.map'
                payload = archive.read(PREFIX + name)
                if (len(cells) != width * height or layer['index'] != 1 or digest(payload) != doc['source']['sha256']
                        or (client and digest((client / name).read_bytes()) != digest(payload))):
                    raise ValueError(f'Actual wall layer or map bytes differ: {name}')
                points = {}
                anchors = []
                for slot, ident in enumerate(cells):
                    if ident not in GROUP:
                        continue
                    x, y = slot % width, slot // width
                    w, h = catalog[ident]['footprintCells']
                    placements[ident] += 1
                    anchors.append([x, y, ident])
                    for dy in range(h):
                        for dx in range(w):
                            px, py = x + dx, y + dy
                            expected = -ident if dx or dy else ident
                            if (px, py) in points or px >= width or py >= height or cells[py * width + px] != expected:
                                raise ValueError(f'Original signed wall extent differs: {name}, {ident}')
                            points[px, py] = (ident, dx, dy, slot)
                for (x, y), (ident, ix, iy, slot) in points.items():
                    for direction, tile, segment in (('right', (x+1, y), iy), ('down', (x, y+1), ix)):
                        neighbor = points.get(tile)
                        if neighbor is not None and neighbor[3] != slot and {ident, neighbor[0]} & TARGETS:
                            other, ox, oy, _ = neighbor
                            joints[direction, ident, segment, other, oy if direction == 'right' else ox] += 1
                    if ident in TARGETS:
                        for direction, nx, ny in (('left',x-1,y), ('right',x+1,y), ('up',x,y-1), ('down',x,y+1)):
                            if (nx, ny) not in points and 0 <= nx < width and 0 <= ny < height:
                                other = abs(cells[ny*width+nx])
                                if other:
                                    neighbors[direction, ident, other] += 1
                layouts.append({'nativePath': name, 'sha256': digest(payload), 'source': record(evidence),
                                'sourceLayer': layer['index'], 'size': [width, height], 'wallAnchors': anchors})
    if {layout['nativePath'] for layout in layouts} != {row['nativePath'] for row in read(LAYOUT_AUDIT)['checkedMineMaps']}:
        raise ValueError('The wall group applies to more maps than the audited coherent cluster')
    return layouts, joints, placements, neighbors


def load_authored_cell(ident, row, size):
    artwork = row['runtimeOriginalArt']
    master = {field: artwork[field] for field in ('file', 'sha256')}
    provenance = {'file': artwork['provenanceRecord'], 'sha256': artwork['provenanceSha256']}
    trusted(provenance)
    provenance_info = read(ROOT / provenance['file'])
    if provenance_info['sha256'] != master['sha256']:
        raise ValueError(f'Wall source provenance mismatch: {ident}')
    with Image.open(trusted(master)) as source:
        image = source.convert('RGBA')
    box = image.getchannel('A').point(lambda value: 255 if value >= 96 else 0).getbbox()
    if box is None:
        raise ValueError(f'Wall has no authored opacity: {ident}')
    artwork_size = image.size
    sample = image.crop(box).convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    trace = {'elementId': ident, 'artwork': master, 'provenance': provenance,
             'existingGenerationRecords': [record(ROOT / path) for path in artwork['generationRecords']],
             'existingArtworkSize': artwork_size, 'inkCropLTRB': box}
    return sample, trace


def outside_column(ident, width, depth):
    return width - 1 - depth if ident == 4047 else depth


def combined_opening(samples):
    openings = []
    for ident in sorted(CUTAWAYS):
        sample, _ = samples[ident]
        alpha = sample.getchannel('A')
        lip = outside_column(ident, sample.width, 1)
        inset = sample.height // 8
        span = range(inset, sample.height - inset)
        runs = [list(rows) for clear, rows in groupby(span, lambda y: alpha.getpixel((lip, y)) < 24) if clear]
        if not runs:
            raise ValueError(f'Original pillar art has no opening along its outer lip: {ident}')
        longest = max(runs, key=len)
        openings.append((longest[0], longest[-1]))
    left, right = openings
    if abs(left[0] - right[0]) > 2 or abs(left[1] - right[1]) > 2:
        raise ValueError('Authored pillar edges disagree on the height of their shared opening')
    return min(left[0], right[0]), max(left[1], right[1])


def own_registration(ident, sample, opening, trace):
    ink = sample.load()
    width, height = sample.size
    matte = Image.new('L', sample.size, 255)
    if ident in CUTAWAYS:
        start, end = opening
        # A bevel opens toward the face, while the inner edge keeps the breaks in its painted outline.
        face, lip, inner = (outside_column(ident, width, depth) for depth in range(3))
        matte_draw = ImageDraw.Draw(matte)
        matte_draw.line((face, start - 2, face, end + 5), fill=0)
        matte_draw.line((lip, start, lip, end), fill=0)
        for y in range(start, end + 1):
            if ink[inner, y][3] < 148:
                matte.putpixel((inner, y), 0)
        trace['authoredOpeningRowsInclusive'] = [start, end]
        trace['matteMethod'] = 'Own outer-lip transparency, tapered masonry face and own inner-edge transparency'
    else:
        trace['matteMethod'] = 'Full opaque masonry grid cell'
    opaque_paint = [(x, y) for y in range(height) for x in range(width) if ink[x, y][3] >= 192]
    if not opaque_paint:
        raise ValueError(f'Original wall art has no opaque material: {ident}')
    output = Image.new('RGBA', sample.size)
    output_map = output.load()
    filled = 0
    for y in range(height):
        for x in range(width):
            if not matte.getpixel((x, y)):
                continue
            if ink[x, y][3] >= 192:
                result = ink[x, y]
            else:
                nearest = min(opaque_paint, key=lambda point: (point[0]-x)**2 + (point[1]-y)**2)
                result = ink[nearest]
                filled += 1
            output_map[x, y] = (*result[:3], 255)
    if filled > matte.histogram()[255] // 8:
        raise ValueError(f'Artwork cannot fill its registered grid window as a narrow edge adjustment: {ident}')
    trace['nearbyOwnArtEdgePixels'] = filled
    return output


def edge_coordinates(contact, group):
    direction, first, a, second, b = contact
    if direction == 'right':
        return [((first, SIZE-1, a*SIZE+i), (second, 0, b*SIZE+i)) for i in range(SIZE)]
    return [((first, a*SIZE+i, group[first].height-1), (second, b*SIZE+i, 0)) for i in range(SIZE)]


def pixel(images, position):
    ident, x, y = position
    return images[ident].getpixel((x, y))


def join_authored_surfaces(original, candidate, joints):
    parent = {}

    def representative(point):
        parent.setdefault(point, point)
        if parent[point] != point:
            parent[point] = representative(parent[point])
        return parent[point]

    for contact in sorted(joints):
        for a, b in edge_coordinates(contact, original):
            color = pixel(original, a)
            if color[3] and color == pixel(original, b):
                first, second = representative(a), representative(b)
                if first != second:
                    parent[first] = second
    classes = defaultdict(list)
    for point in parent:
        classes[representative(point)].append(point)
    corrections = {}
    for points in classes.values():
        pins = {pixel(candidate, point) for point in points if point[0] in FIXED}
        if len(pins) > 1:
            raise ValueError(f'An audited wall contact would require changing installed original boundaries: {points}')
        if pins:
            chosen = next(iter(pins))
        else:
            samples = [pixel(candidate, point) for point in points]
            chosen = tuple(median_low(color[channel] for color in samples) for channel in range(4))
        for point in points:
            if point[0] in TARGETS:
                before = pixel(candidate, point)
                corrections[point] = (chosen, tuple(chosen[channel] - before[channel] for channel in range(3)))
    images = {ident: image.copy() for ident, image in candidate.items()}
    for point, (color, _) in corrections.items():
        ident, x, y = point
        images[ident].putpixel((x, y), color)
    # Ease the small registration into the art on the next two interior pixels.
    influence = defaultdict(list)
    for (ident, x, y), (_, delta) in corrections.items():
        frame = candidate[ident]
        interior = [(x + dx, y + dy, distance) for distance in (1,2)
                    for dx,dy in ((distance,0),(-distance,0),(0,distance),(0,-distance))]
        for tx, ty, distance in interior:
            point = ident, tx, ty
            if (point not in corrections and 0 <= tx < frame.width and 0 <= ty < frame.height
                    and pixel(candidate, point)[3]):
                influence[point].append((3-distance, delta))
    for point, adjustments in influence.items():
        ident, x, y = point
        source = pixel(candidate, point)
        weight = max(5, sum(value for value, _ in adjustments))
        adjusted = tuple(max(0, min(255, source[channel] + round(sum(strength * delta[channel]
            for strength, delta in adjustments) / weight))) for channel in range(3))
        images[ident].putpixel((x,y), (*adjusted,source[3]))
    return images, len(classes)


def assess(original, final, joints):
    records = []
    for contact, occurrences in sorted(joints.items()):
        prior_equal, transparent = 0, 0
        for a, b in edge_coordinates(contact, original):
            old_a, old_b = pixel(original, a), pixel(original,b)
            new_a, new_b = pixel(final,a), pixel(final,b)
            if (old_a[3],old_b[3]) != (new_a[3],new_b[3]):
                raise ValueError(f'Native geometry moved at a deliberate transparent join: {contact}')
            transparent += old_a[3] != old_b[3]
            if old_a[3] and old_a == old_b:
                prior_equal += 1
                if new_a != new_b:
                    raise ValueError(f'Matching native masonry breaks at a source contact: {contact}')
        records.append({'direction':contact[0], 'fromElement':contact[1], 'fromCellSection':contact[2],
                        'toElement':contact[3], 'toCellSection':contact[4], 'actualMapContacts':occurrences,
                        'preservedEqualOpaqueSamples':prior_equal, 'preservedAlphaTransitionSamples':transparent})
    return records


def assess_matte(ident, native, rendered):
    stock_alpha = native.getchannel('A')
    own_alpha = rendered.getchannel('A')
    records = []
    for threshold in (8, 32):
        stock_mask = stock_alpha.point(lambda alpha: 255 if alpha >= threshold else 0)
        own_mask = own_alpha.point(lambda alpha: 255 if alpha >= threshold else 0)
        source_area, drawn_area = stock_mask.histogram()[255], own_mask.histogram()[255]
        source_bounds, drawn_bounds = stock_mask.getbbox(), own_mask.getbbox()
        if (drawn_bounds is None or abs(source_area - drawn_area) > source_area * .12
                or any(abs(a - b) > 1 for a, b in zip(source_bounds, drawn_bounds))):
            raise ValueError(f'Original wall silhouette diverges from the native bounds or area: {ident}, A{threshold}')
        records.append({'threshold': threshold, 'nativeVisiblePixels': source_area, 'authoredVisiblePixels': drawn_area,
                        'nativeBounds': source_bounds, 'authoredBounds': drawn_bounds})
    return records


def contact_sheet(images):
    board = Image.new('RGBA',(690,193*((len(images)+5)//6)),'#39514c')
    text = ImageDraw.Draw(board)
    for i, ident in enumerate(sorted(GROUP)):
        x,y=(i%6)*115,(i//6)*193
        wall=images[ident].resize((80,images[ident].height*2),Image.Resampling.NEAREST)
        board.alpha_composite(wall,(x+17,y+24))
        text.text((x+17,y+6),str(ident),fill='#f4e1ad')
    return board


def contact_overview(images, layouts):
    sheet = Image.new('RGBA',(891,678),'#414f4d')
    labels = ImageDraw.Draw(sheet)
    for i, layout in enumerate(layouts):
        anchors = layout['wallAnchors']
        x0,y0=min(r[0] for r in anchors),min(r[1] for r in anchors)
        x1=max(x+images[eid].width//SIZE for x,_,eid in anchors)
        y1=max(y+images[eid].height//SIZE for _,y,eid in anchors)
        wall = Image.new('RGBA',((x1-x0)*SIZE,(y1-y0)*SIZE),'#384b45')
        for x,y,ident in anchors:
            wall.alpha_composite(images[ident],((x-x0)*SIZE,(y-y0)*SIZE))
        wall.thumbnail((278,308),Image.Resampling.LANCZOS)
        x,y=(i%3)*297,(i//3)*339
        labels.text((x+10,y+7),Path(layout['nativePath']).stem,fill='#f4e1ad')
        sheet.alpha_composite(wall,(x+10,y+23))
    return sheet


def build(check, client):
    catalog = {row['elementId']:row for row in read(PARENT['FLOOR']['PRODUCTION'])['elements']}
    raw, original, shape, sources, sides, installed = native_sources(catalog)
    layouts,joints,placements,neighbors = collect_layout(catalog,client)
    authored, art_records = dict(sides), []
    samples = {ident: load_authored_cell(ident, catalog[ident], original[ident].size) for ident in sorted(TARGETS)}
    opening = combined_opening(samples)
    for ident in sorted(TARGETS):
        sample, trace = samples[ident]
        authored[ident] = own_registration(ident, sample, opening, trace)
        art_records.append(trace)
    result, group_count = join_authored_surfaces(original,authored,joints)
    items, decoded, matte_checks = [], dict(sides), {}
    for ident in sorted(TARGETS):
        encoded, _, [(frame, picture)] = CODEC['replace_frames'](raw[ident],{0:result[ident]})
        if encoded[:68] != raw[ident][:68] or len(encoded) != len(raw[ident]) or frame['frameOffset'] != shape[ident]['frameOffset']:
            raise ValueError(f'Native frame envelope changed: {ident}')
        if picture.getchannel('A').tobytes() != authored[ident].getchannel('A').tobytes():
            raise ValueError(f'Wall seam painting or native encoding changed its authored alpha: {ident}')
        matte_checks[ident] = assess_matte(ident, original[ident], picture)
        source = sources[ident]
        binary = write(HERE / str(ident) / Path(source['nativePath']).name, encoded, check)
        png = write_png(HERE / str(ident) / 'native-00.png',picture,check)
        items.append({**{field:source[field] for field in ('elementId','nativePath','sourceSha256','sourceLoose','sourcePacked')},
                      **binary, 'frames':[{'index':0,**png}]})
        decoded[ident] = picture
    comparisons = assess(original,decoded,joints)
    geometry = {'schemaVersion':1,'upstreamAudit':record(LAYOUT_AUDIT),'fixedManifest':record(FIXED_MANIFEST),
                'placements':dict(sorted(placements.items())),'mapLayouts':layouts,'joinedPixelGroups':group_count,
                'authoredArt':art_records,'alphaValidation':matte_checks,'joins':comparisons,'unjoinedOuterNeighbors':[
                    {'direction':d,'elementId':a,'neighborId':b,'visibleCellContacts':n} for (d,a,b),n in sorted(neighbors.items())]}
    shapes = write_json(HERE / 'source-geometry.json',geometry,check)
    contact = write_png(HERE / 'native-wall-contact.png',contact_sheet(decoded),check)
    composite = write_png(HERE / 'adjacency-preview.png',contact_overview(decoded,layouts),check)
    write_json(HERE / 'manifest.json',{'schemaVersion':1,'purpose':'Original joined mine wall group','geometry':shapes,
               'contact':contact,'mapAdjacencyPreview':composite,'nativeRuntimeVerified':False,'items':items},check)
    print('Walls:',len(items),'placed:',sum(placements[i] for i in TARGETS),'junctions:',sum(joints.values()),
          'original opaque matches:',sum(row['actualMapContacts']*row['preservedEqualOpaqueSamples'] for row in comparisons),
          'preserved alpha transitions:',sum(row['actualMapContacts']*row['preservedAlphaTransitionSamples'] for row in comparisons))
    return items,sources,installed


def build_overlay(directory, base, items, sources, installed, check):
    data,index,entries = package(base)
    by_path = {key(row['path']):row for row in entries}
    for ident in sorted(TARGETS):
        source = sources[ident]
        row = by_path[key(source['nativePath'])]
        before,compressed = READER.unpack_resource(data,row)
        if (row,digest(before),compressed) != (source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError(f'Packed source changed after wall review: {source["nativePath"]}')
    for slot,item in installed.items():
        before,_ = READER.unpack_resource(data,by_path[key(item['nativePath'])])
        if digest(before) != item['sha256']:
            raise ValueError(f'Existing original side boundary at {slot} does not match the fixture source')
    contract = {'schemaVersion':1,'sourceArchiveSha256':digest(ARCHIVE.read_bytes()),
                'sourcePackage':{'sha256':digest(data)},'sourceIndex':{'sha256':digest(index)},
                'items':[sources[ident] for ident in sorted(TARGETS)]}
    proof = write_json(directory / 'source-contract.json',contract,check)
    manifest = directory / 'manifest.json'
    write_json(manifest,{'schemaVersion':1,'purpose':'Original joined mine wall group','sourceContract':proof,'items':items},check)
    return manifest,contract


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--base-data',type=Path)
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--overlay', choices=('joined-walls-fixture-v1','joined-walls-live-v1'), default='joined-walls-fixture-v1')
    args = parser.parse_args()
    if args.fixture and not args.base_data:
        parser.error('--fixture requires the pinned package with the two existing original boundary faces')
    items,sources,installed = build(args.check,args.verify_client)
    if args.base_data:
        manifest,contract = build_overlay(HERE / args.overlay,args.base_data,items,sources,installed,args.check)
        if args.fixture:
            UTIL['fixture'](args.base_data,manifest,contract,args.check)
