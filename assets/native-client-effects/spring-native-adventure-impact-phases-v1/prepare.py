"""Pack original battle and status poses into the effects' existing draw tracks."""

import argparse
from ast import literal_eval
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(HERE.parent/'spring-native-qi-and-scythe-v1/prepare.py'))
FIT, IO, CODEC, READER, STOCK, PREFIX = (
    SHARED[key] for key in ('FIT', 'IO', 'CODEC', 'READER', 'STOCK', 'PREFIX'))
GROUPS = ((47, 49, 74, 75, 78, 80), (81, 94, 95, 130, 134, 185))
FILL = {
    47: (85, 146, 150), 49: (156, 112, 58), 74: (84, 157, 190),
    75: (172, 64, 35), 78: (145, 51, 73), 80: (170, 125, 57),
    81: (79, 126, 144), 94: (110, 173, 211), 95: (76, 147, 135),
    130: (165, 68, 42), 134: (124, 106, 77), 185: (126, 85, 151),
}


def load_atlas(label):
    path = HERE/f'atlas-{label}.png'
    generation = IO['read'](path.with_suffix('.png.generation.json'))
    if IO['record'](path)['sha256'] != generation['sha256']:
        raise ValueError(f'Atlas {label} differs from the generation receipt')
    for entry in (generation['prompt'], *generation['references']):
        if IO['record'](ROOT/entry['file']) != entry:
            raise ValueError(f'Actual generation input changed: {entry["file"]}')
    with Image.open(path) as png:
        if png.mode != 'RGBA' or png.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'Atlas {label} needs a transparent alpha channel')
        atlas = png.copy()
    boxes = generation['phaseRows']
    if len(boxes) != 7 or boxes[0] != 0 or boxes[-1] != atlas.height:
        raise ValueError(f'Atlas {label} row boundaries are incomplete')
    phases = []
    for row, top, bottom in zip(GROUPS[ord(label)-ord('a')], boxes[:-1], boxes[1:], strict=True):
        poses = []
        for col in range(3):
            left, right = (col*atlas.width//3, (col+1)*atlas.width//3)
            piece = atlas.crop((left, top, right, bottom))
            alpha = piece.getchannel('A').filter(ImageFilter.MedianFilter(3))
            alpha = alpha.point(lambda value: 0 if value < 25 else value)
            body = alpha.point(lambda value: 255 if value >= 55 else 0).getbbox()
            if not body or min(body[0], body[1], piece.width-body[2], piece.height-body[3]) < 2:
                raise ValueError(f'{row}/{col}: atlas edge touches the painted silhouette: {body}')
            piece.putalpha(alpha)
            poses.append((piece.crop(body), [left+body[0], top+body[1], left+body[2], top+body[3]]))
        phases.append(poses)
    return phases


def fit_frame(poses, old, order, count, ident):
    bounds = IO['measure'](old)
    left, top, right, bottom = bounds['32']['bounds'] or bounds['8']['bounds']
    phase = order*2/(count-1) if count > 1 else 1
    first, last = int(phase), min(2, int(phase)+1)
    size = right-left, bottom-top
    keys = [poses[i][0].convert('RGBa').resize(size, Image.Resampling.LANCZOS)
            for i in (first, last)]
    body = Image.blend(*keys, phase-first).convert('RGBA')
    canvas = Image.new('RGBA', old.size)
    canvas.paste(body, (left, top))
    art = SHARED['fit_opacity'](canvas, old.getchannel('A'), FILL[ident], qi_hand=False)
    return art, {'phase': phase, 'atlasWindows': [poses[i][1] for i in (first, last)],
                 'visibleWindow': [left, top, right, bottom]}


def main(check, fixture):
    atlas_a, atlas_b = load_atlas('a'), load_atlas('b')
    ids = (*GROUPS[0], *GROUPS[1])
    poses = dict(zip(ids, atlas_a+atlas_b, strict=True))
    selected = IO['read'](HERE/'consumer-routes.json')
    base, index, rows = FIT['package'](STOCK)
    packed = {SHARED['normalize_path'](row['path']): row for row in rows}
    ready, source, evidence = [], [], []
    with ZipFile(FIT['ARCHIVE']) as archive:
        for order, (ident, route) in enumerate(zip(ids, selected['tracks'], strict=True)):
            native = f'object/magic/magic{ident:04}.img'
            if route['nativePath'] != native or PREFIX+native in archive.namelist():
                raise ValueError(f'Packed effect registration changed: {native}')
            for consumer in route['consumers']:
                effect = archive.read(PREFIX+consumer['effect'])
                if IO['digest'](effect) != consumer['effectSha256']:
                    raise ValueError(f'Fixed effect recipe changed: {consumer["effect"]}')
                version, tracks, _draw = literal_eval(effect.decode('gb18030'))
                track, keys = tracks[consumer['trackIndex']]
                if version != 9 or track[0] != ident or [key[0] for key in keys] != consumer['keyTimesMs']:
                    raise ValueError(f'Fixed image duration or draw track changed: {consumer["effect"]}')
            entry = packed[native]
            original, stream = READER.unpack_resource(base, entry)
            metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
            occupied = [frame for frame in metadata['frames'] if not frame['empty']]
            if (route['originalSha256'] != IO['digest'](original)
                    or (metadata['directions'], metadata['frameCount'], len(occupied))
                    != (1, route['originalDeclaredPositions'], route['nonemptyPositions'])
                    or any(frame['pixelMode'] != 3 for frame in occupied)):
                raise ValueError(f'Fixed effect IMG envelope changed: {native}')
            stock = {frame['index']: CODEC['decode_native_frame'](original, frame) for frame in occupied}
            painted, placement = {}, {}
            for at, (frame_index, old) in enumerate(stock.items()):
                painted[frame_index], placement[frame_index] = fit_frame(poses[ident], old, at, len(stock), ident)
            binary, shape, previews = CODEC['replace_frames'](original, painted)
            if IO['framing'](original, metadata['frames']) != IO['framing'](binary, shape['frames']):
                raise ValueError(f'Frame headers changed: {native}')
            frames, painted_poses = [], []
            for frame, image in previews:
                i = frame['index']
                old = stock[i]
                if (IO['measure'](old) != IO['measure'](image)
                        or old.getchannel('A').histogram() != image.getchannel('A').histogram()
                        or old.tobytes() == image.tobytes()):
                    raise ValueError(f'Pixel or visibility readback mismatch: {native}/{i}')
                art = IO['png_write'](HERE/'frames'/f'{ident:04}'/f'{i:02}.png', image, check)
                frames.append({'index': i, **art})
                painted_poses.append({'index': i, 'frame': art, 'offset': frame['frameOffset'],
                                      'agreesWithSourceVisibility': True, **placement[i]})
            header = {'nativePath': native, 'sourceSha256': IO['digest'](original),
                      'sourcePacked': True, 'sourceLoose': False}
            out = IO['write'](HERE/'images'/Path(native).name, binary, check)
            ready.append({**header, **out, 'frames': frames})
            source.append({**header, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream,
                           'metadata': metadata})
            evidence.append({'nativePath': native, 'sheet': ('atlas-a.png', 'atlas-b.png')[order//6],
                             'consumers': route['consumers'], 'phases': painted_poses})

    contact = Image.new('RGB',(900, ((len(ready)+1)//2)*106),'#27463d')
    label = ImageDraw.Draw(contact)
    for i, entry in enumerate(ready):
        x,y = i%2*450, i//2*106
        label.text((x+9,y+5),Path(entry['nativePath']).stem,fill='#ffe1a6')
        frames = entry['frames']
        for column, at in enumerate((0,len(frames)//2,len(frames)-1)):
            with Image.open(ROOT/frames[at]['file']) as decoded:
                phase = decoded.copy()
            phase.thumbnail((110,84), Image.Resampling.LANCZOS)
            left = x+column*150+(150-phase.width)//2
            contact.paste(phase,(left,y+18+(84-phase.height)//2),phase)

    contract = {'schemaVersion': 1, 'sourceArchiveSha256': selected['sourceArchiveSha256'],
                'sourcePackage': {'sha256': IO['digest'](base)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': source}
    contract_file = IO['json_write'](HERE/'source-contract.json', contract, check)
    art = IO['json_write'](HERE/'art-evidence.json', {'paths': evidence,
                         'overview': IO['png_write'](HERE/'native-review.png', contact, check)}, check)
    path = HERE/'manifest.json'
    IO['json_write'](path, {'schemaVersion': 1, 'purpose': __doc__,
                            'sourceContract': contract_file, 'renderEvidence': art, 'items': ready}, check)
    if fixture:
        FIT['UTIL']['fixture'](STOCK, path, contract, check)
    print(f'{len(ready)} battle effects, {sum(len(row["frames"]) for row in ready)} populated frames')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    main(args.check, args.fixture)
