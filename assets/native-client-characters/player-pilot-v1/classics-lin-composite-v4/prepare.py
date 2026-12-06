"""Assemble four owned standing views using Role15's exact DIMG windows."""

import argparse
from collections import defaultdict, deque
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CODEC = ROOT / "assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py"
io = runpy.run_path(str(CODEC))
NATIVE = io["NATIVE"]
SOURCE = HERE / "source-registration.json"
V2_STACK = HERE.parent / "classics-lin-wardrobe-v1/fixes-v2/stack-diagnostics/semantic-readback-v2.json"
APPROVED_FOUR = ROOT / "assets/characters/classics-independent-battle-v1/lin-chong"
FACES = ("right", "back", "left", "front")
Z_DIRECTIONS = ("right", "up", "left", "down")
SHARED = {
    "head": "object/head/head1_stand.img",
    "body": "object/body/body1_stand.img",
    "foot": "object/foot/foot2_stand.img",
}
PRIVATE = {
    "face": "object/face/face11501_stand.img",
    "cloth": "object/cloth/cloth11501_stand.img",
    "hair": "object/hair/hair11501_stand.img",
    "leg": "object/leg/leg11501_stand.img",
}
MOUTH = "object/mouth/mouth11501_stand.img"
GROUPS = {
    "face": "classics-lin-neck-collar-v3",
    "cloth": "classics-lin-neck-collar-v3",
    "hair": "classics-lin-hair-registration-v3",
    "leg": "classics-lin-private-boots-v1",
}
BINDING = {"hair": "11501", "face": "11501", "cloth": "11501", "leg": "11501",
           "head": "1", "body": "1", "foot": "2", "mouth": "11501"}
SRC_PREFIX = "QQTang-Local/runtime/client-patched/"
ROLE_MEMBER = SRC_PREFIX + "object/player/player15.ini"
Z_MEMBER = SRC_PREFIX + "object/player/player_z.ini"
ROLE_SHA = "6d9478a68a04751d15b7fe71111708618be5e76e243f3449c960f41a92b3ae9c"
Z_SHA = "17e6ba5775cadb8ae57cfb341587acefedbaefdb22b396b598036e5e97496276"
# Sample only the owned costume's two black-gold boots, above the already
# published private lower shoe trim. Each source stops at the owned sole.
FOOT_SAMPLES = (
    ("e", (99, 200, 158, 226)),
    ("n", (100, 201, 158, 226)),
    ("w", (97, 201, 154, 226)),
    ("s", (92, 201, 164, 225)),
)


def box(frame):
    x, y = frame["offset"]
    w, h = frame["size"]
    return x, y, x + w, y + h


def parse_ini(payload):
    config = ConfigParser(interpolation=None)
    config.read_string(payload.decode("gb18030"))
    return config


