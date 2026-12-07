# 灵芝盘翁原生动作

探索 1603 的灵芝盘翁（NPC 30006）独占角色图号 68 和两份 `cloth16801` 文件，作用范围是一处首领。原生站立使用正面六帧，行走顺序为右、背、左、正各六帧。固定包此角色的 INI 挂载仅包含站立及行走。 [放置与路由](../spring-native-adventure-npc-placement-audit-v1/evidence.json) · [原生尺寸、脚点与帧结构](source-geometry.json)

| 实际原画 | 用途 | 生成信息 |
| --- | --- | --- |
| [idle-master.png](idle-master.png) | 正面睁眼、眨眼和如意穗摆动 | [提示词](idle-prompt.txt) · [回执](idle-master.png.generation.json) |
| [frontal-gait-master.png](frontal-gait-master.png) | 正背向站姿与双足接触相 | [提示词](frontal-gait-prompt.txt) · [回执](frontal-gait-master.png.generation.json) |
| [profile-gait-master.png](profile-gait-master.png) | 向右站姿与换脚，含向左的机位参考 | [提示词](profile-gait-prompt.txt) · [回执](profile-gait-master.png.generation.json) |
| [left-gait-master.png](left-gait-master.png) | 向左站姿与换脚，角色右手持如意 | [提示词](left-gait-prompt.txt) · [回执](left-gait-master.png.generation.json) |

每次生成实际附带项目的灵芝盘翁正式立绘，以及玉简匣君原生交付中的步态或侧向换脚参考。向左另附本角色原侧向母图，定位如意执手。回执保存当次提示词、文件哈希和工具实传路径。内置工具未披露实际模型与画质。 [首领立绘](../../maps/exploration/creatures/boss-extension/30006-master-v1.png) · [项目步态参考](../spring-native-jade-book-chest-role73-v1/movement-master.png) · [项目侧向参考](../spring-native-jade-book-chest-role73-v1/side-opposite-master.png)

| 原生文件 | 帧数与动作 | 逐帧实际 PNG |
| --- | --- | --- |
| [cloth16801_stand.img](native/cloth16801_stand.img) | 6 帧，正面收势、眨眼和轻摆 | [00](frames/stand/frame-00.png) [01](frames/stand/frame-01.png) [02](frames/stand/frame-02.png) [03](frames/stand/frame-03.png) [04](frames/stand/frame-04.png) [05](frames/stand/frame-05.png) |
| [cloth16801_walk.img](native/cloth16801_walk.img) | 24 帧，右、背、左、正各六帧；背向后一轮复用原生对应帧 | [00](frames/walk/frame-00.png) [01](frames/walk/frame-01.png) [02](frames/walk/frame-02.png) [03](frames/walk/frame-03.png) [04](frames/walk/frame-04.png) [05](frames/walk/frame-05.png) [06](frames/walk/frame-06.png) [07](frames/walk/frame-07.png) [08](frames/walk/frame-08.png) [09](frames/walk/frame-09.png) [10](frames/walk/frame-10.png) [11](frames/walk/frame-11.png) [12](frames/walk/frame-12.png) [13](frames/walk/frame-13.png) [14](frames/walk/frame-14.png) [15](frames/walk/frame-15.png) [16](frames/walk/frame-16.png) [17](frames/walk/frame-17.png) [18](frames/walk/frame-18.png) [19](frames/walk/frame-19.png) [20](frames/walk/frame-20.png) [21](frames/walk/frame-21.png) [22](frames/walk/frame-22.png) [23](frames/walk/frame-23.png) |

保留 DIMG 外壳、方向数、重复帧、A5/RGB565 像素模式、透明覆盖、帧尺寸和有符号偏移。隔离夹具验证预检、接装、幂等性和可还原。对局内的播放节拍尚待核实。 [实际原生拼合](native-contact.png) · [逐帧裁片与来源](render-evidence.json) · [隔离接装回执](lingzhi-elder-role68-fixture-v1/fixture-receipt.json)

```powershell
python -B assets/creatures/spring-native-lingzhi-elder-role68-v1/prepare.py --fixture --check
```
