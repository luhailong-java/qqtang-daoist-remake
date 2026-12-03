# 四位角色困泡的参考图

内置图像工具生成透明四格母图 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-trapped-v1/master-v1.png`。出图前分别打开以下四张项目画稿，全部实际传入。 [实际提交与完整提示词](submission-v1.json) · [工具回传](result-v1.json) · [母图与参考哈希](master-v1.png.generation.json)

| 实际传入的参考图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-preview-v1/preview-three-heroes-v1.png` | 用户确认的同画布人物稿，左侧关羽、中间林冲、右侧孙悟空。对应约束脸部、头身比例、服饰和各自道具。该图是一次生成的三人稿。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/zhao-yun/master-rgba.png` | 固定赵云的少年面相、银盔白缨、蓝绿色披风和腰结。 |
| `E:/work/qqtang-daoist-remake/assets/effects/spring-festival-v1/held-shield.png` | 约束玉色、手绘明暗和金云纹。 |
| `E:/work/qqtang-daoist-remake/assets/effects/bubbles/bomb-1/00.png` | 参考自有糖泡画稿的珠光、透亮软边和近圆轮廓。 |

运行成图从母图各象限裁出，采用一致的缩放，在 256×256 RGBA 透明画布上居中。

| 运行成图绝对路径 | 母图位置与实际参考用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-trapped-v1/guan-yu.png` | 左上。三人稿左侧给出绿巾、长髯、金甲和玉葫芦。云纹和泡面参考共用的后两张画稿。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-trapped-v1/lin-chong.png` | 右上。三人稿中间给出乌冠、短髯、深蓝武袍与朱砂衣带。云纹和泡面参考共用的后两张画稿。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-trapped-v1/sun-wukong.png` | 左下。三人稿右侧给出猴脸、金箍、红巾、虎裙和猴尾。云纹和泡面参考共用的后两张画稿。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-trapped-v1/zhao-yun.png` | 右下。赵云全身母图给出银盔白缨、蓝披风、银甲和朱砂衣带。云纹和泡面参考共用的后两张画稿。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-trapped-v1/preview.png` | 对照图依次使用本表上方四张运行图，背景用于核对透明外缘，标签用于核对对应身份。 |

四格可见巨泡与人物轮廓完整，最小可见格边距为 7 像素。导出将低于阈值的边缘杂点设为透明。运行图的画风与表现待用户验收。 [裁切、尺寸和哈希](readback.json)
