# 巡岁桃符灯参考图

以下四张项目自有图逐张打开看过，按顺序直接传入同一次图像生成。没有创建参考拼图。

| 顺序 | 实际图像输入绝对路径 | 用途 |
| --- | --- | --- |
| 1 | `E:/work/qqtang-daoist-remake/assets/maps/common/pieces/17052-crooked-purple-lamp.png` | 锁定同用途物件的单格宽高关系、镜头俯角与石座落地方式 |
| 2 | `E:/work/qqtang-daoist-remake/assets/maps/sculpture/pieces/12005-painted-grass.png` | 地图样本 `field13_8` 的邻近草地，检查深玉与朱漆能否与偏黄绿地面分开 |
| 3 | `E:/work/qqtang-daoist-remake/assets/maps/snow/pieces/2049-snow-v1.png` | 探险 `pve03_8`、`pve04_8` 样本的邻近雪径，校对雪地环境下的暖边与灯窗明度 |
| 4 | `E:/work/qqtang-daoist-remake/assets/maps/spring-festival-water-crossings-v1/lotus-crossing-stable.png` | 自有道家春节道具的温和描边、玉面质感、暖金云纹与朱结画法 |

| 成图 | 逐图实际参考和用途 |
| --- | --- |
| `master-v1.png` | 上表四张全部传入。左上画暗玉冷光，右上画底部暖金，左下画满窗金光，右下画暖橙余光。四相共享镜头和节日材质。 |
| `way-lamp-dormant.png` | 上表第 1 张用于落地，第 2、3 张用于暗玉窗在两地的冷暖对比，第 4 张用于红结与木金收边。直接切片来自 `E:/work/qqtang-daoist-remake/assets/maps/spring-festival-peachwood-way-lamp-v1/master-v1.png` 左上。 |
| `way-lamp-rising.png` | 上表第 1 张用于落地，第 2、3 张用于检验局部金光，第 4 张用于统一红漆与玉窗边缘。直接切片来自 `E:/work/qqtang-daoist-remake/assets/maps/spring-festival-peachwood-way-lamp-v1/master-v1.png` 右上。 |
| `way-lamp-glowing.png` | 上表第 1 张用于占地和画面比例，第 2、3 张用于满窗亮度对比，第 4 张用于暖金内亮与朱结。直接切片来自 `E:/work/qqtang-daoist-remake/assets/maps/spring-festival-peachwood-way-lamp-v1/master-v1.png` 左下。 |
| `way-lamp-waning.png` | 上表第 1 张用于同底座，第 2、3 张用于暖橙回落的环境对比，第 4 张用于玉面与短坠质感。直接切片来自 `E:/work/qqtang-daoist-remake/assets/maps/spring-festival-peachwood-way-lamp-v1/master-v1.png` 右下。 |
| `way-lamp-atlas.png` | 使用上述同组四帧按暗、渐亮、全亮、回落复拼，无额外生图。 |
| `way-lamp-contact.png` | 使用上述同组四帧与上表第 2、3 张地块做 64 与 40 像素格合成，检查光相。 |
| `way-lamp-preview.apng` | 使用上述同组四帧与上表第 2、3 张地块合成循环，检查档位顺序和共同地面点。 |
