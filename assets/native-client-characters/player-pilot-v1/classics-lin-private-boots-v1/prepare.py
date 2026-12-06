"""Register Lin Chong's own footwear in the four private native standing windows."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CODEC = runpy.run_path(str(ROOT / "scripts/native-ui-format.py"))
REFERENCE = ROOT / "docs/CLASSICS_LIN_STAND_REMAINING_PARTS_20261130.json"
POINTER = HERE / "source-framing.json"
LANDING = HERE / "art-selection.json"
PRIVATE = "object/leg/leg11501_stand.img"
SHARED = "object/foot/foot2_stand.img"
PRIVATE_SHA = "bde7dcb355b45a288fb1c085b183655fe13eed0d7ee427bcf4ee0f031484822f"
SHARED_SHA = "1984bd7f75731d281700b4e0e1fb60bcda8881734402ba8565c42879a8040037"
EXPECTED = [(11, 6, 45, 75), (16, 3, 42, 78), (11, 6, 44, 75), (16, 3, 42, 78)]
DIRECTIONS = ("right", "back", "left", "front")


def digest(data):
    return sha256(data).hexdigest()


def record(path, data=None):
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": digest(path.read_bytes() if data is None else data)}


def load(path):
    return json.loads(path.read_bytes())


def emit(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Rebuilt bytes differ: {path.name}")
    else:
        path.write_bytes(data)
    return record(path, data)


def emit_json(path, value, check):
    return emit(path, (json.dumps(value, indent=2) + "\n").encode(), check)


def emit_png(path, image, check):
    output = BytesIO()
    image.save(output, "PNG", optimize=True)
    return emit(path, output.getvalue(), check)


def capture_source(check):
    reference = ROOT / ".artifacts/reference-inputs"
    package = (reference / "object.pkg").read_bytes()
    index = (reference / "object.idx").read_bytes()
    reader = CODEC["reader"]
    entries = {r["path"].replace("\\", "/").lower(): r
               for r in reader.parse_index(index, len(package))["entries"]}
    private, _ = reader.unpack_resource(package, entries[PRIVATE])
    shared, _ = reader.unpack_resource(package, entries[SHARED])
    if (digest(private), digest(shared)) != (PRIVATE_SHA, SHARED_SHA):
        raise ValueError("Expected the pinned private-and-shared native footwear")
    source, _ = CODEC["inspect_native"](private, metadata_only=True)
    common, _ = CODEC["inspect_native"](shared, metadata_only=True)
    if (source["declaredCanvas"] != [100, 100] or source["directions"] != 4
            or common["directions"] != 4 or len(source["frames"]) != 4 or len(common["frames"]) != 4):
        raise ValueError("Standing native direction or actor canvas differs")
    rows = load(REFERENCE)["frameCoverage"]
    gaps, framing = [], []
    start = 0
    for index, (person, base, expected, row) in enumerate(zip(source["frames"], common["frames"], EXPECTED, rows, strict=True)):
        extent = (person["width"], person["height"], *person["frameOffset"])
        if extent != expected or person["pixelMode"] != 3 or base["pixelMode"] != 3:
            raise ValueError("Native personal footwear window changed")
        x, y = base["frameOffset"]
        width, height, left, top = expected
        alpha = CODEC["decode_native_frame"](shared, base).getchannel("A")
        gap = sum(value > 0 and not (left <= x + i % alpha.width < left + width
                                    and top <= y + i // alpha.width < top + height)
                  for i, value in enumerate(alpha.tobytes()))
        if gap != row["visibleFootPixelsOutsidePrivateLegRect"]:
            raise ValueError("The already verified shared-foot exposure count changed")
        end = person["pixelDataOffset"]
        framing.append({"offset": start, "hex": private[start:end].hex()})
        start = end + person["pixelByteLength"]
        gaps.append({"index": index, "privateActorRect": [left, top, left + width, top + height],
                     "sharedActorRect": [x, y, x + base["width"], y + base["height"]],
                     "sharedVisiblePixelsOutsidePrivateWindow": gap})
    if start != len(private):
        raise ValueError("Unexpected private footwear suffix")
    emit_json(POINTER, {"privateSha256": PRIVATE_SHA, "sharedSha256": SHARED_SHA, "footWindowEvidence": record(REFERENCE),
                        "metadata": source, "framing": framing, "coverage": gaps}, check)


def export(check):
    source = load(POINTER)
    if (source["privateSha256"], source["sharedSha256"]) != (PRIVATE_SHA, SHARED_SHA):
        raise ValueError("Unexpected captured footwear identity")
    if [row["sharedVisiblePixelsOutsidePrivateWindow"] for row in source["coverage"]] != [5, 62, 5, 62]:
        raise ValueError("Unexpected outside-window shared-foot counts")
    frames = source["metadata"]["frames"]
    selections = load(LANDING)["frames"]
    template = bytearray(source["metadata"]["byteLength"])
    for row in source["framing"]:
        start = row["offset"]
        data = bytes.fromhex(row["hex"])
        template[start:start + len(data)] = data
    art = {}
    for index, (frame, selected, direction, extent) in enumerate(zip(frames, selections, DIRECTIONS, EXPECTED, strict=True)):
        if (frame["width"], frame["height"], *frame["frameOffset"]) != extent or selected["direction"] != direction:
            raise ValueError("Original art direction or native window differs")
        path = ROOT / selected["file"]
        if digest(path.read_bytes()) != selected["sha256"]:
            raise ValueError(f"Own direction art changed: {path}")
        with Image.open(path) as sprite:
            if sprite.mode != "RGBA" or sprite.size != (256, 256):
                raise ValueError("Expected the approved standing pose export")
            crop = sprite.crop(selected["cropLTRB"])
            width, height = extent[:2]
            if direction in ("right", "left"):
                image = Image.new("RGBA", (width, height))
                # Leave one pixel on the rear and upper edge. The facing toe and
                # sole keep the same native bottom and forward coordinates.
                image.paste(crop.resize((width - 1, height - 1), Image.Resampling.LANCZOS),
                            (int(direction == "right"), 1))
                art[index] = image
            else:
                art[index] = crop.resize((width, height), Image.Resampling.LANCZOS)
    native, _, decoded = CODEC["replace_frames"](bytes(template), art)
    for row in source["framing"]:
        start = row["offset"]
        data = bytes.fromhex(row["hex"])
        if native[start:start + len(data)] != data:
            raise ValueError("Private layer native frame metadata changed")
    preview = Image.new("RGBA", (504, 174), "#193d46")
    d = ImageDraw.Draw(preview)
    png_frames = []
    for i, (frame, picture) in enumerate(decoded):
        if (frame["width"], frame["height"], *frame["frameOffset"]) != EXPECTED[i]:
            raise ValueError("Native decoded footwear changed extent")
        alpha = picture.getchannel("A")
        visible = sum(alpha.histogram()[32:])
        if not 18 <= visible <= picture.width * picture.height:
            raise ValueError("Native shoe trim is unreadable or empty")
        png_frames.append({"index": i, **emit_png(HERE / f"native-{i:02}.png", picture, check),
                           "observedSourceFacing": DIRECTIONS[i], "nativeOffset": frame["frameOffset"],
                           "alpha32VisiblePixels": visible})
        x = 126 * i
        d.text((x + 9, 10), DIRECTIONS[i], fill="#ffe6b1")
        picture = picture.resize((picture.width * 6, picture.height * 6), Image.Resampling.NEAREST)
        right, back = source["coverage"][i]["privateActorRect"][:2]
        preview.alpha_composite(picture, (x + 10 + 6 * (right - 42), 47 + 6 * (back - 73)))
        d.text((x + 9, 117), f"{EXPECTED[i][0]} x {EXPECTED[i][1]}", fill="#ffe6b1")
        d.text((x + 9, 136), f"{source['coverage'][i]['sharedVisiblePixelsOutsidePrivateWindow']} shared px", fill="#b9d5ce")
    container = emit(HERE / "leg11501_stand.img", native, check)
    contact = emit_png(HERE / "private-trim-preview.png", preview, check)
    emit_json(HERE / "manifest.json", {
        "schemaVersion": 1, "roleId": 15, "nativePath": PRIVATE, "sourceSha256": PRIVATE_SHA, "container": container,
        "frames": png_frames, "coverage": source["coverage"], "sharedFootArtifactModified": False,
        "registeredPrivateTrimOnly": True, "installed": False, "nativeRuntimeVerified": False,
        "userVisualAccepted": False, "preview": contact, "artSelection": record(LANDING),
        "sourceFraming": record(POINTER),
    }, check)
    print("Lin Chong: four private standing windows verified; shared-foot pixels outside remain 5, 62, 5, 62.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--capture-source", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    args = parser.parse_args()
    if args.capture_source or args.verify_source:
        capture_source(not args.capture_source)
    if not args.capture_source:
        export(args.check)
