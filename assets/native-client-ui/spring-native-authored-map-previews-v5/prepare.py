"""Reuse the native room preview pipeline for newly completed map artwork."""

import importlib.util
from pathlib import Path


HERE = Path(__file__).resolve().parent
PIPELINE = HERE.with_name('spring-native-authored-map-previews-v4') / 'prepare.py'


def main():
    spec = importlib.util.spec_from_file_location('verified_room_cards', PIPELINE)
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    pipeline.HERE = HERE
    pipeline.GEOMETRY = HERE / 'source-geometry.json'
    pipeline.PORTABLE_RECEIPT = HERE / 'standing-installation-receipt.json'
    pipeline.EXCLUSIONS = (
        *pipeline.EXCLUSIONS,
        ('spring-native-authored-map-previews-v4/manifest.json', 'items'),
    )
    pipeline.main()


if __name__ == '__main__':
    main()
