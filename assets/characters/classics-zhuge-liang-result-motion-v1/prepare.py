"""Export the Spring Zhuge Liang victory and defeat three-pose strips."""

import argparse
import json
from io import BytesIO
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BUBBLE = runpy.run_path(str(HERE.parent / 'classics-zhuge-liang-bubble-motion-v1' / 'prepare.py'))
SIZE, GROUND, STAND = (BUBBLE[key] for key in ('SIZE', 'GROUND', 'STAND'))
write, png, evidence = (BUBBLE[key] for key in ('write', 'png', 'evidence'))
ROOT = BUBBLE['ROOT']
MASTER = HERE / 'master-v1.png'
TEMPO = {'victory': (150,190,240), 'defeat': (160,220,265)}
REGISTRATION = (
    ('victory-gather', 351, 418),
    ('victory-salute', 287, 418),
    ('victory-settle', 222, 418),
    ('defeat-lower', 355, 417),
    ('defeat-bow', 275, 417),
    ('defeat-settle', 221, 417),
)
SCALE = 0.442


def preview_board(poses, standing):
    cell_w,cell_h = 126,116
    board = Image.new('RGBA',(4*cell_w,2*cell_h),'#25463c')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for y, (key, frames) in enumerate(zip(TEMPO, (poses[:3], poses[3:]), strict=True)):
        for x,(label, sprite) in enumerate(zip(('Standing','Start','Transition','Settle'), (standing,*frames), strict=True)):
            left, top = x*cell_w, y*cell_h
            labels.text((left+63,top+9), f'{key.title()} {label}' if x==0 else label, font=font, fill='#f7e6bb', anchor='mt')
            if y:
                labels.rectangle((left+7,top+26,left+119,top+111),fill='#ecdcb4')
            frame = sprite.resize((88,88),Image.Resampling.LANCZOS)
            floor = top+24+round(88*GROUND[1]/SIZE)
            labels.line((left+7,floor,left+119,floor),fill='#839582')
            board.alpha_composite(frame,(left+19,top+24))
    return board.convert('RGB')


def build(check):
    source = evidence(MASTER)
    refs = BUBBLE['SHARED']['validate_master'](MASTER,source['sha256'])
    atlas = Image.new('RGBA',(3*SIZE,2*SIZE))
    frames, poses = [], []
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.size != (1774,887):
            raise ValueError('The outcome sheet does not match the recorded RGBA master')
        w,h = sheet.size
        for i,(phase,x,foot) in enumerate(REGISTRATION):
            col,row = i%3,i//3
            region = (col*w//3,row*h//2,(col+1)*w//3,(row+1)*h//2)
            cell = sheet.crop(region)
            frame, source_bounds, export = BUBBLE['export_frame'](cell,(x,foot),GROUND,SCALE)
            if abs(export[3]-GROUND[1]) > 2:
                raise ValueError(f'The future standing floor moves during {phase}: {export}')
            atlas.paste(frame,(col*SIZE,row*SIZE))
            file = write(HERE/f'{phase}.png',png(frame),check)
            frames.append({**file,'phase':phase,'sourceCellLTRB':region,'sourceVisibleLTRB':source_bounds,
                           'targetVisibleLTRB':export,'sourceGroundMarkXY':(x,foot),
                           'atlasRectXYWH':(col*SIZE,row*SIZE,SIZE,SIZE)})
            poses.append(frame)
    atlas_path = HERE/'result-atlas.png'
    atlas_record = write(atlas_path,png(atlas),check)
    with Image.open(atlas_path) as decoded:
        for frame, pose in zip(frames,poses,strict=True):
            x,y,w,h = frame['atlasRectXYWH']
            if decoded.crop((x,y,x+w,y+h)).tobytes() != pose.tobytes():
                raise ValueError(f'Atlas re-cut differs: {frame["phase"]}')
    clips = []
    for i,(status,timing) in enumerate(TEMPO.items()):
        start = i*3
        data = BUBBLE['animation'](poses[start:start+3],timing,1)
        path = write(HERE/f'{status}-s.apng',data,check)
        clips.append({**path,'action':f'result-{status}','direction':'S','replay':'once',
                      'frameTimesMs':timing,'order':[item['file'] for item in frames[start:start+3]],
                      'phases':[item['phase'] for item in frames[start:start+3]]})
    with Image.open(STAND) as original:
        contact = write(HERE/'result-contact.png',png(preview_board(poses,original.copy())),check)
    report = {'schemaVersion':1,'identity':'zhuge-liang','direction':'S',
              'runtimeEvent':'finished','outcomeField':'winnerTeam',
              'canvasWH':(SIZE,SIZE),'groundAnchorTopLeftPx':GROUND,
              'anchorBottomLeftNormalized':(0.5,0.125),'equipmentAnchors':None,
              'sourceScale':SCALE,'source':source,'actualInputs':refs,'frames':frames,'atlas':atlas_record,
              'userVisualAccepted':False,'runtimeAdopted':False,
              'preview':{'seamInputs':[evidence(STAND)],'clips':clips,'contact':contact}}
    write(HERE/'manifest.json',(json.dumps(report,indent=2)+'\n').encode(),check)
    print('6 transparent result poses, exact atlas, 2 byte-checked three-frame APNGs and grounded feet')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
