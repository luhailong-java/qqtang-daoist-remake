# 朱红五芒印实际参考

通过宿主内置图像工具实际传入下面三张项目现图。图像调用未使用 API Key，实际模型和质量未由宿主披露。

| 编号 | 实传参考绝对路径 | 用途 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/assets/maps/common/pieces/17026-red-five-point-seal.png` | 原创朱红漆色、暖金盘边、盘面形体和地图视角 |
| B | `E:/work/qqtang-daoist-remake/assets/maps/spring-cyan-five-point-seal-v1/00-broad.png` | 同族宽幅外纹的卷云笔触、独立环段布局和圆心 |
| C | `E:/work/qqtang-daoist-remake/assets/maps/spring-cyan-five-point-seal-v1/02-quiet.png` | 同族双纹的外沿收势和小尺寸可辨的轮廓 |

| 成图 | 实传参考用途 |
| --- | --- |
| [原画三格](master-v1.png) | A、B、C 一起给定圆盘配色、环段和相位收放。右下空格不参与出图。 [实际调用](submission-v1.json) · [回执](master-v1.png.generation.json) |
| [宽幅四纹](00-broad.png) | A 给定朱漆和铜金，B 给定四段展开，C 给定收放对照。母图左上格 |
| [三纹中势](01-mid.png) | A 给定朱漆和铜金，B、C 给定展开和收敛之间的相位。母图右上格 |
| [双纹静相](02-quiet.png) | A 给定朱漆和铜金，B 提供展开相对幅度，C 给定双段收势。母图左下格 |
| [图集](seal-atlas.png)、[APNG](seal-preview.apng)、[原生 DIMG](elem26_stand.img) | 直接从上述三帧及其相同主体重放和转换，帧位 3 复用帧位 1 |
| [缩放预览](scale-preview.png) | 包含上述三帧、直接使用的现有朱红盘体及源地图实际底材 `assets/maps/field/pieces/6001-field-v1.png` |

导出将外纹图件低于 128 的 Alpha 清成透明，保留画体颜色，并统一登记到原生帧窗；盘面独立复用 A。 [完整提示](prompt-v1.txt) · [宿主输出](result-v1.json) · [母图与实传图哈希](master-v1.png.generation.json)
