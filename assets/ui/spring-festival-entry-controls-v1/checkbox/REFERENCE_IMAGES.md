# 道家 Q 版春节复选框

沿用项目的暖铜、玉石和纸绢材质。空框、选中、禁用空框和禁用选中共用同一张 179 × 157 透明画布。空框中心不带符号，选中使用粗勾形，禁用使用低饱和石灰色。素材中心对齐，外圈均保留透明余量，方便在列表和面板间复用。

`checkbox-proof.png` 展示暖纸和深玉底色上的四种状态，并以 23 × 20 像素检查小尺寸阅读。单张清单记录哈希、来源坐标、有效画面和透明度。两张禁用图留给有对应状态的页面，使用方可按可交互和勾选状态选图。

运行 `python assets/ui/spring-festival-entry-controls-v1/checkbox/prepare.py --check` 可从母图重放导出并逐字节核验。原画通过内置图像工具生成，生成实参和完整提示词已随包保存。控件仍待用户目验。

## 实际参考图

| 成图 | 实际图像输入及用途 |
| --- | --- |
| `master-v1.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/thumb.png` 用于深绿玉石和暖铜材料。<br>`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/silk-secondary.png` 用于浅纸绢底、春节暖色和压边。<br>`E:/work/qqtang-daoist-remake/references/image/current-20261127/team-ui-v2.png` 用于面板内玉绿与米绢组合、边角云纹尺度和控件层级。三张均直接作为该张母图的图像输入。 |
| `checkbox-off.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/checkbox/master-v1.png` 左上象限，用于可交互空框。 |
| `checkbox-on.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/checkbox/master-v1.png` 右上象限，用于可交互勾选。 |
| `checkbox-disabled-off.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/checkbox/master-v1.png` 左下象限，用于不可交互空框。 |
| `checkbox-disabled-on.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/checkbox/master-v1.png` 右下象限，用于不可交互勾选。 |
| `checkbox-proof.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/checkbox/checkbox-off.png`、`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/checkbox/checkbox-on.png`、`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/checkbox/checkbox-disabled-off.png`、`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/checkbox/checkbox-disabled-on.png`，用于不同比例与底色的离线对比。 |
