"""Render both native BGRA stages and rebuild the younger file's linked adult suffix."""

from pathlib import Path
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-jade-shoot-hare-v1/ink_ground.py'))
BGRA, BASE = MOTION['BGRA'], MOTION['BASE']
IO, CODEC = BGRA['IO'], BGRA['CODEC']
AUDIT, WORLD = BASE['AUDIT'], BASE['WORLD']
DIRECTIONS = BGRA['DIRECTIONS']
READER = CODEC['inspect_native'].__globals__['reader']
ROOT = BASE['ROOT']


def images(raw):
    shape, _ = CODEC['inspect_native'](raw, metadata_only=True)
    return [CODEC['decode_native_frame'](raw, frame).tobytes() for frame in shape['frames']]


def draw_bank(folder, model, action, source, painting, replay):
    target = None
    write = IO['write']

    def capture(path, body, check):
        nonlocal target
        if path.suffix.lower() == '.img':
            target = path, body
            return {'file': path.relative_to(ROOT).as_posix(), 'sha256': IO['digest'](body)}
        return write(path, body, check)

    IO['write'] = capture
    try:
        row, contract, proof = BGRA['bank'](folder, model, action, source, painting, replay,
            layout={'stand': 24, 'walk': 24}, views={'stand': DIRECTIONS, 'walk': DIRECTIONS}, has_shadow=True)
    finally:
        IO['write'] = write
    if target is None:
        raise ValueError('Missing authored native planes')
    return *target, row, contract, proof


def compose(folder, model, action, cut, archive, painting, replay):
    routes = [f'object/pet/pet{m}_{action}.img' for m in (model, model + 1)]
    young, grown = [archive.read(AUDIT['PREFIX'] + name) for name in routes]
    opaque, _ = READER.inspect_dimg(young, reference_only_version65537_suffix=True, metadata_only=True)
    if (opaque['parsedByteLength'] != cut or len(young) != len(grown) or not young[cut:]
            or young[cut:] != grown[cut:]):
        raise ValueError(f'{routes[0]} no longer has the verified source adult suffix')

    yp, yd, yr, yc, ye = draw_bank(folder, model, action, young[:cut], painting, replay)
    gp, gd, gr, gc, ge = draw_bank(folder, model + 1, action, grown, painting, replay)
    data = yd + gd[cut:]
    if len(yd) != cut or len(data) != len(young) or len(gd) != len(grown) or data[cut:] == young[cut:]:
        raise ValueError(f'{routes[0]} rebuilt length or authored suffix differs')
    shape, _ = READER.inspect_dimg(data, reference_only_version65537_suffix=True, metadata_only=True)
    if (shape['parsedByteLength'] != cut or shape['trailingByteLength'] != opaque['trailingByteLength']
            or images(data[:cut]) != images(yd) or data[cut:] != gd[cut:]):
        raise ValueError(f'{routes[0]} declared cels or the linked replacement suffix failed readback')

    adulthood = IO['write'](gp, gd, replay)
    childhood = IO['write'](yp, data, replay)
    child_sha = IO['digest'](young)
    sibling = {'nativePath': routes[1], 'file': adulthood['file'], 'sha256': adulthood['sha256']}
    proposed = [{**yr, **childhood, 'sourceSha256': child_sha, 'legacyPetSibling': sibling}, {**gr, **adulthood}]
    contracts = [{**yc, 'sourceSha256': child_sha, 'metadata': opaque}, gc]
    tail = {'sourceSpliceOffset': cut, 'suffixByteCount': len(young)-cut,
            'sourceAdultNativePath': routes[1], 'sourceAdultSliceSha256': IO['digest'](young[cut:]),
            'authoredAdultSliceSha256': IO['digest'](gd[cut:]), 'authoredYoungerSliceSha256': IO['digest'](data[cut:]),
            'suffixMatchesAuthoredAdult': True}
    art = [
        {'nativePath': routes[0], 'sourceSha256': child_sha, 'sourceByteLength': len(young),
         'authoredByteLength': len(data), 'sourceDeclaredPrefixSha256': IO['digest'](young[:cut]),
         'authoredDeclaredPrefixSha256': IO['digest'](yd),
         'compoundSuffix': tail, 'geometry': ye['frames']},
        {'nativePath': routes[1], 'sourceSha256': gr['sourceSha256'], 'sourceByteLength': len(grown),
         'authoredByteLength': len(gd), 'geometry': ge['frames']},
    ]
    return proposed, contracts, art


def build(folder, pet_type, first_model, title, offsets, painting, refs, replay):
    BGRA['bank'].__globals__['windows'] = MOTION['make_windows']((0, 0, 0))
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        levels = AUDIT['levels'](AUDIT['audited_inputs'](archive)['config/PetCfg.ini'])
        route = levels[pet_type]
        if route != {1: 100, 4: first_model, 7: first_model + 1}:
            raise ValueError('Fixed PetCfg growth sequence changed')
        items, contract, records = [], [], []
        for action, offset in zip(('stand', 'walk'), offsets, strict=True):
            paths, sources, art = compose(folder, first_model, action, offset, archive, painting, replay)
            items.extend(paths)
            contract.extend(sources)
            records.extend(art)
    evidence = {'schemaVersion': 1, 'title': title, 'registeredPetType': pet_type, 'levelToModel': route,
                'petConfigFixedInputs': AUDIT['PINS'], 'artReferences': {k: IO['record'](ROOT/v) for k,v in refs.items()},
                'nativeRuntimeVerified': False, 'resources': records}
    written = IO['json_write'](folder/'art-evidence.json', evidence, replay)
    source_archive = IO['read'](ROOT/'references/qqtang-item-data/catalog.json')['sourceArchiveSha256']
    source = IO['json_write'](folder/'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': source_archive, 'items': contract}, replay)
    manifest = IO['json_write'](folder/'manifest.json',
        {'schemaVersion': 1, 'purpose': title, 'sourceContract': source, 'artEvidence': written, 'items': items}, replay)
    print(f"{title}: 4 full-length resources, 96 original declared cels, 2 rebuilt suffixes. Manifest {manifest['sha256']}")
