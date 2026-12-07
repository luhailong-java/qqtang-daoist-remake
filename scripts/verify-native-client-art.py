"""Read back installed native art batches without starting any client program."""
import argparse
from datetime import date
import hashlib
import importlib.util
import json
from pathlib import Path
import runpy
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('installer', ROOT/'scripts/install-native-ui.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
ROLE15 = ROOT/'assets/native-client-characters/player-pilot-v1/classics-lin-native-locomotion-v1'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes())}


def verify(client, manifest_paths, verified_on=None):
    package = installer.child(client,'data/object.pkg').read_bytes()
    index = installer.child(client,'data/object.idx').read_bytes()
    entries = installer.codec.reader.parse_index(index,len(package))['entries']
    by_path = {e['path'].replace('\\','/').lower():e for e in entries}
    seen, batches, resources, patched = set(), [], [], set()
    role_manifest = ROLE15/'manifest.json'
    role_requested = False
    for path in manifest_paths:
        if path.resolve() == role_manifest:
            role_requested = True
            continue
        manifest = json.loads(path.read_bytes())
        contract_path = ROOT/manifest['sourceContract']['file']
        if record(contract_path) != manifest['sourceContract']:
            raise ValueError('Source contract differs')
        contract = json.loads(contract_path.read_bytes())
        sources = {e['nativePath']:e for e in contract['items']}
        count, declared_count, nonempty_count = 0, 0, 0
        for item in manifest['items']:
            key = item['nativePath'].lower()
            if key in seen:
                raise ValueError('Two active batches target the same native art')
            seen.add(key)
            expected = installer.native_replacement(item,sources[item['nativePath']])
            metadata,_ = installer.inspect_replacement(item, sources[item['nativePath']], expected)
            previews = {e['index']:e for e in item['frames']}
            if len(previews) != len(item['frames']):
                raise ValueError('Duplicate native preview position')
            expected_indices = {frame['index'] for frame in metadata['frames'] if not frame['empty']}
            if {index for index, frame in previews.items() if not frame.get('empty',False)} != expected_indices:
                raise ValueError('Native previews must cover every nonempty source position')
            nonempty = 0
            for frame in metadata['frames']:
                if frame['empty']:
                    continue
                image = installer.decode_replacement_frame(expected,frame)
                preview = previews[frame['index']]
                preview_path = ROOT/preview['file']
                if record(preview_path) != {'file':preview['file'],'sha256':preview['sha256']}:
                    raise ValueError('Native preview bytes differ')
                with Image.open(preview_path) as png:
                    if (png.mode,png.size,png.tobytes()) != (image.mode,image.size,image.tobytes()):
                        raise ValueError('Native preview differs from the installed encoded pixels')
                nonempty += 1
            loose = installer.child(client,item['nativePath'])
            if item['sourceLoose']:
                if loose.read_bytes() != expected:
                    raise ValueError(f'Installed loose art differs: {item["nativePath"]}')
            elif loose.exists():
                raise ValueError('An unexpected loose file may shadow packed art')
            if item['sourcePacked']:
                actual,_ = installer.codec.reader.unpack_resource(package,by_path[key])
                if actual != expected:
                    raise ValueError(f'Installed packed art differs: {item["nativePath"]}')
                patched.add(key)
            count += len(item['frames'])
            declared_count += len(metadata['frames'])
            nonempty_count += nonempty
            resources.append({'nativePath':item['nativePath'],'sourceSha256':item['sourceSha256'],
                              'installedSha256':sha(expected),'sourcePacked':item['sourcePacked'],
                              'sourceLoose':item['sourceLoose'],'sourcePositions':len(item['frames']),
                              'originalDeclaredPositions':len(metadata['frames']),
                              'nonemptyPositions':nonempty,
                              'containerNormalization':item.get('containerNormalization')})
        batches.append({'manifest':record(path),'nativeResources':len(manifest['items']),'sourcePositions':count,
                        'originalDeclaredPositions':declared_count,'nonemptyPositions':nonempty_count})
    # The package baseline is inert source data; unchanged entries must remain exact.
    source_package = (ROOT/'.artifacts/reference-inputs/object.pkg').read_bytes()
    source_index = (ROOT/'.artifacts/reference-inputs/object.idx').read_bytes()
    old_entries = installer.codec.reader.parse_index(source_index,len(source_package))['entries']
    added = set()
    appended = entries[len(old_entries):]
    role_config = installer.child(client, 'object/player/player15.cfg')
    if role_requested or appended:
        if not role_config.is_file():
            raise ValueError('Indexed Role15 banks require their exact loose config')
        verify_role = runpy.run_path(str(ROLE15/'install.py'))['verify_installed']
        role_rows, added = verify_role(client, package, index, source_package, source_index)
        role_keys = {row['nativePath'] for row in role_rows}
        if role_keys & seen:
            raise ValueError('Two active batches target the same native Role15 art')
        resources.extend(role_rows)
        patched.update(role_keys)
        batches.append({'manifest':record(role_manifest),'nativeResources':len(role_rows),
                        'sourcePositions':sum(row['sourcePositions'] for row in role_rows),
                        'originalDeclaredPositions':sum(row['originalDeclaredPositions'] for row in role_rows),
                        'nonemptyPositions':sum(row['nonemptyPositions'] for row in role_rows)})
    if (not package.startswith(source_package) or len(entries) != len(old_entries) + len(added)
            or {entry['path'].replace('\\','/').lower() for entry in appended} != added):
        raise ValueError('Original package prefix or registered index tail changed')
    for before,after in zip(old_entries,entries[:len(old_entries)],strict=True):
        before_path = before['path'].replace('\\','/').lower()
        if before['path'] != after['path'] or (before_path not in patched and before != after):
            raise ValueError('Unrelated package entry differs')
    with zipfile.ZipFile(ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip') as archive:
        original_exe = archive.read('QQTang-Local/runtime/client-patched/Client.exe')
    executable = installer.child(client,'Client.exe').read_bytes()
    if executable != original_exe:
        raise ValueError('Client.exe differs from the supplied baseline')
    return {'schemaVersion':1,'verifiedOn':verified_on or date.today().isoformat(),'clientRootAlias':'QQTang-Local/runtime/client-patched',
            'verification':'Static file readback, native image decode and source index comparison; no client executed',
            'batches':batches,'nativeResources':len(resources),
            'sourcePositions':sum(e['sourcePositions'] for e in resources),
            'sourcePositionsMeaning':'Records listed in manifests, which can include empty records; use nonemptyPositions for decoded image coverage.',
            'originalDeclaredPositions':sum(e['originalDeclaredPositions'] for e in resources),
            'nonemptyPositions':sum(e['nonemptyPositions'] for e in resources),
            'packedResources':len(patched),'looseResources':sum(e['sourceLoose'] for e in resources),
            'unchangedPackedResources':len(entries)-len(patched),'originalPackagePrefixPreserved':True,
            'installedPackageSha256':sha(package),'installedIndexSha256':sha(index),
            'clientExeSha256':sha(executable),'clientExeUnchanged':True,
            'nativeRuntimeVerified':False,'userVisualAccepted':False,'resources':resources}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root',type=Path,required=True)
    parser.add_argument('--manifest',type=Path,action='append',required=True)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--verified-on', type=date.fromisoformat, default=date.today(), help='Receipt date (YYYY-MM-DD)')
    args = parser.parse_args()
    result = verify(args.client_root.resolve(strict=True),[p.resolve(strict=True) for p in args.manifest], args.verified_on.isoformat())
    if args.output:
        args.output.write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in result.items() if k not in ('resources','batches')},ensure_ascii=False))


if __name__ == '__main__':
    main()
