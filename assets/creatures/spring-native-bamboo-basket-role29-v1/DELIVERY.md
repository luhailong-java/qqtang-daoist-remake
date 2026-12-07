# 竹篓团怪原生动作

首关 1601 的 NPC 30034 独占角色 29 和 `cloth12901`。四个现存 IMG 均在固定原生资源包中。站走沿用右、背、左、前的原生顺序，短竹筒保持在角色右手，四向均有左右脚交替。 [放置与独占证据](../spring-native-adventure-npc-placement-audit-v1/evidence.json) · [原生挂点合同](source-geometry.json)

| 实际母图 | 用途 | 来源 |
| --- | --- | --- |
| [rest-and-first-step-master.png](rest-and-first-step-master.png) | 四向静立、第一脚步和向左换脚的高抬脚 | [提示词](rest-and-first-step-prompt.txt) · [生成回执](rest-and-first-step-master.png.generation.json) |
| [front-opposite-master.png](front-opposite-master.png) | 正面竹筒侧靴低迈和高抬 | [提示词](front-opposite-prompt.txt) · [生成回执](front-opposite-master.png.generation.json) |
| [rear-opposite-master.png](rear-opposite-master.png) | 背面空手侧靴低迈和高抬 | [提示词](rear-opposite-prompt.txt) · [生成回执](rear-opposite-master.png.generation.json) |
| [side-high-step-master.png](side-high-step-master.png) | 向右换脚高抬、向左第一脚高抬 | [提示词](side-high-step-prompt.txt) · [生成回执](side-high-step-master.png.generation.json) |
| [side-low-opposite-master.png](side-low-opposite-master.png) | 向右及向左各自换脚的低接触相 | [提示词](side-low-opposite-prompt.txt) · [生成回执](side-low-opposite-master.png.generation.json) |
| [birth-and-fade-master.png](birth-and-fade-master.png) | 竹篓显形和退场的分期原画 | [提示词](birth-and-fade-prompt.txt) · [生成回执](birth-and-fade-master.png.generation.json) |

每次内置生图都实际传入竹篓团怪原创立绘和项目在用小怪手绘参考。对应文件哈希、提示词和实传路径见各生成回执。内置工具未回传实际模型或画质。 [原创立绘](../../maps/exploration/creatures/30034-master-v1.png) · [小怪手绘参考](../spring-festival-v1/normal.png)

初次反步图的前向抬脚与参考相同，且底色透明度未达到原生裁片要求。保留该图作为正向和侧向两次纠正实际传入的过程参考，最终裁片取自上表六张母图。 [过程参考图](opposite-step-master.png) · [提示词](opposite-step-prompt.txt) · [生成回执](opposite-step-master.png.generation.json) · [裁片坐标](source-cells.json)

| 包内资源 | 规格 | 用途 | 原生解包逐帧图 |
| --- | --- | --- | --- |
| [cloth12901_stand.img](native/cloth12901_stand.img) | 四向静立 | 圆竹篓、双耳、手中短竹筒与固定脚底 | [00](frames/stand/frame-00.png) [01](frames/stand/frame-01.png) [02](frames/stand/frame-02.png) [03](frames/stand/frame-03.png) |
| [cloth12901_walk.img](native/cloth12901_walk.img) | 右、背、左、前各六步 | 两脚交替迈步和抬脚，保留原中位重复 | [00](frames/walk/frame-00.png) [01](frames/walk/frame-01.png) [02](frames/walk/frame-02.png) [03](frames/walk/frame-03.png) [04](frames/walk/frame-04.png) [05](frames/walk/frame-05.png) [06](frames/walk/frame-06.png) [07](frames/walk/frame-07.png) [08](frames/walk/frame-08.png) [09](frames/walk/frame-09.png) [10](frames/walk/frame-10.png) [11](frames/walk/frame-11.png) [12](frames/walk/frame-12.png) [13](frames/walk/frame-13.png) [14](frames/walk/frame-14.png) [15](frames/walk/frame-15.png) [16](frames/walk/frame-16.png) [17](frames/walk/frame-17.png) [18](frames/walk/frame-18.png) [19](frames/walk/frame-19.png) [20](frames/walk/frame-20.png) [21](frames/walk/frame-21.png) [22](frames/walk/frame-22.png) [23](frames/walk/frame-23.png) |
| [cloth12901_die.img](native/cloth12901_die.img) | 单向九帧 | 缩身、升空与原生淡出 | [00](frames/die/frame-00.png) [01](frames/die/frame-01.png) [02](frames/die/frame-02.png) [03](frames/die/frame-03.png) [04](frames/die/frame-04.png) [05](frames/die/frame-05.png) [06](frames/die/frame-06.png) [07](frames/die/frame-07.png) [08](frames/die/frame-08.png) |
| [cloth12901_birth.img](native/cloth12901_birth.img) | 单向十帧 | 卷竹落下、舒展和显形 | [00](frames/birth/frame-00.png) [01](frames/birth/frame-01.png) [02](frames/birth/frame-02.png) [03](frames/birth/frame-03.png) [04](frames/birth/frame-04.png) [05](frames/birth/frame-05.png) [06](frames/birth/frame-06.png) [07](frames/birth/frame-07.png) [08](frames/birth/frame-08.png) [09](frames/birth/frame-09.png) |

保留四个容器的帧结构、原位置、A5 透明度频数、RGB565 像素模式与原生重复帧关系。`birth` 已核实为固定包内文件，其运行时调用及各动作播放间隔还需对局证据。 [原生拼合目验](native-contact.png) · [图稿至逐帧证据](render-evidence.json) · [隔离接入回执](bamboo-basket-role29-fixture-v1/fixture-receipt.json)

```powershell
python -B assets/creatures/spring-native-bamboo-basket-role29-v1/prepare.py --fixture --check
```
