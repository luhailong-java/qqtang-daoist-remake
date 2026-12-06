"""Build the next group of original, repeatable native floor textures."""

import argparse
from collections import Counter
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent / "spring-native-shared-floor-completion-v1"
TOOLS = runpy.run_path(str(PRIOR / "prepare.py"))
CODEC = TOOLS["CODEC"]
GEOMETRY = HERE / "source-geometry.json"
TILE = (40, 40)

# Highest-use opaque placements with visually reviewed, quiet tile edges.
SELECTED = {
    2039: ("Frost grass", 25),
    4056: ("Mine masonry", 8),
    4035: ("Mine teal floor", 7),
    12005: ("Grass variant", 5),
    2017: ("Ice squares", 5),
    13002: ("Workshop pavement", 7),
    3001: ("Town timber", 11),
    10011: ("Mushroom stone", 7),
    2029: ("Frost pebbles", 13),
    2018: ("Frost blossom", 28),
    3053: ("Town flagstone", 5),
    4031: ("Mine diamond floor", 5),
}

digest = TOOLS["digest"]
read = TOOLS["read"]
record = TOOLS["record"]
write = TOOLS["write"]
write_json = TOOLS["write_json"]
write_png = TOOLS["write_png"]


def normalized(path):
    return path.replace("\\", "/")


def placements():
    """Read all map layers so a positive floor count cannot hide another use."""
    result = {element: [] for element in SELECTED}
    for map_file in sorted(TOOLS["MAPS"].glob("*.json")):
        for layer in read(map_file)["layers"]:
            counts = Counter(layer["values"])
            for element, occurrences in result.items():
                if counts[-element] or (counts[element] and layer["index"] != 2):
                    raise ValueError(f"Non-floor occurrence of {element} in {map_file.name}")
                if counts[element]:
                    occurrences.append({"name": map_file.stem + ".map", "layer": 2,
                                        "positiveCells": counts[element]})
    return result


def capture():
    package = (TOOLS["REFERENCE"] / "object.pkg").read_bytes()
    index = (TOOLS["REFERENCE"] / "object.idx").read_bytes()
    entries = CODEC["reader"].parse_index(index, len(package))["entries"]
    production = {row["elementId"]: row for row in read(TOOLS["PRODUCTION"])["elements"]}
    map_uses = placements()
    baseline_path = PRIOR / "installation-receipt.json"
    installed = {normalized(item["nativePath"]).lower(): item
                 for batch in read(baseline_path)["batches"]
                 for item in read(ROOT / batch["manifest"]["file"])["items"]}
    items = []

    for element, (label, margin) in SELECTED.items():
        row = production[element]
        entry = entries[row["packageEntry"]["ordinal"]]
        native_path = normalized(entry["path"])
        if native_path != normalized(row["candidatePath"]) or native_path.lower() in installed:
            raise ValueError(f"Unconfirmed or already installed art path for {element}")
        prefix = native_path.removesuffix("_stand.img") + "_"
        if [normalized(r["path"]) for r in entries if normalized(r["path"]).startswith(prefix)] != [native_path]:
            raise ValueError(f"Expected a single static image path for {element}")
        raw, _ = CODEC["reader"].unpack_resource(package, entry)
        metadata, _ = CODEC["inspect_native"](raw, metadata_only=True)
        frame, = metadata["frames"]
        decoded = CODEC["decode_native_frame"](raw, frame)
        native_shape = (
            metadata["version"], metadata["frameInfoSize"], metadata["declaredCanvas"],
            metadata["directions"], metadata["trailingByteLength"], frame["pixelMode"],
            decoded.size, frame["frameOffset"], decoded.getchannel("A").getextrema(),
        )
        expected_shape = (65536, 24, list(TILE), 1, 0, 3, TILE, [0, 0], (255, 255))
        logical_fields = (row["footprintCells"], row["mapElemOffsetRaw"], row["gridAttr"],
                          row["lifeTime"], row["canMove"])
        if (native_shape != expected_shape or logical_fields != ([1, 1], [0, 0], [3855], -1, 0)
                or digest(raw) != row["dimgSha256"]):
            raise ValueError(f"Pinned source floor contract differs for {element}")

        occurrences = map_uses[element]
        if ({x["name"] for x in occurrences} != {m["file"] for m in row["usedByMaps"]}
                or len(occurrences) != row["usedByMapCount"]):
            raise ValueError(f"Layer 2 placements disagree with production index for {element}")
        paint = row["runtimeOriginalArt"]
        owned = record(ROOT / paint["file"])
        provenance = record(ROOT / paint["provenanceRecord"])
        if (owned["sha256"] != paint["sha256"] or provenance["sha256"] != paint["provenanceSha256"]
                or read(ROOT / provenance["file"])["elementId"] != element):
            raise ValueError(f"Original same-ID artwork or provenance changed for {element}")
        item = {
            "elementId": element,
            "label": label,
            "nativePath": native_path,
            "sourceSha256": digest(raw),
            "packageOrdinal": entry["ordinal"],
            "nativeCanvas": list(TILE),
            "mapElemOffset": row["mapElemOffsetRaw"],
            "sourceOpaquePixels": 1600,
            "frame": {key: frame[key] for key in ("index", "frameOffset", "pixelMode", "rawMarker",
                                                   "unknownImageHeaderWord", "pixelDataOffset", "pixelByteLength")},
            "unknownContainerWords": metadata["unknownHeaderWordsAt24And28"],
            "originalArtwork": owned,
            "originalProvenance": provenance,
            "originalPaintReferences": paint["generationRecords"],
            "ownedSquareCropLTRB": [margin, margin, 160 - margin, 160 - margin],
            "mapUses": occurrences,
        }
        aliases = [alias for alias in production.values()
                   if alias["elementId"] != element and alias.get("dimgSha256") == item["sourceSha256"]]
        if aliases:
            if element != 12005 or [x["elementId"] for x in aliases] != [12001]:
                raise ValueError(f"Unreviewed native alias for {element}")
            original_alias = aliases[0]
            if original_alias["runtimeOriginalArt"]["sha256"] != owned["sha256"]:
                raise ValueError("The paired sculpture grass artwork differs")
            approved = installed[normalized(original_alias["candidatePath"]).lower()]
            item["installedNativeAlias"] = {
                "elementId": 12001, "file": approved["file"], "sha256": approved["sha256"],
            }
        offset = frame["pixelDataOffset"]
        if TOOLS["template"](item) != raw[:offset] + bytes(frame["pixelByteLength"]):
            raise ValueError(f"Numeric header reconstruction differs from the source for {element}")
        items.append(item)

    return {
        "schemaVersion": 1,
        "productionIndex": record(TOOLS["PRODUCTION"]),
        "previousInstallation": record(baseline_path),
        "referencePackageSha256": digest(package),
        "referenceIndexSha256": digest(index),
        "items": items,
    }


