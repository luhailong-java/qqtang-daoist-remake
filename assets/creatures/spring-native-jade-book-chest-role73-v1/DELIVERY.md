# 玉简匣君原生动作

探索 1605 的玉简匣君（NPC 30012）独占角色图号 73。固定包只通过该角色的 INI 挂载站立、行走和退场，生效范围为一处首领。站立使用原生正面六帧，行走沿用右、背、左、正四向各六帧。 [摆放和路由](../spring-native-adventure-npc-placement-audit-v1/evidence.json) · [原生尺寸、脚点与帧结构](source-geometry.json)

| 原画 | 用途 | 提示词与回执 |
| --- | --- | --- |
| [movement-master.png](movement-master.png) | 横玉简匣、双流苏、右手拂笔，四向静立、第一脚与背向换脚 | [提示词](movement-prompt.txt) · [生成回执](movement-master.png.generation.json) |
| [retreat-master.png](retreat-master.png) | 受挫回弹、收为玉简匣、竹玉碎片与消隐 | [提示词](retreat-prompt.txt) · [生成回执](retreat-master.png.generation.json) |
| [side-opposite-master.png](side-opposite-master.png) | 向右、向左各自换另一只脚，保持原定拂笔与匣身朝向 | [提示词](side-opposite-prompt.txt) · [生成回执](side-opposite-master.png.generation.json) |
| [front-opposite-master.png](front-opposite-master.png) | 正向拂笔侧靴前抬，空手侧靴支撑 | [提示词](front-opposite-prompt.txt) · [生成回执](front-opposite-master.png.generation.json) |

生成时，四张原画均实际附上项目的玉简匣君原创立绘。行走附上玉印守卫的现有步态母图，退场附上对应的散形母图，两次换脚纠正还实际传入本角色第一张步态母图。回执保存实传路径、哈希和当日模型配置。内置工具未披露此次实际模型与画质。 [原创立绘](../../maps/exploration/creatures/boss-extension/30012-master-v1.png) · [步态参考](../spring-native-jade-seal-role30-v1/movement-master.png) · [散形参考](../spring-native-jade-seal-role30-v1/effects-master.png)

| 原生文件 | 帧数与动作说明 | 逐帧实际 PNG |
| --- | --- | --- |
| [cloth17301_stand.img](native/cloth17301_stand.img) | 6 帧，正面守位轻摆，复用第 0 帧至第 3 帧 | [00](frames/stand/frame-00.png) [01](frames/stand/frame-01.png) [02](frames/stand/frame-02.png) [03](frames/stand/frame-03.png) [04](frames/stand/frame-04.png) [05](frames/stand/frame-05.png) |
| [cloth17301_walk.img](native/cloth17301_walk.img) | 24 帧，右、背、左、正各六帧，两脚交替 | [00](frames/walk/frame-00.png) [01](frames/walk/frame-01.png) [02](frames/walk/frame-02.png) [03](frames/walk/frame-03.png) [04](frames/walk/frame-04.png) [05](frames/walk/frame-05.png) [06](frames/walk/frame-06.png) [07](frames/walk/frame-07.png) [08](frames/walk/frame-08.png) [09](frames/walk/frame-09.png) [10](frames/walk/frame-10.png) [11](frames/walk/frame-11.png) [12](frames/walk/frame-12.png) [13](frames/walk/frame-13.png) [14](frames/walk/frame-14.png) [15](frames/walk/frame-15.png) [16](frames/walk/frame-16.png) [17](frames/walk/frame-17.png) [18](frames/walk/frame-18.png) [19](frames/walk/frame-19.png) [20](frames/walk/frame-20.png) [21](frames/walk/frame-21.png) [22](frames/walk/frame-22.png) [23](frames/walk/frame-23.png) |
| [cloth17301_die.img](native/cloth17301_die.img) | 8 帧，正面受挫、折藏、碎散和隐去，复用第 1 帧至第 3 帧 | [00](frames/die/frame-00.png) [01](frames/die/frame-01.png) [02](frames/die/frame-02.png) [03](frames/die/frame-03.png) [04](frames/die/frame-04.png) [05](frames/die/frame-05.png) [06](frames/die/frame-06.png) [07](frames/die/frame-07.png) |

三个 IMG 保留 DIMG 帧头、方向数、重复帧、像素模式、帧尺寸和有符号偏移。站走保持原生透明像素数量，退场沿用 A5/RGB565，保留画出的蹲伏尺寸与碎片间隙。隔离包的预检、接装、重复执行和还原由回执记录。对局内的播放节拍尚待核实。 [实际原生拼合](native-contact.png) · [逐帧裁片与来源](render-evidence.json) · [隔离接装回执](jade-book-chest-role73-fixture-v1/fixture-receipt.json)

```powershell
python -B assets/creatures/spring-native-jade-book-chest-role73-v1/prepare.py --fixture --check
```
