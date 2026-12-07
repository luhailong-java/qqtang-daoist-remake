# 诸葛亮落败两相逐图实际参考

以下四张本项目原画按表中顺序查看，并作为独立本地图片附件传入同一次内置 ImageGen 调用。

| 顺序 | 实际附件绝对路径 | 用途 |
| --- | --- | --- |
| 1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-result-motion-v1/defeat-lower.png` | 定下诸葛亮正脸、黑金纶巾、玉绢袍、朱腰带与画面右侧的白羽扇。 |
| 2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-result-motion-v1/defeat-bow.png` | 固定屈身时的帽顶、短须、双靴和抱扇关系。 |
| 3 | `E:/work/qqtang-daoist-remake/assets/native-client-ui/emotion-round-v1/painted-cells/013/00.png` | 提供起势相泪水的粗圆边缘和青蓝柔光。 |
| 4 | `E:/work/qqtang-daoist-remake/assets/native-client-ui/emotion-round-v1/painted-cells/013/01.png` | 提供加重相的青泪长形、薄荷蓝和圆滴。 |

| 成图实际绝对路径 | 对应绘制与导出 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/master-v1.png` | 参考 1、2 保持角色一致，参考 3、4 形成两相泪水变化。1774×887 RGBA，保留工具返回的原始像素。 |
| `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/00-eyes-close.png` | 母图左格。以参考 1 为角色起势，以参考 3 为青泪表现，切片重采样到原生第 0 窗，然后从 DIMG 解码。 |
| `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/01-bow-and-splash.png` | 母图右格。以参考 2 为屈身动作，以参考 4 为泪弧和水滴画法，切片重采样到原生第 1 窗，然后从 DIMG 解码。 |
| `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/preview.png` | 两张读回帧按原生偏移合成的 1×／2× 展示。 |

[原始提示词](prompt-v1.txt) · [图像附件实参](submission-v1.json) · [宿主回执](result-v1.json) · [母图逐图记录](master-v1.png.generation.json)
