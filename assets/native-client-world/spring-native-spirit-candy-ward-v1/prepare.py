"""Prepare the registered native Spirit Candy Ward from its original artwork."""
import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
WORLD = HERE.parent
shared = runpy.run_path(str(WORLD / "spring-native-crane-orchid-wings-v1/prepare.py"))
motion, codec, archive_prefix = shared["MOTION"], shared["CODEC"], shared["ARCHIVE_PREFIX"]
root, reader = motion["ROOT"], motion["READER"]
digest, evidence, load = motion["hash_bytes"], motion["evidence"], motion["load"]
save_json, save_png = motion["persist_json"], motion["persist_png"]
coverage, alpha_lut = motion["coverage"], motion["ALPHA_LUT"]
source = shared["SOURCE"] / "QQTang-Local-v1.3.4.zip"
catalog_file = shared["CATALOG"]
paths = [f"object/ear/ear3_{action}.img" for action in ("stand", "walk")]
layer = "object/player/player_z.ini"
axes = ("up", "down", "left", "right")
art = HERE / "master-v1.png"
geometry = HERE / "source-geometry.json"
overlay = HERE / "ward-motion-overlay-v1"


def catalog_and_layer(archive):
    catalog = load(catalog_file)
    raw_catalog = archive.read(catalog["sourceMember"])
    if digest(raw_catalog) != catalog["sourceMemberSha256"]:
        raise ValueError("Fixed original equipment registration changed")
    from json import loads
    entry = next(row for row in loads(raw_catalog)["items"] if row["item_id"] == 300)
    if ((entry["category"], entry["resource_id"], entry["commodity_ids"]) != ("ear", 3, [300])
            or not set(paths) <= set(entry["installed_files"])):
        raise ValueError("The shield is no longer installed by the registered wear record")
    executable = archive.read(archive_prefix + "Client.exe")
    lookup = executable.index(b"object/ear/ear\0")
    layer_raw = archive.read(archive_prefix + layer)
    order = ConfigParser(strict=False)
    order.read_string(layer_raw.decode("gb18030"))
    offsets = {action: [order.getint(action, f"ear_z_{d}") for d in axes] for action in ("stand", "walk")}
    if any(stack != [85, 95, 90, 90] for stack in offsets.values()):
        raise ValueError("Fixed ear draw order changed")
    return {
        "registration": {"archiveMember": catalog["sourceMember"], "sha256": digest(raw_catalog),
                         "itemId": 300, "resourceId": 3, "commodityIds": entry["commodity_ids"]},
        "consumer": {"archiveMember": archive_prefix + "Client.exe", "sha256": digest(executable),
                     "string": "object/ear/ear", "fileOffset": lookup},
        "drawOrder": {"file": layer, "sha256": digest(layer_raw), "axes": list(axes), "actions": offsets},
    }


def capture():
    with ZipFile(source) as archive:
        binding = catalog_and_layer(archive)
        raw = archive.read(archive_prefix + paths[0])
        if raw != archive.read(archive_prefix + paths[1]):
            raise ValueError("The original stand and walk payloads are no longer identical")
    metadata, _ = codec["inspect_native"](raw, metadata_only=True)
    if (metadata["version"] != 65536 or not metadata["strictDeclaredStructureAccepted"]
            or metadata["trailingByteLength"] or metadata["declaredCanvas"] != [100, 100]
            or metadata["directions"] != 4 or metadata["frameCount"] != 24):
        raise ValueError("Unexpected fixed shield structure")
    cursor = 0
    frames, headers, rendered, seen = [], [], {}, {}
    for row in metadata["frames"]:
        i = row["index"]
        if row["empty"] or row["pixelMode"] != 3:
            raise ValueError("The shield needs 24 RGB565+alpha positions")
        start = row["pixelDataOffset"]
        headers.append({"offset": cursor, "hex": raw[cursor:start].hex()})
        cursor = start + row["pixelByteLength"]
        image = rendered[i] = codec["decode_native_frame"](raw, row)
        canonical = seen.setdefault(digest(image.tobytes()), i)
        frames.append({"index": i, "representative": canonical, "size": list(image.size),
                       "offset": row["frameOffset"], "alpha": coverage(image.getchannel("A"))})
    if cursor != len(raw) or [row["representative"] for row in frames] != [*range(12), *range(6, 12), *range(6, 12)]:
        raise ValueError("Native shield alias structure changed")
    for i in range(6):
        if rendered[i].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != rendered[i+6].tobytes():
            raise ValueError("Native shield reflection directions do not match the original")
    package, index = shared["SOURCE"] / "object.pkg", shared["SOURCE"] / "object.idx"
    assert_loose(index, package)
    return {
        "schemaVersion": 1, **binding,
        "sourceArchiveSha256": load(catalog_file)["sourceArchiveSha256"],
        "sourcePackage": evidence(package), "sourceIndex": evidence(index),
        "nativePaths": paths, "sourceLength": len(raw), "sourceSha256": digest(raw),
        "headers": headers, "frames": frames, "metadata": metadata,
        "mirror": [[i, 6+i] for i in range(6)],
        "sourceTimingMs": None, "sourceAnchors": "Keep native 100x100 layer and per-frame offsets",
    }


