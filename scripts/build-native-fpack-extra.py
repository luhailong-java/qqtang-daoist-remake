"""Prepare and export remaining original Daoist-Q fpack inventory icon states.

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
HERE = ROOT / 'assets/native-client-ui/fpack-extra-v1'
DOC = ROOT / 'docs/NATIVE_FPACK_EXTRA_20261116.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EXCLUDED = (1, 2, 3, 13, 15, 18)
# Add a design only after its actual decoded source contact has been viewed.
# Keep real accessory type, count and orientation; replace commercial identities.
DESIGNS = {
    14: '鸡羽小背翼：一对短圆暖金羽翼向左右上展开，中央一小椭圆绒羽结，细玉绿与朱红点缀，不能画整只鸡。',
    19: '火凤双翼：左右两只各自向上展开的朱红羽翼，翼尖升起暖金短火舌、细金骨线，中央留空，无鸟身。',
    20: '原创雷纹灵锤，斜向右上置放的细金长柄，上端两枚相接圆鼓金锤首，柄底一小星叶扣，玉绿刻纹；不是影视方锤。',
    21: '情缘短披风，朱红与桃红两片垂布，顶端细弧金领圈，中央一枚小葫芦心扣，两侧外展下垂。',
    22: '只画单独左件白羽翼：单侧象牙白羽翼向画面左侧弯展，根部在右上、羽梢朝左下，细金羽根和一枚玉扣；绝不画第二只翼。',
    23: '只画单独右件白羽翼：单侧象牙白羽翼向画面右侧弯展，根部在左上、羽梢朝右下，细金羽根和一枚玉扣；绝不画第二只翼。',
    24: '星光白羽背翼，一对向左右上张开的象牙白层叠羽翼，中央玉绿小连接扣，下方三颗独立暖金小星点完整保留。',
    25: '打开的中华折扇，象牙白扇面、暖金细扇骨、三枚朱砂小云印、底端短玉绿流苏，不画文字或手。',
    26: '龙骨背翼，左右一对深靛玉色弯角龙翼，顶端各两根上挑短鳍，内侧细金骨纹，末端略向下钩，中央留空。',
    27: '原创粉玉灵伴气球：圆润淡桃云脸、两侧小玉绿云卷耳、额心金葫芦、短竖眼微笑；底端小结和一段完整细绳，无旧鼠耳吉祥物。',
    28: '展开的桃粉丝绸扇，扇面由宽圆花瓣形褶组成，中心小玉花扣，交叉象牙白短扇柄，细金扇骨，和白折扇明显不同。',
    29: '单独一张王者长弓，暖金弧弓在左侧内弯、右侧是一根完整细白弓弦，上下弓梢向右，中央玉绿握柄，无箭。',
    30: '小小助威背旗，朱红长方旗布向右飘、左边一根短暖金旗杆，旗中央用金葫芦云纹代替文字；只旗帜不加人物。',
    32: '一束华丽凤尾羽，暖金与朱红层叠卷尾向左右弧形散开，中央一条较长羽垂下，每条尾端一枚玉绿眼斑；不是双翼。',
    33: '两条独立象牙白仙绸飘带，左右各一条细长S形，从上向下舒展外弯，淡玉蓝边和小金系扣，两条都完整。',
    34: '单片翠玉叶翼，宽椭圆绿叶侧向左下，中央清楚金主脉、短叶柄向右上，边缘层层浅玉叶纹；不画双羽翼。',
    36: '单柄暖金弯刀，宽圆弧刃向右上伸出，柄端短玉绿缠带，刀刃象牙白高光与细金卷纹，完整柄刃无手。',
    37: '单柄暗玉弯刀，宽灰蓝冷玉刀刃朝右上，深靛短柄，银白刃线和细金护手，轮廓与金刀不同。',
    38: '一支竖立长箭，暖金尖箭头朝上、细玉绿箭杆、底端左右两片象牙白短羽，箭头箭尾全部完整，不加弓。',
    39: '冬游礼物小雪橇，朱红木舱、金色卷翘滑轨、舱内玉绿礼包和小松枝，侧面朝左上，完整小载具无乘坐人物。',
    40: '直立月玉宝剑，玉绿细柄与星形暖金护手，象牙白长刃向下，剑尖插入一小块浅玉石座，完整剑与小石座。',
    41: '镇魂短狼牙棒，灰玉椭圆棒头斜向右下，上有一圈圆钝短钉和深玉小孔，下接短金棕柄，器物完整不画盾牌。',
    42: '冒险飞天背器，左右两个银玉短圆筒并列，筒口浅玉蓝，中央金色连接脊和桃红短束带，底部各一点小云焰。',
    43: '单侧银玉钢铁羽翼，竖向深玉主脊，向左上伸出三片长尖金属叶刃，细金接缝，完整单翼不要变成一对。',
    45: '狮王短披肩，玉绿宽弧领和两片暖金云狮肩扣，朱红小领结，底缘三枚金色短穗；是披风肩饰，不画狮头面具。',
    46: '桃粉情缘神弓，弧形粉玉弓身向左弯，右侧细白弓弦完整，中央小红心扣，一支金尖小箭斜穿旁侧，弓箭保持分明。',
    47: '近卫长斧，深玉长柄斜向右上，顶端一片灰银玉弧形斧刃，刃外沿一条朱红短辉，中央小金铆钉，完整斧杆。',
    48: '圆鼓鼓的沙灵葫芦背饰，上小下大两肚暖金葫芦，斜向右上，玉绿口塞、细朱红腰绳、浅云纹，无动漫文字。',
    49: '白天使双翼，两片完整象牙白大羽翼向左右垂展，多层短羽、淡玉蓝内光，中央小暖金葫芦扣，无天使人身。',
    51: '单独一条短狐狸尾巴，朱红橙底、末端象牙白蓬松尾尖，尾根向左下、弯尾朝右上，柔软绒束纹，不画狐狸。',
    53: '星曜金战斧，长金棕柄斜向右上，宽暖金月牙单斧刃，中央小紫玉星扣、柄尾短金流苏，完整不剪断。',
    54: '展开的星象卷轴，象牙金纸、上下短木轴，纸面清楚玉绿星点连线与一小金月轮，无文字，无泛光背景。',
    55: '占星水晶球，透明淡紫玉圆球内一枚银玉小星与月弧，下方小金三脚座，完整单球不画脸。',
    56: '合拢的星图书册，桃棕厚书封斜放，金边页脊与玉绿小书扣，封面三颗小暖金星点；保持完整书不是卷轴。',
    57: '小宇宙旋涡背饰，一个独立椭圆玉蓝与淡紫的细云旋环，中心透明留空，边缘三枚小暖金星点，全部无雾背景。',
    58: '黑暗背翼，左右一对深棕黑羽翼向上外展，内侧朱红羽脉、外缘细金，翼片分束锋而圆润，不带身体。',
    59: '六翼背饰，左右各三片独立象牙白玉羽翼，自上而下长中短层叠，总计六翼，细淡蓝羽线和小金中央扣。',
    60: '原创四爪机关背架，中央小暖金玉盘向四个方向伸出四条深棕关节长臂，末端各一枚玉绿夹爪，四臂都完整，无影视人身。',
    61: '单罐涂彩喷漆，细长桃粉金属罐斜向右上，玉绿短喷头、暖金底环、罐身小葫芦贴印，不喷满背景。',
    63: '大型情缘丝结，桃红宽缎带在中央打蝴蝶结，左右各两层圆结环，底部两条长尖带尾、细金边，完整组合。',
    66: '一束三朵朱红玫瑰，玉绿叶与茎在右下束起，暖金小绑结，花头位于左上，完整花束不加礼盒。',
    67: '单支情缘玫瑰，朱红一朵花头朝右上，绿叶长细茎向左下，底端桃粉小蝴蝶结，完整一朵一茎。',
    68: '心形背翼，一对桃红渐深的宽羽翼向外下弯，两只翼内缘围出心形空隙，顶端细金卷纹与一小玉扣，无完整实心红心。',
    69: '一对紫玉蝴蝶翼，每侧上下两片宽翅，深棕细翼脉与暖金小眼纹，中央玉绿小连接珠，不画蝴蝶身体。',
    70: '梦蝶背翼，左右两片细长玉绿与桃粉渐变蝶翼，上端向外长尖、下端窄短尾，细暖金骨线，中央留空。',
    71: '朱雀双翼，长羽从靛蓝内侧过渡到玉绿、暖金和朱红外缘，左右各一整片向外下垂展开，细金中央扣，和火凤短炎翼区别。',
    73: '一对深灰秃鹫长羽翼，向左右上弧展后羽梢垂下，清楚层叠黑棕长羽与少量银玉高光，不画鸟头或身体。',
    75: '兰蝶背翼，一对朱红主色蝶翅，外侧玉绿及金色花缘、底端紫玉短卷尾，中央一枚小白玉结，左右两翅完整。',
    76: '单片彩凤灵翼，暖金羽根在左下，长羽向右上扬展，内侧翠玉与朱红逐层过渡，单侧羽翼完整不补成一对。',
    77: '一柄流光宝剑，深玉蓝短柄在右下，长直半透明玉青剑刃指向左上，细暖金护手，刃内一条亮白中线，不加背景光束。',
    78: '手持魔镜小背饰，圆椭圆浅玉蓝镜面、暖金卷花边，右下一个桃粉小心结与短镜柄，完整一面镜子不画脸。',
    80: '暗夜双翼，左右两片短宽黑棕羽翼竖向上展，外缘圆钝阶梯羽，中央留空，细银玉羽线与小金根扣。',
    81: '神灵轻翼，一对浅玉蓝与淡紫的轻薄蝶翼，上片向外上展，下片变成长窄尾带，中央小暖金云扣，透明翼膜清楚。',
    82: '一柄死神式弯镰刀道具，朱红深玉大月牙镰刃向右上弯，内侧镂空弧与银玉锋线，下接短深棕柄；是镰刀不是羽翼。',
    83: '单片仙妖小翼，浅玉绿椭圆长翅侧向右上，细金叶脉呈网格，翼根左下三枚小象牙白星点；仅这一片，不画成双翼。',
    84: '单片夜蝠翼，深棕黑三角膜翼朝右上弯，朱红外缘、三段细金支骨、底端短尖爪；不能补另一只翼或蝙蝠身体。',
    85: '一片侧向花瓣蝶翼，左侧是短玉蓝翼根，向右展开桃粉浅紫多层圆瓣，每瓣有细金圈眼纹，整体不镜像成双翼。',
    86: '单只小天使羽翼，浅玉蓝短圆羽束朝右下弯，左上有三枚独立小玉泡点，尾端一小金叶；一翼与泡点都保留。',
    87: '一对紫玉长羽翼，左右羽根向上细弯，羽梢分层垂下，由象牙白上缘渐深到紫玉下端，中央细金连接扣。',
    88: '小圆火箭背器，暖金椭圆壳中央朱红圆核心，四周四枚短深玉尾鳍，上下各小金接扣，背器完整，不画双筒或大火箭。',
    90: '银蓝加速背架，左右两组弯曲银玉甲叶围住中央小玉盘，下方两枚短深玉喷口，细金关节，保持对称的小型背部器械。',
    91: '原创蜜玉小熊背挂玩偶，暖橙圆脸、短圆耳、小眼微笑，双臂抱一颗桃粉完整爱心，短腿与小玉领结，无旧卡通商标。',
    92: '一柄高贵银玉直剑，长刃朝右上，暖金双卷护手、深棕柄朝左下，柄尾小玉珠，剑刃完整不加人物。',
    93: '原创龙纹蓝玉宝剑，细长玉蓝剑刃朝左下，右上暖金翼状护手与短深棕柄，剑脊一条白玉亮线，无动漫纹章。',
    94: '单侧魔龙膜翼，棕金色弧形翼骨从上方向右下展开三指骨，深朱红翼膜、细暖金边，完整单翼不补对称翼。',
    95: '华丽孔雀尾屏背饰，半圆扇形展开的多层玉绿、紫玉与桃粉尾羽，清楚暖金眼斑与底端小金玉扇座，不画公主人物或品牌。',
    96: '梦境银灰双翼，两只上举长银玉羽翼围中央深玉小圆环，环上小金葫芦，左右灰羽层层分明，不用原骷髅形象。',
    97: '单片钢铁羽翼，横向弧形银玉主骨，五片阶梯金属叶羽向右下展开，深玉骨缝、暖金关节，不能补第二片翼。',
    98: '猫灵石杖，弯卷暖金杖头与长金柄斜向右下，中央一只小象牙白猫脸玉印、两侧短桃粉云叶，末端玉绿小珠；完整法杖。',
    99: '挠痒痒小手杖，玉绿细长S弯柄，上端一只圆润五指小手掌，短金握扣和完整下端小弯钩，不能画成植物枝条。',
    100: '九尾小旌旗，左侧细玉蓝旗杆顶金圆珠，浅蓝旗面向右飘，上有朱红狐云纹、底边几条短彩穗，无文字和人物。',
    101: '沙魂红旗，左侧深玉竖旗杆、朱红菱形旗面，上有暖金四瓣云纹，右侧一排浅玉蓝长细旗尾，所有尾带完整。',
    102: '暗香折扇，展开的暖金木扇骨，扇顶一排桃粉圆珠羽边，底部紫玉圆扇扣，清楚一把扇子，不加人物。',
    103: '绣花丝扇，斜展开的桃粉与浅玉蓝扇面，暖金细骨、两朵朱红牡丹绣纹、短玉柄，禁止人物画像与文字。',
    104: '射日神弓，细长暖金与玉绿弓身斜向右下，弓臂九枚小彩玉珠，完整一根象牙白绷直弓弦；只弓，不加箭或太阳背景。',
    110: '火焰小翼，一对朱红卷云形火翼左右镜向展开，各自上缘三条短暖金焰尖，下端向内卷弯，中央留空，不画大羽翼。',
    115: '原创夜游灯灵背挂玩偶，靛玉小葫芦身体、顶部三片短云角，象牙白小圆脸和亮金圆眼，左右短黑玉小翼、短脚；无漫画人物或武器。',
    116: '一对袖珍玉青龙膜翼，左右各三根短暖金翼骨、浅青半透明三角膜，翼梢向外上挑，中央留空，无龙身。',
    117: '幻彩双翼，深玉蓝羽根，长扇羽向外上弧展，羽尖暖金与朱红点缀，中央小金珠，两侧羽片宽大对称。',
    118: '天使小双翼，两团淡玉蓝短羽蓬松向上外展，底边各三颗小暖金珠，中央短象牙白连接线，无天使人物。',
    119: '紫焰背翼，两片上尖下窄的淡紫玉翼，内侧玉蓝冰纹、外侧深紫火焰轮廓、细金根扣，左右完整。',
    124: '灵慧护背神符，朱红短宽护帛，上方一枚金色圆玉印、左右圆弧金框，下方两片细红帛尾与云符纹，无文字，不画双翼。',
    125: '冥夜长双翼，左右各多层深玉黑、象牙白、浅紫尖羽垂落，中央小金环，根部向外上挑，轮廓完整不加人物。',
    127: '冰凤双翼，左右冰蓝长羽向上细弯并向下分束垂展，翼尖淡白冰晶，内侧三条细金羽根，无凤凰身体。',
    128: '紫凤双翼，桃粉上缘过渡到深紫玉长羽，下端三束长尾羽，细暖金羽脉与中央小玉扣，和冰凤配色不同。',
    129: '白龙马玉雕背挂，侧面朝左的象牙白小马，浅玉蓝鬃尾、朱红小鞍带、暖金玉鞍，四条短腿和尾巴完整，是小雕件无骑手。',
    130: '冥袭弯剑，一柄深紫玉长刃朝左上，朱红内刃线、右下暖金护手与短靛玉柄，中央一枚小蓝玉珠，完整刀剑。',
    131: '影羽鹰爪弓，弧形玉绿双勾弓臂，顶端三枚金橙短羽，深玉握柄与一根完整细白弓弦，斜向右上，不加鹰身。',
    132: '太御龙纹长枪，暖金细枪杆斜向右上，前端长叶形朱金枪尖，玉绿腰缠与小金龙云护环，整支枪完整。',
    133: '骁骑金战斧，长暖金柄斜向左下，右上宽大金橙月牙单斧刃，深玉护片和小朱红缨，不画狼身。',
    134: '羽林斩马刀，长玉蓝刀刃朝右上，深靛柄向左下，银玉外锋和暖金云纹护手，完整长刀，不画枪炮。',
    135: '棒球纪念组合，一支朱红金边球棒斜向右上，棒顶旁一颗象牙白小棒球带深棕缝线；棒与球都完整，无商标或文字。',
    136: '曲棍球组合，一根金橙弯头长球棍斜向右上，底部深玉弯头旁一颗小象牙白圆球；不是冰球圆盘，无商标。',
    137: '竞技弓箭组合，一张朱红玉绿弓与完整白玉细弦，一支带象牙白箭羽的短金箭斜置相伴；不加箭筒或人手。',
    138: '体操丝带组合，一条完整桃粉与玉绿长绸在空中弯成两个S卷，左下小暖金握杆与连接线，完整轻盈配件无运动员。',
    139: '羽毛球组合，玉绿椭圆网拍、暖金拍框与朱红长柄，拍面旁一枚象牙白羽毛球带小金球托；网格清楚，不画网球或品牌字。',
    140: '创世背光翼环，完整暖金圆环中央透明留空，环内一枚小玉葫芦悬扣，左右各一扇象牙白金边短羽，外缘少量短金光芒，无雾背景。',
    141: '恶魔灵触背饰，中央一枚深玉小种核伸出四条金绿卷曲触须，末端各分两枚圆钝爪尖，四条触须完整，没有人物或蜘蛛身。',
    142: '原创月宫仙子背挂玩偶，圆润象牙白小脸、棕眼微笑、紫玉双云髻和额心小金月，桃粉短裙与两条玉蓝袖带，小脚完整；是挂偶不是示范佩戴者。',
    144: '国粹双旗背架，左右两根细玉蓝旗杆上各挂一面白玉三角小旗，旗面细金云纹与朱红穗点，旗杆交错支撑，不画成羽翼。',
    145: '单片魔龙膜翅，深棕黑翼骨与暗朱红下缘，三角翼膜展开朝左上，顶部一根长银玉短角与下方三根小支骨，绝不补另一片翼。',
    146: '爱神小白双翼，一对横向张开的象牙白短羽翼，羽尖圆润，内缘淡玉蓝、小金根扣，中央留空，不加红心或天使人身。',
    147: '战神双翼，上段暖金粗羽根、下段桃红与紫玉长羽，左右各向外下展开，细金羽脉清楚，中央小玉甲扣，完整两侧。',
    148: '一圈U形翠玉羽翎背环，顶端中央开口，左右绿羽向上弯围成拱环，底部小暖金叶扣，浅黄叶脉，不能变成两片分离的直羽翼。',
    149: '单片花萼飘翼，玉绿主梗朝右上弯，中央两条暖金与玉蓝长叶纹，下端一枚紫玉小卷环，整体细长斜置，不镜向补成双翼。',
    150: '金羽神翼，一对暖金长羽翼向左右下垂展开，外缘金橙羽尖与深金羽脉，中央小玉绿连接环，不用火焰或机械甲片。',
    151: '紫金羽翼，左右各四枚细长紫玉金属叶羽向外上弯，细金骨缝与小金中央扣，下缘留宽镂空弧，清楚对称双翼。',
    152: '纯白宽羽翼，一对横向舒展的宽圆象牙白羽扇，淡玉蓝底层羽线与金色根扣，中央三片短圆羽，和小白短翼区别。',
    153: '蓝之羽双翼，玉蓝大羽向外上挑，内层紫玉短羽与三枚暖金小接扣，羽梢弧形分束，中央留空。',
    154: '原创嗡嗡小蜜蜂背挂玉雕，暖金圆肚配深棕条纹、两根细短触角、大圆眼微笑，两片透明浅玉小翅和六只短小脚完整，无品牌脸。',
    155: '云之双翼，左右两片浅玉蓝横向云卷翼，外侧层层小白云弧、内侧细金旋纹，短而轻盈，不画真实背景云团。',
    156: '粉凤羽双翼，两片桃粉大羽扇由内浅外深分束展开，长羽末端三条下垂羽尖，细金根扣和小朱红玉珠，完整对称。',
    158: '金羽机关背翼，中央宽短暖金甲桥连接左右两片折板机翼，金橙主甲、玉绿嵌片，下缘三段圆钝羽刃，机械结构不是羽毛。',
    159: '赤炎双筒机翼，左右两个竖向银玉短推进筒，上端紫红圆帽、下端深朱红喷口，外侧小灰玉副翼和中央细金连接杆，完整器械。',
    160: '神龙光炮背饰，一门深玉长炮筒斜向右上，炮口浅玉蓝环，左右两片银玉小护翼、中央金色云龙扣，无发射光束或人物。',
    161: '轰雷横展机翼，左右两片薄银白玉折板水平外展，上缘朱红短边，中央暖金窄脊与三枚小深玉铆钉，完整对称小背架。',
    162: '玄冰双筒机翼，两台竖向玉蓝推进器并列，上端朱红小帽、下端深蓝方喷口，左右各一片小银玉副翼，中央暖金细杆，不画大火箭。',
    163: '银羽机关双翼，象牙银玉折片向左右外展，中央浅紫玉甲桥，外缘朱红小羽尖与暖金细接缝，和金羽机翼配色不同。',
    164: '蓝冰蝶翼，一对宽大的冰蓝透明蝶翅，每侧上圆下长两瓣，深玉蓝网状翼脉、中央小金圆扣，所有翼尖完整。',
    165: '耀星四翼，左右各上下一片，共四片独立暖金长叶翼，四个翼尖朱红玉色，中央小金星叶扣；绝不变成两翼或六翼。',
    166: '幻彩蝶舞背翼，左右两片宽薄彩玉翼，内缘桃红、外缘玉蓝与暖黄渐变，底部细长弯羽尖，中央透明留空，不画蝴蝶身体。',
    167: '小鸟背挂玩偶，单只暖金小圆鸟侧面朝左，头顶三瓣小冠羽、短金喙、深棕圆眼，一只抬起小羽翅与短尾、双小脚完整。',
    168: '原创小飞灵兽背挂玩偶，金玉圆头、两枚短尖云耳、象牙白大圆眼、朱红圆鼻、短前爪和小脚，玉蓝细领带，无旧动漫造型。',
    169: '只一片女神长羽翼，象牙白与浅银玉羽层从左上根部垂向右下，根部暖金云扣和一颗小玉珠，长羽尖完整，不补第二翼。',
    170: '粉蝶双羽翼，两侧各上宽下圆的薄桃粉蝶翅，象牙白透明边和细金曲线翼脉，中央一枚小暖金连接珠，整体轻柔。',
    171: '单片精灵羽扇，翠玉与暖黄渐层的多层细长叶羽，从右上根部向左下弯展，深金细脉、玉珠根扣，绝不补成一对。',
    172: '柔情爱之翼，中央一颗完整桃红爱心玉坠，左右两片象牙白玉蓝细羽翼向上外伸，下方一条短白玉卷尾，完整对称组合。',
    173: '酷炫爱之翼，中央一颗完整紫玉爱心，左右深棕黑细羽翼向上外伸，下方两条短深紫卷尾，细金根线，与白翼红心版明确不同。',
    174: '晴天娃娃挂件，象牙白圆头、两点深棕小眼与桃粉颊，下面白绸垂成三片小圆裙摆，脖间细金系绳与小玉扣，完整布偶不画人身。',
    175: '单片森林叶翅，翠玉主叶向左弯成三段长叉叶尖，内侧少量浅玉蓝小叶、暖金短根扣，叶翼根在右侧，不补另一翼。',
    176: '幻蝶冰羽双翼，左右薄玉蓝翼扇向外上伸，内侧旋卷短羽、下缘三颗独立象牙白小点，中央细金珠，不加发光背景。',
    177: '绿花妖双翼，两片短玉绿花萼翼横向外展，上角各向内一枚小卷勾，深玉叶脉与暖金边，中央留空，无花妖人物。',
    178: '紫妖双翼，一对深紫玉龙骨羽翅，每侧上端向内弯小角、侧边三段短尖羽、下端一条外弯尾，细暖金脉。',
    179: '天龙赤翼，一对朱红与深棕龙骨翼向上外弧展，上沿各两根短金角、下边卷弯羽尾，中央宽空隙，不画龙身。',
    180: '真魔青翼，左右暗青玉长羽围成大U形弧，羽尖向上外挑，中央下部连三片小冰白玉叶，细暖金骨线，无头脸。',
    181: '珊瑚蝶翼，左右各上长下短两瓣朱红珊瑚色薄翅，翅面一排象牙白圆珍珠斑，细玉绿翼根与暖金边，完整四瓣组合。',
    182: '邪灵机关炮，一门蓝紫玉短炮斜向左上，炮身三枚暖金铆珠，左右银玉短护片，炮口一颗很小浅蓝玉能量珠，完整炮与护架不加背景束。',
    183: '王者短礼袍背饰，朱红圆弧披袍、象牙白柔软毛领和底边，中央改一枚暖金葫芦云印，宽圆短袖边完整，不画王字或人物。',
    184: '蓝羽双翼，两片较高直立的玉蓝长羽向外略弧展，内侧银玉羽脊、羽尖浅蓝，中央小暖金连接扣，和横展云翼不同。',
    185: '冰蝶冠背挂，顶部两片浅玉蓝小蝶形冠叶与中央金玉圆扣，下方一排细冰蓝链穗长短交错，末端小冰晶，全部链穗完整不裁。',
}


def own_module(name, path):
    spec = util.spec_from_file_location(name, ROOT / path)
    result = util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


codec = own_module('fpack_native_codec', 'scripts/native-ui-format.py')
catalog = own_module('fpack_inert_catalog', 'scripts/native-ui-catalog-brand.py')
fit_base = own_module('fpack_existing_visible_fit', 'scripts/build-native-emotion-static.py')
shared = own_module('fpack_frozen_inventory_evidence', 'scripts/build-native-mouth-extra.py')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def ref(path):
    path = path.resolve(strict=True)
    require(path.is_relative_to(ROOT), 'Fpack reference escaped repository')
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def save(path, data, check=False):
    resolved = path.resolve()
    require(resolved.is_relative_to(HERE.resolve()) or resolved in (DOC.resolve(), DOC.with_suffix('.md').resolve()),
            'Fpack output escaped isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        require(not parent.exists() or not (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()),
                'Fpack output traverses link')
    if check:
        require(path.read_bytes() == data, 'Read-only fpack replay differs: ' + path.name)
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
                'Fpack PNG pixel/mode/extent replay differs')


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
                if values[0] != b'fpack':
                    continue
                require(type(values[1]) is int and type(values[2]) is bytes and type(values[3]) is bytes,
                        'Catalog fpack schema differs')
                output[values[1]].append({'catalogId': key['value'], 'table': analysis['table'], 'rowIndex': row_index,
                                          'name': values[2].decode('gbk'), 'description': values[3].decode('gbk'),
                                          'sourceArchiveMember': member, 'sourceSha256': sha(raw), 'literalVersion': version,
                                          'resourceCategoryField0': 'fpack', 'resourceNumberField1': values[1],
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
        draw.text((left + 5, top + 4), f'C{record["classIndex"]:03} fpack{first["resourceNumber"]} f{first["frameIndex"]}', fill='#244c41')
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
            if '/fpack/' in native:
                existing_paths.add(native)
                existing_records.append({'nativePath': native, 'itemId': item['itemId'], 'manifest': ref(path)})
    require(existing_paths == {f'res/uiRes/icon/fpack/fpack{i}.img' for i in EXCLUDED}, 'Existing fpack exclusion set changed')
    resources, classes, by_rgba = [], [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        index_raw = archive.read(PREFIX + 'data/object.idx')
        package_bytes = archive.getinfo(PREFIX + 'data/object.pkg').file_size
        packed_paths = {entry['path'].replace(chr(92), '/').casefold()
                        for entry in codec.reader.parse_index(index_raw, package_bytes)['entries']}
        family_packed = [name for name in packed_paths if name.startswith('res/uires/icon/fpack/')]
        require(not family_packed, 'Fpack now has package mirrors requiring explicit dual-source handling')
        semantics = catalog_evidence(archive)
        entries = []
        for member in archive.namelist():
            match = re.fullmatch(re.escape(PREFIX) + r'res/uiRes/icon/fpack/fpack([0-9]+)\.img', member)
            if match:
                entries.append((int(match.group(1)), member))
        require(len(entries) == 146 and len({number for number, _ in entries}) == 146, 'Fixed source fpack resource census changed')
        for number, member in sorted(entries):
            native = member[len(PREFIX):]
            if native in existing_paths:
                continue
            original = archive.read(member)
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            require(metadata['strictDeclaredStructureAccepted'] and not metadata.get('trailingByteLength', 0),
                    'Unsupported fpack DIMG source')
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
                              'sourceLoose': True, 'sourcePacked': False,
                              'sourceSha256': sha(original), 'sourceBytes': len(original), 'metadata': metadata,
                              'positions': positions, 'catalogSemanticEvidence': semantics.get(number, []),
                              'scope': 'Inventory icon states only; no world actor attachment or timing inference'})
    require(len(resources) == 140, 'Remaining source fpack resource census changed')
    require(len(classes) == 140 and all(len(r['positions']) == 1 and not r['positions'][0]['empty'] for r in resources),
            'Pinned fpack single-position independent-RGBA census changed')
    contacts = [contact(classes[start:start + 24], HERE / f'source-contact-{start // 24 + 1:02}.png', check,
                        5 if start == 120 else 6)
                for start in range(0, len(classes), 24)]
    source = {'schemaVersion': 1, 'id': 'native-fpack-extra-v1', 'sourceArchive': ref(ARCHIVE),
              'excludedExistingSix': existing_records, 'sourceResourceCount': len(resources),
              'declaredFramePositions': sum(len(r['positions']) for r in resources),
              'decodedNonemptyPositions': sum(not p['empty'] for r in resources for p in r['positions']),
              'independentRgbaClasses': len(classes), 'resources': resources, 'uniqueRgbaClasses': classes,
              'sourceContacts': contacts, 'aliasPolicy': 'Only exact decoded size+complete RGBA match; offsets remain per position',
              'sourcePackageIndexAudit': {'sourceArchiveMember': PREFIX + 'data/object.idx',
                                          'sourceIndexSha256': sha(index_raw), 'sourcePackageByteLength': package_bytes,
                                          'familyPackedPathCount': 0, 'actualIndexParsed': True},
              'sourceAlphaUsedToMaskOwnArt': False, 'originalProgramsExecuted': False,
              'nativeRuntimeVerified': False, 'visualAccepted': False, 'sourceFrameDurationMs': None,
              'worldArtOrAttachmentCompleted': False, 'pillowVersion': PILLOW_VERSION}
    save_json(HERE / 'source-records.json', source, check)
    return source



def image_jobs(source, check=False, documentation=True):
    style_paths = [ROOT / 'references/image/01-mail-event.png', ROOT / 'references/image/team-ui-v2.png']
    by_number = {r['resourceNumber']: r for r in source['resources']}
    ready, pending = [], []
    for group, start in enumerate(range(0, 140, 24), 1):
        classes = source['uniqueRgbaClasses'][start:start + 24]
        missing = [c['positions'][0]['resourceNumber'] for c in classes if c['positions'][0]['resourceNumber'] not in DESIGNS]
        if missing:
            pending.append({'jobId': f'fpack-{group:02}', 'sourceResourcesAwaitingObservedDesign': missing})
            continue
        columns, rows = (5, 4) if group == 6 else (6, 4)
        cells, clauses = [], []
        for slot, item in enumerate(classes):
            number = item['positions'][0]['resourceNumber']
            resource = by_number[number]
            cells.append({'cellIndex': slot, 'row': slot // columns, 'column': slot % columns,
                          'classIndex': item['classIndex'], 'resourceNumber': number,
                          'nativePath': resource['nativePath'], 'sourceFrameIndex': 0,
                          'observedOwnDesign': DESIGNS[number], 'catalogEvidence': resource['catalogSemanticEvidence']})
            clauses.append(f'格{slot + 1}（第{slot // columns + 1}行第{slot % columns + 1}列）：{DESIGNS[number]}')
        prompt = (f'绘制一张原创“灵葫大作战”道家Q版库存背饰小物图集，严格{columns}列×{rows}行等分网格，行优先共{len(cells)}件。'
                  '每格只一件指定器物或完整组合；本批背饰中有羽翼、刀剑、背包、扇子、尾饰等，必须按每格描述区分，不能统统画成翅膀。'
                  '每件完整组合的总宽与总高都只占对应格宽高的55%左右，在格正中心摆放，每边至少40像素真正透明宽边。'
                  '宽翼、长柄、羽尖、弓弦、带尾、流苏、星点全部留完整；标注单左/单右时绝不能补成双翼或完整对称组合。'
                  '前两张参考只作自有邮件/组队的温润手绘风格：象牙白、玉绿、暖金细边、深棕描线、朱红桃粉紫玉按各物使用，Q版圆润清楚。'
                  '第三张源联系图只参考物件功能、方向、数量与大轮廓，不复制原像素、原Alpha、蓝色卡框、品牌/IP造型。'
                  '只画库存小物，不画佩戴者、人体、手、全身角色、场景或展示底座。原联名或动漫物件均换成自有金玉云纹与葫芦装饰。'
                  '整图必须真正Alpha=0透明背景，禁止棕色雾、白底、黑底、渐变、光晕地面、棋盘纹、格线、边框、文字和编号；物体自身纹样不用文字。'
                  '格与格之间清楚连续透明走廊，任何羽尖/线绳/刀柄都不得跨格。每个物件都要独立设计，不要重复同一件填多格。\n' + '\n'.join(clauses))
        references = [*style_paths, HERE / f'source-contact-{group:02}.png']
        job_id = f'fpack-{group:02}'
        job = {'schemaVersion': 1, 'id': job_id, 'grid': {'columns': columns, 'rows': rows, 'order': 'row-major'},
               'subjectCount': len(cells), 'emptyCellIndices': [], 'cells': cells,
               'motherFile': f'assets/native-client-ui/fpack-extra-v1/mother-{job_id}-v1.png',
               'sourceRecords': ref(HERE / 'source-records.json'), 'references': [ref(p) for p in references],
               'input': {'prompt': prompt, 'referenced_image_paths': [str(p.resolve()) for p in references],
                         'transparent_background': True},
               'generationPerformed': False, 'requestedRawMarginPixels': 40, 'visibleThreshold': 8,
               'raw24pxOr48pxCorridorShortfallMustRemainWarning': True,
               'packagingMayAddTransparentPaddingOnly': True, 'sourceAlphaUsedToMaskOwnArt': False}
        job_path = HERE / f'imagegen-job-{job_id}.json'
        prompt_path = HERE / f'prompt-{job_id}-v1.txt'
        save_json(job_path, job, check or job_path.exists())
        save(prompt_path, (prompt + '\n').encode('utf-8'), check or prompt_path.exists())
        ready.append(job)
    result = {'schemaVersion': 1, 'id': 'native-fpack-extra-v1', 'sourceRecords': ref(HERE / 'source-records.json'),
              'resourceCount': 140, 'positions': 140, 'independentRgbaClasses': 140,
              'preparedJobCount': len(ready), 'expectedTotalJobs': 6, 'jobs': ready, 'pendingJobs': pending,
              'route': 'root builtin image_gen only; this is a request, not generation evidence',
              'nativeRuntimeVerified': False, 'visualAccepted': False, 'worldArtOrAttachmentCompleted': False}
    save_json(HERE / 'imagegen-jobs.json', result, check)
    if not documentation:
        return result
    save_json(DOC, {'schemaVersion': 1, 'id': result['id'], 'sourceRecords': result['sourceRecords'],
                    'resources': 140, 'positions': 140, 'independentSourceRgbaClasses': 140,
                    'sourceContactsActuallyViewedClasses': sorted(i for i, c in enumerate(source['uniqueRgbaClasses'])
                                                                 if c['positions'][0]['resourceNumber'] in DESIGNS),
                    'preparedJobs': len(ready), 'expectedJobs': 6, 'nativeCandidatesExported': 0,
                    'visualAccepted': False, 'nativeRuntimeVerified': False, 'worldArtOrAttachmentCompleted': False}, check)
    prose = ('# 道家Q版剩余背饰库存计划\n\n原始参考为用户提供的《QQ堂》QQTang-Local v1.3.4固定ZIP；'
             '原146条fpack路径，排除旧inventory六条1/2/3/13/15/18后，本批140资源、140非空原位、140独立完整RGBA。'
             '全部单帧，无空位、无尾缀、无源像素别名。源object.idx也已实际解析，fpack无包内镜像，只替换loose库存路径。\n\n'
             '逐源SHA、完整DIMG元数据、原offset和实际catalog版本/category+resourceNumber语义证据见source-records.json。'
             '已看源图的物件才编写原创设计；先产出的逐job JSON与prompt独立固定，后续批次不改旧prompt/参考图。'
             '图集<=24主体，每件保留类型/方向/单件或成对关系，人物/品牌/IP换成自有道家Q式金玉云纹，不蒙原Alpha、不通用图填ID。\n\n'
             f'当前已准备{len(ready)}/6张真实内置IG请求，尚未执行生成或导出新候选。'
             '原raw留边24px/48px不满足会保留WARN；只有完整安全的矩形归属裁切与透明padding允许在包装执行，不抠背景、不删组件。'
             '世界动作、挂点、原时序、实际运行、用户视觉和整款游戏完成均未验证。\n')
    save(DOC.with_suffix('.md'), prose.encode('utf-8'), check)
    save(HERE / 'README.md', prose.encode('utf-8'), check)
    return result


def selected_master(job):
    selection_path = HERE / 'master-selection.json'
    selected = json.loads(selection_path.read_bytes())['selected'] if selection_path.is_file() else {}
    name = selected.get(job['id'], job['motherFile'])
    path = ROOT / (name['file'] if isinstance(name, dict) else name)
    require(path.resolve().is_relative_to(HERE.resolve()) and path.suffix == '.png', 'Fpack selected master escaped batch')
    require(path == ROOT / job['motherFile'], 'All138 unrepaired fpack subjects must retain their original v1 atlas')
    return path


def strips(alpha, cuts, axis, half_width):
    extent = alpha.width if axis == 'x' else alpha.height
    result = []
    for boundary in cuts:
        low, high = max(0, boundary - half_width), min(extent, boundary + half_width + (1 if half_width == 1 else 0))
        rect = (low, 0, high, alpha.height) if axis == 'x' else (0, low, alpha.width, high)
        band = alpha.crop(rect)
        result.append({'axis': axis, 'boundary': boundary, 'rectLTRB': list(rect), 'maximumAlpha': band.getextrema()[1],
                       'visibleThreshold': 8, 'alpha8PixelCount': sum(band.histogram()[8:]), 'stripWidth': high - low})
    return result


def cell_edge_bands(alpha, rect, half_width):
    """Measure each complete cell edge, including row-specific ownership cuts."""
    left, top, right, bottom = rect
    result = []
    for axis, boundary in (('x', left), ('x', right), ('y', top), ('y', bottom)):
        low = max(0, boundary - half_width)
        extent = alpha.width if axis == 'x' else alpha.height
        high = min(extent, boundary + half_width + (1 if half_width == 1 else 0))
        band_rect = (low, top, high, bottom) if axis == 'x' else (left, low, right, high)
        band = alpha.crop(band_rect)
        result.append({'axis': axis, 'boundary': boundary, 'rectLTRB': list(band_rect),
                       'maximumAlpha': band.getextrema()[1], 'visibleThreshold': 8,
                       'alpha8PixelCount': sum(band.histogram()[8:]), 'stripWidth': high - low})
    return result


def alpha_distribution(alpha):
    histogram = alpha.histogram()
    return {'alphaHistogram': histogram, 'alpha0Pixels': histogram[0],
            'lowAlpha1To7Pixels': sum(histogram[1:8]),
            'visibleAlpha8To255Pixels': sum(histogram[8:]),
            'lowAlphaIsNotTreatedAsAlpha0': True}


def repair_cells():
    """Only two true host-image repairs replace the original fog-connected cells."""
    request_path = HERE / 'imagegen-job-fpack155-156-alpha-fix.json'
    if not request_path.is_file():
        return {}, [], []
    request = json.loads(request_path.read_bytes())
    require(request['overridesOnlySourceClasses'] == [110, 111] and
            [cell['resourceNumber'] for cell in request['cells']] == [155, 156] and
            request['grid'] == {'columns': 2, 'rows': 1, 'order': 'row-major'}, 'Unexpected fpack repair scope')
    require([(cell['classIndex'], cell['resourceNumber'], cell['nativePath'], cell['sourceFrameIndex'])
             for cell in request['cells']] == [
                 (110, 155, 'res/uiRes/icon/fpack/fpack155.img', 0),
                 (111, 156, 'res/uiRes/icon/fpack/fpack156.img', 0)], 'Two-subject repair class/path binding differs')
    path = ROOT / request['motherFile']
    if not path.is_file():
        return {}, [{'jobId': request['id'], 'passedOwnership': False, 'warnings': [],
                     'blockers': [{'id': 'awaiting-two-subject-real-image-repair'}],
                     'request': ref(request_path)}], []
    generation_path = Path(str(path) + '.generation.json')
    master, generation_record = ref(path), ref(generation_path)
    generation = json.loads(generation_path.read_bytes())
    require(generation['file'] == master['file'] and generation['sha256'] == master['sha256'] and
            generation.get('tool') == 'image_gen.imagegen' and generation.get('route') == 'builtin' and
            generation.get('art_source') == 'host_image' and generation.get('generationCount') == 1,
            'Actual two-subject repair generation identity differs')
    submitted = json.loads((ROOT / generation['submission']['file']).read_bytes())['input']
    require(submitted == request['input'] and submitted.get('transparent_background') is True,
            'Actual two-subject repair input differs from exact request')
    verified = shared.evidence({'generationRecord': generation_record,
                               'sourceRecord': request['sourceProvenance'],
                               'provenance': request['sourceStructureReference']})
    image = Image.open(path)
    require(image.mode == 'RGBA' and min(image.size) >= 512 and list(image.size) == generation['nativeSize'],
            'Actual repair extent/mode differs')
    alpha = image.getchannel('A')
    cuts_x, cuts_y = [0, image.width // 2, image.width], [0, image.height]
    policy_path = HERE / 'repair-ownership-cuts.json'
    if policy_path.is_file():
        policy = json.loads(policy_path.read_bytes())
        require(policy['master'] == master and policy['actualSize'] == list(image.size), 'Repair cuts refer to another image')
        cuts_x, cuts_y = policy['cutsX'], policy['cutsY']
    require(len(cuts_x) == 3 and len(cuts_y) == 2 and cuts_x[0] == cuts_y[0] == 0 and
            cuts_x[-1] == image.width and cuts_y[-1] == image.height and 0 < cuts_x[1] < image.width,
            'Invalid complete repair cell partition')
    bands = strips(alpha, cuts_x, 'x', 1) + strips(alpha, cuts_y, 'y', 1)
    blockers = [{'id': 'repair-visible-art-crosses-ownership-gutter', **band} for band in bands if band['alpha8PixelCount']]
    warnings = [{'id': 'WARN-repair-raw-margin-corridor-under24-per-side', **band}
                for band in strips(alpha, cuts_x, 'x', 24) + strips(alpha, cuts_y, 'y', 24) if band['alpha8PixelCount']]
    if alpha.getextrema()[0] != 0:
        blockers.append({'id': 'repair-has-no-transparent-exterior', 'alphaExtrema': list(alpha.getextrema())})
    cells, cell_audits = {}, []
    for slot, mapping in enumerate(request['cells']):
        rect = (cuts_x[slot], 0, cuts_x[slot + 1], image.height)
        picture = image.crop(rect)
        plane = picture.getchannel('A')
        bounds = plane.point(lambda v: 255 if v >= 8 else 0).getbbox()
        margins = [bounds[0], bounds[1], picture.width - bounds[2], picture.height - bounds[3]] if bounds else None
        cell = {'cellIndex': slot, 'classIndex': mapping['classIndex'], 'sourceRectLTRB': list(rect),
                'maximumAlpha': plane.getextrema()[1], 'visibleAlpha8BBox': list(bounds) if bounds else None,
                'visibleMarginsLTRB': margins, **alpha_distribution(plane)}
        if bounds is None or plane.getextrema()[1] < 200:
            blockers.append({'id': 'missing-independent-repair-subject', **cell})
        else:
            if min(margins) < 24:
                warnings.append({'id': 'WARN-original-repair-cell-margin-below24', 'requiredMargin': 24, **cell})
            cells[mapping['classIndex']] = (picture.copy(), {'jobId': request['id'], 'cellIndex': slot,
                'sourceRectLTRB': list(rect), 'master': master, 'generationRecord': generation_record,
                'observedOwnDesign': mapping['observedOwnDesign'], 'rawVisibleAlpha8BBox': list(bounds),
                'sourceProvenance': request['sourceProvenance'], 'twoSubjectRealModelRepair': True,
                'overridesOnlySourceClass': mapping['classIndex']})
        cell_audits.append(cell)
    report = {'jobId': request['id'], 'master': master, 'generationRecord': generation_record,
              'actualSize': list(image.size), 'alphaExtrema': list(alpha.getextrema()), **alpha_distribution(alpha),
              'grid': request['grid'], 'ownershipCutsX': cuts_x, 'ownershipCutsY': cuts_y,
              'actualOwnership3pxBands': bands, 'cells': cell_audits, 'warnings': warnings,
              'blockers': blockers, 'passedOwnership': not blockers, 'rawPixelsEdited': False,
              'largestComponentSelection': False, 'worldAttachmentOffsets': False,
              'replacesOnlySourceClasses': [110, 111], 'other138OriginalCellsUnchanged': True}
    return cells if not blockers else {}, [report], verified


def gate_masters(plan):
    """Read-only geometric ownership; raw margins remain explicit WARNs.

    Only a complete transparent rectangle partition is accepted. Never key a
    background, select a largest component or delete a separate feather/strap.
    A24px transparent border is added later around each complete owned cell.
    """
    require(plan['preparedJobCount'] == 6 and not plan['pendingJobs'], 'All140 observed source designs required')
    policy_path = HERE / 'ownership-cuts.json'
    policies = json.loads(policy_path.read_bytes())['masters'] if policy_path.is_file() else {}
    cells, reports, evidence_files = {}, [], {}
    includes_repair_sources = any(cell['classIndex'] in (110, 111) for job in plan['jobs'] for cell in job['cells'])
    replacements, replacement_reports, replacement_evidence = repair_cells() if includes_repair_sources else ({}, [], [])
    requested_replacements = {110, 111} if includes_repair_sources and (HERE / 'imagegen-job-fpack155-156-alpha-fix.json').is_file() else set()
    for job in plan['jobs']:
        path = selected_master(job)
        generation_path = Path(str(path) + '.generation.json')
        generation = json.loads(generation_path.read_bytes())
        master, generation_record = ref(path), ref(generation_path)
        require(generation['file'] == master['file'] and generation['sha256'] == master['sha256'] and
                generation.get('tool') == 'image_gen.imagegen' and generation.get('route') == 'builtin' and
                generation.get('art_source') == 'host_image' and generation.get('generationCount') == 1,
                'Fpack real host-image identity/call evidence differs')
        submitted = json.loads((ROOT / generation['submission']['file']).read_bytes())['input']
        require(submitted.get('transparent_background') is True, 'Actual fpack input did not request true transparency')
        if path == ROOT / job['motherFile']:
            require(submitted == job['input'], 'Actual original fpack input differs from the fixed job')
        else:
            require(any(key in generation for key in ('editedFrom', 'editSource', 'derivedFrom')), 'Real edit-source lineage missing')
        for item in shared.evidence({'generationRecord': generation_record}):
            previous = evidence_files.setdefault(item['file'], item)
            require(previous == item, 'Conflicting fpack host-image lineage')
        image = Image.open(path)
        require(image.mode == 'RGBA' and min(image.size) >= 700 and list(image.size) == generation['nativeSize'],
                'Actual fpack image mode/extent differs')
        alpha = image.getchannel('A')
        cols, rows = job['grid']['columns'], job['grid']['rows']
        nominal_x = [image.width * i // cols for i in range(cols + 1)]
        nominal_y = [image.height * i // rows for i in range(rows + 1)]
        cuts_x, cuts_y = nominal_x, nominal_y
        row_cuts_x = None
        if job['id'] in policies:
            chosen = policies[job['id']]
            require(chosen['master'] == master and chosen['actualSize'] == list(image.size), 'Ownership cuts refer to another master')
            cuts_x, cuts_y = chosen['cutsX'], chosen['cutsY']
            row_cuts_x = chosen.get('rowCutsX')
        require(len(cuts_x) == cols + 1 and len(cuts_y) == rows + 1 and cuts_x[0] == cuts_y[0] == 0 and
                cuts_x[-1] == image.width and cuts_y[-1] == image.height and
                all(a < b for cuts in (cuts_x, cuts_y) for a, b in zip(cuts, cuts[1:])), 'Invalid complete fpack ownership partition')
        row_cuts_x = row_cuts_x or [cuts_x] * rows
        require(len(row_cuts_x) == rows and all(len(cuts) == cols + 1 and cuts[0] == 0 and cuts[-1] == image.width and
                all(a < b for a, b in zip(cuts, cuts[1:])) for cuts in row_cuts_x), 'Invalid per-row complete fpack partition')
        nominal_bands = strips(alpha, nominal_x, 'x', 1) + strips(alpha, nominal_y, 'y', 1)
        actual_bands = strips(alpha, cuts_x, 'x', 1) + strips(alpha, cuts_y, 'y', 1)
        margin_bands = strips(alpha, cuts_x, 'x', 24) + strips(alpha, cuts_y, 'y', 24)
        blockers = []
        warnings = [{'id': 'WARN-original-nominal-gutter-crossing', **b} for b in nominal_bands if b['alpha8PixelCount']]
        warnings += [{'id': 'WARN-raw-margin-corridor-under24-per-side', **b} for b in margin_bands if b['alpha8PixelCount']]
        if alpha.getextrema()[0] != 0:
            blockers.append({'id': 'no-real-transparent-exterior', 'alphaExtrema': list(alpha.getextrema())})
        cell_audits = []
        for slot, mapping in enumerate(job['cells']):
            row, col = divmod(slot, cols)
            row_x = row_cuts_x[row]
            rect = (row_x[col], cuts_y[row], row_x[col + 1], cuts_y[row + 1])
            picture = image.crop(rect)
            plane = picture.getchannel('A')
            bounds = plane.point(lambda v: 255 if v >= 8 else 0).getbbox()
            margins = [bounds[0], bounds[1], picture.width - bounds[2], picture.height - bounds[3]] if bounds else None
            cell = {'cellIndex': slot, 'classIndex': mapping['classIndex'], 'sourceRectLTRB': list(rect),
                    'maximumAlpha': plane.getextrema()[1], 'visibleAlpha8BBox': list(bounds) if bounds else None,
                    'visibleMarginsLTRB': margins, **alpha_distribution(plane),
                    'selectedForNative': mapping['classIndex'] not in requested_replacements,
                    'actualOwnership3pxBands': cell_edge_bands(alpha, rect, 1)}
            crossings = [{'id': 'visible-art-crosses-ownership-gutter', 'classIndex': mapping['classIndex'], **band}
                         for band in cell['actualOwnership3pxBands'] if band['alpha8PixelCount']]
            if mapping['classIndex'] in requested_replacements:
                cell['unusedOriginalBlockersRetained'] = crossings
                cell['selectionReason'] = 'Superseded only by two-subject true image repair; original fog remains unedited'
                cell_audits.append(cell)
                continue
            blockers += crossings
            if bounds is None or plane.getextrema()[1] < 200:
                blockers.append({'id': 'missing-independent-subject', **cell})
            else:
                if min(margins) < 24:
                    warnings.append({'id': 'WARN-original-cell-margin-below24', 'requiredMargin': 24, **cell})
                cells[mapping['classIndex']] = (picture.copy(), {'jobId': job['id'], 'cellIndex': slot,
                    'sourceRectLTRB': list(rect), 'master': master, 'generationRecord': generation_record,
                    'observedOwnDesign': mapping['observedOwnDesign'], 'rawVisibleAlpha8BBox': list(bounds)})
            cell_audits.append(cell)
        reports.append({'jobId': job['id'], 'master': master, 'generationRecord': generation_record,
                        'actualSize': list(image.size), 'alphaExtrema': list(alpha.getextrema()), **alpha_distribution(alpha), 'grid': job['grid'],
                        'nominalCutsX': nominal_x, 'nominalCutsY': nominal_y, 'ownershipCutsX': cuts_x, 'ownershipCutsY': cuts_y,
                        'ownershipRowCutsX': row_cuts_x,
                        'ownershipRowOffsetsX': [[a - b for a, b in zip(cuts, nominal_x)] for cuts in row_cuts_x],
                        'ownershipOffsetsX': [a - b for a, b in zip(cuts_x, nominal_x)],
                        'ownershipOffsetsY': [a - b for a, b in zip(cuts_y, nominal_y)],
                        'nominal3pxBands': nominal_bands, 'rawGlobalCuts3pxBands': actual_bands,
                        'actualOwnership3pxBands': [band for cell in cell_audits if cell['selectedForNative']
                                                   for band in cell['actualOwnership3pxBands']],
                        'rawGlobal24pxPerSideBands': margin_bands, 'cells': cell_audits,
                        'warnings': warnings, 'blockers': blockers, 'passedOwnership': not blockers,
                        'ownershipPassAppliesOnlySelectedCells': True,
                        'rawPixelsEdited': False, 'largestComponentSelection': False, 'worldAttachmentOffsets': False})
    cells.update(replacements)
    reports += replacement_reports
    for item in replacement_evidence:
        previous = evidence_files.setdefault(item['file'], item)
        require(previous == item, 'Conflicting fpack repair evidence')
    return cells, {'schemaVersion': 1, 'id': 'native-fpack-extra-v1', 'masters': reports,
                   'allOwnershipPassed': all(r['passedOwnership'] for r in reports),
                   'rawMarginWarningsPreserved': True, 'transparentPaddingRequired': 24,
                   'verifiedPaintEvidenceFiles': [evidence_files[key] for key in sorted(evidence_files)],
                   'visualAccepted': False, 'nativeRuntimeVerified': False}


def complete_cell_padding(picture):
    result = Image.new('RGBA', (picture.width + 48, picture.height + 48))
    result.paste(picture, (24, 24))  # ExactRGBA copy, not alpha compositing/masking.
    require(result.crop((24, 24, 24 + picture.width, 24 + picture.height)).tobytes() == picture.tobytes(),
            'Transparent padding changed an original cell pixel')
    for rect in ((0, 0, 24, result.height), (0, 0, result.width, 24),
                 (result.width - 24, 0, result.width, result.height), (0, result.height - 24, result.width, result.height)):
        require(result.getchannel('A').crop(rect).getextrema() == (0, 0), 'Added pad is not truly Alpha0')
    return result


def native_contacts(items, check):
    records = []
    for start in range(0, len(items), 24):
        subset = items[start:start + 24]
        cols, width, half = 6, 234, 190
        sheet = Image.new('RGB', (width * cols, ((len(subset) + cols - 1) // cols) * half * 2), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for slot, item in enumerate(subset):
            x, y = slot % cols * width, slot // cols * half * 2
            draw.rectangle((x, y + half, x + width - 1, y + half * 2 - 1), fill='#173e36')
            picture = Image.open(ROOT / item['frames'][0]['file']).convert('RGBA')
            large = picture.resize((picture.width * 2, picture.height * 2), Image.Resampling.NEAREST)
            for top, ink in ((y, '#244c41'), (y + half, '#fff3df')):
                draw.text((x + 5, top + 4), f'fpack{item["resourceNumber"]} native1x +2x', fill=ink)
                sheet.paste(picture, (x + 6, top + 40), picture)
                sheet.paste(large, (x + 83, top + 20), large)
                draw.text((x + 5, top + 172), f'{picture.width}x{picture.height} off={item["frames"][0]["frameOffset"]}', fill=ink)
        path = HERE / f'contact-native-light-dark-{start // 24 + 1:02}.png'
        save_png(path, sheet, check)
        records.append(ref(path))
    return records


def export(source, plan, check=False):
    cells, audit = gate_masters(plan)
    require(audit['allOwnershipPassed'], 'Real fpack blockers: ' + json.dumps(
        [{'jobId': r['jobId'], 'blockers': r['blockers']} for r in audit['masters'] if r['blockers']], ensure_ascii=False))
    require(len(cells) == 140, 'All140 independent own fpack cells required')
    save_json(HERE / 'master-grid-audit.json', audit, check)
    contract = {'schemaVersion': 1, 'id': source['id'], 'sourceArchiveSha256': ARCHIVE_SHA,
                'sourceRecords': ref(HERE / 'source-records.json'), 'items': source['resources'],
                'sourceTimingVerified': False, 'nativeRuntimeVerified': False, 'providedClientMutated': False}
    save_json(HERE / 'source-contract.json', contract, check)
    items, unique_native = [], set()
    with zipfile.ZipFile(ARCHIVE) as archive:
        for original in source['resources']:
            native = original['metadata']['frames'][0]
            index = original['positions'][0]['classIndex']
            raw_cell, origin = cells[index]
            raw_path = HERE / 'raw-cells' / f'class-{index:03}.png'
            save_png(raw_path, raw_cell, check)
            raw_provenance = Path(str(raw_path) + '.provenance.json')
            source_png = ROOT / source['uniqueRgbaClasses'][index]['sourcePng']['file']
            save_json(raw_provenance, {'schemaVersion': 1, **ref(raw_path), 'derivedFrom': origin['master'],
                      'generationRecord': origin['generationRecord'], 'sourceRecord': ref(Path(str(source_png) + '.source.json')),
                      'operation': {'type': 'complete rawRGBA rectangle ownership crop', **origin,
                                    'pixelsEdited': False, 'sourceAlphaReused': False, 'allComponentsRetained': True},
                      'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            padded = complete_cell_padding(raw_cell)
            painted_path = HERE / 'painted-cells' / f'class-{index:03}.png'
            save_png(painted_path, padded, check)
            provenance = Path(str(painted_path) + '.provenance.json')
            save_json(provenance, {'schemaVersion': 1, **ref(painted_path), 'derivedFrom': ref(raw_path),
                      'sourceRecord': ref(raw_provenance), 'generationRecord': origin['generationRecord'],
                      'operation': {'type': 'add24px actualAlpha0 padding around complete unchangedRGBA cell',
                                    'paddingLTRB': [24, 24, 24, 24], 'originalRGBABytesInsidePadPreserved': True,
                                    'backgroundKeyed': False, 'pixelsDeleted': False, 'largestComponentSelection': False},
                      'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            fitted, operation = fit_base.visible_fit_full_cell(padded, (native['width'], native['height']))
            raw = archive.read(original['sourceArchiveMember'])
            require(sha(raw) == original['sourceSha256'], 'Fixed source fpackSHA changed')
            encoded, _, decoded = codec.replace_frames(raw, {0: fitted})
            begin, end = native['pixelDataOffset'], native['pixelDataOffset'] + native['pixelByteLength']
            require(raw[:begin] == encoded[:begin] and raw[end:] == encoded[end:] and len(raw) == len(encoded),
                    'Fpack nonpixel bytes changed')
            inspected, _ = codec.reader.inspect_dimg(encoded, metadata_only=True)
            expected = copy.deepcopy(original['metadata'])
            expected['sha256'] = sha(encoded)
            expected['frames'][0]['encodedPixelSha256'] = sha(encoded[begin:end])
            require(inspected == expected and len(decoded) == 1 and decoded[0][0] == native, 'Fpack native metadata/frame structure differs')
            picture = decoded[0][1]
            require(codec.decode_native_frame(encoded, native).tobytes() == picture.tobytes() and
                    picture.getchannel('A').getextrema()[0] == 0 and picture.getchannel('A').getextrema()[1] >= 8,
                    'Fpack native ownAlpha/pixel roundtrip failed')
            key = (picture.size, sha(picture.tobytes()))
            require(key not in unique_native, 'Different original fpack classes collapsed to one native image')
            unique_native.add(key)
            patch = HERE / 'patch' / original['nativePath']
            png = HERE / 'decoded' / f'fpack{original["resourceNumber"]}-00.png'
            save(patch, encoded, check)
            save_png(png, picture, check)
            disk_native = patch.read_bytes()
            disk_metadata, _ = codec.reader.inspect_dimg(disk_native, metadata_only=True)
            require(disk_native == encoded and disk_metadata == inspected and
                    codec.decode_native_frame(disk_native, native).tobytes() == Image.open(png).tobytes(),
                    'Fpack actual on-disk native/PNG decode differs')
            frame = {**ref(png), 'index': 0, 'sourceFrameIndex': 0, 'empty': False,
                     'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                     'frameOffset': native['frameOffset'], 'decodedRgbaSha256': key[1],
                     'alphaExtrema': list(picture.getchannel('A').getextrema()),
                     'decodedVisibleAlpha8BBox': list(picture.getchannel('A').point(lambda v: 255 if v >= 8 else 0).getbbox()),
                     'derivedFrom': {**ref(painted_path), 'provenance': ref(provenance), **origin},
                     'operation': operation, 'sourceFrameDurationMs': None}
            items.append({**ref(patch), 'nativePath': original['nativePath'], 'resourceNumber': original['resourceNumber'],
                          'sourceSha256': original['sourceSha256'], 'sourceLoose': True, 'sourcePacked': False,
                          'sourceDeclaredCanvas': original['metadata']['declaredCanvas'], 'frames': [frame],
                          'catalogSemanticEvidence': original['catalogSemanticEvidence'],
                          'verifiedPaintEvidenceFiles': shared.evidence({'provenance': ref(provenance)}),
                          'technicalFormatVerified': True, 'nonpixelSourceBytesPreserved': True,
                          'nativeEncodedRoundTripVerified': True, 'sourceFrameOrderPreserved': True,
                          'sourceAlphaReused': False, 'sourcePixelsReused': False,
                          'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    generations = [r for r in audit['verifiedPaintEvidenceFiles'] if r['file'].endswith('.png.generation.json')]
    calls = sum(json.loads((ROOT / r['file']).read_bytes())['generationCount'] for r in generations)
    manifest = {'schemaVersion': 1, 'id': source['id'], 'scope': '140 independently painted fpack inventory-only icons',
                'sourceContract': ref(HERE / 'source-contract.json'), 'sourceRecords': ref(HERE / 'source-records.json'),
                'imagegenJobs': ref(HERE / 'imagegen-jobs.json'), 'items': items,
                'convertedNativeResourceCount': 140, 'sourcePositions': 140, 'independentSourceRgbaClasses': 140,
                'selectedMasterAtlasCount': len({origin['master']['file'] for _, origin in cells.values()}),
                'originalAtlasCount': 6, 'onlyRealFogRepairClasses': [110, 111],
                'onlyRealFogRepairResourceNumbers': [155, 156],
                'originalOther138CellsUnchanged': True, 'verifiedUpstreamGenerationRecords': generations,
                'reportedUpstreamGenerationCountIncludingEdits': calls,
                'masterGridAudit': ref(HERE / 'master-grid-audit.json'),
                'rawWarningCount': sum(len(r['warnings']) for r in audit['masters']),
                'packaging': 'Only24px Alpha0padding around every complete unmodified rawRGBA ownership cell; no key/mask/component deletion',
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/native-ui-format.py'),
                    ref(ROOT / 'scripts/inspect-reference-dimg.py'), ref(ROOT / 'scripts/build-native-emotion-static.py'),
                    ref(ROOT / 'scripts/build-native-mouth-extra.py'), ref(ROOT / 'scripts/native-ui-catalog-brand.py')],
                'pillowVersion': PILLOW_VERSION, 'previews': native_contacts(items, check),
                'nativeClipAudit': {'visibleAlpha8PixelsClipped': sum(i['frames'][0]['operation']['visibleAlpha8PixelsClipped'] for i in items),
                                   'lowAlpha1To7PixelsClipped': sum(i['frames'][0]['operation']['lowAlpha1To7PixelsClipped'] for i in items),
                                   'fullRawMothersAndCellsRetained': True, 'largestComponentSelection': False},
                'nonpixelSourceBytesPreserved': True, 'nativeFrameStructurePreserved': True,
                'sourceAlphaReused': False, 'sourcePixelsReused': False, 'art_source': 'host_image',
                'nativeBuildInvokesImageModel': False, 'sourceFrameDurationMs': None, 'sourceTimingVerified': False,
                'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False,
                'installedToClient': False, 'providedClientMutated': False,
                'worldArtOrAttachmentCompleted': False, 'fullGameArtComplete': False}
    save_json(HERE / 'manifest.json', manifest, check)
    save_json(DOC, {'schemaVersion': 1, 'id': source['id'], 'manifest': ref(HERE / 'manifest.json'),
                    'sourceResources': 140, 'sourcePositions': 140, 'uniqueSourceRgbaClasses': 140,
                    'nativeCandidatesExported': 140, 'rawWarnings': manifest['rawWarningCount'],
                    'nativeClipAudit': manifest['nativeClipAudit'], 'originalProgramsExecuted': False,
                    'nativeRuntimeVerified': False, 'visualAccepted': False, 'worldArtOrAttachmentCompleted': False,
                    'fullGameArtComplete': False}, check)
    prose = ('# 道家Q版剩余背饰库存候选\n\n参考用户提供《QQ堂》QQTang-Local v1.3.4固定ZIP，静态核对140条fpack路径、140原位、140独立完整RGBA。'
             '排除旧inventory六项1/2/3/13/15/18；与旧批合计146条库存路径，不能因此认为对应世界动作或挂点完成。\n\n'
             '逐源SHA/完整DIMG/rawoffset/真实catalog版本+resourceNumber证据见source-records.json。所有旧品牌、人物与IP物件以原创道家Q造型替代，'
             '单翼/双翼/四翼/六翼、书镜/旗/刀剑/弓箭/玩偶/机械背饰按实际源功能分别画，不蒙原Alpha，不通用一图填ID。\n\n'
             '完整原母图和矩形归属cell保留。原raw的24px边界、48px带、名义3px沟槽不足均保留逐项WARN；实际归属3px透明走廊不能含Alpha≥8，'
             '有真背景或跨界主体则阻止。包装只在完整原RGBA cell四周增加24px真实Alpha0，原区域RGBA逐字节一致，不抠背景、不删离散组件、无最大连通域。'
             '之后整格等比fit进原native尺寸，源frameOffset/mode和所有非pixel字节保持不变，Alpha≥8裁切必须0，低Alpha1..7尾裁切逐项计数。\n\n'
             '六张原母图保留；其中155云卷翼与156粉凤翼间有真实Alpha8..10雾，只有这两件采用一次真实双件修稿，其他138件全部沿用原v1。'
             '原05第2行中界768→766，避免另外25个A8..9边缘像素；第3行两件原雾不在代码去除，历史失败值与原完整RGBA裁片保留。'
             f'当前选用{manifest["selectedMasterAtlasCount"]}张真实母图，已核上游真实生成/编辑共{calls}次；原raw WARN共{manifest["rawWarningCount"]}条，完整值/阈值/文件见master-grid-audit.json。'
             'PNG字节/像素/模式/尺寸、native回读及完整来源链重放；转换器不调用模型。\n\n'
             '用户视觉、实际客户端、原时序、世界动作/挂点与整款游戏仍待验。未操作GUI、原程序、实际客户端或Git。\n\n'
             '重放：scripts/build-native-fpack-extra.py --check；源计划重放：--source --check；只读母图检查：--gate。\n')
    save(DOC.with_suffix('.md'), prose.encode('utf-8'), check)
    save(HERE / 'README.md', prose.encode('utf-8'), check)
    return {'nativeResources': 140, 'nativePositions': 140, 'uniqueNativeRgbaClasses': len(unique_native),
            'rawWarningCount': manifest['rawWarningCount'], 'nativeClipAudit': manifest['nativeClipAudit'],
            'readOnlyReplay': check, 'manifestSha256': ref(HERE / 'manifest.json')['sha256'], 'actualClientMutated': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', action='store_true')
    parser.add_argument('--gate', action='store_true')
    parser.add_argument('--job', choices=[f'fpack-{i:02}' for i in range(1, 7)])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    require(not (args.source and args.gate), 'Choose source or gate')
    require(args.job is None or args.gate, '--job only selects a read-only gate')
    if args.source:
        source = sources(args.check)
        prepared = image_jobs(source, args.check, documentation=not (HERE / 'manifest.json').exists())
        result = {key: source[key] for key in ('sourceResourceCount', 'declaredFramePositions', 'decodedNonemptyPositions', 'independentRgbaClasses')} | {'preparedImageJobs': prepared['preparedJobCount']}
    elif args.gate:
        plan = json.loads((HERE / 'imagegen-jobs.json').read_bytes())
        if args.job:
            plan = {**plan, 'jobs': [job for job in plan['jobs'] if job['id'] == args.job]}
        _, result = gate_masters(plan)
    else:
        source = sources(args.check)
        plan = image_jobs(source, check=True, documentation=False)
        require(plan['sourceRecords'] == ref(HERE / 'source-records.json'), 'Image job source plan differs')
        result = export(source, plan, args.check)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