def contact_sheet(tiles):
    columns = 4
    rows = (len(tiles) + columns - 1) // columns
    board = Image.new("RGB", (columns * 152, rows * 157), "#183222")
    labels = ImageDraw.Draw(board)
    for index, (item, image) in enumerate(tiles):
        x, y = 8 + index % columns * 152, 9 + index // columns * 157
        labels.text((x, y), f'{item["elementId"]}  {item["label"]}', fill="#f8f0d7")
        tile = image.convert("RGB")
        for row in range(3):
            for column in range(3):
                board.paste(tile, (x + column * 40, y + 20 + row * 40))
    return board


def render(check, verify_source):
    geometry = read(GEOMETRY)
    if tuple(item["elementId"] for item in geometry["items"]) != tuple(SELECTED):
        raise ValueError("The fixed artwork group differs from the reviewed selection")
    if verify_source and capture() != geometry:
        raise ValueError("The fixed source no longer matches its recorded geometry")

    items, tiles = [], []
    for item in geometry["items"]:
        art = ROOT / item["originalArtwork"]["file"]
        provenance = ROOT / item["originalProvenance"]["file"]
        if record(art) != item["originalArtwork"] or record(provenance) != item["originalProvenance"]:
            raise ValueError(f"Original art or provenance changed for {item['elementId']}")
        with Image.open(art) as image:
            crop = image.crop(item["ownedSquareCropLTRB"])
            if image.mode != "RGBA" or image.size != (160, 160) or crop.getchannel("A").getextrema()[0] < 250:
                raise ValueError(f"Crop is not an opaque square in the verified original art: {art}")
            core = crop.convert("RGB").resize(TILE, Image.Resampling.LANCZOS)
        tile = TOOLS["SEAMLESS"](core)
        interior = (2, 2, 38, 38)
        if ImageChops.difference(core.crop(interior), tile.crop(interior)).getbbox():
            raise ValueError("The edge treatment altered the interior of a tile")
        template = TOOLS["template"](item)
        native, _, [(header, decoded)] = CODEC["replace_frames"](template, {0: tile.convert("RGBA")})
        offset = item["frame"]["pixelDataOffset"]
        if (native[:offset] != template[:offset] or len(native) != len(template)
                or header["frameOffset"] != item["frame"]["frameOffset"]
                or decoded.getchannel("A").getextrema() != (255, 255)):
            raise ValueError(f"Native framing or opacity changed for {item['elementId']}")
        edge = decoded.load()
        if any(edge[0, i] != edge[39, i] or edge[i, 0] != edge[i, 39] for i in range(40)):
            raise ValueError(f"Native color encoding broke opposing seams for {item['elementId']}")
        alias = item.get("installedNativeAlias")
        if alias and (digest(native) != alias["sha256"] or record(ROOT / alias["file"])["sha256"] != alias["sha256"]):
            raise ValueError("The new sculpture grass differs from its already installed native alias")

        folder = HERE / str(item["elementId"])
        frame = write_png(folder / "native-00.png", decoded, check)
        container = write(folder / item["nativePath"].rsplit("/", 1)[1], native, check)
        items.append({
            "elementId": item["elementId"], "nativePath": item["nativePath"], "sourceSha256": item["sourceSha256"],
            "sourcePacked": True, "sourceLoose": False, **container,
            "frames": [{"index": 0, **frame}], "originalArtwork": item["originalArtwork"],
            "originalProvenance": item["originalProvenance"], "sourceMaps": len(item["mapUses"]),
            "sourcePositiveCells": sum(row["positiveCells"] for row in item["mapUses"]),
        })
        tiles.append((item, decoded))

    board = write_png(HERE / "repeat-preview.png", contact_sheet(tiles), check)
    write_json(HERE / "manifest.json", {
        "schemaVersion": 1, "sourceGeometry": record(GEOMETRY), "preview": board,
        "distinctSourceMaps": len({row["name"] for item in geometry["items"] for row in item["mapUses"]}),
        "sourcePositiveCells": sum(item["sourcePositiveCells"] for item in items), "items": items,
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }, check)
    print(f"{len(items)} exact native ground paths: 1,600 opaque pixels per frame, both repeat seams equal.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--verify-source", action="store_true")
    cli.add_argument("--capture-source", action="store_true")
    options = cli.parse_args()
    if options.capture_source:
        if options.check or GEOMETRY.exists():
            raise ValueError("Source capture requires a new geometry file")
        write_json(GEOMETRY, capture(), False)
    render(options.check, options.verify_source)
