"""Compile two original character identities on the shared cloth17401 animation layout."""

import argparse
import json
from math import sqrt
from pathlib import Path
import re
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WALK_STYLE = HERE.parent / 'spring-native-adventure-pair-role140-v1'
RETREAT_STYLE = HERE.parent / 'spring-native-jade-book-chest-role73-v1/retreat-master.png'
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-moss-civet-role128-v1/prepare.py'))
ADVENTURE, FIT, IO, NATIVE, READER, STOCK, TOOLS = (
    SHARED[key] for key in ('ADVENTURE', 'FIT', 'IO', 'NATIVE', 'READER', 'STOCK', 'TOOLS')
)
require = SHARED['require']
DONOR_CLOTH = 17401
DESIGNS = ((30046, 74, 95, 29501), (30065, 113, 182, 38201))
RETREAT_LEADERS = (0, 1, 0, 1, 0, 0, *range(6, 15), None)


def art_references(entity, action):
    identity = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    rhythm = RETREAT_STYLE if action == 'retreat' else WALK_STYLE / f'30099-{action}.png'
    if entity == 30046:
        directory = HERE.parent / 'spring-native-moth-and-toad-shared-role75-111-v1/30045'
        material = directory / ('frontal-master.png' if action == 'idle' else 'profile-master.png')
    else:
        directory = HERE.parent / 'spring-native-copper-furnace-tortoise-role102-v1'
        material = directory / ('s-master.png' if action == 'idle' else 'e-master.png')
    return (identity, rhythm, material)


