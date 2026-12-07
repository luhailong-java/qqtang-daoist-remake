"""Build the original wearable Cloud Saucer at its exact native layer positions."""

import argparse
from configparser import ConfigParser
import json
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ward = runpy.run_path(str(HERE.parent / "spring-native-spirit-candy-ward-v1/prepare.py"))
motion, codec = ward["motion"], ward["codec"]
root, reader, source, archive_prefix = (ward[key] for key in ("root", "reader", "source", "archive_prefix"))
digest, evidence, load = (ward[key] for key in ("digest", "evidence", "load"))
save_json, save_png = ward["save_json"], ward["save_png"]
coverage = ward["coverage"]
catalog_file, layer, axes = (ward[key] for key in ("catalog_file", "layer", "axes"))
paths = [f"object/ear/ear6_{action}.img" for action in ("stand", "walk")]
asset, geometry = HERE / "master-v1.png", HERE / "source-geometry.json"
overlay = HERE / "saucer-motion-overlay-v1"
light_phases = (0, 6, 12, 9, 3, -4)
mirror = [[i, i+12] for i in range(6)]
notch = (10, 0, 25, 6)


def assert_loose(index, package):
    entries = reader.parse_index(index.read_bytes(), package.stat().st_size)["entries"]
    names = {row["path"].replace("\\", "/").casefold() for row in entries}
    if set(paths) & names:
        raise ValueError("Indexed data would shadow a native loose saucer resource")


