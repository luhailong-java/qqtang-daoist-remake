"""Audit mine junction edges without changing the installed side borders."""

import argparse
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = HERE.parent / "spring-native-mine-practice-floor-v1"
PREPARE = runpy.run_path(str(PARENT / "prepare.py"))
FLOOR = PREPARE["FLOOR"]
READER = PREPARE["READER"]
CODEC = PREPARE["CODEC"]
ORIGINAL = PREPARE["ORIGINAL"]
ARCHIVE = PREPARE["ARCHIVE"]
PREFIX = PREPARE["PREFIX"]
TARGETS = {4043, 4044, 4046, 4047, 4048}
FIXED = {4041, 4042}
EXTERNAL = {4040, 4045, 4049, 4050, 4059}
GROUP = TARGETS | FIXED | EXTERNAL
PRACTICE = {15001, 15019, 15023}

digest = PREPARE["digest"]
read = PREPARE["read"]
record = PREPARE["record"]
package = PREPARE["package"]
write_json = PREPARE["write_json"]


def native_frames(client, catalog):
    before, _, source = package(ORIGINAL)
    body, _, entries = package(client / "data")
    original = {entry["path"].replace("\\", "/").lower(): entry for entry in source}
    installed = {entry["path"].replace("\\", "/").lower(): entry for entry in entries}
    expected = {item["elementId"]: item for item in read(PARENT / "manifest.json")["items"]}
    frames, evidence = {}, []
    for element in sorted(GROUP | PRACTICE):
        row = catalog[element]
        path = row["candidatePath"].replace("\\", "/")
        old, _ = READER.unpack_resource(before, original[path.lower()])
        live, _ = READER.unpack_resource(body, installed[path.lower()])
        if digest(old) != row["dimgSha256"]:
            raise ValueError(f"Original source differs: {path}")
        if element in FIXED | PRACTICE:
            if digest(live) != expected[element]["sha256"]:
                raise ValueError(f"The fixed installed art differs: {path}")
            status = "installed-original-project-art"
        else:
            if live != old:
                raise ValueError(f"Another batch changed the audit input: {path}")
            status = "original-legacy-source"
        metadata, _ = CODEC["inspect_native"](live, metadata_only=True)
        frame, = metadata["frames"]
        rgba = CODEC["decode_native_frame"](live, frame)
        if (rgba.size != tuple(40 * cells for cells in row["footprintCells"])
                or frame["frameOffset"] != [0, 0] or row["mapElemOffsetRaw"] != [0, 0]):
            raise ValueError(f"The pixel window cannot be compared as zero-offset cell edges: {path}")
        frames[element] = rgba
        evidence.append({"elementId": element, "nativePath": path, "status": status, "sourceSha256": digest(old),
                         "liveSha256": digest(live), "nativeFrame": list(rgba.size),
                         "footprint": row["footprintCells"], "rawOffset": frame["frameOffset"]})
    return frames, evidence


def map_contacts(client, catalog):
    observed, placements, practice = Counter(), Counter(), Counter()
    checked = []
    with ZipFile(ARCHIVE) as archive:
        for source in sorted(FLOOR["MAPS"].glob("*.json")):
            data = read(source)
            width, height = data["header"]["width"], data["header"]["height"]
            for layer in data["layers"]:
                cells = layer["values"]
                counts = Counter(cells)
                if layer["index"] == 2:
                    for code in counts:
                        if 15000 <= code < 16000:
                            practice[code] += counts[code]
                if not TARGETS.intersection(counts):
                    continue
                if layer["index"] != 1 or len(cells) != width * height:
                    raise ValueError(f"Mine topology evidence changed: {source.name}")
                native = f"map/{source.stem}.map"
                raw = archive.read(PREFIX + native)
                sha = digest(raw)
                if sha != data["source"]["sha256"] or digest((client / native).read_bytes()) != sha:
                    raise ValueError(f"Original or live native map differs: {native}")
                checked.append({"nativePath": native, "sourceSha256": sha, "bytes": len(raw)})
                footprint = {}
                for slot, tile in enumerate(cells):
                    if tile not in GROUP:
                        continue
                    x, y = slot % width, slot // width
                    w, h = catalog[tile]["footprintCells"]
                    if x + w > width or y + h > height:
                        raise ValueError(f"Out-of-bounds native footprint: {tile}")
                    if tile in TARGETS:
                        placements[tile] += 1
                    for dy in range(h):
                        for dx in range(w):
                            point = (x + dx, y + dy)
                            expected = tile if (dx, dy) == (0, 0) else -tile
                            if point in footprint or cells[point[1] * width + point[0]] != expected:
                                raise ValueError(f"On-map signed footprint differs: {native} / {tile}")
                            footprint[point] = (tile, dx, dy, slot)
                for (x, y), (tile, ix, iy, anchor) in footprint.items():
                    for direction, point, section in (("right", (x + 1, y), iy), ("down", (x, y + 1), ix)):
                        neighbor = footprint.get(point)
                        if neighbor is None:
                            continue
                        other, ox, oy, other_anchor = neighbor
                        if anchor == other_anchor or not ({tile, other} & TARGETS):
                            continue
                        adjacent_section = oy if direction == "right" else ox
                        observed[(direction, tile, section, other, adjacent_section)] += 1
    if len(checked) != 6 or sum(placements.values()) != 514 or set(practice) != PRACTICE:
        raise ValueError("Mine or practice placement scope differs")
    return observed, placements, practice, checked


