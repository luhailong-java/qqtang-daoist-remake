# 诸葛亮放泡关键帧实际参考

采用的四张项目自有图全部在生成前实际打开，并按顺序直接作为母图输入。没有参考拼图。

| 编号 | 实际输入绝对路径 | 用途 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-stand-directions-v1/e.png` | 向右的诸葛亮侧面，确定纶巾、服装、羽扇和脚底。 |
| B | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-stand-directions-v1/n.png` | 正背，确定帽带、外袍、羽扇遮挡和脚底。 |
| C | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-stand-directions-v1/w.png` | 确定向左的侧脸、帽冠和羽扇。 |
| D | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-stand-directions-v1/s.png` | 正面站姿，固定五官、纹样与白羽扇手侧。 |

| 成图 | 实际输入与用途 |
| --- | --- |
| `master-v1.png` | A、B、C、D 同时实传，锁定一致的外形、服装和四向镜头。 |
| `place-e.png` | A 至 D 同时输入。重点用 A 固定右侧方向、帽冠和羽扇，掌心朝画面右侧。从左上切出。 |
| `place-n.png` | A 至 D 同时输入。重点用 B 固定正背、帽带和羽扇位置，伸掌从另一侧露出。从右上切出。 |
| `place-w.png` | A 至 D 同时输入。重点用 C 固定向左侧脸和服饰，让空掌向左侧打开。从左下切出。 |
| `place-s.png` | A 至 D 同时输入。重点用 D 固定正面五官和羽扇侧，让空掌向画面左下伸出。从右下切出。 |
| 图集、动图和对照 | 图集使用上述四张新帧。每向动图和对照另直接读取该向原站姿。 |

[实际提交](submission-v1.json) · [母图及参考哈希](master-v1.png.generation.json)
