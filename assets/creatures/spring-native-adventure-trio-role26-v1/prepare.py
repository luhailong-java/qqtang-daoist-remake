"""Compose three original adventure characters on the native cloth12601 action slots."""

import argparse
import json
from pathlib import Path
import re
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
CREATURES = HERE.parent
LANTERN = CREATURES / 'spring-native-lotus-lantern-role126-v1'
PIPELINE = runpy.run_path(str(LANTERN / 'prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS, SHARED = (
    PIPELINE[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'SHARED')
)
NATIVE = SHARED['NATIVE']
require = SHARED['require']
DONOR_ROLE = 26
DONOR_CLOTH = 12601
DESIGNS = ((30047, 63, 26301), (30050, 64, 26401), (30053, 65, 26501))
SOURCE_SHAPES = {'stand': (4, (100, 100), 4, 4), 'walk': (4, (100, 100), 24, 17),
                 'trigger': (1, (100, 100), 21, 10), 'die': (1, (85, 142), 12, 12)}
TRIGGER_CELS = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 2, 6: 3, 7: 4, 9: 5, 10: 4}
WALK_ROWS = (0, 1, 2, 2, 2, 1)
VIEW_COLUMNS = {30047: (2, 1, 0, 3)}
VIEW_ROWS = {(30047, 2): (0, 2, 1, 1, 1, 2)}
# This soft echo has an empty band inside its shape. Cut between the body and the next echo.
RETREAT_ROW_CUTS = {(30050, 3): (None, 655)}
MOTION_REFERENCES = {
    30047: CREATURES / 'spring-native-paper-bamboo-role127-v1/30081-half1.png',
    30050: LANTERN / '30079-half1.png',
    30053: LANTERN / '30078-half1.png',
}
REACTION_REFERENCE = CREATURES / 'spring-native-adventure-pair-role74-113-v1/30046-idle.png'
RETREAT_REFERENCE = CREATURES / 'spring-native-adventure-pair-role74-113-v1/30046-retreat.png'


def gutters(projection, count, manual_cuts=()):
    # The source painting can offset rows to give the rising echo more room.
    length = len(projection)
    radius = length // (4 * count)
    edges = [0]
    for col in range(1, count):
        guide = length * col // count
        manual = manual_cuts[col-1] if manual_cuts else None
        candidates = (manual,) if manual is not None else range(guide-radius, guide+radius+1)
        clear = (index for index in candidates if not projection[index-1] and not projection[index])
        boundary = min(clear, key=lambda index: abs(index-guide), default=None)
        require(boundary is not None, 'No clear alpha gutter between two authored poses')
        edges.append(boundary)
    return [*edges, length]


def read_sheet(entity, action, layout, reference, check):
    stem = f'{entity}-{action}'
    path = HERE / f'{stem}.png'
    prompt = HERE / f'{stem}-prompt.txt'
    tool_result = (HERE / f'{stem}-tool-output.txt').read_text(encoding='ascii').strip()
    require(re.fullmatch(r'exec-[a-f0-9-]{36}\.png', tool_result), f'Expected an actual image result for {stem}')
    identity = HERE.parents[2] / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    columns, rows = layout
    cels = [None] * (columns * rows)
    with Image.open(path) as image:
        require(image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                f'Expected true alpha for {stem}')
        support = image.getchannel('A').point(lambda opacity: 255 if opacity >= 72 else 0)
        x_edges = gutters(support.getprojection()[0], columns)
        y_edges = []
        for column, (left, right) in enumerate(zip(x_edges, x_edges[1:])):
            column_support = support.crop((left, 0, right, image.height))
            manual_cuts = RETREAT_ROW_CUTS.get((entity, column), ()) if action == 'retreat' else ()
            cuts = gutters(column_support.getprojection()[1], rows, manual_cuts)
            y_edges.append(cuts)
            for row, (top, bottom) in enumerate(zip(cuts, cuts[1:])):
                tile = image.crop((left, top, right, bottom))
                box = support.crop((left, top, right, bottom)).getbbox()
                require(box and min(*box[:2], tile.width-box[2], tile.height-box[3]) >= 1,
                        f'Incomplete silhouette in {stem} cel {row}/{column}')
                crop = [left+box[0], top+box[1], left+box[2], top+box[3]]
                cel = tile.crop(box)
                cel.putalpha(cel.getchannel('A').point(lambda opacity: opacity if opacity >= 18 else 0))
                cels[row * columns + column] = (cel, crop)
        size = list(image.size)
    IO['json_write'](path.with_suffix('.png.generation.json'), {
        **IO['record'](path), 'provider':'built-in image_gen', 'reportedModel':None, 'reportedQuality':None,
        'size':size, 'toolOutput':tool_result, 'transparentBackgroundRequested':True,
        'columnEdges':x_edges, 'rowEdgesByColumn':y_edges, 'prompt':IO['record'](prompt),
        'references':[IO['record'](identity), IO['record'](reference)],
    }, check)
    return cels


def read_art(entity, check):
    sources = {'move': ((4, 3), MOTION_REFERENCES[entity]), 'trigger': ((3, 2), REACTION_REFERENCE),
               'retreat': ((4, 3), RETREAT_REFERENCE)}
    return {name: read_sheet(entity, name, layout, reference, check)
            for name, (layout, reference) in sources.items()}


