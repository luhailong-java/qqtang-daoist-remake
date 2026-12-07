# 折叶符灵和青节竹偶

折叶符灵（30080）使用 `player157.ini` 和 `cloth35701`，覆盖 18 个放置。青节竹偶（30081）使用 `player158.ini` 和 `cloth35801`，覆盖 3 个放置。两种怪物原先共用 127 号外观。七张关卡只修改这 21 个怪物记录的外观号，保留位置、属性和行为。 [角色与关卡绑定](appearance-manifest.json)

| 生成原画 | 游戏中用途 | 实际参考与输出回执 |
| --- | --- | --- |
| [折叶符灵正面待机](30080-idle.png) | 双脚站定，纸叶衣摆随呼吸轻动，眼睛眨动 | [回执](30080-idle.png.generation.json) |
| [折叶符灵四向第一半步](30080-half1.png) | 承重、迈脚与落脚，保留纸帽折面和叶耳 | [回执](30080-half1.png.generation.json) |
| [折叶符灵四向第二半步](30080-half2.png) | 换脚，叶披风随重心摆动 | [回执](30080-half2.png.generation.json) |
| [青节竹偶正面待机](30081-idle.png) | 竹芽与腰绳随待机轻动，保留困倦眼神与手杖 | [回执](30081-idle.png.generation.json) |
| [青节竹偶四向第一半步](30081-half1.png) | 竹节腿承重和前迈，保持手杖方向 | [回执](30081-half1.png.generation.json) |
| [青节竹偶四向第二半步](30081-half2.png) | 换脚并回到下一次承重，手杖随手臂摆回 | [回执](30081-half2.png.generation.json) |
| [青节竹偶正背换脚修绘](30081-exchange.png) | 修正正背两向的另一脚起落，保留右手持杖 | [回执](30081-exchange.png.generation.json) |

每只含六张正面待机与四向各六张行走，共 60 个可见帧位。保留原生画窗和偏移，按比例缩放并对齐落脚线。 [折叶符灵待机](157/stand-contact.png) · [折叶符灵四向](157/walk-contact.png) · [青节竹偶待机](158/stand-contact.png) · [青节竹偶四向](158/walk-contact.png) · [逐帧证据](render-evidence.json)

离线夹具覆盖安装、二次安装、读取与还原，并核对共用关卡的已有外观可同时生效。对局播放节拍待原生运行验收。 [离线夹具回执](appearance-fixture-receipt.json)
