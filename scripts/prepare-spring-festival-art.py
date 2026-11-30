"""Export and verify the artwork used by the Linghu spring festival interface."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'assets/ui/spring-festival-v1'
ORNAMENTS = (
    ('lantern', (0, 0, 627, 627), (95, 23, 499, 625)),
    ('paper-cut', (627, 0, 1254, 627), (670, 78, 1186, 587)),
    ('knot', (0, 627, 627, 1254), (144, 644, 490, 1230)),
    ('plum-blossom', (627, 627, 1254, 1254), (723, 742, 1157, 1102)),
)


def ref(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Unexpected Spring Festival asset bytes: {path.name}')
    else:
        path.write_bytes(data)


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    return buffer.getvalue()


def verify_master(group):
    folder = ART / group
    data = json.loads((folder / 'request-v1.json').read_bytes())
    sent = json.loads((folder / 'submission-v1.json').read_bytes())['input']
    if data['input'] != sent:
        raise ValueError(f'Prompt or reference order changed for {group}')
    generation = json.loads((folder / 'master-v1.png.generation.json').read_bytes())
    master = ref(folder / 'master-v1.png')
    if generation['sha256'] != master['sha256'] or generation['route'] != 'builtin':
        raise ValueError(f'Raw image evidence changed for {group}')
    expected = [Path(name).resolve() for name in sent['referenced_image_paths']]
    found = [(ROOT / r['file']).resolve() for r in data['references']]
    if expected != found or any(ref(p)['sha256'] != r['sha256'] for p, r in zip(found, data['references'], strict=True)):
        raise ValueError(f'Art source evidence changed for {group}')
    return {'master': master, 'generation': ref(folder / 'master-v1.png.generation.json'),
            'references': data['references']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    decoration = verify_master('ornaments')
    courtyard = verify_master('courtyard')
    exports = []
    with Image.open(ROOT / decoration['master']['file']) as raw:
        if raw.mode != 'RGBA' or raw.size != (1254, 1254) or raw.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Spring ornament atlas is not the expected transparent 2-by-2 master')
        for name, cell, box in ORNAMENTS:
            source = raw.crop(cell).getchannel('A')
            piece = raw.crop(box)
            alpha = piece.getchannel('A')
            full_hist, piece_hist = source.histogram(), alpha.histogram()
            discarded = [before - after for before, after in zip(full_hist, piece_hist, strict=True)]
            if sum(discarded[4:]) or not sum(piece_hist[240:]):
                raise ValueError(f'Export would discard visible art for {name}')
            if name == 'paper-cut' and alpha.getpixel((alpha.width // 2, alpha.height // 2)) != 0:
                raise ValueError('The central paper-cut opening must be transparent')
            output = ART / f'ornaments/{name}.png'
            write(output, png(piece), args.check)
            visible = source.point(lambda a: 255 if a >= 8 else 0).getbbox()
            edges = (visible[0], visible[1], source.width - visible[2], source.height - visible[3])
            exports.append({**ref(output), 'cropLTRB': box, 'sourceCellLTRB': cell, 'size': piece.size,
                            'alphaExtrema': alpha.getextrema(), 'minCellMarginPxAtAlpha8': min(edges),
                            'requestedCellMarginPercent': 12, 'requestedCellMarginMet': min(edges) >= source.width * .12,
                            'discardedLowAlphaSamples1to3': discarded[1:4], 'retainedPixelsUnmodified': True})
    with Image.open(ROOT / courtyard['master']['file']) as background:
        if background.mode != 'RGB' or background.width != background.height * 2:
            raise ValueError('Unexpected Spring Festival scene geometry')
        courtyard['size'] = background.size
    manifest = {'schemaVersion': 1, 'ornaments': decoration, 'courtyard': courtyard,
                'exports': exports, 'fullGameArtComplete': False, 'nativeInstalled': False}
    write(ART / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.check)
    print(json.dumps({'files': len(exports) + 1, 'nativeInstalled': False, 'check': args.check}))


if __name__ == '__main__':
    main()
