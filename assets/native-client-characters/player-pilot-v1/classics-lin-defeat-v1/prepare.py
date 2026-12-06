"""Render Role15's original defeat animation for three identical native resources."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IO = runpy.run_path(str(ROOT / "assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py"))
ACTIONS = ("die", "cry", "lose")
PATHS = tuple(f"object/cloth/cloth11501_{action}.img" for action in ACTIONS)
GRAY_PATHS = tuple(f"object/cloth/cloth11501_{action}_m.img" for action in ACTIONS)
ROLE_MEMBER = "QQTang-Local/runtime/client-patched/object/player/player15.ini"
ROLE_SHA = "6d9478a68a04751d15b7fe71111708618be5e76e243f3449c960f41a92b3ae9c"
ART_REF = ROOT / "assets/characters/classics-independent-battle-v1/lin-chong/s.png"
MASTER_SHA = "1393670c19d588f5b4ba8bee304b500dc68e2e686beb853d08aaf6bd04443cdb"
PHASES = (0, 1, 0, 1)
WIDTH_PROFILE = ((0, .68), (.12, .70), (.21, .58), (.54, .58), (.64, .70),
                 (.74, .91), (.83, 1), (.89, .97), (.98, .82), (1, .82))


def capture():
    with ZipFile(ROOT / ".artifacts/reference-inputs/QQTang-Local-v1.3.4.zip") as archive:
        config = archive.read(ROLE_MEMBER)
    if IO["digest"](config) != ROLE_SHA:
        raise ValueError("Role15 archive registration differs")
    actions = ConfigParser(interpolation=None)
    actions.read_string(config.decode("gb18030"))
    binding = {action: dict(actions[action]) for action in ACTIONS}
    if any(entry != {"cloth": "11501"} for entry in binding.values()):
        raise ValueError("Expected the same standalone cloth binding for each action")
    return {"roleIni": {"archiveMember": ROLE_MEMBER, "sha256": ROLE_SHA, "sectionBindings": binding},
            **IO["capture"]([*PATHS, *GRAY_PATHS])}


def coverage_box(picture):
    alpha = picture.getchannel(picture.mode[-1])
    return alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()


def width_factor(y):
    for (start, initial), (end, final) in zip(WIDTH_PROFILE, WIDTH_PROFILE[1:]):
        if y <= end:
            return initial + (y - start) * (final - initial) / (end - start)
    return WIDTH_PROFILE[-1][1]


def fit_pose(pose, size):
    bounds = coverage_box(pose)
    if bounds is None or not (2 <= bounds[0] < bounds[2] <= pose.width - 2 and
                              2 <= bounds[1] < bounds[3] <= pose.height - 2):
        raise ValueError("Defeat pose is cropped by its generated cell")
    width, height = size
    wide, tall = width * 5, height * 5
    large = pose.crop(bounds).convert("RGBa").resize((wide, tall), Image.Resampling.LANCZOS)
    shaped = Image.new("RGBa", large.size)
    # Keep the head compact and let the coat flare as Lin bends his knees.
    for y in range(tall):
        span = round(width_factor(y / (tall - 1)) * wide)
        row = large.crop((0, y, wide, y + 1)).resize((span, 1), Image.Resampling.LANCZOS)
        shaped.paste(row, ((wide - span) // 2, y))
    picture = shaped.crop(coverage_box(shaped)).resize(tuple(size), Image.Resampling.LANCZOS).convert("RGBA")
    picture.putalpha(picture.getchannel("A").point(lambda alpha: alpha if alpha >= 24 else 0))
    clean = Image.new("RGBA", picture.size)
    clean.alpha_composite(picture)
    return clean, bounds


def preview(frames, shapes):
    board = Image.new("RGBA", (400, 320), "#213b37")
    labels = ImageDraw.Draw(board)
    for i, (frame, shape) in enumerate(zip(frames[:2], shapes[:2], strict=True)):
        x = i * 200
        labels.text((x + 9, 10), ("1  Squeeze", "2  Wobble")[i], fill="#eee0bf")
        actor = Image.new("RGBA", (100, 100))
        actor.alpha_composite(frame, tuple(shape["offset"]))
        board.alpha_composite(actor, (x + 50, 18))
        large = actor.crop((16, 23, 84, 87)).resize((190, 180), Image.Resampling.NEAREST)
        board.alpha_composite(large, (x + 5, 126))
    return board


def export(check):
    source = HERE / "source-geometry.json"
    records = IO["read"](source)["resources"]
    role = records[PATHS[0]]
    for paths in (PATHS, GRAY_PATHS):
        if len({records[path]["sourceSha256"] for path in paths}) != 1:
            raise ValueError("Source defeat resources are no longer exact aliases")
    geometry = role["frames"]
    old_hashes = [frame["payloadSha256"] for frame in geometry]
    if (role["frameCount"] != 4 or role["directionCount"] != 1 or
            len(set(old_hashes)) != 2 or old_hashes[:2] != old_hashes[2:]):
        raise ValueError("A native defeat action has different timing or repeats")
    for first, second in zip(geometry[:2], geometry[2:], strict=True):
        if any(first[key] != second[key] for key in ("size", "offset", "pixelMode")):
            raise ValueError("Repeated defeat phase disagrees on geometry")
    path = HERE / "master.png"
    master = IO["load_image"](path)
    if master.size != (1774, 887) or IO["digest"](path.read_bytes()) != MASTER_SHA:
        raise ValueError("Expected the original two-pose atlas")
    fitted = [fit_pose(master.crop((i * 887, 0, (i + 1) * 887, 887)), geometry[i]["size"]) for i in range(2)]
    encoded, readback = IO["encode"](role, {i: fitted[phase][0] for i, phase in enumerate(PHASES)})
    hashes = [IO["digest"](image.tobytes()) for image in readback]
    if len(set(hashes)) != 2 or hashes[:2] != hashes[2:]:
        raise ValueError("Defeat pose distinctions or aliases changed")
    files = [IO["png_write"](HERE / "frames" / f"pose-{frame:02d}.png", readback[frame], check) for frame in range(2)]
    frames = []
    for i, (picture, expected, phase) in enumerate(zip(readback, geometry, PHASES, strict=True)):
        actual = IO["measure"](picture)
        if expected["size"][1] + expected["offset"][1] != 82:
            raise ValueError("Defeat frame sole stopped lining up with the pinned baseline")
        for threshold, measure in actual.items():
            target = expected["alpha"][threshold]
            if (measure["bounds"] != target["bounds"] or
                    abs(measure["visiblePixels"] - target["visiblePixels"]) / target["visiblePixels"] > .04):
                raise ValueError(f"Defeat frame {i} changed native coverage at alpha {threshold}")
        frames.append({**files[phase], "index": i, "sourcePhase": phase, "size": expected["size"],
                       "offset": expected["offset"], "alpha": actual,
                       "masterCellCropLTRB": fitted[phase][1]})
    art = IO["write"](HERE / "lin-role15-defeat.img", encoded, check)
    IO["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1, "roleId": 15, "scope": "Original Role15 default defeat, cry and loss art",
        "sourceGeometry": IO["record"](source), "master": IO["record"](path),
        "generation": IO["record"](HERE / "master.png.generation.json"), "prompt": IO["record"](HERE / "prompt-v1.txt"),
        "characterStyleReference": IO["record"](ART_REF),
        "review": IO["png_write"](HERE / "native-review.png", preview(readback, geometry), check),
        "widthProfileByNormalizedY": WIDTH_PROFILE,
        "items": [{**art, "nativePath": path, "sourceSha256": role["sourceSha256"],
                   "declaredCanvas": [100, 100], "directionCount": 1, "frameCount": 4, "frames": frames}
                  for path in PATHS],
        "unconfirmedGrayVariantPaths": GRAY_PATHS, "nativeRuntimeVerified": False,
    }, check)
    print("Role15 defeat verified: three packed aliases, four positions, two original poses and exact native baselines.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    options = parser.parse_args()
    if options.verify_source:
        IO["json_write"](HERE / "source-geometry.json", capture(), options.check)
    export(options.check)
