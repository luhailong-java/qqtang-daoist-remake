# 诸葛亮云魂退场逐图实际参考

一次内置 ImageGen 调用生成三相透明母图。图像输入按以下顺序实际打开并传入。

| 顺序 | 实际输入绝对路径 | 用途 |
| --- | --- | --- |
| 1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/zhuge-liang/master-rgba.png` | 固定诸葛亮脸型、高纶巾、玉绢袍、朱腰带与白羽扇。 |
| 2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-result-motion-v1/victory-settle.png` | 固定正面游戏视角、头身比例与羽扇在画面右侧的关系。 |
| 3 | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/master-v1.png` | 提供闭眼表情、短须和收扇姿势。 |
| 4 | `E:/work/qqtang-daoist-remake/assets/effects/states/rescue-upper-cloud-arc/00.png` | 提供云纹弧线的青玉、金边与画笔质感。 |

实际成图目录为 `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-departure-v1/`。

| 成图与逐帧导出 | 实际来源与用途 |
| --- | --- |
| [master-v1.png](master-v1.png) | 以上四张图直传。母图保存内置工具返回的 2172×724 RGBA 像素。 |
| [frame-00.png](frames/frame-00.png) · [frame-01.png](frames/frame-01.png) | 左格，参照 2、3 做低首，参照 1、4 描绘服色和初生的青玉云。 |
| [frame-02.png](frames/frame-02.png) · [frame-03.png](frames/frame-03.png) · [frame-04.png](frames/frame-04.png) | 中格，参照 1、2 固定五官与抱扇，参照 4 描绘展开的云尾和云环。 |
| [frame-05.png](frames/frame-05.png) · [frame-06.png](frames/frame-06.png) · [frame-07.png](frames/frame-07.png) · [frame-08.png](frames/frame-08.png) | 右格，参照 1、3 固定闭眼收势，参照 4 绘制稍长的云尾。 |
| [preview.png](preview.png) · [preview.apng](preview.apng) | 九张 DIMG 读回图按原生坐标重放，另保留一位原生终止空帧。 |

工具回执未披露此图实际模型版本和画质。 [原始提示词](prompt-v1.txt) · [准确调用参数](submission-v1.json) · [宿主回执](result-v1.json) · [逐图生成记录](master-v1.png.generation.json)
