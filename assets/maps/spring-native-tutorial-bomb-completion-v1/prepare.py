"""Register and verify the remaining original art for the bomb tutorial replay map."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
import struct

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BOMB = HERE.parent / "bomb"
CODEC = runpy.run_path(str(ROOT / "scripts/native-ui-format.py"))
GEOMETRY = HERE / "source-geometry.json"
MAP = ROOT / "references/qqtang-map-data/maps/bomb04_8.json"
SOURCE = ROOT / ".artifacts/reference-inputs"
ALPHA_LEVELS = (8, 32, 128)
ARTWORK = {
    7003: ("pieces/7003-spectators-own-01.png",),
    7004: ("pieces/7004-spectators-own-02.png",),
    7007: ("pieces/7007-goal-left-v3.png",),
    7010: tuple(f"animation-candidates/7010/frames-compatible-x4/frame-{i:03d}.png" for i in range(4)),
}
FACE_CENTERS = {7003: (208, 344, 491, 605, 754, 878), 7004: (226, 341, 460, 589, 724, 846)}
GRASS = BOMB / "pieces/7001-turf-light.png"


def digest(data):
    return sha256(data).hexdigest()


def record(path, data=None):
    return {"file": path.relative_to(ROOT).as_posix(),
            "sha256": digest(path.read_bytes() if data is None else data)}


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Rebuilt output differs: {path.relative_to(ROOT)}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path, data)


def save_json(path, value, check):
    return save(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode(), check)


def save_png(path, image, check):
    buffer = BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return save(path, buffer.getvalue(), check)


def threshold(alpha, level):
    return alpha.point(lambda value: 255 if value >= level else 0)


def coverage(image):
    alpha = image.getchannel("A")
    return {str(level): {"boundsLTRB": list(threshold(alpha, level).getbbox() or ()),
                         "pixels": sum(alpha.histogram()[level:])}
            for level in ALPHA_LEVELS}


def frame_header(frame):
    x, y = frame["frameOffset"]
    return struct.pack("<Iii4I", frame["rawMarker"], x, y, frame["pixelMode"],
                       frame["width"], frame["height"], frame["unknownImageHeaderWord"])


def template(source):
    width, height = source["declaredCanvas"]
    global_header = b"QQF\x1aDIMG" + struct.pack(
        "<8I", source["version"], source["frameInfoSize"], len(source["frames"]), source["directions"],
        *source["unknownHeaderWordsAt24And28"], width, height,
    )
    return global_header + b"".join(frame_header(frame) + bytes(frame["pixelByteLength"])
                                    for frame in source["frames"])


def source_snapshot():
    """Capture bounded headers and alpha statistics from the pinned archive."""
    data = (SOURCE / "object.pkg").read_bytes()
    index = (SOURCE / "object.idx").read_bytes()
    reader = CODEC["reader"]
    package_entries = reader.parse_index(index, len(data))["entries"]
    map_data = json.loads(MAP.read_bytes())
    matrix_path = ROOT / "assets/native-client-ui/spring-native-tutorial-map-art-v1/map-prerequisites.json"
    matrix = json.loads(matrix_path.read_bytes())
    rows = {row["id"]: row for section in matrix["rows"] if section["map"] == "map/bomb04_8.map"
            for row in section["rows"]}
    handles = ("version", "frameInfoSize", "directions", "declaredCanvas", "unknownHeaderWordsAt24And28")
    fields = ("index", "frameOffset", "pixelMode", "width", "height", "unknownImageHeaderWord",
              "rawMarker", "pixelDataOffset", "pixelByteLength")
    resources = []
    for element, candidate_files in ARTWORK.items():
        row = rows[element]
        path = row["standingPath"]
        placements = [{"layer": layer["index"], "positive": layer["values"].count(element),
                       "negative": layer["values"].count(-element)} for layer in map_data["layers"]
                      if element in layer["values"] or -element in layer["values"]]
        if (row["classImageId"] != element or row["existingSourcePathVariants"] != [path]
                or row["looseDuplicate"] or placements != row["layerPositions"]):
            raise ValueError(f"Map and source registry disagree at {element}")
        entry = next(item for item in package_entries if item["path"].replace("\\", "/") == path)
        original, _ = reader.unpack_resource(data, entry)
        info, _ = CODEC["inspect_native"](original, metadata_only=True)
        if (digest(original) != row["sourceSha256"] or len(info["frames"]) != len(candidate_files)
                or info["trailingByteLength"] or not all(not item["empty"] and item["pixelMode"] == 3
                                                         for item in info["frames"])):
            raise ValueError(f"Source framing or version differs at {element}")
        frames = [{**{key: item[key] for key in fields},
                   "alpha": coverage(CODEC["decode_native_frame"](original, item))}
                  for item in info["frames"]]
        source = {"elementId": element, "nativePath": path, "sourceSha256": digest(original),
                  "sourcePackageOrdinal": entry["ordinal"], "mapOffset": row["mapOffset"],
                  "footprintTiles": row["size"], "placements": placements,
                  "artwork": [record(BOMB / name) for name in candidate_files],
                  **{key: info[key] for key in handles}, "frames": frames}
        zero = bytearray(original)
        for item in frames:
            start = item["pixelDataOffset"]
            length = item["pixelByteLength"]
            zero[start:start + length] = bytes(length)
        if template(source) != zero:
            raise ValueError("Structured headers differ from the pinned container")
        resources.append(source)
    return {"schemaVersion": 1, "map": record(MAP), "sourceIndexSha256": digest(index),
            "sourcePackageSha256": digest(data), "items": resources}


def resize(image, size):
    return image.convert("RGBa").resize(size, Image.Resampling.LANCZOS).convert("RGBA")


def grow_owned_edge(image, radius):
    """Use the nearest visible edge colors from the owned sprite."""
    result = image.copy()
    half = radius // 2
    shifts = ((-radius, 0), (radius, 0), (0, -radius), (0, radius),
              (-half, -half), (half, -half), (-half, half), (half, half))
    for offset in shifts:
        shifted = Image.new("RGBA", image.size)
        shifted.paste(image, offset)
        stronger = ImageChops.subtract(shifted.getchannel("A"), result.getchannel("A"))
        result.paste(shifted, (0, 0), threshold(stronger, 1))
    return result


def tight(image, size, level):
    return resize(image.crop(threshold(image.getchannel("A"), level).getbbox()), size)


def crowd(image, element, size):
    left, top, right, bottom = threshold(image.getchannel("A"), 8).getbbox()
    plate = image.crop((left, top, right, bottom)).convert("RGBa")
    width = size[0] * 4
    anchors = [(0, 0)]
    for face in FACE_CENTERS[element]:
        x = face - left
        target = round(x * width / plate.width)
        # Each central 76px face band keeps its horizontal scale. Inter-character
        # areas and the rail take up the corrected width instead.
        anchors.extend(((x - 38, target - 38), (x + 38, target + 38)))
    anchors.append((plate.width, width))
    mesh = [((u, 0, v, plate.height), (a, 0, a, plate.height, b, plate.height, b, 0))
            for (a, u), (b, v) in zip(anchors, anchors[1:])]
    spread = plate.transform((width, plate.height), Image.Transform.MESH, mesh,
                             Image.Resampling.BICUBIC).convert("RGBA")
    spread = grow_owned_edge(spread, 3)
    alpha = spread.getchannel("A").point(lambda value: round(255 * (value / 255) ** .92))
    spread.putalpha(alpha)
    return tight(spread, size, 25)


def goal(image, size):
    registered = tight(image, size, 26)
    # Keep antialiasing under the low-coverage threshold without making the
    # originally open knots read as solid patches at native display size.
    alpha = registered.getchannel("A").point(lambda value: round(7 * (value / 27) ** 2)
                                            if value < 27 else round(.99 * value))
    registered.putalpha(alpha)
    if threshold(registered.getchannel("A").crop((7, 18, 34, 99)), 8).histogram()[0] < 330:
        raise ValueError("The goal net interior lost its transparent spaces")
    return registered


def flag(image, size, index):
    margin = Image.new("RGBA", (image.width + 24, image.height + 24))
    margin.paste(image, (12, 12))
    expanded = grow_owned_edge(margin, 11 if index == 2 else 10)
    expanded.putalpha(expanded.getchannel("A").point(lambda value: min(255, round(1.12 * value))))
    return tight(expanded, size, 27)


def bake(image, element, frame):
    size = frame["width"], frame["height"]
    if image.mode != "RGBA" or image.size != tuple(side * 4 for side in size):
        raise ValueError("Unexpected own source art dimensions or mode")
    if element in FACE_CENTERS:
        return crowd(image, element, size)
    if element == 7007:
        return goal(image, size)
    return flag(image, size, frame["index"])


def native_preview(sprites):
    with Image.open(GRASS) as image:
        grass = resize(image, (40, 40))
    board = Image.new("RGBA", (622, 270), "#123a3a")
    panels = ((10, 26, 296, 80), (316, 26, 296, 80), (10, 140, 296, 120), (316, 140, 296, 120))
    for x, y, width, height in panels:
        panel = Image.new("RGBA", (width, height), "#718145")
        for top in range(0, height, 40):
            for left in range(0, width, 40):
                panel.alpha_composite(grass, (left, top))
        board.alpha_composite(panel, (x, y))
    draw = ImageDraw.Draw(board)
    labels = (("7003", 10), ("7004", 316), ("7007", 10), ("7010 / four wind poses", 316))
    for index, (label, x) in enumerate(labels):
        draw.text((x, 8 if index < 2 else 121), label, fill="#fff7df")
    origins = ((29, 26), (338, 31), (137, 141), (339, 178), (407, 178), (475, 178), (543, 178))
    for image, origin in zip(sprites, origins, strict=True):
        board.alpha_composite(image, origin)
    return board.convert("RGB")


def prepare(check, verify_source):
    geometry = json.loads(GEOMETRY.read_bytes())
    if verify_source and source_snapshot() != geometry:
        raise ValueError("Numeric archive and tutorial geometry no longer equals recorded source")
    items, sprites = [], []
    for source in geometry["items"]:
        art = []
        for frame, provenance in zip(source["frames"], source["artwork"], strict=True):
            artwork = ROOT / provenance["file"]
            if record(artwork) != provenance:
                raise ValueError(f"Owned artwork changed: {artwork}")
            with Image.open(artwork) as image:
                art.append(bake(image, source["elementId"], frame))
        base = template(source)
        resource, _, decoded = CODEC["replace_frames"](base, dict(enumerate(art)))
        without_pixels = bytearray(resource)
        rendered = []
        flag_bases, cloth_hashes = set(), set()
        directory = HERE / str(source["elementId"])
        hashes = set()
        for frame, (native_info, image) in zip(source["frames"], decoded, strict=True):
            start = frame["pixelDataOffset"]
            length = frame["pixelByteLength"]
            without_pixels[start:start + length] = bytes(length)
            if any(native_info[key] != value for key, value in frame.items() if key != "alpha"):
                raise ValueError("An original frame boundary, mode or placement changed")
            after = coverage(image)
            for level in ("8", "32"):
                before = frame["alpha"][level]
                current = after[level]
                if current["boundsLTRB"] != before["boundsLTRB"] or abs(current["pixels"] - before["pixels"]) > .05 * before["pixels"]:
                    raise ValueError(f"{source['elementId']} frame {frame['index']} alpha{level}: {before} -> {current}")
            if image.getchannel("A").getextrema() != (0, 255):
                raise ValueError("Expected transparent and fully opaque regions")
            hashes.add(digest(image.tobytes()))
            if source["elementId"] == 7010:
                base_band = image.getchannel("A").crop((0, 38, 33, 49))
                flag_bases.add(threshold(base_band, 32).getbbox())
                cloth_hashes.add(digest(image.crop((14, 3, 33, 36)).tobytes()))
            sprites.append(image)
            preview = save_png(directory / f"native-{frame['index']:02d}.png", image, check)
            rendered.append({"index": frame["index"], **preview, "alpha": after})
        if len(hashes) != len(art) or base != without_pixels:
            raise ValueError("Distinct original exposures or numeric headers were lost")
        if source["elementId"] == 7010 and (flag_bases != {(0, 0, 17, 11)} or len(cloth_hashes) != 4):
            raise ValueError("The four flag poses lost the common stand registration or distinct cloth motion")
        filename = source["nativePath"].rsplit("/", 1)[-1]
        items.append({"nativePath": source["nativePath"], "sourceSha256": source["sourceSha256"],
                      "sourcePacked": True, "sourceLoose": False, **save(directory / filename, resource, check),
                      "frames": rendered})
    preview = save_png(HERE / "native-contact.png", native_preview(sprites), check)
    save_json(HERE / "manifest.json", {"schemaVersion": 1, "sourceGeometry": record(GEOMETRY),
                                       "preview": preview, "previewTerrain": record(GRASS), "items": items,
                                       "nativeRuntimeVerified": False, "userVisualAccepted": False}, check)
    print("Four native resources and seven authored frames verified against original numeric geometry.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    parser.add_argument("--capture-source", action="store_true")
    args = parser.parse_args()
    if args.capture_source:
        if args.check or GEOMETRY.exists():
            raise ValueError("Source envelope capture requires a new output")
        save_json(GEOMETRY, source_snapshot(), False)
    prepare(args.check, args.verify_source)
