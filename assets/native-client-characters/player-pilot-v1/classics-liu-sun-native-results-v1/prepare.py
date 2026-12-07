"""Register the original Liu Bei and Sun Erniang victory, retreat and loss art."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
RESULTS = runpy.run_path(str(HERE.parent/'classics-diao-xiao-native-results-v1/prepare.py'))
SOURCE = RESULTS['SOURCE']
DESIGNS = {
    13: {'identity':'liu-bei',
         'winOrder':(0,1,2),'winFloors':(81,81,74),
         'defeatOrder':(3,4,3,4),'defeatFloors':(81,81,81,81),
         'heights':(54,51,53,51,48),'footCentersX':(288,764,1260,283,757),'maxWidths':(34,34,34,69,73),
         'sheets':({'name':'master','size':(1536,1024),
                    'cells':((172,28,394,485),(645,62,890,485),(1151,8,1377,447),
                             (171,538,382,1005),(640,567,873,1008))},)},
    14: {'identity':'sun-er-niang',
         'winOrder':(2,3,4),'winFloors':(81,81,78),
         'defeatOrder':(0,1),'defeatFloors':(80,81),
         'heights':(54,51,52,49,48),'footCentersX':(285,777,356,1058,1794),'maxWidths':(58,52,34,35,35),
         'sheets':({'name':'master','size':(1536,1024),
                    'cells':((148,517,416,1012),(618,562,904,1012))},
                   {'name':'victory','size':(2172,724),
                    'cells':((175,13,613,706),(857,75,1306,703),(1562,8,2059,625))})},
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=SOURCE)
    parser.add_argument('--verify-client',type=Path)
    args=parser.parse_args()
    base=args.base_data.resolve(strict=True)
    output=HERE/('liu-sun-result-stock-v1' if base==SOURCE else 'liu-sun-result-overlay-v1')
    manifest,contract=RESULTS['prepare'](base,output,args.check,args.verify_client,folder=HERE,designs=DESIGNS,purpose=__doc__)
    if args.fixture:
        RESULTS['FIXTURE']['fixture'](base,manifest,contract,args.check)
    print('Liu Bei and Sun Erniang result art: 6 native paths and 18 occupied positions.')


if __name__=='__main__':
    main()
