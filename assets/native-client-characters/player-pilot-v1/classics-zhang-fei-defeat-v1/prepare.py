"""Build three exclusive Role16 defeat aliases from two original painted poses."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
VICTORY_SCRIPT = HERE.parent / "classics-zhang-fei-victory-v1/prepare.py"
TOOLS = runpy.run_path(str(VICTORY_SCRIPT))
IO = TOOLS["IO"]
ART_REF = TOOLS["ART_REF"]
MASTER_SHA = "544ac3ffac61c0840967a43d6eef287afb3d3eeca165b5b5a23badfd37361059"
ACTIONS = ("die", "cry", "lose")
PATHS = tuple(f"object/cloth/cloth11601_{action}.img" for action in ACTIONS)
GRAY_PATHS = tuple(f"object/cloth/cloth11601_{action}_m.img" for action in ACTIONS)
ART_CROPS = ((0, 0, 960, 819), (960, 0, 1920, 819))
TORSOS = (.78, .55)
PHASES = (0, 1, 0, 1)


def export(check):
    source_path = HERE / "source-geometry.json"
    geometry = IO["read"](source_path)["resources"]
    source = geometry[PATHS[0]]
    windows = source["frames"]
    for paths in (PATHS, GRAY_PATHS):
        if len({geometry[path]["sourceSha256"] for path in paths}) != 1:
            raise ValueError("These are no longer exact Role16 source aliases")
    pinned_hashes = [f["payloadSha256"] for f in windows]
    if ((source["directionCount"], source["frameCount"]) != (1, 4) or
            len(set(pinned_hashes)) != 2 or pinned_hashes[:2] != pinned_hashes[2:]):
        raise ValueError("Unexpected Role16 defeat frame geometry or two-pose timing")
    master_path = HERE / "master.png"
    master = IO["load_image"](master_path)
    if master.size != (1920, 819) or IO["digest"](master_path.read_bytes()) != MASTER_SHA:
        raise ValueError("Expected the original two-pose Zhang Fei defeat atlas")
    poses = [TOOLS["fit_pose"](master, crop, windows[i]["size"], TORSOS[i]) for i, crop in enumerate(ART_CROPS)]
    native, decoded = IO["encode"](source, {i: poses[phase][0] for i, phase in enumerate(PHASES)})
    hashes = [IO["digest"](picture.tobytes()) for picture in decoded]
    if len(set(hashes)) != 2 or hashes[:2] != hashes[2:]:
        raise ValueError("Native encoding lost or duplicated a defeat pose")
    rasters = [IO["png_write"](HERE / "frames" / f"pose-{i:02d}.png", decoded[i], check) for i in (0, 1)]
    frames = []
    for i, (picture, window, phase) in enumerate(zip(decoded, windows, PHASES, strict=True)):
        if window["size"][1] + window["offset"][1] != 81:
            raise ValueError("Defeat pose changed the original y81 sole position")
        frames.append({**rasters[phase], "index": i, "size": window["size"], "offset": window["offset"],
                       "sourcePhase": phase, "actorBottomY": 81, "masterCell": ART_CROPS[phase],
                       "cellCropLTRB": poses[phase][1], "torsoWidth": TORSOS[phase],
                       "alpha": TOOLS["measured_fit"](picture, window)})
    file = IO["write"](HERE / "zhang-fei-role16-defeat.img", native, check)
    sheet = TOOLS["preview"](decoded, windows, ("Squeeze", "Pout"))
    IO["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1, "roleId": 16, "scope": "Original Zhang Fei default defeat, cry and loss art",
        "sourceGeometry": IO["record"](source_path), "master": IO["record"](master_path),
        "characterStyleReference": IO["record"](ART_REF), "normalizationCode": IO["record"](VICTORY_SCRIPT),
        "prompt": IO["record"](HERE / "prompt-v1.txt"), "generation": IO["record"](HERE / "master.png.generation.json"),
        "review": IO["png_write"](HERE / "native-review.png", sheet, check),
        "items": [{**file, "nativePath": path, "sourceSha256": source["sourceSha256"], "directionCount": 1,
                   "declaredCanvas": [100, 100], "frameCount": 4, "frames": frames} for path in PATHS],
        "unconfirmedGrayVariantPaths": GRAY_PATHS, "nativeRuntimeVerified": False,
    }, check)
    print("Role16 defeat verified: three exclusive packed paths, four native positions and two original poses.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    options = parser.parse_args()
    if options.verify_source:
        IO["json_write"](HERE / "source-geometry.json", TOOLS["capture"](ACTIONS), options.check)
    export(options.check)
