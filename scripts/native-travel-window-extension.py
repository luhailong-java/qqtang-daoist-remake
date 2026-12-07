"""Validate the eight explicitly authored travel backpack side-window replacements."""

from hashlib import sha256
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / 'assets/native-client-world/spring-native-travel-backpack-motion-v1/manifest.json'
AUTHORED = ROOT / 'assets/native-client-world/spring-native-travel-lower-straps-v1/manifest.json'
ALLOWED = {f'object/npack/npack{resource}_{action}.img' for resource in (82, 94, 107, 224)
           for action in ('stand', 'walk')}


def digest(data):
    return sha256(data).hexdigest()


def exact_asset(path, native):
    entries = json.loads(path.read_bytes())['items']
    found = [row for row in entries if row['nativePath'] == native]
    if len(found) != 1:
        raise ValueError(f'Exact travel backpack record missing: {native}')
    return found[0]


def pane(raw, frame):
    begin = frame['pixelDataOffset']
    return raw[begin:begin + frame['pixelByteLength']]


def verify_side(raw, replacement, old, new):
    x, y = old['frameOffset']
    new_x, new_y = new['frameOffset']
    growth = new['width'] - old['width']
    facing = old['index'] // 6
    if (new_y != y or old['height'] != new['height'] or growth < 0 or growth > 7
            or new_x != x - (growth if facing == 2 else 0)
            or (facing in (1, 3) and growth)
            or not 0 <= new_x <= 100 - new['width']):
        raise ValueError('Travel strap requires an inward side-only 0–7 pixel window with the original row')
    orig_header = raw[old['offset']:old['pixelDataOffset']]
    new_header = replacement[new['offset']:new['pixelDataOffset']]
    if orig_header[:4] + orig_header[8:16] + orig_header[20:] != new_header[:4] + new_header[8:16] + new_header[20:]:
        raise ValueError('Travel strap frame metadata changed outside X and width')

    old_pixels, new_pixels = pane(raw, old), pane(replacement, new)
    width, new_width, height = old['width'], new['width'], old['height']
    old_alpha, new_alpha = width * height * 2, new_width * height * 2
    shift = x - new_x
    additions = 0
    for row in range(height):
        before, after = row * width, row * new_width + shift
        if (old_pixels[2 * before:2 * (before + width)] != new_pixels[2 * after:2 * (after + width)]
                or old_pixels[old_alpha + before:old_alpha + before + width] !=
                new_pixels[new_alpha + after:new_alpha + after + width]):
            raise ValueError('Travel strap altered an original RGB565 or alpha cell at its actor coordinate')
        added_columns = range(shift) if shift else range(width, new_width)
        for column in added_columns:
            index = row * new_width + column
            strength = new_pixels[new_alpha + index]
            if strength > 32:
                raise ValueError('Out-of-range native strap alpha')
            if strength:
                additions += 1
                if not 64 <= y + row <= 72:
                    raise ValueError('Travel strap escaped its lower attachment band')
    if growth and not additions:
        raise ValueError('Travel strap window extends without a visible pixel')
    return growth


def validate(item, source, replacement, replacement_metadata, codec):
    native = item['nativePath']
    if (native not in ALLOWED or source.get('nativePath') != native or item.get('travelBackpackWindowExtension') is not True
            or item.get('containerNormalization') or not item.get('sourceLoose') or item.get('sourcePacked')
            or not source.get('sourceLoose') or source.get('sourcePacked')):
        raise ValueError('Only the eight exact loose travel backpack side windows are supported')
    authored = exact_asset(AUTHORED, native)
    predecessor = exact_asset(ORIGINAL, native)
    if (any(item.get(key) != authored[key] for key in ('file', 'sha256', 'frames'))
            or authored.get('sourceSha256') != predecessor['sha256']
            or item['sourceSha256'] != source['sourceSha256']
            or item['sourceSha256'] not in (predecessor['sourceSha256'], predecessor['sha256'])
            or source['metadata']['sha256'] != source['sourceSha256']):
        raise ValueError('Travel backpack output, live donor, or vendor source is not the reviewed authored record')
    donor_path = (ROOT / predecessor['file']).resolve(strict=True)
    if not donor_path.is_relative_to(ORIGINAL.parent):
        raise ValueError('The installed travel backpack donor path escaped the approved source folder')
    raw = donor_path.read_bytes()
    if digest(raw) != predecessor['sha256']:
        raise ValueError('Authored travel backpack donor changed')
    original, _ = codec.inspect_native(raw, metadata_only=True)
    current = replacement_metadata
    declared = source['metadata']
    header_keys = ('version', 'directions', 'frameCount', 'frameInfoSize', 'declaredCanvas',
                   'unknownHeaderWordsAt24And28', 'trailingByteLength')
    if ((original['directions'], original['frameCount'], original['declaredCanvas'], original['trailingByteLength'])
            != (4, 24, [100, 100], 0)
            or any(original[key] != current[key] or original[key] != declared[key] for key in header_keys)
            or raw[:40] != replacement[:40]):
        raise ValueError('Travel backpack DIMG canvas or frame header changed')
    invariants = ('index', 'frameOffset', 'width', 'height', 'pixelMode', 'empty', 'rawMarker', 'unknownImageHeaderWord')
    extents, originals, variants = [], [], []
    for before, registered, after in zip(original['frames'], declared['frames'], current['frames'], strict=True):
        if (any(before[key] != registered[key] for key in invariants)
                or before['pixelMode'] != 3 or after['pixelMode'] != 3 or before['empty'] or after['empty']):
            raise ValueError('Travel backpack donor differs from the registered stock frame envelope')
        extents.append(verify_side(raw, replacement, before, after))
        originals.append((before['width'], before['height'], digest(pane(raw, before))))
        variants.append((after['width'], after['height'], digest(pane(replacement, after))))
    if not any(extents) or extents[:6] != extents[12:18]:
        raise ValueError('Travel strap widths must remain mirrored across the two side groups')
    if [originals.index(value) for value in originals] != [variants.index(value) for value in variants]:
        raise ValueError('Travel strap altered a registered frame alias')
    for index in range(6):
        left = codec.decode_native_frame(replacement, current['frames'][index])
        right = codec.decode_native_frame(replacement, current['frames'][index + 12])
        if left.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != right.tobytes():
            raise ValueError('Travel strap changed a registered mirrored pair')
