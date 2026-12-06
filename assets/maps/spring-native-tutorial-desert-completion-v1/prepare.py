"""Build original desert tutorial art using exact, independently measured DIMG windows."""

import argparse
from collections import deque
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODEC = runpy.run_path(str(ROOT / "scripts/native-ui-format.py"))
MAP_MATRIX = ROOT / "assets/native-client-ui/spring-native-tutorial-map-art-v1/map-prerequisites.json"
FLOOR = ROOT / "assets/maps/spring-native-desert-floor-1142-v1/native-frame-00.png"
SELECTION = HERE / "selection.json"
FRAMING = HERE / "source-framing.json"
ALPHA_THRESHOLDS = (8, 32, 128)


def digest(data):
    return sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def record(path, data=None):
    return {
        "file": path.relative_to(ROOT).as_posix(),
        "sha256": digest(path.read_bytes() if data is None else data),
    }


def emit(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Rebuilt bytes differ for {path.relative_to(ROOT)}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path, data)


def emit_json(path, value, check):
    return emit(path, (json.dumps(value, indent=2) + "\n").encode(), check)


def emit_png(path, image, check):
    buffer = BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return emit(path, buffer.getvalue(), check)


def framed(raw, frames):
    """Keep all bytes outside the declared pixels, including inter-frame headers."""
    position = 0
    regions = []
    for frame in frames:
        start, length = frame["pixelDataOffset"], frame["pixelByteLength"]
        if frame["empty"] or start < position or length <= 0:
            raise ValueError("This pack expects only contiguous, nonempty described frames")
        regions.append({"offset": position, "hex": raw[position:start].hex()})
        position = start + length
    if position != len(raw):
        raise ValueError("Unexpected source bytes after the last pixel")
    return regions


def alpha_profile(image):
    alpha = image.getchannel("A")
    counts = alpha.histogram()
    return {
        str(limit): {
            "bounds": alpha.point(lambda a: 255 if a >= limit else 0).getbbox(),
            "pixels": sum(counts[limit:]),
        }
        for limit in ALPHA_THRESHOLDS
    }


def capture_source(check):
    """Read the provided archive for numeric framing and aggregate opacity only."""
    reference = ROOT / ".artifacts/reference-inputs"
    index = (reference / "object.idx").read_bytes()
    package = (reference / "object.pkg").read_bytes()
    reader = CODEC["reader"]
    native_entries = {
        e["path"].replace("\\", "/").lower(): e
        for e in reader.parse_index(index, len(package))["entries"]
    }
    rows = next(source["rows"] for source in read(MAP_MATRIX)["rows"] if source["map"] == "map/desert11_8.map")
    checked = []
    for row in rows:
        if row["id"] not in (1002, 1003, 1005, 1006, 1009, 1011, 1143):
            continue
        if row["id"] != row["classImageId"] or row["looseDuplicate"]:
            raise ValueError("Tutorial map class or package placement no longer matches the verified matrix")
        for path in row["existingSourcePathVariants"]:
            if path == row["standingPath"] and row["ownStandingArtInstalled"]:
                continue
            entry = native_entries[path.lower()]
            raw, compressed = reader.unpack_resource(package, entry)
            metadata, _ = CODEC["inspect_native"](raw, metadata_only=True)
            if path == row["standingPath"] and digest(raw) != row["sourceSha256"]:
                raise ValueError(f"Measured standing source no longer matches the pinned tutorial matrix: {path}")
            if metadata["directions"] != 1 or any(f["pixelMode"] != 3 for f in metadata["frames"]):
                raise ValueError(f"Unexpected direction or pixel format in {path}")
            checked.append({
                "elementId": row["id"], "nativePath": path, "sourceSha256": digest(raw),
                "mapFootprint": row["size"], "mapOffset": row["mapOffset"],
                "mapLayerPositions": row["layerPositions"],
                "metadata": metadata, "framing": framed(raw, metadata["frames"]),
                "alpha": [alpha_profile(CODEC["decode_native_frame"](raw, frame)) for frame in metadata["frames"]],
                "sourcePackageEntry": entry, "sourceCompressedSha256": compressed,
            })
    if len(checked) != 9:
        raise ValueError("Expected six standing and three destruction path measurements")
    emit_json(FRAMING, {"map": "desert11_8.map", "mapPrerequisites": record(MAP_MATRIX), "items": checked}, check)


def original_image(spec):
    path = ROOT / spec["file"]
    if record(path)["sha256"] != spec["sha256"]:
        raise ValueError(f"Original artwork changed: {path}")
    if "generation" in spec:
        generation = ROOT / spec["generation"]
        receipt = read(generation)
        if (receipt["sha256"] != spec["sha256"] or not receipt["used_openai_api_key"]
                or receipt["model_requested"] != "gpt-image-2.6-sunburst"
                or receipt["quality_requested"] != "max" or receipt["references"] != spec["references"]):
            raise ValueError(f"Image generation receipt differs: {generation}")
        if [record(ROOT / name)["sha256"] for name in spec["references"]] != spec["referenceHashes"]:
            raise ValueError(f"Generation reference image bytes differ: {generation}")
    with Image.open(path) as original:
        if original.mode != "RGBA":
            raise ValueError(f"Expected transparent original source {path}")
        return original.crop(spec["sheetCell"]) if "sheetCell" in spec else original.copy()


