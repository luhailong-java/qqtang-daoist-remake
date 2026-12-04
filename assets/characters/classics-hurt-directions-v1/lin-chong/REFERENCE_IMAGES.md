# 林冲四向受击画稿的实际参考图

成图为 `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/lin-chong/master-v1.png`。以下三张图均在生成前打开，并实际附在同一次内置图像工具请求中。 [请求和提示词](submission-v1.json) · [工具回执](result-v1.json) · [图像与参考哈希](master-v1.png.generation.json)

| 实际输入的绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/future-mothers/lin-chong-four-views-v1.png` | 项目已使用的林冲站姿母图。左上朝右、右上背向、左下朝左、右下正面。用于固定各格的镜头、身形比例、冠巾前后结构和持枪位置。 [站姿画稿的来源](../../classics-independent-battle-v1/REFERENCE_IMAGES.md) |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-hurt-v1/lin-chong.png` | 林冲既有的近正面受击图。用于固定屈膝、收颌、抬起空闲手护脸和持枪手压稳枪杆的动作。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/lin-chong/master-rgba.png` | 林冲全身原画。用于核对短髯、乌冠与金色云饰、青蓝武袍、云纹下摆、朱砂衣带、青玉腕饰以及枪尖、红缨和枪尾。 |

每张运行切片由同一个母图的对应格导出，继承上表三张实际输入。所有成图保持同一套服装与同一柄完整单尖红缨枪。

| 导出绝对路径 | 实际图源及用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/lin-chong/hurt-e.png` | 受击母图左上，对应站姿左上格。单侧眼睛紧闭，鼻尖朝右，持枪手在画面左侧，空手向右上护脸。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/lin-chong/hurt-n.png` | 受击母图右上，对应站姿右上格。可见冠巾后部、两侧肩甲和靴跟，背向持枪于画面右侧。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/lin-chong/hurt-w.png` | 受击母图左下，对应站姿左下格。朝左侧脸与交叠的护脸前臂保持可辨，冠后巾尾可见。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/lin-chong/hurt-s.png` | 受击母图右下，对应站姿右下格。正面同时可见两道闭眼，屈膝时维持乌冠、短髯和横胸护手。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/lin-chong/hurt-2x2.png` | 依次使用上述四张导出，原样按右、后、左、前拼接。用于检查透明边缘、方向和共用锚点。 |

原生母图为 1254×1254 RGBA，无地面影子和伤害特效。检查 Alpha≥8 轮廓，四个 627×627 象限的最小可见边距为 32 像素，低于出图时请求的 7%，武器和靴底轮廓仍完整。受击阶段为每向一张关键帧，动作过渡及玩家目验仍待补。 [逐格测量](source-readback.json)
