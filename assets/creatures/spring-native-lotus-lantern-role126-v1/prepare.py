"""Compile two independent animated Daoist spirits for the native Role126 donor."""

import argparse
import json
from pathlib import Path
import re
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
MOSS = HERE.parent / 'spring-native-moss-civet-role128-v1'
SHARED = runpy.run_path(str(MOSS / 'prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS = (SHARED[key] for key in ('ADVENTURE','FIT','IO','READER','STOCK','TOOLS'))
require = SHARED['require']
ROOT = HERE.parents[2]
DESIGNS = ((30078, 155, 35501), (30079, 156, 35601))


def record_generation(source, size, references, check):
    stem = source.stem
    prompt = source.with_name(stem+'-prompt.txt')
    output = source.with_name(stem+'-tool-output.txt')
    provider_filename = output.read_text(encoding='ascii').strip()
    require(re.fullmatch(r'exec-[a-f0-9-]{36}\.png', provider_filename), f'Missing original image receipt for {stem}')
    IO['json_write'](source.with_suffix('.png.generation.json'),{**IO['record'](source),
        'provider':'built-in image_gen','reportedModel':None,'reportedQuality':None,
        'toolOutput':provider_filename,'transparentBackgroundRequested':True,'size':list(size),
        'prompt':IO['record'](prompt),'references':[IO['record'](path) for path in references]},check)


def sheet(entity, name, check, *, folder=HERE, grid=None, reference=None, references=None,
          row_cuts=None, col_cuts=None, minimum_alpha=18):
    stem = f'{entity}-{name}'
    source = folder / (stem+'.png')
    identity = ROOT / f'assets/maps/exploration/creatures/{entity}-master-v1.png'
    if references is None:
        if reference is None:
            reference = {'half1': MOSS/'30082-move.png', 'half2': MOSS/'30082-repair.png',
                         'idle': HERE/f'{entity}-half1.png'}[name]
        references = (identity, reference)
    with Image.open(source) as image:
        require(image.mode == 'RGBA' and image.getchannel('A').getextrema()[0] == 0,
                f'No true alpha in returned sheet {stem}')
        cols, rows = grid or ((3,2) if name == 'idle' else (4,3))
        edges = row_cuts or [image.height*row//rows for row in range(rows+1)]
        horizontal = col_cuts or [image.width*col//cols for col in range(cols+1)]
        require(len(edges) == rows+1 and edges[0] == 0 and edges[-1] == image.height and
                all(start < end for start, end in zip(edges, edges[1:])), f'Invalid row boundaries for {stem}')
        require(len(horizontal) == cols+1 and horizontal[0] == 0 and horizontal[-1] == image.width and
                all(start < end for start, end in zip(horizontal, horizontal[1:])), f'Invalid column boundaries for {stem}')
        cells = []
        for row in range(rows):
            for col in range(cols):
                left, top = horizontal[col], edges[row]
                tile = image.crop((left,top,horizontal[col+1],edges[row+1]))
                alpha = tile.getchannel('A')
                box = alpha.point(lambda value:255 if value>=max(72,minimum_alpha) else 0).getbbox()
                require(box and min(*box[:2],tile.width-box[2],tile.height-box[3])>=1,
                        f'Incomplete character in {stem} cell {row},{col}')
                cel = tile.crop(box)
                cel.putalpha(alpha.crop(box).point(lambda a:a if a>=minimum_alpha else 0))
                cells.append((cel,[left+box[0],top+box[1],left+box[2],top+box[3]]))
        size = image.size
    record_generation(source, size, references, check)
    return cells


def idle(cels, _direction, phase, _extra_tilt):
    cel, bounds = cels['idle'][phase]
    return cel, {'atlas':'idle','cell':phase,'cropLTRB':bounds}


def walk(cels, direction, phase, _extra_tilt):
    name = 'half1' if phase<3 else 'half2'
    index = phase%3*4 + direction
    cel, bounds = cels[name][index]
    return cel, {'atlas':name,'cell':index,'cropLTRB':bounds}


def compile_art(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    plans, render = [], []
    for entity, role, cloth in DESIGNS:
        cels = {name:sheet(entity,name,check) for name in ('half1','half2','idle')}
        banks, positions = {}, {}
        for action, draw in (('stand',idle),('walk',walk)):
            path = f'object/cloth/cloth18701_{action}.img'
            original, _ = READER.unpack_resource(package,stock[path])
            banks[action], positions[action] = SHARED['make_bank'](HERE/str(role),f'cloth{cloth}_{action}.img',
                                                                  (action,18701),original,cels,check,draw,True)
        maps = {str(mid):count for mid,npc,image,count,_ in audit['placements'] if (npc,image)==(entity,126)}
        plans.append({'npcId':entity,'sourceImageId':126,'privateImageId':role,'privateCloth':cloth,'maps':maps,'frames':banks})
        render.append({'npcId':entity,'privateImageId':role,'sourceImageId':126,'maps':maps,'positions':positions})
    manifest = HERE/'appearance-manifest.json'
    IO['json_write'](manifest,{'nativeAdventureAppearanceVersion':1,'appearances':plans},check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'render':render},check)
    banks, _, _, maps, rows = ADVENTURE['load'](manifest)
    print(f'{len(banks)} images, {sum(r["nonemptyPositions"] for r in rows)} visible positions, {len(maps)} battlefields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    compile_art(parser.parse_args().check)
