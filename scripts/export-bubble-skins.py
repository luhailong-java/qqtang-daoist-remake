"""Export cosmetic bubble skins from a generated 4x2 pulse sheet into runtime frames.

Each sheet row is one skin (row order = SKINS order); cells 0/1/3 (normal, vertical stretch, horizontal squash)
become frames 00/01/02, matching the default runtime bubble effects/bubble_f0..f2 (bomb-1 frames 00/01/03).
Every skin frame is written at exactly the default frame's pixel size, because the client renders a skin only when
its size equals the default frame (sprites scale by their longest side, so equal size = equal on-board footprint).
"""
from pathlib import Path
from PIL import Image
import json, hashlib, sys

root = Path(__file__).resolve().parents[1]
sheet_path = root / 'assets/effects/bubble-skins-spring-v1.png'
SKINS = [1189, 1445]  # carrier bubble item IDs (registry category 'bomb'), one per sheet row
CELLS = [0, 1, 3]
DEFAULT_FRAMES = ['assets/effects/bubbles/bomb-1/00.png', 'assets/effects/bubbles/bomb-1/01.png', 'assets/effects/bubbles/bomb-1/03.png']

sheet = Image.open(sheet_path).convert('RGBA')
if sheet.size != (1536, 1024):
    raise ValueError('Unexpected sheet size; the 4x2 384x512 cell contract would not hold')
sheet_sha = hashlib.sha256(sheet_path.read_bytes()).hexdigest()
written = []
for row, item_id in enumerate(SKINS):
    for frame, cell_index in enumerate(CELLS):
        width, height = Image.open(root / DEFAULT_FRAMES[frame]).size
        rect = [cell_index * 384, row * 512, (cell_index + 1) * 384, (row + 1) * 512]
        cell = sheet.crop(rect)
        box = cell.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
        if box is None:
            raise ValueError(f'Empty painted cell {rect}')
        crop = cell.crop(box)
        scale = min(width / crop.width, height / crop.height)
        size = (round(crop.width * scale), round(crop.height * scale))
        fit = crop.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
        out = Image.new('RGBA', (width, height))
        place = ((width - size[0]) // 2, height - size[1])
        out.alpha_composite(fit, place)
        target = root / f'assets/effects/bubbles/skins/{item_id}/{frame:02d}.png'
        target.parent.mkdir(parents=True, exist_ok=True)
        out.save(target)
        assert Image.open(target).size == (width, height), target
        record = {
            'itemId': item_id, 'frameIndex': frame, 'file': target.relative_to(root).as_posix(),
            'sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'width': width, 'height': height,
            'sizeContract': {'matchesDefaultFrame': DEFAULT_FRAMES[frame]},
            'derivedFrom': {'file': sheet_path.relative_to(root).as_posix(), 'sha256': sheet_sha,
                            'generationRecord': sheet_path.relative_to(root).as_posix() + '.generation.json'},
            'operation': {'type': 'cell-crop-uniform-fit-bottom-align', 'sourceCellRect': rect,
                          'contentBoxWithinCell': list(box), 'placementPx': list(place), 'uniformScale': scale,
                          'resampler': 'premultiplied-alpha LANCZOS'},
        }
        target.with_suffix('.png.provenance.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        written.append((item_id, frame, width, height, round(scale, 4)))
print(json.dumps(written))
