"""Fit the original town cypress and moon guardian sprites to their own native frames."""

import argparse
import importlib.util
from pathlib import Path

from PIL import Image


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / 'spring-native-town-pavilion-statue-v1'
GEOMETRY = HERE / 'source-geometry.json'
ART = HERE / 'cypress-moon-master.png'
PROMPT = HERE / 'cypress-moon-prompt.txt'
PROVENANCE = HERE / 'cypress-moon-master.png.generation.json'
PARTS = {3057: (0, 510, 2), 3061: (510, 1336, 1)}
INPUTS = (
    HERE.parent / 'town/pieces/3057-cypress.png',
    HERE.parent / 'town/pieces/3061-moon-girl-guardian-statue.png',
    PILOT / '3060/native-00.png',
)


def load_pipeline():
    spec = importlib.util.spec_from_file_location('town_native_pipeline', PILOT/'prepare.py')
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    pipeline.HERE = HERE
    pipeline.GEOMETRY = GEOMETRY
    return pipeline


def capture(pipeline):
    common = pipeline.COMMON
    rows = []
    with Image.open(ART) as atlas:
        if atlas.mode != 'RGBA' or atlas.size != (1336, 1177):
            raise ValueError('Town cypress and guardian atlas framing changed')
        for ident, row, issue in pipeline.REFERENCE['native_sources'](PARTS):
            if issue:
                raise ValueError(issue)
            left, right, inset = PARTS[ident]
            alpha = atlas.getchannel('A').crop((left, 0, right, atlas.height))
            x1,y1,x2,y2 = alpha.point(lambda value:255 if value>=18 else 0).getbbox()
            rows.append({**row,'cropLTRB':[left+x1,y1,left+x2,y2],'matteInsetAt4x':inset})
    return {'schemaVersion':1,'masterArtwork':common['evidence'](ART),
            'generationRecord':common['evidence'](PROVENANCE),'items':rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    args = parser.parse_args()
    pipeline = load_pipeline()
    common = pipeline.COMMON
    common['persist_json'](PROVENANCE,{
        'schemaVersion':1,'provider':'Built-in image generation','generatedOn':'2026-12-06',
        'actualModel':None,'actualQuality':None,'transparentBackgroundRequested':True,
        'prompt':common['evidence'](PROMPT),'inputs':[common['evidence'](source) for source in INPUTS],
        'output':common['evidence'](ART),
    },args.check)
    if args.capture:
        common['persist_json'](GEOMETRY,capture(pipeline),args.check)
    data=common['load'](GEOMETRY)
    if args.verify_source and capture(pipeline)!=data:
        raise ValueError('The two pinned original standing layouts changed')
    if args.verify_client_maps:
        pipeline.REFERENCE['verify_live_maps'](data,args.verify_client_maps)
    pipeline.export(data,args.check)


if __name__=='__main__':
    main()