def edge_comparison(frames, contacts):
    report = []
    for (direction, tile, section, other, other_section), count in sorted(contacts.items()):
        a, b = frames[tile], frames[other]
        if direction == "right":
            pixels = [(a.getpixel((39, section * 40 + i)), b.getpixel((0, other_section * 40 + i))) for i in range(40)]
        else:
            pixels = [(a.getpixel((section * 40 + i, a.height - 1)),
                       b.getpixel((other_section * 40 + i, 0))) for i in range(40)]
        report.append({
            "direction": direction, "fromElement": tile, "fromCellSection": section,
            "toElement": other, "toCellSection": other_section, "observedContacts": count,
            "identicalPixelsOutOf40": sum(x == y for x, y in pixels),
            "differingAlphaPixelsOutOf40": sum(x[3] != y[3] for x, y in pixels),
            "legacyNeighborOutsideSelection": bool({tile, other} & EXTERNAL),
        })
    return report


def audit(client):
    catalog = {row["elementId"]: row for row in read(FLOOR["PRODUCTION"])["elements"]}
    frames, status = native_frames(client, catalog)
    observed, placements, practice, maps = map_contacts(client, catalog)
    comparisons = edge_comparison(frames, observed)
    outside = [item for item in comparisons if item["legacyNeighborOutsideSelection"]]
    if (len(comparisons),sum(observed.values()),len(outside),sum(item["observedContacts"] for item in outside)) != (
            44,1070,21,281):
        raise ValueError("Mine boundary adjacency evidence changed")
    art = []
    for element in sorted(TARGETS | {4040, 4045, 4049, 4050, 4059}):
        data = catalog[element]["runtimeOriginalArt"]
        source = record(ROOT / data["file"])
        generation = [record(ROOT / path) for path in data["generationRecords"]]
        if source["sha256"] != data["sha256"] or not generation:
            raise ValueError(f"Original artwork provenance changed: {element}")
        art.append({"elementId": element, **source, "generationRecords": generation})
    result = {
        "schemaVersion":1, "fixedBindingManifest": record(PARENT / "manifest.json"),
        "candidateTargetPlacements": dict(sorted(placements.items())),
        "checkedMineMaps": maps, "decodedInputs": status, "originalArt": art,
        "observedJunctions": comparisons,
        "heldBecause": {
            "externalOriginalLegacyIds": sorted(({item[key] for item in outside for key in ("fromElement","toElement")} & EXTERNAL)),
            "externalNeighborEdgeTypes": len(outside),
            "externalContacts": sum(item["observedContacts"] for item in outside),
            "intentionalTransparencyMustBePreserved": True,
        },
        "practiceStandalone40x40": {
            "activeFloorIds": dict(sorted(practice.items())),
            "allInstalledInFixedBinding": True,
            "remainingUnreplacedActive40x40PracticeFloors": 0,
        },
        "nativeFilesReplaced":0, "nativeSourceProgramsExecuted":False, "userVisualAccepted":False,
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client-root", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = audit(args.client_root)
    write_json(HERE / "adjacency-audit.json", report, args.check)
    print("Six exact mine maps, 44 junction edge types, 1070 contacts; all three active practice floor tiles installed.")


if __name__ == "__main__":
    main()
