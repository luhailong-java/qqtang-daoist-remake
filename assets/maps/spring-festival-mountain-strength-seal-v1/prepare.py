"""Export and replay the three Spring Festival spring-mountain-strength-seal map phases."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NORMALIZER = HERE.parent / "spring-festival-snow-braziers-v1" / "prepare.py"
PIXELS = runpy.run_path(str(NORMALIZER))["changed_pixels"]
GROUNDS = {
    "Mine stone": HERE.parent / "mine/pieces/4003-mine-v1.png",
    "Town wood": HERE.parent / "town/pieces/3001-wood-floor.png",
}
PHASES = ("resting", "gathering", "peak")
SIZE = 160
RESAMPLE = Image.Resampling.LANCZOS
TIMES = (360, 210, 300)
SCALES = (64, 40)


def identity(path, raw):
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": sha256(raw).hexdigest()}


def emit(path, raw, check):
    if check:
        if path.read_bytes() != raw:
            raise ValueError(f"Replay differs: {path.name}")
    else:
        path.write_bytes(raw)
    return identity(path, raw)


def encode(image):
    stream = BytesIO()
    image.save(stream, "PNG", optimize=True)
    return stream.getvalue()


def source(name, expected_refs):
    path = HERE / name
    raw = path.read_bytes()
    record = identity(path, raw)
    generation = json.loads(path.with_suffix(".png.generation.json").read_bytes())
    refs = generation["references"]
    if record["sha256"] != generation["sha256"] or generation["route"] != "builtin" or len(refs) != expected_refs:
        raise ValueError(f"Invalid source record: {name}")
    for item in [generation["prompt"], generation["submission"], generation["returnedMetadata"], *refs]:
        if sha256((ROOT / item["file"]).read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Changed generation evidence: {item['file']}")
    with Image.open(BytesIO(raw)) as image:
        if image.mode != "RGBA" or image.getchannel("A").getextrema() != (0, 255):
            raise ValueError(f"Not a true transparent source: {name}")
        return image.copy(), {**record, "sizePx": image.size, "imageInputs": refs}


def cells(image):
    for index in range(len(PHASES)):
        cell = (index * image.width // 3, 0, (index + 1) * image.width // 3, image.height)
        margin = image.height // 5
        window = (cell[0] + margin, margin, cell[2] - margin, cell[3] - margin)
        raw = image.crop(window)
        alpha = raw.getchannel("A").point(lambda value: value if value >= 8 else 0)
        bounds = alpha.getbbox()
        if not bounds or min(bounds[0], bounds[1], raw.width - bounds[2], raw.height - bounds[3]) < 10:
            raise ValueError(f"Missing complete seal with transparent margins in {cell}")
        raw.putalpha(alpha)
        yield raw.crop(bounds), cell, window, bounds


def register(raw, scale):
    width, height = (round(side * scale) for side in raw.size)
    offset = ((SIZE - width) // 2, (SIZE - height) // 2)
    frame = Image.new("RGBA", (SIZE, SIZE))
    frame.paste(raw.resize((width, height), RESAMPLE), offset)
    alpha = frame.getchannel("A")
    bounds = alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
    if alpha.getextrema() != (0, 255) or not bounds or not all(abs(bounds[i] + bounds[i+2] - SIZE) <= 2 for i in (0, 1)):
        raise ValueError("Output does not retain its shared seal center and genuine alpha")
    return frame, bounds, offset


def ground_view(frame, substrate, size):
    ground = Image.new("RGBA", (3*size, 3*size), "#b3a996")
    tile = substrate.resize((size, size), RESAMPLE)
    for y in range(3):
        for x in range(3):
            ground.alpha_composite(tile, (x*size, y*size))
    half = size // 2
    ground = ground.crop((half, half, half+2*size, half+2*size))
    ground.alpha_composite(frame.resize((size, size), RESAMPLE), (half, half))
    return ground.convert("RGB")


def review(frames):
    board = Image.new("RGB", (510, 468), "#243c3f")
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    for index, phase in enumerate(PHASES):
        labels.text((151 + 143*index, 8), phase.title(), font=font, anchor="mt", fill="#f4e6c8")
    y = 24
    tracks, metrics = [], {}
    for name, path in GROUNDS.items():
        with Image.open(path) as original:
            tile = original.convert("RGBA")
        metrics[name] = {}
        for size in SCALES:
            labels.text((7, y + size - 13), f"{name}\n{size}px", font=font, fill="#f4e6c8")
            samples = [ground_view(frame, tile, size) for frame in frames]
            for index, sample in enumerate(samples):
                board.paste(sample, (151 + 143*index - size, y))
            delta = [PIXELS(sample, samples[(i+1) % len(samples)]) for i, sample in enumerate(samples)]
            if min(delta) < 35:
                raise ValueError(f"Adjacent phases fail context readability on {name} at {size}px: {delta}")
            metrics[name][str(size)] = delta
            if size == SCALES[0]:
                tracks.append(samples)
            y += 2*size + 9
    return board, tracks, metrics


def animate(tracks):
    side = 2 * SCALES[0]
    boards = []
    for samples in zip(*tracks, strict=True):
        panel = Image.new("RGB", (side * len(samples), side))
        for i, sample in enumerate(samples):
            panel.paste(sample, (i * side, 0))
        boards.append(panel)
    result = BytesIO()
    boards[0].save(result, "PNG", save_all=True, append_images=boards[1:], loop=0, duration=TIMES)
    payload = result.getvalue()
    with Image.open(BytesIO(payload)) as opened:
        if opened.n_frames != 3 or opened.info["loop"] != 0:
            raise ValueError("Expected three real looping APNG frames")
        for i, (board, duration) in enumerate(zip(boards, TIMES, strict=True)):
            opened.seek(i)
            if opened.tobytes() != board.tobytes() or opened.info["duration"] != duration:
                raise ValueError(f"Unexpected APNG frame {i}")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    _, draft = source("master-v1.png", 3)
    master, record = source("master-v2.png", 4)
    if record["imageInputs"][0]["sha256"] != draft["sha256"]:
        raise ValueError("The correction did not use the first host source")
    source_cells = list(cells(master))
    scale = 146 / max(max(cell.size) for cell, _, _, _ in source_cells)
    atlas = Image.new("RGBA", (3*SIZE, SIZE))
    poses, entries = [], []
    for index, (phase, (raw, source_rect, clean_window, source_bounds)) in enumerate(zip(PHASES, source_cells, strict=True)):
        sprite, bounds, offset = register(raw, scale)
        x = index * SIZE
        atlas.paste(sprite, (x, 0))
        if atlas.crop((x, 0, x + SIZE, SIZE)).tobytes() != sprite.tobytes():
            raise ValueError(f"Atlas pixels shifted in {phase}")
        file = emit(HERE / f"strength-seal-{phase}.png", encode(sprite), check)
        entries.append({**file, "state": phase, "sizePx": sprite.size, "atlasRectXYWH": (x, 0, SIZE, SIZE),
                        "sourceCellLTRB": source_rect, "cleanSourceWindowLTRB": clean_window,
                        "sourceAlpha8WindowRelativeLTRB": source_bounds,
                        "spriteAlpha8LTRB": bounds, "placementXY": offset})
        poses.append(sprite)
    masks = [p.getchannel("A").point(lambda value: 255 if value >= 128 else 0) for p in poses]
    outline = [ImageChops.difference(masks[0], other).histogram()[255] for other in masks[1:]]
    if max(outline) > masks[0].histogram()[255] * .12:
        raise ValueError(f"Seal outlines vary through the cycle: {outline}")
    luminance = [round(ImageStat.Stat(p.crop((42, 50, 119, 113)).convert("L")).mean[0], 1) for p in poses]
    if luminance[-1] < luminance[0] + 8:
        raise ValueError(f"Peak seal relief is not visibly brighter: {luminance}")
    contact, tracks, metrics = review(poses)
    sheet = emit(HERE / "strength-seal-atlas.png", encode(atlas), check)
    preview = emit(HERE / "strength-seal-contact.png", encode(contact), check)
    play = emit(HERE / "strength-seal-preview.apng", animate(tracks), check)
    proof = {
        "schemaVersion": 1, "artId": "spring-mountain-strength-seal", "source": record, "retainedDraft": draft,
        "sourceScale": scale, "states": entries, "atlas": {**sheet, "sizePx": atlas.size},
        "layout": {"referenceElementId": 17025, "footprintCells": (1, 1), "sourceMapGridPx": 40,
                   "referenceFrameCount": 3, "referenceFirstFrameSizePx": (40, 40),
                   "referenceElementOffsetRaw": (0, 0), "referenceFirstFrameOffsetRaw": (2, 7),
                   "referenceGridAttrRaw": (3840,), "artPivotPxTopLeft": (80, 80),
                   "artPivotBottomLeftNormalized": (0.5, 0.5)},
        "buildDependencies": [identity(NORMALIZER, NORMALIZER.read_bytes())],
        "preview": {**preview, "apng": play, "tileSizesPx": SCALES, "frameMs": TIMES,
                    "seamInputs": [identity(path, path.read_bytes()) for path in GROUNDS.values()],
                    "adjacentChangedPixelsAtRgbDelta25": metrics},
        "silhouetteXorPixelsVersusRestingAtAlpha128": outline, "centralLuminanceByPhase": luminance,
        "productionTimingAssigned": False, "userVisualAccepted": False,
    }
    emit(HERE / "manifest.json", (json.dumps(proof, indent=2) + "\n").encode("utf-8"), check)
    print(f"3 transparent seal phases with exact atlas recuts and real APNG; outline {outline}, "
          f"64/40px context differences {metrics}; luminance {luminance}")


if __name__ == "__main__":
    main()
