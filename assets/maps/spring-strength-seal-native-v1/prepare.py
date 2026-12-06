"""Export the original strength seal and its expanding effects to the three native slots."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy
import struct

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = HERE.parent / "spring-strength-seal-17025-v1/manifest.json"
MASTER = HERE / "fx-master-v1.png"
RECEIPT = HERE / "fx-master-v1.png.generation.json"
PROMPT = HERE / "prompt-v1.txt"
HELPER = ROOT / "assets/effects/spring-bubble-break-v1/prepare.py"
CODEC = ROOT / "scripts/native-ui-format.py"
READER = ROOT / "scripts/inspect-reference-dimg.py"
WRITER = runpy.run_path(str(HELPER))
NATIVE = runpy.run_path(str(CODEC))
TARGET = "object/mapElem/common/elem25_stand.img"
WINDOWS = [(40, 40, [2, 7]), (84, 73, [-22, -17]), (111, 88, [-36, -32])]
PLACEMENTS = {
    "mine14_8": [(1, 7, 6)],
    "mine15_8": [(1, 7, 6)],
    "town15_8": [(1, 7, 0)],
}
SURFACES = (
    ("Mine", HERE.parent / "mine/pieces/4003-mine-v1.png"),
    ("Town", HERE.parent / "town/pieces/3001-wood-floor.png"),
)
FX_SLOTS = (
    (0, (4, 5, 81, 69), 205),
    (1, (5, 2, 106, 86), 225),
)
STATES = ("Rest", "Gather", "Peak")
FRAME_KEYS = (
    "index", "offset", "rawMarker", "frameOffset", "pixelMode", "width", "height",
    "unknownImageHeaderWord", "empty", "pixelDataOffset", "pixelByteLength",
)
RESAMPLE = Image.Resampling.LANCZOS


def read(path):
    return json.loads(path.read_bytes())


def record(path):
    return WRITER["identify"](path, path.read_bytes())


def metadata_and_template(art):
    metadata_file = ROOT / art["motionMetadata"]["file"]
    if record(metadata_file) != art["motionMetadata"]:
        raise ValueError("Motion metadata differs from the art contract")
    evidence = read(metadata_file)
    native = evidence["dimg"]
    frames = [(slot["width"], slot["height"], slot["frameOffset"]) for slot in native["frames"]]
    if (art["elementId"] != 17025 or art["density"] != 4 or evidence["candidateElementIds"] != [17025]
            or evidence["resourcePath"].replace("\\", "/") != TARGET
            or native["declaredCanvas"] != [111, 88] or native["directions"] != 1
            or native["version"] != 65536 or native["frameCount"] != 3 or frames != WINDOWS
            or evidence["encodedRasterGroupCount"] != 3
            or any(slot["empty"] or slot["pixelMode"] != 3 for slot in native["frames"])):
        raise ValueError("Native motion and exact image slot declarations changed")

    # Reconstruct the structure from numeric metadata. Source raster bytes
    # are never inputs to the replacement image.
    framing = bytearray(b"QQF\x1aDIMG" + struct.pack(
        "<8I", native["version"], native["frameInfoSize"], native["frameCount"],
        native["directions"], *native["unknownHeaderWordsAt24And28"], *native["declaredCanvas"],
    ))
    for slot in native["frames"]:
        framing.extend(struct.pack(
            "<Iii4I", slot["rawMarker"], *slot["frameOffset"], slot["pixelMode"],
            slot["width"], slot["height"], slot["unknownImageHeaderWord"],
        ))
        framing.extend(bytes(slot["pixelByteLength"]))
    decoded, _ = NATIVE["inspect_native"](bytes(framing), metadata_only=True)
    if (len(framing) != native["byteLength"]
            or any([left[k] for k in FRAME_KEYS] != [right[k] for k in FRAME_KEYS]
                   for left, right in zip(native["frames"], decoded["frames"], strict=True))):
        raise ValueError("Rebuilt numeric framing differs from the source declarations")
    return evidence, bytes(framing)


def verify_source(evidence, template):
    source = evidence["source"]
    package = (ROOT / source["packageFile"]).read_bytes()
    index = (ROOT / source["indexFile"]).read_bytes()
    reader = NATIVE["reader"]
    if (sha256(index).hexdigest() != source["indexSHA256"]
            or sha256(package).hexdigest() != source["packageSHA256PriorPinned"]):
        raise ValueError("Local reference package is not the pinned source")
    entry = source["indexEntry"]
    if reader.parse_index(index, len(package))["entries"][entry["ordinal"]] != entry:
        raise ValueError("Native package entry moved")
    actual, compressed_hash = reader.unpack_resource(package, entry)
    if (sha256(actual).hexdigest() != source["rawResourceSHA256"]
            or compressed_hash != source["compressedChunkSHA256"]):
        raise ValueError("Native stream failed hash verification")
    for slot in evidence["dimg"]["frames"]:
        start = 0 if slot["index"] == 0 else slot["offset"]
        end = slot["pixelDataOffset"]
        if actual[start:end] != template[start:end]:
            raise ValueError("Rebuilt framing differs from the original numeric structure")
    for name, expected in PLACEMENTS.items():
        map_data = read(ROOT / "references/qqtang-map-data/maps" / f"{name}.json")
        width = map_data["header"]["width"]
        actual = [(layer["index"], i % width, i // width) for layer in map_data["layers"]
                  for i, value in enumerate(layer["values"]) if value == 17025]
        if actual != expected:
            raise ValueError(f"Map cells changed: {name}")


def resize(image, size):
    return image.convert("RGBa").resize(size, RESAMPLE).convert("RGBA")


def soft_effect(sheet, spec, size):
    column, target, opacity = spec
    left, right = column * 512, (column + 1) * 512
    cell = sheet.crop((left, 0, right, 512))
    alpha = cell.getchannel("A")
    bounds = alpha.point(lambda a: 255 if a >= 22 else 0).getbbox()
    if not bounds or min(bounds[0], bounds[1], 512 - bounds[2], 512 - bounds[3]) < 8:
        raise ValueError("Effects master is missing a phase or crowded at the source cell")
    cell.putalpha(alpha.point(lambda a: (max(0, a - 22) * opacity + 116) // 233))
    layer = Image.new("RGBA", size)
    x, y, xmax, ymax = target
    layer.paste(resize(cell.crop(bounds), ((xmax - x) * 4, (ymax - y) * 4)), (4 * x, 4 * y))
    return layer, {"sheetCellLTRB": [left, 0, right, 512], "sourceAlpha22Bounds": bounds,
                   "targetLogicalLTRB": target, "maximumEffectAlpha": opacity}


def pictures_for_slots(art, sheet):
    pictures, stage_metrics = {}, []
    for index, ((width, height, offset), frame) in enumerate(zip(WINDOWS, art["frames"], strict=True)):
        path = ROOT / frame["file"]
        expected_art_origin = [(2 - offset[0]) * 4, (7 - offset[1]) * 4]
        if (frame["sha256"] != record(path)["sha256"] or frame["sourceFrameIndex"] != index
                or frame["sourceFrameOffsetRaw"] != offset or frame["sourceNativeSize"] != [width, height]
                or frame["originalArtTopLeftInFrame4x"] != expected_art_origin):
            raise ValueError(f"Source art geometry or provenance differs in slot {index}")
        with Image.open(path) as png:
            if png.mode != "RGBA" or png.size != (4 * width, 4 * height):
                raise ValueError(f"Invalid registered source-art window in slot {index}")
            face = png.copy()
        effect = None
        if index:
            back, effect = soft_effect(sheet, FX_SLOTS[index - 1], face.size)
            combined = Image.alpha_composite(back, face)
        else:
            combined = face
        native = resize(combined, (width, height))
        alpha = native.getchannel("A")
        visible = alpha.point(lambda a: 255 if a >= 8 else 0).getbbox()
        if (not visible or min(visible[0], visible[1], width - visible[2], height - visible[3]) < 1
                or alpha.getextrema() != (0, 255)):
            raise ValueError(f"Native silhouette is empty or clips a slot border at {index}")
        extent = (visible[2] - visible[0], visible[3] - visible[1])
        stage_metrics.append({"frameIndex": index, "sourceArt": record(path),
                              "effect": effect, "alpha8BoundsLTRB": visible, "alpha8Extent": extent,
                              "alpha24Pixels": sum(alpha.histogram()[24:])})
        if (index and (min(a - b for a, b in zip(extent, stage_metrics[-2]["alpha8Extent"], strict=True)) < 6
                       or stage_metrics[-1]["alpha24Pixels"] <= stage_metrics[-2]["alpha24Pixels"])):
            raise ValueError(f"Phase {index} lacks a distinct area of expanding visible effects")
        pictures[index] = native
    return pictures, stage_metrics


def contact_sheet(frames):
    board = Image.new("RGBA", (404, 210), "#172c2e")
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=12)
    for index, state in enumerate(STATES):
        draw.text((106 + 113 * index, 8), state, fill="#f9eac0", font=font, anchor="mt")
    for index, (label, tile_path) in enumerate(SURFACES):
        row = 21 + 94 * index
        draw.text((7, row + 40), label, fill="#f9eac0", font=font)
        with Image.open(tile_path) as tex:
            tile = resize(tex.convert("RGBA"), (40, 40))
        for column, (native_slot, image) in enumerate(frames):
            scene = Image.new("RGBA", (120, 120))
            for y in range(0, 120, 40):
                for x in range(0, 120, 40):
                    scene.alpha_composite(tile, (x, y))
            scene = scene.crop((0, 0, 111, 88))
            dx, dy = native_slot["frameOffset"]
            scene.alpha_composite(image, (dx + 36, dy + 32))
            board.alpha_composite(scene, (51 + 113 * column, row))
    return board.convert("RGB")


def export(check, source):
    art = read(ART)
    evidence, template = metadata_and_template(art)
    if source:
        verify_source(evidence, template)
    receipt = read(RECEIPT)
    ref = art["frames"][2]["sourceArt"]["file"]
    if (receipt["sha256"] != record(MASTER)["sha256"] or not receipt["used_openai_api_key"]
            or receipt["route"] != "openai_images_api" or receipt["output_path"] != record(MASTER)["file"]
            or receipt["model_requested"] != "gpt-image-2.6-sunburst" or receipt["quality_requested"] != "max"
            or receipt["references"] != [ref] or record(ROOT / ref) != art["frames"][2]["sourceArt"]):
        raise ValueError("The effects master differs from its pinned generation provenance")
    with Image.open(MASTER) as sheet:
        if sheet.mode != "RGBA" or sheet.size != (1024, 1024):
            raise ValueError("Expected two 512px transparent cells in the effects master")
        pictures, metrics = pictures_for_slots(art, sheet)
    payload, _, decoded = NATIVE["replace_frames"](template, pictures)
    for slot, image in decoded:
        index = slot["index"]
        channel_limits = (5, 3, 5, 4)
        errors = [high for _, high in ImageChops.difference(pictures[index], image).getextrema()]
        if any(error > tolerance for error, tolerance in zip(errors, channel_limits, strict=True)):
            raise ValueError(f"RGB565/alpha conversion exceeded one quantization interval at slot {index}")
        metrics[index]["maxChannelErrorRGBA"] = errors
        metrics[index]["decodedFrame"] = WRITER["png"](HERE / f"native-frame-{index:02}.png", image, check)
    manifest = {
        "schemaVersion": 1, "elementId": 17025, "nativePath": TARGET,
        "artWindowManifest": record(ART), "metadata": art["motionMetadata"],
        "nativeOriginalSha256": evidence["source"]["rawResourceSHA256"],
        "sourcePlacementEvidence": [
            {"sourceMap": f"{name}.map", "layer": layer, "x": x, "y": y}
            for name, cells in PLACEMENTS.items() for layer, x, y in cells
        ],
        "effectMaster": record(MASTER), "generationReceipt": record(RECEIPT), "prompt": record(PROMPT),
        "container": WRITER["write"](HERE / "elem25_stand.img", payload, check),
        "frames": metrics,
        "contactSheet": WRITER["png"](HERE / "native-contact.png", contact_sheet(decoded), check),
        "codecs": [record(CODEC), record(READER), record(HELPER)],
        "previewSurfaces": [record(path) for _, path in SURFACES],
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }
    WRITER["write"](HERE / "manifest.json", (json.dumps(manifest, indent=2) + "\n").encode(), check)
    print("17025: exact native slots, expanding silhouettes, RGB565/alpha and three decoded previews verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true", help="Also check inert local package and map records")
    options = parser.parse_args()
    export(options.check, options.verify_source)
