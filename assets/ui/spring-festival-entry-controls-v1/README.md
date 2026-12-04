# 春节启动与共用控件

本批延续《灵葫大作战》的道家 Q 版春节画法。启动底图使用灯桥、云山、玉瓦道观和红梅。控件以玉绿、米绢和暖金区分普通、选中和禁用状态。

| 资源 | 文件入口 | 用法 |
| --- | --- | --- |
| 启动横屏底图 | [构图预览](startup/startup-layout-preview.png) · [尺寸、裁切与位置](startup/manifest.json) · [逐图参考](startup/REFERENCE_IMAGES.md) | 4:3 用 800 × 600，16:9 用 1600 × 900，20:9 用 1600 × 720。底图是 RGB，标题和实际进度独立叠放。 |
| 加载进度条 | [素材目录](loading/) | 透明轨道与填充分别导出，进度值决定显示的填充长度。 |
| 复选框 | [小尺寸预览](checkbox/checkbox-proof.png) · [四态尺寸与透明度](checkbox/manifest.json) · [逐图参考](checkbox/REFERENCE_IMAGES.md) | 179 × 157 RGBA，空、勾选、禁用空、禁用勾选四态。 |
| 纵向滚动条 | [窄尺寸预览](scrollbar/scrollbar-preview.png) · [尺寸和状态](scrollbar/manifest.json) · [逐图参考](scrollbar/REFERENCE_IMAGES.md) | 轨道 59 × 325，拖柄 62 × 208。透明独立切片，拖柄有普通、悬停、拖动、禁用四态。 |

每组目录保留原始母图、提示词、生成实参和返回记录。从项目根目录以已装 Pillow 的 Python 运行各组的 `prepare.py --check`，可重建导出，核对透明边、切片坐标及输出字节。构图预览是离线叠图。当前批次已做文件级核验，仍待用户目验。