def isolate_component(image, spec):
    """Keep one connected piece of original artwork with its near-edge antialias pixels."""
    x, y = spec["sheetCell"][:2]
    x0, y0, x1, y1 = spec["component"]
    expected = (x0 - x, y0 - y, x1 - x, y1 - y)
    alpha = image.getchannel("A")
    values = alpha.load()
    seen = set()
    directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

    def neighbors(point):
        for dx, dy in directions:
            at = (point[0] + dx, point[1] + dy)
            if 0 <= at[0] < image.width and 0 <= at[1] < image.height:
                yield at

    for row in range(expected[1], expected[3]):
        for col in range(expected[0], expected[2]):
            seed = (col, row)
            if seed in seen or values[seed] < 32:
                continue
            queue = deque([seed])
            piece = {seed}
            seen.add(seed)
            while queue:
                for neighbor in neighbors(queue.popleft()):
                    if neighbor not in seen and values[neighbor] >= 32:
                        seen.add(neighbor)
                        piece.add(neighbor)
                        queue.append(neighbor)
            bounds = (
                min(a for a, _ in piece), min(b for _, b in piece),
                max(a for a, _ in piece) + 1, max(b for _, b in piece) + 1,
            )
            if bounds != expected:
                continue
            matte = Image.new("L", image.size)
            pixels = matte.load()
            for point in piece:
                pixels[point] = values[point]
                for neighbor in neighbors(point):
                    if values[neighbor] < 32:
                        pixels[neighbor] = values[neighbor]
            image.putalpha(matte)
            return image
    raise ValueError(f"No isolated original component at {spec['component']}")


def floor_image(size):
    with Image.open(FLOOR) as original:
        tile = original.convert("RGBA")
    if tile.size != (40, 40) or tile.getchannel("A").getextrema() != (255, 255):
        raise ValueError("Accepted floor dependency must remain opaque and 40×40")
    floor = Image.new("RGBA", size)
    for y in range(0, size[1], tile.height):
        for x in range(0, size[0], tile.width):
            floor.paste(tile, (x, y))
    return floor


