"""Prepare/export remaining frame inventory states from inert fixed ZIP data.

Only root calls the builtin image tool. This converter does not execute source
PYC/client programs or operate the client, bundle, Git, or older frozen batches.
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

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/frame-extra-v1'
DOC = ROOT / 'docs/NATIVE_FRAME_EXTRA_20261127.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EXCLUDED = tuple(range(105, 111))
TOTAL = 154
# Add a design only after actually viewing its decoded source-contact page.
DESIGNS = {
    1: '清泉泡泡纹：五颗不同大小的完整圆泡从左下向右上浮起，浅玉蓝半透明泡壁、白玉短高光和少量暖金小亮点，不画框。',
    3: '秋叶飘舞：四片独立橙金与朱红枫叶沿斜向松散旋落，细玉绿叶柄，旁三颗小金尘，每片叶完整，不画整棵树。',
    4: '白云灵伴：上方一朵大象牙白圆云和右下一朵小云，大云有两枚深棕短眼与桃粉颊，玉蓝阴影、细金小云尾，非旧吉祥物。',
    5: '三枚不同大小的六瓣白玉雪花斜向散布，每枝圆钝清楚、淡玉蓝冰线、少量小白雪粒，保持分离不连成圆框。',
    6: '机关云门：左右两座竖向象牙白玉机关塔，中间下方一块短三角玉石平台，塔侧深玉几何孔与暖金接缝，不用文字或旧黑标。',
    7: '双面祈福旗：两根短银玉旗杆并排，前后各一面朱红方旗向右展开，旗面暖金葫芦云纹，小金圆杆头，完整两旗不加文字。',
    8: '三枚情缘唇印：左下大桃红唇印、右侧中号朱红唇印、左上小淡粉唇印，嘴形圆润分离，细金短闪点，无人物脸。',
    9: '三枚玉球阵：左右上方各一只暖金缝线的白玉蹴鞠球，下方中央第三只略小球，玉绿与深棕嵌片，三个完整圆球，不用赛事标记。',
    10: '四灵欢乐小合照：上排原创短角云鹿与圆鬃小狮、下排桃粉小猪与白玉绵羊，共四个圆润小脸紧凑成方形组合，金玉小额饰，保留四只的差异。',
    11: '初游玉牌：一块立起的圆角方形玉绿牌，外圈暖金厚边、顶部小金短柄，牌心一枚凸起象牙白灵葫图案，底端短横金座，完全无字。',
    12: '两大三小共五枚晶雨：两颗细长暖金晶石斜向落下，旁三颗小方形白玉晶粒，高光清楚、细玉绿棱线，独立晶石不连框。',
    13: '五色灵晶组合：左上高紫玉晶、右上斜玉蓝晶、左下小朱红晶、下中暖金圆晶、右下玉绿圆晶，五颗完整围成紧凑簇，细金切面。',
    14: '斜向朱红印绶牌：完整短宽朱红长方锦牌由左下向右上倾斜，象牙白宽内边、中央两枚暖金葫芦云印，左端短玉绿缎尾；保持源图斜向红白标牌大形，无拉丁字母。',
    20: '双灵葫伙伴：左右两个原创圆脸小灵葫，左浅玉蓝头巾、右桃红头巾，暖肤短眼微笑，头顶一枚桃粉空心爱心，三部分完整，不用旧胶囊吉祥物。',
    21: '举牌小云熊：一只原创暖棕圆熊从左下探出半身，旁举斜向右上象牙白木牌，牌心金葫芦云纹，小玉绿叶耳扣，熊与完整牌不写字。',
    23: '圆云小幽灵：白玉水滴云身，两个深棕大圆眼、桃粉颊和小O形嘴，下边三段圆云脚，额顶小金葫芦，原创可爱无恐怖。',
    24: '玫瑰花雨角饰：桃红小玫瑰与玉绿短叶沿右侧和下沿组成L形疏密花簇，左上大面积空，三枚独立飘花瓣完整，不闭合成四边框。',
    25: '来讯灵玉匣：一只竖向圆角深玉小通信匣侧向站立，正面浅玉蓝整块镜面、暖金按扣，上端朱红小帽与右侧短金边，无品牌无文字。',
    26: '彩晶斜帘：五枚粉玉、玉绿、白玉棱晶沿左下到右上错落排列，细金短链和右上小白星，保持多根细长晶体与斜向走势，不画大框。',
    27: '荡藤小猿灵：原创暖棕圆脸小猿，单手抓右侧完整玉绿弧藤，身体横向腾起、双腿弯曲，象牙白小肚皮与金叶腰扣，无影视人物或服装。',
    28: '举牌小道童：一位原创暖肤Q道童，棕发小葫芦髻，朱红短袍玉绿腰带，双手高举完整白玉方牌，牌上仅一枚暖金云印，无数字或文字。',
    29: '横展山行卷：中央一张象牙白横向地图小卷，两侧各一只朱红圆木卷轴，卷面玉绿山形和暖金短路径，不写汉字，完整双轴。',
    30: '收灵玉壶：竖向玉绿灵壶轮廓，圆鼓金肚和细长玉瓶颈，瓶中一朵象牙白卷云、小朱红封印结，暖金外边，无原字符。',
    31: '木简行图牌：横向暖棕小木牌，左端向上卷起的短简轴，牌面浅玉山道与暖金灵葫图纹，完整低宽轮廓，不写文字。',
    32: '小符灵舞者：一只圆润朱红小符灵，宽圆帽顶一枚小金珠，象牙白圆脸、短手向两侧弯伸、底端短腿，中间小金灵葫牌，不写符字或画恐怖僵尸。',
    33: '双猿捞月：两只原创暖棕小猿沿右侧上下相接，上只露半个圆脸与小手，下只完整圆脸闭笑眼，旁有玉绿短藤，保持竖向双只组合。',
    34: '云舟升空小景：一枚细长白玉机关云舟直立于右侧，左边小副舱与中央细金脊，底部一簇朱红暖金短云焰及浅玉石台，完整小载具无文字。',
    35: '左右双紫焰：两团独立紫玉细长灵焰由底部向上卷伸，外缘象牙白细亮线和暖金焰核，左右留中空通道，不用雾连底。',
    36: '完整实心方形飞龙小景片：桃粉渐层画面内一条原创细长朱红金云龙竖向上腾，龙身弯曲、两枚短角和细玉须完整；小景片自身实心不挖透明洞，无动漫标记。',
    37: '完整实心方形豆灵小景片：玉青晴空与低矮玉绿圆叶地景，三只原创圆绿豆灵在下半部前后高低排列，深棕小眼和暖金芽顶，三只清楚、不挖空背景。',
    38: '完整实心方形浅海小景片：淡玉蓝水色内两条圆润暖金小鱼朝右上游，右下玉绿水草与两颗白玉泡，画面内部不透明，鱼草完整无品牌。',
    39: '追逐双灵纹：一只桃粉圆云灵在左下，一只小金玉葫芦灵向右上跑，完整细白玉弧形运动尾线连接方向，两个原创笑脸各清楚，不用旧IP耳形。',
    40: '完整实心方形情缘灵伴小景片：淡玉蓝背景中一只原创桃粉圆云脸与左右小玉耳，胸前抱白玉心，两颗小桃心从上方升起；背景实心，避免旧鼠耳吉祥物。',
    41: '完整实心方形双烛小景片：淡玉蓝背景左右各一支朱红与金色短烛，烛台玉绿，顶部金白小火苗，中央宽空隙保留为背景色，内部不挖透明。',
    42: '两只清泉水灵：右上大水滴灵、左下小圆泡灵，半透明浅玉蓝身体、深棕小眼与桃粉颊，下方一条短白玉水纹；两只独立完整。',
    43: '慢游蜗牛灵：暖金软身小蜗牛向左探头，完整两根短触角，背上朱红圆旋壳有金云纹，上方一小玉绿弧叶，保持一只蜗牛。',
    50: '疏落情缘角饰：细暖金弧线上串桃红与白玉小心珠，集中上沿和右侧，右上一个较大桃粉爱心，左下空白，全部附件完整不铺暗色底。',
    51: '情缘花窗甲：桃红玫瑰与玉绿短叶构成完整竖向方窗饰，中央真正透明留空，底沿一对暖金相扣葫芦扣，不写LOVE，细白金内线。',
    52: '情缘花窗乙：朱红玫瑰与浅玉蓝短叶构成完整竖向方窗饰，中央真正透明留空，底沿一枚金玉双心结，不写YOU，整体与甲配套而图纹不同。',
    54: '四枚粉玉心云印：四个圆润桃粉云纹符号按2×2排列，分别是小葫芦、弯月、爱心、双叶，细金边与三点白玉星，不能画汉字。',
    55: '四枚朱玉花云印：四个圆润朱红云纹符号按2×2排列，分别是盛花、圆日、云卷、玉结，细桃金边和白玉小点，区别于浅粉甲款，不画文字。',
    56: '花飞蝶舞轻窗：四角与上边少量桃粉丝绸弧结、细金花叶，形成轻盈开放方窗，中央透明，一枚小暖金蝶在偏左下内侧独立飞舞，全部绸带完整。',
    57: '心房礼窗：完整桃红细圆角方形框，上沿细桃粉花瓣，下沿左右各一枚桃心，中间短暖金横扣，中央透明、无内底色。',
    58: '玫瑰生长窗：左右与顶部稀疏玉绿小藤叶、底部一簇桃红与白玉玫瑰，构成完整方形花窗，中部透明，底边花朵丰富而不封死中心。',
    59: '双侧情缘杯饰：下方左右各一只暖金小高脚杯，杯上玉绿心形叶与一缕桃粉细花线，底沿连浅玉小玫瑰，整体U形开口，上半部透明不补顶部框。',
    60: '情缘小云车：一台暖金朱红小机关车头在左、两节方形桃红车厢向右排列，车厢各白玉小爱心，玉蓝圆轮和下方完整细金轨，共车头加两厢。',
    61: '横向荣誉锦牌：低宽暖金木质长牌，左端一小卷轴，中央一枚白玉葫芦奖印、左右细朱红卷云，底边深金短台，代替源赛事字样无任何字母。',
    65: '冠军花叶窗：暖金与玉绿叶片构成完整四边方框，角上朱红小花与金色奖杯扣，中央大透明开口，底沿一颗小白玉星，不用原赛事标志。',
    66: '神射玉简牌：低宽象牙白方牌，顶部一条玉绿窄格纹，中央一枚暖金圆靶与两支短交叉玉箭，底边细朱红短线，完全无文字，不画枪械。',
    67: '云海荣誉牌：低宽深玉蓝方牌，上沿白玉与浅玉蓝波浪云边，中央一枚暖金葫芦星冠，下方留大块深玉色，完整实心牌面无字。',
    68: '双盘龙玉柱：左右各一根朱红短柱，暖金小云龙盘绕柱身向上，两条白玉飘带分别内卷，中央完全留空，柱头金玉圆冠，完整成对。',
    69: '四角吉结窗：四角各一组朱红小盘长结与金线绳，细桃红短边线连接成方形轮廓，中央透明，大金结只在右侧中部点缀，不加字。',
    70: '双红灯高挂：顶部一根短暖金横梁，两只朱红圆灯笼并排悬下，象牙白弧形高光、玉绿短流苏，全部梁与吊线完整。',
    71: '观星瞄盘：一块完整银玉圆盘，中央细朱红十字观测线与一圈细金同心圆，盘边深玉短刻线，无文字数字，呈正面小仪器不画武器。',
    72: '井月小猿：下方一口完整灰玉圆井，井心浅玉蓝水面与金月，上方原创小棕猿头脚倒挂在一段暖金短藤上，猿与井上下两件清楚完整。',
    73: '橙金行星：一枚低宽暖橙圆星球从左下浮起，右上白金亮区、几层朱红弧形云带，少量小金星点围绕，完整独立星球不画方框。',
    74: '遍地灵钱：一堆暖金圆孔小钱由左下高处向右侧低处堆叠，玉金棱光和象牙白短高光，每枚钱保留圆孔，不写币字。',
    75: '双焰守符灵：左右各一列暖金朱红短云焰形成竖向火柱，中间一位原创小符灵穿朱红帽袍、玉绿额扣，脸部白玉圆润，火柱与灵偶全部完整不铺黑底。',
    76: '帝庭团扇饰：一面完整朱红椭圆叶纹团扇略向右上斜，暖金扇骨与细金外沿，下方短玉绿柄和桃红短缎结，只画源图可见扇形，不加帝王人物。',
    77: '完整实心冬庆小景片：浅玉蓝方形画面，上方一条玉绿松枝，三颗暖金吊星从细线垂下，右下小松树饰朱红结与白玉雪点，内景不透明。',
    78: '竖向金玉庆典带：一条细长暖金竖锦带，上端小叶扣，中央两枚浮雕葫芦与卷云，右缘短朱红缎纹，保持窄竖轮廓，不用周年数字或品牌。',
    79: '横向朱金庆典带：一条完整低宽朱红横锦带，上下暖金双边，中央三枚不同金玉云结图案，左端短金折角，无周年汉字与数字。',
    80: '飞天小粉猪：一只圆润桃粉原创小猪横向朝左，左圆鼻、单只笑眼，背上左右两片短象牙白小翼，右侧短尾，额顶玉叶，完整单猪。',
    81: '迎春双狮灵座：中央暖金朱红小鼓座上方，左右各一只原创玉绿金鬃小狮脸对称探出，中央一个小金玉福葫芦；保留双狮与底座组合不写对联。',
    82: '三朵情缘玫瑰角：左上大桃红玫瑰、下方中朵、右下小朵组成斜向簇，外围暖金心弧与玉绿短叶，全部花朵完整，右上留透明。',
    83: '完整实心戏台小景片：深玉与暖棕小舞台，两侧朱红紫玉帘，上方白玉圆拱聚光，右下一只原创白玉圆云灵穿朱红小披肩，非鼠耳角色，内景实心。',
    86: '雷雨夜角饰：上沿一片深棕玉灰短乌云，向下分出三条完整象牙白金边闪电，最长在右侧，雨点少而清楚，其余背景真正透明不铺灰雾。',
    87: '原创清泉叶灵组合：左侧一枚红玉圆叶，右下一个玉绿圆脸叶灵伸出短叶手，周围四颗浅玉蓝完整水泡，无护肤品字样或商标。',
    89: '情缘左半玉心饰：一块完整暖金半心边，桃红宝石半心朝右开口，左侧短金羽叶与底部金带，心面用一枚白玉云纹代文字；只左半不补右半。',
    90: '情缘右半玉心饰：一块完整暖金半心边，桃红宝石半心朝左开口，右侧短金羽叶与底部金带，心面用两颗白玉小星代文字；只右半不补左半。',
    91: '完整实心书阁魔镜小景片：右上暖金木架有几册朱红玉绿书，中下方深玉砖纹小柜，左侧一面竖向紫玉窄镜，保留方形实心室内纹理不挖空。',
    92: '爱焰心窗：一圈朱红到暖金的短圆火舌围成完整大心形边，中央真实透明，外缘无铺底光晕，心尖向下，火舌轮廓清楚。',
    93: '情缘发芽盆：一只低矮暖金花盆长出玉绿短藤，藤顶一颗大桃红双叶心花，下方右侧小紫玉花蕾，保持上心下盆完整单组。',
    94: '三心垂帘：顶部短桃粉金边横杆，三根不同长细金吊线，下挂三枚桃红心珠，最左吊线旁再一颗小白玉珠，线与心全部完整。',
    95: '心愿彩礼簇：玉绿、桃红、紫玉三只完整心形礼包由上至下层叠，底下两只小暖金方礼盒和玉蓝缎尾，细金结，不合并成一颗大心。',
    96: '竖向云木图腾柱：单根完整深玉与暖棕方柱，上端横展小玉肩，中央暖金圆云眼，侧沿象牙白卷叶浮雕，底端短金座，无文字图腾。',
    97: '斜升彩玉祥云：三层桃粉、象牙白、暖金云卷从左下向右上升起，各层有清楚金线内卷，形成宽斜角饰，中间不铺粉雾。',
    98: '三只原创小夜灵：上方一只小圆深棕云灵，下方左右各一只大云灵，圆角云瓣轮廓、金玉豆眼、额心小葫芦叶，明确原创不使用煤灰绒球或旧动漫造型。',
    99: '三只粉玉兔灵：三只长圆耳原创小兔由左低右高排列，中间小只在后，桃粉身体、白玉鼻与暖金额叶，三张脸清楚完整。',
    100: '左上绣金窗角：仅上沿和左侧两条暖金厚方边，以朱红小菱玉和玉绿细叶绣纹点缀，转角完整，右下大开口不补成四边框。',
    101: '凤凰火翼窗：四条细长朱金翼叶围成完整不规则六角窗，顶边短、左右斜、底边V形收尖，中央透明，沿边白金羽纹，无整只鸟。',
    102: '双侧爱心泉饰：左右下角各一只暖金小卷云座，上飘三两颗桃红白玉小心珠，中央上方宽透明区，左右两组分离不补横框。',
    103: '月玉玄仪：一枚浅玉蓝细新月弧开口向左，左侧一根细银玉竖仪杆与小横节，金色小坠，完整月弧与仪杆，不写宗教文字。',
    104: '紫玉双坠帘：左右各一枚紫玉圆珠在顶，以细桃金线垂到下方白玉卷云叶，底部三颗独立桃粉小星，完整双竖饰中央透明。',
    111: '朱金日芒角章：一段厚实朱红金色半圆太阳羽冠沿左上弧展开，右下透明开口，内弧细白玉线、外缘短金芒，完整单弧不是整圆。',
    112: '暖金星光角：左上一个大圆钝五瓣金星，下方两颗白玉小星及三枚金亮点，星本体完整但组合留右下大透明，不铺黄底。',
    113: '月日星辉角章：左上一枚完整暖金圆月，其右前叠一颗象牙白五瓣大星，右上小桃红云叶，下方三点金星光，保持月与星独立轮廓。',
    114: '秋庆南瓜章：一只朱橙圆南瓜，圆钝金云笑眼与小弯嘴，顶端两片玉绿叶，下方几根短深棕卷藤，完整可爱南瓜不画人物。',
    115: '单侧紫玉石柱章：一根完整竖向深紫玉石柱，上端方冠、下端宽短座，左侧桃粉花藤攀绕，银玉短裂纹，保持窄竖轮廓不补第二柱。',
    116: '双金铃节庆章：左右两只暖金小铃对称朝外倾，顶部朱红大缎结与玉绿叶，铃心深金圆点、底沿白玉亮线，完整两铃无横幅文字。',
    117: '三枚迎春爆竹：左右两支朱红短圆筒、中间一支玉绿长筒，筒身小金葫芦印，顶上各两颗桃粉小火星，底下小深玉盘座，三筒完整不画爆炸烟雾。',
    118: '完整实心白玉剪纸小景片：象牙白方形纸面，朱红三枚圆云章沿上边排列、下边两尾对游小鱼与卷叶纹，红纸剪花自身清楚，内纸不挖透明、不写汉字。',
    119: '右上家族旗章：深玉蓝与暖金的直角窄边在上沿和右侧，下挂一枚金玉太阳盾与两条短朱红缎尾，右角和完整徽章清楚，无原军阶或字。',
    120: '卷边寻友纸：一张完整暖棕旧纸竖牌，四角短金卷边，中央透明大窗，顶部一枚小朱红葫芦印、底部三颗玉星图纹，去掉WANTED和小字。',
    121: '双只白玉鼠灵：左右各一只完整圆耳小白鼠，桃粉内耳和小鼻，中央一根细桃红线绕成空心爱心，下方小玉石纽，原创笑脸不含商标。',
    122: '三枚幽岩灵面前景：下沿三块圆润灰玉小石面高低排列，深棕空眼圆洞、细玉蓝缝，后方两缕短青玉气纹，不血腥，无真实骨头质感。',
    123: '天下云纹匾：完整低宽朱红木匾，上下暖金雕边，中央三枚象牙白小葫芦云印，左右小玉钉，保持横牌形不写字。',
    124: '无畏金玉匾：完整低宽暖金木匾，象牙白内面，三枚深玉云叶浮雕横排，外框金橙短光，去原运动员格言与肖像。',
    131: '赤心玉挂饰：一枚朱红胖心形玉牌，中央凸起暖金葫芦与两片短云叶，顶小金挂扣，白玉高光，无国名文字或赛事标记。',
    135: '抱宝小包灵：一个原创暖肤圆包子小灵高高站起，桃粉圆颊，顶端小金玉牌，双手抱一颗大玉绿晶球，下方短脚，完整人物无字。',
    136: '银玉飞星旗徽：上半部一条弧形黑棕与象牙白短锦带，中央一枚长暖金星叶向下垂，背后细玉绿双线，无NBA队名、字母或原球队标志。',
    137: '灵力槽横饰：低宽浅玉蓝方槽，内层暖金细能量带，中央一块圆角深玉扣镶白玉葫芦，左右两条朱红细线延伸，无数字或百分比。',
    138: '公主云饰角：右侧三朵桃粉、玉绿、玉蓝的小螺云从上向下排列，顶上细粉金直角带，下方短暖金折尾，保持右侧轻角饰不补成四边框。',
    139: '情缘单气球：一只大桃粉椭圆气球偏左，象牙白斜高光、下方细金结与完整短曲绳，右侧一枚独立玉绿小气泡，不能补成球簇。',
    140: '纸牌云纹角：完整象牙白方形小纸牌，左下暖金朱红双线直角，右上红玉空心小葫芦印、其下一颗朱红心，内纸实心，无字母A。',
    145: '菱形祈福玉印：正面暖金菱形牌，朱红厚外边，中心一枚圆润金玉葫芦印与短白云线，保持单枚完整小印，不写汉字。',
    146: '长明玉炬：一支完整竖向银玉短火炬，筒身暖金小云印，顶部朱红暖金短火焰，右侧一缕玉绿飘带，去原赛事标识。',
    150: '情缘双燕章：一枚桃红心玉在右上，左下两只原创白玉小燕相向衔一条短金结，下方完整朱金窄锦条带葫芦纹，无原文字。',
    151: '金钱招福纹牌：完整朱红与暖金低宽方牌，右侧圆孔金钱半叠，左侧一枚大玉绿葫芦浮雕，金云边，中央不用财字。',
    152: '三节祈福垂结：上段朱红盘长结、中段玉蓝小横珠、下段深玉小圆坠，由细金绳串成完整竖饰，左右各三颗金星，无城市字样。',
    153: '柔玉泡泡角：左上五枚大小不同桃粉、白玉、浅玉蓝完整圆泡紧密相接，右下大透明开口；泡壁柔和白金高光，不铺整块雾底。',
    154: '双柱灵火纹：下沿一条细朱红横轨，左右各立一支暖金火炬，右大左小，白金短焰向上卷，左端红玉直角带，全部独立完整无赛事标识。',
    155: '彩绸金星角饰：左上桃红与玉蓝细缎条向右下展开，中央一颗暖金星、右边一片深玉短云带，上方小玉绿飘线，无字形或赛事符号。',
    156: '情缘翼带匾：顶部一颗桃红小心，两侧各一片白玉短羽翼，下方完整朱红低宽锦牌中央一枚暖金葫芦，去原奥运文字，无额外人物。',
    157: '金奖前景章：完整大暖金圆牌在下半部，上方朱红V形短缎带，牌心浮雕金葫芦与玉绿叶，外圈白金短环纹，不用奖项文字。',
    158: '银奖前景章：完整银玉圆牌在下半部，上方朱红V形短缎带，牌心浅金葫芦与玉蓝叶，外圈银白短环纹，必须明显银色区别金牌。',
    159: '铜奖前景章：完整暖红铜圆牌在下半部，上方朱红V形短缎带，牌心深金葫芦与桃红叶，外圈铜金短环纹，必须明显铜色。',
    163: '寻伴木告示：完整低宽暖金木牌，四角短铜钉，牌心两枚相向桃粉小心与一个玉绿结，上边小金挂扣，无征婚汉字。',
    164: '水晶情缘角饰：左上大浅玉蓝菱形水晶，右下两段细玉蓝卷云和三个小白玉心点，透明切面有暖金细棱，无字形、不补方框。',
    165: '三味仙冰组合：左侧巧棕小冰棒、中间玉绿长冰棒、右侧暖金圆冰块，三只并排高低交叠，底部短木柄与桃粉小心纹，全部完整。',
    166: '格锦情缘带：上沿与右侧两条朱红玉绿细格纹布带相交成角，转角打一只完整暖金小蝴蝶结，中央透明，无实心底布。',
    167: '彩虹白云灵：一朵完整笑脸白玉圆云，桃粉云耳和小金叶额饰，一道朱红暖金玉绿三色细彩虹从右上弧落云顶，完整不延伸出格。',
    168: '升空云舟纪念筒：一只竖向银玉短圆筒，底部小灰玉支架，中央朱红方纹镶暖金葫芦和三颗小玉星，保持完整筒体，不用国旗或文字。',
    169: '婚庆粉玉花窗角：左上与右下各两朵桃粉紫玉玫瑰，三条细金弧线相接，上沿几颗白玉小心，中央透明，不铺粉色纸底。',
    170: '慢行云龟：一只完整玉绿小龟侧面朝左，背壳高圆有六块金玉甲片，短尾朝右、四只圆脚清楚，深棕笑眼，保持宽低轮廓。',
    171: '冷玉斜纹角：左上三条深玉与银白细斜带，顶端一枚浅玉蓝三角云扣，右上两段玉蓝短弧，右下透明，不画拉丁品牌字。',
    172: '情缘定位纹：左上一个桃粉直角短扣、右下一个桃粉十字云扣，中间三颗独立大小心珠呈斜线，细金边，不补成大框。',
    173: '展开情书卷：完整浅玉金纸卷，左边细长卷轴向下伸，右上纸面一颗桃红大心与两颗金小心，金棕卷边，无信件文字。',
    174: '三册情缘书架：左矮玉蓝书、中等玉绿书、右高桃红书并排竖立，暖金书脊与一枚小桃心扣，底沿一条细棕架，书均完整无文字。',
    175: '双蝶轻舞纹：两只完整白玉小蝶从左下向右上飞，翅尖浅玉蓝，旁三片桃粉花瓣和细玉绿弧线，保持双蝶与独立花瓣，不画人物。',
    176: '四朵庭前小花：下沿一条短玉绿草波，四根不同高细绿茎各开一朵蓝玉、暖金、朱红、紫玉小花，每根两片短叶，最高在偏右，完整四花。',
    177: '冬庆朱红条幅：一条低宽朱红丝绸横幅，两头向下短卷起，中央暖金葫芦与白玉三颗小雪星，保持完整条幅，不写Merry或圣诞文字。',
    178: '讨食小夜鸟：一只原创深棕玉黑圆鸟侧面朝左，暖金短嘴张开衔一粒白玉米，右侧短方尾、头顶圆钝小羽冠，完整小鸟不画乌鸦品牌。',
    179: '奔跑小修士：原创暖肤Q小修士侧面朝左跑，深棕短发配白玉额带，象牙白短袍与玉蓝裤，右后完整短白金速度绸带，无烟或烟草标记。',
    180: '一点灵星芒：偏左下一个象牙白八瓣圆钝亮星，五条桃粉玉紫细光线向右上展开，三颗小白金星点，光线清楚且外面真透明，不铺粉雾。',
    181: '五味螺纹糖篮：五枚完整圆形棒糖排在小玉蓝格篮内，桃红、紫玉、玉蓝、暖金、白玉清楚旋纹，细金短棒和篮边全部完整，无文字。',
    182: '情缘小火山：下部暖金棕圆山锥有三条朱红玉色熔纹，顶部白玉山口向上升一颗朱红胖心与两段短金云流，完整不铺火海底。',
    183: '灵伴吉结挂饰：上方一枚小朱红金边盘长结，下方一只原创桃粉圆云灵脸、玉绿小云耳和金葫芦额饰，最下短金流苏，窄竖完整无旧IP耳形。',
    184: '五枚顽皮金泥团：五个大小不同暖棕螺旋小泥团散落，圆钝三层卷纹、象牙金高光，彼此独立，保持源图搞怪物件数量，不变成花或星。',
    185: '粉锦相册左上角：上沿与左侧两条完整桃红丝绸窄带形成直角，拐角一朵白玉小玫瑰与两片短金叶，带上朱红虚线纹，无额外右下框。',
    186: '玉绿灵映屏框：一台完整圆角玉绿小方电视式机关屏，浅银玉整块实心镜面、暖金外环，下边三枚深玉圆按扣与一枚小金钮，不挖空镜面。',
    187: '粉玉珠字形垂饰：上方左右两条桃粉小卷带，中央一根深玉圆珠串垂下，底端一枚桃粉圆孔玉环，旁两颗白玉小心；保持源图垂饰结构，去LOVE字母。',
    188: '锦缎双花角：右上完整朱红布纹角带，角中一大白玉桃粉花与两枚玉绿叶，右侧细暖金垂条下挂一朵小金叶花，中央透明。',
    189: '绿庭双道童：两位原创圆脸Q道童并排站立，左棕短发、右棕发小葫芦髻，均桃红短袍与玉蓝裤，右后玉绿竹叶和下方短草地，双人完整无真人。',
    190: '抱星小猫灵童：原创暖肤圆脸Q灵童穿桃粉小猫耳兜帽，帽心暖金小星，双手抱圆桃粉玉球、下方短玉蓝小脚，完整笑脸不写字。',
    191: '聚光山岩舞台：四根暖棕玉石尖柱由左低右高排开，上方三条细朱红聚光线向上汇，右后一个深玉短斜杆，无源中文字或英文。',
    192: '双人云车蜜游：一台完整朱红圆角小敞篷云车侧面朝左，白玉轮两只，车内原创Q伴侣两人棕发玉冠、暖肤笑脸，后方三枚小桃心，双人不缺。',
    193: '四熊猫双云牌：四只原创圆脸白玉黑棕熊猫，左右各上下两只探头，中间两根暖金横牌各镶一串朱红小心与玉绿叶，去I LOVE YOU字样，四脸全留。',
    194: '玩偶小篮角：右侧一只完整白玉小熊玩偶，棕玉短耳与桃粉颊；左下玉蓝小球、暖金鸭灵和桃红小布偶堆成玩具篮，后方短金夹杆，角色原创不带品牌。',
    195: '灵乐律动带：玉蓝金边短横飘带上方一个暖金细圆环与两颗小金星，下方朱红、紫玉、玉绿三枚小音符玉片，完整低宽组合，无字母。',
    196: '三心许愿角：左下小桃粉心、中央大暖金心、右侧桃金中号心互相靠拢，白玉高光与细金边，左边一条短桃红竖绸，完整三心不合并。',
    197: '真心木悬牌：一块完整暖棕圆角木牌，顶端小木柄与细深棕吊绳，两颗短金钉，牌心金玉葫芦和朱红对心图纹，去非诚勿扰文字。',
    198: '清雨玉镜片：一块完整浅玉蓝弧形实心镜片，四条白玉短雨线，底边一支深玉银边细雨刮斜向左下、金色小轴，镜片内部不挖空。',
    199: '七彩灵泡雨：八颗大小不同的完整玉蓝、紫玉、暖金、朱红、玉绿圆泡松散分布，细白玉高光与金色亮点，避免方格、字和共用大光雾。',
}
VIEWED_PAGES = (1, 2, 3, 4, 5, 6, 7)
SOURCE_OBSERVATIONS = {
    14: '实际源图为斜向红白标牌，catalog848名称为包子山；图像形态与名称不直观一致，设计按实见斜向红白大形保留，并另存原文字证据，不推断未见包子。',
    76: '实际接触表呈红金团扇，无完整帝王人物；保留实见团扇，不按catalog皇上驾到扩画人物。',
    81: '源catalog称双狮采青，实见紧凑红金绿节庆座与小脸；本批按两只原创狮灵与小鼓座重构，不复制中央旧人像。',
    91: '源catalog称爱情魔镜，实见完整深色柜架/室内纹理；保留实心室内小景并纳入窄镜，不把全不透明源处理成透明镜框。',
}


def own_module(name, relative):
    spec = util.spec_from_file_location(name, ROOT / relative)
    result = util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


base = own_module('frame_frozen_fpack_primitives', 'scripts/build-native-fpack-extra.py')
codec, catalog, fit_base, shared = base.codec, base.catalog, base.fit_base, base.shared
require, sha = base.require, base.sha


def ref(path):
    path = path.resolve(strict=True)
    require(path.is_relative_to(ROOT), 'Frame reference escaped repository')
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def save(path, data, check=False, immutable=False):
    resolved = path.resolve()
    require(resolved.is_relative_to(HERE.resolve()) or resolved in (DOC.resolve(), DOC.with_suffix('.md').resolve()),
            'Frame output escaped isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        require(not parent.exists() or not (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()),
                'Frame output traverses link')
    if check or (immutable and path.exists()):
        require(path.read_bytes() == data, 'Read-only/immutable frame replay differs: ' + path.name)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, value, check=False, immutable=False):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8'),
         check, immutable)


def save_png(path, picture, check=False):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        require((actual.mode, actual.size, actual.tobytes()) == (picture.mode, picture.size, picture.tobytes()),
                'Frame PNG pixel/mode/extent replay differs')


def paint_evidence(seed):
    """Verify paint lineage without treating old exclusion stock as new art.

    Source contracts/records are hashed here and replayed independently by
    sources(). Their older inventory exclusions are source-planning evidence,
    not the generated paint lineage of this batch.
    """
    verified, expanded = {}, set()
    planning_records = {HERE / 'source-records.json', HERE / 'source-contract.json'}
    def add(name, expected=None):
        path = Path(name)
        if not path.is_absolute():
            path = ROOT / path
        path = path.resolve()
        if not path.is_relative_to(ROOT):
            return
        record = ref(path)
        require(expected is None or record['sha256'] == expected, 'Frame paint evidence SHA differs: ' + record['file'])
        require(verified.setdefault(record['file'], record) == record, 'Conflicting frame paint evidence identity')
        if record['file'] in expanded:
            return
        expanded.add(record['file'])
        if path in planning_records:
            return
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
                if isinstance(child, str) and key in ('generationRecord', 'provenance', 'sourceRecord',
                        'sourceProvenanceRecord', 'editedFrom', 'editedFromGenerationRecord'):
                    add(child)
                else:
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(seed)
    return [verified[key] for key in sorted(verified)]


def catalog_evidence(archive):
    output, coverage = defaultdict(list), []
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
            numbers = set()
            for row_index, (key, row) in enumerate(table['pairs']):
                values = [v['value'] for v in row['children']]
                if values[0] != b'frame':
                    continue
                require(type(values[1]) is int and type(values[2]) is bytes and type(values[3]) is bytes,
                        'Catalog frame schema differs')
                numbers.add(values[1])
                output[values[1]].append({'catalogId': key['value'], 'table': analysis['table'], 'rowIndex': row_index,
                    'name': values[2].decode('gbk'), 'description': values[3].decode('gbk'),
                    'sourceArchiveMember': member, 'sourceSha256': sha(raw), 'literalVersion': version,
                    'resourceCategoryField0': 'frame', 'resourceNumberField1': values[1],
                    'mapping': 'Explicit category+resource number tuple; not item-ID filename inference'})
            coverage.append({'sourceArchiveMember': member, 'sourceSha256': sha(raw), 'literalVersion': version,
                'table': analysis['table'], 'allCategoryResourceNumbers': sorted(numbers),
                'sourceCodeExecuted': False})
    return output, coverage


def source_contact(classes, path, check=False, columns=6):
    width, height = 234, 234
    sheet = Image.new('RGB', (width * columns, height * ((len(classes) + columns - 1) // columns)), '#eee8dc')
    draw = ImageDraw.Draw(sheet)
    members = []
    for ordinal, record in enumerate(classes):
        left, top = ordinal % columns * width, ordinal // columns * height
        picture = Image.open(ROOT / record['sourcePng']['file']).convert('RGBA')
        scale = min(4, 200 / picture.width, 156 / picture.height)
        picture = picture.resize((max(1, round(picture.width * scale)), max(1, round(picture.height * scale))),
                                 Image.Resampling.NEAREST)
        sheet.paste(picture, (left + (width - picture.width) // 2, top + 30 + (156 - picture.height) // 2), picture)
        first = record['positions'][0]
        draw.text((left + 5, top + 5), f'C{record["classIndex"]:03} frame{first["resourceNumber"]} f{first["frameIndex"]}', fill='#244c41')
        draw.text((left + 5, top + 194), f'size={record["size"]} off={first["frameOffset"]}', fill='#244c41')
        draw.text((left + 5, top + 212), f'alpha={record["alphaExtrema"]} aliases={len(record["positions"])}', fill='#244c41')
        members.append({'classIndex': record['classIndex'], 'resourceNumber': first['resourceNumber'],
                        'nativePath': first['nativePath'], 'sourcePng': record['sourcePng'],
                        'absolutePath': str((ROOT / record['sourcePng']['file']).resolve())})
    save_png(path, sheet, check)
    save_json(Path(str(path) + '.source.json'), {'schemaVersion': 1, **ref(path), 'members': members,
              'purpose': 'Original inventory subject function/type/count/direction only; no source pixels or Alpha reused',
              'notWorldAttachmentReference': True, 'sourceCodeExecuted': False}, check)
    return ref(path)


def sources(check=False):
    with ARCHIVE.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == ARCHIVE_SHA, 'Pinned ZIP changed')
    existing, excluded = set(), []
    for folder in ('inventory-v1', 'inventory-phases-v1'):
        path = ROOT / f'assets/native-client-ui/{folder}/manifest.json'
        for item in json.loads(path.read_bytes())['items']:
            if '/frame/' in item['nativePath']:
                existing.add(item['nativePath'])
                excluded.append({'nativePath': item['nativePath'], 'itemId': item['itemId'], 'manifest': ref(path)})
    require(existing == {f'res/uiRes/icon/frame/frame{i}.img' for i in EXCLUDED}, 'Existing frame exclusions changed')
    resources, classes, by_rgba = [], [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        index = archive.read(PREFIX + 'data/object.idx')
        package_size = archive.getinfo(PREFIX + 'data/object.pkg').file_size
        packed = [r['path'].replace(chr(92), '/').casefold() for r in codec.reader.parse_index(index, package_size)['entries']]
        require(not any(p.startswith('res/uires/icon/frame/') for p in packed), 'Unexpected frame package mirrors')
        semantics, coverage = catalog_evidence(archive)
        entries = []
        for member in archive.namelist():
            match = re.fullmatch(re.escape(PREFIX) + r'res/uiRes/icon/frame/frame([0-9]+)\.img', member)
            if match:
                entries.append((int(match.group(1)), member))
        require(len(entries) == len({n for n, _ in entries}) == 160, 'Fixed source frame census changed')
        for number, member in sorted(entries):
            native = member[len(PREFIX):]
            if native in existing:
                continue
            original = archive.read(member)
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            require(metadata['strictDeclaredStructureAccepted'] and metadata['frameCount'] == 1
                    and not metadata['trailingByteLength'], 'Unsupported frame DIMG source')
            positions = []
            for frame in metadata['frames']:
                position = {'nativePath': native, 'resourceNumber': number, 'frameIndex': frame['index'],
                            'empty': frame['empty'], 'frameOffset': frame.get('frameOffset'), 'classIndex': None}
                if not frame['empty']:
                    picture = codec.decode_native_frame(original, frame)
                    key = (picture.size, sha(picture.tobytes()))
                    if key not in by_rgba:
                        class_index = len(classes)
                        by_rgba[key] = class_index
                        png = HERE / 'source-decoded' / f'class-{class_index:03}.png'
                        save_png(png, picture, check)
                        save_json(Path(str(png) + '.source.json'), {'schemaVersion': 1, **ref(png),
                            'referenceOnly': True, 'notRuntimeArt': True, 'sourceArchiveSha256': ARCHIVE_SHA,
                            'sourceArchiveMember': member, 'sourceContainerSha256': sha(original), 'nativePath': native,
                            'sourceFrame': frame, 'decodedRgbaSha256': key[1], 'sourceCodeExecuted': False,
                            'operation': 'Exact native complete RGBA decode; no Alpha masking or original art reuse'}, check)
                        classes.append({'classIndex': class_index, 'size': list(picture.size), 'decodedRgbaSha256': key[1],
                            'sourcePng': ref(png), 'positions': [], 'alphaExtrema': list(picture.getchannel('A').getextrema()),
                            'sourceFullyOpaque': picture.getchannel('A').getextrema() == (255, 255)})
                    position['classIndex'] = by_rgba[key]
                    classes[position['classIndex']]['positions'].append(position.copy())
                positions.append(position)
            evidence = semantics.get(number, [])
            require({e['table'] for e in evidence if e['literalVersion'] == 848} == {'itemList', 'commodityList'},
                    'Missing actual848 explicit frame catalog binding')
            resources.append({'nativePath': native, 'resourceNumber': number, 'sourceArchiveMember': member,
                'sourceLoose': True, 'sourcePacked': False, 'sourceSha256': sha(original), 'sourceBytes': len(original),
                'metadata': metadata, 'positions': positions, 'catalogSemanticEvidence': evidence,
                'scope': 'Inventory still of character background/underfoot ornament; no world animation or attachment inference'})
    require(len(resources) == len(classes) == TOTAL
            and all(len(r['positions']) == 1 and not r['positions'][0]['empty'] for r in resources),
            'Remaining154 resource/nonempty/unique frame census changed')
    numbers = {r['resourceNumber'] for r in resources}
    for record in coverage:
        record['remainingResourceNumbersCovered'] = sorted(numbers & set(record['allCategoryResourceNumbers']))
        record['remainingResourceCoverageCount'] = len(record['remainingResourceNumbersCovered'])
    require([c['remainingResourceCoverageCount'] for c in coverage] == [66, 154, 59, 154],
            'Actual catalog version coverage changed')
    contacts = [source_contact(classes[start:start + 24], HERE / f'source-contact-{start // 24 + 1:02}.png', check,
                               5 if start == 144 else 6) for start in range(0, TOTAL, 24)]
    source = {'schemaVersion': 1, 'id': 'native-frame-extra-v1', 'sourceArchive': ref(ARCHIVE),
        'excludedExistingSix': excluded, 'sourceResourceCount': TOTAL, 'declaredFramePositions': TOTAL,
        'decodedNonemptyPositions': TOTAL, 'independentRgbaClasses': TOTAL,
        'resources': resources, 'uniqueRgbaClasses': classes, 'sourceContacts': contacts, 'catalogVersionCoverage': coverage,
        'sourcePackageIndexAudit': {'sourceArchiveMember': PREFIX + 'data/object.idx', 'sourceIndexSha256': sha(index),
            'sourcePackageByteLength': package_size, 'familyPackedPathCount': 0, 'actualIndexParsed': True},
        'sourceGeometryDistribution': {'pixelModes': dict(Counter(str(r['metadata']['frames'][0]['pixelMode']) for r in resources)),
            'fullyOpaquePositions': sum(c['sourceFullyOpaque'] for c in classes)},
        'aliasPolicy': 'Only exact size+complete RGBA alias; original offsets remain per position',
        'sourceAlphaUsedToMaskOwnArt': False, 'sourcePixelsReused': False, 'originalProgramsExecuted': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'worldArtOrAttachmentCompleted': False,
        'sourceTimingVerified': False, 'sourceFrameDurationMs': None, 'pillowVersion': PILLOW_VERSION}
    save_json(HERE / 'source-records.json', source, check)
    save_json(HERE / 'source-contract.json', {'schemaVersion': 1, 'id': source['id'],
        'sourceArchiveSha256': ARCHIVE_SHA, 'sourceRecords': ref(HERE / 'source-records.json'),
        'items': resources, 'catalogVersionCoverage': coverage, 'sourceTimingVerified': False,
        'nativeRuntimeVerified': False, 'providedClientMutated': False}, check)
    return source


def image_jobs(source, check=False, documentation=True):
    by_number = {r['resourceNumber']: r for r in source['resources']}
    ready, pending = [], []
    style = [ROOT / 'references/image/01-mail-event.png', ROOT / 'references/image/team-ui-v2.png']
    for group, start in enumerate(range(0, TOTAL, 24), 1):
        classes = source['uniqueRgbaClasses'][start:start + 24]
        missing = [c['positions'][0]['resourceNumber'] for c in classes if c['positions'][0]['resourceNumber'] not in DESIGNS]
        if missing:
            pending.append({'jobId': f'frame-{group:02}', 'sourceResourcesAwaitingActualViewAndDesign': missing})
            continue
        require(group in VIEWED_PAGES, 'Source contact must be actually opened before writing observed designs')
        columns, rows = (5, 2) if group == 7 else (6, 4)
        cells, clauses = [], []
        for slot, item in enumerate(classes):
            number = item['positions'][0]['resourceNumber']
            resource = by_number[number]
            cells.append({'cellIndex': slot, 'row': slot // columns, 'column': slot % columns,
                'classIndex': item['classIndex'], 'resourceNumber': number, 'nativePath': resource['nativePath'],
                'sourceFrameIndex': 0, 'observedOwnDesign': DESIGNS[number], 'sourceFullyOpaque': item['sourceFullyOpaque'],
                'catalogEvidence': resource['catalogSemanticEvidence'],
                'sourceObservationNote': SOURCE_OBSERVATIONS.get(number)})
            clauses.append(f'格{slot + 1}（第{slot // columns + 1}行第{slot % columns + 1}列）：{DESIGNS[number]}')
        prompt = (f'绘制原创“灵葫大作战”道家Q版库存角色背景与脚下装饰小图集，严格{columns}列×{rows}行等分网格，行优先共{len(cells)}件。'
            'frame是原生资源类别名，不是要求头像框；按每格画脚下小景、气纹、花叶、光环或指定装饰。'
            '每格完整一件指定组合，整体宽高各占格子55%左右，在正中心摆放，每边至少40像素真实透明空白；所有星点、泡泡、花叶、细线、小附件完整留在本格。'
            '前两张参考只取本项目邮件与组队的温润手绘质感：象牙白、玉绿、暖金细边、深棕描线、朱红桃粉紫玉分别点缀，圆润清楚。'
            '第三张原图接触表只参考对应原物功能、方向、数量、形态和物件语义；不复制原像素、Alpha、旧品牌、联名角色或旧文字。'
            '原有人物/IP图形以独立原创灵葫、金玉云纹、Q版小灵兽等逐格设计替代；不添加示范佩戴者，不套同一张圆框填多格。'
            '明确为风景片或不透明纹理时，保留那一小块完整实心画面作为物件自身；禁止把实心纹理挖成空心框。'
            '整张图集的物件外侧必须真正Alpha0透明；无棋盘、白底、黑底、棕雾、泛光铺底、格线、边框、文字、编号、水印。'
            '格与格之间至少48像素全高/全宽连续透明走廊，外边至少40像素真透明；每件图形独立完整，不能跨格或被图边截断。\n' + '\n'.join(clauses))
        references = [*style, HERE / f'source-contact-{group:02}.png']
        job_id = f'frame-{group:02}'
        job = {'schemaVersion': 1, 'id': job_id, 'grid': {'columns': columns, 'rows': rows, 'order': 'row-major'},
            'subjectCount': len(cells), 'emptyCellIndices': [], 'cells': cells,
            'motherFile': f'assets/native-client-ui/frame-extra-v1/mother-{job_id}-v1.png',
            'sourceRecords': ref(HERE / 'source-records.json'), 'sourceContract': ref(HERE / 'source-contract.json'),
            'references': [{**ref(path), 'absolutePath': str(path.resolve()), 'purpose': purpose}
                for path, purpose in zip(references, ('已指定项目邮件界面的配色、层级、手绘材质',
                    '已指定项目组队界面的玉绿暖金象牙白与细描线',
                    '实际源物语义、数量、方向、轮廓；拼图所含原图见source.json'), strict=True)],
            'sourceReferenceCompositeMembers': json.loads(Path(str(references[-1]) + '.source.json').read_bytes())['members'],
            'sourceContactActuallyViewedOn': '2026-11-27',
            'sameCategoryAcceptedReferenceFound': False,
            'sameCategoryReferenceStatus': 'Only six existing frame candidates; visualAccepted=false, no accepted same-category image claimed',
            'input': {'prompt': prompt, 'referenced_image_paths': [str(p.resolve()) for p in references], 'transparent_background': True},
            'generationPerformed': False, 'requestedRawMarginPixels': 40, 'visibleThreshold': 8,
            'raw24pxOr48pxShortfallMustRemainWarning': True, 'completeOwnershipCellsOnly': True,
            'packagingMayAddTransparentPaddingOnly': True, 'sourceAlphaUsedToMaskOwnArt': False,
            'notWorldAnimationOrAttachment': True}
        save_json(HERE / f'imagegen-job-{job_id}.json', job, check, immutable=True)
        save(HERE / f'prompt-{job_id}-v1.txt', (prompt + '\n').encode('utf-8'), check, immutable=True)
        ready.append(job)
    result = {'schemaVersion': 1, 'id': source['id'], 'sourceRecords': ref(HERE / 'source-records.json'),
        'resourceCount': TOTAL, 'positions': TOTAL, 'independentRgbaClasses': TOTAL, 'preparedJobCount': len(ready),
        'expectedTotalJobs': 7, 'jobs': ready, 'pendingJobs': pending,
        'route': 'root builtin image_gen only; request preparation is not generation evidence',
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'worldArtOrAttachmentCompleted': False}
    save_json(HERE / 'imagegen-jobs.json', result, check)
    if documentation:
        document(source, result, check=check)
    return result


def document(source, plan, manifest=None, check=False):
    exported = manifest['convertedNativeResourceCount'] if manifest else 0
    value = {'schemaVersion': 1, 'id': source['id'], 'sourceRecords': ref(HERE / 'source-records.json'),
        'sourceContract': ref(HERE / 'source-contract.json'), 'sourceResources': TOTAL, 'sourcePositions': TOTAL,
        'uniqueSourceRgbaClasses': TOTAL, 'sourceContactsActuallyViewedPages': list(VIEWED_PAGES),
        'preparedJobs': plan['preparedJobCount'], 'expectedJobs': 7, 'nativeCandidatesExported': exported,
        'originalProgramsExecuted': False, 'nativeRuntimeVerified': False, 'visualAccepted': False,
        'worldArtOrAttachmentCompleted': False, 'fullGameArtComplete': False}
    if manifest:
        value.update({'manifest': ref(HERE / 'manifest.json'), 'rawWarnings': manifest['rawWarningCount'],
                      'nativeClipAudit': manifest['nativeClipAudit']})
    save_json(DOC, value, check)
    prose = ('# 道家Q版剩余角色背景与脚下装饰库存候选\n\n'
        '固定QQTang-Local v1.3.4 ZIP原frame160条，排除旧frame105–110六条后，本批154资源、154非空单帧、154独立完整RGBA。'
        '全为loose，object.idx实际解析无包内镜像；逐源尺寸/mode/原offset/非pixel结构保留。frame是源类别名，不能统画头像框。\n\n'
        'catalog版本848 PY显式category+resourceNumber两表均覆盖154全量；版本163 PYC只覆盖item66/commodity59，逐条真实版本与SHA见source-records。'
        '原程序、PYC均不执行，仅静态读数据。原有六件同类图仍候选，未称已验收；本批以项目指定邮件/组队图及逐页实际原物接触表作输入。\n\n'
        f'实际看过源接触表页：{list(VIEWED_PAGES)}；固定生图请求{plan["preparedJobCount"]}/7；已导出原生候选{exported}/154。'
        '每张job先固定input与绝对参考路径、用途及拼图原图，root生成前须实际打开相应输入图；转换器不调用模型。\n\n'
        '完整母图和矩形归属cell保留。实际3px归属走廊不得有Alpha≥8；raw24px留白/48px带不足按实保留WARN。'
        '仅四周加24px真实Alpha0，原区域RGBA与母图重拼须一致；不键色、不删组件、不抬阈值、不把minAlpha0当作全透明。'
        '原有实心纹理按实心物件设计，不强迫挖透明洞。存在真连接或不明边界即停止切格并做最小实际修稿请求。\n\n'
        '库存不等于世界动作/挂点；用户视觉、原时序、实际客户端与整款游戏均待验。未操作实际client、bundle、Git或旧冻结批。\n\n'
        '只读重放：scripts/build-native-frame-extra.py --source --check；生图后 --gate；全批导出后 --check。\n')
    if manifest:
        prose += ('\n实际参考图逐成图清单：'
            '[reference-inputs.json](' + (HERE / 'reference-inputs.json').as_posix() + ')。'
            '每张native图和每张交付接触表均列真实图像输入绝对路径与用途；项目快照保留F盘原路径及SHA，'
            '每张源接触拼图逐项列所含原PNG，修稿裁片继续链接原母图、生成记录与完整矩形。\n')
    save(DOC.with_suffix('.md'), prose.encode('utf-8'), check)
    save(HERE / 'README.md', prose.encode('utf-8'), check)


def checked_request(job):
    """A correction is a new immutable request, never a silently changed input."""
    request_path = HERE / f'imagegen-job-{job["id"]}.json'
    selection_path = HERE / 'selected-generation-requests.json'
    if selection_path.exists():
        selected = json.loads(selection_path.read_bytes()).get('requests', {}).get(job['id'])
        if selected:
            request_path = ROOT / selected['file']
            require(request_path.resolve().is_relative_to(HERE.resolve())
                    and ref(request_path) == selected, 'Selected generation request SHA/path differs')
    request = json.loads(request_path.read_bytes())
    keys = ('classIndex', 'resourceNumber', 'nativePath', 'sourceFrameIndex')
    require(request['id'] == job['id'] and request['grid'] == job['grid']
            and request['subjectCount'] == job['subjectCount']
            and [tuple(c[k] for k in keys) for c in request['cells']] == [tuple(c[k] for k in keys) for c in job['cells']],
            'Selected corrected request changes source class binding')
    return request, request_path


def verified_master(request, request_path):
    path = ROOT / request['motherFile']
    require(path.resolve().is_relative_to(HERE.resolve()) and path.suffix == '.png', 'Frame mother escaped batch')
    if not path.is_file():
        return None, None, []
    generation_path = Path(str(path) + '.generation.json')
    generation = json.loads(generation_path.read_bytes())
    master = ref(path)
    require(generation['file'] == master['file'] and generation['sha256'] == master['sha256']
            and generation.get('tool') == 'image_gen.imagegen' and generation.get('route') == 'builtin'
            and generation.get('art_source') == 'host_image' and generation.get('generationCount') == 1,
            'Frame actual host-image identity differs')
    submission = ROOT / generation['submission']['file']
    require(ref(submission) == generation['submission'], 'Actual submission SHA differs')
    submitted = json.loads(submission.read_bytes())['input']
    require(submitted == request['input'] and submitted.get('transparent_background') is True,
            'Actual frame input differs from selected immutable request')
    if request.get('minimalRealImageRepair'):
        provenance = json.loads((ROOT / request['sourceProvenance']['file']).read_bytes())
        crop_ref = {'file': provenance['file'], 'sha256': provenance['sha256']}
        require(generation.get('editedFrom') == crop_ref,
                'Actual minimal repair generation must explicitly retain its input crop edit lineage')
    with Image.open(path) as actual:
        require(actual.mode == 'RGBA' and min(actual.size) >= 512
                and list(actual.size) == generation['nativeSize'], 'Frame mother mode/extent differs')
        image = actual.copy()
    evidence = paint_evidence({'generationRecord': ref(generation_path), 'sourceRecord': ref(request_path)})
    return image, {'master': master, 'generationRecord': ref(generation_path), 'imagegenRequest': ref(request_path)}, evidence


def measured_band(alpha, rectangle):
    plane = alpha.crop(tuple(rectangle))
    counts = plane.histogram()
    return {'rectLTRB': list(rectangle), 'alphaExtrema': list(plane.getextrema()), 'alpha0PixelCount': counts[0],
            'lowAlpha1To7PixelCount': sum(counts[1:8]), 'alpha8PixelCount': sum(counts[8:]),
            'visibleThreshold': 8, 'lowAlphaNotClaimedAsAlpha0': True}


def whole_partition(request, request_path, policy=None, suppressed_classes=()):
    image, origin, evidence = verified_master(request, request_path)
    if image is None:
        return {}, {'jobId': request['id'], 'passedOwnership': False, 'warnings': [],
                    'blockers': [{'id': 'awaiting-real-builtin-mother', 'expectedFile': request['motherFile']}]}, evidence
    columns, rows = request['grid']['columns'], request['grid']['rows']
    require(columns * rows == len(request['cells']), 'Every ownership grid cell must have one explicit source binding')
    nominal_x = [image.width * i // columns for i in range(columns + 1)]
    nominal_y = [image.height * i // rows for i in range(rows + 1)]
    cuts_x, cuts_y = nominal_x, nominal_y
    row_x = None
    if policy:
        require(policy['master'] == origin['master'] and policy['actualSize'] == list(image.size),
                'Frame ownership policy refers to another mother')
        cuts_x, cuts_y = policy['cutsX'], policy['cutsY']
        row_x = policy.get('rowCutsX')
    require(len(cuts_x) == columns + 1 and len(cuts_y) == rows + 1
            and cuts_x[0] == cuts_y[0] == 0 and cuts_x[-1] == image.width and cuts_y[-1] == image.height
            and all(a < b for cuts in (cuts_x, cuts_y) for a, b in zip(cuts, cuts[1:])), 'Invalid complete partition')
    row_x = row_x or [cuts_x] * rows
    require(len(row_x) == rows and all(len(cuts) == columns + 1 and cuts[0] == 0 and cuts[-1] == image.width
            and all(a < b for a, b in zip(cuts, cuts[1:])) for cuts in row_x), 'Invalid row ownership partition')
    alpha = image.getchannel('A')
    warnings, blockers, cells, cell_reports = [], [], {}, []
    if alpha.histogram()[0] == 0:
        blockers.append({'id': 'atlas-has-no-actual-Alpha0-exterior'})
    nominal_bands = base.strips(alpha, nominal_x, 'x', 1) + base.strips(alpha, nominal_y, 'y', 1)
    warnings.extend({'id': 'WARN-raw-nominal3px-crossing', **b} for b in nominal_bands if b['alpha8PixelCount'])
    raw48 = base.strips(alpha, cuts_x, 'x', 24) + base.strips(alpha, cuts_y, 'y', 24)
    warnings.extend({'id': 'WARN-raw48px-corridor-under24-per-side', **b} for b in raw48 if b['alpha8PixelCount'])
    replay = Image.new('RGBA', image.size)
    for slot, mapping in enumerate(request['cells']):
        row, col = divmod(slot, columns)
        rect = (row_x[row][col], cuts_y[row], row_x[row][col + 1], cuts_y[row + 1])
        picture = image.crop(rect)
        replay.paste(picture, (rect[0], rect[1]))  # Exact completeRGBA, never mask/composite.
        plane = picture.getchannel('A')
        bounds = plane.point(lambda value: 255 if value >= 8 else 0).getbbox()
        margins = [bounds[0], bounds[1], picture.width - bounds[2], picture.height - bounds[3]] if bounds else None
        bands = [measured_band(alpha, band['rectLTRB']) for band in base.cell_edge_bands(alpha, rect, 1)]
        margin_bands = [measured_band(alpha, band['rectLTRB']) for band in base.cell_edge_bands(alpha, rect, 24)]
        crossings = [{'id': 'visible-art-crosses-real3px-ownership', 'classIndex': mapping['classIndex'], **b}
                     for b in bands if b['alpha8PixelCount']]
        selected = mapping['classIndex'] not in suppressed_classes
        report = {'cellIndex': slot, 'classIndex': mapping['classIndex'], 'resourceNumber': mapping['resourceNumber'],
            'sourceRectLTRB': list(rect), 'visibleAlpha8BBox': list(bounds) if bounds else None,
            'visibleMarginsLTRB': margins, **base.alpha_distribution(plane),
            'actualOwnership3pxBands': bands, 'raw24pxPerSideBands': margin_bands,
            'sourceFullyOpaque': mapping.get('sourceFullyOpaque'), 'selectedForNative': selected}
        if not selected:
            report['unusedOriginalBlockersRetained'] = crossings
            report['selectionReason'] = 'Replaced only by explicitly bound minimal real-image repair; original RGBA retained'
        else:
            blockers.extend(crossings)
            if bounds is None:
                blockers.append({'id': 'missing-independent-visible-subject', 'classIndex': mapping['classIndex']})
            else:
                if plane.getextrema()[1] < 200:
                    warnings.append({'id': 'WARN-whole-subject-semitransparent-review-at-native-scale',
                                     'classIndex': mapping['classIndex'], 'actualMaximumAlpha': plane.getextrema()[1],
                                     'visibleThresholdUnchanged': 8})
                cells[mapping['classIndex']] = (picture.copy(), {**origin, 'jobId': request['id'], 'cellIndex': slot,
                    'sourceRectLTRB': list(rect), 'observedOwnDesign': mapping['observedOwnDesign'],
                    'rawVisibleAlpha8BBox': list(bounds), 'sourceFullyOpaque': mapping.get('sourceFullyOpaque')})
        if margins and min(margins) < 24:
            warnings.append({'id': 'WARN-original-cell-margin-below24', 'requiredMargin': 24,
                             'classIndex': mapping['classIndex'], 'actualMarginsLTRB': margins})
        cell_reports.append(report)
    require(replay.tobytes() == image.tobytes(), 'Complete rectangular cells do not reassemble exact mother RGBA')
    report = {'jobId': request['id'], **origin, 'actualSize': list(image.size),
        'alphaExtrema': list(alpha.getextrema()), **base.alpha_distribution(alpha), 'grid': request['grid'],
        'nominalCutsX': nominal_x, 'nominalCutsY': nominal_y, 'ownershipCutsX': cuts_x, 'ownershipCutsY': cuts_y,
        'ownershipRowCutsX': row_x, 'nominal3pxBands': nominal_bands, 'raw48pxBands': raw48,
        'cells': cell_reports, 'warnings': warnings, 'blockers': blockers, 'passedOwnership': not blockers,
        'wholeMotherRgbaReassemblyVerified': True, 'motherRgbaSha256': sha(image.tobytes()),
        'rawPixelsEdited': False, 'largestComponentSelection': False, 'worldAttachmentOffsets': False}
    return cells, report, evidence


def gate_masters(plan):
    policies_path = HERE / 'ownership-cuts.json'
    policies = json.loads(policies_path.read_bytes()).get('masters', {}) if policies_path.exists() else {}
    repair_selection = HERE / 'cell-repairs.json'
    repairs = json.loads(repair_selection.read_bytes()).get('requests', []) if repair_selection.exists() else []
    full_jobs = json.loads((HERE / 'imagegen-jobs.json').read_bytes())['jobs']
    all_bindings = {c['classIndex']: c for job in full_jobs for c in job['cells']}
    original_ids = {job['id'].casefold() for job in full_jobs}
    original_mothers = {(ROOT / checked_request(job)[0]['motherFile']).resolve() for job in full_jobs}
    require(len(original_mothers) == len(full_jobs), 'Original frame requests must use distinct mother files')
    suppressed, repair_requests, repair_ids, repair_mothers = set(), [], set(), set()
    for record in repairs:
        path = ROOT / record['file']
        require(path.resolve().is_relative_to(HERE.resolve()) and ref(path) == record,
                'Minimal repair request SHA/path differs')
        request = json.loads(path.read_bytes())
        require(request.get('minimalRealImageRepair') is True and request.get('sourceProvenance'),
                'Minimal repair must retain an explicit original completeRGBA source crop')
        require(request['id'].casefold() not in original_ids | repair_ids
                and (ROOT / request['motherFile']).resolve() not in original_mothers | repair_mothers
                and request['subjectCount'] == len(request['cells']), 'Minimal repair identity/count/mother differs')
        require(re.fullmatch(r'frame-[A-Za-z0-9-]+', request['id']), 'Invalid isolated repair identity')
        repair_ids.add(request['id'].casefold())
        repair_mothers.add((ROOT / request['motherFile']).resolve())
        for cell in request['cells']:
            original = all_bindings[cell['classIndex']]
            require(all(cell[k] == original[k] for k in ('classIndex', 'resourceNumber', 'nativePath', 'sourceFrameIndex'))
                    and cell['classIndex'] not in suppressed, 'Repair source binding duplicate/differs')
            suppressed.add(cell['classIndex'])
        repair_requests.append((request, path))
    cells, reports, evidence = {}, [], {}
    selected_classes = {c['classIndex'] for job in plan['jobs'] for c in job['cells']}
    for job in plan['jobs']:
        request, path = checked_request(job)
        local, report, verified = whole_partition(request, path, policies.get(job['id']), suppressed)
        cells.update(local)
        reports.append(report)
        for record in verified:
            require(evidence.setdefault(record['file'], record) == record, 'Conflicting frame evidence')
    for request, path in repair_requests:
        if not selected_classes.intersection(c['classIndex'] for c in request['cells']):
            continue
        crop_provenance_path = ROOT / request['sourceProvenance']['file']
        require(ref(crop_provenance_path) == request['sourceProvenance'], 'Repair crop provenance SHA differs')
        crop_provenance = json.loads(crop_provenance_path.read_bytes())
        crop_path, parent_path = ROOT / crop_provenance['file'], ROOT / crop_provenance['derivedFrom']['file']
        require(ref(crop_path)['sha256'] == crop_provenance['sha256']
                and ref(parent_path) == crop_provenance['derivedFrom'], 'Repair crop/parent SHA differs')
        require(crop_path.resolve() in {Path(value).resolve() for value in request['input']['referenced_image_paths']},
                'Actual minimal repair input must include the complete original crop')
        crop_rectangle = tuple(crop_provenance['operation']['sourceRectLTRB'])
        with Image.open(parent_path) as parent, Image.open(crop_path) as crop:
            require(parent.mode == crop.mode == 'RGBA' and len(crop_rectangle) == 4
                    and 0 <= crop_rectangle[0] < crop_rectangle[2] <= parent.width
                    and 0 <= crop_rectangle[1] < crop_rectangle[3] <= parent.height
                    and parent.crop(crop_rectangle).size == crop.size
                    and parent.crop(crop_rectangle).tobytes() == crop.tobytes(),
                    'Repair input is not a complete unchangedRGBA source rectangle')
        for cell in request['cells']:
            matched = [(m, c) for m in reports for c in m.get('cells', [])
                       if c['classIndex'] == cell['classIndex']]
            # A single-page read-only gate may include another class in the same
            # small repair. Its actual selected page is validated at full export.
            if cell['classIndex'] not in selected_classes:
                continue
            require(len(matched) == 1 and matched[0][0]['master'] == crop_provenance['derivedFrom'],
                    'Minimal repair crop is not from this class selected original mother')
            require(crop_provenance['generationRecord'] == matched[0][0]['generationRecord'],
                    'Minimal repair crop generation record is not the actual original mother lineage')
            rectangle = matched[0][1]['sourceRectLTRB']
            require(crop_rectangle[0] <= rectangle[0] < rectangle[2] <= crop_rectangle[2]
                    and crop_rectangle[1] <= rectangle[1] < rectangle[3] <= crop_rectangle[3],
                    'Minimal repair crop truncates an original ownership cell')
        local, report, verified = whole_partition(request, path, policies.get(request['id']))
        cells.update({key: value for key, value in local.items() if key in selected_classes})
        reports.append(report)
        for record in verified + paint_evidence({'sourceRecord': request['sourceProvenance']}):
            require(evidence.setdefault(record['file'], record) == record, 'Conflicting minimal repair evidence')
    return cells, {'schemaVersion': 1, 'id': 'native-frame-extra-v1', 'masters': reports,
        'allOwnershipPassed': all(r['passedOwnership'] for r in reports), 'selectedCellCount': len(cells),
        'selectedExpectedClassCount': len(selected_classes), 'rawMarginWarningsPreserved': True,
        'transparentPaddingRequired': 24, 'visibleThreshold': 8,
        'minimalRepairClasses': sorted(suppressed & selected_classes),
        'verifiedPaintEvidenceFiles': [evidence[key] for key in sorted(evidence)],
        'visualAccepted': False, 'nativeRuntimeVerified': False}


def native_contacts(items, check=False):
    contacts = []
    for start in range(0, len(items), 24):
        subset = items[start:start + 24]
        columns, width, half = 6, 234, 194
        sheet = Image.new('RGB', (columns * width, ((len(subset) + columns - 1) // columns) * half * 2), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for slot, item in enumerate(subset):
            x, y = slot % columns * width, slot // columns * half * 2
            sheet.paste('#173e36', (x, y + half, x + width, y + 2 * half))
            frame = item['frames'][0]
            picture = Image.open(ROOT / frame['file']).convert('RGBA')
            large = picture.resize((picture.width * 2, picture.height * 2), Image.Resampling.NEAREST)
            for top, ink in ((y, '#244c41'), (y + half, '#fff3df')):
                draw.text((x + 5, top + 4), f'frame{item["resourceNumber"]} native1x +2x', fill=ink)
                sheet.paste(picture, (x + 5, top + 40), picture)
                sheet.paste(large, (x + 83, top + 22), large)
                draw.text((x + 5, top + 172), f'{picture.width}x{picture.height} off={frame["frameOffset"]}', fill=ink)
        path = HERE / f'contact-native-light-dark-{start // 24 + 1:02}.png'
        save_png(path, sheet, check)
        contacts.append(ref(path))
    return contacts


def actual_reference_report(items, previews, audit, check=False):
    """Describe actual selected inputs per image, with snapshots and composites."""
    jobs, composites = {}, {}
    for mother in audit['masters']:
        request_path = ROOT / mother['imagegenRequest']['file']
        request = json.loads(request_path.read_bytes())
        generation = json.loads((ROOT / mother['generationRecord']['file']).read_bytes())
        submission = json.loads((ROOT / generation['submission']['file']).read_bytes())['input']
        require(submission == request['input'], 'Reference report cannot relabel actual submitted inputs')
        described = {str(Path(r.get('absolutePath', str(ROOT / r['file']))).resolve()): r
                     for r in request.get('references', [])}
        inputs = []
        for value in submission['referenced_image_paths']:
            path = Path(value).resolve()
            known = described.get(str(path), {})
            entry = {**ref(path), 'absolutePath': str(path),
                'purpose': known.get('purpose', '以此不可变请求的精确提示词指定用途为准')}
            source_path = Path(str(path) + '.source.json')
            if source_path.is_file():
                source_record = json.loads(source_path.read_bytes())
                entry['sourceRecord'] = ref(source_path)
                if source_record.get('sourceAbsolutePath'):
                    require(source_record['file'] == entry['file'] and source_record['sha256'] == entry['sha256'],
                            'Style snapshot/source record identity differs')
                    entry['snapshotOriginAbsolutePath'] = source_record['sourceAbsolutePath']
                    entry['snapshotCopiedOn'] = source_record.get('copiedOn')
                    entry['snapshotCopyOperation'] = source_record.get('operation')
                if source_record.get('members'):
                    members = []
                    for member in source_record['members']:
                        original = ROOT / member['sourcePng']['file']
                        require(ref(original) == member['sourcePng'], 'Reference composite member SHA differs')
                        members.append({'absolutePath': str(original.resolve()), **member['sourcePng'],
                            'classIndex': member['classIndex'], 'resourceNumber': member['resourceNumber'],
                            'nativePath': member['nativePath']})
                    composites[str(path)] = {**ref(path), 'absolutePath': str(path),
                        'sourceRecord': ref(source_path), 'members': members,
                        'purpose': '只参考原物类型、数量、方向和语义；不复用原像素或Alpha'}
                    entry['compositeMembersListedAtAbsolutePath'] = str(path)
            provenance_path = Path(str(path) + '.provenance.json')
            if provenance_path.is_file():
                provenance = json.loads(provenance_path.read_bytes())
                entry['provenance'] = ref(provenance_path)
                if provenance.get('derivedFrom') and provenance.get('operation', {}).get('sourceRectLTRB'):
                    parent = ROOT / provenance['derivedFrom']['file']
                    entry['completeRgbaCropOf'] = {'absolutePath': str(parent.resolve()),
                        **provenance['derivedFrom'], 'sourceRectLTRB': provenance['operation']['sourceRectLTRB'],
                        'generationRecord': provenance.get('generationRecord')}
            inputs.append(entry)
        jobs[mother['jobId']] = {'jobId': mother['jobId'], 'request': ref(request_path),
            'requestAbsolutePath': str(request_path.resolve()), 'mother': mother['master'],
            'motherAbsolutePath': str((ROOT / mother['master']['file']).resolve()),
            'generationRecord': mother['generationRecord'], 'actualImageInputReferences': inputs,
            'sameCategoryAcceptedReferenceFound': False,
            'sameCategoryReferenceStatus': '旧六件frame仍为候选；未声称已视觉验收'}
    images = []
    for item in items:
        frame = item['frames'][0]
        origin = frame['derivedFrom']
        job = jobs[origin['jobId']]
        images.append({'resourceNumber': item['resourceNumber'], 'nativePath': item['nativePath'],
            'nativeFileAbsolutePath': str((ROOT / item['file']).resolve()),
            'decodedImageAbsolutePath': str((ROOT / frame['file']).resolve()),
            'referenceJobId': origin['jobId'], 'actualImageInputReferences': job['actualImageInputReferences']})
    contacts = []
    for index, preview in enumerate(previews):
        subset = items[index * 24:(index + 1) * 24]
        job_ids = sorted({item['frames'][0]['derivedFrom']['jobId'] for item in subset})
        actual_inputs = []
        for job_id in job_ids:
            for entry in jobs[job_id]['actualImageInputReferences']:
                if entry not in actual_inputs:
                    actual_inputs.append(entry)
        contacts.append({**preview, 'imageAbsolutePath': str((ROOT / preview['file']).resolve()),
            'nativeResourceNumbers': [item['resourceNumber'] for item in subset],
            'referenceJobIds': job_ids, 'actualImageInputReferences': actual_inputs,
            'operation': 'Only frozen native PNG compositing on light/dark backgrounds; no image model call'})
    output = {'schemaVersion': 1, 'id': 'native-frame-extra-v1-actual-reference-inputs',
        'selectedGenerationRequests': ref(HERE / 'selected-generation-requests.json'),
        'referenceJobs': [jobs[key] for key in sorted(jobs)], 'nativeImages': images,
        'deliveryContacts': contacts, 'referenceComposites': [composites[key] for key in sorted(composites)],
        'snapshotPolicy': 'Actual image inputs are repository snapshots. Each snapshot source record retains its original user F-drive absolute path and exact byte SHA; historical old references are not relabelled as current inputs.',
        'worldArtOrAttachmentCompleted': False, 'nativeRuntimeVerified': False, 'visualAccepted': False}
    path = HERE / 'reference-inputs.json'
    save_json(path, output, check)
    return ref(path)


def export(source, plan, check=False):
    require(plan['preparedJobCount'] == 7 and not plan['pendingJobs'], 'All154 actual observed designs required')
    cells, audit = gate_masters(plan)
    require(audit['allOwnershipPassed'] and len(cells) == TOTAL,
            'Real frame gate blockers: ' + json.dumps([{'jobId': m['jobId'], 'blockers': m['blockers']}
                for m in audit['masters'] if m['blockers']], ensure_ascii=False))
    visual_review_path = HERE / 'raw-visual-review-20261127.json'
    if visual_review_path.exists():
        known_repairs = {r['classIndex'] for r in json.loads(visual_review_path.read_bytes()).get('requiredMinimalRealImageRepairs', [])}
        require(known_repairs <= set(audit['minimalRepairClasses']),
                'Known actual visual cardinality defect still requires its selected real-image repair: '
                + str(sorted(known_repairs - set(audit['minimalRepairClasses']))))
    save_json(HERE / 'master-grid-audit.json', audit, check)
    # Preserve every complete original ownership crop, including the old cells
    # superseded by a minimal repair; raw mothers themselves are never rewritten.
    for mother in audit['masters']:
        with Image.open(ROOT / mother['master']['file']) as image:
            reassembled = Image.new('RGBA', image.size)
            for record in mother['cells']:
                rectangle = tuple(record['sourceRectLTRB'])
                picture = image.crop(rectangle)
                path = HERE / 'raw-ownership' / mother['jobId'] / f'class-{record["classIndex"]:03}.png'
                save_png(path, picture, check)
                reassembled.paste(picture, rectangle[:2])
                save_json(Path(str(path) + '.provenance.json'), {'schemaVersion': 1, **ref(path),
                    'derivedFrom': mother['master'], 'generationRecord': mother['generationRecord'],
                    'operation': {'type': 'complete unchangedRGBA rectangular ownership crop',
                                  'sourceRectLTRB': list(rectangle), 'selectedForNative': record['selectedForNative'],
                                  'pixelsEdited': False, 'allComponentsRetained': True},
                    'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            require(reassembled.tobytes() == image.tobytes(), 'Raw ownership disk plan fails whole-mother RGBA reassembly')
    items, unique = [], set()
    with zipfile.ZipFile(ARCHIVE) as archive:
        for original in source['resources']:
            native = original['metadata']['frames'][0]
            index = original['positions'][0]['classIndex']
            raw_cell, origin = cells[index]
            raw_path = HERE / 'raw-cells' / f'class-{index:03}.png'
            save_png(raw_path, raw_cell, check)
            source_png = ROOT / source['uniqueRgbaClasses'][index]['sourcePng']['file']
            raw_provenance = Path(str(raw_path) + '.provenance.json')
            save_json(raw_provenance, {'schemaVersion': 1, **ref(raw_path), 'derivedFrom': origin['master'],
                'generationRecord': origin['generationRecord'], 'sourceRecord': ref(Path(str(source_png) + '.source.json')),
                'imagegenRequest': origin['imagegenRequest'],
                'operation': {'type': 'complete rawRGBA rectangle crop', **origin, 'pixelsEdited': False,
                              'sourceAlphaReused': False, 'allComponentsRetained': True},
                'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            padded = base.complete_cell_padding(raw_cell)
            painted_path = HERE / 'painted-cells' / f'class-{index:03}.png'
            save_png(painted_path, padded, check)
            provenance = Path(str(painted_path) + '.provenance.json')
            save_json(provenance, {'schemaVersion': 1, **ref(painted_path), 'derivedFrom': ref(raw_path),
                'sourceRecord': ref(raw_provenance), 'generationRecord': origin['generationRecord'],
                'operation': {'type': 'add24px actualAlpha0 around complete unchangedRGBA cell',
                    'paddingLTRB': [24, 24, 24, 24], 'originalRGBABytesInsidePadPreserved': True,
                    'backgroundKeyed': False, 'pixelsDeleted': False, 'largestComponentSelection': False},
                'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            fitted, operation = fit_base.visible_fit_full_cell(padded, (native['width'], native['height']))
            raw = archive.read(original['sourceArchiveMember'])
            require(sha(raw) == original['sourceSha256'], 'Original frame SHA differs')
            encoded, _, decoded = codec.replace_frames(raw, {0: fitted})
            begin, end = native['pixelDataOffset'], native['pixelDataOffset'] + native['pixelByteLength']
            require(len(raw) == len(encoded) and raw[:begin] == encoded[:begin] and raw[end:] == encoded[end:],
                    'Frame nonpixel bytes changed')
            inspected, _ = codec.reader.inspect_dimg(encoded, metadata_only=True)
            expected = copy.deepcopy(original['metadata'])
            expected['sha256'] = sha(encoded)
            expected['frames'][0]['encodedPixelSha256'] = sha(encoded[begin:end])
            require(inspected == expected and len(decoded) == 1 and decoded[0][0] == native,
                    'Frame metadata/full structure differs')
            picture = decoded[0][1]
            require(picture.getchannel('A').getextrema()[1] >= 8, 'Native frame has no visible paint')
            # No minimum-Alpha requirement: an observed opaque source subject
            # or self-contained scene may correctly remain an opaque native tile.
            key = (picture.size, sha(picture.tobytes()))
            require(key not in unique, 'Independent frame classes collapsed')
            unique.add(key)
            patch, png = HERE / 'patch' / original['nativePath'], HERE / 'decoded' / f'frame{original["resourceNumber"]}-00.png'
            save(patch, encoded, check)
            save_png(png, picture, check)
            disk = patch.read_bytes()
            disk_metadata, _ = codec.reader.inspect_dimg(disk, metadata_only=True)
            require(disk == encoded and disk_metadata == inspected
                    and codec.decode_native_frame(disk, native).tobytes() == Image.open(png).tobytes(),
                    'Actual disk native/PNG RGBA readback differs')
            frame = {**ref(png), 'index': 0, 'sourceFrameIndex': 0, 'empty': False,
                'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                'frameOffset': native['frameOffset'], 'decodedRgbaSha256': key[1],
                'alphaExtrema': list(picture.getchannel('A').getextrema()),
                'derivedFrom': {**ref(painted_path), 'provenance': ref(provenance), **origin},
                'operation': operation, 'sourceFrameDurationMs': None}
            items.append({**ref(patch), 'nativePath': original['nativePath'], 'resourceNumber': original['resourceNumber'],
                'sourceSha256': original['sourceSha256'], 'sourceLoose': True, 'sourcePacked': False,
                'sourceDeclaredCanvas': original['metadata']['declaredCanvas'], 'frames': [frame],
                'sourceFullyOpaque': source['uniqueRgbaClasses'][index]['sourceFullyOpaque'],
                'catalogSemanticEvidence': original['catalogSemanticEvidence'],
                'verifiedPaintEvidenceFiles': paint_evidence({'provenance': ref(provenance)}),
                'technicalFormatVerified': True, 'nonpixelSourceBytesPreserved': True,
                'nativeEncodedRoundTripVerified': True, 'sourceFrameOrderPreserved': True,
                'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    generation_by_file = {m['generationRecord']['file']: m['generationRecord'] for m in audit['masters']}
    generation_records = [generation_by_file[key] for key in sorted(generation_by_file)]
    manifest = {'schemaVersion': 1, 'id': source['id'], 'scope': '154 independently painted frame inventory-only stills',
        'sourceContract': ref(HERE / 'source-contract.json'), 'sourceRecords': ref(HERE / 'source-records.json'),
        'imagegenJobs': ref(HERE / 'imagegen-jobs.json'), 'items': items,
        'convertedNativeResourceCount': TOTAL, 'sourcePositions': TOTAL, 'independentSourceRgbaClasses': TOTAL,
        'selectedMasterAtlasCount': len({origin['master']['file'] for _, origin in cells.values()}),
        'originalAtlasCount': 7, 'minimalRealImageRepairClasses': audit['minimalRepairClasses'],
        'verifiedUpstreamGenerationRecords': generation_records,
        'reportedUpstreamGenerationCountIncludingEdits': sum(json.loads((ROOT / r['file']).read_bytes())['generationCount']
                                                           for r in generation_records),
        'generationCountScope': 'This batch original atlases plus actual selected minimal repairs; historical reference/exclusion-stock generations are not counted as new calls',
        'masterGridAudit': ref(HERE / 'master-grid-audit.json'),
        'rawWarningCount': sum(len(r['warnings']) for r in audit['masters']),
        'packaging': 'Only24px actualAlpha0 around complete rawRGBA ownership cells; exactRGBA crop and whole-mother reassembly',
        'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/build-native-fpack-extra.py'),
            ref(ROOT / 'scripts/native-ui-format.py'), ref(ROOT / 'scripts/inspect-reference-dimg.py'),
            ref(ROOT / 'scripts/build-native-emotion-static.py'), ref(ROOT / 'scripts/build-native-mouth-extra.py'),
            ref(ROOT / 'scripts/native-ui-catalog-brand.py')],
        'pillowVersion': PILLOW_VERSION, 'previews': native_contacts(items, check),
        'nativeClipAudit': {'visibleAlpha8PixelsClipped': sum(i['frames'][0]['operation']['visibleAlpha8PixelsClipped'] for i in items),
            'lowAlpha1To7PixelsClipped': sum(i['frames'][0]['operation']['lowAlpha1To7PixelsClipped'] for i in items),
            'fullRawMothersAndCellsRetained': True, 'largestComponentSelection': False},
        'nonpixelSourceBytesPreserved': True, 'nativeFrameStructurePreserved': True,
        'sourceAlphaReused': False, 'sourcePixelsReused': False, 'art_source': 'host_image',
        'nativeBuildInvokesImageModel': False, 'sourceFrameDurationMs': None, 'sourceTimingVerified': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False, 'installedToClient': False,
        'providedClientMutated': False, 'worldArtOrAttachmentCompleted': False, 'fullGameArtComplete': False}
    for name, key in (('selected-generation-requests.json', 'selectedGenerationRequests'),
                      ('ownership-cuts.json', 'ownershipCuts'), ('cell-repairs.json', 'cellRepairSelection'),
                      ('raw-visual-review-20261127.json', 'rawVisualReview')):
        if (HERE / name).exists():
            manifest[key] = ref(HERE / name)
    manifest['referenceInputs'] = actual_reference_report(items, manifest['previews'], audit, check)
    save_json(HERE / 'manifest.json', manifest, check)
    document(source, plan, manifest, check)
    return {'nativeResources': TOTAL, 'nativePositions': TOTAL, 'uniqueNativeRgbaClasses': len(unique),
            'rawWarningCount': manifest['rawWarningCount'], 'nativeClipAudit': manifest['nativeClipAudit'],
            'readOnlyReplay': check, 'manifestSha256': ref(HERE / 'manifest.json')['sha256'], 'actualClientMutated': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', action='store_true')
    parser.add_argument('--gate', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--job', choices=[f'frame-{i:02}' for i in range(1, 8)])
    args = parser.parse_args()
    require(not (args.source and args.gate), 'Choose source or gate')
    require(args.job is None or args.gate, '--job only selects a read-only mother gate')
    if args.gate:
        plan = json.loads((HERE / 'imagegen-jobs.json').read_bytes())
        if args.job:
            plan = {**plan, 'jobs': [j for j in plan['jobs'] if j['id'] == args.job]}
        _, audit = gate_masters(plan)
        print(json.dumps({'allOwnershipPassed': audit['allOwnershipPassed'],
            'selectedCellCount': audit['selectedCellCount'], 'selectedExpectedClassCount': audit['selectedExpectedClassCount'],
            'rawWarningCount': sum(len(m['warnings']) for m in audit['masters']),
            'masters': [{'jobId': m['jobId'], 'passedOwnership': m['passedOwnership'], 'blockers': m['blockers']}
                        for m in audit['masters']]}, ensure_ascii=False))
        return
    source = sources(args.check)
    plan = image_jobs(source, args.check, documentation=not (HERE / 'manifest.json').exists())
    if args.source:
        result = {'sourceResourceCount': TOTAL, 'declaredFramePositions': TOTAL, 'decodedNonemptyPositions': TOTAL,
                  'independentRgbaClasses': TOTAL, 'preparedJobs': plan['preparedJobCount']}
    else:
        result = export(source, plan, args.check)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
