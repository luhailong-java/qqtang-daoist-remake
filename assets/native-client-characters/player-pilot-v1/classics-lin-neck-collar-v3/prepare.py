"""Rebuild the Role15 stand-only neck contact inside two private DIMG layers."""

import argparse
from collections import deque
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CODEC = ROOT / "assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py"
io = runpy.run_path(str(CODEC))
V2 = HERE.parent / "classics-lin-wardrobe-v1/fixes-v2/stack-diagnostics/semantic-readback-v2.json"
FRAMING = HERE / "source-framing.json"
PATHS = {
    "face": "object/face/face11501_stand.img",
    "cloth": "object/cloth/cloth11501_stand.img",
}
LAYER_ORDER = ("body", "cloth", "head", "face", "hair")
FACINGS = ("right", "back", "left", "front")
# Each row names the destination pixels and an exact source row from the same
# owned layer. Edges reuse the painter's color with reduced opacity.
PATCHES = (
    {"face": [(59, 48, 54, 48, 57), (60, 49, 53, 49, 57), (61, 49, 53, 49, 56)],
     "cloth": [(62, 50, 53, 50, 63)]},
    {"face": [(59, 47, 53, 47, 58), (60, 48, 52, 48, 58), (61, 48, 52, 48, 56)],
     "cloth": [(62, 47, 51, 47, 63)]},
    {"face": [(59, 46, 52, 46, 57), (60, 48, 52, 48, 57)],
     "cloth": [(61, 49, 52, 49, 62)]},
    {"face": [(59, 47, 53, 47, 58), (60, 48, 52, 48, 58)],
     "cloth": [(61, 47, 52, 47, 62)]},
)


def rect(frame):
    left, top = frame["offset"]
    width, height = frame["size"]
    return left, top, left + width, top + height


def inside(x, y, box):
    return box[0] <= x < box[2] and box[1] <= y < box[3]


def rebind(source, patches, box):
    target = source.copy()
    painted = set()
    for y, start, end, sample, sample_y in patches:
        for x in range(start, end):
            if not inside(x, y, box) or not inside(sample + x - start, sample_y, box):
                raise ValueError("A neckline sample sits outside its private frame")
            rgb = source.getpixel((sample + x - start, sample_y))
            if rgb[3] < 32:
                raise ValueError("The sampled neckline detail was invisible")
            opacity = 170 if x in (start, end - 1) else 255
            target.putpixel((x, y), (*rgb[:3], min(opacity, rgb[3])))
            painted.add((x, y))
    changed = {(x, y) for y in range(source.height) for x in range(source.width)
               if target.getpixel((x, y)) != source.getpixel((x, y))}
    if not changed or not changed.issubset(painted):
        raise ValueError("The neck edit drifted outside its declared pixels")
    crop = target.crop(box)
    canvas = Image.new("RGBA", target.size)
    canvas.paste(crop, box[:2])
    if target.getchannel("A").point(lambda value: 255 if value >= 8 else 0).tobytes() != canvas.getchannel(
            "A").point(lambda value: 255 if value >= 8 else 0).tobytes():
        raise ValueError("Native private frame would clip visible part pixels")
    return crop, sorted([[x, y] for x, y in changed], key=lambda pixel: pixel[::-1])


def composite(layers):
    image = Image.new("RGBA", (100, 100))
    for layer in LAYER_ORDER:
        image.alpha_composite(layers[layer])
    return image


def contact(image, threshold):
    """Test 4-connected head-to-clothing coverage only in the actual neck strip."""
    alpha = image.getchannel("A")
    visits = {(x, 56) for x in range(44, 56) if alpha.getpixel((x, 56)) >= threshold}
    queue = deque(visits)
    while queue:
        x, y = queue.popleft()
        if y == 65:
            return True
        for candidate in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            cx, cy = candidate
            if 44 <= cx < 56 and 56 <= cy <= 65 and candidate not in visits and alpha.getpixel(candidate) >= threshold:
                visits.add(candidate)
                queue.append(candidate)
    return False


