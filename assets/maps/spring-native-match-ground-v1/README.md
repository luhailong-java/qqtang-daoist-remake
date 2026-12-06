# 比赛地图试武门和整块石面

25 张地图各有一个站立场景锚点和一个完整场地锚点。原生图元 11004 为 600 × 160 看台与门楼，位于第 1 层 `[0,0]`。图元 11001 为 520 × 320 整块石面，位于第 2 层 `[1,4]`。两张图的地图偏移均为 `[1,0]`，帧偏移为 `[0,0]`，原生一帧。 [原生锚点并排复核](native-contact.png) · [逐张地图锚点与源哈希](source-geometry.json)

| 文件 | 用途与实际画稿 |
| --- | --- |
| [11001 原生石面](11001/native-00.png) · [DIMG](11001/elem1_stand.img) | 将 13 × 8 手绘石格对齐到 40 像素边界，得到一次绘制的完整场地。[同号石面画稿](../match/pieces/11001-martial-floor.png) · [母图实际参考](../match/ground-rails-v2.png.generation.json) |
| [11004 原生门楼](11004/native-00.png) · [DIMG](11004/elem4_stand.img) | 正面来自同号手绘门楼、灯笼与看台。草地和树冠使用本项目原创画稿填入原有不透明底图窗口。[同号门楼画稿](../match/pieces/11004-martial-gate.png) · [母图实际参考](../match/props-b-v1.png.generation.json) |
| [草地保留素材](../spring-native-shared-floor-completion-v1/12001/native-00.png) · [原创玉冠树](../spring-native-exploration-jade-tree-16110-v1/native-00.png) | 两张本项目已通过静态复验的原生尺寸导出，分别提供门楼背后的地面和树列，局部布局见源几何证据 |

两个大图在每张地图上分别绘制一次。11001 的 1,854 个负值格，以及 11004 的 1,416 个负值格是源地图保留的范围记录。两张原生图保持所有像素不透明。测试验证了源 DIMG 帧头、地图边界，以及不改动其他包条目的安装、重复安装和原样恢复。现已装入指定客户端，25 张相关地图与固定源文件逐一核对。 [原包隔离安装回执](match-ground-fixture-overlay-v1/fixture-receipt.json) · [实际安装和累计读回](installation-receipt.json)

在仓库根目录以配有 Pillow 13.0 的 Python 执行 `python -B assets/maps/spring-native-match-ground-v1/prepare.py --check --fixture` 可复验。
