"""Export the original roster-status icon atlas for the independent client."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
NAMES = ("trapped", "respawn", "departed", "carrying", "active")
LABELS = ("Trapped", "Respawn", "Departed", "Carrying", "Active")
OUTPUT_SIZE = 96
PAINT_SIZE = 84
ALPHA_FLOOR = 12


def sha(data):
    return hashlib.sha256(data).hexdigest()


def serialize(image):
    out = io.BytesIO()
    image.save(out, format="PNG", optimize=True)
    return out.getvalue()


def record(path, data):
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": sha(data)}


def store(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Existing export differs from regeneration: {path}")
    else:
        path.write_bytes(data)
    return record(path, data)


def frame_bounds(image, column, row):
    return (
        column * image.width // 3,
        row * image.height // 2,
        (column + 1) * image.width // 3,
        (row + 1) * image.height // 2,
    )


def alpha_from(image):
    return image.getchannel("A").point(lambda value: value if value >= ALPHA_FLOOR else 0)


def export_icon(atlas, cell):
    icon = atlas.crop(cell)
    alpha = alpha_from(icon)
    paint_bounds = alpha.getbbox()
    if not paint_bounds:
        raise ValueError(f"No painted icon in cell {cell}")
    left, top, right, bottom = paint_bounds
    if min(left, top, icon.width - right, icon.height - bottom) < 4:
        raise ValueError(f"Artwork touches the crop safety margin in cell {cell}")
    icon.putalpha(alpha)
    painted = icon.crop(paint_bounds)
    painted.thumbnail((PAINT_SIZE, PAINT_SIZE), Image.Resampling.LANCZOS, reducing_gap=3)
    canvas = Image.new("RGBA", (OUTPUT_SIZE, OUTPUT_SIZE))
    offset = ((OUTPUT_SIZE - painted.width) // 2, (OUTPUT_SIZE - painted.height) // 2)
    canvas.paste(painted, offset)
    if canvas.getchannel("A").getextrema()[0] != 0 or canvas.getchannel("A").getextrema()[1] < 245:
        raise ValueError(f"Export has invalid alpha in cell {cell}")
    app_icon = canvas.resize((22, 22), Image.Resampling.LANCZOS)
    if not any(app_icon.getchannel("A").histogram()[160:]):
        raise ValueError(f"Export has no visible silhouette at 22 px in cell {cell}")
    return canvas, (cell[0] + left, cell[1] + top, cell[0] + right, cell[1] + bottom)


def preview(icons):
    grid = Image.new("RGBA", (520, 190), "#fff3d4")
    draw = ImageDraw.Draw(grid)
    font = ImageFont.load_default(size=14)
    for row, (size, board, ink) in enumerate(((44, "#184239", "#fff3ce"), (22, "#f1e3b7", "#1c4338"))):
        y = row * 95
        draw.rectangle((0, y, 519, y + 94), fill=board)
        draw.text((7, y + 4), f"{size}px", font=font, fill=ink)
        for column, (name, icon) in enumerate(zip(LABELS, icons)):
            x = column * 104 + 52
            grid.alpha_composite(icon.resize((size, size), Image.Resampling.LANCZOS), (x - size // 2, y + 17))
            draw.text((x, y + 75), name, font=font, fill=ink, anchor="mm")
    return grid.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    source = HERE / "master-v2.png"
    source_data = source.read_bytes()
    generation = json.loads(source.with_suffix(".png.generation.json").read_bytes())
    source_record = record(source, source_data)
    if generation["sha256"] != source_record["sha256"]:
        raise ValueError("Master does not match the recorded generation")

    with Image.open(io.BytesIO(source_data)) as atlas:
        if atlas.mode != "RGBA" or atlas.getchannel("A").getextrema()[0] != 0:
            raise ValueError("Expected an RGBA atlas with true transparency")
        if alpha_from(atlas.crop(frame_bounds(atlas, 2, 1))).getbbox():
            raise ValueError("Expected bottom-right atlas cell to be blank")
        exports = []
        icons = []
        for index, name in enumerate(NAMES):
            cell = frame_bounds(atlas, index % 3, index // 3)
            icon, bounds = export_icon(atlas, cell)
            export = store(HERE / f"{name}.png", serialize(icon), args.check)
            exports.append({
                "id": name,
                **export,
                "width": icon.width,
                "height": icon.height,
                "alphaExtrema": list(icon.getchannel("A").getextrema()),
                "sourceCellLTRB": list(cell),
                "sourceCropLTRB": list(bounds),
                "masterSourceAlphaFloor": ALPHA_FLOOR,
            })
            icons.append(icon)

    scale_preview = store(HERE / "scale-preview.png", serialize(preview(icons)), args.check)
    manifest = {
        "schemaVersion": 1,
        "exports": exports,
        "scalePreview": scale_preview,
        "source": source_record,
        "userVisualAccepted": False,
    }
    content = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    store(HERE / "manifest.json", content, args.check)
    print(f"{len(exports)} icon exports verified" if args.check else f"{len(exports)} icons exported")


if __name__ == "__main__":
    main()
