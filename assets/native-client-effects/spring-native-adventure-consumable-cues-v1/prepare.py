"""Register existing original adventure items in their native effect windows."""

import argparse
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CUE = runpy.run_path(str(HERE.parent / 'spring-native-consumable-cues-v1/prepare.py'))
FIT, IO = CUE['FIT'], CUE['IO']
CODEC, READER = CUE['CODEC'], CUE['READER']
ARTWORK = ROOT / 'assets/items/art.json'
BINDINGS = {
    98: (20044, 'xiaotili_yaoshui'),
    99: (20045, 'zhongtili_yaoshui'),
    100: (20043, 'datiliyaoshui'),
    101: (20050, 'yiliaobao'),
    102: (20036, 'jijiubao'),
    104: (20047, 'wudi_yaoshui'),
    112: (20039, 'liliang_yaoshui'),
    113: (20034, 'heiweicao'),
    114: (20030, 'gaiyazhizhong'),
    116: (20040, 'meiguiyaoshui'),
    117: (20028, 'chaoxiaoyaoshui'),
    118: (20032, 'guoqiniunai'),
    119: (20027, 'chaoqiangxieyao'),
    120: (20048, 'wuxiantangjiang'),
    121: (20038, 'kubideliliang'),
}


def index_paths(rows):
    return {row['path'].replace('\\', '/').casefold(): row for row in rows}


def owned_picture(art):
    path = ROOT / art['file']
    origin = art['derivedFrom']
    if (IO['record'](path)['sha256'] != art['sha256']
            or IO['record'](ROOT / origin['file'])['sha256'] != origin['sha256']):
        raise ValueError(f'Original art differs for item {art["itemId"]}')
    provenance = Path(str(path) + '.provenance.json')
    related = {'art': IO['record'](path), 'provenance': IO['record'](provenance),
               'originalMaster': IO['record'](ROOT / origin['file']),
               'generation': IO['record'](ROOT / origin['generationRecord'])}
    return path, related


def build(effect_root, check):
    package, index, rows = FIT['package'](CUE['SOURCE'])
    if (IO['digest'](package), IO['digest'](index)) != CUE['SOURCE_SHA']:
        raise ValueError('The fixed source package or index changed')
    packed = index_paths(rows)
    offsets = Counter(row['packageOffset'] for row in rows)
    art_by_id = {art['itemId']: art for art in IO['read'](ARTWORK)['items']}
    board = Image.new('RGBA', (750, 354), '#233e36')
    board.paste('#efe1bf', (0, 177, 750, 354))
    labels = ImageDraw.Draw(board)
    outputs, contracts, evidence = [], [], []

    with ZipFile(FIT['ARCHIVE']) as archive:
        for position, (number, (item_id, descriptor)) in enumerate(BINDINGS.items()):
            art = art_by_id[item_id]
            path, lineage = owned_picture(art)
            relative = f'object/magic/magic{number:04}.img'
            effect = CUE['parse_tracks'](archive, effect_root, number, descriptor, 1)
            entry = packed[relative]
            stock, compressed = READER.unpack_resource(package, entry)
            metadata, _ = CODEC['inspect_native'](stock, metadata_only=True)
            frame, = metadata['frames']
            if (frame['pixelMode'] != 3 or frame['empty'] or metadata['directions'] != 1
                    or offsets[entry['packageOffset']] != 1):
                raise ValueError(f'Unexpected source frame or shared package offset: {relative}')
            original = CODEC['decode_native_frame'](stock, frame)
            rect = (0, 0, art['width'], art['height'])
            fitted, registration = FIT['authored_window']((path, rect), original)
            payload, _, [(native, decoded)] = CODEC['replace_frames'](stock, {frame['index']: fitted})
            header_end = frame['pixelDataOffset']
            before = FIT['coverage'](original.getchannel('A'))
            after = FIT['coverage'](decoded.getchannel('A'))
            if (len(payload) != len(stock) or payload[:header_end] != stock[:header_end]
                    or native['frameOffset'] != frame['frameOffset'] or not CUE['alpha_fits'](before, after)):
                raise ValueError(f'Native envelope or alpha footprint differs: {relative}')
            slug = path.stem.split('-', 1)[1]
            preview = IO['png_write'](HERE / f'{slug}.png', decoded, check)
            source = {'nativePath': relative, 'sourceSha256': IO['digest'](stock),
                      'sourcePacked': True, 'sourceLoose': False}
            packed_art = IO['write'](HERE / Path(relative).name, payload, check)
            outputs.append({**source, **packed_art, 'frames': [{'index': frame['index'], **preview}]})
            contracts.append({**source, 'sourcePackageEntry': entry,
                              'sourceCompressedSha256': compressed, 'metadata': metadata})
            evidence.append({'itemId': item_id, 'name': art['sourceName'], 'gameUsage': art['sourceDescription'],
                             'imageId': number, 'effect': effect, 'nativePath': relative, 'art': preview,
                             'originalArtLineage': lineage, 'registration': registration,
                             'size': decoded.size, 'offset': frame['frameOffset'],
                             'sourceAlpha': before, 'decodedAlpha': after})
            x, y = position % 5 * 150, position // 5 * 59
            for band, colour in ((0, '#fff0b8'), (177, '#263b30')):
                board.alpha_composite(decoded, (x + 12, y + 6 + band))
                labels.text((x + 60, y + 23 + band), f'{number} / {item_id}', fill=colour)

    IO['json_write'](HERE / 'art-evidence.json', {
        'schemaVersion': 1, 'itemArtManifest': IO['record'](ARTWORK), 'items': evidence,
        'newModelGeneration': False, 'trackDescriptorsChanged': False,
        'nativeScalePreview': IO['png_write'](HERE / 'native-contact.png', board, check),
    }, check)
    return outputs, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-effect-root', type=Path)
    parser.add_argument('--base-data', type=Path, default=CUE['SOURCE'])
    parser.add_argument('--overlay', choices=('adventure-cues-fixture-v1', 'adventure-cues-live-v1'),
                        default='adventure-cues-fixture-v1')
    args = parser.parse_args()

    outputs, resources = build(args.verify_effect_root, args.check)
    package, index, rows = FIT['package'](args.base_data)
    packed = index_paths(rows)
    for resource in resources:
        row = packed[resource['nativePath']]
        raw, compressed = READER.unpack_resource(package, row)
        if (row, IO['digest'](raw), compressed) != (
                resource['sourcePackageEntry'], resource['sourceSha256'], resource['sourceCompressedSha256']):
            raise ValueError(f'The base already changes {resource["nativePath"]}')
    directory = HERE / args.overlay
    contract = {'schemaVersion': 1, 'sourcePackage': {'sha256': IO['digest'](package)},
                'sourceIndex': {'sha256': IO['digest'](index)}, 'items': resources}
    proof = IO['json_write'](directory / 'source-contract.json', contract, args.check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Native Spring adventure consumable cues',
                              'sourceContract': proof, 'items': outputs}, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print(f'{len(outputs)} original icons registered to adventure consumable tracks.')


if __name__ == '__main__':
    main()
