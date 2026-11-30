"""Slice four room states without clipping artwork that crosses the nominal cell division."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
MASTER = ROOT / "master-v1.png"
FILTER = Image.Resampling.LANCZOS
SPRITES = (
    ("seat-waiting.png", "Waiting", (0, 0, 640, 627)),
    ("seat-closed.png", "Closed", (640, 0, 1254, 627)),
    ("companion-ai.png", "AI", (0, 627, 580, 1254)),
    ("rooms-empty.png", "Empty rooms", (580, 627, 1254, 1254)),
)
REFERENCES = (
    ("assets/ui/jade-parchment-v1/references/team-ui.png", "组队用途、留白、纸绢和玉铜材质"),
    ("assets/ui/spring-festival-v1/ornaments/lantern.png", "少量朱砂点缀、暖金和灯笼形式"),
    ("assets/ui/spring-festival-v1/ornaments/knot.png", "朱砂结、手工金属包边和玉扣"),
)


def sha256(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def export():
    board = Image.new("RGBA", (576, 208), "#f7ebd8")
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 104, 575, 207), fill="#183c34")

    with Image.open(MASTER) as source:
        assert source.size == (1254, 1254) and source.mode == "RGBA"
        source_alpha = source.getchannel("A")
        assert source_alpha.getextrema() == (0, 255)
        report = []
        for index, (file, label, cell) in enumerate(SPRITES):
            tile = source.crop(cell)
            alpha = tile.getchannel("A")
            left, top, right, bottom = alpha.point(lambda value: 255 if value >= 4 else 0).getbbox()
            margin = min(left, top, tile.width - right, tile.height - bottom)
            assert margin >= 8
            cropped = tile.crop((left - 8, top - 8, right + 8, bottom + 8))
            original_counts = alpha.histogram()
            cropped_counts = cropped.getchannel("A").histogram()
            assert sum(original_counts[4:]) == sum(cropped_counts[4:])
            scale = 232 / max(cropped.size)
            size = tuple(round(length * scale) for length in cropped.size)
            cropped = cropped.convert("RGBa").resize(size, FILTER).convert("RGBA")
            sprite = Image.new("RGBA", (256, 256))
            sprite.paste(cropped, ((256 - size[0]) // 2, (256 - size[1]) // 2))
            assert sprite.getchannel("A").getextrema() == (0, 255)
            sprite.save(ROOT / file)
            report.append({
                "file": file,
                "sha256": sha256(ROOT / file),
                "size": list(sprite.size),
                "cellLTRB": list(cell),
                "sourceCropLTRB": [cell[0] + left - 8, cell[1] + top - 8,
                                   cell[0] + right + 8, cell[1] + bottom + 8],
                "discardedAlpha1To3Samples": sum(original_counts[1:4]) - sum(cropped_counts[1:4]),
                "discardedAlpha4PlusSamples": 0,
                "alphaExtrema": [0, 255],
            })
            x0 = index * 144
            for y0, foreground in ((0, "#4c3528"), (104, "#f7ebd8")):
                draw.text((x0 + 8, y0 + 6), label + "  32 / 48", fill=foreground)
                for offset, pixels in ((31, 32), (93, 48)):
                    chip = sprite.resize((pixels, pixels), FILTER)
                    board.alpha_composite(chip, (x0 + offset - pixels // 2, y0 + 62 - pixels // 2))
        board.convert("RGB").save(ROOT / "preview-32-48.png")
        return report


exports = export()
with (ROOT / "submission-v1.json").open(encoding="utf-8") as file:
    submitted = json.load(file)["input"]["referenced_image_paths"]
manifest = {
    "schemaVersion": 1,
    "artStatus": "candidate",
    "runtimeAdopted": False,
    "userVisualAccepted": False,
    "generator": {"tool": "image_gen.imagegen", "model": None, "submission": "submission-v1.json", "return": "result-v1.json"},
    "master": {"file": MASTER.name, "sha256": sha256(MASTER), "size": [1254, 1254]},
    "references": [{"absolutePath": path, "projectFile": file, "sha256": sha256(PROJECT / file), "purpose": purpose}
                   for path, (file, purpose) in zip(submitted, REFERENCES, strict=True)],
    "exports": exports,
    "preview": {"file": "preview-32-48.png", "sha256": sha256(ROOT / "preview-32-48.png")},
}
(ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
