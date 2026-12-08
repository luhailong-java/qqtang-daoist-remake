"""Keep the sorcerer's source body, ground shadow and companion windows separate."""

from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-plume-penguin-v1/bgra.py'))
BASE = BGRA['BASE']
CODEC = BGRA['CODEC']


def bounds(points):
    xs, ys = zip(*points, strict=True)
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def components(points):
    remaining = set(points)
    groups = []
    while remaining:
        group = [remaining.pop()]
        for x, y in group:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    neighbor = (x + dx, y + dy)
                    if neighbor in remaining:
                        remaining.remove(neighbor)
                        group.append(neighbor)
        groups.append(group)
    return sorted(groups, key=len, reverse=True)


def attached_companion(cel, durable, shadow, slot):
    # The main figure's gold fringe joins the companion at certain backing frames.
    # The companion's solid pink and white fur remains distinct within the contact.
    north = slot == 1
    if not north and slot != 3:
        raise ValueError('A side frame lost its separate companion island')
    x0, x1 = (0, round(cel.width*.50)) if north else (round(cel.width*.53), cel.width)
    pixels = cel.load()
    pale = []
    for x, y in durable:
        if x0 <= x < x1 and y >= shadow[1] - (32 if north else 12):
            red, green, blue, _ = pixels[x, y]
            if red > 180 and green > 128 and blue > 145 and blue + 10 >= green and red - green < 98:
                pale.append((x, y))
    groups = components(pale)
    if not groups or len(groups[0]) < 210:
        raise ValueError('Unable to locate the overlapping original companion')
    x, y, right, bottom = bounds(groups[0])
    return (max(0, x - 1), max(0, y - 1), min(27 if north else cel.width, right + 1),
            min(cel.height, bottom + 1))


def analyze(cel, model, slot):
    pixels = cel.get_flattened_data()
    width = cel.width
    solid = [(i % width, i // width) for i, pixel in enumerate(pixels) if pixel[3] >= 136]
    shaded = [(i % width, i // width) for i, pixel in enumerate(pixels) if pixel == (0, 0, 0, 102)]
    if not solid or not shaded:
        raise ValueError('Magic pet must retain its body and original shadow')
    body, shadow = bounds(solid), bounds(shaded)
    if model == 61:
        return body, shadow, body, None, None
    visible = [part for part in components(solid) if len(part) > 120]
    merged = len(visible) == 1
    if merged:
        companion = attached_companion(cel, solid, shadow, slot)
        lx, ty, rx, by = companion
        main = bounds([(x, y) for x, y in solid if not (lx <= x < rx and ty <= y < by)])
    elif len(visible) == 2:
        main, companion = [bounds(part) for part in visible]
        lx, ty, rx, by = companion
    else:
        raise ValueError('Unexpected native body component count')
    if not 18 <= rx - lx <= 30 or not 22 <= by - ty <= 29 or main[1] >= ty:
        raise ValueError('Unexpected native companion placement')
    return body, shadow, main, companion, 'overlap-and-fur' if merged else 'separate-opaque-islands'


def render(drawing, cel, geometry):
    _, shadow, main, companion, _ = geometry
    stage, follower = drawing
    target = Image.new('RGBA', cel.size)
    x, y, right, bottom = shadow
    ImageDraw.Draw(target).ellipse((x, y, right - 1, bottom - 1), fill=(32, 49, 43, 89))
    layers = [(stage, main)]
    if companion is not None:
        layers.append((follower, companion))
    for image, (x, y, right, bottom) in layers:
        layer = BASE['sized'](BASE['trim'](image), right - x, bottom - y)
        target.alpha_composite(layer, (x, y))
    return target


def bank(folder, model, action, raw, draw, check):
    source, _ = CODEC['inspect_native'](raw, metadata_only=True)
    originals = [CODEC['decode_native_frame'](raw, f) for f in source['frames']]
    geometry = [analyze(cel, model, i//6) for i, cel in enumerate(originals)]
    per_cel = {image.tobytes(): placement for image, placement in zip(originals, geometry, strict=True)}
    base_bank = BGRA['bank']
    base_bank.__globals__['windows'] = lambda cel, _shadow: per_cel[cel.tobytes()][:2]
    base_bank.__globals__['project'] = lambda drawing, cel, _body, _shadow: render(drawing, cel, per_cel[cel.tobytes()])
    directions = BGRA['DIRECTIONS']
    row, contract, evidence = base_bank(folder, model, action, raw, draw, check,
        layout={'stand': 24, 'walk': 24}, views={'stand': directions, 'walk': directions}, has_shadow=True)
    for cel, (_, _, main, companion, method) in zip(evidence['frames'], geometry, strict=True):
        cel.update({'sourceMainBodyBounds': main, 'sourceCompanionBounds': companion,
                    'sourceCompanionBoundaryMethod': method})
    return row, contract, evidence


def build(folder, draw, refs, check):
    BASE['build'].__globals__['bank'] = bank
    io = BGRA['IO']
    write = io['json_write']

    def save(path, record, replay):
        if path.name == 'art-evidence.json':
            record = {**record, 'groundMotion': False, 'companionIsPartOfTheRegisteredArt': True}
        return write(path, record, replay)

    io['json_write'] = save
    BASE['build'](folder, 'Moon Talisman stages for Pet25040', ((25040,), 61, 62), draw, refs, check)