def capture():
    local = load(catalog_file)
    with ZipFile(source) as archive:
        catalog = archive.read(local["sourceMember"])
        if digest(catalog) != local["sourceMemberSha256"]:
            raise ValueError("Native equipment registration changed")
        outfit = next(row for row in json.loads(catalog)["items"] if row["item_id"] == 1320)
        if ((outfit["category"], outfit["resource_id"], outfit["commodity_ids"]) != ("ear", 6, [1320])
                or not set(paths) <= set(outfit["installed_files"])):
            raise ValueError("Catalog registration no longer routes this pair of native wear paths")
        executable = archive.read(archive_prefix + "Client.exe")
        consumer_offset = executable.index(b"object/ear/ear\0")
        layer_ini = archive.read(archive_prefix + layer)
        parser = ConfigParser(strict=False)
        parser.read_string(layer_ini.decode("gb18030"))
        layer_order = {state: [parser.getint(state, f"ear_z_{d}") for d in axes] for state in ("stand", "walk")}
        if any(order != [85, 95, 90, 90] for order in layer_order.values()):
            raise ValueError("The saucer native draw order changed")
        raw = archive.read(archive_prefix + paths[0])
        if raw != archive.read(archive_prefix + paths[1]):
            raise ValueError("Fixed original states no longer share the identical native stream")
    meta, _ = codec["inspect_native"](raw, metadata_only=True)
    if (not meta["strictDeclaredStructureAccepted"] or meta["trailingByteLength"]
            or meta["declaredCanvas"] != [100, 100] or meta["frameCount"] != 24 or meta["directions"] != 4):
        raise ValueError("The expected 24-position four-direction wearable structure changed")
    windows, frames, images, seen = [], [], {}, {}
    cursor = 0
    for native in meta["frames"]:
        i = native["index"]
        if native["empty"] or native["pixelMode"] != 3:
            raise ValueError("Unexpected wearable native pixel mode")
        pixels = native["pixelDataOffset"]
        windows.append({"offset": cursor, "hex": raw[cursor:pixels].hex()})
        cursor = pixels + native["pixelByteLength"]
        image = images[i] = codec["decode_native_frame"](raw, native)
        alpha = image.getchannel("A")
        frames.append({"index": i, "offset": native["frameOffset"], "size": list(image.size), "alpha": coverage(alpha),
                       "representative": seen.setdefault(digest(image.tobytes()), i),
                       "cockpitTopClearAlpha32": sum(alpha.crop(notch).histogram()[:32])})
    if (cursor != len(raw) or [row["representative"] for row in frames] != [*range(18), *range(6, 12)]
            or any(images[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != images[right].tobytes()
                   for left,right in mirror)):
        raise ValueError("Mirror, reuse or native structure no longer match the stock roles")
    materials = ward["shared"]["SOURCE"]
    package, index = materials / "object.pkg", materials / "object.idx"
    assert_loose(index, package)
    return {
        "schemaVersion": 1, "sourceArchiveSha256": local["sourceArchiveSha256"],
        "sourcePackage": evidence(package), "sourceIndex": evidence(index),
        "registeredItem": {"itemId": 1320, "resourceId": 6, "commodityIds": outfit["commodity_ids"],
                           "archiveMember": local["sourceMember"], "sha256": digest(catalog), "nativePaths": paths},
        "nativeConsumer": {"member": archive_prefix + "Client.exe", "sha256": digest(executable),
                           "literal": "object/ear/ear", "fileOffset": consumer_offset},
        "nativeDrawOrder": {"nativePath": layer, "sha256": digest(layer_ini), "axes": list(axes), "actions": layer_order},
        "cockpitProbeLTRB": list(notch),
        "sourceSha256": digest(raw), "sourceLength": len(raw), "metadata": meta,
        "headers": windows, "frames": frames, "mirror": mirror,
        "sourceTimingMs": None, "layering": "Single ear layer, original 100x100 canvas and exact XY, open recessed cockpit",
    }


def cells():
    note = load(asset.with_suffix(".png.generation.json"))
    for pin in (note, note["prompt"], *note["references"]):
        motion["checked"](pin)
    result = []
    with Image.open(asset) as master:
        if master.mode != "RGBA" or master.getchannel("A").getextrema()[1] < 240:
            raise ValueError("Expected painted transparent saucer master")
        for i in range(2):
            left, right = i*master.width//2, (i+1)*master.width//2
            part = master.crop((left, 0, right, master.height))
            alpha = part.getchannel("A")
            box = alpha.point(lambda a: 255 if a >= 72 else 0).getbbox()
            if not box or min(box[0], box[1], part.width-box[2], part.height-box[3]) < 12:
                raise ValueError(f"Painted saucer is clipped in source cell {i}")
            cut = part.crop(box)
            cut.putalpha(alpha.crop(box).point(lambda a: round(max(0,a-56)*255/199)))
            result.append((cut, (left+box[0], box[1], left+box[2], box[3])))
    return result


def compare(alpha, before):
    actual = coverage(alpha.point(motion["ALPHA_LUT"]))
    if any(not metric["box"] for metric in actual):
        return (999, 999)
    edge = max(abs(a-b) for x,y in zip(actual, before, strict=True) for a,b in zip(x["box"], y["box"], strict=True))
    error = max(abs(x["pixels"]/y["pixels"] - 1) for x,y in zip(actual, before, strict=True))
    return edge, error


def fit(draw, frame):
    width, height = frame["size"]
    high = draw.convert("RGBa").resize((width*4, height*4), Image.Resampling.LANCZOS).convert("RGBA")
    original = high.getchannel("A")
    base = high.convert("RGBa").resize((width,height), Image.Resampling.LANCZOS).convert("RGBA")
    best = None
    for radius in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 8, -8):
        if radius > 0:
            mask = original.filter(ImageFilter.MaxFilter(2*radius+1))
        elif radius < 0:
            mask = original.filter(ImageFilter.MinFilter(-2*radius+1))
        else:
            mask = original
        mask = mask.resize((width,height), Image.Resampling.LANCZOS)
        for floor in (16, 24, 32, 40, 48, 56, 72, 88, 104, 128):
            alpha = mask.point(lambda a: max(40, a) if a >= floor else 0)
            edge, diff = compare(alpha, frame["alpha"])
            clear = sum(alpha.crop(notch).histogram()[:32])
            permitted = max(10, frame["cockpitTopClearAlpha32"]-22)
            score = (edge > 1, diff > .12, clear < permitted, abs(radius), diff, edge, abs(floor-40))
            if best is None or score < best[0]:
                best = (score, alpha, radius, floor, clear)
    score, alpha, radius, floor, clear = best
    if any(score[:3]):
        raise ValueError(f"Painted cockpit cannot match the native layer: position {frame['index']}, fit {score}, clear {clear}")
    if radius > 0:
        rgb = base.convert("RGB")
        extended = rgb.filter(ImageFilter.MaxFilter((2*radius+3)//4*2+1))
        base = Image.composite(rgb, extended, base.getchannel("A").point(lambda a: 255 if a >= 20 else 0)).convert("RGBA")
    base.putalpha(alpha)
    return base, {"outlineRadiusQuarterPixels": radius, "matteThreshold": floor, "cockpitTopClearAlpha32": clear}


def with_engine_light(picture, phase):
    pulse = light_phases[phase]
    animated = picture.copy()
    pixels = animated.load()
    for y in range(animated.height):
        for x in range(animated.width):
            r,g,b,a = pixels[x,y]
            if not a:
                continue
            strength = .33 + .67*y/(animated.height-1)
            warm = .45 + .55*max(0, r-b)/255
            deltas = (round(pulse*strength*warm), round(.75*pulse*strength), round(.48*pulse*strength))
            pixels[x,y] = (*(max(0,min(255,c+d)) for c,d in zip((r,g,b),deltas, strict=True)), a)
    return animated


def build(spec, check):
    masters = cells()
    images = {}
    profile, form_a = fit(masters[0][0], spec["frames"][0])
    centered, form_b = fit(masters[1][0], spec["frames"][6])
    for frame in spec["frames"]:
        i, canonical = frame["index"], frame["representative"]
        if i != canonical:
            images[i] = images[canonical]
        elif i >= 12:
            images[i] = images[i-12].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        else:
            images[i] = with_engine_light(profile if i < 6 else centered, i%6)
    raw = bytearray(spec["sourceLength"])
    for row in spec["headers"]:
        start, fragment = row["offset"], bytes.fromhex(row["hex"])
        raw[start:start+len(fragment)] = fragment
    encoded, _, decoded = codec["replace_frames"](bytes(raw), images)
    for row in spec["headers"]:
        start, fragment = row["offset"], bytes.fromhex(row["hex"])
        if encoded[start:start+len(fragment)] != fragment:
            raise ValueError("A non-pixel native header changed")
    sample = root / "assets/characters/classics-independent-battle-v1/guan-yu/s.png"
    with Image.open(sample) as hero:
        crop = hero.getchannel("A").point(lambda a: 255 if a >= 24 else 0).getbbox()
        character = hero.crop(crop).resize((47,66), Image.Resampling.LANCZOS)
    contact = Image.new("RGBA", (636,448), "#28473e")
    labels = ImageDraw.Draw(contact)
    readback, metrics, seen, previews = {}, [], {}, []
    for native, image in decoded:
        i = native["index"]
        row = spec["frames"][i]
        direction, phase = divmod(i,6)
        alpha = image.getchannel("A")
        edge, error = compare(alpha, row["alpha"])
        if (list(image.size) != row["size"] or native["frameOffset"] != row["offset"]
                or seen.setdefault(digest(image.tobytes()),i) != row["representative"] or edge > 1 or error > .12):
            raise ValueError(f"Decoded window, alias or transparency differs at native position {i}")
        readback[i] = image
        previews.append({"index":i, **save_png(HERE / f"native-{i:02}.png", image, check)})
        master = 0 if direction in (0,2) else 1
        form = form_a if master == 0 else form_b
        metrics.append({"index":i, "sourceCell":master, "sourceCropLTRB":masters[master][1],
                        "engineLightPhase":light_phases[phase], "mirrored":direction==2,
                        "alphaDecodedBoundError":edge, "alphaDecodedAreaError":error,
                        "offset":native["frameOffset"], **form})
        x,y = phase*106, direction*112
        if direction in (1,2):
            contact.alpha_composite(character,(x+27,y+16))
        ox,oy = native["frameOffset"]
        contact.alpha_composite(image,(x+ox,y+oy+4))
        labels.text((x+6,y+5), str(i), fill="#f8e9c6")
    for left,right in mirror:
        if readback[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != readback[right].tobytes():
            raise ValueError("The remaster lost a native mirrored image pair")
    panel = save_png(HERE / "native-contact.png", contact.convert("RGB"), check)
    binary = motion["persist"](HERE / "ear6.img", encoded, check)
    save_json(HERE / "render-evidence.json", {
        "schemaVersion":1, "sourceGeometry":evidence(geometry), "mother":evidence(asset),
        "originalActorPlacementIllustration":evidence(sample), "nativeContact":panel, "frames":metrics,
        "nativeRuntimeVerified":False, "userVisualAccepted":False,
    },check)
    items = [{"nativePath": path, "sourceSha256": spec["sourceSha256"], "sourceLoose": True,
              "sourcePacked": False} for path in paths]
    contract = {key: spec[key] for key in ("sourceArchiveSha256", "sourcePackage", "sourceIndex")}
    contract.update(schemaVersion=1, sourceGeometry=evidence(geometry),
                    items=[{**row, "metadata": spec["metadata"]} for row in items])
    contract_file = save_json(overlay / "source-contract.json", contract, check)
    save_json(overlay / "manifest.json", {
        "schemaVersion": 1, "sourceContract": contract_file,
        "purpose": "Original low cockpit wear layer on native loose ear6 paths",
        "items": [{**row, **binary, "frames": previews} for row in items],
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }, check)
    print("2 original native loose paths; 48 nonempty positions, 18 distinct rasters and 6 exact mirrored pairs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    options = parser.parse_args()
    if options.capture:
        save_json(geometry, capture(), options.check)
        if not asset.is_file():
            return
    spec = load(geometry)
    if options.verify_source and capture() != spec:
        raise ValueError("Fixed source wear geometry differs")
    build(spec,options.check)


if __name__ == "__main__":
    main()