def contact_sheet(pairs):
    tile = (160, 140)
    board = Image.new("RGBA", (tile[0] * 4, tile[1] * 2), "#e9e0d0")
    labels = ImageDraw.Draw(board)
    for index, pair in enumerate(pairs):
        for row, art in enumerate(pair):
            x, y = index * tile[0], row * tile[1]
            visible = art.crop((32, 24, 70, 76)).resize((95, 130), Image.Resampling.NEAREST)
            board.alpha_composite(visible, (x + 59, y + 5))
            labels.text((x + 5, y + 9), FACINGS[index], fill="#2f5148")
            labels.text((x + 5, y + 26), ("before", "after")[row], fill="#2f5148")
    return board


def export(check):
    touched = io["read"](FRAMING)["resources"]
    stack = io["read"](V2)
    images = {layer: {} for layer in PATHS}
    all_parts, input_refs, changes = [], [], []
    for index, member in enumerate(stack["members"]):
        if member["frameIndex"] != index:
            raise ValueError("Role15 stand directional order differs")
        layers, refs = {}, []
        for item in member["layers"]:
            path = ROOT / item["file"]
            ref = io["record"](path)
            if ref["sha256"] != item["sha256"]:
                raise ValueError("Owned v2 source art changed")
            parts = io["load_image"](path)
            if parts.size != (100, 100):
                raise ValueError("Owned input is not in exact actor coordinates")
            layers[item["layer"]] = parts
            refs.append(ref)
        all_parts.append(layers)
        input_refs.extend(refs)
        state = {}
        for layer, native_path in PATHS.items():
            frame = touched[native_path]["frames"][index]
            if frame["pixelMode"] != 3 or frame["index"] != index:
                raise ValueError("Role15 private stand source frame differs")
            crop, pixels = rebind(layers[layer], PATCHES[index][layer], rect(frame))
            images[layer][index] = crop
            state[layer] = {"frameRectLTRB": rect(frame), "changedActorPixels": pixels,
                            "ownedSampleRunsYX": PATCHES[index][layer]}
        changes.append(state)

    items, decoded = [], {}
    for layer, native_path in PATHS.items():
        contract = touched[native_path]
        native, decoded[layer] = io["encode"](contract, images[layer])
        out = HERE / layer
        items.append({
            "nativePath": native_path, "sourceSha256": contract["sourceSha256"],
            **io["write"](out / Path(native_path).name, native, check),
            "frames": [{"index": i, **io["png_write"](out / f"native-{i:02d}.png", frame, check)}
                       for i, frame in enumerate(decoded[layer])],
        })

    pairs, checks = [], []
    for index, previous in enumerate(all_parts):
        before = composite(previous)
        layers = dict(previous)
        for layer, native_path in PATHS.items():
            frame = touched[native_path]["frames"][index]
            actor = Image.new("RGBA", (100, 100))
            actor.paste(decoded[layer][index], tuple(frame["offset"]))
            # The displayed native crop retains exactly the same placement.
            layers[layer] = actor
        after = composite(layers)
        blank_rows = [y for y in range(56, 65)
                      if all(before.getpixel((x, y))[3] < 8 for x in range(44, 56))]
        before_contact, after_contact = contact(before, 128), contact(after, 128)
        if before_contact or not after_contact or not blank_rows:
            raise ValueError(f"Native decoded collar still fails the alpha-128 contact check at {FACINGS[index]}")
        pairs.append((before, after))
        checks.append({
            "facing": FACINGS[index], "priorBlankRows": blank_rows, "privateChanges": changes[index],
            "originalAlpha128NeckToCollarConnection": before_contact,
            "decodedAlpha128NeckToCollarConnection": after_contact,
        })
    review = io["png_write"](HERE / "collar-comparison.png", contact_sheet(pairs), check)
    io["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1, "role": 15, "scope": "four directional private stand neckline candidates",
        "v2Diagnostic": io["record"](V2), "originalFraming": io["record"](FRAMING),
        "ownedInputLayers": input_refs, "items": items, "contactSheet": review, "directions": checks,
        "artGeneratedThisBatch": False, "candidateNeedsMatchingOwnedCharacterStack": True,
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }, check)
    print("Role15 stand: four native decoded private neck/collar pairs pass alpha-128 four-neighbor continuity.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--capture-source", action="store_true")
    args = parser.parse_args()
    if args.capture_source:
        io["json_write"](FRAMING, io["capture"](PATHS.values()), args.check)
    export(args.check)
