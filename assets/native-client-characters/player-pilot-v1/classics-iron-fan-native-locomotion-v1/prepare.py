"""Build Princess Iron Fan's native four-way stand and walk cels."""

from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
NATIVE = runpy.run_path(str(HERE.parent / 'classics-sun-er-niang-native-locomotion-v1/prepare.py'))
ART = runpy.run_path(str(HERE / 'paint.py'))
PARTS = dict.fromkeys(('hair', 'face', 'cloth', 'leg'), '12201')
PRINCESS = NATIVE['Motion'](HERE, 'tie-shan-gong-zhu', 22,
                           'a1827a93658408e3a4ff1b8e640d1ce4865786854f2a9763e56287360e80d931',
                           PARTS, ART['draw'], __doc__,
                           active_cfg_hash='ce0b6b4b11d5041bca714ef76af9ecc0dcc3f1de6eca34662dcc8292bbfd68fc')


if __name__ == '__main__':
    NATIVE['main'](PRINCESS)
