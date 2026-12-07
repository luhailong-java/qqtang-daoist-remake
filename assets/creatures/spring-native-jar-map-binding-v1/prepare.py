"""Verify the map-local Jar role and its three authored native banks."""

import argparse
import json
from pathlib import Path

from binding import ART, HERE, PRIVATE_PATHS, ROOT, digest, frozen_evidence, require
from install import metadata, sources


def record(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())}


def checked(path, payload, check):
    if check:
        require(path.read_bytes() == payload, f'Frozen map binding differs: {path.name}')
    else:
        path.write_bytes(payload)


def json_bytes(value):
    return (json.dumps(value, indent=2) + '\n').encode('utf-8')


def build(check, verify_source):
    source_path = HERE / 'binding.json'
    role_path = HERE / 'player86.ini'
    if not check or verify_source:
        role, proof = frozen_evidence()
        checked(source_path, json_bytes(proof), check)
        checked(role_path, role, check)
    else:
        proof = json.loads(source_path.read_bytes())
    require(digest(role_path.read_bytes()) == proof['authoredRoleSha256'], 'Frozen Role86 configuration differs')
    artist_path = ART/'manifest.json'
    items = json.loads(artist_path.read_bytes())['items']
    require([row['nativePath'] for row in items] == list(PRIVATE_PATHS), 'Unexpected private bank order')
    path = HERE / 'manifest.json'
    manifest = {'schemaVersion': 1, 'scope': 'Private map 1603 standing, walking and defeated artwork',
                'binding': record(source_path), 'roleFile': record(role_path), 'artistManifest': record(artist_path),
                'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}
    checked(path, json_bytes(manifest), check)
    _, payloads = sources(proof)
    require([len(metadata(data)[1]) for data in payloads.values()] == [6, 24, 8], 'Private native position counts differ')
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    args = parser.parse_args()
    proof = build(args.check, args.verify_source)
    print(f"1603 NPC30005: {proof['targetCount']} exact appearance fields, private Role86, three banks and 38 native slots")


if __name__ == '__main__':
    main()
