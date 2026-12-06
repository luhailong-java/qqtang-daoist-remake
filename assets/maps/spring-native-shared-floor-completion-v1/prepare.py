"""Bake six original opaque terrain textures into their exact native slots."""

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
CODEC_PATH = ROOT / "scripts/native-ui-format.py"
SEAM_PATH = HERE.parent / "spring-native-desert-floor-1142-v1/prepare.py"
CODEC = runpy.run_path(str(CODEC_PATH))
SEAMLESS = runpy.run_path(str(SEAM_PATH))["seamless"]
REFERENCE = ROOT / ".artifacts/reference-inputs"
MAPS = ROOT / "references/qqtang-map-data/maps"
PRODUCTION = HERE.parent / "production-index.json"
GEOMETRY = HERE / "source-geometry.json"
SELECTED = {1001: 7, 1012: 7, 3002: 3, 3003: 4, 4003: 7, 12001: 5}
SIZE = (40, 40)


def digest(data):
    return sha256(data).hexdigest()


def record(path, data=None):
    return {"file": path.relative_to(ROOT).as_posix(),
            "sha256": digest(path.read_bytes() if data is None else data)}


def read(path):
    return json.loads(path.read_bytes())


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Rebuilt bytes differ at {path.relative_to(ROOT)}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path, data)


def write_json(path, data, check):
    return write(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode(), check)


def write_png(path, image, check):
    buffer = BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return write(path, buffer.getvalue(), check)


def template(item):
    frame = item["frame"]
    header = b"QQF\x1aDIMG" + struct.pack(
        "<8I", 65536, 24, 1, 1, *item["unknownContainerWords"], *SIZE,
    )
    frame_header = struct.pack("<Iii4I", frame["rawMarker"], *frame["frameOffset"],
                               frame["pixelMode"], *SIZE, frame["unknownImageHeaderWord"])
    return header + frame_header + bytes(frame["pixelByteLength"])


def snapshot():
    data = (REFERENCE / "object.pkg").read_bytes()
    index = (REFERENCE / "object.idx").read_bytes()
    reader = CODEC["reader"]
    entries = reader.parse_index(index, len(data))["entries"]
    prod = {e["elementId"]: e for e in read(PRODUCTION)["elements"]}
    items = []
    for id, margin in SELECTED.items():
        row = prod[id]
        entry = entries[row["packageEntry"]["ordinal"]]
        path = entry["path"].replace("\\", "/")
        original, _ = reader.unpack_resource(data, entry)
        meta, _ = CODEC["inspect_native"](original, metadata_only=True)
        frame, = meta["frames"]
        decoded = CODEC["decode_native_frame"](original, frame)
        prefix = path.removesuffix("_stand.img") + "_"
        variants = [e["path"].replace("\\", "/") for e in entries
                    if e["path"].replace("\\", "/").startswith(prefix)]
        if (digest(original) != row["dimgSha256"] or variants != [path] or meta["declaredCanvas"] != list(SIZE)
                or meta["version"] != 65536 or meta["frameInfoSize"] != 24 or meta["directions"] != 1
                or meta["trailingByteLength"] or frame["pixelMode"] != 3
                or frame["width"] != SIZE[0] or frame["height"] != SIZE[1]
                or row["footprintCells"] != [1, 1] or row["mapElemOffsetRaw"] != [0, 0]
                or row["gridAttr"] != [3855] or row["lifeTime"] != -1 or row["canMove"] != 0
                or decoded.getchannel("A").getextrema() != (255, 255)):
            raise ValueError(f"Native floor framing/opacity failed at {id}")
        paint = row["runtimeOriginalArt"]
        art = record(ROOT / paint["file"])
        if art["sha256"] != paint["sha256"] or not Path(art["file"]).name.startswith(f"{id}-"):
            raise ValueError(f"Owned same-ID art changed at {id}")
        uses = []
        for entry_map in row["usedByMaps"]:
            map_file = MAPS / (Path(entry_map["file"]).stem + ".json")
            layers = read(map_file)["layers"]
            if any(-id in layer["values"] or (id in layer["values"] and layer["index"] != 2)
                   for layer in layers):
                raise ValueError(f"Non-floor occurrence detected at {id}")
            count = sum(layer["values"].count(id) for layer in layers)
            if count:
                uses.append({"name": entry_map["file"], "layer": 2, "positiveCells": count})
        if len(uses) != row["usedByMapCount"]:
            raise ValueError(f"Source-map coverage mismatched at {id}")
        item = {"elementId": id, "nativePath": path, "packageOrdinal": entry["ordinal"],
                "sourceSha256": digest(original), "nativeCanvas": list(SIZE),
                "mapElemOffset": row["mapElemOffsetRaw"], "frame": {
                    k: frame[k] for k in ("index", "frameOffset", "pixelMode", "rawMarker",
                                         "unknownImageHeaderWord", "pixelDataOffset", "pixelByteLength")
                }, "unknownContainerWords": meta["unknownHeaderWordsAt24And28"], "sourceOpaquePixels": 1600,
                "originalArtwork": art, "originalPaintReferences": paint.get("generationRecords", []),
                "ownedSquareCropLTRB": [margin, margin, 160 - margin, 160 - margin], "mapUses": uses}
        start = frame["pixelDataOffset"]
        if template(item) != original[:start] + bytes(frame["pixelByteLength"]):
            raise ValueError(f"Owned encoding template changed the source header at {id}")
        items.append(item)
    return {"schemaVersion": 1, "productionIndex": record(PRODUCTION),
            "referencePackageSha256": digest(data), "referenceIndexSha256": digest(index), "items": items}


