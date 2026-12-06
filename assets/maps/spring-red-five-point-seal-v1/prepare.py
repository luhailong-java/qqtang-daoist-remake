"""Export and check the vermilion five-point seal against its four native slots."""

import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import zlib

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / "assets/effects/spring-bubble-break-v1/prepare.py"
CODEC = ROOT / "scripts/native-ui-format.py"
META = ROOT / "references/qqtang-map-data/motion-contract/metadata-batches/batch-04/entry-1589-elem26_stand.metadata.json"
MAP = ROOT / "references/qqtang-map-data/maps/field15_8.json"
CORE = HERE.parent / "common/pieces/17026-red-five-point-seal.png"
FIELD = HERE.parent / "field/pieces/6001-field-v1.png"
MASTER = HERE / "master-v1.png"
RECEIPT = MASTER.with_suffix(".png.generation.json")
FRAMING = HERE / "native-framing.json"
WRITER = runpy.run_path(str(HELPER))
NATIVE = runpy.run_path(str(CODEC))
AUGMENTATIONS = (("broad", (0, 0), 198), ("mid", (1, 0), 181), ("quiet", (0, 1), 158))
ALIAS = (0, 1, 2, 1)
DURATIONS = (350, 190, 250, 190)
SIDE = 52
DENSITY = 4
ALPHA_CUTOFF = 128
RESAMPLE = Image.Resampling.LANCZOS


def file_record(path):
    return WRITER["identify"](path, path.read_bytes())


def json_record(path, data, check):
    return WRITER["write"](path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode(), check)


def source_contract():
    meta = json.loads(META.read_bytes())
    source = meta["dimg"]
    native = source["frames"]
    frames = [(item["width"], item["height"], item["frameOffset"]) for item in native]
    aliases = {i: group["representativeFrameIndex"]
               for group in meta["sameRasterAndOffsetGroups"] for i in group["frameIndices"]}
    if (meta["candidateElementIds"] != [17026] or source["declaredCanvas"] != [SIDE, SIDE]
            or source["directions"] != 1 or len(frames) != 4
            or aliases != dict(enumerate(ALIAS)) or any(item["empty"] for item in native)):
        raise ValueError("The recorded source slots or original raster aliases have changed")
    dimensions = [(52, 52, [-5, -6]), (48, 48, [-3, -4]), (42, 42, [0, -1]), (48, 48, [-3, -4])]
    if frames != dimensions or {item["pixelMode"] for item in native} != {3}:
        raise ValueError("The recorded extents, raw offsets or RGB565/alpha mode have changed")
    return meta


