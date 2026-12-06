"""Register the original 1142 sand art as a fully opaque, repeatable native floor."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy
import struct

from PIL import Image, ImageChops


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = HERE.parent / "desert/pieces/1142-desert-v1.png"
NATIVE = runpy.run_path(str(ROOT / "scripts/native-ui-format.py"))
WRITER = runpy.run_path(str(ROOT / "assets/effects/spring-bubble-break-v1/prepare.py"))
PATH = "object/mapElem/desert/elem142_stand.img"
ART_SHA = "7bcccea022dcf1619a39b79844bc6ebea60b63bab24e7172b5bd0810e1dccd82"
SOURCE_SHA = "9d4c8d5b406c89222b904d47c4583fae03a3628c4cbb21259bf288278cf030f5"
SIZE = (40, 40)
SAFE_CROP = (6, 6, 154, 154)
HEADER = b"QQF\x1aDIMG" + struct.pack("<8I", 65536, 24, 1, 1, 0, 0, *SIZE) + struct.pack(
    "<Iii4I", 0, 0, 0, 3, *SIZE, 80,
)


def verify_source():
    reader = NATIVE["reader"]
    package = (ROOT / ".artifacts/reference-inputs/object.pkg").read_bytes()
    index = (ROOT / ".artifacts/reference-inputs/object.idx").read_bytes()
    entry = reader.parse_index(index, len(package))["entries"][1688]
    raw, _ = reader.unpack_resource(package, entry)
    if (entry["path"].replace("\\", "/") != PATH or sha256(raw).hexdigest() != SOURCE_SHA
            or raw[:len(HEADER)] != HEADER or raw[-1600:] != bytes([32]) * 1600):
        raise ValueError("Pinned source header, dimensions or opacity changed")
    map_data = json.loads((ROOT / "references/qqtang-map-data/maps/desert11_8.json").read_bytes())
    placements = [(layer["index"], layer["values"].count(1142)) for layer in map_data["layers"]
                  if 1142 in layer["values"]]
    if placements != [(2, 185)]:
        raise ValueError("Pinned tutorial map layout changed")


def seamless(image):
    """Crossfade two interior pixels at opposite edges without moving the center."""
    result = image.copy()
    for transpose in (False, True):
        if transpose:
            result = result.transpose(Image.Transpose.TRANSPOSE)
        before = result.load()
        for y in range(result.height):
            for offset, weight in enumerate((2, 1)):
                x = result.width - 1 - offset
                left, right = before[offset, y], before[x, y]
                before[offset, y] = tuple((a * (4 - weight) + b * weight + 2) // 4
                                          for a, b in zip(left, right, strict=True))
                before[x, y] = tuple((b * (4 - weight) + a * weight + 2) // 4
                                     for a, b in zip(left, right, strict=True))
        if transpose:
            result = result.transpose(Image.Transpose.TRANSPOSE)
    return result


def export(check, source):
    if source:
        verify_source()
    if sha256(ART.read_bytes()).hexdigest() != ART_SHA:
        raise ValueError("The original desert sand artwork changed")
    with Image.open(ART) as source_image:
        crop = source_image.crop(SAFE_CROP)
        if source_image.size != (160, 160) or source_image.mode != "RGBA" or crop.getchannel("A").getextrema()[0] < 250:
            raise ValueError("The approved square crop includes a transparent or missing pixel")
        base = crop.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
    tile = seamless(base)
    if ImageChops.difference(base.crop((2, 2, 38, 38)), tile.crop((2, 2, 38, 38))).getbbox():
        raise ValueError("Repeat-edge adjustment changed the central art")
    template = HEADER + bytes(40 * 40 * 3)
    native, _, [(_, image)] = NATIVE["replace_frames"](template, {0: tile.convert("RGBA")})
    frame = image.load()
    if (native[:len(HEADER)] != HEADER or image.getchannel("A").getextrema() != (255, 255)
            or any(frame[0, i] != frame[39, i] or frame[i, 0] != frame[i, 39] for i in range(40))):
        raise ValueError("Decoded sand floor lost its exact framing, opacity or repeat seams")
    preview = Image.new("RGBA", (160, 120))
    for x in range(0, 160, 40):
        for y in range(0, 120, 40):
            preview.paste(image, (x, y))
    manifest = {
        "schemaVersion": 1, "elementId": 1142, "nativePath": PATH,
        "sourceSha256": SOURCE_SHA, "sourceNativeFrameSize": SIZE, "sourceFrameOffset": [0, 0],
        "sourceMap": {"name": "desert11_8.map", "layer": 2, "positions": 185},
        "ownArt": WRITER["identify"](ART, ART.read_bytes()), "ownArtCropLTRB": SAFE_CROP,
        "container": WRITER["write"](HERE / "elem142_stand.img", native, check),
        "frames": [{"index": 0, **WRITER["png"](HERE / "native-frame-00.png", image, check)}],
        "repeatPreview": WRITER["png"](HERE / "floor-repeat-preview.png", preview, check),
        "fullyOpaqueDecodedPixels": 1600, "decodedOppositeEdgePairsMatch": [True, True],
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }
    WRITER["write"](HERE / "manifest.json", (json.dumps(manifest, indent=2) + "\n").encode(), check)
    print("1142: one 40×40 native frame, all 1600 pixels opaque, exact opposing seam pixels")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    args = parser.parse_args()
    export(args.check, args.verify_source)
