"""Export Zhao Yun with the existing classic portrait framing and scale proof."""

import argparse
import json
from pathlib import Path
from runpy import run_path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REFERENCE_PURPOSES = {
    'assets/characters/classics-masters-v1/zhao-yun/master-rgba.png': '固定银盔、象牙白马尾盔缨、青玉额扣、暖褐眼睛、青蓝披肩和红缨银枪。',
    'assets/characters/classics-profile-v1/lin-chong/portrait.png': '对齐同组头像的头肩构图、脸部占比、手绘边缘和小尺寸辨识度。',
    'assets/characters/classics-independent-battle-v1/zhao-yun/s.png': '核对独立版对局里赵云的正向面相、神态及比例。',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()

    profile = run_path(str(HERE.parent / 'lin-chong' / 'prepare.py'))
    record, save, png = (profile[name] for name in ('record', 'save', 'png'))
    source = HERE / 'master-v1.png'
    source_data = source.read_bytes()
    source_record = record(source, source_data)
    evidence_path = HERE / 'master-v1.png.generation.json'
    evidence_data = evidence_path.read_bytes()
    evidence = json.loads(evidence_data)
    if evidence['route'] != 'builtin' or any(evidence[key] != value for key, value in source_record.items()):
        raise ValueError('Portrait source differs from its generation record')
    if [ref['file'] for ref in evidence['references']] != list(REFERENCE_PURPOSES):
        raise ValueError('Portrait reference list differs from the submitted inputs')
    references = []
    for entry in evidence['references']:
        source_path = ROOT / entry['file']
        if record(source_path, source_path.read_bytes())['sha256'] != entry['sha256']:
            raise ValueError(f'Portrait reference differs: {entry["file"]}')
        references.append({**entry, 'absolutePath': source_path.as_posix(),
                           'purpose': REFERENCE_PURPOSES[entry['file']]})

    portrait, source_bounds = profile['make_portrait'](source_data)
    alpha = portrait.getchannel('A')
    bounds = alpha.point(lambda value: value if value >= 16 else 0).getbbox()
    if min(bounds[0], bounds[1], portrait.width - bounds[2], portrait.height - bounds[3]) < 24:
        raise ValueError('Portrait visible silhouette is too near the runtime edge')
    output, preview = HERE / 'portrait.png', HERE / 'preview.png'
    output_data = png(portrait)
    preview_data = png(profile['preview'](portrait))
    manifest = {
        'schemaVersion': 1, 'id': 'zhao-yun', 'name': '赵云',
        **record(output, output_data), 'size': list(portrait.size), 'mode': portrait.mode,
        'source': source_record, 'generationRecord': record(evidence_path, evidence_data),
        'references': references, 'userVisualAccepted': False,
        'qa': {'sourceBboxAtAlpha16': source_bounds, 'boundsAtAlpha16LTRB': bounds,
               'alphaExtrema': alpha.getextrema(), 'visualReviewSizes': [32, 64, 96, 120],
               'preview': record(preview, preview_data)},
    }
    save(output, output_data, args.verify)
    save(preview, preview_data, args.verify)
    save(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.verify)
    print(json.dumps(record(output, output_data)))


if __name__ == '__main__':
    main()