def source_positions():
    field = json.loads(MAP.read_bytes())
    width = field["header"]["width"]
    cells = [(layer["index"], position % width, position // width)
             for layer in field["layers"] for position, value in enumerate(layer["values"])
             if value == 17026]
    if cells != [(1, 13, 1), (1, 1, 11)]:
        raise ValueError("Field map usage does not match the recorded source cells")
    return [{"layer": layer, "x": x, "y": y} for layer, x, y in cells]


def generation_evidence():
    receipt = json.loads(RECEIPT.read_bytes())
    master = file_record(MASTER)
    records = [receipt["prompt"], receipt["submission"], receipt["returnedMetadata"], *receipt["references"]]
    if receipt["route"] != "builtin" or receipt["sha256"] != master["sha256"]:
        raise ValueError("Image generation master does not match the recorded host result")
    for record in records:
        if file_record(ROOT / record["file"])["sha256"] != record["sha256"]:
            raise ValueError(f"Changed generation evidence {record['file']}")
    return {**master, "receipt": file_record(RECEIPT), "references": receipt["references"]}


def isolate(sheet, grid, diameter):
    cell_size = sheet.width // 2
    x, y = (axis * cell_size for axis in grid)
    region = (x, y, x + cell_size, y + cell_size)
    cell = sheet.crop(region)
    alpha = cell.getchannel("A").point(lambda p: p if p >= ALPHA_CUTOFF else 0)
    box = alpha.getbbox()
    if not box or min(box[0], box[1], cell.width - box[2], cell.height - box[3]) < 21:
        raise ValueError(f"Clipped or missing accent paint in source cell {grid}")
    if alpha.crop((240, 240, 385, 385)).getextrema() != (0, 0):
        raise ValueError(f"Generated center overlaps the static disc in source cell {grid}")
    cell.putalpha(alpha)
    accent = cell.crop(box)
    accent.thumbnail((diameter, diameter), RESAMPLE)
    return accent, {"sourceCellLTRB": region, "sourceBoundsAtAlpha128": box, "accentSizePx": accent.size}


def center(canvas, patch):
    canvas.alpha_composite(patch, ((canvas.width - patch.width) // 2, (canvas.height - patch.height) // 2))


def preview_context(core, frames):
    board = Image.new("RGBA", (512, 305), "#26483d")
    text = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for column, heading in enumerate(("Existing disc", "Slot 0", "Slot 1 / 3", "Slot 2")):
        text.text((80 + 113 * column, 17), heading, font=font, fill="#f4e6c8", anchor="mm")
    with Image.open(FIELD) as field:
        for tile, top, reference in ((64, 32, True), (40, 134, True), (40, 225, False)):
            square = field.convert("RGBA").resize((tile, tile), RESAMPLE)
            extent = round(SIDE * tile / 40)
            scene = Image.new("RGBA", (tile * 2, tile * 2), "#f4e6c8")
            if reference:
                for y in (0, tile):
                    for x in (0, tile):
                        scene.paste(square, (x, y))
            inset = (tile * 2 - extent) // 2
            scene = scene.crop((inset, inset, inset + extent, inset + extent))
            text.text((11, top + extent + 7), f'{"Field" if reference else "Light"} {tile}px', font=font, fill="#f4e6c8")
            for column, frame in enumerate((core, *frames)):
                left = 80 + 113 * column - extent // 2
                board.alpha_composite(scene, (left, top))
                board.alpha_composite(frame.resize((extent, extent), RESAMPLE), (left, top))
    return board.convert("RGB")


def changed_pixels(left, right):
    difference = ImageChops.difference(left, right).split()
    return sum(any(pixel) for pixel in zip(*(band.tobytes() for band in difference), strict=True))


def animation(exposures, check):
    buffer = io.BytesIO()
    exposures[0].save(buffer, "PNG", save_all=True, append_images=exposures[1:],
                      duration=DURATIONS, loop=0, blend=0, disposal=0)
    data = buffer.getvalue()
    with Image.open(io.BytesIO(data)) as replay:
        if replay.n_frames != len(exposures) or replay.info.get("loop") != 0:
            raise ValueError("APNG lost a slot or its preview loop")
        for index, (frame, duration) in enumerate(zip(exposures, DURATIONS, strict=True)):
            replay.seek(index)
            if replay.info["duration"] != duration or replay.tobytes() != frame.tobytes():
                raise ValueError(f"APNG changed frame {index} or its preview duration")
    return {**WRITER["write"](HERE / "seal-preview.apng", data, check), "previewFrameDurationsMs": DURATIONS}


def framing_from_source(meta):
    source = meta["source"]
    package_path = ROOT / source["packageFile"]
    index_path = ROOT / source["indexFile"]
    index_data = index_path.read_bytes()
    if sha256(index_data).hexdigest() != source["indexSHA256"]:
        raise ValueError("Pinned package index identity changed")
    entry = source["indexEntry"]
    index = NATIVE["reader"].parse_index(index_data, package_path.stat().st_size)
    if index["entries"][entry["ordinal"]] != entry:
        raise ValueError("Pinned package entry changed")
    with package_path.open("rb") as package:
        package.seek(entry["packageOffset"])
        stream = package.read(entry["compressedByteLength"])
    decoder = zlib.decompressobj()
    raw = decoder.decompress(stream, entry["rawByteLength"] + 1)
    if (not decoder.eof or decoder.unused_data or decoder.unconsumed_tail
            or len(raw) != entry["rawByteLength"]
            or sha256(stream).hexdigest() != source["compressedChunkSHA256"]
            or sha256(raw).hexdigest() != source["rawResourceSHA256"]):
        raise ValueError("Pinned complete DIMG stream identity or bounds changed")
    segments = []
    start = 0
    for slot in meta["dimg"]["frames"]:
        end = slot["pixelDataOffset"]
        segments.append({"start": start, "hex": raw[start:end].hex()})
        start = end + slot["pixelByteLength"]
    if start != len(raw):
        raise ValueError("Cannot export unexpected resource suffix")
    return {"purpose": "Original DIMG framing bytes only, no historical pixel payload",
            "sourceRawSHA256": sha256(raw).hexdigest(), "compressedSHA256": sha256(stream).hexdigest(),
            "sourceByteLength": len(raw), "segments": segments}


def native_export(meta, frames, check):
    framing = json.loads(FRAMING.read_bytes())
    if framing["sourceRawSHA256"] != meta["source"]["rawResourceSHA256"]:
        raise ValueError("Native framing record belongs to another source")
    template = bytearray(framing["sourceByteLength"])
    for region in framing["segments"]:
        segment = bytes.fromhex(region["hex"])
        template[region["start"]:region["start"] + len(segment)] = segment
    original, _ = NATIVE["inspect_native"](bytes(template), metadata_only=True)
    keys = ("index", "offset", "rawMarker", "frameOffset", "pixelMode", "empty", "width", "height",
            "unknownImageHeaderWord", "pixelDataOffset", "pixelByteLength")
    for before, actual in zip(meta["dimg"]["frames"], original["frames"], strict=True):
        if any(before[k] != actual[k] for k in keys):
            raise ValueError("Framing no longer carries each exact native frame declaration")
    pictures = {}
    for slot in original["frames"]:
        size = (slot["width"], slot["height"])
        high = frames[ALIAS[slot["index"]]]
        if high.size != (size[0] * DENSITY, size[1] * DENSITY):
            raise ValueError("Native inputs must retain their exact full registered density4 windows")
        pictures[slot["index"]] = high.convert("RGBa").resize(size, RESAMPLE).convert("RGBA")
    payload, _, decoded = NATIVE["replace_frames"](bytes(template), pictures)
    for region in framing["segments"]:
        begin = region["start"]
        expected = bytes.fromhex(region["hex"])
        if payload[begin:begin + len(expected)] != expected:
            raise ValueError("Native encoder changed the original framing")
    checks = []
    for slot, decoded_frame in decoded:
        index = slot["index"]
        icon = pictures[index]
        delta = ImageChops.difference(decoded_frame, icon).getextrema()
        if any(high > limit for (_, high), limit in zip(delta, (5, 3, 5, 4), strict=True)):
            raise ValueError(f"Native pixel quantization exceeded coding tolerance at slot {index}")
        if decoded_frame.getchannel("A").getextrema() != (0, 255):
            raise ValueError(f"Native transparency changed at slot {index}")
        checks.append({"index": index, "size": icon.size, "sourceFrameOffsetRaw": slot["frameOffset"],
                       "mode": slot["pixelMode"], "decodedRgbaSha256": sha256(decoded_frame.tobytes()).hexdigest(),
                       "maxChannelErrorRGBA": [high for _, high in delta]})
    if checks[1]["decodedRgbaSha256"] != checks[3]["decodedRgbaSha256"]:
        raise ValueError("Native encoding did not preserve identical slot 1 and 3 contents")
    artifact = WRITER["write"](HERE / "elem26_stand.img", payload, check)
    return {**artifact, "candidateTargetPath": meta["resourcePath"], "mode": "RGB565-plus-alpha-0-to-32",
            "originalFraming": file_record(FRAMING), "sourceRawSHA256": framing["sourceRawSHA256"],
            "decodedFrames": checks, "installed": False}


def export(meta, check):
    source = generation_evidence()
    canvas = SIDE * DENSITY
    atlas = Image.new("RGBA", (canvas * 3, canvas))
    records, previews, native_frames = [], [], []
    windows = meta["dimg"]["frames"]
    with Image.open(CORE) as base, Image.open(MASTER) as sheet:
        if (sheet.mode != "RGBA" or sheet.width != sheet.height or sheet.width % 2
                or sheet.getchannel("A").getextrema() != (0, 255) or base.mode != "RGBA"):
            raise ValueError("Source art must contain true alpha and a square, even-sized master")
        core = base.resize((143, 143), RESAMPLE)
        comparison = Image.new("RGBA", (canvas, canvas))
        center(comparison, core)
        opaque_core = comparison.getchannel("A").point(lambda a: 255 if a == 255 else 0)
        for index, (name, grid, diameter) in enumerate(AUGMENTATIONS):
            accent, registration = isolate(sheet, grid, diameter)
            slot = windows[index]
            size = (slot["width"] * DENSITY, slot["height"] * DENSITY)
            output = Image.new("RGBA", size)
            center(output, accent)
            center(output, core)
            ink = output.getchannel("A").getbbox()
            if not ink or min(ink[0], ink[1], size[0] - ink[2], size[1] - ink[3]) < 3:
                raise ValueError(f"Registered phase {name} is clipped at density 4")
            left, top = ((canvas - side) // 2 for side in size)
            frame = Image.new("RGBA", (canvas, canvas))
            frame.paste(output, (left, top))
            delta = ImageChops.difference(frame.convert("RGB"), comparison.convert("RGB"))
            check_core = Image.new("RGB", frame.size)
            check_core.paste(delta, mask=opaque_core)
            if check_core.getbbox():
                raise ValueError("Opaque seal core bytes changed during the perimeter animation")
            previews.append(frame)
            native_frames.append(output)
            atlas.paste(frame, (index * canvas, 0))
            rect = (index * canvas + left, top, index * canvas + left + size[0], top + size[1])
            records.append({**WRITER["png"](HERE / f"0{index}-{name}.png", output, check),
                            "atlasNativeWindowLTRB": rect, "sourceRegistration": registration})
    atlas_path = HERE / "seal-atlas.png"
    atlas_record = WRITER["png"](atlas_path, atlas, check)
    with Image.open(atlas_path) as verification:
        for entry, scene in zip(records, native_frames, strict=True):
            if verification.crop(entry["atlasNativeWindowLTRB"]).tobytes() != scene.tobytes():
                raise ValueError("Atlas recut differs from a full native window")
    low = [frame.resize((SIDE, SIDE), RESAMPLE) for frame in previews]
    differences = [changed_pixels(low[i], low[j]) for i, j in ((0, 1), (1, 2), (0, 2))]
    if min(differences) < 30:
        raise ValueError("A frame is too close to another at source-map scale")
    positions = [{"sourceFrameIndex": index, "aliasOf": None if index == alias else alias,
                  "sourceFrameOffsetRaw": windows[index]["frameOffset"], "export": records[alias]}
                 for index, alias in enumerate(ALIAS)]
    native = native_export(meta, native_frames, check)
    manifest = {"schemaVersion": 1, "elementId": 17026, "source": source,
                "sourcePositionMetadata": file_record(META), "mapEvidence": file_record(MAP),
                "usedBy": "field15_8.map", "catalogID": 115, "sourceCellsZeroIndexed": source_positions(),
                "footprintCells": [1, 1], "sourceMapElemOffsetRaw": [6, 7], "sourceGridAttrRaw": [3855],
                "relativeAuthoringCenterRaw": [21, 20], "nativeRuntimeAnchorVerified": False,
                "sourceFrameDurationMs": None, "sourceLoopPolicy": None, "exportDensity": DENSITY,
                "masterAlphaCutoff": ALPHA_CUTOFF, "positions": positions,
                "atlas": atlas_record, "nativeCandidate": native, "sourceLogicalDifferences": differences,
                "preview": animation([previews[alias] for alias in ALIAS], check),
                "scalePreview": WRITER["png"](HERE / "scale-preview.png", preview_context(comparison, previews), check),
                "previewInputs": [file_record(CORE), file_record(FIELD)],
                "dependencies": [file_record(HELPER), file_record(CODEC), file_record(ROOT / "scripts/inspect-reference-dimg.py")],
                "userVisualAccepted": False, "runtimeAdopted": False}
    json_record(HERE / "manifest.json", manifest, check)
    print(f"Three RGBA phases across four exact slots, logical differences {differences}, DIMG decoded with unchanged framing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--read-source-framing", action="store_true", help="Also check the actual pinned package stream")
    args = parser.parse_args()
    metadata = source_contract()
    if args.read_source_framing:
        json_record(FRAMING, framing_from_source(metadata), args.check)
    export(metadata, args.check)
