# 春节纵向滚动条

用于《灵葫大作战》春节界面的长列表。暖纸凹槽衬托玉石拖柄，较亮边缘用于悬停，深玉压面用于拖动，灰玉用于禁用。导出沿用项目现有滚动条的资源尺寸。

| 资源 | PNG 画布 | 参考图和用途 |
| --- | --- | --- |
| `master-v1.png` | 1254 × 1254 | 实际加载并传入的三图列于下方 |
| `scroll-track.png` | 59 × 325 | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/master-v1.png` 左上，暖纸凹槽 |
| `scroll-thumb.png` | 62 × 208 | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/master-v1.png` 中上，默认拖柄 |
| `scroll-thumb-hover.png` | 62 × 208 | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/master-v1.png` 右上，悬停拖柄 |
| `scroll-thumb-active.png` | 62 × 208 | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/master-v1.png` 左下，按住拖动 |
| `scroll-thumb-disabled.png` | 62 × 208 | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/master-v1.png` 中下，禁用拖柄 |
| `scrollbar-preview.png` | 664 × 300 | 使用下方的五张导出图，合成 12 和 24 像素宽的滚动条纸底预览。 |

## 母图的实际输入

- `E:/work/qqtang-daoist-remake/assets/ui/controls/scroll-thumb.png` 用于现有纵向拖柄的比例、握持位置与正视角。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/settings-proofs.png` 用于小尺寸下的暖金边、深玉和纸色，以及突出活动部件的明暗。
- `E:/work/qqtang-daoist-remake/references/image/current-20261127/team-ui-v2.png` 用于项目既定的暖纸、玉色和铜纹画法。

## 预览的实际输入

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/scroll-track.png` 为四栏共用轨道。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/scroll-thumb.png` 为第一栏的默认拖柄。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/scroll-thumb-hover.png` 为第二栏的悬停拖柄。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/scroll-thumb-active.png` 为第三栏的拖动态。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-entry-controls-v1/scrollbar/scroll-thumb-disabled.png` 为第四栏的禁用态。

母图及其生成实参、工具回执、原提示词和来源哈希均保存在同目录。切片以母图原像素为源，按 Alpha 定位后等比缩放、居中填入原尺寸画布。导出验证普通画布和 12 × 45 最小拖柄的区别，四个拖柄状态仍待用户目验。纹理坐标和文件哈希见 [manifest.json](manifest.json)，实际显示示意见 [scrollbar-preview.png](scrollbar-preview.png)。

在项目根目录运行 `python -B assets/ui/spring-festival-entry-controls-v1/scrollbar/prepare.py --check` 可重建输出到内存并逐字节核验。
