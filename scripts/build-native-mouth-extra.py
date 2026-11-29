"""Prepare and export remaining original Daoist-Q mouth inventory icon states.

Image containers and catalog tables are read only as inert data. Host image
generation is performed by root; this tool never calls a model or client code.
"""
import argparse
from collections import Counter, defaultdict
import copy
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import re
import zipfile
import zlib

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/mouth-extra-v1'
DOC = ROOT / 'docs/NATIVE_MOUTH_EXTRA_20261116.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EXCLUDED = (74, 76, 77, 79, 82, 83)
# All 139 source thumbnails were actually inspected at nearest-neighbor scale.
# The designs below retain accessory function/pose, replacing sample wearer
# portraits, third-party characters, celebrity likenesses and commercial marks.
DESIGNS = {
    1: '单眼侦察器：一枚暖朱红椭圆镜片，右侧小玉绿金属弯架与耳夹，镜片清楚；只画器物，不加人脸。',
    2: '黑棕厚框双镜眼镜，近圆六角镜片，左右镜腿各一小片象牙白云翅；镜框结构清楚。',
    3: '海盗式单眼罩，深棕眼罩上改成小金葫芦纹，细玉绿绑带与一枚金扣；只画眼罩，不画原红发佩戴者。',
    4: '两枚朱红心形镜片，镜片外上方各有三片小暖金羽叶；独立心形眼镜，不附人物或旧蓝框。',
    5: '细长通信耳麦：竖向象牙白耳机主体，下部深棕弯曲麦杆向左下弯，末端小玉珠。',
    36: '包子面具：圆鼓鼓的象牙白蒸包形，头顶收拢褶纹，小深棕眼和轻笑口，粉颊，底边一小玉扣。',
    45: '原创橘金灵猫面具：宽圆猫脸、细金云额纹、眯眼懒笑、浅奶油口鼻与小玉耳坠；无英文与品牌造型。',
    46: '紫玉侠客半面眼罩，两端向上斜挑成云叶，中央细金边，左右狭长眼洞镂空。',
    47: '深灰玉石小角怪面具，顶部两根短直角，椭圆灰脸、调皮露齿笑；脸型圆润而非尖锐凶恶。',
    48: '金橙南瓜面具，清楚的分瓣竖棱，圆黑眼洞，横向阶梯小笑口，顶部短绿玉梗。',
    49: '单独一颗朱红圆小丑鼻，暖金细包边、右上小白高光；不加脸、框或底座。',
    50: '小巧桃红细框长椭圆眼镜，双透明镜片、弧形镜桥，镜腿端一点暖金。',
    53: '圈圈眩晕眼镜，两片淡青玉圆镜里各一条清楚的深棕旋纹，象牙白镜架；不带原示范人物。',
    54: '冷酷黑棕一体斜长墨镜，右侧有一片银玉斜高光，小金铆钉；只画眼镜，不画人物。',
    55: '可爱圆框小眼镜：薄深棕圆镜圈、淡玉透明镜片、细金镜桥，低调小巧。',
    56: '粉桃奶嘴：小透明玉色乳头，桃粉圆护片，一只细金圆拉环，婴儿配件轮廓清楚。',
    57: '吹泡泡口饰：一只小桃红噘嘴吹出一颗淡粉半透明圆泡，泡带细白高光；没有整张佩戴者脸。',
    59: '象牙白弯翘八字胡，两端向外上翘，中央浅玉细结，柔软分束纹；胡须完整无脸。',
    60: '随身听式颈挂小配件：粉玉小方播放器、白色U形细线连左右玉蓝耳塞，旁两枚小音符；线缆全留完整。',
    61: '一支朱红小玫瑰叼饰：完整花头、短弯绿茎与两片叶，朝左上斜，不加框、文字或人脸。',
    62: '桃红潜水护目镜与右侧弯曲呼吸管，双镜片透明浅玉，嘴部短管含口完整。',
    63: '侧向弯柄小烟斗形戏装道具，深棕弯管接小暖金葫芦斗碗，碗上方一枚象牙白小气圈，全部为卡通器物。',
    67: '原创球场修士纸面具甲：宽圆麦肤脸，暖金极短发、粗平眉、半闭眼、淡定小直嘴，额上一小玉印；无真人肖像。',
    68: '原创球场修士纸面具乙：棕肤圆脸，两侧深棕短卷发，开朗露白牙大笑，玉绿发绳与暖金额扣；无真人肖像。',
    69: '原创球场修士纸面具丙：浅麦肤、棕色向上卷翘短发，坚定粗眉、小张口，圆润下颌，小玉额扣；与甲乙明显不同。',
    70: '原创粉玉灵伴面具：淡桃粉圆云脸、左右小玉绿云耳、额心小暖金葫芦，竖短眼、微笑小嘴；不画旧鼠耳吉祥物。',
    73: '绅士单片镜，单只暖金圆镜框、透明青玉镜片，右下完整细金链带小玉坠；没有另一只镜片。',
    80: '原创守门灵将面具：象牙白圆甲面、两枚琥珀椭圆眼、玉绿中央短葫芦棱、淡金云颊；不采用影视英雄脸。',
    81: '原创赤玉织纹假面：朱红圆润面壳，暖金交错云叶线，两个玉绿杏眼洞，中央小金葫芦扣；无蛛网或影视造型。',
    85: '浅玉蓝横向一体护目眼罩，圆角大透明镜片，顶沿深棕窄框、两端小金扣，未来感仍温润。',
    86: '单眼侦察小镜：圆形玉绿镜片，左上小朱红感应珠、右侧短金夹，不能画成双眼镜。',
    87: '太空呼吸半面罩，浅蓝玉色圆格滤片、左右短弯框，右侧一段小深棕接管；只是口鼻部配件。',
    92: '经典深棕八字胡和中央小下巴山羊胡，两端细翘，边缘一条细暖金饰线，独立口部装饰。',
    93: '原创小道童纸面具：象牙暖肤圆脸，乌棕短发收成一枚小葫芦发髻，大圆深棕眼、浅粉颊、开心微笑；无原动漫发型。',
    94: '原创顽皮道童表情面具：浅桃肤宽圆脸、两段圆拱粗眉、小圆眼和小O嘴，左右有粉颊；不画原动漫五官或发际。',
    95: '原创猫灵秘使面具：象牙白底、玉绿上沿与小尖猫耳、两枚朱砂圆眼纹、弯弯小笑口；不复刻动漫面纹。',
    97: '神兽双角礼面：暖红圆兽脸、两根向外上弯的深棕角，细金须，宽玉绿额片，明黄小眼；神话Q版面具。',
    98: '深玉绿窄矩形墨镜，两片深棕镜片各一道银玉斜高光，短金镜桥；无人物。',
    99: '原创风行剑客面具：暖肤削圆脸，棕金斜刘海只遮少许左额，锐而圆润的玉绿眼、坚定小口，额边玉珠。',
    100: '原创火符童子面具：朱橙火焰状发冠、横向玉绿额带与中央紫玉菱扣，圆润暖肤脸、明亮笑眼。',
    101: '原创琴心仙师面具：赤棕顺发、左右小金云耳饰，深棕细长眼、安静微笑，浅桃圆颊；不复刻联名角色。',
    102: '原创月玉武者面具：深青短发、两侧玉绿小叶甲，额心一颗朱砂圆珠，杏眼淡笑、白玉面壳。',
    103: '原创许愿花灵面具：柔橙叶片状垂发、上额三叶小玉冠，淡紫圆脸、细弯眼和温和笑口；无联名标识。',
    104: '夸张千里眼圆框镜：两枚明亮青玉圆镜，镜中大号白黑同心瞳图形，细金镜桥，左右大小相同。',
    105: '嘻哈笑脸口部面饰：桃粉小椭圆颊片、两道闭笑眼、中央吐出小红舌，两侧短朱红笑纹；无整颗头。',
    106: '紫玉横条潮流眼镜，顶沿深紫细框、下缘三层浅玉横栅，左右镜片清楚分开。',
    107: '复古茶棕圆墨镜，透明茶色镜片、圆角八边薄暖金框、细深棕镜桥，形状不同于长条镜。',
    108: '斜置细长戏装香烟形小口饰：象牙白短细杆、朱红小尖头、浅金环；不加人物或文字。',
    109: '原创祈福礼面：靛蓝玉脸、两侧白金云眉、朱红笑唇，上方扇形小羽冠有三颗玉珠，细纹与表情完整。',
    110: '原创赤霄戏曲脸谱：朱红主色、象牙白宽眉纹、深棕圆眼洞、两颊金色云钩、小红嘴；不照搬原脸谱纹样。',
    111: '原创沧浪戏曲脸谱：靛蓝主色、象牙白侧颊旋纹、中央竖暖金葫芦线、朱红眉尖与小口。',
    112: '原创碧岳戏曲脸谱：玉绿色主色、暖金叶状眉纹、象牙白鼻口区、圆黑眼洞、窄朱红嘴。',
    113: '原创霞光戏曲脸谱：暖金额、朱红玉纹、象牙白颊，两个深棕杏眼洞，圆润短下巴；与前三谱不同。',
    115: '琥珀流光镜，一片横向朱橙渐变镜片，两端深棕上扬短护翼，镜下暖金细边；不加眼睛或整脸。',
    117: '桃粉透明双心眼镜，两枚完整心形镜框，淡金镜桥，心内浅奶油高光，完全独立小器物。',
    118: '深棕口罩形配件，弧形布面中央改一枚象牙白小葫芦骨纹，左右细绑带完整，不画原骷髅标记。',
    119: '象牙白医者口罩，左右细耳绳，中央改玉绿小药叶与一点暖金，布面三条浅折线；无原红十字标识。',
    120: '金橙小棒棒糖，圆糖面上玉绿与朱红短旋纹，右下伸一根短深棕棒；完整小糖。',
    121: '原创古卷守卫面具：淡灰象牙白绷带层层包头、两枚小玉绿眼窗，下边圆润收拢，顶部斜纹完整。',
    122: '细长暖金火灵烟斗形戏装配件，左侧长直管连右侧向上斗碗，碗上方一小朱红火苗与两点火星。',
    124: '风妖礼面：紫玉与暖金对称半面壳，两根细长上弯金角，中央小玉珠，左右侧几根短柔金须；不是全身怪物。',
    125: '原创虎威武将面具：深棕浓眉、大圆玉绿眼、宽棕色络腮胡与小朱红嘴，面颊暖肤，圆润有力。',
    126: '原创仁心武将面具：温暖桃肤、小直眉、温和细眼，两侧短下垂深棕八字胡，中央浅玉额纹。',
    127: '原创丹心武将面具：朱红圆脸、闭眼细眉，中央一束长深棕方尾胡须垂到下方，两侧短金带完整。',
    129: '可爱猫眼墨镜，宽深棕镜片、紫玉细框、外角各三根短上挑睫毛，镜下单独一点桃红吐舌。',
    130: '原创夜行者面罩：深紫包住下半脸，额边短玉绿布条、两枚银玉狭眼洞，中央小金菱扣；无动漫纹章。',
    131: '深靛玉短布口罩，横向小弧形布片、左右短系带，边缘细金线；只画布罩本体，无旧动漫徽记。',
    132: '圆角黑棕侠客眼镜，双透明浅玉镜片，外角稍上扬，窄金镜桥；造型比普通圆镜更方。',
    133: '银玉细边半面眼罩，双浅灰透明眼洞，中央深棕窄桥，两侧平直收尖，轻巧侠士配件。',
    134: '银白蝴蝶半面礼面，左右层叠玉叶翼，淡蓝杏眼洞，中央小暖金珠，边缘细金轮廓。',
    135: '华丽彩玉节庆面具，上方左右各一枚内卷螺旋角，左暖橙右紫青、中央翠玉鼻梁，下方左右细丝带完整。',
    136: '原创白玉无赖表情面具：上尖水滴云脸，挤皱小眉、小点眼和歪开小嘴，粉颊、额一小金豆；独立搞怪脸。',
    138: '传统节庆丑角面具：奶白圆脸、大朱红圆鼻、左右青蓝泪纹、彩玉三瓣小发冠，愉快笑口。',
    139: '原创白须武尊面具：象牙白长眉向左右卷起，暖肤小脸，闭眼沉稳，厚白八字胡与短圆白须，额间玉扣。',
    147: '足球样式小哨子：象牙白球形哨身带深玉绿多边斑、右下短吹口、小暖金挂孔，无球队标志。',
    148: '大号玉蓝游泳眼镜，两枚竖圆透明镜片、深青外框、镜腿向左右上挑，中央细金桥。',
    149: '一对小暖金菱形闪眼片，中央朱红小菱高光，两个左右分离，间距均匀；不加整脸。',
    151: '深玉蓝假面式双镜眼镜，两侧各一小叠羽叶突起，近圆透明镜片，细暖金镜桥。',
    152: '朱红圆框遮阳镜，两枚大圆浅琥珀镜片、窄细金桥，外框完整，不添加花瓣。',
    154: '象牙白弧形草莓口罩，中央一枚小朱红草莓和两片玉绿叶，左右细耳绳完整。',
    156: '冰蓝玉横向护目镜，两片扁椭圆镜片各两道浅白横高光，深青短镜腿、暖金小桥。',
    168: '两枚独立圆形深棕熊猫式眼周片，中心各一点玉金瞳高光，略外斜，保留成对小面饰功能。',
    169: '梦境幽面半面罩：深靛蓝盾形上宽下收，左右亮玉蓝菱眼窗，额中心暖金小葫芦，面壳圆润。',
    170: '爱慕表情小面饰：左右两个朱红心眼，中间下方小桃粉微笑嘴，整体成三件组合，不带完整头。',
    171: '原创幻术半面礼罩：象牙白半圆脸壳、单侧深玉眼洞、另一侧三瓣浅金云纹和短弯边，不作原骷髅。',
    172: '茶色小遮阳眼镜，两个扁椭圆棕玉镜片，朱铜细框，短平镜桥，横向轻巧。',
    173: '粉玉小猪鼻配件，桃粉椭圆鼻头有两个深棕竖鼻孔，左右短小圆耳扣；不画猪头。',
    174: '原创月白骷髅玩具面罩：圆滑白玉额壳、深棕圆眼洞、小玉鼻洞、三颗小方齿，淡蓝云边，顽皮而不血腥。',
    175: '一对发亮的深棕圆星星眼片，眼中各一大一小象牙白星光，细暖金外缘；两片大小一致。',
    176: '银玉修士下脸护饰：对称层叠白玉须叶、中央长菱玉片向下收尖，顶部左右小金接扣，独立下颌配件。',
    177: '桃粉小猪完整戏装面具，两个短尖耳、大圆白眼、中央椭圆鼻头、两侧粉颊，额顶一小玉叶。',
    178: '单侧朱红火焰眼纹，细长竖向S形，中央镂空一枚白玉水滴，底部两条短尖尾；只画眼纹。',
    180: '彩虹旋纹棒棒糖：圆糖面有粉、青玉、暖金三色清楚旋卷，左下短斜金棒，完整无框。',
    181: '小奶瓶口饰：象牙白短圆瓶、暖金奶嘴、桃粉瓶颈，瓶身两道玉绿色刻度与小叶标，不能画奶嘴单件。',
    182: '香肠式搞怪厚嘴唇：上下两片饱满朱桃红弧唇，中间深棕短缝，淡金细高光；独立嘴形不带脸。',
    183: '原创月灵祭礼面具：白玉椭圆脸、两个深棕圆眼洞，小玉叶形鼻尖，下边圆润收尖，额心细金月纹。',
    184: '单眼银玉飞羽眼罩，中央暖金圆镜片，四周三根不同长浅蓝玉羽，右下短系带；完整单眼道具。',
    185: '时尚奶嘴：一枚紫玉小圆护片、中心桃粉奶嘴、细暖金小环，和普通粉奶嘴配色及结构有区别。',
    186: '幽灵双镜：两枚深棕小圆镜片、上方象牙白飘云眉、左右三根细白云须，中间小暖金桥。',
    187: '困倦呼吸符号配件：三段大小递减象牙白弯折睡意气纹从右上到左下排列，像柔软折云，不写字母。',
    189: '小吸血鬼假牙口饰：一条细朱红唇边，两颗象牙白尖犬齿向下，牙齿分开，细金亮边。',
    191: '麋鹿戏装面具：暖橙圆脸、朱红大鼻、两根向上分叉的深棕鹿角，小椭圆眼，玉绿小耳坠。',
    192: '原创清雅戏师纸面具：浅桃肤椭圆脸、深棕整齐束发、清秀长眉眼、温和小闭嘴，额侧小玉花；无演员肖像。',
    193: '原创练拳道长纸面具：麦色方圆脸、短深棕立发、坚定粗眉、微张小口，侧颊一道暖金云纹；无演员肖像。',
    194: '暖金神秘面纱配件，左右短上扬固定翼，中间小玉珠，下方八条清楚细金垂链，末端小玉滴全保留。',
    195: '正邪对照面具：左半象牙白、右半深棕玉，左右两枚分别暖金和朱红杏眼，中央细金葫芦分界；圆润全脸壳。',
    196: '原创青玉鬼礼面：黄绿圆兽脸，两根短金角，粗弯眉、半闭眼、夸张宽笑露两颗小牙，额一小玉云纹。',
    197: '朱红小勋章胸饰，短V形红绳、象牙白圆牌，上印暖金小葫芦，朱红包边；不用原红十字。',
    198: '紫金小勋章，短V形暖金缎带、紫玉圆牌、中央金色小星叶，牌边细金框；和红章不同。',
    199: '男款情缘挂坠：短玉蓝双绳，一颗青蓝心形玉坠，中央小暖金亮点，细金包边。',
    200: '女款情缘挂坠：短桃红双绳，一颗桃粉心形玉坠，中央小暖金亮点，细金包边。',
    201: '玉蓝小肚兜胸饰，短V形蓝绳，下方方圆玉蓝布片，中间一枚白玉螺云纹，金色细边。',
    202: '桃红小肚兜胸饰，短V形红绳，下方方圆桃红布片，中间两枚白玉爱心点，暖金细边。',
    203: '粉桃草莓肚兜胸饰，顶部小玉绿绳，饱满梯形粉布片，中央一枚朱红草莓与玉绿叶，暖金短流苏。',
    204: '校服样式细领带，深朱红菱格窄长垂片、上方白玉领结片，尾端V形尖，点缀一小金葫芦扣。',
    205: '粉桃小蝴蝶领结，两侧圆润对称布结，中间一颗暖金珠，边缘玉白窄纹；不要变成长领带。',
    206: '单片玉绿遮叶配件，清楚的五瓣尖叶、中央细金主脉与短茎，正面小巧对称，不加人物。',
    208: '金奖圆牌，短朱红V形缎带、亮暖金圆牌，中央浅浮雕葫芦与云边，没有文字/奥运标志。',
    209: '银奖圆牌，短朱红V形缎带、浅银玉圆牌，中央小银白葫芦、细金边；必须明显银色。',
    210: '铜奖圆牌，短朱红V形缎带、暖红铜圆牌，中央小铜金葫芦、细深铜边；必须明显铜色。',
    211: '情缘左半配饰：象牙粉螺云弯翼长长伸向左上，右端一枚朱红左半心形玉，细金边，配对造型只画此左件。',
    212: '情缘右半配饰：象牙粉螺云弯翼长长伸向右上，左端一枚朱红右半心形玉，细金边，与左件镜向配对但独立绘画。',
    213: '双小兽护胸：左右并列两枚暖橙圆兽脸小甲片，中央短金连接扣，圆眼小鼻，小玉耳；不画内衣或身体。',
    214: '暖金小铃铛胸坠，顶部完整短弧深棕挂绳，圆铃身有一条清楚竖缝，底部小铃口。',
    215: '阴暗搞怪半脸面饰：浅桃小脸片，上额淡靛紫阴影，半闭无奈眼、小O嘴，右上三条深棕短竖线。',
    216: '原创守夜陶面具：象牙白圆壳、两个圆润深棕眼洞、两侧小玉绿点孔、额心暖金叶纹；无血痕或影视标志。',
    217: '短深棕雪茄形戏装道具，斜置左下到右上，尾端小朱红点，一缕细象牙白弯气向上；保持完整卡通器物。',
    218: '搞怪笑脸小面饰：上方两枚黑棕小墨镜片，下方一只象牙白宽笑口罩形弧片，细金外缘，无真人/作者特征。',
    219: '原创夜枭金属半面罩，双尖上翘的银玉外框、深棕两枚圆眼洞与玉蓝瞳，中央小金桥；不用蝙蝠影视外形。',
    220: '猫咪口鼻配件：中央一枚桃粉小三角鼻、左右各三根细深棕胡须，短而对称、末端完整。',
    221: '哼唱音符口饰：几枚轻盈玉绿暖金小音符由左下向右上漂，最下方一只很小桃粉噘嘴，所有小符号保留。',
    222: '单眼粉桃小花眼罩，五瓣朱粉花、中央暖金圆心，右侧完整细桃红绑带，左右功能清楚。',
    223: '单眼爱心眼罩：象牙白圆罩上朱红小心，左右各两段细深棕绑绳，罩壳略斜；完整留绳。',
    224: '怪相表情面饰：两只外斜大圆眼、中央小深棕鼻与歪歪露齿笑，桃粉短脸片和红晕；不画整头。',
    225: '伤心表情面饰：左右一对黑棕大泪眼，下方两颗清楚玉蓝泪滴，中间小愁嘴，桃粉脸片；眼泪不可丢。',
    226: '原创金橙旋云整面具，圆壳上三段宽螺旋云纹汇向偏左下的朱红小眼孔，细玉边；无动漫衣纹或标记。',
    227: '龇牙大笑口部面饰：浅桃短脸片，双闭笑眼，上下大弧唇间清楚一排七颗象牙白方牙，细深棕牙缝。',
    228: '单枚额心第三眼光饰：一颗小暖金竖眼形玉珠，中心朱橙小瞳，周围三条细象牙白短光，不能变成完整眼镜。',
    229: '厚片青玉大圆近视眼镜，两个圆镜片有轻柔玉蓝折光，细深棕镜桥、外缘暖金小接扣。',
}


