"""Build Role15's original victory jump in the pinned native frame windows."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CODEC = ROOT / "assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py"
IO = runpy.run_path(str(CODEC))
NATIVE_PATH = "object/cloth/cloth11501_win.img"
COMPANION_PATH = "object/cloth/cloth11501_win_m.img"
ROLE_FILE = "QQTang-Local/runtime/client-patched/object/player/player15.ini"
ROLE_SHA = "6d9478a68a04751d15b7fe71111708618be5e76e243f3449c960f41a92b3ae9c"
ART_REF = ROOT / "assets/characters/classics-independent-battle-v1/lin-chong/s.png"
MASTER_SHA = "562f0e27ec23f1351878705bde9ff8a14491470f720ebbd611677893a0ad54c7"
POSE_CELLS = (0, 1, 2, 1, 3, 4)
POSE_NAMES = ("ready", "crouch", "apex", "crouch", "landing", "settle")
# Keep the same profile for every frame. The high-resolution model uses a
# longer torso than the native character. Narrow below the face while fitting
# the head and pose to the original frame windows.
WIDTH_PROFILE = ((0., 1.), (.47, 1.), (.60, .55), (.82, .55), (.97, .58), (1., .58))


def capture_source():
    inputs = ROOT / ".artifacts/reference-inputs"
    with ZipFile(inputs / "QQTang-Local-v1.3.4.zip") as archive:
        data = archive.read(ROLE_FILE)
        if IO["digest"](data) != ROLE_SHA:
            raise ValueError("Role15 archive registration has changed")
        roles = ConfigParser(interpolation=None)
        roles.read_string(data.decode("gb18030"))
        if dict(roles["win"]) != {"cloth": "11501"}:
            raise ValueError("Unexpected Role15 victory layer")
    captured = IO["capture"]([NATIVE_PATH, COMPANION_PATH])
    return {"roleIni": {"archiveMember": ROLE_FILE, "sha256": ROLE_SHA, "win": {"cloth": "11501"}}, **captured}


def width_factor(y):
    for (start, previous), (end, next_value) in zip(WIDTH_PROFILE, WIDTH_PROFILE[1:]):
        if y <= end:
            return previous + (y - start) * (next_value - previous) / (end - start)
    return WIDTH_PROFILE[-1][1]


def coverage_box(picture, alpha_threshold):
    return picture.getchannel(picture.mode[-1]).point(lambda alpha: 255 if alpha >= alpha_threshold else 0).getbbox()


def normalize(pose, size):
    bounds = coverage_box(pose, 8)
    if bounds is None or not (2 <= bounds[0] < bounds[2] <= pose.width - 2 and
                              2 <= bounds[1] < bounds[3] <= pose.height - 2):
        raise ValueError("A pose is absent or touches its master atlas cell edge")
    width, height = size
    large_width, large_height = width * 5, height * 5
    fitted = pose.crop(bounds).convert("RGBa").resize((large_width, large_height), Image.Resampling.LANCZOS)
    shaped = Image.new("RGBa", fitted.size)
    for y in range(large_height):
        row_width = round(large_width * width_factor(y / (large_height - 1)))
        row = fitted.crop((0, y, large_width, y + 1)).resize((row_width, 1), Image.Resampling.LANCZOS)
        shaped.paste(row, ((large_width - row_width) // 2, y))
    result = shaped.crop(coverage_box(shaped, 8)).resize((width, height), Image.Resampling.LANCZOS).convert("RGBA")
    result.putalpha(result.getchannel("A").point(lambda alpha: alpha if alpha >= 24 else 0))
    cleaned = Image.new("RGBA", result.size)
    cleaned.alpha_composite(result)
    return cleaned, bounds


def aliases(hashes):
    first_position = {}
    return [first_position.setdefault(digest, i) for i, digest in enumerate(hashes)]


def preview(frames, geometry):
    sheet = Image.new("RGBA", (6 * 156, 370), "#213b37")
    paint = ImageDraw.Draw(sheet)
    for i, (frame, window) in enumerate(zip(frames, geometry, strict=True)):
        x = i * 156
        paint.text((x + 7, 12), f"{i:02d}  {POSE_NAMES[i]}", fill="#eee0bf")
        actor = Image.new("RGBA", (100, 100))
        actor.alpha_composite(frame, tuple(window["offset"]))
        sheet.alpha_composite(actor, (x + 28, 12))
        enlarged = actor.crop((25, 5, 75, 95)).resize((150, 270), Image.Resampling.NEAREST)
        sheet.alpha_composite(enlarged, (x + 3, 100))
    return sheet


def export(check):
    source_snapshot = HERE / "source-geometry.json"
    snapshot = IO["read"](source_snapshot)
    geometry = snapshot["resources"][NATIVE_PATH]
    if geometry["directionCount"] != 1 or geometry["frameCount"] != 6:
        raise ValueError("Expected six positions in the single Role15 victory sequence")
    source = geometry["frames"]
    inherited_aliases = aliases([item["payloadSha256"] for item in source])
    if inherited_aliases != [0, 1, 2, 1, 4, 5]:
        raise ValueError("Unexpected source victory repeat positions")
    master_path = HERE / "master.png"
    master = IO["load_image"](master_path)
    master_ref = IO["record"](master_path)
    if master.size != (1536, 1024) or master_ref["sha256"] != MASTER_SHA:
        raise ValueError("Expected the specific authored RGBA atlas")
    cells = [master.crop((i % 3 * 512, i // 3 * 512, (i % 3 + 1) * 512, (i // 3 + 1) * 512)) for i in range(6)]
    if coverage_box(cells[5], 8) is not None:
        raise ValueError("The unused grid cell unexpectedly has art")
    illustrations = dict()
    tiles = []
    for i, (frame, cell) in enumerate(zip(source, POSE_CELLS, strict=True)):
        illustrations[i], bounds = normalize(cells[cell], frame["size"])
        tiles.append({"masterCell": cell, "cellCropLTRB": bounds})
    encoded, readback = IO["encode"](geometry, illustrations)
    if aliases([IO["digest"](picture.tobytes()) for picture in readback]) != inherited_aliases:
        raise ValueError("Victory alias or unique frames were lost in encoding")
    frame_evidence = []
    for i, (picture, frame, tile) in enumerate(zip(readback, source, tiles, strict=True)):
        measure = IO["measure"](picture)
        for threshold, actual in measure.items():
            expected = frame["alpha"][threshold]
            if (actual["bounds"] is None or max(abs(a - b) for a, b in zip(actual["bounds"], expected["bounds"])) > 1
                    or abs(actual["visiblePixels"] - expected["visiblePixels"]) / expected["visiblePixels"] > .08):
                raise ValueError(f"Phase {i} alpha{threshold} no longer fits the native silhouette: {actual}")
        absolute_bottom = frame["offset"][1] + frame["size"][1]
        if absolute_bottom != (69 if i == 2 else 78):
            raise ValueError(f"Unexpected relative jump height at phase {i}")
        frame_evidence.append({**IO["png_write"](HERE / "frames" / f"frame-{i:03d}.png", picture, check),
                               "index": i, "phase": POSE_NAMES[i], "repeatsPosition": inherited_aliases[i],
                               "size": frame["size"], "offset": frame["offset"], "actorBottomY": absolute_bottom,
                               "alpha": measure, **tile})
    native = IO["write"](HERE / "cloth11501_win.img", encoded, check)
    IO["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1,
        "roleId": 15,
        "scope": "Original Role15 victory jump, default cloth render layer",
        "master": master_ref,
        "prompt": IO["record"](HERE / "prompt-v1.txt"),
        "generation": IO["record"](HERE / "master.png.generation.json"),
        "characterStyleReference": IO["record"](ART_REF),
        "sourceGeometry": IO["record"](source_snapshot),
        "widthProfileByNormalizedY": WIDTH_PROFILE,
        "review": IO["png_write"](HERE / "native-review.png", preview(readback, source), check),
        "items": [{**native, "nativePath": NATIVE_PATH, "sourceSha256": geometry["sourceSha256"],
                   "declaredCanvas": [100, 100], "directionCount": 1, "frameCount": 6, "frames": frame_evidence}],
        "grayVariant": {"nativePath": COMPANION_PATH, "loadSemanticsVerified": False},
        "nativeRuntimeVerified": False,
    }, check)
    print("Role15 victory verified: one direction, six native windows, five poses, a nine-pixel jump and exact repeats.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    options = parser.parse_args()
    if options.verify_source:
        IO["json_write"](HERE / "source-geometry.json", capture_source(), options.check)
    export(options.check)
