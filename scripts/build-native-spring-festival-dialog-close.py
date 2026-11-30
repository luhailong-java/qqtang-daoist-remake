"""Adapt our Spring Festival close artwork to one native four-state UI slot."""

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "assets/native-client-ui/login-v1"
BATCH = ROOT / "assets/native-client-ui/spring-festival-dialog-v1"
CODEC = ROOT / "scripts/native-ui-format.py"
SLICE = ROOT / "scripts/prepare-jade-parchment-skin.py"
FONT = Path("C:/Windows/Fonts/msyhbd.ttc")
PAINTS = ROOT / "assets/ui/spring-festival-v3"
NATIVE_PATH = "object/ui/common/btn_close.img"
IMAGE_HASHES = {
    "scoreboard/team-red.png": "8503ad3d53758ae5ac716d1f640d7db3069726ea0f5c0a2d3f052d673eae0986",
    "forms/close.png": "92f8d8292f096e716ec8bc4e931224e671b38be517319a676dd562344700d575",
}
CODEC_SHA = "44c2643eb25b28daaaa4c0f914072bf249b8bf22c4161a5ee4e4c1d46d138508"
FONT_SHA = "4508821b3dffe01f0ef5e5326a3e60df705a44633858811f67b6982dce3f6ee6"
SOURCE_SHA = "f2142e5beb3fc9cae7562d7a3cefe6ae51e7ac6d3d529bc05652c296b3fb2c8d"
PREVIOUS_SHA = "eeeceb517f76268501ed97ec0e6d0e993f547c5a2e6380f5a6ca7e03b03c92bf"
STATES = ("normal", "alternate", "hover", "pressed")
HEIGHTS = (28, 29, 30, 29)
Y_OFFSETS = (2, 1, 0, 1)
BRIGHTNESS = (1.0, 0.75, 1.24, 0.82)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    path = path.resolve(strict=True)
    return {
        "file": path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
        "absolutePath": path.as_posix(),
        "sha256": sha(path.read_bytes()),
    }


def checked(entry):
    path = (ROOT / entry["file"]).resolve(strict=True)
    if not path.is_relative_to(ROOT) or sha(path.read_bytes()) != entry["sha256"]:
        raise ValueError(f"Source input differs from its recorded hash: {path}")
    return path


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, data, check):
    if not path.resolve().is_relative_to(BATCH):
        raise ValueError("Native close output is outside its asset component")
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Replay differs for {path.name}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path)


def save_json(path, data, check):
    return save(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode(), check)


def save_png(path, image, check):
    out = io.BytesIO()
    image.save(out, format="PNG")
    return save(path, out.getvalue(), check)


def independent_read(blob):
    if blob[:8] != b"QQF\x1aDIMG" or struct.unpack_from("<8I", blob, 8) != (65537, 24, 4, 1, 0, 0, 44, 30):
        raise ValueError("Unexpected four-frame close resource header")
    cursor = 40
    images = []
    headers = [blob[:cursor]]
    for height, dy in zip(HEIGHTS, Y_OFFSETS, strict=True):
        if struct.unpack_from("<Iii4I", blob, cursor) != (0, 0, dy, 8, 44, height, 176):
            raise ValueError("Unexpected close button frame geometry")
        headers.append(blob[cursor:cursor + 28])
        start = cursor + 28
        cursor = start + 44 * height * 4
        images.append(Image.frombytes("RGBA", (44, height), blob[start:cursor], "raw", "BGRA"))
    if cursor != len(blob):
        raise ValueError("Unparsed close button bytes")
    return images, b"".join(headers)


def shade(image, index):
    alpha = image.getchannel("A")
    out = image.convert("RGB")
    if index == 1:
        muted = ImageOps.colorize(ImageOps.grayscale(out), "#284339", "#b4ab91")
        out = Image.blend(muted, out, .14)
    out = ImageEnhance.Brightness(out).enhance(BRIGHTNESS[index])
    out.putalpha(alpha)
    return out


