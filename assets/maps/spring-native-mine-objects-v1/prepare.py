"""Register the mine waypost and the remaining original rug edge tiles."""

import argparse
from collections import defaultdict, Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / "spring-native-treasure-break-props-v1/prepare.py"))
RUG = runpy.run_path(str(HERE.parent / "spring-native-mine-practice-floor-v1/prepare.py"))
UTIL = FIT["UTIL"]
COMMON = FIT["COMMON"]
ROOT, ARCHIVE, ORIGINAL = (UTIL[key] for key in ("ROOT", "ARCHIVE", "ORIGINAL"))
CODEC, READER = (FIT[key] for key in ("CODEC", "READER"))
digest, read, record = (UTIL[key] for key in ("digest", "read", "record"))
write, write_json, write_png = (UTIL[key] for key in ("write", "write_json", "write_png"))
WAYPOST = 4007
RUG_IDS = tuple(range(4030, 4040))
EXISTING = (4031, 4035)
ACTIVE = (WAYPOST, *(ident for ident in RUG_IDS if ident not in EXISTING))
RUG_CROP_MARGIN = 7
TRIM_BY_ELEMENT = {
    4030: ("top", "left"), 4032: ("top",), 4033: ("top", "right"),
    4034: ("left",), 4036: ("right",),
    4037: ("bottom", "left"), 4038: ("bottom",), 4039: ("bottom", "right"),
}
OUTLYING_CONTACTS = {("down", 4032, 4036), ("right", 4034, 4032)}
PAIRS = {"right": ("right", "left"), "down": ("bottom", "top")}
PAINT = HERE / "mine-waypost-master.png"
BUILT_RUG = HERE.parent / "spring-native-production-ground-v1" / "manifest.json"


def package_key(path):
    return path.replace("\\", "/").lower()


def map_layout(client, archive):
    uses = defaultdict(list)
    contacts = Counter()
    files = set()
    for evidence in sorted(UTIL["MAPS"].glob("*.json")):
        doc = read(evidence)
        width, height = (doc["header"][key] for key in ("width", "height"))
        for layer in doc["layers"]:
            cells = layer["values"]
            counts = Counter(cells)
            present = (counts.keys() | {-i for i in counts}) & set(ACTIVE)
            if not present:
                continue
            if len(cells) != width * height:
                raise ValueError(f"Unexpected native map grid at {evidence}")
            path = f"map/{evidence.stem}.map"
            sha = digest(archive.read(RUG["PREFIX"] + path))
            if doc["source"]["sha256"] != sha or (client and digest((client / path).read_bytes()) != sha):
                raise ValueError(f"Native map bytes differ: {path}")
            files.add(path)
            for ident in sorted(present):
                expected_layer = 1 if ident == WAYPOST else 2
                if layer["index"] != expected_layer or counts[-ident]:
                    raise ValueError(f"Unexpected layer or sign for {ident} in {path}")
                uses[ident].append({"nativePath": path, "source": record(evidence), "sha256": sha,
                                    "layer": expected_layer, "placements": counts[ident]})
            if layer["index"] == 2:
                for i, ident in enumerate(cells):
                    if ident not in RUG_IDS:
                        continue
                    if i % width < width - 1 and cells[i + 1] in RUG_IDS:
                        contacts["right", ident, cells[i + 1]] += 1
                    if i // width < height - 1 and cells[i + width] in RUG_IDS:
                        contacts["down", ident, cells[i + width]] += 1
    if set(uses) != set(ACTIVE) or {k for k in contacts if contacts[k] == 1} != OUTLYING_CONTACTS:
        raise ValueError("The pinned rug or waypost placement contract differs")
    return uses, contacts, files


def frozen_art():
    assets = {}
    provenance = {}
    for item in read(BUILT_RUG)["items"]:
        if item["elementId"] not in EXISTING:
            continue
        spot = item["elementId"]
        frame, = item["frames"]
        file = ROOT / frame["file"]
        if frame["sha256"] != record(file)["sha256"]:
            raise ValueError(f"Previously built rug anchor art differs: {spot}")
        with Image.open(file) as image:
            assets[spot] = image.convert("RGB")
        provenance[spot] = item
    if set(assets) != set(EXISTING):
        raise ValueError("Expected both original rug center anchors")
    return assets, provenance