def action_cel(art, entity, action, index):
    views = VIEW_COLUMNS.get(entity, (0, 1, 2, 3))
    if action == 'stand':
        atlas, cell = 'move', views[index]
    elif action == 'walk':
        direction, phase = divmod(index, 6)
        rows = VIEW_ROWS.get((entity, direction), WALK_ROWS)
        atlas, cell = 'move', rows[phase] * 4 + views[direction]
    elif action == 'trigger':
        atlas, cell = 'trigger', TRIGGER_CELS[index]
    elif index == 0:
        atlas, cell = 'move', 3
    else:
        atlas, cell = 'retreat', index
    image, crop = art[atlas][cell]
    return image, {'atlas': atlas, 'cell': cell, 'cropLTRB': crop}


def fit_cel(image, donor):
    left, top, right, bottom = IO['alpha'](donor, 8)['bounds']
    cel = ImageOps.contain(image.convert('RGBa'), (right - left, bottom - top),
                          Image.Resampling.LANCZOS).convert('RGBA')
    result = Image.new('RGBA', donor.size)
    result.paste(cel, (left + (right - left - cel.width) // 2, bottom - cel.height))
    return result


def source_key(image, frame):
    return (*frame['frameOffset'], image.size, IO['digest'](image.tobytes()))


def make_bank(folder, entity, cloth, action, raw, art, check):
    meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    frames = meta['frames']
    directions, size, count, unique = SOURCE_SHAPES[action]
    require((meta['directions'], tuple(meta['declaredCanvas']), len(frames)) == (directions, size, count)
            and all(not f['empty'] and f['pixelMode'] == 3 for f in frames),
            f'Unexpected original Role26 slot layout for {action}')
    leaders, replacement, trace = {}, {}, []
    for frame in frames:
        index = frame['index']
        original = NATIVE['decode_native_frame'](raw, frame)
        leader = leaders.setdefault(source_key(original, frame), index)
        if leader == index:
            image, selected = action_cel(art, entity, action, index)
            replacement[index] = fit_cel(image, original)
            trace.append({'index': index, **selected})
        else:
            replacement[index] = replacement[leader]
            trace.append({'index': index, 'samePoseAs': leader})

    require(len(leaders) == unique, f'Unexpected native repetition in {action}')
    packed, _, decoded = NATIVE['replace_frames'](raw, replacement)
    final, _ = NATIVE['inspect_native'](packed, metadata_only=True)
    require(len(packed) == len(raw) and IO['framing'](raw, frames) == IO['framing'](packed, final['frames']),
            f'Role26 {action} changed the native envelope')
    if action == 'stand':
        columns = 4
    elif action == 'walk':
        columns = 6
    else:
        columns = 12
    width, height = size
    canvas = Image.new('RGBA', (width * columns, height * ((count+columns-1)//columns)), '#284033')
    labels = ImageDraw.Draw(canvas)
    seen, previews = {}, []
    for frame, result in decoded:
        index = frame['index']
        leader = seen.setdefault(source_key(result, frame), index)
        require(leader == trace[index].get('samePoseAs', index) and IO['alpha'](result, 32)['visiblePixels'],
                f'Role26 {action} slot {index} lost paint or altered its repetition')
        dx, dy = frame['frameOffset']
        x, y = (index % columns) * width, (index // columns) * height
        canvas.alpha_composite(result, (x+dx, y+dy))
        labels.text((x+3,y+3), f'{action} {index:02}', fill='#fff2ca')
        preview = IO['png_write'](folder / action / f'{index:02}.png',result,check)
        previews.append({'index':index,**preview})
        trace[index]['nativeOffset'] = [dx,dy]
        trace[index]['visibleBounds'] = IO['alpha'](result,32)['bounds']
    recorded = IO['write'](folder/f'cloth{cloth}_{action}.img',packed,check)
    grid = IO['png_write'](folder/f'{action}-contact.png',canvas,check)
    return {**recorded, 'frames':previews}, {'donorSha256':IO['digest'](raw),'grid':grid,'art':trace}


def compile_art(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    sources = {action:READER.unpack_resource(package, stock[f'object/cloth/cloth{DONOR_CLOTH}_{action}.img'])[0]
               for action in ('stand','walk','trigger','die','cry','lose')}
    require(sources['die'] == sources['cry'] == sources['lose'], 'The original defeat, cry and loss banks no longer share bytes')
    plans, witnesses = [], []
    for npc, role, cloth in DESIGNS:
        art = read_art(npc, check)
        folder = HERE / str(role)
        banks, actions = {}, {}
        for action in ('stand','walk','trigger','die'):
            banks[action], actions[action] = make_bank(folder, npc, cloth, action, sources[action], art, check)
        stills = [entry['sha256'] for entry in banks['stand']['frames']]
        moving = [entry['sha256'] for entry in banks['walk']['frames'][::6]]
        require(stills == moving and stills[3] == banks['die']['frames'][0]['sha256'],
                'Standing no longer matches the first native movement and defeat picture')
        for alias in ('cry','lose'):
            banks[alias] = banks['die']
            actions[alias] = {'sameAs':'die', 'donorSha256':IO['digest'](sources[alias])}
        maps = {str(mid):count for mid,entity,donor,count,_ in audit['placements'] if (entity,donor) == (npc,DONOR_ROLE)}
        plans.append({'npcId':npc,'sourceImageId':DONOR_ROLE,'privateImageId':role,'privateCloth':cloth,'maps':maps,'frames':banks})
        witnesses.append({'npcId':npc,'privateImageId':role,'maps':maps,'positions':actions})
    manifest = HERE/'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':plans},check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'render':witnesses},check)
    _,_,_,maps,rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} paths, {sum(row["nonemptyPositions"] for row in rows)} native drawing positions, {len(maps)} battlefields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    compile_art(parser.parse_args().check)