def grid_cels(entity, action, check):
    stem = f'{entity}-{action}'
    path = HERE / f'{stem}.png'
    prompt = HERE / f'{stem}-prompt.txt'
    receipt = (HERE / f'{stem}-tool-output.txt').read_text(encoding='ascii').strip()
    require(re.fullmatch(r'exec-[a-f0-9-]{36}\.png', receipt), f'No original image receipt for {stem}')
    columns, rows = (3, 2) if action == 'idle' else (3, 3)
    cels = []
    with Image.open(path) as image:
        require(image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                f'Expected genuine transparency for {stem}')
        row_edges = [image.height * row // rows for row in range(rows+1)]
        if stem == '30046-retreat' and image.size == (1262,1246):
            row_edges[1] = 491
        for row in range(rows):
            for column in range(columns):
                x, y = image.width * column // columns, row_edges[row]
                tile = image.crop((x, y, image.width * (column + 1) // columns, row_edges[row+1]))
                opacity = tile.getchannel('A')
                box = opacity.point(lambda value:255 if value >= 72 else 0).getbbox()
                require(box and min(*box[:2], tile.width-box[2], tile.height-box[3]) >= 1,
                        f'{stem} cel {row}/{column} is empty or extends across the grid')
                cel = tile.crop(box)
                cel.putalpha(opacity.crop(box).point(lambda value:value if value >= 18 else 0))
                cels.append((cel, [x+box[0], y+box[1], x+box[2], y+box[3]]))
        size = list(image.size)
    IO['json_write'](path.with_suffix('.png.generation.json'), {
        **IO['record'](path), 'provider':'built-in image_gen', 'reportedModel':None,
        'reportedQuality':None, 'size':size, 'rowEdges':row_edges, 'toolOutput':receipt, 'transparentBackgroundRequested':True,
        'prompt':IO['record'](prompt), 'references':[IO['record'](reference) for reference in art_references(entity, action)],
    }, check)
    return cels


def idle(art, _direction, phase, _tilt):
    image, crop = art['idle'][phase]
    return image, {'atlas':'idle', 'cell':phase, 'cropLTRB':crop}


def walk(art, direction, phase, tilt):
    if direction == 3:
        return idle(art, direction, phase, tilt)
    name = 'half1' if phase < 3 else 'half2'
    index = phase % 3 * 3 + direction
    image, crop = art[name][index]
    return image, {'atlas':name, 'cell':index, 'cropLTRB':crop}


def fit_retreat(painting, old, index):
    left, top, right, bottom = IO['alpha'](old, 8)['bounds']
    art = ImageOps.contain(painting.convert('RGBa'), (right-left, bottom-top), Image.Resampling.LANCZOS)
    if index >= 9:
        old_area = IO['alpha'](old, 32)['visiblePixels']
        new_area = IO['alpha'](art.convert('RGBA'), 32)['visiblePixels']
        if new_area > old_area:
            scale = sqrt(old_area / new_area)
            art = art.resize((max(1, round(art.width*scale)), max(1, round(art.height*scale))), Image.Resampling.LANCZOS)
    picture = Image.new('RGBA', old.size)
    x = left + (right-left-art.width)//2
    y = top + (bottom-top-art.height)//2 if index >= 9 else bottom-art.height
    picture.paste(art.convert('RGBA'), (x, y))
    return picture


def compose_retreat(path, resource, original, art, check):
    source, _ = NATIVE['inspect_native'](original, metadata_only=True)
    slots = source['frames']
    require(source['declaredCanvas'] == [100,100] and source['directions'] == 1 and len(slots) == 16,
            'Role74/113 retreat bank has an unexpected native shape')
    output, evidence, aliases = {}, [], {}
    for frame in slots:
        index = frame['index']
        if frame['empty']:
            require(RETREAT_LEADERS[index] is None, 'The native empty retreat slot moved')
            evidence.append({'index':index,'empty':True})
            continue
        old = NATIVE['decode_native_frame'](original, frame)
        identity = (tuple(frame['frameOffset']), old.size, IO['digest'](old.tobytes()))
        leader = aliases.setdefault(identity, index)
        require(leader == RETREAT_LEADERS[index] and frame['pixelMode'] == 3, 'Original retreat aliases differ')
        if leader != index:
            output[index] = output[leader]
            evidence.append({'index':index, 'samePoseAs':leader})
            continue
        atlas, cell = ('idle', 0) if index < 6 else ('retreat', index-6)
        painting, crop = art[atlas][cell]
        flash = 14 if index == 1 else 0
        if flash:
            # Match the donor's brief neutral brightening on the second position.
            *colors, alpha = painting.split()
            bright = [channel.point(lambda value: min(255, value+flash)) for channel in colors]
            painting = Image.merge('RGBA', (*bright, alpha))
        output[index] = fit_retreat(painting, old, index)
        evidence.append({'index':index,'atlas':atlas,'cell':cell,'cropLTRB':crop,'flashGain':flash})

    replacement, _, decoded = NATIVE['replace_frames'](original, output)
    final, _ = NATIVE['inspect_native'](replacement, metadata_only=True)
    require([entry['index'] for entry in final['frames'] if entry['empty']] == [15]
            and len(original) == len(replacement)
            and IO['framing'](original,[frame for frame in slots if not frame['empty']])
            == IO['framing'](replacement,[frame for frame in final['frames'] if not frame['empty']]),
            'Retreat slot geometry or absence mark changed')
    contact = Image.new('RGBA', (800,200), '#263f35')
    draw = ImageDraw.Draw(contact)
    seen, previews = {}, []
    for frame, picture in decoded:
        i = frame['index']
        dx, dy = frame['frameOffset']
        leader = seen.setdefault((dx,dy,picture.size,IO['digest'](picture.tobytes())), i)
        require(leader == RETREAT_LEADERS[i] and IO['alpha'](picture,32)['visiblePixels'] > 0,
                f'Retreat frame {i} lost painted content or native aliases')
        x, y = i % 8 * 100, i // 8 * 100
        contact.alpha_composite(picture, (x+dx,y+dy))
        draw.text((x+3,y+3), f'die {i:02}', fill='#ffefd5')
        previews.append({'index':i,**IO['png_write'](path/'die'/f'{i:02}.png',picture,check)})
        evidence[i]['alpha'] = IO['alpha'](picture,32)
    draw.text((703,103),'die 15 (empty)',fill='#ffefd5')
    bank = IO['write'](path/resource,replacement,check)
    grid = IO['png_write'](path/'die-contact.png',contact,check)
    return {**bank,'frames':previews}, {'donorSha256':IO['digest'](original),'grid':grid,'art':evidence}


def compile_art(check):
    catalog = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    originals = {action:READER.unpack_resource(package,stock[f'object/cloth/cloth{DONOR_CLOTH}_{action}.img'])[0]
                 for action in ('stand','walk','die')}
    plans, witnesses = [], []
    for npc, donor_role, private, cloth in DESIGNS:
        art = {action:grid_cels(npc,action,check) for action in ('idle','half1','half2','retreat')}
        path = HERE / str(private)
        banks, positions = {}, {}
        for action, choose in (('stand',idle),('walk',walk)):
            banks[action],positions[action] = SHARED['make_bank'](
                path,f'cloth{cloth}_{action}.img',(action,DONOR_CLOTH),originals[action],art,check,choose,True)
        require([file['sha256'] for file in banks['stand']['frames']] ==
                [file['sha256'] for file in banks['walk']['frames'][18:]], 'South walk and idle no longer match')
        banks['die'],positions['die'] = compose_retreat(path,f'cloth{cloth}_die.img',originals['die'],art,check)
        maps = {str(mid):count for mid,entity,role,count,_ in catalog['placements'] if (entity,role) == (npc,donor_role)}
        plans.append({'npcId':npc,'sourceImageId':donor_role,'privateImageId':private,
                      'privateCloth':cloth,'maps':maps,'frames':banks})
        witnesses.append({'npcId':npc,'sourceImageId':donor_role,'privateImageId':private,'maps':maps,'positions':positions})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':plans},check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'render':witnesses},check)
    _,_,_,maps,rows = ADVENTURE['load'](manifest)
    print(f'{len(rows)} banks, {sum(row["nonemptyPositions"] for row in rows)} visible slots, {len(maps)} battlefields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    compile_art(parser.parse_args().check)
