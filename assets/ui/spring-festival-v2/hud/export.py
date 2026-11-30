"""Export the returned HUD atlas into consistent 256 px transparent UI sprites."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
MASTER = ROOT / "master-v1.png"
RESAMPLE = Image.Resampling.LANCZOS
SPRITES = (
    ("direction-base.png", 0, 0),
    ("bubble-action.png", 1, 0),
    ("needle-action.png", 0, 1),
    ("pause-mark.png", 1, 1),
)
PURPOSES = (
    "已有玉绿箭头的形制、控件尺度和浅色底对比",
    "糖泡动作的透明玉色球体和云纹识别",
    "铜针动作的单根针、针眼和玉扣识别",
    "道家 Q 版春节朱砂、暖金和手绘漆面高光",
)
REFERENCE_FILES = (
    "assets/ui/touch-icons-20261113/up.png",
    "assets/effects/bubbles/bomb-1/00.png",
    "assets/runtime/battle-props-20261112/needle.png",
    "assets/ui/spring-festival-v1/ornaments/lantern.png",
)


def sha256(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def transparent_enclosure(image):
    exposed = image.getchannel("A").point(lambda alpha: 255 if alpha <= 8 else 0)
    ImageDraw.floodfill(exposed, (0, 0), 128)
    return exposed.histogram()[255]


def export_sprites():
    with Image.open(MASTER) as source:
        assert source.mode == "RGBA" and source.width == source.height and source.width % 2 == 0
        assert source.getchannel("A").getextrema() == (0, 255)
        width = source.width // 2
        sprites = {}
        report = []
        for name, column, row in SPRITES:
            x, y = column * width, row * width
            cell = source.crop((x, y, x + width, y + width))
            alpha = cell.getchannel("A")
            clear_bbox = alpha.point(lambda value: 255 if value >= 4 else 0).getbbox()
            left, top, right, bottom = clear_bbox
            margin = min(left, top, width - right, width - bottom)
            assert margin >= 8
            crop_box = (left - 8, top - 8, right + 8, bottom + 8)
            crop = cell.crop(crop_box)
            assert sum(alpha.histogram()[4:]) == sum(crop.getchannel("A").histogram()[4:])
            scale = 232 / max(crop.size)
            fit_size = tuple(round(side * scale) for side in crop.size)
            fit = crop.convert("RGBa").resize(fit_size, RESAMPLE).convert("RGBA")
            sprite = Image.new("RGBA", (256, 256))
            sprite.paste(fit, ((256 - fit.width) // 2, (256 - fit.height) // 2))
            needle_hole = transparent_enclosure(sprite) if name == "needle-action.png" else None
            assert sprite.getchannel("A").getextrema() == (0, 255)
            assert needle_hole is None or needle_hole > 0
            sprite.save(ROOT / name)
            sprites[name] = sprite
            report.append({
                "file": name,
                "sha256": sha256(ROOT / name),
                "size": list(sprite.size),
                "sourceCellLTRB": [x, y, x + width, y + width],
                "masterCropLTRB": [x + crop_box[0], y + crop_box[1], x + crop_box[2], y + crop_box[3]],
                "sourceCellMinMarginAtAlpha4Percent": round(100 * margin / width, 2),
                "discardedAlpha1To3Samples": sum(alpha.histogram()[1:4]) - sum(crop.getchannel("A").histogram()[1:4]),
                "discardedAlpha4PlusSamples": 0,
                "sizeBeforeCenteredPadding": list(fit_size),
                "alphaExtrema": list(sprite.getchannel("A").getextrema()),
                "enclosedNearlyClearPixels": needle_hole,
                "enclosedNearlyClearPixelsAt32": transparent_enclosure(sprite.resize((32, 32), RESAMPLE)) if needle_hole else None,
            })
        return source.size, report, sprites


def preview(sprites, arrow_path):
    board = Image.new("RGBA", (544, 208), "#f7ebd8")
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 104, 543, 207), fill="#183c34")
    labels = ("Direction", "Bubble", "Needle", "Pause")
    with Image.open(arrow_path) as icon:
        arrow = icon.convert("RGBA")
    for index, (sprite, label) in enumerate(zip(sprites.values(), labels)):
        x0 = index * 136
        for y0, color in ((0, "#4c3528"), (104, "#f7ebd8")):
            draw.text((x0 + 8, y0 + 7), label + "  32 / 48", fill=color)
            for offset, size in ((27, 32), (84, 48)):
                x, y = x0 + offset - size // 2, y0 + 59 - size // 2
                chip = sprite.resize((size, size), RESAMPLE)
                if index == 0:
                    glyph_size = round(size * 0.62)
                    glyph = arrow.resize((glyph_size, glyph_size), RESAMPLE)
                    chip.alpha_composite(glyph, ((size - glyph_size) // 2, (size - glyph_size) // 2))
                board.alpha_composite(chip, (x, y))
    board.convert("RGB").save(ROOT / "preview-32-48.png")


with (ROOT / "submission-v1.json").open(encoding="utf-8") as file:
    submitted_paths = json.load(file)["input"]["referenced_image_paths"]
master_size, exports, sprites = export_sprites()
preview(sprites, PROJECT / REFERENCE_FILES[0])
manifest = {
    "schemaVersion": 1,
    "artStatus": "candidate",
    "runtimeAdopted": False,
    "userVisualAccepted": False,
    "generator": {"tool": "image_gen.imagegen", "model": None, "submission": "submission-v1.json", "return": "result-v1.json"},
    "master": {"file": MASTER.name, "sha256": sha256(MASTER), "size": list(master_size)},
    "references": [{"absolutePath": submitted, "projectFile": file, "sha256": sha256(PROJECT / file),
                    "purpose": purpose}
                   for submitted, file, purpose in zip(submitted_paths, REFERENCE_FILES, PURPOSES, strict=True)],
    "exports": exports,
    "preview": {"file": "preview-32-48.png", "sha256": sha256(ROOT / "preview-32-48.png")},
}
(ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
