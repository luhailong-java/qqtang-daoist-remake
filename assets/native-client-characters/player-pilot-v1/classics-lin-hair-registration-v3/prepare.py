"""Re-register the owned left hair crown inside Role15's exact private stand window."""

import argparse
from collections import Counter
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CODEC = ROOT / "assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py"
io = runpy.run_path(str(CODEC))
V2 = HERE.parent / "classics-lin-wardrobe-v1/fixes-v2/stack-diagnostics/semantic-readback-v2.json"
FRAMING = HERE / "source-framing.json"
PATH = "object/hair/hair11501_stand.img"
FACINGS = ("right", "back", "left", "front")
LEFT = 2
CROWN = (32, 24, 70, 34)
MIN_VISIBLE_ALPHA = 8
MAX_RESAMPLING_RESIDUE = 4


def box_from_frame(frame):
    left, top = frame["offset"]
    width, height = frame["size"]
    return left, top, left + width, top + height


def alpha_outside(image, box):
    alpha = image.getchannel("A")
    left, top, right, bottom = box
    return [(x, y, value) for y in range(image.height) for x in range(image.width)
            if not (left <= x < right and top <= y < bottom) and (value := alpha.getpixel((x, y)))]


def register_crown(source, required_box):
    if required_box != (32, 25, 70, 61):
        raise ValueError("Unexpected left private native window")
    if [(x, y) for x, y, a in alpha_outside(source, required_box) if a >= MIN_VISIBLE_ALPHA] != [
        (x, 24) for x in range(51, 60)
    ]:
        raise ValueError("Left-facing crown overflow differs from the pinned visible pixels")
    output = source.copy()
    left, top, right, bottom = CROWN
    tip = source.crop((left, top, right, top + 1))
    joining_rows = source.crop((left, top + 1, right, bottom))
    joining_rows = joining_rows.resize((joining_rows.width, joining_rows.height - 1), Image.Resampling.LANCZOS)
    output.paste((0, 0, 0, 0), CROWN)
    output.paste(tip, (left, top + 1))
    output.paste(joining_rows, (left, top + 2))
    if output.crop((left, top + 1, right, top + 2)).tobytes() != tip.tobytes():
        raise ValueError("Left crown top-row pixels changed during registration")
    if output.crop((0, bottom, 100, 100)).tobytes() != source.crop((0, bottom, 100, 100)).tobytes():
        raise ValueError("Hair below the crown changed")
    return output


def preview(before, after, target):
    sheet = Image.new("RGBA", (600, 380), "#e9e0d0")
    draw = ImageDraw.Draw(sheet)
    view = (30, 19, 72, 63)
    axes = (40, 340)
    for x, label, image in zip(axes, ("Before", "Native readback"), (before, after), strict=True):
        zoomed = image.crop(view).resize((252, 264), Image.Resampling.NEAREST)
        sheet.alpha_composite(zoomed, (x, 40))
        draw.text((x, 12), label, fill="#2f5148")
        left, top, right, bottom = target
        viewport = [x + (left - view[0]) * 6, 40 + (top - view[1]) * 6,
                    x + (right - view[0]) * 6 - 1, 40 + (bottom - view[1]) * 6 - 1]
        draw.rectangle(viewport, outline="#917043", width=1)
        draw.text((x, 320), "Exact native window", fill="#705943")
    return sheet


def export(check):
    resource = io["read"](FRAMING)["resources"][PATH]
    members = io["read"](V2)["members"]
    prepared, layers, box_by_dir, stats = {}, [], [], []
    if resource["frameCount"] != 4 or resource["directionCount"] != 4:
        raise ValueError("Expected four native standing directions")
    for index, (frame, member) in enumerate(zip(resource["frames"], members, strict=True)):
        if frame["index"] != index or member["frameIndex"] != index or frame["pixelMode"] != 3:
            raise ValueError("Imported standing direction or frame mode differs")
        hair, = [layer for layer in member["layers"] if layer["layer"] == "hair"]
        path = ROOT / hair["file"]
        if io["record"](path)["sha256"] != hair["sha256"]:
            raise ValueError("The pinned v2 owned hair raster changed")
        source = io["load_image"](path)
        if source.size != (100, 100):
            raise ValueError("Expected the owned actor100 layer")
        box = box_from_frame(frame)
        before = alpha_outside(source, box)
        replacement = register_crown(source, box) if index == LEFT else source
        residue = alpha_outside(replacement, box)
        if any(a > MAX_RESAMPLING_RESIDUE for _, _, a in residue):
            raise ValueError(f"Native crop would discard genuine hair pixels in {FACINGS[index]}")
        layers.append(source)
        box_by_dir.append(box)
        prepared[index] = replacement.crop(box)
        stats.append({
            "facing": FACINGS[index], "ownedHair": io["record"](path), "frameRectLTRB": box,
            "visibleOutsideBefore": [[x, y, a] for x, y, a in before if a >= MIN_VISIBLE_ALPHA],
            "subThresholdResidueOutsideAfter": dict(sorted(Counter(a for _, _, a in residue).items())),
            "crownTipRelocatedWithoutResampling": index == LEFT,
        })

    native, decoded = io["encode"](resource, prepared)
    if len({io["digest"](frame.tobytes()) for frame in decoded}) != len(FACINGS):
        raise ValueError("Native hair directions were flattened into duplicates")
    placement = Image.new("RGBA", (100, 100))
    placement.paste(decoded[LEFT], box_by_dir[LEFT][:2])
    for x in range(51, 60):
        expected_alpha = ((layers[LEFT].getpixel((x, 24))[3] * 32 + 127) // 255) * 255 // 32
        if abs(placement.getpixel((x, 25))[3] - expected_alpha) > 1:
            raise ValueError("Native encoding lost a relocated crown-tip pixel")
    contact = io["png_write"](HERE / "left-crown-comparison.png", preview(layers[LEFT], placement, box_by_dir[LEFT]), check)
    item = {
        "nativePath": PATH, "sourceSha256": resource["sourceSha256"],
        **io["write"](HERE / Path(PATH).name, native, check),
        "frames": [{"index": i, **io["png_write"](HERE / f"native-{i:02d}.png", frame, check)}
                   for i, frame in enumerate(decoded)],
    }
    io["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1, "role": 15, "scope": "private stand hair registration candidate",
        "v2Diagnostic": io["record"](V2), "sourceFraming": io["record"](FRAMING),
        "crownActorRectLTRB": CROWN, "leftComparison": contact, "directions": stats, "items": [item],
        "artGeneratedThisBatch": False, "candidateNeedsMatchingOwnedCharacterStack": True,
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }, check)
    print("Role15 stand hair: all nine left crown-tip pixels moved inside the exact native window.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--capture-source", action="store_true")
    options = parser.parse_args()
    if options.capture_source:
        io["json_write"](FRAMING, io["capture"]([PATH]), options.check)
    export(options.check)
