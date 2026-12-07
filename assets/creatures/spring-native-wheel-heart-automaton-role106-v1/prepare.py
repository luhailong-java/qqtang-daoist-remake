"""Register the original wheel-heart automaton in its two native role-106 paths."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent / "spring-native-copper-wheel-golem-role101-v1/prepare.py"))
PACKAGE, IO, CODEC, STOCK, PREFIX, AUDIT, AUDIT_PATH = (
    SHARED[key] for key in ("PACKAGE", "IO", "CODEC", "STOCK", "PREFIX", "AUDIT", "AUDIT_PATH")
)
ROLE = "object/player/player106.ini"
NATIVE_MAP = "config/battlefield_map1613.dat"
OWN_REFERENCE = "assets/maps/exploration/creatures/30040-master-v2.png"
PATHS = [f"object/cloth/cloth18507_{action}.img" for action in ("stand", "walk")]
RAW_SHA = "dd8a1289206fffdee7d76baabd571ceadbe9f711829d7e3396761be7c5239855"
DIRECTIONS = ("e", "n", "w", "s")
MIRRORS = [(index, index + 12) for index in range(6)]
ALIASES = [(0, 4), (1, 3), (6, 9), (12, 16), (13, 15), (18, 21)]
EXTRA_MIRRORS = [(0, 16), (1, 15), (3, 13), (4, 12)]
MOTION_REFERENCE = "assets/creatures/spring-native-jade-axis-automaton-role105-v1/native-contact.png"
ALIAS_PHASES = {"e": (3, 4), "n": (3,), "s": (3,)}
# The original clock housing is nearly rectangular. The approved copper rim,
# winding-key cutouts, and separate boots make a less filled silhouette.
STOCK_AREA_LIMIT = {"e": .30, "n": .18, "w": .30, "s": .18}
STEP_AREA_LIMIT = .06


def binding(client=None):
    audit = IO["load"](AUDIT_PATH)
    rows = [dict(zip(audit["placementColumns"], row, strict=True)) for row in audit["placements"]]
    expected = {"mapId": 1613, "npcId": 30040, "imageId": 106, "placements": 1, "bossPlacements": 1}
    if [row for row in rows if row["npcId"] == 30040 or row["imageId"] == 106] != [expected]:
        raise ValueError("The fixed adventure census no longer gives an exclusive role-106 boss")
    fixed_map = next(row for row in audit["maps"] if row["mapId"] == 1613)
    fixed_role = next(row for row in audit["imageRoles"] if row["imageId"] == 106)
    with ZipFile(PACKAGE["ARCHIVE"]) as archive:
        members = {
            name.removeprefix(PREFIX).casefold(): name
            for name in archive.namelist()
            if name.startswith(PREFIX)
        }
        raw_ini = archive.read(members[ROLE])
        owners = [
            name for name, member in members.items()
            if name.startswith("object/player/player") and name.endswith(".ini")
            and b"cloth=18507" in archive.read(member)
        ]
        ini_sha = IO["hash_bytes"](raw_ini)
        if (owners != [ROLE] or raw_ini.count(b"cloth=18507") != 8 or ROLE[:-3] + "cfg" in members
                or ini_sha != fixed_role["iniSha256"] or fixed_role["presentRecipeResources"] != PATHS):
            raise ValueError("The pinned INI or its actual cloth18507 paths have changed")
        raw_map = archive.read(members[NATIVE_MAP])
        map_sha = IO["hash_bytes"](raw_map)
        if map_sha != fixed_map["sourceSha256"]:
            raise ValueError("The map differs from the fixed adventure census")
        creature_counts = Counter(AUDIT["map_records"](raw_map, fixed_map["declaredBytes"]))
        selected = {key: value for key, value in creature_counts.items() if key[0] == 30040 or key[1] == 106}
        if selected != {(30040, 106, True): 1}:
            raise ValueError("Original map bytes do not independently identify one automaton boss")
    if client and ((client / ROLE).read_bytes() != raw_ini or (client / NATIVE_MAP).read_bytes() != raw_map
                   or (client / (ROLE[:-3] + "cfg")).exists() or any((client / name).exists() for name in PATHS)):
        raise ValueError("Client map, role, or cloth18507 path precedence differs from the fixed route")
    return {**expected, "clothId": 18507, "sourceMap": NATIVE_MAP, "sourceMapSha256": map_sha,
            "roleFile": ROLE, "roleFileSha256": ini_sha, "placementAudit": IO["evidence"](AUDIT_PATH),
            "fixedTimingMs": None}


def source_pair(base):
    fixed, _, stock_rows = PACKAGE["package"](STOCK)
    package, index, active_rows = PACKAGE["package"](base)

    def lookup(rows):
        return {row["path"].replace(chr(92), "/").casefold(): row for row in rows}

    original, active = lookup(stock_rows), lookup(active_rows)
    result = []
    for name in PATHS:
        entry = original[name]
        raw, compressed = IO["READER"].unpack_resource(fixed, entry)
        if (IO["hash_bytes"](raw) != RAW_SHA or active[name] != entry
                or IO["READER"].unpack_resource(package, entry) != (raw, compressed)):
            raise ValueError("The active cloth18507 layer differs from the fixed stock resource: " + name)
        slots, _ = CODEC["inspect_native"](raw, metadata_only=True)
        result.append((name, raw, compressed, entry, slots))
    return result, package, index


def art_cells(direction):
    master = HERE / f"{direction}-master.png"
    source = IO["load"](master.with_suffix(".png.generation.json"))
    for record in (source, source["prompt"], source["submission"], source["returnedMetadata"], *source["references"]):
        IO["checked"](record)
    if [reference["file"] for reference in source["references"]] != [OWN_REFERENCE, MOTION_REFERENCE]:
        raise ValueError("Each sheet requires the approved individual art and the registered animation reference")
    with Image.open(master) as image:
        if image.mode != "RGBA" or image.size != (1536, 1024):
            raise ValueError(f"Unexpected RGBA atlas canvas in {master.name}")
        for phase in range(6):
            x, y = (phase % 3) * 512, (phase // 3) * 512
            cel = image.crop((x, y, x + 512, y + 512))
            alpha = cel.getchannel("A")
            box = alpha.point(lambda value: 255 if value >= 56 else 0).getbbox()
            if phase in ALIAS_PHASES[direction]:
                if box:
                    raise ValueError(f"Atlas gutter reserved for the exact native alias has visible paint: {master.name}")
                continue
            if not box or min(box[0], box[1], 512 - box[2], 512 - box[3]) < 6:
                raise ValueError(f"Paint reaches a neighboring cel in {master.name}/{phase}")
            pose = cel.crop(box)
            pose.putalpha(alpha.crop(box).point(lambda value: value if value >= 20 else 0))
            yield phase, pose, (x + box[0], y + box[1], x + box[2], y + box[3]), master.name


def compare_relations(images):
    by_bytes = defaultdict(list)
    for index, image in enumerate(images):
        by_bytes[(image.size, image.tobytes())].append(index)
    aliases = [tuple(indices) for indices in by_bytes.values() if len(indices) > 1]
    mirrors = [
        (a, b) for a, image in enumerate(images) for b in range(a + 1, len(images))
        if image.size == images[b].size
        and image.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() == images[b].tobytes()
    ]
    expected_mirrors = sorted([*MIRRORS, *EXTRA_MIRRORS])
    if aliases != ALIASES or mirrors != expected_mirrors:
        raise ValueError(f"Six source aliases or six source mirror relationships changed: {aliases}; {mirrors}")


def require_connected(alpha, index):
    solid = alpha.point(lambda value: 255 if value >= 32 else 0)
    y, x = divmod(solid.tobytes().index(255), solid.width)
    ImageDraw.floodfill(solid, (x, y), 0)
    if solid.getbbox():
        raise ValueError(f"Detached paint in registered sprite {index}")


def export(raw, meta, check):
    specs = meta["frames"]
    if (meta["version"] != 65536 or meta["declaredCanvas"] != [120, 120] or meta["directions"] != 4
            or len(specs) != 24 or not meta["strictDeclaredStructureAccepted"] or meta["trailingByteLength"]
            or any(frame["empty"] or frame["pixelMode"] != 3 for frame in specs)):
        raise ValueError("The two paths require a 120 x 120 four-direction RGB565+alpha actor")
    originals = [CODEC["decode_native_frame"](raw, frame) for frame in specs]
    compare_relations(originals)
    painted, cues = {}, {}
    for group in (0, 1, 3):
        for phase, picture, box, master in art_cells(DIRECTIONS[group]):
            index = group * 6 + phase
            painted[index] = picture.convert("RGBa").resize(
                originals[index].size, Image.Resampling.LANCZOS
            ).convert("RGBA")
            cues[index] = {"sourceMaster": master, "sourceCropLTRB": box,
                           "resize": "premultiplied-alpha Lanczos downsample"}
    for origin, alias in ALIASES:
        if alias // 6 != 2:
            painted[alias] = painted[origin]
            cues[alias] = {**cues[origin], "exactAliasOf": origin}
    for origin, target in MIRRORS:
        painted[target] = painted[origin].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        cues[target] = {**cues[origin], "mirroredFrom": origin}
    for origin, alias in ALIASES:
        cues[alias]["exactAliasOf"] = origin

    encoded, _, decoded = CODEC["replace_frames"](raw, painted)
    compare_relations([image for _, image in decoded])
    board = Image.new("RGBA", (756, 504), "#384b42")
    labels = ImageDraw.Draw(board)
    frames, measurements = [], []
    pose_areas = defaultdict(list)
    cursor = 0
    for slot, image in decoded:
        index = slot["index"]
        direction = DIRECTIONS[index // 6]
        start = slot["pixelDataOffset"]
        original = originals[index]
        before = IO["coverage"](original.getchannel("A"))
        alpha = image.getchannel("A")
        after = IO["coverage"](alpha)
        edge, area = SHARED["measured"](before, after)
        if (raw[cursor:start] != encoded[cursor:start] or image.size != original.size
                or edge != 0 or area > STOCK_AREA_LIMIT[direction]):
            raise ValueError(f"Native extents, contact, or silhouette exceed the role-106 limit at slot {index}")
        require_connected(alpha, index)
        pose_areas[direction].append(after[1]["pixels"])
        cursor = start + slot["pixelByteLength"]
        export_frame = IO["persist_png"](HERE / "frames" / f"{index:02}.png", image, check)
        frames.append({"index": index, **export_frame})
        dx, dy = slot["frameOffset"]
        measurements.append({"index": index, "direction": direction.upper(),
                             "size": image.size, "offset": slot["frameOffset"], "alpha": after,
                             "worldAlphaBoxBottomExclusive": dy + after[1]["box"][3],
                             "maximumAlphaBoundError": edge, "maximumAlphaAreaDifference": area, **cues[index]})
        x, y = (index % 6) * 126, (index // 6) * 126
        board.alpha_composite(image, (x + 3 + dx, y + 3 + dy))
        labels.text((x + 4, y + 3), f"{index:02} {direction.upper()}", fill="#f8eace")
    if len(encoded) != len(raw) or cursor != len(raw):
        raise ValueError("The complete fixed actor container extent changed")
    area_spread = {direction: max(areas) / min(areas) - 1 for direction, areas in pose_areas.items()}
    if max(area_spread.values()) > STEP_AREA_LIMIT:
        raise ValueError(f"One or more walk poses visibly change silhouette weight: {area_spread}")
    image = IO["persist"](HERE / "wheel-heart-automaton.img", encoded, check)
    contact = IO["persist_png"](HERE / "native-contact.png", board.convert("RGB"), check)
    return image, frames, {"nativeContact": contact, "nativeFrames": measurements,
                           "maximumStockAlphaAreaDifferenceByDirection": STOCK_AREA_LIMIT,
                           "maximumSameDirectionAlphaAreaSpread": STEP_AREA_LIMIT,
                           "measuredSameDirectionAlphaAreaSpread": area_spread}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-data", type=Path, default=STOCK)
    parser.add_argument("--overlay", choices=("wheel-heart-fixture-v1", "wheel-heart-live-v1"),
                        default="wheel-heart-fixture-v1")
    parser.add_argument("--fixture", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-route", action="store_true")
    parser.add_argument("--verify-client", type=Path)
    options = parser.parse_args()
    route = binding(options.verify_client)
    records, package, index = source_pair(options.base_data)
    if options.verify_route:
        print(route)
        return
    output, frames, measurements = export(records[0][1], records[0][4], options.check)
    masters = []
    for direction in ("e", "n", "s"):
        path = HERE / f"{direction}-master.png"
        masters.append({**IO["evidence"](path), "generation": IO["evidence"](path.with_suffix(".png.generation.json"))})
    IO["persist_json"](HERE / "art-evidence.json", {"schemaVersion": 1, "binding": route,
        "masters": masters, "aliasPairs": ALIASES, "mirrorPairs": MIRRORS, **measurements}, options.check)
    outputs, sources = [], []
    for name, raw, compressed, entry, slots in records:
        selected = {"nativePath": name, "sourceSha256": IO["hash_bytes"](raw),
                    "sourcePacked": True, "sourceLoose": False}
        outputs.append({**selected, **output, "frames": frames})
        sources.append({**selected, "sourcePackageEntry": entry,
                        "sourceCompressedSha256": compressed, "metadata": slots})
    folder = HERE / options.overlay
    contract = {"schemaVersion": 1, "sourceArchiveSha256": AUDIT["ARCHIVE_SHA256"],
                "sourcePackage": {"sha256": IO["hash_bytes"](package)},
                "sourceIndex": {"sha256": IO["hash_bytes"](index)}, "items": sources}
    contract_ref = IO["persist_json"](folder / "source-contract.json", contract, options.check)
    manifest = folder / "manifest.json"
    IO["persist_json"](manifest, {"schemaVersion": 1,
        "purpose": "Original wheel-heart automaton role 106 standing and walking",
        "sourceContract": contract_ref, "items": outputs,
        "nativeRuntimeVerified": False, "userVisualAccepted": False}, options.check)
    if options.fixture:
        PACKAGE["UTIL"]["fixture"](options.base_data, manifest, contract, options.check)
    print("Wheel-heart automaton: two fixed packed paths, 48 nonempty draw positions, 18 distinct cels and six side mirrors.")


if __name__ == "__main__":
    main()
