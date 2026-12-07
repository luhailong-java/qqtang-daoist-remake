# 簧尾机关鼠原生站走

固定发行版第 1615 关有八处普通敌人放置，均登记为 `NPCID=30043` 与 `ImageID=107`。`player107.ini` 独占 `cloth18508`。 [路线与画帧证据](art-evidence.json)

- [正式 IMG](mouse.img) 同时用于 `object/cloth/cloth18508_stand.img` 和 `object/cloth/cloth18508_walk.img`。固定版两个源 IMG 完全一致。四个方向每向六个位置，保留原生 `A–B–C–B–A–D` 重复关系、侧向逐相镜像、24 个像素窗口和各自偏移，以及 RGB565/A5 像素格式。
- 采用最短原生画窗的最末行作为落脚线，在 `100×100` 画布上为第 `84` 行，从零计数。新动作以承重靴接地，另一靴抬起。侧向的 C 与 D 分别由远脚和近脚承重。正背面各有左右靴交替的独立原画。 [原大连板](native-contact.png) · [承重脚地轴图](foot-contact.png)
- 两条包内资源通过隔离试装、偏移与像素回读、重复安装以及包和索引逐字节恢复。场内调用时长待实机确认。 [隔离安装清单](clockwork-mouse-fixture-v1/manifest.json) · [隔离验收回执](clockwork-mouse-fixture-v1/fixture-receipt.json)

## 原画

每次生成实际传入已有的簧尾机关鼠身份图，保留白瓷面、圆形玉铜耳、绿衣、扳手和盘簧尾。 [机关鼠原身份图](../../maps/exploration/creatures/30043-master-v1.png)

| 原画 | 用途 | 生成证据 |
| --- | --- | --- |
| [右向步态](right-master.png) | 右向 A、B、C 三键及其左向镜像 | [提示词](right-prompt.txt) · [回执](right-generation.json) |
| [右向换脚](right-return-master.png) | 近脚接地的 D 键，实传首张右向原画对照同一镜头和骨架 | [提示词](right-return-prompt.txt) · [回执](right-return-generation.json) |
| [背向步态](back-master.png) | 背向四键，整图镜像后扳手和簧尾与正面的物理侧别一致 | [提示词](back-prompt.txt) · [回执](back-generation.json) |
| [正向步态](front-master.png) | 正向四键 | [提示词](front-prompt.txt) · [回执](front-generation.json) |

## 逐帧文件

每格为正式 IMG 回读的透明 PNG，按固定版播放槽排列。

| 方向 | A | B | C | B | A | D |
| --- | --- | --- | --- | --- | --- | --- |
| 右向 | [00](frames/00.png) | [01](frames/01.png) | [02](frames/02.png) | [03](frames/03.png) | [04](frames/04.png) | [05](frames/05.png) |
| 背向 | [06](frames/06.png) | [07](frames/07.png) | [08](frames/08.png) | [09](frames/09.png) | [10](frames/10.png) | [11](frames/11.png) |
| 左向 | [12](frames/12.png) | [13](frames/13.png) | [14](frames/14.png) | [15](frames/15.png) | [16](frames/16.png) | [17](frames/17.png) |
| 正向 | [18](frames/18.png) | [19](frames/19.png) | [20](frames/20.png) | [21](frames/21.png) | [22](frames/22.png) | [23](frames/23.png) |
