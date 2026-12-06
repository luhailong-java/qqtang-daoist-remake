# 三张房间地图缩略图实际参考

以下五张项目内原图随同一调用实际提交给 `image_gen.imagegen`，生成母图经检查后导出三个景别。宿主内置工具未披露实际型号和质量。 [实际提交](submission-v1.json) · [完整提示](prompt-v1.txt) · [返回记录](result-v1.json) · [逐图生成记录](master-v1.png.generation.json)

| 参考 | 实传绝对路径 | 用途 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/references/image/current-20261127/01-mail-event.png` | 用户指定邮件参考，用于暖米色和暖金材质 |
| B | `E:/work/qqtang-daoist-remake/references/image/current-20261127/team-ui-v2.png` | 用户指定组队参考，用于玉青层次及朱砂点缀 |
| C | `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-tutorial-map-previews-v1/contact.png` | 既有原生选图，用于俯视镜头、场景层次及小尺寸留白 |
| D | `E:/work/qqtang-daoist-remake/assets/maps/spring-native-tutorial-desert-completion-v1/native-preview.png` | 自有沙漠道具，用于橙色沙地、鼓、金砖与盆栽 |
| E | `E:/work/qqtang-daoist-remake/assets/maps/spring-native-tutorial-bomb-completion-v1/native-contact.png` | 自有炸弹课程图元，用于草地、低看台及朱红角旗 |

| 实际成图路径 | 用途 |
| --- | --- |
| [master-v1.png](master-v1.png) | 一张内置生成的 1374 × 1145 母图。A、B、C 提供共同美术方向，D、E 提供对应场景的道具造型依据 |
| [decoded/desert11_8.png](decoded/desert11_8.png) | 沙漠房间选图。母图左上，沿用 A、B、C 的色彩和构图层次，D 提供沙面、红鼓及仙人掌依据 |
| [decoded/bun06_8.png](decoded/bun06_8.png) | 抢包子房间选图。母图右上，沿用 A、B、C 的青石暖金搭配、俯视镜头和节庆点缀，新增蒸笼店面 |
| [decoded/bomb04_8.png](decoded/bomb04_8.png) | 炸弹场房间选图。母图左下，沿用 A、B、C 的共同美术方向，E 提供赛事角旗和场边颜色 |
| [contact.png](contact.png) | 合并三个原生尺寸解码图，供 150 × 125 原比例检查 |

三份 DIMG 和对应预览来自母图裁切、等比缩图与原生编码。各自裁区、派生步骤和哈希保存在清单。 [派生记录](manifest.json)
