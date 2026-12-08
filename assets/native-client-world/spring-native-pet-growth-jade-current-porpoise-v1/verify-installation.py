"""Exercise the four compound pet banks and their preinstalled dependencies."""

from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MANIFEST = HERE / 'manifest.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
PREFIX = 'QQTang-Local/runtime/client-patched/'


def digest(data):
    return sha256(data).hexdigest()


def exercise():
    items = json.loads(MANIFEST.read_bytes())['items']
    with ZipFile(ARCHIVE) as archive:
        originals = {item['nativePath']: archive.read(PREFIX + item['nativePath']) for item in items}
    siblings = {item['legacyPetSibling']['nativePath']: item['legacyPetSibling'] for item in items}
    prerequisites = {path: (ROOT / reference['file']).read_bytes() for path, reference in siblings.items()}
    installed = {item['nativePath']: item['sha256'] for item in items}
    dependency_hashes = {path: reference['sha256'] for path, reference in siblings.items()}
    assert {path: digest(raw) for path, raw in prerequisites.items()} == dependency_hashes

    with TemporaryDirectory(prefix='linghu-porpoise-fixture-') as folder:
        client = Path(folder)
        (client / 'Client.exe').write_bytes(b'Inert fixture sentinel')
        for path, raw in (originals | prerequisites).items():
            target = client / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        command = [sys.executable, '-B', 'scripts/install-native-ui.py', '--client-root', str(client),
                   '--manifest', str(MANIFEST)]

        def dispatch(*args, error=None):
            result = run([*command, *args], cwd=ROOT, capture_output=True)
            if error:
                assert result.returncode and error in result.stderr, result.stderr.decode()
                return None
            result.check_returncode()
            return json.loads(result.stdout.splitlines()[-1])

        dependency = client / next(iter(prerequisites))
        original_dependency = dependency.read_bytes()
        dependency.unlink()
        dispatch('--apply', error=b'Install the approved prerequisite pet bank first')
        dependency.write_bytes(b'invalid bank')
        dispatch('--apply', error=b'Install the approved prerequisite pet bank first')
        assert all((client / path).read_bytes() == raw for path, raw in originals.items())
        dependency.write_bytes(original_dependency)
        assert dispatch()['pinnedNativeDependencies'] == dependency_hashes
        assert dispatch('--apply')['pinnedNativeDependencies'] == dependency_hashes
        assert dispatch('--apply')['alreadyInstalled']
        dependency.write_bytes(b'invalid bank after install')
        dispatch('--apply', error=b'An installed native dependency changed')
        assert {path: digest((client / path).read_bytes()) for path in installed} == installed
        dependency.write_bytes(original_dependency)
        assert dispatch('--restore')['restoredFiles'] == len(items)
        assert all((client / path).read_bytes() == raw for path, raw in (originals | prerequisites).items())
        assert (client / 'Client.exe').read_bytes() == b'Inert fixture sentinel'

    receipt = {'manifest': {'file': MANIFEST.relative_to(ROOT).as_posix(), 'sha256': digest(MANIFEST.read_bytes())},
               'installedSha256ByPath': installed, 'pinnedNativeDependencies': dependency_hashes,
               'applyRepeatAndRestoreVerified': True, 'invalidDependencyRejected': True,
               'nativeRuntimeVerified': False}
    target = HERE / 'fixture-receipt.json'
    if target.exists():
        assert json.loads(target.read_bytes()) == receipt
    else:
        target.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(f'{len(items)} native banks passed install, repeat and restore, with prerequisite rejection')


if __name__ == '__main__':
    exercise()