def render(plate, cross, nine_slice, font, index):
    canvas = Image.new("RGBA", (44, HEIGHTS[index]))
    center_y = 15 - Y_OFFSETS[index] + (index == 3)
    canvas.alpha_composite(shade(nine_slice(plate, (44, 24), (26, 108), (4, 5)), index), (0, center_y - 12))
    resized = cross.resize((12, 12), Image.Resampling.LANCZOS)
    canvas.alpha_composite(shade(resized, index), (4, center_y - 6))
    draw = ImageDraw.Draw(canvas)
    ink = "#eee1c7" if index == 1 else "#fff2ce"
    draw.text((17, center_y), "关闭", font=font, fill=ink, anchor="lm")
    if canvas.getchannel("A").getextrema() != (0, 255):
        raise ValueError("Button must contain genuine positive alpha and transparent canvas")
    return canvas


def make_contact(before, after):
    board = Image.new("RGBA", (680, 288), "#f3e5c7")
    draw = ImageDraw.Draw(board)
    font_small = ImageFont.load_default(size=13)
    for i, label in enumerate(STATES):
        x = 21 + i * 166
        draw.text((x, 10), label, font=font_small, fill="#204334")
        for y, scale, pieces in ((39, 3, after), (153, 3, before), (251, 1, after)):
            background = (32, 61, 51, 255) if y == 251 else (247, 236, 210, 255)
            tile = Image.new("RGBA", (46, 32), background)
            tile.alpha_composite(pieces[i], (1, 1 + Y_OFFSETS[i]))
            tile = tile.resize((tile.width * scale, tile.height * scale), Image.Resampling.NEAREST)
            board.alpha_composite(tile, (x, y))
    return board.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    if record(CODEC)["sha256"] != CODEC_SHA or record(FONT)["sha256"] != FONT_SHA:
        raise ValueError("Frozen native codec or font differs")
    codec = load(CODEC, "spring_close_native_format")
    nine_slice = load(SLICE, "spring_close_slice").nine_slice

    base_manifest = json.loads((BASE / "manifest.json").read_bytes())
    contract_file = checked(base_manifest["sourceContract"])
    contract = json.loads(contract_file.read_bytes())
    (previous,) = [row for row in base_manifest["items"] if row["nativePath"] == NATIVE_PATH]
    (origin,) = [row for row in contract["items"] if row["nativePath"] == NATIVE_PATH]
    if previous["sha256"] != PREVIOUS_SHA or previous["sourceSha256"] != SOURCE_SHA or previous["sourceLoose"] or not previous["sourcePacked"]:
        raise ValueError("Previous selected base UI definition differs")

    package = checked(contract["sourcePackage"]).read_bytes()
    source_index = checked(contract["sourceIndex"]).read_bytes()
    entries = codec.reader.parse_index(source_index, len(package))["entries"]
    (entry,) = [row for row in entries if row["path"].replace("\\", "/").casefold() == NATIVE_PATH.casefold()]
    if entry != origin["packedIndexEntry"]:
        raise ValueError("Original close slot index selection differs")
    original, _ = codec.reader.unpack_resource(package, entry)
    if sha(original) != SOURCE_SHA or origin["sourceSha256"] != SOURCE_SHA:
        raise ValueError("Original packed source hash differs")
    original_pixels, original_headers = independent_read(original)
    if sha(original_pixels[0].tobytes()) != origin["metadata"]["frames"][0]["decodedRgbaSha256"]:
        raise ValueError("Independently decoded source differs from its recorded first-frame hash")
    previous_pixels, previous_headers = independent_read(checked(previous).read_bytes())
    if original_headers != previous_headers:
        raise ValueError("Previous own art differs from the original native framing")
    prior_proofs = []
    for exported, decoded in zip(previous["frames"], previous_pixels, strict=True):
        path = checked(exported)
        with Image.open(path) as frame:
            if frame.convert("RGBA").tobytes() != decoded.tobytes():
                raise ValueError(f"Previously exported PNG differs from frame {exported['index']}")
        prior_proofs.append(record(path))

    inputs = {}
    for relative_path, digest in IMAGE_HASHES.items():
        path = checked({"file": (PAINTS / relative_path).relative_to(ROOT).as_posix(), "sha256": digest})
        with Image.open(path) as image:
            inputs[relative_path] = image.convert("RGBA")
    font = ImageFont.truetype(str(FONT), 12)
    artwork = {
        index: render(inputs["scoreboard/team-red.png"], inputs["forms/close.png"], nine_slice, font, index)
        for index in range(4)
    }
    native, _, previews = codec.replace_frames(original, artwork)
    independent_frames, headers = independent_read(native)
    if headers != original_headers or len(native) != len(original):
        raise ValueError("Replacement changed source container geometry")
    if len({sha(image.tobytes()) for image in independent_frames}) != 4:
        raise ValueError("The four close button frames should be visually distinguishable")

    frames = []
    for (frame, decoded), independent in zip(previews, independent_frames, strict=True):
        index = frame["index"]
        rgba = independent.tobytes()
        if rgba != decoded.tobytes() or rgba != artwork[index].tobytes():
            raise ValueError(f"Independent BGRA readback differs at frame {index}")
        png = save_png(BATCH / "decoded" / f"btn_close-{index:02d}.png", independent, args.check)
        frames.append({
            **png, **{key: frame[key] for key in ("index", "width", "height", "pixelMode", "frameOffset")},
            "decodedRgbaSha256": sha(rgba),
            "alphaExtrema": list(independent.getchannel("A").getextrema()),
        })

    output = save(BATCH / "patch" / NATIVE_PATH, native, args.check)
    contact = save_png(BATCH / "contacts/phase-proof.png", make_contact(previous_pixels, independent_frames), args.check)
    references = [
        {**record(PAINTS / "scoreboard/team-red.png"), "purpose": "暖金细边和春节朱砂横牌，按原生尺寸九切底板"},
        {**record(PAINTS / "forms/close.png"), "purpose": "春节朱砂圆印及米色交叉符号，缩为关闭提示"},
    ]
    reference_inputs = save_json(BATCH / "reference-inputs.json", {
        "schemaVersion": 1,
        "newImageModelCalls": 0,
        "font": {**record(FONT), "purpose": "原生窄字位绘制可辨的「关闭」"},
        "perOutputReferences": [
            {
                "output": new, "nativeOutput": output, "directPaintInputs": references,
                "comparisonOnly": {**old, "purpose": "核对旧自有同相按钮的文字和占位"},
            }
            for new, old in zip(frames, prior_proofs, strict=True)
        ],
        "upstreamImageInputRecords": [
            record(PAINTS / "scoreboard/submission-v1.json"),
            record(PAINTS / "forms/close-submission-v1.json"),
        ],
        "contact": {**contact, "members": {"topAndBottom": frames, "middle": prior_proofs}},
    }, args.check)
    proof = save_json(BATCH / "readback.json", {
        "schemaVersion": 1,
        "nativePath": NATIVE_PATH,
        "nonPixelHeaderBytesEqual": len(headers),
        "nonemptyFrames": len(frames),
        "exactIndividualBGRARoundTrips": True,
        "frameStateInterpretation": list(STATES),
        "frameStateBasis": "Original own close render's normal, alternate, hover and pressed visual mapping",
        "frames": frames,
        "nativeRuntimeVerified": False,
    }, args.check)
    source_contract = save_json(BATCH / "source-contract.json", {
        "schemaVersion": 1,
        "sourceArchiveSha256": contract["sourceArchiveSha256"],
        "sourcePackage": contract["sourcePackage"],
        "sourceIndex": contract["sourceIndex"],
        "inputSourceContracts": [record(contract_file)],
        "items": [{**origin, "sourcePacked": True, "sourceLoose": False}],
        "sourceProgramsExecuted": False,
    }, args.check)
    selection = {
        **output, "nativePath": NATIVE_PATH, "sourceSha256": SOURCE_SHA,
        "sourcePacked": True, "sourceLoose": False, "frames": frames,
        "purpose": "spring-festival-dialog-close", "caption": "关闭",
        "supersededFile": previous["file"], "supersededSha256": PREVIOUS_SHA,
        "nativeRuntimeVerified": False, "visualAccepted": False,
    }
    manifest = save_json(BATCH / "manifest.json", {
        "schemaVersion": 1, "scope": "Single original Spring Festival common dialog close button",
        "sourceContract": source_contract, "items": [selection], "referenceInputs": reference_inputs,
        "readback": proof, "builder": record(Path(__file__)), "newModelGeneration": False,
        "sourceArtCopiedToReplacement": False, "nativeRuntimeVerified": False,
        "visualAccepted": False, "fullGameArtComplete": False,
    }, args.check)
    print(json.dumps({"manifest": manifest, "resource": output["sha256"], "frames": len(frames), "check": args.check}))


if __name__ == "__main__":
    main()