def assert_loose(index, package):
    names = {row["path"].replace("\\", "/").casefold()
             for row in reader.parse_index(index.read_bytes(), package.stat().st_size)["entries"]}
    if any(path in names for path in paths):
        raise ValueError("Packed resources could shadow the registered loose equipment")


def load_cells():
    receipt = load(art.with_suffix(".png.generation.json"))
    for record in (receipt, receipt["prompt"], *receipt["references"]):
        motion["checked"](record)
    cells, crops = [], []
    with Image.open(art) as original:
        if original.mode != "RGBA" or original.getchannel("A").getextrema()[1] < 240:
            raise ValueError("Master lacks true transparency or color")
        for i in range(6):
            w, h = original.size
            x, y = i % 3, i // 3
            tile = [x*w//3, y*h//2, (x+1)*w//3, (y+1)*h//2]
            picture = original.crop(tile)
            alpha = picture.getchannel("A")
            bounds = alpha.point(lambda a: 255 if a >= 64 else 0).getbbox()
            if not bounds or min(bounds[0], bounds[1], picture.width-bounds[2], picture.height-bounds[3]) < 10:
                raise ValueError(f"Painted oval is clipped or has a gutter defect in cell {i}")
            crop = picture.crop(bounds)
            crop.putalpha(alpha.crop(bounds).point(lambda a: round(max(0, a-58)*255/197)))
            cells.append(crop)
            crops.append([tile[0]+bounds[0], tile[1]+bounds[1], tile[0]+bounds[2], tile[1]+bounds[3]])
    return cells, crops


def score(native_alpha, frame):
    rows = coverage(native_alpha.point(alpha_lut))
    if any(not row["box"] for row in rows):
        return 999, 999
    edge = max(abs(a-b) for before, after in zip(frame["alpha"], rows, strict=True)
               for a, b in zip(before["box"], after["box"], strict=True))
    area = max(abs(after["pixels"] / before["pixels"] - 1)
               for before, after in zip(frame["alpha"], rows, strict=True))
    return edge, area


def quantile(histogram, count):
    cumulative = 0
    for value in reversed(range(1, 256)):
        cumulative += histogram[value]
        if cumulative >= count:
            return value
    return 1


def grade(paint, frame):
    width, height = frame["size"]
    high = paint.convert("RGBa").resize((4*width, 4*height), Image.Resampling.LANCZOS).convert("RGBA")
    base = high.getchannel("A")
    best = None
    for dilation in (0, 2, 4, 6, 8, 10, 12, 16):
        filtered = base.filter(ImageFilter.MaxFilter(2*dilation+1)) if dilation else base
        low = filtered.resize((width, height), Image.Resampling.LANCZOS)
        base_count = low.histogram()
        q8 = quantile(base_count, frame["alpha"][0]["pixels"])
        q32 = max(q8+1, quantile(base_count, frame["alpha"][1]["pixels"]))
        for width_adjust in (0, -1, 1, -2, 2):
            for contrast in (0, -1, 1, -2, 2):
                a = max(1, min(253, q8 + width_adjust))
                b = max(a+1, min(254, q32 + contrast))
                # Keep the original painted alpha structure and match the two native
                # coverage bands. No mask or color sample from the stock art is used.
                lookup = ([round(3*p/a) for p in range(a)] +
                          [round(4 + 24*(p-a)/(b-a)) for p in range(a,b)] +
                          [round(28 + 217*((p-b)/(255-b))**0.68) for p in range(b,256)])
                opacity = low.point(lookup)
                edge, area = score(opacity, frame)
                fit = (edge > 1, area > .12, dilation, abs(width_adjust)+abs(contrast), edge, area)
                if best is None or fit < best[0]:
                    best = (fit, opacity, (dilation, a, b), edge, area)
    fit, opacity, settings, edge, area = best
    if fit[0] or fit[1]:
        raise ValueError(f"Painted oval cannot meet the 1px/12% coverage contract at {frame['index']}: {edge} / {area:.4f}")
    native = high.convert("RGBa").resize((width, height), Image.Resampling.LANCZOS).convert("RGBA")
    radius, a, b = settings
    if radius:
        existing = native.getchannel("A")
        color = native.convert("RGB")
        spread = color.filter(ImageFilter.MaxFilter(2*((radius+3)//4)+1))
        native = Image.composite(color, spread, existing.point(lambda v: 255 if v >= 12 else 0)).convert("RGBA")
    native.putalpha(opacity)
    return native, {"edgeSpreadQuarterPixels": radius, "a8PaintedInput": a, "a32PaintedInput": b,
                    "maxAlphaEdgeDifference": edge, "maxAlphaAreaFraction": area}


def lookup_actor():
    ref = root / "assets/characters/classics-independent-battle-v1/guan-yu/s.png"
    with Image.open(ref) as hero:
        bounds = hero.getchannel("A").point(lambda a: 255 if a >= 40 else 0).getbbox()
        hero = hero.crop(bounds).resize((38, 57), Image.Resampling.LANCZOS)
    return hero, evidence(ref)


def build(spec, check):
    cells, crop_boxes = load_cells()
    pictures, adjustments = {}, {}
    for frame in spec["frames"]:
        i, canonical = frame["index"], frame["representative"]
        if i != canonical:
            pictures[i] = pictures[canonical]
        elif i >= 6:
            pictures[i] = pictures[i-6].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        else:
            pictures[i], adjustments[i] = grade(cells[i], frame)
    stock_header = bytearray(spec["sourceLength"])
    for row in spec["headers"]:
        offset, segment = row["offset"], bytes.fromhex(row["hex"])
        stock_header[offset:offset+len(segment)] = segment
    encoded, _, decoded = codec["replace_frames"](bytes(stock_header), pictures)
    for row in spec["headers"]:
        offset, segment = row["offset"], bytes.fromhex(row["hex"])
        if encoded[offset:offset+len(segment)] != segment:
            raise ValueError("A non-pixel native header changed")
    hero, preview_actor = lookup_actor()
    board = Image.new("RGBA", (630, 440), "#27463f")
    draw = ImageDraw.Draw(board)
    records, alpha_checks, readback, seen = [], [], {}, {}
    for row, image in decoded:
        i = row["index"]
        frame = spec["frames"][i]
        native_mask = image.getchannel("A")
        bounds, area = score(native_mask, frame)
        if (bounds > 1 or area > .12 or seen.setdefault(digest(image.tobytes()), i) != frame["representative"]
                or list(image.size) != frame["size"] or row["frameOffset"] != frame["offset"]):
            raise ValueError(f"Decoded original geometry, alpha or alias failed at {i}")
        readback[i] = image
        records.append({"index": i, **save_png(HERE / f"native-{i:02}.png", image, check)})
        alpha_checks.append({"index": i, "authorCell": i%6, "stockAliasRepresentative": frame["representative"],
                             "horizontalReflection": i >= 6, "alpha": coverage(native_mask),
                             "registeredOffset": row["frameOffset"], "sourceCropLTRB": crop_boxes[i%6],
                             **adjustments[i%6], "alphaDecodedAreaError": area, "alphaDecodedBoundError": bounds})
        px, py = i%6*105, i//6*110
        if i//6 in (1, 3):
            board.alpha_composite(hero,(px+33,py+25))
        ox, oy = row["frameOffset"]
        board.alpha_composite(image, (px+ox,py+oy))
        draw.text((px+5,py+4), str(i), fill="#f7ebc5")
    for left, right in spec["mirror"]:
        if readback[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != readback[right].tobytes():
            raise ValueError("Decoded alpha/color do not retain the exact directional reflection")
    preview = save_png(HERE / "native-contact.png", board.convert("RGB"), check)
    binary = motion["persist"](HERE / "ear3.img", encoded, check)
    save_json(HERE / "render-evidence.json", {
        "schemaVersion": 1, "sourceGeometry": evidence(geometry), "contactPreview": preview,
        "contactActor": preview_actor, "artMaster": evidence(art), "frames": alpha_checks,
        "runtimeAdopted": False, "userVisualAccepted": False,
    }, check)
    items = [{"nativePath": path, "sourceSha256": spec["sourceSha256"], "sourceLoose": True,
              "sourcePacked": False} for path in paths]
    contract = {key: spec[key] for key in ("sourceArchiveSha256", "sourcePackage", "sourceIndex")}
    contract.update(schemaVersion=1, sourceGeometry=evidence(geometry),
                    items=[{**row, "metadata": spec["metadata"]} for row in items])
    contract_file = save_json(overlay / "source-contract.json", contract, check)
    save_json(overlay / "manifest.json", {
        "schemaVersion": 1, "sourceContract": contract_file,
        "purpose": "Original Spirit Candy Ward for the registered loose ear3 stand and walk paths",
        "items": [{**row, **binary, "frames": records} for row in items],
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }, check)
    print("2 loose paths, 48 fully decoded positions, 12 exact raster classes, 6 exact mirrors")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    options = parser.parse_args()
    if options.capture:
        save_json(geometry, capture(), options.check)
        if not art.is_file():
            return
    spec = load(geometry)
    if options.verify_source and capture() != spec:
        raise ValueError("Fixed original native source changed")
    build(spec, options.check)


if __name__ == "__main__":
    main()
