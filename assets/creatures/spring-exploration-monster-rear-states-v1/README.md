# 赤陶罐妖与云角玉犀后侧动作

赤陶罐妖（30005）向画面左侧，云角玉犀（30014）向画面右侧。每只怪物新增七个后侧三分之四视角的姿势，依次为静立、行走 A、行走 B、蓄势、攻击接触、受击和倒地。 [112 与 64 像素对照](scale-review.png)

| 角色 | 透明图集 | 动作回放 | 源稿与生成记录 |
| --- | --- | --- | --- |
| 赤陶罐妖 | [图集](jar-rear-atlas.png) | [回放](jar-preview.apng) | [源稿](jar-master.png) · [生成记录](jar-master.png.generation.json) |
| 云角玉犀 | [图集](rhino-rear-atlas.png) | [回放](rhino-preview.apng) | [源稿](rhino-master.png) · [生成记录](rhino-master.png.generation.json) |

两个图集均为 1536 × 768 RGBA，采用 4 列 2 行，自左向右、自上向下排列，右下格留空。每格为 384 × 384，和已有前侧图共享同一个左上坐标系的地面锚点 `(192, 361)`。切片坐标、按姿势标记的接地点、原稿与导出文件的 SHA-256，以及行走、攻击、受击和倒地的预览时序均可在清单中复验。生成入口由宿主管理，实际图像模型版本和画质档位未随结果披露。 [动作清单](manifest.json)

回放使用项目原创动作的预览时间。原生接入仍需要核实 1603 和 1606 两个关卡的实际 `ImageID`、该编号解析到的世界资源，以及原生方向和帧序。 [原生资源入口证据](../spring-native-npc-world-route-audit-v1/README.md)

在仓库根目录运行以下命令复验图集、回放与清单。

```powershell
python -B assets/creatures/spring-exploration-monster-rear-states-v1/prepare.py --check
```