def edge_xy(which, i, inset=0):
    return RUG["edge_location"](which, i, inset)


def original_trim(rim, center, edges):
    """Bring the existing painted gold trim onto the matching installed cloth."""
    opacity = Image.new("L", (40, 40))
    for edge in edges:
        for inset in range(13):
            for offset in range(40):
                xy = edge_xy(edge, offset, inset)
                weight = min(255, (13 - inset) * 64)
                opacity.putpixel(xy, max(weight, opacity.getpixel(xy)))
    return Image.composite(rim, center, opacity)


def join_rug(art, contacts):
    """Reconcile the original painted borders through observed matching edges."""
    graph = defaultdict(set)
    proposals = defaultdict(list)
    for (direction, before, after), count in contacts.items():
        # The alternate center art has its own palette. Isolated irregular tiles
        # also do not define the normal directional trim transitions.
        if count == 1 or 4031 in (before, after):
            continue
        edges = PAIRS[direction]
        for i in range(40):
            a = before, *edge_xy(edges[0], i)
            b = after, *edge_xy(edges[1], i)
            graph[a].add(b)
            graph[b].add(a)
    solved = {}
    pending = set(graph)
    while pending:
        node = min(pending)
        family = set()
        frontier = [node]
        while frontier:
            member = frontier.pop()
            if member in family:
                continue
            family.add(member)
            frontier.extend(graph[member] - family)
        pending -= family
        pinned = {art[ident].getpixel((x, y)) for ident, x, y in family if ident in EXISTING}
        if len(pinned) > 1:
            raise ValueError("Previously installed rug center has inconsistent opposing edges")
        colors = [art[ident].getpixel((x, y)) for ident, x, y in sorted(family)]
        chosen = next(iter(pinned)) if pinned else tuple(
            round(sum(channel) / len(channel)) for channel in zip(*colors, strict=True))
        for ident, x, y in family:
            if ident not in EXISTING:
                solved[ident, x, y] = chosen
                for ix, iy in ((1 if x == 0 else 38 if x == 39 else x, y),
                               (x, 1 if y == 0 else 38 if y == 39 else y)):
                    if 0 < ix < 39 and 0 < iy < 39:
                        proposals[ident, ix, iy].append(chosen)
    aligned = {ident: image.copy() for ident, image in art.items()}
    for (ident, x, y), colors in proposals.items():
        before = art[ident].getpixel((x, y))
        edge = [round(sum(values) / len(values)) for values in zip(*colors, strict=True)]
        aligned[ident].putpixel((x, y), tuple((3 * a + b + 2) // 4 for a, b in zip(before, edge, strict=True)))
    for (ident, x, y), value in solved.items():
        aligned[ident].putpixel((x, y), value)
    core = (2, 2, 38, 38)
    for ident in art:
        if ImageChops.difference(art[ident].crop(core), aligned[ident].crop(core)).getbbox():
            raise ValueError(f"Rug edge alignment altered the original center artwork: {ident}")
    return aligned


def check_junctions(decoded, contacts):
    notes = []
    for (direction, before, after), count in sorted(contacts.items()):
        left, right = PAIRS[direction]
        errors = [
            max(abs(a - b) for a, b in zip(decoded[before].getpixel(edge_xy(left, i)),
                                          decoded[after].getpixel(edge_xy(right, i)), strict=True))
            for i in range(40)
        ]
        exact = count != 1 and 4031 not in (before, after)
        limit = 0 if exact else 16 if count != 1 else 255
        if max(errors) > limit:
            raise ValueError(f"Native rug junction has excessive contrast: {direction}/{before}/{after}")
        notes.append({"direction": direction, "from": before, "to": after, "observedContacts": count,
                      "mismatchedPixels": sum(value > 0 for value in errors), "maxChannelDelta": max(errors),
                      "meanMaxChannelDelta": round(sum(errors) / len(errors), 2),
                      "samePatternBorder": exact, "isolatedIrregularPlacement": count == 1})
    return notes


def preview(pictures):
    canvas = Image.new("RGB", (520, 151), "#24443c")
    draw = ImageDraw.Draw(canvas)
    draw.text((10, 9), "4007 / native and 2x", fill="#f3e4c8")
    waypost = pictures[WAYPOST]
    canvas.paste(waypost, (12, 66), waypost)
    zoom = waypost.resize((78, 126), Image.Resampling.NEAREST)
    canvas.paste(zoom, (62, 20), zoom)
    draw.text((156, 9), "Mineral rug / 4035 center", fill="#f3e4c8")
    draw.text((363, 9), "4031 motif insert", fill="#f3e4c8")
    groups = (
        ((4030, 4032, 4032, 4033), (4034, 4035, 4035, 4036), (4037, 4038, 4038, 4039)),
        ((4030, 4032, 4033), (4034, 4031, 4036), (4037, 4038, 4039)),
    )
    for start, group in zip((156, 363), groups, strict=True):
        for y, row in enumerate(group):
            for x, ident in enumerate(row):
                canvas.paste(pictures[ident], (start + x * 40, 25 + y * 40))
    return canvas


def build(check, client):
    package, index, entries = UTIL["package"](ORIGINAL)
    by_path = {package_key(row["path"]): row for row in entries}
    catalog = {entry["elementId"]: entry for entry in read(UTIL["PRODUCTION"])["elements"]}
    with ZipFile(ARCHIVE) as archive:
        if archive.read(RUG["PREFIX"] + "data/object.idx") != index:
            raise ValueError("Original index does not match the fixed archive")
        registry = archive.read(UTIL["REGISTRY"])
        uses, contacts, files = map_layout(client, archive)
    frozen, provenance = frozen_art()
    art = dict(frozen)
    lineage = {}
    for ident in ACTIVE:
        if ident != WAYPOST:
            trim, lineage[ident] = RUG["opaque_art"](catalog[ident], RUG_CROP_MARGIN)
            art[ident] = original_trim(trim, frozen[4035], TRIM_BY_ELEMENT[ident])
            lineage[ident]["paintedTrim"] = {"edges": TRIM_BY_ELEMENT[ident], "edgeBlendPixels": 4,
                                            "cloth": provenance[4035]["frames"][0]}
    art = join_rug(art, contacts)
    items, sources, evidence = [], [], []
    decoded = {key: image.copy() for key, image in frozen.items()}
    survey = runpy.run_path(str(HERE.parent / "spring-native-transparent-props-wave-v3/prepare.py"))
    for ident in ACTIVE:
        row = catalog[ident]
        survey["registry"](registry, ident)
        native_path = row["candidatePath"].replace("\\", "/")
        entry = by_path[package_key(native_path)]
        before, compressed = READER.unpack_resource(package, entry)
        metadata, _ = CODEC["inspect_native"](before, metadata_only=True)
        frame, = metadata["frames"]
        original = CODEC["decode_native_frame"](before, frame)
        peers = [key for key in by_path if key.startswith(package_key(native_path).removesuffix("_stand.img") + "_")]
        if (digest(before) != row["dimgSha256"] or compressed != row["compressedStreamSha256"]
                or peers != [package_key(native_path)] or frame["frameOffset"] != [0, 0]
                or frame["pixelDataOffset"] != 68 or frame["pixelMode"] != 3
                or metadata["directions"] != 1 or metadata["version"] != 65536
                or row["usedByMapCount"] != len(uses[ident])):
            raise ValueError(f"Original mine resource geometry differs: {ident}")
        if ident == WAYPOST:
            with Image.open(PAINT) as master:
                width, height = master.size
            receipt = PAINT.with_suffix(".png.generation.json")
            if read(receipt)["sha256"] != record(PAINT)["sha256"] or original.size != (39, 63):
                raise ValueError("Expected the recorded 39 x 63 waypost raster")
            picture, fit = FIT["authored_window"]((PAINT, (0, 0, width, height)), original)
            lineage[ident] = {"registration": fit, "generationReceipt": record(receipt)}
        else:
            if original.size != (40, 40) or original.getchannel("A").getextrema() != (255, 255):
                raise ValueError(f"Expected an opaque 40 x 40 rug tile: {ident}")
            picture = art[ident].convert("RGBA")
        output, _, [(stored, rendered)] = CODEC["replace_frames"](before, {0: picture})
        if output[:68] != before[:68] or len(output) != len(before) or stored["frameOffset"] != [0, 0]:
            raise ValueError(f"Original framing changed: {ident}")
        before_alpha = COMMON["coverage"](original.getchannel("A"))
        after_alpha = COMMON["coverage"](rendered.getchannel("A"))
        for old, new in zip(before_alpha, after_alpha, strict=True):
            if (not new["box"] or max(abs(a - b) for a, b in zip(old["box"], new["box"], strict=True)) > 1
                    or abs(new["pixels"] / old["pixels"] - 1) > 0.12):
                raise ValueError(f"Readback alpha differs from native envelope: {ident}")
        decoded[ident] = rendered.convert("RGB") if ident != WAYPOST else rendered
        keys = {"nativePath": native_path, "sourceSha256": digest(before), "sourcePacked": True, "sourceLoose": False}
        patch = write(HERE / str(ident) / Path(native_path).name, output, check)
        frame_png = write_png(HERE / str(ident) / "native-00.png", rendered, check)
        items.append({**keys, **patch, "elementId": ident, "frames": [{"index": 0, **frame_png}]})
        sources.append({**keys, "metadata": metadata, "sourcePackageEntry": entry,
                        "sourceCompressedSha256": compressed})
        evidence.append({**keys, "elementId": ident, "sourceAlpha": before_alpha, "readbackAlpha": after_alpha,
                         "mapElemOffset": row["mapElemOffsetRaw"], "mapUses": uses[ident], **lineage[ident]})
    joined = check_junctions(decoded, contacts)
    proof = write_json(HERE / "source-geometry.json", {"schemaVersion": 1,
        "registry": {"archiveMember": UTIL["REGISTRY"], "sha256": digest(registry)},
        "mapCount": len(files), "targetPlacements": sum(use["placements"] for rows in uses.values() for use in rows),
        "previousCenterManifest": record(BUILT_RUG), "junctions": joined, "items": evidence}, check)
    review = write_png(HERE / "native-review.png", preview(decoded), check)
    write_json(HERE / "manifest.json", {"schemaVersion": 1, "sourceGeometry": proof, "preview": review,
                                       "items": items}, check)
    return items, sources, provenance


def overlay(base, folder, items, source_rows, anchors, check):
    pack, index, entries = UTIL["package"](base)
    mapped = {package_key(row["path"]): row for row in entries}
    for item in source_rows:
        entry = mapped[package_key(item["nativePath"])]
        raw, compressed = READER.unpack_resource(pack, entry)
        if (entry != item["sourcePackageEntry"] or digest(raw) != item["sourceSha256"]
                or compressed != item["sourceCompressedSha256"]):
            raise ValueError(f"Selected native mine slot changed: {item['nativePath']}")
    if base.resolve() != ORIGINAL.resolve():
        for item in anchors.values():
            raw, _ = READER.unpack_resource(pack, mapped[package_key(item["nativePath"])])
            if digest(raw) != item["sha256"]:
                raise ValueError(f"Expected the already installed original rug center: {item['nativePath']}")
    contract = {"schemaVersion": 1, "sourceArchiveSha256": RUG["ARCHIVE_SHA"],
                "sourcePackage": {"sha256": digest(pack)}, "sourceIndex": {"sha256": digest(index)},
                "items": source_rows}
    reference = write_json(folder / "source-contract.json", contract, check)
    manifest = folder / "manifest.json"
    write_json(manifest, {"schemaVersion": 1, "purpose": "Original mine waypost and rug border art",
                          "sourceContract": reference, "items": items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--fixture", action="store_true")
    parser.add_argument("--base-data", type=Path, default=ORIGINAL)
    parser.add_argument("--verify-client-maps", type=Path)
    parser.add_argument("--overlay", choices=("mine-objects-fixture-overlay-v1", "mine-objects-live-overlay-v1"),
                        default="mine-objects-fixture-overlay-v1")
    args = parser.parse_args()
    items, source_rows, anchors = build(args.check, args.verify_client_maps)
    manifest, contract = overlay(args.base_data, HERE / args.overlay, items, source_rows, anchors, args.check)
    if args.fixture:
        UTIL["fixture"](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} original mine resources and the registered rug junctions.")


if __name__ == "__main__":
    main()
