"""Encode the original mantis, moss frog and roof spirit using fixed Role27 geometry."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
CREATURES = HERE.parent
ROOT = HERE.parents[2]
GENERATION_SETTINGS = HERE / 'generation-settings.json'
ROLE26 = runpy.run_path(str(CREATURES / 'spring-native-adventure-trio-role26-v1/prepare.py'))
ADVENTURE, FIT, IO, NATIVE, READER, STOCK, TOOLS = (
    ROLE26[key] for key in ('ADVENTURE', 'FIT', 'IO', 'NATIVE', 'READER', 'STOCK', 'TOOLS')
)
fit_cel, gutters, require, source_key = (
    ROLE26[key] for key in ('fit_cel', 'gutters', 'require', 'source_key')
)
DONOR_ROLE = 27
DONOR_CLOTH = 12701
DESIGNS = ((30048, 66, 26601), (30052, 52, 25201), (30054, 53, 25301))
PLACEMENTS = [(1608, 30048, 27, 6, 0), (1609, 30052, 27, 4, 0), (1610, 30054, 27, 4, 0)]
FROZEN_MISSING = {30048: ('trigger',), 30054: ('trigger', 'retreat')}
DIRECTIONS = ('east', 'north', 'west', 'south')
GEOMETRY = {'stand': ((100, 100), 4, 4), 'walk': ((100, 100), 4, 24),
            'trigger': ((100, 100), 1, 20), 'die': ((85, 142), 1, 12)}
ALIASES = {
    'stand': (0, 1, 2, 3),
    'walk': (0, 1, 2, 3, 4, 5, 6, 7, 8, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 18, 22, 23),
    'trigger': (0, 0, 2, 2, 2, 5, 6, 7, 8, 9, 10, 9, 8, 9, 8, 9, 8, 9, 18, 19),
    'die': (0, 1, 2, 3, 4, 5, 6, 6, 8, 9, 10, 11),
}
TRIGGER_CELS = {0: 0, 2: 2, 5: 1, 6: 3, 7: 5, 8: 4, 9: 6, 10: 7, 18: 7, 19: 8}
MOVEMENT_REFERENCES = {
    30048: CREATURES / 'spring-native-paper-bamboo-role127-v1/30081-half1.png',
    30052: CREATURES / 'spring-native-adventure-pair-role72-v1/30056-half1.png',
    30054: CREATURES / 'spring-native-jade-seal-role30-v1/movement-master.png',
}
EARLIER_PAIR = CREATURES / 'spring-native-adventure-pair-role74-113-v1'


def read_sheet(entity, action, layout, references, check):
    stem = f'{entity}-{action}'
    path = HERE / f'{stem}.png'
    prompt = HERE / f'{stem}-prompt.txt'
    tool_record = HERE / f'{stem}-tool-output.txt'
    tool_result = tool_record.read_text(encoding='ascii').strip()
    require(re.fullmatch(r'exec-[a-f0-9-]{36}\.png', tool_result), f'Missing generation output filename for {stem}')
    identity = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    columns, rows = layout
    cels = [None] * (columns * rows)
    with Image.open(path) as image:
        require(image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                f'Expected a true alpha sheet for {stem}')
        alpha = image.getchannel('A')
        gutter_alpha = 18 if action == 'retreat' else 48
        support = alpha.point(lambda opacity: 255 if opacity >= gutter_alpha else 0)
        x_edges = gutters(support.getprojection()[0], columns)
        y_edges = []
        for column, (left, right) in enumerate(zip(x_edges, x_edges[1:])):
            cuts = gutters(support.crop((left, 0, right, image.height)).getprojection()[1], rows)
            y_edges.append(cuts)
            for row, (top, bottom) in enumerate(zip(cuts, cuts[1:])):
                tile = image.crop((left, top, right, bottom))
                tile_alpha = tile.getchannel('A').point(lambda opacity: opacity if opacity >= 18 else 0)
                bounds = tile_alpha.getbbox()
                require(bounds and min(*bounds[:2], tile.width-bounds[2], tile.height-bounds[3]) >= 1,
                        f'Incomplete silhouette in {stem} at row {row}, col {column}')
                cel = tile.crop(bounds)
                cel.putalpha(tile_alpha.crop(bounds))
                l, t, r, b = bounds
                cels[row * columns + column] = (cel, [left+l, top+t, left+r, top+b])
        resolution = list(image.size)
    receipt = path.with_suffix('.png.generation.json')
    previous = json.loads(receipt.read_bytes()) if receipt.exists() else {}
    generated_at = previous.get('generatedAt')
    if not generated_at:
        cached = list((Path.home() / '.codex/generated_images').glob(f'*/{tool_result}'))
        require(len(cached) == 1 and IO['digest'](cached[0].read_bytes()) == IO['digest'](path.read_bytes()),
                f'Missing matching cache evidence for {stem}')
        generated_at = datetime.fromtimestamp(cached[0].stat().st_mtime, timezone.utc).isoformat(timespec='seconds')
    purposes = ('formal creature identity', 'north stepping edit target', 'matching painted motion and style')
    if action != 'north-exchange':
        purposes = ('formal creature identity', 'matching painted motion and style')
    IO['json_write'](receipt, {
        **IO['record'](path), 'tool': 'image_gen', 'route': 'built-in',
        'generatedAt': generated_at, 'width': resolution[0], 'height': resolution[1], 'format': 'PNG',
        'configSnapshot': json.loads(GENERATION_SETTINGS.read_bytes()),
        'submittedParameters': {'model': None, 'quality': None, 'transparent_background': True},
        'actualModel': None, 'actualQuality': None,
        'unverifiedReason': 'Host-managed tool did not disclose the model or quality.',
        'evidence': {'toolOutput': tool_result, 'record': IO['record'](tool_record),
                     'timestampSource': 'SHA-256-matched host result file modification time in UTC'},
        'columnEdges': x_edges, 'rowEdgesByColumn': y_edges, 'prompt': IO['record'](prompt),
        'references': [{**IO['record'](file), 'purpose': purpose}
                       for file, purpose in zip((identity, *references), purposes, strict=True)],
    }, check)
    return cels


def read_art(entity, check, supplemental):
    movement = (MOVEMENT_REFERENCES[entity],)
    actions = {'half1': ((4, 3), movement), 'half2': ((4, 3), movement),
               'trigger': ((3, 3), (EARLIER_PAIR / '30046-idle.png',)),
               'retreat': ((4, 3), (EARLIER_PAIR / '30046-retreat.png',))}
    if entity in (30048, 30052):
        actions['north-exchange'] = ((2, 1), (HERE / f'{entity}-half2.png', HERE / f'{entity}-half1.png'))
    added = FROZEN_MISSING.get(entity, ())
    return {action: read_sheet(entity, action, layout, references,
                               check or (supplemental and action not in added))
            for action, (layout, references) in actions.items()
            if supplemental or action not in added}


def action_cel(art, action, index):
    if action == 'stand':
        atlas, cell = 'half1', index
    elif action == 'walk':
        direction, phase = divmod(index, 6)
        if 'north-exchange' in art and direction == 1 and phase in (4, 5):
            atlas, cell = 'north-exchange', phase - 4
        else:
            atlas, cell = ('half1' if phase < 3 else 'half2'), (phase % 3) * 4 + direction
    elif action == 'trigger':
        atlas, cell = 'trigger', TRIGGER_CELS[index]
    else:
        atlas, cell = 'retreat', index
    image, bounds = art[atlas][cell]
    return image, {'atlas': atlas, 'cell': cell, 'cropLTRB': bounds,
                   'operation': 'crop, fit to original alpha envelope and encode native frame'}


def source_roles():
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    placements = [tuple(row) for row in audit['placements'] if row[2] == DONOR_ROLE
                  or row[1] in {entity for entity, _, _ in DESIGNS}]
    require(placements == PLACEMENTS, 'Unexpected Role27 population or alternate role')
    row, = [entry for entry in audit['imageRoles'] if entry['imageId'] == DONOR_ROLE]
    path = f'object/cloth/cloth{DONOR_CLOTH}_'
    actions = (*GEOMETRY, 'cry', 'lose')
    require(set(row['presentRecipeResources']) == {path + action + '.img' for action in actions}
            and set(row['absentRecipeResources']) == {path + action + '.img' for action in ('wait', 'win')},
            'Unexpected Role27 recipe coverage')
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    sources = {action: READER.unpack_resource(package, stock[path + action + '.img'])[0] for action in actions}
    require(sources['cry'] == sources['lose'] == sources['die'], 'Original Role27 retreat files diverged')
    return sources


def apply_frog_echo_opacity(image, original):
    """Keep the painted detached echo and use the donor's game-time opacity."""
    alpha = image.getchannel('A')
    gap = next((y for y, occupied in enumerate(alpha.getprojection()[1]) if y and not occupied), None)
    require(gap is not None, 'Expected the late frog echo to be separated from the grounded body')
    donor_alpha = original.getchannel('A')
    top_quarter = donor_alpha.crop((0, 0, original.width, original.height // 4))
    opacity = top_quarter.getextrema()[1]
    # Scale the detached echo's alpha for export, preserving the source PNG and body alpha.
    echo = alpha.crop((0, 0, image.width, gap)).point(lambda value: round(value * opacity / 255))
    alpha.paste(echo, (0, 0))
    result = image.copy()
    result.putalpha(alpha)
    return result, opacity


def make_bank(folder, cloth, action, raw, art, check):
    meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    frames = meta['frames']
    size, directions, count = GEOMETRY[action]
    require((tuple(meta['declaredCanvas']), meta['directions'], len(frames)) == (size, directions, count)
            and all(not frame['empty'] and frame['pixelMode'] == 3 for frame in frames),
            f'Unexpected native Role27 geometry for {action}')
    aliases, replacement, trace = {}, {}, []
    for frame in frames:
        index = frame['index']
        original = NATIVE['decode_native_frame'](raw, frame)
        leader = aliases.setdefault(source_key(original, frame), index)
        require(ALIASES[action][index] == leader, f'Fixed Role27 alias changed at {action} {index}')
        if leader == index:
            image, selected = action_cel(art, action, index)
            if cloth == 25201 and action == 'die' and index >= 8:
                image, opacity = apply_frog_echo_opacity(image, original)
                selected['detachedEchoOpacity'] = opacity
            replacement[index] = fit_cel(image, original)
            trace.append({'index': index, **selected})
        else:
            replacement[index] = replacement[leader]
            trace.append({'index': index, 'samePoseAs': leader})

    packed, _, decoded = NATIVE['replace_frames'](raw, replacement)
    final, _ = NATIVE['inspect_native'](packed, metadata_only=True)
    require(len(packed) == len(raw) and IO['framing'](raw, frames) == IO['framing'](packed, final['frames']),
            f'Role27 {action} changed the native envelope')
    columns = 4 if action == 'stand' else 6
    width, height = size
    contact = Image.new('RGBA', (width * columns, height * ((count+columns-1)//columns)), '#284033')
    labels = ImageDraw.Draw(contact)
    seen, previews = {}, []
    for frame, result in decoded:
        index = frame['index']
        leader = seen.setdefault(source_key(result, frame), index)
        alpha = IO['alpha'](result, 32)
        require(leader == ALIASES[action][index] and alpha['visiblePixels'],
                f'Role27 {action} slot {index} lost paint or altered its repetition')
        dx, dy = frame['frameOffset']
        x, y = index % columns * width, index // columns * height
        contact.alpha_composite(result, (x+dx, y+dy))
        direction = DIRECTIONS[index if action == 'stand' else index // 6] if action in ('stand', 'walk') else 'south'
        labels.text((x+3, y+3), f'{direction} {index:02}', fill='#fff2ca')
        preview = IO['png_write'](folder / action / f'{index:02}.png', result, check)
        previews.append({'index': index, **preview})
        trace[index]['nativeOffset'] = [dx, dy]
        trace[index]['direction'] = direction
        trace[index]['visibleBounds'] = alpha['bounds']
    recorded = IO['write'](folder / f'cloth{cloth}_{action}.img', packed, check)
    board = IO['png_write'](folder / f'{action}-contact.png', contact, check)
    return {**recorded, 'frames': previews}, {'donorSha256': IO['digest'](raw), 'grid': board, 'art': trace}


def compile_art(check, *, supplemental=False):
    output = HERE
    designs = DESIGNS
    if supplemental:
        output = HERE / 'supplemental'
        designs = [design for design in DESIGNS if design[0] in FROZEN_MISSING]
        required = [f'{npc}-{action}{suffix}' for npc, actions in FROZEN_MISSING.items()
                    for action in actions for suffix in ('.png', '-prompt.txt', '-tool-output.txt')]
        missing = [name for name in required if not (HERE / name).is_file()]
        if missing:
            raise SystemExit('Missing supplemental artwork or provenance: ' + ', '.join(missing))
    sources = source_roles()
    plans, witnesses = [], []
    for npc, role, cloth in designs:
        art = read_art(npc, check, supplemental)
        folder = output / str(role)
        banks, actions = {}, {}
        for action in GEOMETRY:
            if action == 'trigger' and 'trigger' not in art:
                continue
            if action == 'die' and 'retreat' not in art:
                continue
            banks[action], actions[action] = make_bank(folder, cloth, action, sources[action], art, check)
        standing = [entry['sha256'] for entry in banks['stand']['frames']]
        moving = [entry['sha256'] for entry in banks['walk']['frames'][::6]]
        require(standing == moving, 'Role27 standing state diverged from the first movement frame')
        maps = {str(map_id): count for map_id, entity, _, count, _ in PLACEMENTS if entity == npc}
        if 'die' in banks:
            for alias in ('cry', 'lose'):
                banks[alias] = banks['die']
                actions[alias] = {'sameAs': 'die', 'donorSha256': IO['digest'](sources[alias])}
        missing = [name for name in ('trigger', 'retreat') if name not in art]
        if not missing:
            plans.append({'npcId': npc, 'sourceImageId': DONOR_ROLE, 'privateImageId': role,
                          'privateCloth': cloth, 'maps': maps, 'frames': banks})
        witnesses.append({'npcId': npc, 'privateImageId': role, 'maps': maps, 'positions': actions,
                          'missingAtlases': [f'{npc}-{name}.png' for name in missing]})
    manifest = output / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': plans}, check)
    IO['json_write'](output / 'render-evidence.json', {'schemaVersion': 1, 'render': witnesses}, check)
    _, _, _, maps, rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} native destinations, {sum(row["nonemptyPositions"] for row in rows)} occupied slots, '
          f'{len(maps)} battlefields, {sum(sum(plan["maps"].values()) for plan in plans)} map placements')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--supplemental', action='store_true',
                        help='build the mantis and roof spirit in a separate appearance manifest')
    args = parser.parse_args()
    compile_art(args.check, supplemental=args.supplemental)
