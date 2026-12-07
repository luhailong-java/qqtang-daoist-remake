# 赤陶罐妖原生布层动作

赤陶罐妖的项目美术编号为 30005。此组输出保留现有罐口、双耳、青绢围巾、手持木杵和既有画稿的 `(192, 361)` 接地点。步态使用前、后、左、右四个原创视角。败退由受击、倾倒和五档陶片散落组成，末帧保留少量磨砂碎屑。 [原生画布逐帧拼图](native-contact.png) · [四向步态](walk-preview.apng) · [败退动作](die-preview.apng)

| 动作 | 固定原生帧窗 | 候选布层路径 |
| --- | --- | --- |
| 站立 | 1 向，6 帧位 | `object/cloth/cloth28601_stand.img` |
| 行走 | 右、后、左、前，每向 6 帧位 | `object/cloth/cloth28601_walk.img` |
| 死亡 | 1 向，8 帧位 | `object/cloth/cloth28601_die.img` |

三份参考包内布层 `cloth16901` 均为 `DIMG 65536`，声明 100 × 100，采用 RGB565 和 Alpha。38 个候选帧位保留逐格尺寸、带符号偏移、原非像素字节和完整的同图关系。站立六格与行走前向六格共用，死亡首格沿用站立首格。左右两个方向沿用原镜像窗，分别使用项目的左侧、右侧图。读回 A8 和 A32 的边界最大相差 1 像素，可见面积最大相差 11.75%。 [源布局与原包哈希](source-geometry.json) · [原创来源、逐格尺寸及透明度](render-evidence.json) · [候选清单](manifest.json)

指定客户端的原 `player69.ini`、布层绘制顺序和三份原始参考帧窗已通过只读复验。`trigger`、`wait`、`win`、`cry` 和 `lose` 在角色 INI 中也指向原布层编号，对应的独立动作文件未随固定包收录。当前样片时长仅用于审看，原生状态路由、回退、时间、遮挡、怪物生成与命中判定需在正式采用后按对局验收。

便携复验使用三份原创姿势清单、清单所列的五张正面图和三个方向图集、仓库现有 DIMG 与 Alpha 适配脚本，以及本组冻结源几何。追加 `--verify-source` 可重新读取固定 ZIP。追加 `--verify-client $clientRoot` 可只读核对指定客户端的原始参考资源。

```powershell
python -B assets/creatures/spring-native-jar-cloth-motion-v1/prepare.py --check
```
