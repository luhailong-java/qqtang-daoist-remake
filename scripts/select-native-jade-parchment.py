"""Select original jade/parchment artwork for existing UI resource slots."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'assets/native-client-bundle/review-v1'
PREVIOUS = ROOT / 'assets/native-client-ui/login-v1/manifest.json'
SKIN = ROOT / 'assets/ui/jade-parchment-v1/manifest.json'


def record(path):
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError('Jade UI selection input escapes the project')
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def select(part, allowed, check):
    component = ROOT / 'assets/native-client-ui' / f'jade-parchment-{part}-v1'
    candidate_path = component / 'manifest.json'
    previous = json.loads(PREVIOUS.read_bytes())
    candidate = json.loads(candidate_path.read_bytes())
    candidate_contract = ROOT / candidate['sourceContract']['file']
    if record(candidate_contract)['sha256'] != candidate['sourceContract']['sha256']:
        raise ValueError('Jade UI source contract bytes changed')
    old_paths = {row['nativePath']: row for row in previous['items']}
    new_paths = {row['nativePath']: row for row in candidate['items']}
    if set(new_paths) != allowed or len(new_paths) != len(candidate['items']):
        raise ValueError('Jade UI does not match the exact designated existing paths')
    rows = []
    for name in sorted(allowed, key=str.casefold):
        old, new = old_paths[name], new_paths[name]
        if (not (ROOT / new['file']).resolve().is_relative_to(component / 'patch')
                or new['sourceSha256'] != old['sourceSha256']
                or new['supersededFile'] != old['file'] or new['supersededSha256'] != old['sha256']
                or record(ROOT / new['file'])['sha256'] != new['sha256']
                or record(ROOT / old['file'])['sha256'] != old['sha256']):
            raise ValueError(f'Changed source or old/new own art bytes at {name}')
        rows.append({'nativePath': name, 'sourceSha256': new['sourceSha256'], 'previousOwnerGroup': 'ui',
                     'previousFile': old['file'], 'previousSha256': old['sha256'], 'replacementFile': new['file'],
                     'replacementSha256': new['sha256'], 'purpose': new['purpose']})
    result = {'schemaVersion': 1, 'previousManifest': record(PREVIOUS), 'replacementManifest': record(candidate_path),
              'replacementSourceContract': record(candidate_contract), 'ownSkin': record(SKIN),
              'items': rows, 'resources': len(rows), 'builder': record(Path(__file__).resolve())}
    output = BASE / f'jade-{part}-selection-20261130.json'
    encoded = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
    if check:
        if output.read_bytes() != encoded:
            raise ValueError(f'Jade UI selection replay differs for {part}')
    else:
        output.write_bytes(encoded)
    return {'part': part, 'paths': len(rows), 'selection': record(output)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=TARGETS)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    print(json.dumps(select(args.part, TARGETS[args.part], args.check), ensure_ascii=False))


TARGETS = {
    'login': {'object/ui/login/dlg_login.img', 'object/ui/login/btn_login.img',
              'object/ui/login/btn_quit.img', 'object/ui/login/btn_help.img'},
    'core': {'object/ui/bg/bg_room.img', 'object/ui/bg/bg_shop.img'},
    'lobby': {'object/ui/bg/bg_selSect.img', 'object/ui/bg/bg_selRoom.img'},
}

if __name__ == '__main__':
    main()