def preview(tiles):
    board = Image.new("RGB", (408, 300), "#183222")
    text = ImageDraw.Draw(board)
    for position, (element, image) in enumerate(tiles):
        x, y = 8 + (position % 3) * 136, 7 + (position // 3) * 150
        text.text((x, y), str(element), fill="#f8f0d7")
        for row in range(3):
            for col in range(3):
                board.paste(image.convert("RGB"), (x + col * 40, y + 17 + row * 40))
    return board


def prepare(check, verify_source):
    geometry = read(GEOMETRY)
    if verify_source and snapshot() != geometry:
        raise ValueError("The fixed source floors no longer match their evidence")
    items, tiles = [], []
    for item in geometry["items"]:
        art = ROOT / item["originalArtwork"]["file"]
        if record(art) != item["originalArtwork"]:
            raise ValueError("The original artwork bytes changed")
        with Image.open(art) as image:
            crop = image.crop(item["ownedSquareCropLTRB"])
            if image.mode != "RGBA" or image.size != (160, 160) or crop.getchannel("A").getextrema()[0] < 250:
                raise ValueError(f"Crop does not preserve an opaque own artwork square: {art}")
            core = crop.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
        tile = SEAMLESS(core)
        interior = (2, 2, 38, 38)
        if ImageChops.difference(core.crop(interior), tile.crop(interior)).getbbox():
            raise ValueError("Seam repair altered the interior")
        base = template(item)
        native, _, [(header, decoded)] = CODEC["replace_frames"](base, {0: tile.convert("RGBA")})
        start = item["frame"]["pixelDataOffset"]
        if (native[:start] != base[:start] or len(native) != len(base)
                or header["frameOffset"] != item["frame"]["frameOffset"]
                or decoded.getchannel("A").getextrema() != (255, 255)):
            raise ValueError("Native frame header, canvas or opacity changed")
        pixels = decoded.load()
        if any(pixels[0, i] != pixels[39, i] or pixels[i, 0] != pixels[i, 39] for i in range(40)):
            raise ValueError("Native RGB565 encoding broke an opposing repeat seam")
        folder = HERE / str(item["elementId"])
        stem = item["nativePath"].rsplit("/", 1)[-1]
        frame = write_png(folder / "native-00.png", decoded, check)
        items.append({"nativePath": item["nativePath"], "sourceSha256": item["sourceSha256"],
                      "sourcePacked": True, "sourceLoose": False, **write(folder / stem, native, check),
                      "frames": [{"index": 0, **frame}], "originalArtwork": item["originalArtwork"],
                      "sourceMaps": len(item["mapUses"]),
                      "sourcePositiveCells": sum(v["positiveCells"] for v in item["mapUses"])})
        tiles.append((item["elementId"], decoded))
    first_sand, second_sand = items[:2]
    if (first_sand["sourceSha256"] != second_sand["sourceSha256"]
            or first_sand["sha256"] != second_sand["sha256"]):
        raise ValueError("The two sand IDs lost their pixel alias")
    board = write_png(HERE / "repeat-preview.png", preview(tiles), check)
    write_json(HERE / "manifest.json", {"schemaVersion": 1, "sourceGeometry": record(GEOMETRY),
                                        "preview": board, "items": items,
                                        "nativeRuntimeVerified": False, "userVisualAccepted": False}, check)
    print("Six native floor paths verified: exact headers, 1600 opaque pixels per cell, both opposing seams equal.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    parser.add_argument("--capture-source", action="store_true")
    args = parser.parse_args()
    if args.capture_source:
        if args.check or GEOMETRY.exists():
            raise ValueError("Source capture requires a new geometry record")
        write_json(GEOMETRY, snapshot(), False)
    prepare(args.check, args.verify_source)
