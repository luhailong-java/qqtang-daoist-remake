# 簧耳钟童原生站走

固定版 1614 关有十个 `NPCID=30041` 放置，均使用 `ImageID=103`。角色配置独占 `cloth18504`，本批覆盖 `object/cloth/cloth18504_stand.img` 和 `object/cloth/cloth18504_walk.img`。两个路径各 24 帧，按固定版的原始重复关系共享六相及其水平镜像。地轴、色型和窗口沿用原生，实际调用时长待对局验证。

| 原生索引 | 逐帧透明图 |
| --- | --- |
| 00–05 | [00](frames/00.png) · [01](frames/01.png) · [02](frames/02.png) · [03](frames/03.png) · [04](frames/04.png) · [05](frames/05.png) |
| 06–11 | [06](frames/06.png) · [07](frames/07.png) · [08](frames/08.png) · [09](frames/09.png) · [10](frames/10.png) · [11](frames/11.png) |
| 12–17 | [12](frames/12.png) · [13](frames/13.png) · [14](frames/14.png) · [15](frames/15.png) · [16](frames/16.png) · [17](frames/17.png) |
| 18–23 | [18](frames/18.png) · [19](frames/19.png) · [20](frames/20.png) · [21](frames/21.png) · [22](frames/22.png) · [23](frames/23.png) |

六相原画里两侧铜耳、绿玉发条和奶白钟面稳定。足部交替踏地和抬起，头部发条与鼓槌轻摆。实际传入项目原有簧耳钟童身份图与本机原生帧窗规格对照。

[项目原身份图](../../maps/exploration/creatures/30041-master-v1.png) · [本轮六相母稿](master.png) · [提示词](prompt.txt) · [生成回执](master.png.generation.json) · [原生尺寸读图](native-contact.png) · [裁切与逐帧挂点](art-evidence.json) · [隔离安装清单](bell-child-fixture-v1/manifest.json)
