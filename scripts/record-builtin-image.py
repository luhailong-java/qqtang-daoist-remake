"""Adopt an actual host-generated PNG and record disclosed generation evidence."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def ref(path):
    path = path.resolve(strict=True)
    return {'file': path.relative_to(ROOT).as_posix(),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--submission', type=Path, required=True)
    parser.add_argument('--host-output', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--result', type=Path, required=True)
    parser.add_argument('--prompt', type=Path, required=True)
    parser.add_argument('--edit-source', type=Path)
    args = parser.parse_args()
    target = args.output.resolve()
    if not target.is_relative_to(ROOT / 'assets') or target.suffix.lower() != '.png':
        raise ValueError('Image destination must be a project asset PNG')
    for parent in (args.output, *args.output.parents):
        if parent.exists() and (parent.is_symlink() or getattr(parent.stat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Image destination traverses a reparse point')
    sent = json.loads(args.submission.read_bytes())['input']
    prompt_text = args.prompt.read_text(encoding='utf-8')
    if prompt_text not in (sent['prompt'], sent['prompt'] + '\n'):
        raise ValueError('Prompt file differs from the actual submitted input')
    original = args.host_output.resolve(strict=True)
    if args.output.exists() and args.output.read_bytes() != original.read_bytes():
        raise ValueError('Refusing to overwrite a different generated image')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if not args.output.exists():
        shutil.copyfile(original, args.output)
    if args.output.read_bytes() != original.read_bytes():
        raise ValueError('Copied host image bytes differ')
    with Image.open(args.output) as image:
        width, height = image.size
        mode = image.mode
        alpha = list(image.getchannel('A').getextrema()) if 'A' in image.getbands() else None
    references = []
    for filename in sent.get('referenced_image_paths', []):
        references.append({**ref(Path(filename)), 'role': 'Reference role specified in the exact submitted prompt'})
    result = json.loads(args.result.read_bytes())
    record = {'schemaVersion': 1, **ref(args.output),
              'generatedAt': datetime.fromtimestamp(original.stat().st_mtime, timezone.utc).isoformat(),
              'timeEvidence': 'Host output file modification time; model-side timestamp undisclosed',
              'nativeSize': [width, height], 'width': width, 'height': height, 'format': 'PNG',
              'mode': mode, 'alphaExtrema': alpha, 'tool': 'image_gen.imagegen', 'route': 'builtin',
              'art_source': 'host_image', 'configSnapshot': json.loads((ROOT / 'config/image-generation.json').read_bytes()),
              'submittedParameters': {'model': None, 'quality': None,
                                      'transparent_background': sent.get('transparent_background')},
              'actualModel': None, 'actualQuality': None,
              'unverifiedReason': 'Host-managed tool exposes neither model/quality selectors nor returned model/quality metadata.',
              'prompt': ref(args.prompt), 'submission': ref(args.submission),
              'returnedMetadata': ref(args.result), 'references': references,
              'hostSource': str(original), 'returnedFields': result['returnedFields'],
              'generationCount': 1, 'generationCountScope': 'This actual image tool invocation only',
              'visualAccepted': False, 'nativeRuntimeVerified': False}
    if args.edit_source:
        record['editedFrom'] = ref(args.edit_source)
        sidecar = Path(str(args.edit_source) + '.generation.json')
        if sidecar.is_file():
            record['editedFromGenerationRecord'] = ref(sidecar)
    sidecar = Path(str(args.output) + '.generation.json')
    sidecar.write_bytes((json.dumps(record, ensure_ascii=False, indent=2) + '\n').encode())
    print(json.dumps({'image': ref(args.output), 'size': [width, height], 'mode': mode,
                      'alphaExtrema': alpha, 'genuineTransparentPixelsPresent': alpha is not None and alpha[0] == 0}))


if __name__ == '__main__':
    main()