def capture():
    ref = ROOT / ".artifacts/reference-inputs"
    captured = io["capture"]([*SHARED.values(), *PRIVATE.values(), MOUTH])
    idx = (ref / "object.idx").read_bytes()
    package = (ref / "object.pkg").read_bytes()
    rows = NATIVE["reader"].parse_index(idx, len(package))["entries"]
    paths = {row["path"].replace("\\", "/").lower(): row for row in rows}
    ids = defaultdict(set)
    with ZipFile(ref / "QQTang-Local-v1.3.4.zip") as archive:
        role, z_raw = archive.read(ROLE_MEMBER), archive.read(Z_MEMBER)
        if io["digest"](role) != ROLE_SHA or io["digest"](z_raw) != Z_SHA:
            raise ValueError("Unexpected Role15 or layering source")
        source = parse_ini(role)
        if any(dict(source[action]) != BINDING for action in ("stand", "walk")):
            raise ValueError("Role15 resource binding changed")
        z = parse_ini(z_raw)["stand"]
        counts = {}
        legacy_files = {name.lower() for name in archive.namelist()}
        role_pattern = re.compile(re.escape(SRC_PREFIX) + r"object/player/player(\d+)\.ini", re.I)
        count = 0
        for name in archive.namelist():
            match = role_pattern.fullmatch(name)
            if not match:
                continue
            count += 1
            role_id = int(match.group(1))
            values = parse_ini(archive.read(name))
            for action in ("stand", "walk"):
                if not values.has_section(action):
                    continue
                for layer in (*SHARED, "mouth", "shose", "neck", "weapon"):
                    if layer in values[action]:
                        variant = values[action][layer]
                        ids[layer].add(int(variant))
                        if action == "stand":
                            counts.setdefault((layer, int(variant)), []).append(role_id)
        if count != 109:
            raise ValueError("The fixed member set changed")
        for layer in SHARED:
            candidate = f"object/{layer}/{layer}11501_stand.img"
            if candidate in paths or SRC_PREFIX.lower() + candidate in legacy_files:
                raise ValueError("Unexpected occupied private role bank")
    consumers = {layer: sorted(counts[(layer, int(BINDING[layer]))]) for layer in SHARED}
    if len(consumers["head"]) != 19 or len(consumers["body"]) != 19 or len(consumers["foot"]) != 9:
        raise ValueError("Stock shared consumer counts changed")
    banks = {layer: sorted(values) for layer, values in sorted(ids.items())}
    if banks["head"] != [1] or banks["foot"] != [1, 2] or 11501 in banks["body"]:
        raise ValueError("Shared bank presence changed")

    foot_raw, _ = NATIVE["reader"].unpack_resource(package, paths[SHARED["foot"]])
    foot_meta, _ = NATIVE["inspect_native"](foot_raw, metadata_only=True)
    uncovered = []
    for frame, private in zip(foot_meta["frames"], captured["resources"][PRIVATE["leg"]]["frames"], strict=True):
        skin = NATIVE["decode_native_frame"](foot_raw, frame).getchannel("A")
        x, y = frame["frameOffset"]
        left, top, right, bottom = box(private)
        uncovered.append(sum(a > 0 and not (left <= x + i % skin.width < right and top <= y + i // skin.width < bottom)
                             for i, a in enumerate(skin.tobytes())))
    if uncovered != [5, 62, 5, 62]:
        raise ValueError("Visible stock foot area outside the private layer changed")

    return {
        "schemaVersion": 1,
        "archiveRoleIni": {"member": ROLE_MEMBER, "sha256": ROLE_SHA, "standAndWalk": BINDING},
        "archiveLayerIni": {"member": Z_MEMBER, "sha256": Z_SHA,
                            "stand": {facing: {layer: int(z[f"{layer}_z_{ref}"])
                                               for layer in (*SHARED, *PRIVATE, "mouth")}
                                      for facing, ref in zip(FACES, Z_DIRECTIONS, strict=True)}},
        "sourcePackageSha256": captured["sourcePackageSha256"], "sourceIndexSha256": captured["sourceIndexSha256"],
        "standWindows": captured["resources"],
        "inspectedPlayerIniCount": count,
        "stockStandWalkBankIds": banks,
        "sharedStandingConsumers": consumers,
        "stockRole15PersonalHeadBodyFootBankPresent": False,
        "stockSharedFootNonzeroAlphaOutsideRolePrivateLeg": uncovered,
    }


def checked_file(ref):
    path = (ROOT / ref["file"]).resolve(strict=True)
    if not path.is_relative_to(ROOT) or io["digest"](path.read_bytes()) != ref["sha256"]:
        raise ValueError(f"Input differs: {ref['file']}")
    return path


def load_private():
    images, provenance = {}, {}
    for layer, directory in GROUPS.items():
        plan = HERE.parent / directory / "manifest.json"
        document = io["read"](plan)
        if layer == "leg":
            entry = document
            native = checked_file(entry["container"])
        else:
            entry, = [item for item in document["items"] if item["nativePath"] == PRIVATE[layer]]
            native = checked_file(entry)
        files = [checked_file(item) for item in entry["frames"]]
        if entry["nativePath"] != PRIVATE[layer] or len(set(files)) != 4:
            raise ValueError("Private phase binding differs")
        images[layer] = (native, files, entry["sourceSha256"])
        provenance[layer] = {"manifest": io["record"](plan), "native": io["record"](native),
                             "frames": [io["record"](path) for path in files]}
    return images, provenance


def decode_private(native, files, source, expected):
    raw = native.read_bytes()
    meta, _ = NATIVE["inspect_native"](raw, metadata_only=True)
    frames = io["frame_data"](meta)
    if (source != expected["sourceSha256"] or meta["declaredCanvas"] != [100, 100]
            or meta["directions"] != 4 or meta["frameCount"] != 4
            or io["framing"](raw, frames) != expected["framing"]):
        raise ValueError(f"Private registration differs: {native}")
    output = []
    for frame, filename in zip(frames, files, strict=True):
        decoded = NATIVE["decode_native_frame"](raw, frame)
        artwork = io["load_image"](filename)
        if decoded.size != artwork.size or decoded.tobytes() != artwork.tobytes():
            raise ValueError(f"Private frame bytes differ: {filename}")
        output.append(decoded)
    return output


def own_base(stack, reference):
    images = {layer: {} for layer in SHARED}
    samples = []
    for i, (member, (facing, crop)) in enumerate(zip(stack["members"], FOOT_SAMPLES, strict=True)):
        source_paths = {item["layer"]: item for item in member["layers"]}
        if member["frameIndex"] != i:
            raise ValueError("Owned stand facing order differs")
        evidence = {}
        for layer in ("head", "body"):
            item = source_paths[layer]
            image = io["load_image"](checked_file(item))
            geometry = reference["standWindows"][SHARED[layer]]["frames"][i]
            coords = box(geometry)
            if image.size != (100, 100):
                raise ValueError("Expected an actor100 input")
            bounds = io["alpha"](image, 8)["bounds"]
            l, t, r, b = coords
            if bounds is None or not (l <= bounds[0] < bounds[2] <= r and t <= bounds[1] < bounds[3] <= b):
                raise ValueError(f"Native framing clips the owned {layer} layer")
            images[layer][i] = image.crop(coords)
            evidence[layer] = {"art": {k: item[k] for k in ("file", "sha256")}, "actorWindow": coords}
            if layer == "body" and facing == "w":
                # The west coat hem stops above the shared foot window. Extend just the
                # two opaque hem rows within the existing body window to join the boot.
                hem_top, source_bottom, target_bottom = 70, 72, 74
                hem = image.crop((l, hem_top, r, source_bottom)).convert("RGBa")
                extension = hem.resize((r - l, target_bottom - hem_top), Image.Resampling.BILINEAR).convert("RGBA")
                images[layer][i].paste(extension, (0, hem_top - t))
                evidence[layer]["hemRows"] = {"sourceY": [hem_top, source_bottom], "actorY": [hem_top, target_bottom]}
        full_art = APPROVED_FOUR / f"{facing}.png"
        image = io["load_image"](full_art)
        if image.size != (256, 256):
            raise ValueError("Unexpected full Lin Chong art canvas")
        geometry = reference["standWindows"][SHARED["foot"]]["frames"][i]
        foot = image.crop(crop).resize(tuple(geometry["size"]), Image.Resampling.LANCZOS)
        if io["alpha"](foot, 64)["visiblePixels"] < 31:
            raise ValueError("Black-gold boot detail became unreadable at native scale")
        images["foot"][i] = foot
        evidence["foot"] = {"art": io["record"](full_art), "ownedCropLTRB": crop, "actorWindow": box(geometry)}
        samples.append(evidence)
    return images, samples


def alpha_contact(image, rows, x_bounds, alpha=128):
    channel = image.getchannel("A")
    first, last = rows
    left, right = x_bounds
    visited = {(x, first) for x in range(left, right) if channel.getpixel((x, first)) >= alpha}
    queue = deque(visited)
    while queue:
        x, y = queue.popleft()
        if y == last:
            return True
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            u, v = p
            if left <= u < right and first <= v <= last and p not in visited and channel.getpixel(p) >= alpha:
                visited.add(p)
                queue.append(p)
    return False


def review_sheet(art):
    width, height = 224, 270
    sheet = Image.new("RGBA", (4 * width, height), "#e9e0d0")
    labels = ImageDraw.Draw(sheet)
    for i, (direction, character) in enumerate(zip(FACES, art, strict=True)):
        left = i * width
        labels.text((left + 10, 10), direction.capitalize(), fill="#2f5148")
        labels.text((left + 8, 241), "1x", fill="#2f5148")
        labels.text((left + 54, 241), "3x", fill="#2f5148")
        # All views share this fixed actor window; the atlas never tight-trims a direction.
        crop = character.crop((25, 20, 75, 83))
        sheet.alpha_composite(crop, (left + 4, 141))
        enlarged = crop.resize((crop.width * 3, crop.height * 3), Image.Resampling.NEAREST)
        sheet.alpha_composite(enlarged, (left + 57, 38))
    return sheet


def export(check):
    reference = io["read"](SOURCE)
    window = reference["standWindows"]
    private, private_evidence = load_private()
    input_base, samples = own_base(io["read"](V2_STACK), reference)
    companions, decoded = [], {}
    for layer, old_path in SHARED.items():
        native, decoded[layer] = io["encode"](window[old_path], input_base[layer])
        output = HERE / "unbound" / layer
        companions.append({
            "layer": layer, "frameTemplateOnly": old_path, "nativePath": None,
            "native": io["write"](output / f"lin-role15-{layer}-stand.img", native, check),
            "frames": [io["png_write"](output / f"native-{i:02d}.png", picture, check)
                       for i, picture in enumerate(decoded[layer])],
        })
    for layer, (native, files, stock_sha) in private.items():
        decoded[layer] = decode_private(native, files, stock_sha, window[PRIVATE[layer]])
    combined, checks = [], []
    for i, face in enumerate(FACES):
        z = reference["archiveLayerIni"]["stand"][face]
        ordered = sorted(decoded, key=z.__getitem__)
        image = Image.new("RGBA", (100, 100))
        for layer in ordered:
            mapped_to = (SHARED | PRIVATE)[layer]
            offset = tuple(window[mapped_to]["frames"][i]["offset"])
            image.alpha_composite(decoded[layer][i], offset)
        sleeve_contact = alpha_contact(image, (56, 65), (44, 56))
        lower_contact = alpha_contact(image, (69, 80), (41, 60))
        if not sleeve_contact or not lower_contact:
            raise ValueError(f"Owned body contact missing at {face}: collar={sleeve_contact}, boots={lower_contact}")
        combined.append(image)
        checks.append({"direction": face, "ascendingSourceZOrder": ordered,
                       "alpha128FaceToClothConnected": sleeve_contact, "alpha128BodyToSoleConnected": lower_contact,
                       "actorAlpha8Bounds": io["alpha"](image, 8)["bounds"],
                       "art": io["png_write"](HERE / f"actor100-{face}.png", image, check)})
    if len({row["art"]["sha256"] for row in checks}) != 4:
        raise ValueError("Expected four distinct owned standing views")
    io["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1, "roleId": 15,
        "scope": "Owned four-direction static actor composite and unbound shared-window art",
        "sourceRegistration": io["record"](SOURCE),
        "ownedV2Registry": io["record"](V2_STACK), "ownedSourceSamples": samples, "ownedPrivateSources": private_evidence,
        "unboundResources": companions,
        "reviewFrames": checks, "review": io["png_write"](HERE / "stand-native-review.png", review_sheet(combined), check),
        "previewOmitsStockGlassesAndHasNoAssignedSpearLayer": True,
        "actualRoleBindingChanged": False, "gameplayArtComplete": False, "nativeRuntimeVerified": False,
        "nativeInstallationReady": False,
    }, check)
    print("Four owned standing actor views, 12 companion frames, exact windows and body continuity verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", "--capture-source", dest="verify_source", action="store_true")
    options = parser.parse_args()
    if options.verify_source:
        io["json_write"](SOURCE, capture(), options.check)
    export(options.check)
