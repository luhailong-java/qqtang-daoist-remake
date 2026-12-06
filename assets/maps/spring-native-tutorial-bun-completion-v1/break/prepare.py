"""Build four original, independently authored Bun block break sequences."""

import argparse
from pathlib import Path
import sys

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "standing"))
from native_frame_codec import ROOT, alpha, capture, digest, encode, json_write, load_image, measure, png_write, read, record, write


SOURCE = HERE / "source-framing.json"
ATLAS = HERE / "break-atlas-v1.png"
RECEIPT = HERE / "break-atlas-v1.png.generation.json"
PROMPT = HERE / "break-atlas-prompt.txt"
MATRIX = ROOT / "assets/native-client-ui/spring-native-tutorial-map-art-v1/map-prerequisites.json"
ART = {
    8001: "8001-green-block.png",
    8002: "8002-green-block-leaf.png",
    8003: "8003-yellow-block.png",
    8004: "8004-yellow-block-peel.png",
}
PATHS = {element: f"object/mapElem/bun/elem{element - 8000}_die.img" for element in ART}
PIECES = ROOT / "assets/maps/bun/pieces"
PHASES = ["impact", "rupture", "lift", "settling"]


def atlas_reference():
    atlas_record = record(ATLAS)
    receipt = read(RECEIPT)
    reference_names = [Path(path.replace("\\", "/")).name for path in receipt["references"]]
    if (receipt["sha256"] != atlas_record["sha256"] or reference_names != list(ART.values())
            or not receipt["used_openai_api_key"] or receipt["model_requested"] != "gpt-image-2.6-sunburst"
            or receipt["quality_requested"] != "max" or receipt["background_requested"] != "transparent"):
        raise ValueError("The break sheet cannot be tied to the approved image request")
    return {
        "album": atlas_record, "prompt": record(PROMPT), "generation": record(RECEIPT),
        "usedOpenAiApiKey": receipt["used_openai_api_key"], "apiKeySlot": receipt["key_slot"],
        "apiKeyMasked": receipt["key_masked"], "model": receipt["model_requested"],
        "quality": receipt["quality_requested"], "references": [record(PIECES / name) for name in ART.values()],
    }


def fit(sheet, row, frame):
    left = frame["index"] * 384
    top = row * 384
    rect = [left, top, left + 384, top + 384]
    cell = sheet.crop(rect)
    crop = alpha(cell, 32)["bounds"]
    if crop is None or min(crop[0], crop[1], 384 - crop[2], 384 - crop[3]) < 20:
        raise ValueError("Sheet cell is empty, clipped, or touches the neighboring sprite")
    if cell.getchannel("A").getextrema()[0] != 0:
        raise ValueError("The atlas cell has no transparent background")
    own = cell.crop(crop)
    width, height = frame["size"]
    aspect_delta = abs((own.width / own.height) / (width / height) - 1)
    if aspect_delta > 0.15:
        raise ValueError("A break frame needs more aspect adjustment than its original frame window allows")
    return own.resize((width, height), Image.Resampling.LANCZOS), rect, crop, round(aspect_delta, 6)


def preview(lanes):
    tile_width, tile_height = 58, 65
    image = Image.new("RGBA", (tile_width * 4, tile_height * 4), "#223c36")
    for y, frames in enumerate(lanes):
        for x, (frame, decoded) in enumerate(frames):
            ground = Image.new("RGBA", (tile_width - 2, tile_height - 2), "#334c42")
            draw = ImageDraw.Draw(ground)
            draw.line((3, 60, tile_width - 7, 60), fill="#5d7360")
            dx, dy = frame["offset"]
            ground.alpha_composite(decoded, (4 + dx, 2 + dy))
            image.alpha_composite(ground, (x * tile_width + 1, y * tile_height + 1))
    return image.resize((image.width * 2, image.height * 2), Image.Resampling.NEAREST)


