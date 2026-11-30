"""Package the Sun Wukong profile still from the recorded transparent master."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
CANVAS = (512, 512)
THRESHOLD = 8
REFERENCES = (
    ("assets/characters/classics-preview-v1/preview-three-heroes-v1.png",
     "使用已确认的最右孙悟空造型、配色、面相和金箍；其余英雄及展示版式仅供上下文。"),
    ("assets/characters/classics-masters-v1/sun-wukong/master-rgba.png",
     "采用透明独立立绘的脸型、眉眼、金棕毛发、红巾、虎纹和雕花金箍棒。"),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    return {"file": path.relative_to(PROJECT).as_posix(), "sha256": sha(path.read_bytes())}


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Portrait replay differs for {path.name}")
    else:
        path.write_bytes(data)
    return record(path)


def png(image):
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def export(source):
    if source.mode != "RGBA" or source.size != (1254, 1254):
        raise ValueError("Unexpected returned portrait shape")
    alpha = source.getchannel("A")
    if alpha.getextrema() != (0, 255):
        raise ValueError("Native transparency and opaque artwork are required")
    key = alpha.point(lambda value: 255 if value >= THRESHOLD else 0)
    bbox = key.getbbox()
    if not bbox or not (0 < bbox[0] < bbox[2] < source.width and 0 < bbox[1] < bbox[3] < source.height):
        raise ValueError("Visible subject meets the source boundaries")
    cropped = source.crop(bbox)
    noise = cropped.getchannel("A").point(lambda value: 255 if value < THRESHOLD else 0)
    cropped.paste((0, 0, 0, 0), mask=noise)
    fitted = ImageOps.contain(cropped, (424, 424), Image.Resampling.LANCZOS)
    result = Image.new("RGBA", CANVAS)
    offset = ((result.width - fitted.width) // 2, (result.height - fitted.height) // 2)
    result.alpha_composite(fitted, offset)
    extents = result.getchannel("A").getextrema()
    content = result.getchannel("A").getbbox()
    if extents != (0, 255) or min(content[0], content[1], 512 - content[2], 512 - content[3]) < 40:
        raise ValueError("Avatar does not have the required transparent margins")
    return result, {
        "sourceVisibleAlphaThreshold": THRESHOLD, "sourceCropLTRB": list(bbox),
        "fittedSize": list(fitted.size), "fitOffset": list(offset),
        "alphaExtrema": list(extents), "alphaBoundingBoxLTRB": list(content),
    }


def make_preview(portrait):
    image = Image.new("RGBA", (404, 196), "#f7edda")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 98, 403, 195), fill="#244b41")
    font = ImageFont.load_default(size=13)
    for center_x, size in ((72, 32), (186, 56), (321, 80)):
        draw.text((center_x, 13), f"{size} px", font=font, fill="#284239", anchor="mm")
        sample = portrait.resize((size, size), Image.Resampling.LANCZOS)
        for center_y in (58, 146):
            image.alpha_composite(sample, (center_x - size // 2, center_y - size // 2))
    return image.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    master = HERE / "master-v1.png"
    provenance = HERE / "master-v1.png.generation.json"
    master_record = record(master)
    raw_provenance = json.loads(provenance.read_bytes())
    if raw_provenance["sha256"] != master_record["sha256"] or raw_provenance["route"] != "builtin":
        raise ValueError("Stored master differs from the proven generation")
    request = json.loads((HERE / "submission-v1.json").read_bytes())["input"]
    references = []
    for (relative, purpose), actual in zip(REFERENCES, request["referenced_image_paths"], strict=True):
        target = (PROJECT / relative).resolve(strict=True)
        if target != Path(actual).resolve(strict=True):
            raise ValueError("Recorded image reference does not match the actual attachment")
        references.append({**record(target), "absolutePath": target.as_posix(), "purpose": purpose})
    if [{k: ref[k] for k in ("file", "sha256")} for ref in references] != [
        {k: ref[k] for k in ("file", "sha256")} for ref in raw_provenance["references"]
    ]:
        raise ValueError("Reference bytes differ from the requested source chain")
    with Image.open(master) as source:
        final, geometry = export(source)
    portrait = save(HERE / "portrait.png", png(final), args.check)
    preview = save(HERE / "portrait-scale-preview.png", png(make_preview(final)), args.check)
    manifest = {
        "schemaVersion": 1,
        "hero": "sun-wukong",
        "displayName": "孙悟空",
        "purpose": "character-profile-bust",
        "portrait": {**portrait, "size": list(CANVAS), **geometry},
        "master": master_record,
        "generation": record(provenance),
        "actualReferences": references,
        "preview": {**preview, "displaySizes": [32, 56, 80], "members": [portrait]},
        "userVisualAccepted": False,
        "nativeRuntimeVerified": False,
    }
    data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    save(HERE / "manifest.json", data, args.check)
    print(json.dumps({"portrait": portrait, "replayMatched": args.check}))


if __name__ == "__main__":
    main()
