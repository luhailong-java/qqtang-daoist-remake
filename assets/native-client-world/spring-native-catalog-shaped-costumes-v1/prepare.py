"""Fit separately cut costume, collar and armor pieces to original native layers."""

import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
REFIT = runpy.run_path(str(HERE.parent / 'spring-native-catalog-band-fitted-apparel-v1/prepare.py'))
BASE, GARMENT = REFIT['BASE'], REFIT['GARMENT']
BODY_WINDOWS = {
    # Full inventory figures use only their actual collar, sleeve and body pixels.
    288: (.01, .45, .99, 1), 298: (.01, .47, .99, 1), 299: (.01, .43, .99, 1),
    321: (.01, .41, .99, 1), 3648: (0, .02, .60, .92),
    # Keep the body pieces apart from a weapon, floating decoration or portrait prop.
    1740: (.30, .11, 1, .99), 1745: (.26, .12, .78, 1), 3943: (0, .08, .78, 1),
    2278: (.15, .03, .86, .98), 4429: (.16, .11, .83, 1),
    4291: (.12, .07, .84, 1), 4243: (.14, .04, .98, 1), 4246: (.02, .02, .88, .97),
    # Short neck layers stop above the loose ends when the frame only displays a collar.
    4215: (.00, .00, .94, .80), 4349: (.04, .00, .97, .89),
    4430: (.01, .00, .99, .85), 4431: (.03, .00, .99, .84),
    1256: (.06, .16, .94, .98), 1891: (.03, .00, .98, .80),
}
DEFAULT_WINDOWS = ((0, 0, 1, 1), (.06, 0, .94, .86), (.12, .11, .88, 1), (.07, .08, .95, .88))


def crop_region(view, dimensions):
    width, height = view.size
    return view.crop(tuple(round(value * size) for value, size in zip(
        dimensions, (width, height, width, height), strict=True)))


def encode(raw, artwork, rear, item_id, action, mixed_catalog, regions):
    metadata, _ = BASE['CODEC']['inspect_native'](raw, metadata_only=True)
    stride = metadata['frameCount'] // 4
    if not stride or metadata['directions'] != 4:
        raise ValueError('The costume needs independent direction art')
    if any(frame['empty'] for frame in metadata['frames']):
        raise ValueError('The native costume has an empty frame needing separate treatment')
    supplied = BODY_WINDOWS.get(item_id)
    windows = (supplied,) if supplied else DEFAULT_WINDOWS
    error = ValueError('The costume has no approved body window')
    for window in windows:
        front = crop_region(artwork, window)
        back = crop_region(rear, window)
        try:
            body, after, frames, evidence = BASE['encode'](raw, front, back, item_id, action, mixed_catalog, True)
        except ValueError as failure:
            if 'contour differs' not in str(failure):
                raise
            error = failure
            continue
        return body, after, frames, {**evidence, 'bodyWindow': window}
    raise error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__['encode'] = encode
    GARMENT['slot_art'].__globals__['registered'] = REFIT['project']
    output = build(args.check, True, True, args.from_readback, regions=True, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