def export(check):
    provenance = atlas_reference()
    sheet = load_image(ATLAS)
    if sheet.size != (1536, 1536):
        raise ValueError("Unexpected 4×4 break atlas dimensions")
    source = read(SOURCE)["resources"]
    matrix = read(MATRIX)["rows"]
    rows = next(group["rows"] for group in matrix if group["map"] == "map/bun06_8.map")
    by_id = {row["id"]: row for row in rows}
    items, lanes, hashes = [], [], set()
    for y, (element, path) in enumerate(PATHS.items()):
        contract = source[path]
        frames = contract["frames"]
        row = by_id[element]
        if (row["classImageId"] != element or path not in row["existingSourcePathVariants"]
                or row["size"] != [1, 1] or row["lifeTime"] != 1 or row["canMove"] != 0
                or contract["directionCount"] != 1 or contract["frameCount"] != len(PHASES)
                or [f["index"] for f in frames] != list(range(len(PHASES)))
                or any(frame["pixelMode"] != 3 for frame in frames)
                or len({f["payloadSha256"] for f in frames}) != len(PHASES)):
            raise ValueError(f"Break registration or source alias pattern differs for {element}")
        fitted = [fit(sheet, y, frame) for frame in frames]
        native, decoded_frames = encode(contract, {i: result[0] for i, result in enumerate(fitted)})
        out = HERE / str(element)
        decoded_records = []
        for frame, decoded, (_, rect, crop, aspect_delta) in zip(frames, decoded_frames, fitted, strict=True):
            coverage = {}
            for threshold, actual in measure(decoded).items():
                expected = frame["alpha"][threshold]
                if (actual["bounds"] is None
                        or max(abs(a - b) for a, b in zip(actual["bounds"], expected["bounds"], strict=True)) > 1):
                    raise ValueError(f"Break envelope exceeded the original window for {element}, {frame['index']}")
                ratio = actual["visiblePixels"] / expected["visiblePixels"]
                if not 0.8 <= ratio <= 1.2:
                    raise ValueError(f"Break fragment coverage differs too much for {element}, {frame['index']}")
                coverage[threshold] = {"source": expected, "decoded": actual, "ratio": round(ratio, 6)}
            if decoded.getchannel("A").getextrema() != (0, 255):
                raise ValueError("Break art lost its transparency or opaque body")
            decoded_hash = digest(decoded.tobytes())
            if decoded_hash in hashes:
                raise ValueError("Two native break sprites incorrectly reuse the same raster")
            hashes.add(decoded_hash)
            index = frame["index"]
            decoded_records.append({
                "index": index, **png_write(out / f"native-{index:02d}.png", decoded, check),
                "phase": PHASES[index], "size": frame["size"], "offset": frame["offset"],
                "sourceCellLTRB": rect, "sourceTrimLTRB": crop, "aspectAdjustment": aspect_delta,
                "decodedRgbaSha256": decoded_hash, "coverage": coverage,
            })
        lanes.append(list(zip(frames, decoded_frames, strict=True)))
        items.append({
            "nativePath": path, "sourceSha256": contract["sourceSha256"],
            **write(out / Path(path).name, native, check), "frames": decoded_records,
            "tutorialMapPositions": row["layerPositions"],
        })
    json_write(HERE / "manifest.json", {
        "schemaVersion": 1, "tutorialMap": "map/bun06_8.map", "sourceFraming": record(SOURCE),
        "mapPrerequisites": record(MATRIX), "artProvenance": provenance,
        "items": items, "decodedContactSheet": png_write(HERE / "native-break-review-2x.png", preview(lanes), check),
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }, check)
    print(f"{len(items)} bun break resources, {len(hashes)} distinct native frames, exact frame windows and offsets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--capture-source", action="store_true")
    args = parser.parse_args()
    if args.capture_source:
        json_write(SOURCE, capture(PATHS.values()), args.check)
    export(args.check)
