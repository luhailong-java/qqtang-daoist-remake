"""Fit original four-direction poses to fixed 65537 BGRA pet resources."""

from functools import partial
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bamboo-drum-v1/ground.py'))
IO, CODEC, FIRST = (BASE[name] for name in ('IO', 'CODEC', 'FIRST'))
DIRECTIONS = BASE['DIRECTIONS']


def windows(stock, has_shadow):
    body = BASE['primary_bbox'](stock)
    if not body:
        raise ValueError('Pet native cel has no solid body')
    shadow = None
    if has_shadow:
        pixels = Image.new('L', stock.size)
        pixels.putdata([255 if rgba == (0, 0, 0, 77) else 0 for rgba in stock.get_flattened_data()])
        shadow = pixels.getbbox()
        if not shadow or shadow[1] <= body[1]:
            raise ValueError('Expected the native crab ground-shadow layer')
    return body, shadow


def project(artwork, original, body, shadow):
    result = Image.new('RGBA', original.size)
    if shadow:
        x, y, w, h = shadow
        ImageDraw.Draw(result).ellipse((x, y, w - 1, h - 1), fill=(38, 52, 44, 80))
    lx, ty, rx, by = body
    result.alpha_composite(BASE['sized'](BASE['trim'](artwork), rx - lx, by - ty), (lx, ty))
    return result


def bank(folder, model, action, raw, draw, check, *, layout, views, has_shadow):
    source, _ = CODEC['inspect_native'](raw, metadata_only=True)
    native = f'object/pet/pet{model}_{action}.img'
    count = layout[action]
    expected = (65537, count, [100, 100], 4, 0)
    if tuple(source[key] for key in ('version', 'frameCount', 'declaredCanvas', 'directions', 'trailingByteLength')) != expected:
        raise ValueError(f'{native}: fixed BGRA bank structure changed')
    if any(f['empty'] or f['pixelMode'] != 8 for f in source['frames']):
        raise ValueError(f'{native}: expected BGRA cels')
    phases = count // 4
    angles = views[action]
    stock = [CODEC['decode_native_frame'](raw, f) for f in source['frames']]
    bounds = [windows(image, has_shadow) for image in stock]
    original_rgba = [image.tobytes() for image in stock]
    originals = FIRST['aliases'](stock)
    drawn, mirrors = {}, {}
    for i, (image, (body, shadow)) in enumerate(zip(stock, bounds, strict=True)):
        direction, phase = divmod(i, phases)
        mirror = ImageOps.mirror(image).tobytes()
        previous = next((j for j, old in enumerate(stock[:phases*direction])
                         if old.size == image.size and original_rgba[j] == mirror), None)
        if previous is not None:
            mirrors[i] = previous
        if originals[i] < i:
            drawn[i] = drawn[originals[i]]
        elif previous is not None:
            drawn[i] = ImageOps.mirror(drawn[previous])
        else:
            pose = draw(model, angles[direction], phase, action == 'walk')
            drawn[i] = project(pose, image, body, shadow)
    payload, metadata, decoded = CODEC['replace_frames'](raw, drawn)
    images = [image for _, image in decoded]
    if FIRST['aliases'](images) != originals or IO['framing'](raw, source['frames']) != IO['framing'](payload, metadata['frames']):
        raise ValueError(f'{native}: native repeat positions or framing changed')
    if any(images[i].tobytes() != ImageOps.mirror(images[j]).tobytes() for i, j in mirrors.items()):
        raise ValueError(f'{native}: native mirror relation changed')

    destination = folder / str(model) / action
    gallery = Image.new('RGB', (112*phases, 460), '#334e3f')
    labels = ImageDraw.Draw(gallery)
    frame_records, positions = [], []
    for i, (frame, image) in enumerate(decoded):
        body, shadow = bounds[i]
        alpha = image.getchannel('A')
        if alpha.getextrema() != (0, 255) or image.tobytes() == original_rgba[i]:
            raise ValueError(f'{native} cel {i}: invalid alpha or unchanged stock art')
        direction, phase = divmod(i, phases)
        frame_records.append({'index': i, **IO['png_write'](destination / f'{i:02}.png', image, check)})
        positions.append({'index': i, 'nativeDirectionSlot': DIRECTIONS[direction], 'drawnView': angles[direction],
                          'repeatOf': originals[i], 'sourceBodyBounds': body, 'sourceShadowBounds': shadow,
                          'replacementBodyBounds': BASE['primary_bbox'](image), 'nativeFrameOffset': frame['frameOffset'],
                          **({'mirrors': mirrors[i]} if i in mirrors else {})})
        pane = Image.new('RGBA', (100, 100), '#446650')
        pane.alpha_composite(image, tuple(frame['frameOffset']))
        x, y = phase*112, direction*115
        gallery.paste(pane, (x + 4, y + 13))
        labels.text((x + 5, y + 2), f'{model} {angles[direction]} {i:02}', fill='#fff5df')
    opening = {'nativePath': native, 'sourceSha256': IO['digest'](raw), 'sourcePacked': False, 'sourceLoose': True}
    row = {**opening, **IO['write'](destination / Path(native).name, payload, check), 'frames': frame_records,
           'contact': IO['png_write'](destination / 'contact.png', gallery, check)}
    evidence = {'nativePath': native, 'directionsByAction': angles, 'mode': 8, 'frames': positions}
    return row, {**opening, 'metadata': source}, evidence


def build(folder, title, route, draw, refs, check, *, layout, views, has_shadow):
    # Bind the local BGRA bank in this instance of the shared fixture builder.
    adapter = partial(bank, layout=layout, views=views, has_shadow=has_shadow)
    BASE['build'].__globals__['bank'] = adapter
    BASE['build'](folder, title, route, draw, refs, check)