def own_module(name, path):
    spec = util.spec_from_file_location(name, ROOT / path)
    result = util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


codec = own_module('mouth_native_codec', 'scripts/native-ui-format.py')
catalog = own_module('mouth_inert_catalog', 'scripts/native-ui-catalog-brand.py')
fit_base = own_module('mouth_existing_visible_fit', 'scripts/build-native-emotion-static.py')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def ref(path):
    path = path.resolve(strict=True)
    require(path.is_relative_to(ROOT), 'Mouth reference escaped repository')
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def save(path, data, check=False):
    resolved = path.resolve()
    require(resolved.is_relative_to(HERE.resolve()) or resolved in (DOC.resolve(), DOC.with_suffix('.md').resolve()),
            'Mouth output escaped isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        require(not parent.exists() or not (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()),
                'Mouth output traverses link')
    if check:
        require(path.read_bytes() == data, 'Read-only mouth replay differs: ' + path.name)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, value, check=False):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8'), check)


def save_png(path, picture, check=False):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        require((actual.mode, actual.size, actual.tobytes()) == (picture.mode, picture.size, picture.tobytes()),
                'Mouth PNG pixel/mode/extent replay differs')


def catalog_evidence(archive):
    output = defaultdict(list)
    for name in catalog.MODULES:
        for extension in ('pyc', 'py'):
            member = PREFIX + f'object/{name}.{extension}'
            raw = archive.read(member)
            if extension == 'pyc':
                tree, _, analysis = catalog.source_analysis(name, raw)
                stores, _ = catalog.literal_tables(tree)
                version = 163
            else:
                stores, analysis = catalog.analyze_source(name, raw)
                version = 848
            table = next(s['node'] for s in stores if s['name'] == catalog.MODULES[name]['table'])
            for row_index, (key, row) in enumerate(table['pairs']):
                values = [v['value'] for v in row['children']]
                if values[0] != b'mouth':
                    continue
                require(type(values[1]) is int and type(values[2]) is bytes and type(values[3]) is bytes,
                        'Catalog mouth schema differs')
                output[values[1]].append({'catalogId': key['value'], 'table': analysis['table'], 'rowIndex': row_index,
                                          'name': values[2].decode('gbk'), 'description': values[3].decode('gbk'),
                                          'sourceArchiveMember': member, 'sourceSha256': sha(raw), 'literalVersion': version,
                                          'resourceCategoryField0': 'mouth', 'resourceNumberField1': values[1],
                                          'mapping': 'Explicit category+resource number tuple, not merchandise-ID filename inference'})
    return output


