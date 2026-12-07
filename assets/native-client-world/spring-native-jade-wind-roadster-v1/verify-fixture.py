"""Rehearse the two exact loose equip paths in a stock-only, nonexecuting fixture."""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import runpy
import subprocess
import sys

from PIL import Image


HERE = Path(__file__).resolve().parent
ward = runpy.run_path(str(HERE / "prepare.py"))
root, manifest_path = ward["root"], ward["overlay"] / "manifest.json"
stock = ward["load"](ward["geometry"])
manifest = ward["load"](manifest_path)
source_contract = ward["load"](root / manifest["sourceContract"]["file"])
io = runpy.run_path(str(root / "scripts/install-native-ui.py"))
work = root / ".artifacts/online-art-20261206"
stub = b"Fixture marker, never execute."


def installer(client, *flags):
    answer = subprocess.run(
        [sys.executable, "-B", str(root / "scripts/install-native-ui.py"),
         "--client-root", str(client), "--manifest", str(manifest_path), *flags],
        capture_output=True, text=True, check=False,
    )
    if answer.returncode:
        raise ValueError(answer.stderr.strip() or answer.stdout.strip())
    return json.loads(answer.stdout.splitlines()[-1])


def decode(client):
    checked = []
    for item, source in zip(manifest["items"], source_contract["items"], strict=True):
        assert item["nativePath"] == source["nativePath"]
        target = client / item["nativePath"]
        actual = target.read_bytes()
        assert ward["digest"](actual) == item["sha256"]
        meta, _ = io["inspect_replacement"](item, source, actual)
        decoded = []
        for frame, recipe in zip(meta["frames"], item["frames"], strict=True):
            assert not frame["empty"] and frame["index"] == recipe["index"]
            art = io["decode_replacement_frame"](actual, frame)
            path = ward["motion"]["checked"](recipe)
            with Image.open(path) as png:
                assert (png.mode, png.size, png.tobytes()) == (art.mode, art.size, art.tobytes())
            decoded.append(recipe["sha256"])
        checked.append({"nativePath": item["nativePath"], "sha256": item["sha256"],
                        "frames": len(decoded), "positionHashes": decoded})
    return checked


def snapshot(directory):
    return {p.relative_to(directory).as_posix(): p.read_bytes()
            for p in directory.rglob("*") if p.is_file()}


def main():
    paths = ward["paths"]
    assert [r["nativePath"] for r in manifest["items"]] == paths
    with TemporaryDirectory(prefix="roadster-ear9-stock-fixture-", dir=work) as name:
        client = Path(name).resolve()
        assert client.is_relative_to(work.resolve())
        with ZipFile(ward["source"]) as archive:
            for path in [*paths, ward["layer"], "data/object.idx", "data/object.pkg"]:
                target = client / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(ward["archive_prefix"] + path))
        (client / "Client.exe").write_bytes(stub)
        ward["assert_loose"](client / "data/object.idx", client / "data/object.pkg")
        original = snapshot(client)
        assert all(ward["digest"](original[path]) == stock["sourceSha256"] for path in paths)
        opened = set()
        try:
            application = installer(client, "--apply")
            opened.update(paths)
            assert application["applied"] and application["verifiedFileCount"] == 2
            assert application["patchedLooseResources"] == 2 and application["patchedPackedResources"] == 0
            first = decode(client)
            again = installer(client, "--apply")
            assert again["alreadyInstalled"] is True and again["nativeResources"] == 2
            assert first == decode(client)
            applied = snapshot(client)
            assert set(applied) == set(original)
            assert {key for key in original if original[key] != applied[key]} == set(paths)
        finally:
            if opened:
                result = installer(client, "--restore")
                assert result["restoredFiles"] == 2
            assert snapshot(client) == original
        report = {
            "schemaVersion": 1, "verifiedOn": date.today().isoformat(),
            "scope": "Isolated stock fixture install/readback/repeat/restore",
            "manifest": ward["evidence"](manifest_path), "sourceContract": manifest["sourceContract"],
            "nativeResourcesReadBack": len(first), "nonemptyPositionsReadBack": sum(row["frames"] for row in first),
            "verifiedReadbacks": 2, "repeatApplyAlreadyInstalled": True, "restoredFiles": 2,
            "restoreVerified": True, "packedResources": 0, "stockPackageAndIndexUnchanged": True,
            "unrelatedFilesUnchanged": True, "fixtureExeIsNonexecutingStub": True, "sourceProgramsExecuted": False,
            "nativeRuntimeVerified": False, "resources": first,
        }
    ward["save_json"](ward["overlay"] / "fixture-receipt.json", report, False)
    print(json.dumps({key: report[key] for key in ("nativeResourcesReadBack", "nonemptyPositionsReadBack",
          "repeatApplyAlreadyInstalled", "restoredFiles", "restoreVerified", "nativeRuntimeVerified")}))


if __name__ == "__main__":
    main()
