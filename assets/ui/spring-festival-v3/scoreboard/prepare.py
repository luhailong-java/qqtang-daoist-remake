"""Export the three Spring Festival scoreboard plates and verify their text area."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
SIZE = (768, 160)
CORNER_SLICE = (26, 108)
INK = (255, 243, 213)
PARCHMENT = (244, 233, 208, 255)
ASSETS = (
    ("team-red", (113, 101, 1336, 333), (0, 0, 1448, 375), "Red team"),
    ("timer", (121, 416, 1327, 669), (0, 375, 1448, 715), "Time"),
    ("team-blue", (113, 760, 1335, 991), (0, 715, 1448, 1086), "Blue team"),
)
PROOF_SIZES = ((96, 34, 5, 13), (116, 38, 5, 16), (144, 46, 6, 19))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def record(path, data):
    return {"file": path.relative_to(PROJECT).as_posix(), "sha256": digest(data)}


def save(path, data, verify):
    if verify:
        if path.read_bytes() != data:
            raise ValueError(f"Rebuild differs for {path.name}")
    else:
        path.write_bytes(data)
    return record(path, data)


def png(image):
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def scoreplate(source, box, row, label):
    source_alpha = source.getchannel("A")
    strip = source_alpha.crop(row).histogram()
    crop = source.crop(box)
    alpha = crop.getchannel("A")
    before = alpha.histogram()
    if sum(before[4:]) != sum(strip[4:]):
        raise ValueError(f"Selected crop would omit visible pixels for {label}")

    weak_alpha = alpha.point(lambda value: 255 if value < 4 else 0)
    crop.paste((0, 0, 0, 0), mask=weak_alpha)
    crop.thumbnail((744, 144), Image.Resampling.LANCZOS)
    plate = Image.new("RGBA", SIZE)
    offset = tuple((target - actual) // 2 for target, actual in zip(SIZE, crop.size, strict=True))
    plate.alpha_composite(crop, offset)
    if plate.getchannel("A").getextrema() != (0, 255):
        raise ValueError(f"{label} must contain both solid material and genuine transparency")
    return plate, sum(strip[1:4]), crop.size, offset


def draw_nine_slice(asset, width, height, inset_y, inset_x):
    source_y, source_x = CORNER_SLICE
    xs = (0, source_x, asset.width - source_x, asset.width)
    ys = (0, source_y, asset.height - source_y, asset.height)
    dx = (0, inset_x, width - inset_x, width)
    dy = (0, inset_y, height - inset_y, height)
    result = Image.new("RGBA", (width, height))
    for row, (top, bottom) in enumerate(zip(ys, ys[1:])):
        for column, (left, right) in enumerate(zip(xs, xs[1:])):
            patch = asset.crop((left, top, right, bottom))
            patch = patch.resize((dx[column + 1] - dx[column], dy[row + 1] - dy[row]), Image.Resampling.LANCZOS)
            result.alpha_composite(patch, (dx[column], dy[row]))
    return result


def luminance(rgb):
    def linear(channel):
        value = channel / 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    return sum(weight * linear(value) for value, weight in zip(rgb[:3], (0.2126, 0.7152, 0.0722), strict=True))


def proof(assets):
    preview = Image.new("RGBA", (594, 238), PARCHMENT)
    draw = ImageDraw.Draw(preview)
    heading = ImageFont.load_default(size=13)
    examples = ("R  18", "02:37", "B  26")
    checks = [[] for _ in assets]

    for column, (width, height, inset_y, inset_x) in enumerate(PROOF_SIZES):
        center_x = 99 + 198 * column
        draw.text((center_x, 19), f"{width} x {height}", font=heading, fill="#183a32", anchor="mm")
        number = ImageFont.load_default(size=round(height * 0.56))
        for row, (asset, example) in enumerate(zip(assets, examples, strict=True)):
            chip = draw_nine_slice(asset, width, height, inset_y, inset_x)
            fill = Image.alpha_composite(Image.new("RGBA", chip.size, PARCHMENT), chip)
            safe_box = (round(width * 0.22), round(height * 0.27), round(width * 0.78), round(height * 0.73))
            center_alpha = chip.getchannel("A").crop(safe_box).getextrema()[0]
            brightest = max(luminance(pixel) for pixel in fill.crop(safe_box).get_flattened_data())
            ratio = (luminance(INK) + 0.05) / (brightest + 0.05)
            if center_alpha < 250 or ratio < 4.5:
                raise ValueError(f"Live label is too low contrast at {width} x {height}")
            checks[row].append({
                "size": [width, height],
                "destinationInsetsTRBL": [inset_y, inset_x, inset_y, inset_x],
                "safeLabelBoxLTRB": list(safe_box),
                "minBackgroundAlpha": center_alpha,
                "minContrastRatio": round(ratio, 2),
            })
            center_y = 61 + row * 65
            preview.alpha_composite(chip, (center_x - width // 2, center_y - height // 2))
            draw.text((center_x, center_y), example, font=number, fill=INK, anchor="mm")
    return preview.convert("RGB"), checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    master_file = HERE / "master-v1.png"
    generation_file = HERE / "master-v1.png.generation.json"
    master = record(master_file, master_file.read_bytes())
    generation = record(generation_file, generation_file.read_bytes())
    generation_data = json.loads(generation_file.read_bytes())
    if generation_data["sha256"] != master["sha256"] or generation_data["route"] != "builtin":
        raise ValueError("Master no longer matches the recorded image tool result")

    with Image.open(master_file) as source:
        if source.mode != "RGBA" or source.size != (1448, 1086):
            raise ValueError("Unexpected master geometry")
        exports = []
        plates = []
        for name, crop, row, label in ASSETS:
            plate, low_alpha, fitted_size, offset = scoreplate(source, crop, row, label)
            filename = HERE / f"{name}.png"
            exports.append({
                **save(filename, png(plate), args.check),
                "id": name,
                "role": label,
                "size": list(SIZE),
                "sourceCropLTRB": list(crop),
                "sourceRowLTRB": list(row),
                "postCropFittedSize": list(fitted_size),
                "fitOffset": list(offset),
                "alphaExtrema": [0, 255],
                "sourceNoisePixelsAtAlpha1To3": low_alpha,
            })
            plates.append(plate)

    preview, checks = proof(plates)
    for export, sizes in zip(exports, checks, strict=True):
        export["textProofs"] = sizes

    manifest = {
        "schemaVersion": 1,
        "master": master,
        "generation": generation,
        "sourceSlicesTRBL": [26, 108, 26, 108],
        "liveLabelColor": "#fff3d5",
        "exports": exports,
        "preview": save(HERE / "scoreboard-scale-preview.png", png(preview), args.check),
        "userVisualAccepted": False,
    }
    save(HERE / "manifest.json", (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode(), args.check)
    print(json.dumps({"files": len(exports), "replayMatched": args.check}))


if __name__ == "__main__":
    main()
