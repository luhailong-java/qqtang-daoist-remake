"""Bind the original vermilion flame box and its dispersal animation."""

import argparse
from collections import deque
from math import sqrt
from pathlib import Path
import runpy

from PIL import Image

HERE = Path(__file__).resolve().parent
EXPORT = runpy.run_path(str(HERE.parent / 'spring-native-rail-and-season-breaks-v1/prepare.py'))
PROP, UTIL, MAP, FIT = (EXPORT[key] for key in ('PROP', 'UTIL', 'MAP', 'FIT'))
ATLASES = {'vermilion-burst': (2, 2)}
SLOTS = {
    14105: [('vermilion-burst', *divmod(slot, 2)) for slot in range(4)],
}


def painted_fragments(crop):
    path, region = crop
    with Image.open(path) as atlas:
        sheet = atlas.crop(region)
    width, height = sheet.size
    alpha = bytearray(sheet.getchannel('A').tobytes())
    parts = []
    for offset, opacity in enumerate(alpha):
        if opacity < 208:
            continue
        pending, points = deque([offset]), []
        alpha[offset] = 0
        while pending:
            offset = pending.popleft()
            x, y = offset % width, offset // width
            points.append((x, y))
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                neighbor = ny * width + nx
                if 0 <= nx < width and 0 <= ny < height and alpha[neighbor] >= 208:
                    alpha[neighbor] = 0
                    pending.append(neighbor)
        if len(points) < 12:
            continue
        xs, ys = zip(*points)
        left, top, right, bottom = min(xs), min(ys), max(xs) + 1, max(ys) + 1
        piece = sheet.crop((left, top, right, bottom))
        matte = Image.new('L', piece.size)
        for x, y in points:
            matte.putpixel((x - left, y - top), sheet.getpixel((x, y))[3])
        piece.putalpha(matte)
        parts.append((len(points), (left + right) / 2, (top + bottom) / 2, piece.convert('RGBa')))
    parts.sort(key=lambda item: item[0], reverse=True)
    return parts[:12]


def disperse(crop, stock):
    parts = painted_fragments(crop)
    if len(parts) < 3:
        raise ValueError('Original burst needs three or more separate debris fragments')
    targets = MAP['coverage'](stock.getchannel('A'))
    quantizer = FIT['COMMON']['ALPHA_LUT']
    total_area = sum(part[0] for part in parts)
    left, right = min(part[1] for part in parts), max(part[1] for part in parts)
    top, bottom = min(part[2] for part in parts), max(part[2] for part in parts)
    width, height = stock.size
    base = sqrt(targets[1]['pixels'] / total_area)
    best = None
    for percent in range(112, 77, -2):
        scale = base * percent / 100
        candidate = Image.new('RGBA', stock.size)
        placement = []
        for _, x, y, piece in parts:
            dw, dh = max(1, round(piece.width * scale)), max(1, round(piece.height * scale))
            if dw > width or dh > height:
                raise ValueError('Original debris fragment exceeds the native exit window')
            dx = round((x - left) / (right - left) * (width - dw))
            dy = round((y - top) / (bottom - top) * (height - dh))
            resized = piece.resize((dw, dh), Image.Resampling.LANCZOS).convert('RGBA')
            candidate.alpha_composite(resized, (dx, dy))
            placement.append((dx, dy, dw, dh))
        actual = MAP['coverage'](candidate.getchannel('A').point(quantizer))
        gap = max(abs(a - b) for want, seen in zip(targets, actual, strict=True)
                  for a, b in zip(want['box'], seen['box'], strict=True))
        size_error = max(abs(seen['pixels'] / want['pixels'] - 1)
                         for want, seen in zip(targets, actual, strict=True))
        score = (gap > 1 or size_error > .12, gap, size_error)
        if best is None or score < best[0]:
            best = score, candidate, placement
    score, fitted, placement = best
    if score[0]:
        raise ValueError(f'Original fragments cannot fit the native silhouette envelope: {score}')
    return fitted, {'source': UTIL['record'](crop[0]), 'sourceRegion': crop[1], 'fragmentXYWH': placement}


def fit_burst(_, slot, crop, stock):
    if slot >= 2:
        return disperse(crop, stock)
    for gamma in (1.45, 1.7, 2, 1.25, 1):
        try:
            return FIT['authored_window'](crop, stock, alpha_gamma=gamma, additional_radii=(-3, -5, -7, -8, -10, -12))
        except ValueError as exc:
            error = exc
    raise error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=UTIL['ORIGINAL'])
    parser.add_argument('--overlay', choices=('final-box-break-fixture-v1','final-box-break-live-v1'),
                        default='final-box-break-fixture-v1')
    args = parser.parse_args()
    items, sources = EXPORT['build'](args.check, args.verify_client_maps, directory=HERE,
                                      atlases=ATLASES, track_tiles=SLOTS, alternate_fit=fit_burst)
    installer, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, sources, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, installer, contract, args.check)
    print(f"Verified {len(items)} original box break sequences and {sum(len(row['frames']) for row in items)} frames.")


if __name__ == '__main__':
    main()
