# 玉印方灵原生动作

固定 1601 关的 `NPCID=30035` 使用独占 `ImageID=30`，原生衣层为 `cloth13001`。四向站立和行走保留右、背、左、前顺序，左右腿分别落足。受击退场保留原有逐帧淡出透明度和 85 × 142 声明画布，实际播放时长待验。玉印显形的 12 帧对应原生存在的 `birth` 路径，实机调用仍待对局确认。

| 原生位置 | 导出用途和透明图 |
| --- | --- |
| 站立四向 | [00](stand/00.png) · [01](stand/01.png) · [02](stand/02.png) · [03](stand/03.png) |
| 右向六相 | [00](walk/00.png) · [01](walk/01.png) · [02](walk/02.png) · [03](walk/03.png) · [04](walk/04.png) · [05](walk/05.png) |
| 背向六相 | [06](walk/06.png) · [07](walk/07.png) · [08](walk/08.png) · [09](walk/09.png) · [10](walk/10.png) · [11](walk/11.png) |
| 左向六相 | [12](walk/12.png) · [13](walk/13.png) · [14](walk/14.png) · [15](walk/15.png) · [16](walk/16.png) · [17](walk/17.png) |
| 前向六相 | [18](walk/18.png) · [19](walk/19.png) · [20](walk/20.png) · [21](walk/21.png) · [22](walk/22.png) · [23](walk/23.png) |
| 退场 | [00](die/00.png) · [01](die/01.png) · [02](die/02.png) · [03](die/03.png) · [04](die/04.png) · [05](die/05.png) · [06](die/06.png) · [07](die/07.png) · [08](die/08.png) |
| 显形前六帧 | [00](birth/00.png) · [01](birth/01.png) · [02](birth/02.png) · [03](birth/03.png) · [04](birth/04.png) · [05](birth/05.png) |
| 显形后六帧 | [06](birth/06.png) · [07](birth/07.png) · [08](birth/08.png) · [09](birth/09.png) · [10](birth/10.png) · [11](birth/11.png) |

[世界中原始原创身份](../../maps/exploration/creatures/30035-master-v1.png) · [四向主动作母图](movement-master.png) · [主动作回执](movement-master.png.generation.json) · [东西换脚补绘](opposite-master.png) · [换脚回执](opposite-master.png.generation.json) · [显形和退场画稿](effects-master.png) · [特效回执](effects-master.png.generation.json)

[原生尺寸叠放检查](native-contact.png) · [逐图位置、透明度和用途](render-evidence.json) · [隔离装配清单](jade-seal-role30-fixture-v1/manifest.json)