def fit_art(spec, size):
    if "layers" in spec:
        canvas = Image.new("RGBA", size)
        crops = []
        for layer in spec["layers"]:
            part, bounds = fit_art(layer, size)
            canvas.alpha_composite(part)
            crops.append(bounds)
        return canvas, crops
    image = original_image(spec)
    if "component" in spec:
        image = isolate_component(image, spec)
    alpha = image.getchannel("A")
    bounds = alpha.point(lambda a: 255 if a >= spec.get("cropAlpha", 32) else 0).getbbox()
    if not bounds:
        raise ValueError("Original artwork lacks a visible silhouette")
    if "sheetCell" in spec and min(bounds[0], bounds[1], image.width - bounds[2], image.height - bounds[3]) < 3:
        raise ValueError(f"Art crosses the assigned generation cell: {spec['sheetCell']}")
    if spec.get("support") == "same-map-sand":
        floor = floor_image(size)
        floor.alpha_composite(image.resize(size, Image.Resampling.LANCZOS))
        return floor, bounds
    desired = spec.get("bounds", [0, 0, *size])
    width, height = desired[2] - desired[0], desired[3] - desired[1]
    aspect = (bounds[2] - bounds[0]) / (bounds[3] - bounds[1])
    deviation = abs(aspect / (width / height) - 1)
    if deviation > spec.get("fitDeviationLimit", 0.10):
        raise ValueError(f"Original silhouette {aspect:.3f} does not fit {width}×{height}: {deviation:.2%}")
    fitted = image.crop(bounds).resize((width, height), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", size)
    canvas.alpha_composite(fitted, (desired[0], desired[1]))
    return canvas, bounds


def match_profile(before, after, native_frame):
    """Test native-scale extent at low/visible alpha and silhouette density."""
    if before["8"]["pixels"] == native_frame["width"] * native_frame["height"]:
        if any(after[level]["pixels"] != before["8"]["pixels"] for level in after):
            raise ValueError("Opaque terrain developed transparent pixels")
    for limit in ("8", "32"):
        expected, actual = before[limit], after[limit]
        if not actual["bounds"] or any(abs(a - b) > 1 for a, b in zip(expected["bounds"], actual["bounds"], strict=True)):
            raise ValueError(f"Native silhouette bounds differ at alpha {limit}: {expected} vs {actual}")
        if abs(expected["pixels"] - actual["pixels"]) > 0.075 * expected["pixels"]:
            raise ValueError(f"Native silhouette coverage differs at alpha {limit}: {expected} vs {actual}")


def pack_one(source, specs, check):
    metadata = source["metadata"]
    frames = metadata["frames"]
    template = bytearray(metadata["byteLength"])
    for band in source["framing"]:
        raw_header = bytes.fromhex(band["hex"])
        start = band["offset"]
        template[start:start + len(raw_header)] = raw_header
    candidates, crops = {}, []
    for frame, spec in zip(frames, specs, strict=True):
        image, crop = fit_art(spec, (frame["width"], frame["height"]))
        candidates[frame["index"]] = image
        crops.append(crop)
    native, _, decoded = CODEC["replace_frames"](bytes(template), candidates)
    if len(native) != len(template) or source["framing"] != framed(native, frames):
        raise ValueError(f"Frame headers, positions or byte count changed: {source['nativePath']}")
    name = Path(source["nativePath"]).stem
    dest = HERE / name
    item = {
        "elementId": source["elementId"],
        "nativePath": source["nativePath"], "sourceSha256": source["sourceSha256"],
        **emit(dest / (name + ".img"), native, check), "frames": [],
    }
    reports, previews = [], []
    decoded_hashes = set()
    for (frame, image), before, spec, crop in zip(decoded, source["alpha"], specs, crops, strict=True):
        index = frame["index"]
        profile = alpha_profile(image)
        match_profile(before, profile, frame)
        decoded_hashes.add(digest(image.tobytes()))
        item["frames"].append({"index": index, **emit_png(dest / f"native-{index:02}.png", image, check)})
        reports.append({
            "index": index, "nativeWindow": list(image.size), "frameOffset": frame["frameOffset"],
            "sourceOpacity": before, "ownOpacity": profile, "artSource": spec, "artCropLTRB": crop,
        })
        previews.append((frame, image))
    if len(decoded_hashes) != len(frames):
        raise ValueError(f"Distinct source motion frames collapse to aliases: {source['nativePath']}")
    return item, {"nativePath": source["nativePath"], "frames": reports}, previews


def make_preview(rows):
    standing, animated = [], []
    for row in rows:
        group = animated if row[0].lower().endswith("_die.img") else standing
        group.append(row)
    standing.sort(key=lambda row: int(Path(row[0]).stem.split("_")[0].removeprefix("elem")))
    static_rows = (len(standing) + 2) // 3
    canvas = Image.new("RGBA", (690, 125 * (static_rows + len(animated))), "#113941")
    text = ImageDraw.Draw(canvas)
    positions = [
        (col // 3, col % 3, name, frames) for col, (name, frames) in enumerate(standing)
    ] + [
        (static_rows + y, 0, name, frames) for y, (name, frames) in enumerate(animated)
    ]
    for y, column, name, frames in positions:
        x, top = 225 * column, 125 * y
        text.text((x + 9, top + 6), Path(name).name, fill="#fff9dc")
        left = min(f["frameOffset"][0] for f, _ in frames)
        upper = min(f["frameOffset"][1] for f, _ in frames)
        width = max(f["frameOffset"][0] + i.width for f, i in frames) - left
        height = max(f["frameOffset"][1] + i.height for f, i in frames) - upper
        surface = max(96, width + 10), max(80, height + 10)
        for col, (frame, picture) in enumerate(frames):
            board = floor_image(surface)
            board.alpha_composite(picture, (
                frame["frameOffset"][0] - left + (surface[0] - width) // 2,
                frame["frameOffset"][1] - upper + (surface[1] - height) // 2,
            ))
            if board.width <= 110:
                board = board.resize((board.width * 5 // 4, 100), Image.Resampling.NEAREST)
            canvas.alpha_composite(board, (x + 8 + col * 225, top + 20))
    return canvas


def export(check):
    sources = {x["nativePath"]: x for x in read(FRAMING)["items"]}
    selected = read(SELECTION)["paths"]
    if not selected or len(selected) != len({row["nativePath"] for row in selected}):
        raise ValueError("Select nonempty, unique native artwork targets")
    items, reports, previews = [], [], []
    for row in selected:
        path = row["nativePath"]
        source = sources[path]
        item, report, pictures = pack_one(source, row["artFrames"], check)
        items.append(item)
        reports.append(report)
        previews.append((path, pictures))
    contact = emit_png(HERE / "native-preview.png", make_preview(previews), check)
    emit_json(HERE / "manifest.json", {
        "schemaVersion": 1, "purpose": "Original map art for the desert tutorial replay",
        "sourceMeasurements": record(FRAMING), "artSelection": record(SELECTION),
        "supportSurface": record(FLOOR), "preview": contact,
        "nativeRuntimeVerified": False, "userVisualAccepted": False, "items": items,
    }, check)
    emit_json(HERE / "render-evidence.json", {"items": reports}, check)
    print(f"Desert tutorial: {len(items)} exact native paths, {sum(len(row['frames']) for row in items)} decoded frames, current opacity checked.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true", help="Compare source framing to the local reference package")
    parser.add_argument("--capture-source", action="store_true", help="Capture fresh non-pixel bytes and opacity totals without writing originals")
    args = parser.parse_args()
    if args.verify_source or args.capture_source:
        capture_source(not args.capture_source)
    if not args.capture_source:
        export(args.check)
