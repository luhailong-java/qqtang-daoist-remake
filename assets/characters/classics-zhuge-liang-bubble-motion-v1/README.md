# 诸葛亮入泡、困中与出泡

诸葛亮沿用现有正面站姿的黑金纶巾、玉绢云袍、朱腰带和白羽扇。八张新画覆盖糖泡升起、闭合、左右挣动、开裂、裂开、落地和回正。每张 256 × 256 RGBA，脚底参照 `(128,224)`，左下归一化 `(0.5,0.125)`。闭合泡心为 `(128,120)`。两个 1024 × 256 图集保留绘制帧的顺序。

| 片段 | 现有对局信号 | 动作与预览 |
| --- | --- | --- |
| 入泡 | `trapped` | 站姿、泡壁升起、泡壁闭合，100／115／125 毫秒。 [回放](bubble-capture-s.apng) |
| 困中 | `trappedUntil` | 闭合、向左挣动、闭合、向右挣动，180／165／180／165 毫秒循环。 [回放](bubble-hold-s.apng) |
| 出泡 | `rescued`，涵盖队友营救和针道具 | 闭合、开裂、崩开、落地、回正、站姿，90／100／125／145／140／155 毫秒。 [回放](bubble-escape-s.apng) |

[两种底色的动作对照](sequence-contact.png) · [入泡、挣动图集](capture-atlas.png) · [出泡图集](escape-atlas.png) · [逐图来源](REFERENCE_IMAGES.md) · [注册与播放清单](manifest.json)

在项目根目录运行 `python -B assets/characters/classics-zhuge-liang-bubble-motion-v1/prepare.py --check`。复验母图、实际参考和回执哈希、透明边、泡心、图集切片及 APNG 每帧像素和时长。交付供离线目验和 Unity 接入，正式节拍及装备挂点待补证。