def contact(classes, path, check=False, cols=6):
    width, height = 234, 218
    sheet = Image.new('RGB', (width * cols, height * ((len(classes) + cols - 1) // cols)), '#eee8dc')
    draw = ImageDraw.Draw(sheet)
    for ordinal, record in enumerate(classes):
        left, top = ordinal % cols * width, ordinal // cols * height
        picture = Image.open(ROOT / record['sourcePng']['file']).convert('RGBA')
        scale = min(4, 190 / picture.width, 160 / picture.height)
        picture = picture.resize((max(1, round(picture.width * scale)), max(1, round(picture.height * scale))), Image.Resampling.NEAREST)
        sheet.paste(picture, (left + (width - picture.width) // 2, top + 29 + (160 - picture.height) // 2), picture)
        first = record['positions'][0]
        draw.text((left + 5, top + 4), f'C{record["classIndex"]:03} mouth{first["resourceNumber"]} f{first["frameIndex"]}', fill='#244c41')
        draw.text((left + 5, top + 195), f'{record["size"]} aliases:{len(record["positions"])} offset:{first["frameOffset"]}', fill='#244c41')
    save_png(path, sheet, check)
    return ref(path)


def sources(check=False):
    with ARCHIVE.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == ARCHIVE_SHA, 'Pinned ZIP changed')
    existing_paths = set()
    existing_records = []
    for folder in ('inventory-v1', 'inventory-phases-v1'):
        path = ROOT / f'assets/native-client-ui/{folder}/manifest.json'
        manifest = json.loads(path.read_bytes())
        for item in manifest['items']:
            native = item['nativePath']
            if '/mouth/' in native:
                existing_paths.add(native)
                existing_records.append({'nativePath': native, 'itemId': item['itemId'], 'manifest': ref(path)})
    require(existing_paths == {f'res/uiRes/icon/mouth/mouth{i}.img' for i in EXCLUDED}, 'Existing mouth exclusion set changed')
    resources, classes, by_rgba = [], [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        semantics = catalog_evidence(archive)
        entries = []
        for member in archive.namelist():
            match = re.fullmatch(re.escape(PREFIX) + r'res/uiRes/icon/mouth/mouth([0-9]+)\.img', member)
            if match:
                entries.append((int(match.group(1)), member))
        require(len(entries) == 145 and len({number for number, _ in entries}) == 145, 'Fixed source mouth resource census changed')
        for number, member in sorted(entries):
            native = member[len(PREFIX):]
            if native in existing_paths:
                continue
            original = archive.read(member)
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            require(metadata['strictDeclaredStructureAccepted'] and not metadata.get('trailingByteLength', 0),
                    'Unsupported mouth DIMG source')
            positions = []
            for frame in metadata['frames']:
                position = {'nativePath': native, 'resourceNumber': number, 'frameIndex': frame['index'],
                            'empty': frame['empty'], 'frameOffset': frame.get('frameOffset'), 'classIndex': None}
                if not frame['empty']:
                    picture = codec.decode_native_frame(original, frame)
                    key = (picture.size, sha(picture.tobytes()))
                    if key not in by_rgba:
                        index = len(classes)
                        by_rgba[key] = index
                        png = HERE / 'source-decoded' / f'class-{index:03}.png'
                        save_png(png, picture, check)
                        save_json(Path(str(png) + '.source.json'), {
                            'schemaVersion': 1, **ref(png), 'referenceOnly': True, 'notRuntimeArt': True,
                            'sourceArchiveSha256': ARCHIVE_SHA, 'sourceArchiveMember': member,
                            'sourceContainerSha256': sha(original), 'nativePath': native,
                            'sourceFrame': frame, 'decodedRgbaSha256': key[1],
                            'operation': 'Exact native RGBA decode as structure/semantic evidence only',
                            'sourceCodeExecuted': False, 'sourceAlphaUsedToMaskOwnArt': False}, check)
                        classes.append({'classIndex': index, 'size': list(picture.size), 'decodedRgbaSha256': key[1],
                                        'sourcePng': ref(png), 'positions': [],
                                        'alphaExtrema': list(picture.getchannel('A').getextrema())})
                    position['classIndex'] = by_rgba[key]
                    classes[position['classIndex']]['positions'].append(position.copy())
                positions.append(position)
            resources.append({'nativePath': native, 'resourceNumber': number, 'sourceArchiveMember': member,
                              'sourceSha256': sha(original), 'sourceBytes': len(original), 'metadata': metadata,
                              'positions': positions, 'catalogSemanticEvidence': semantics.get(number, []),
                              'scope': 'Inventory icon states only; no world actor attachment or timing inference'})
    require(len(resources) == 139, 'Remaining source mouth resource census changed')
    contacts = [contact(classes[start:start + 24], HERE / f'source-contact-{start // 24 + 1:02}.png', check,
                        5 if start == 120 else 6)
                for start in range(0, len(classes), 24)]
    source = {'schemaVersion': 1, 'id': 'native-mouth-extra-v1', 'sourceArchive': ref(ARCHIVE),
              'excludedExistingSix': existing_records, 'sourceResourceCount': len(resources),
              'declaredFramePositions': sum(len(r['positions']) for r in resources),
              'decodedNonemptyPositions': sum(not p['empty'] for r in resources for p in r['positions']),
              'independentRgbaClasses': len(classes), 'resources': resources, 'uniqueRgbaClasses': classes,
              'sourceContacts': contacts, 'aliasPolicy': 'Only exact decoded size+complete RGBA match; offsets remain per position',
              'sourceAlphaUsedToMaskOwnArt': False, 'originalProgramsExecuted': False,
              'nativeRuntimeVerified': False, 'visualAccepted': False, 'sourceFrameDurationMs': None,
              'worldArtOrAttachmentCompleted': False, 'pillowVersion': PILLOW_VERSION}
    save_json(HERE / 'source-records.json', source, check)
    return source


def jobs(source, check=False, documentation=True):
    require(set(DESIGNS) == {r['resourceNumber'] for r in source['resources']}, 'Observed source design coverage differs')
    style_paths = [ROOT / 'references/image/01-mail-event.png', ROOT / 'references/image/team-ui-v2.png']
    resource_by_number = {r['resourceNumber']: r for r in source['resources']}
    generated_jobs = []
    for batch, start in enumerate(range(0, 139, 24), 1):
        cells = source['uniqueRgbaClasses'][start:start + 24]
        columns, rows = (5, 4) if batch == 6 else (6, 4)
        descriptions, mappings = [], []
        for slot, item in enumerate(cells):
            number = item['positions'][0]['resourceNumber']
            source_row = resource_by_number[number]
            mappings.append({'cellIndex': slot, 'row': slot // columns, 'column': slot % columns,
                             'classIndex': item['classIndex'], 'nativePath': source_row['nativePath'],
                             'resourceNumber': number, 'sourceFrameIndex': 0,
                             'observedOwnDesign': DESIGNS[number], 'catalogEvidence': source_row['catalogSemanticEvidence']})
            descriptions.append(f'格{slot + 1}（第{slot // columns + 1}行第{slot % columns + 1}列）：{DESIGNS[number]}')
        empty = list(range(len(cells), columns * rows))
        prompt = (f'制作一张原创“灵葫大作战”道家Q版库存面饰小道具透明图集，严格{columns}列×{rows}行等分网格，'
                  f'行优先共{len(cells)}个独立主体。每格只画下面指定的一件道具或完整组合，组合里的耳绳、音符、心、气圈等附属物不能漏。'
                  '前两张参考仅作本项目邮件/组队的统一温润玉色手绘风格：圆润清楚轮廓，象牙白、玉绿、暖金点缀，深棕细描边，桃粉/朱红/紫玉等按各格物件使用。'
                  '第三张源联系图只用于物件功能、方向、数量和轮廓大小关系，不复制原像素、原Alpha、示范佩戴者、旧蓝色卡框、品牌文字、动漫/影视/真人造型。'
                  '本图全部为全新设计的独立可穿戴小面饰、面具或胸饰；不要画全身人物、手、陈列底座、卡片框或任何画面背景。'
                  '所有格背景必须真正Alpha=0透明，不画棋盘、不画纸张、渐变、阴影地面或棕色雾；无格线、无编号、无任何文字。'
                  '每一格四边至少留24像素完全透明宽边（目标1536级图片建议36像素），主体与所有附属物完整在本格内，格间透明沟槽连通，绝不能跨格。'
                  '每格使用相近视觉占比，细长烟杆/须线/垂链及小独立附件保持清楚，不能把所有道具画成同一个脸。\n' + '\n'.join(descriptions))
        if empty:
            prompt += '\n最后第20格（第4行第5列）必须完全空白透明，不能添加第20个道具、背景或小点。'
        contact_path = HERE / f'source-contact-{batch:02}.png'
        paths = [*style_paths, contact_path]
        input_args = {'prompt': prompt, 'referenced_image_paths': [str(p.resolve()) for p in paths],
                      'transparent_background': True}
        name = f'mouth-{batch:02}'
        save(HERE / f'prompt-{name}-v1.txt', (prompt + '\n').encode('utf-8'), check)
        generated_jobs.append({'id': name, 'grid': {'columns': columns, 'rows': rows, 'order': 'row-major'},
                               'subjectCount': len(cells), 'emptyCellIndices': empty,
                               'alphaBoundaryThreshold': 8, 'minimumTransparentMarginPixelsRequested': 24,
                               'motherFile': f'assets/native-client-ui/mouth-extra-v1/mother-{name}-v1.png',
                               'input': input_args, 'references': [ref(p) for p in paths], 'cells': mappings,
                               'generationPerformed': False})
    output = {'schemaVersion': 1, 'id': 'native-mouth-extra-v1', 'sourceRecords': ref(HERE / 'source-records.json'),
              'resourceCount': 139, 'positions': 139, 'independentPaintedCells': 139,
              'sourceReview': 'All six source contacts actually inspected; designs retain function and replace third-party identities',
              'jobCount': len(generated_jobs), 'jobs': generated_jobs,
              'actualGenerationRoute': 'root built-in image_gen only; this file is a request, not generation evidence',
              'nativeRuntimeVerified': False, 'visualAccepted': False, 'worldAttachmentVerified': False}
    save_json(HERE / 'imagegen-jobs.json', output, check)
    if documentation:
        save_json(DOC, {'id': source['id'], 'sourceRecords': ref(HERE / 'source-records.json'),
                        'resourceCount': 139, 'positions': 139, 'uniqueRgbaClasses': 139,
                        'originalProgramsExecuted': False, 'newArtCompleted': False,
                        'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
        save(DOC.with_suffix('.md'), ('# 剩余嘴饰库存图标\n\n固定源145路径，排除既有6项后，本批139资源/139非空原位/139独立完整RGBA，无多状态和可合并源别名。'
         '逐文件SHA、全部DIMG结构、原offset、原pixelMode及version848源码的明确mouth字典映射见 source-records.json；'
         'PYC163使用mask类别，没有推定它与mouth是源别名。'
         '已实际看完6张源联系图，imagegen-jobs.json 共6张待真实生成图集，前5张各24主体，末张19主体+第20格空白透明。'
         '原蓝框、示范佩戴者和第三方/IP形象重新设计；原Alpha不用于生成或遮罩。\n\n'
         '仅库存icon；世界挂点、人物佩戴动作、原时序、原生实际画面与用户验收均未完成。当前尚未生成/导出新画稿，不使用静图伪造原状态。\n').encode('utf-8'), check)
    return output


def evidence(seed):
    """Verify every reachable local record, including intermediate sidecars."""
    verified, expanded = {}, set()
    def add(name, expected=None):
        path = Path(name)
        if not path.is_absolute():
            path = ROOT / path
        path = path.resolve()
        if not path.is_relative_to(ROOT):
            return  # Host original output path is retained, never relabelled.
        record = ref(path)
        require(expected is None or record['sha256'] == expected, 'Paint evidence SHA mismatch: ' + record['file'])
        previous = verified.setdefault(record['file'], record)
        require(previous == record, 'Conflicting paint evidence identity')
        if record['file'] in expanded:
            return
        expanded.add(record['file'])
        if path.suffix == '.json':
            visit(json.loads(path.read_bytes()))
        elif path.suffix.lower() == '.png':
            for suffix in ('.source.json', '.provenance.json', '.generation.json'):
                sidecar = Path(str(path) + suffix)
                if sidecar.is_file():
                    add(sidecar)
    def visit(value):
        if isinstance(value, dict):
            if isinstance(value.get('file'), str):
                add(value['file'], value.get('sha256'))
            for key, child in value.items():
                if key in ('file', 'sha256'):
                    continue
                if isinstance(child, str) and key in ('generationRecord', 'provenance', 'sourceRecord', 'sourceProvenanceRecord',
                                                       'editedFrom', 'editedFromGenerationRecord'):
                    add(child)
                else:
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(seed)
    return [verified[key] for key in sorted(verified)]


def current_selection_path():
    final = HERE / 'master-selection-final.json'
    return final if final.is_file() else HERE / 'master-selection.json'


def chosen_master(job):
    selection_path = current_selection_path()
    relative = job['motherFile']
    if selection_path.is_file():
        selection = json.loads(selection_path.read_bytes())
        require(set(selection['selected']) <= {f'mouth-{i:02}' for i in range(1, 7)}, 'Unexpected mouth master selection')
        relative = selection['selected'].get(job['id'], relative)
        if isinstance(relative, dict):
            relative = relative['file']
    path = ROOT / relative
    require(path.resolve().is_relative_to(HERE.resolve()) and path.suffix == '.png', 'Selected mouth master outside batch')
    return path


def single_half_repairs():
    """Two actual host-image cutouts override only source classes120/121.

    The19-subject v3 has a failed real matte and is reference evidence only.
    Never infer a mask or erase its background in code.
    """
    request_path = HERE / 'imagegen-half-heart-single-jobs.json'
    require(request_path.is_file(), 'Two true half-heart cutout requests required')
    request = json.loads(request_path.read_bytes())
    require([job['resourceNumber'] for job in request['jobs']] == [211, 212], 'Half-heart repair scope differs')
    selection_path = HERE / 'cell-repair-selection.json'
    selection = json.loads(selection_path.read_bytes())['selected'] if selection_path.is_file() else {}
    pictures, reports, verified = {}, [], {}
    for job in request['jobs']:
        number = job['resourceNumber']
        relative = selection.get(str(number), job['motherFile'])
        path = ROOT / relative
        require(path.resolve().is_relative_to(HERE.resolve()) and path.suffix == '.png', 'Half repair outside batch')
        generation_path = Path(str(path) + '.generation.json')
        generation = json.loads(generation_path.read_bytes())
        image_record, generation_record = ref(path), ref(generation_path)
        require(generation['file'] == image_record['file'] and generation['sha256'] == image_record['sha256'] and
                generation['tool'] == 'image_gen.imagegen' and generation['route'] == 'builtin' and
                generation['art_source'] == 'host_image' and generation.get('generationCount') == 1,
                'Half-heart actual image generation identity differs')
        input_args = json.loads((ROOT / generation['submission']['file']).read_bytes())['input']
        require(input_args['transparent_background'] is True, 'Half-heart true transparency not actually requested')
        if relative == job['motherFile']:
            require(input_args == job['input'], 'Actual single-subject repair differs from exact request')
        for item in evidence({'generationRecord': generation_record, 'sourceRecord': job['sourceProvenance']}):
            previous = verified.setdefault(item['file'], item)
            require(previous == item, 'Conflicting half-heart lineage')
        image = Image.open(path)
        require(image.mode == 'RGBA' and min(image.size) >= 512 and generation['nativeSize'] == list(image.size),
                'Single-subject repair is not actual sufficient-size RGBA')
        alpha = image.getchannel('A')
        bounds = alpha.point(lambda v: 255 if v >= 8 else 0).getbbox()
        margins = [bounds[0], bounds[1], image.width - bounds[2], image.height - bounds[3]] if bounds else None
        bands = []
        for name, rect in (('left', (0, 0, 24, image.height)), ('top', (0, 0, image.width, 24)),
                           ('right', (image.width - 24, 0, image.width, image.height)),
                           ('bottom', (0, image.height - 24, image.width, image.height))):
            band = alpha.crop(rect)
            bands.append({'side': name, 'rectLTRB': list(rect), 'maximumAlpha': band.getextrema()[1],
                          'alpha8PixelCount': sum(band.histogram()[8:])})
        passed = (alpha.getextrema()[0] == 0 and alpha.getextrema()[1] >= 200 and bounds is not None and
                  min(margins) >= 24 and all(band['alpha8PixelCount'] == 0 for band in bands))
        report = {'resourceNumber': number, 'sourceClassIndex': job['classIndex'], 'master': image_record,
                  'generationRecord': generation_record, 'actualSize': list(image.size),
                  'alphaExtrema': list(alpha.getextrema()), 'visibleAlpha8BBox': list(bounds) if bounds else None,
                  'visibleMarginsLTRB': margins, 'outer24pxBands': bands, 'passed': passed,
                  'sourceV3WhiteMatteNotReused': True, 'allRawPixelsRetained': True, 'backgroundKeyedInCode': False,
                  'largestComponentSelection': False, 'semanticUserAcceptance': False}
        reports.append(report)
        if passed:
            pictures[job['classIndex']] = (image.copy(), {'jobId': job['id'], 'cellIndex': 0,
                         'sourceRectLTRB': [0, 0, image.width, image.height], 'master': image_record,
                         'generationRecord': generation_record, 'visibleAlpha8BBox': list(bounds),
                         'observedOwnDesign': DESIGNS[number], 'singleSubjectModelRepair': True,
                         'overridesOnlySourceClass': job['classIndex'], 'sourceProvenance': job['sourceProvenance']})
    return pictures, reports, [verified[key] for key in sorted(verified)]


def gate_jobs(plan):
    """Read-only raw-pixel ownership gate; failure never edits/masks paint."""
    reports, cells, files = [], {}, {}
    for job in plan['jobs']:
        path = chosen_master(job)
        generated_path = Path(str(path) + '.generation.json')
        generated = json.loads(generated_path.read_bytes())
        master = ref(path)
        require(generated['file'] == master['file'] and generated['sha256'] == master['sha256'], 'Master generation identity differs')
        require(generated['tool'] == 'image_gen.imagegen' and generated['route'] == 'builtin' and
                generated['art_source'] == 'host_image', 'Mouth paint must have true built-in image evidence')
        require(generated.get('generationCount') == 1, 'Each recorded mouth image must represent one actual generation call')
        generation_record = ref(generated_path)
        verified = evidence({'generationRecord': generation_record})
        for entry in verified:
            previous = files.setdefault(entry['file'], entry)
            require(previous == entry, 'Conflicting upstream evidence')
        submission = generated.get('submission')
        require(isinstance(submission, dict), 'Actual mouth submission record missing')
        submitted = json.loads((ROOT / submission['file']).read_bytes())['input']
        require(submitted.get('transparent_background') is True, 'Actual submission did not request true transparency')
        # A v2 repair has its own real prompt and edit-source lineage. For the
        # original v1, exact generated input must equal the actual planned job.
        if path == ROOT / job['motherFile']:
            require(submitted == job['input'], 'Original mouth submission differs from exact job input')
        else:
            require(any(key in generated for key in ('editSource', 'editSources', 'repairOf', 'derivedFrom', 'editedFrom')),
                    'Replacement mouth master lacks actual edit-source lineage')
        image = Image.open(path)
        require(image.mode == 'RGBA' and min(image.size) >= 700 and image.getchannel('A').getextrema()[0] == 0,
                'Mouth master lacks RGBA transparent exterior or sufficient raw size')
        require(generated.get('nativeSize') == list(image.size), 'Recorded mouth master extent differs')
        columns, rows = job['grid']['columns'], job['grid']['rows']
        nominal_x = [image.width * i // columns for i in range(columns + 1)]
        nominal_y = [image.height * i // rows for i in range(rows + 1)]
        cuts_x, cuts_y = nominal_x, nominal_y
        ownership_path = HERE / 'ownership-cuts-final.json'
        if not ownership_path.is_file():
            ownership_path = HERE / 'ownership-cuts-v2.json'
        ownership_record = None
        if ownership_path.is_file():
            policy = json.loads(ownership_path.read_bytes())
            require(policy['threshold'] == 8 and policy['minimumPerCellVisibleMargin'] == 24,
                    'Ownership corridor threshold/margin differs')
            require(policy['selection'] == ref(current_selection_path()), 'Ownership selection evidence changed')
            selected = policy['masters'][job['id']]
            require(selected['master'] == master and selected['actualSize'] == list(image.size) and selected['grid'] == job['grid'],
                    'Explicit ownership cuts are for another actual mother')
            cuts_x, cuts_y = selected['x']['cuts'], selected['y']['cuts']
            ownership_record = ref(ownership_path)
        require(len(cuts_x) == columns + 1 and len(cuts_y) == rows + 1 and
                cuts_x[0] == cuts_y[0] == 0 and cuts_x[-1] == image.width and cuts_y[-1] == image.height and
                all(a < b for cuts in (cuts_x, cuts_y) for a, b in zip(cuts, cuts[1:])), 'Invalid ownership cut sequence')
        alpha = image.getchannel('A')
        gutters, margin_bands, failures = [], [], []
        for axis, cuts in (('x', cuts_x), ('y', cuts_y)):
            extent = image.width if axis == 'x' else image.height
            for cut in cuts:
                lo, hi = max(0, cut - 1), min(extent, cut + 2)
                rect = (lo, 0, hi, image.height) if axis == 'x' else (0, lo, image.width, hi)
                strip = alpha.crop(rect)
                visible_count = sum(strip.histogram()[8:])
                value = {'axis': axis, 'boundary': cut, 'stripLTRB': list(rect),
                         'maximumAlpha': strip.getextrema()[1], 'alpha8PixelCount': visible_count}
                gutters.append(value)
                if visible_count:
                    failures.append({'id': 'visible-grid-gutter', **value})
                margin_lo, margin_hi = max(0, cut - 24), min(extent, cut + 24)
                margin_rect = (margin_lo, 0, margin_hi, image.height) if axis == 'x' else (0, margin_lo, image.width, margin_hi)
                margin_strip = alpha.crop(margin_rect)
                count = sum(margin_strip.histogram()[8:])
                band = {'axis': axis, 'boundary': cut, 'stripLTRB': list(margin_rect),
                        'stripWidthPixels': margin_hi - margin_lo, 'maximumAlpha': margin_strip.getextrema()[1],
                        'visibleThreshold': 8, 'alpha8PixelCount': count,
                        'meaning': '48px interior corridor or24px outer border; proves24px on both owned cell sides'}
                margin_bands.append(band)
                if count:
                    failures.append({'id': 'visible-48px-margin-corridor', **band})
        cell_audits = []
        for slot in range(columns * rows):
            row, column = divmod(slot, columns)
            rect = (cuts_x[column], cuts_y[row], cuts_x[column + 1], cuts_y[row + 1])
            picture = image.crop(rect)
            cell_alpha = picture.getchannel('A')
            visible = cell_alpha.point(lambda v: 255 if v >= 8 else 0).getbbox()
            is_empty = slot in job['emptyCellIndices']
            item = {'cellIndex': slot, 'rectLTRB': list(rect), 'visibleAlpha8BBox': list(visible) if visible else None,
                    'emptyPlanned': is_empty, 'maximumAlpha': cell_alpha.getextrema()[1],
                    'lowAlpha1To7Pixels': sum(cell_alpha.histogram()[1:8])}
            if is_empty:
                if visible:
                    failures.append({'id': 'extra-art-in-empty-cell', **item})
            elif visible is None or cell_alpha.getextrema()[1] < 200:
                failures.append({'id': 'missing-independent-subject', **item})
            else:
                margins = [visible[0], visible[1], picture.width - visible[2], picture.height - visible[3]]
                item['visibleMarginsLTRB'] = margins
                if min(margins) < 24:
                    failures.append({'id': 'visible-cell-margin-below-24px', **item})
                mapping = job['cells'][slot]
                cells[mapping['classIndex']] = (picture.copy(), {'jobId': job['id'], 'cellIndex': slot,
                      'sourceRectLTRB': list(rect), 'master': master, 'generationRecord': generation_record,
                      'visibleAlpha8BBox': list(visible), 'observedOwnDesign': mapping['observedOwnDesign']})
            cell_audits.append(item)
        report = {'jobId': job['id'], 'master': master, 'generationRecord': generation_record,
                  'actualSize': list(image.size), 'alphaExtrema': list(alpha.getextrema()), 'threshold': 8,
                  'grid': job['grid'], 'ownershipCutsX': cuts_x, 'ownershipCutsY': cuts_y,
                  'nominalEqualFractionCutsX': nominal_x, 'nominalEqualFractionCutsY': nominal_y,
                  'ownershipCutOffsetsX': [a - b for a, b in zip(cuts_x, nominal_x)],
                  'ownershipCutOffsetsY': [a - b for a, b in zip(cuts_y, nominal_y)],
                  'explicitOwnershipPolicy': ownership_record, 'cutsAreNotWorldAttachmentOffsets': True,
                  'gutters': gutters, 'transparentMarginBands': margin_bands, 'cells': cell_audits, 'failures': failures,
                  'passed': not failures, 'rawPixelsEdited': False, 'largestComponentSelection': False,
                  'originalCellRetained': True, 'backgroundKeyedOrPaintedOut': False}
        reports.append(report)
    repair_reports = []
    if any(job['id'] == 'mouth-06' for job in plan['jobs']):
        repaired, repair_reports, repair_evidence = single_half_repairs()
        cells.update(repaired)
        for item in repair_evidence:
            previous = files.setdefault(item['file'], item)
            require(previous == item, 'Conflicting final single-subject evidence')
    return cells, {'schemaVersion': 1, 'id': 'native-mouth-extra-v1', 'masters': reports,
                   'singleSubjectRepairs': repair_reports,
                   'allMastersPassed': all(r['passed'] for r in reports) and all(r['passed'] for r in repair_reports),
                   'verifiedPaintEvidenceFiles': [files[key] for key in sorted(files)],
                   'rawPixelsEdited': False, 'largestComponentSelection': False,
                   'visualAccepted': False, 'nativeRuntimeVerified': False}


def native_contacts(items, check):
    records = []
    for start in range(0, len(items), 24):
        page = items[start:start + 24]
        cols, cell_w, cell_h = 6, 234, 352
        sheet = Image.new('RGB', (cols * cell_w, ((len(page) + cols - 1) // cols) * cell_h), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for slot, item in enumerate(page):
            x, y = slot % cols * cell_w, slot // cols * cell_h
            draw.rectangle((x, y + 176, x + cell_w - 1, y + cell_h - 1), fill='#183e37')
            picture = Image.open(ROOT / item['frames'][0]['file']).convert('RGBA')
            enlarged = picture.resize((picture.width * 2, picture.height * 2), Image.Resampling.NEAREST)
            for top, color in ((y, '#244c41'), (y + 176, '#fff2da')):
                draw.text((x + 5, top + 4), f'mouth{item["resourceNumber"]} native1x +2x', fill=color)
                sheet.paste(picture, (x + 8, top + 41), picture)
                sheet.paste(enlarged, (x + 86, top + 25), enlarged)
                draw.text((x + 5, top + 158), f'{picture.width}x{picture.height} off={item["frames"][0]["frameOffset"]}', fill=color)
        path = HERE / f'contact-native-light-dark-{start // 24 + 1:02}.png'
        save_png(path, sheet, check)
        records.append(ref(path))
    return records


def export(source, plan, check=False):
    cells, audit = gate_jobs(plan)
    require(audit['allMastersPassed'], 'Raw mouth gate failed: ' + json.dumps({
        'atlases': [{'id': r['jobId'], 'failures': r['failures']} for r in audit['masters'] if not r['passed']],
        'singleSubjectRepairs': [r for r in audit['singleSubjectRepairs'] if not r['passed']]}, ensure_ascii=False))
    require(len(cells) == 139, 'All 139 independent painted cells required')
    save_json(HERE / 'master-grid-audit.json', audit, check)
    contract = {'schemaVersion': 1, 'id': source['id'], 'sourceArchiveSha256': ARCHIVE_SHA,
                'sourceRecords': ref(HERE / 'source-records.json'), 'items': source['resources'],
                'sourceTimingVerified': False, 'nativeRuntimeVerified': False, 'providedClientMutated': False}
    save_json(HERE / 'source-contract.json', contract, check)
    items, own_native_keys = [], set()
    with zipfile.ZipFile(ARCHIVE) as archive:
        for original in source['resources']:
            native = original['metadata']['frames'][0]
            require(len(original['positions']) == 1 and not native['empty'], 'Single-position mouth scope changed')
            class_index = original['positions'][0]['classIndex']
            picture, origin = cells[class_index]
            cell_path = HERE / 'painted-cells' / f'class-{class_index:03}.png'
            save_png(cell_path, picture, check)
            provenance = Path(str(cell_path) + '.provenance.json')
            source_class = source['uniqueRgbaClasses'][class_index]
            source_record = Path(str(ROOT / source_class['sourcePng']['file']) + '.source.json')
            save_json(provenance, {'schemaVersion': 1, **ref(cell_path), 'derivedFrom': origin['master'],
                       'generationRecord': origin['generationRecord'], 'sourceRecord': ref(source_record),
                       'operation': {'type': 'complete raw RGBA ownership cell crop', **origin,
                                     'allComponentsRetained': True, 'largestComponentSelection': False,
                                     'sourceAlphaReused': False, 'pixelsEdited': False},
                       'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            fitted, operation = fit_base.visible_fit_full_cell(picture, (native['width'], native['height']))
            raw = archive.read(original['sourceArchiveMember'])
            require(sha(raw) == original['sourceSha256'], 'Pinned mouth source SHA differs')
            encoded, _, decoded = codec.replace_frames(raw, {0: fitted})
            start, end = native['pixelDataOffset'], native['pixelDataOffset'] + native['pixelByteLength']
            require(raw[:start] == encoded[:start] and raw[end:] == encoded[end:] and len(raw) == len(encoded),
                    'Mouth nonpixel bytes changed')
            after_metadata, _ = codec.reader.inspect_dimg(encoded, metadata_only=True)
            metadata_expected = copy.deepcopy(original['metadata'])
            # SHA metadata is the only metadata field dependent on paint bytes.
            metadata_expected['sha256'] = sha(encoded)
            metadata_expected['frames'][0]['encodedPixelSha256'] = sha(encoded[start:end])
            require(after_metadata == metadata_expected, 'Mouth geometry/mode/offset/nonpixel metadata differs')
            require(len(decoded) == 1 and decoded[0][0] == native, 'Mouth source frame structure differs')
            decoded_picture = decoded[0][1]
            require(decoded_picture.tobytes() == codec.decode_native_frame(encoded, native).tobytes(), 'Native mouth pixel roundtrip differs')
            require(decoded_picture.getchannel('A').getextrema()[0] == 0 and decoded_picture.getchannel('A').getextrema()[1] >= 8,
                    'Native mouth lost transparent visible subject')
            require(encoded != raw and zlib.decompress(zlib.compress(encoded)) == encoded, 'Mouth replacement/compression proof failed')
            key = (decoded_picture.size, sha(decoded_picture.tobytes()))
            require(key not in own_native_keys, 'Different original mouth RGBA classes collapsed to identical native art')
            own_native_keys.add(key)
            patch_path = HERE / 'patch' / original['nativePath']
            decoded_path = HERE / 'decoded' / f'mouth{original["resourceNumber"]}-00.png'
            save(patch_path, encoded, check)
            save_png(decoded_path, decoded_picture, check)
            frame = {**ref(decoded_path), 'index': 0, 'sourceFrameIndex': 0, 'empty': False,
                     'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                     'frameOffset': native['frameOffset'], 'decodedRgbaSha256': key[1],
                     'alphaExtrema': list(decoded_picture.getchannel('A').getextrema()),
                     'decodedVisibleAlpha8BBox': list(decoded_picture.getchannel('A').point(lambda v: 255 if v >= 8 else 0).getbbox()),
                     'derivedFrom': {**ref(cell_path), 'provenance': ref(provenance), **origin},
                     'operation': operation, 'sourceFrameDurationMs': None}
            verified = evidence({'provenance': ref(provenance)})
            items.append({**ref(patch_path), 'nativePath': original['nativePath'], 'resourceNumber': original['resourceNumber'],
                          'sourceSha256': original['sourceSha256'], 'sourceLoose': True, 'sourcePacked': False,
                          'sourceDeclaredCanvas': original['metadata']['declaredCanvas'], 'frames': [frame],
                          'verifiedPaintEvidenceFiles': verified, 'catalogSemanticEvidence': original['catalogSemanticEvidence'],
                          'technicalFormatVerified': True, 'nonpixelSourceBytesPreserved': True,
                          'sourceFrameOrderPreserved': True, 'nativeEncodedRoundTripVerified': True,
                          'sourceAlphaReused': False, 'sourcePixelsReused': False,
                          'nativeTimingVerified': False, 'sourceFrameDurationMs': None,
                          'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    previews = native_contacts(items, check)
    generation_records = [entry for entry in audit['verifiedPaintEvidenceFiles'] if entry['file'].endswith('.png.generation.json')]
    generation_calls = 0
    for entry in generation_records:
        history = json.loads((ROOT / entry['file']).read_bytes())
        require(history.get('tool') == 'image_gen.imagegen' and history.get('generationCount') == 1,
                'Upstream generation-call evidence differs')
        generation_calls += history['generationCount']
    initial_gate_path = HERE / 'raw-master-gate-v1.json'
    initial_gate = json.loads(initial_gate_path.read_bytes()) if initial_gate_path.is_file() else None
    initial_failures = [{'jobId': r['jobId'], 'gutterFailures': sum(f['id'] == 'visible-grid-gutter' for f in r['failures']),
                         'marginFailures': sum(f['id'] == 'visible-cell-margin-below-24px' for f in r['failures']),
                         'master': r['master']} for r in initial_gate['masters']] if initial_gate else []
    nominal_v2_path = HERE / 'raw-master-gate-v2-nominal.json'
    nominal_v2 = json.loads(nominal_v2_path.read_bytes()) if nominal_v2_path.is_file() else None
    nominal_v2_failures = [{'jobId': row['jobId'], 'gutterFailures': sum(f['id'] == 'visible-grid-gutter' for f in row['failures']),
                            'marginFailures': sum(f['id'] == 'visible-cell-margin-below-24px' for f in row['failures']),
                            'master': row['master']} for row in nominal_v2['masters']] if nominal_v2 else []
    manifest = {'schemaVersion': 1, 'id': source['id'], 'scope': '139 independently painted mouth inventory-only icons',
                'sourceContract': ref(HERE / 'source-contract.json'), 'sourceRecords': ref(HERE / 'source-records.json'),
                'imagegenJobs': ref(HERE / 'imagegen-jobs.json'), 'items': items,
                'convertedNativeResourceCount': 139, 'sourcePositions': 139, 'independentRgbaClasses': 139,
                'selectedMasterAtlasCount': 6, 'masterGridAudit': ref(HERE / 'master-grid-audit.json'),
                'selectedIndependentSingleRepairImageCount': len(audit['singleSubjectRepairs']),
                'selectedSourceImageCount': 6 + len(audit['singleSubjectRepairs']),
                'masterSelection': ref(current_selection_path()),
                'ownershipPolicy': audit['masters'][0]['explicitOwnershipPolicy'],
                'singleSubjectRepairJobs': ref(HERE / 'imagegen-half-heart-single-jobs.json'),
                'rejectedFullRepairAtlasGate': ref(HERE / 'raw-master-gate-mouth-06-v3.json'),
                'semanticRepairAudit': ref(HERE / 'semantic-repair-audit.json'),
                'verifiedUpstreamGenerationRecords': generation_records,
                'reportedUpstreamGenerationCountIncludingEdits': generation_calls,
                'originalFailedRawGate': ref(initial_gate_path) if initial_gate else None,
                'originalRawGateFailureSummary': initial_failures,
                'v2NominalGridGate': ref(nominal_v2_path) if nominal_v2 else None,
                'v2NominalGridFailureSummary': nominal_v2_failures,
                'verifiedPaintEvidenceFiles': audit['verifiedPaintEvidenceFiles'],
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/native-ui-format.py'),
                                     ref(ROOT / 'scripts/inspect-reference-dimg.py'),
                                     ref(ROOT / 'scripts/build-native-emotion-static.py'),
                                     ref(ROOT / 'scripts/native-ui-catalog-brand.py')],
                'pillowVersion': PILLOW_VERSION, 'previews': previews, 'sourceAlphaReused': False,
                'sourcePixelsReused': False, 'nativeFrameStructurePreserved': True, 'nonpixelSourceBytesPreserved': True,
                'halfHeartNativeReadback': [{
                    'resourceNumber': item['resourceNumber'], 'nativePath': item['nativePath'],
                    'nativeSha256': item['sha256'], 'sourceSha256': item['sourceSha256'],
                    'decodedPng': {key: item['frames'][0][key] for key in ('file', 'sha256')},
                    'decodedRgbaSha256': item['frames'][0]['decodedRgbaSha256'],
                    'frameSize': [item['frames'][0]['width'], item['frames'][0]['height']],
                    'frameOffset': item['frames'][0]['frameOffset'], 'pixelMode': item['frames'][0]['pixelMode'],
                    'alphaExtrema': item['frames'][0]['alphaExtrema'],
                    'decodedVisibleAlpha8BBox': item['frames'][0]['decodedVisibleAlpha8BBox'],
                    'sourceGeometryModeOffsetPreserved': True, 'nativeEncodedRoundTripVerified': True,
                    'differentRgbaFromEveryOtherSourceClass': True, 'sourceAlphaReused': False}
                    for item in items if item['resourceNumber'] in (211, 212)],
                'nativeClipAudit': {'visibleAlpha8PixelsClipped': sum(i['frames'][0]['operation']['visibleAlpha8PixelsClipped'] for i in items),
                                   'lowAlpha1To7PixelsClipped': sum(i['frames'][0]['operation']['lowAlpha1To7PixelsClipped'] for i in items),
                                   'fullRawMothersAndCellsRetained': True, 'largestComponentSelection': False},
                'art_source': 'host_image', 'nativeBuildInvokesImageModel': False,
                'visualAccepted': False, 'accepted': False, 'nativeRuntimeVerified': False,
                'sourceFrameDurationMs': None, 'sourceTimingVerified': False, 'providedClientMutated': False,
                'installedToClient': False, 'worldArtOrAttachmentsCompleted': False, 'fullGameArtComplete': False}
    save_json(HERE / 'manifest.json', manifest, check)
    save_json(DOC, {'schemaVersion': 1, 'id': source['id'], 'manifest': ref(HERE / 'manifest.json'),
                    'sourceRecords': ref(HERE / 'source-records.json'), 'resourceCount': 139, 'positions': 139,
                    'uniqueRgbaClasses': 139, 'newInventoryCandidatesExported': 139,
                    'nativeClipAudit': manifest['nativeClipAudit'], 'originalProgramsExecuted': False,
                    'visualAccepted': False, 'nativeRuntimeVerified': False, 'worldArtOrAttachmentsCompleted': False,
                    'fullGameArtComplete': False}, check)
    description = ('# 道家Q版剩余嘴饰库存候选\n\n139资源、139非空原位、139独立原RGBA，各自绘制并导出完整库存icon。'
                   '排除旧inventory已覆盖的6条路径，不覆盖其他批次。139个候选等待用户视觉和实际运行验收。\n\n'
                   '原始参考为用户提供的《QQ堂》QQTang-Local v1.3.4固定ZIP，只静态核对库存功能和容器结构，未运行原客户端；候选为全新道家Q版画稿。\n\n'
                   '逐文件固定源SHA/完整DIMG结构/原offset及version848源码的mouth字典映射见source-records.json；'
                   'PYC163使用mask类别，没有推定跨版源别名。原始145路径中本批139项均单原位，'
                   '不以单图填多状态，不把不同RGBA声明成源别名。六张真实生成母图按独立语义切格，所有可见组件和完整原RGBA格保留，'
                   'Alpha≥8的24px边界与网格沟槽逐项检查；无最大连通域、代码抠底或删除附件。\n\n'
                   '仅用自有真实Alpha，完整cell以Alpha≥8可见包络等比fit入原frame；所有Alpha≥8裁切必须0，低Alpha1..7尾像素裁切逐件计数。'
                   '尺寸/offset/mode/头尾及全部非像素字节保持原样，native解码/PNG字节与像素/元数据/压缩回放通过。\n\n'
                   '母图保留原始文件及逐图真实generation/submission/result，模型与quality未披露就保持unknown。'
                   '原蓝卡框、示范人物、品牌/IP形象使用原创道家Q配饰造型替代。\n\n'
                   '211/212最终使用两张真实单件修稿，只保留各自单翼和左右半心；其余137项选v2。'
                   '19主体v3虽恢复半件结构，但真实白色半透明底Alpha≥8共1495316像素（例如左中边A48、上排分界A62/69）而拒绝用于运行；'
                   '其失败记录和原RGBA完整格参考均保留，未代码去底。最终单件背景另以真实模型修复，见semantic-repair-audit.json及逐图生成证据。\n\n'
                   '本批只处理库存icon，人物实际佩戴、世界资源、挂点、原时序、完整UI、整款游戏和用户验收都仍未因本批完成。'
                   '新转换器未调用模型、原程序或GUI，未安装实际客户端，未操作Git。\n\n'
                   '重放：`scripts/build-native-mouth-extra.py --check`；只读母图gate：`--gate`；源证据重放：`--source --check`。\n')
    if initial_failures:
        description += ('\n原v1失败记录保留于raw-master-gate-v1.json：Alpha≥8跨格沟槽失败数依次为' +
                        '/'.join(str(row['gutterFailures']) for row in initial_failures) +
                        '，可见边距<24px的格数依次为' + '/'.join(str(row['marginFailures']) for row in initial_failures) +
                        '。选择真实图像编辑后的母图重新通过；没有抬高阈值、代码抠底或丢弃组件。\n')
    if nominal_v2_failures:
        description += ('\nv2的3px名义沟槽全部通过，但等分格可见边距<24px数依次为' +
                        '/'.join(str(row['marginFailures']) for row in nominal_v2_failures) +
                        '，每个失败格的原值/阈值保留于raw-master-gate-v2-nominal.json。'
                        '最终仅沿全幅48px透明走廊设置明确矩形归属切界；每条实际cut与名义偏移、每个48px带Alpha≥8为0的证明见master-grid-audit.json。'
                        '完整原始母图逐像素未修改，非等分归属切界是UI切片坐标，不是人物动作挂点，原native frameOffset保持原值。\n')
    description += f'\n当前选用6张图集（其中2格由2张真实单件修稿覆盖），已核真实上游生成/编辑调用共{generation_calls}次（逐图独立generation记录）；切图与导出没有调用图像模型。\n'
    save(DOC.with_suffix('.md'), description.encode('utf-8'), check)
    save(HERE / 'README.md', description.encode('utf-8'), check)
    return {'resources': 139, 'positions': 139, 'uniqueSourceRgbaClasses': 139,
            'allRawGatesPassed': True, 'readOnlyReplay': check, 'nativeClipAudit': manifest['nativeClipAudit'],
            'manifestSha256': ref(HERE / 'manifest.json')['sha256'], 'actualClientMutated': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', action='store_true')
    parser.add_argument('--gate', action='store_true', help='Read-only actual master metadata/background/grid gate')
    parser.add_argument('--job', choices=[f'mouth-{i:02}' for i in range(1, 7)], help='Gate one arrived mother without waiting for later jobs')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    require(not (args.source and args.gate), 'Choose source or gate')
    require(args.job is None or args.gate, '--job is read-only gate-only')
    if args.source:
        source = sources(args.check)
        job_plan = jobs(source, args.check, documentation=not (HERE / 'manifest.json').exists())
        result = {k: source[k] for k in ('sourceResourceCount', 'declaredFramePositions',
                                        'decodedNonemptyPositions', 'independentRgbaClasses')} | {'jobs': job_plan['jobCount']}
    elif args.gate:
        plan = json.loads((HERE / 'imagegen-jobs.json').read_bytes())
        if args.job:
            plan = {**plan, 'jobs': [job for job in plan['jobs'] if job['id'] == args.job]}
        _, audit = gate_jobs(plan)
        result = audit
    else:
        source = sources(args.check)
        plan = jobs(source, args.check, documentation=False)
        result = export(source, plan, args.check)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
