# 轮心机君原生站立与行走

探险 1613 关的唯一首领实体 `NPCID=30040` 使用 `ImageID=106`。固定发行包只有 `player106.ini` 使用 `cloth18507`，其站立和行走共享同一套 120 × 120 四向六相。东向绘四相，依原帧复用两次；北、南各绘五相，依原帧复用一次。六张西向图与东向构成固定版的原生镜像。关卡与帧裁切、色彩和几何检查记录见[制作证据](art-evidence.json)。

沿用[去除杂点后的角色画](../../maps/exploration/creatures/30040-master-v2.png)中的圆铜盘、青玉脸、双环发条和单把木调音槌。侧向保留耳轴和侧脸，北向绘圆形玉后盖，南向保留象牙眼环和刻度。两靴按方向交替抬落，木槌始终随同一只手。 [四向原生尺度总览](native-contact.png)

| 方位 | 六个原生帧位 |
| --- | --- |
| 东 | [00 双靴过渡](frames/00.png) · [01 窄步承重](frames/01.png) · [02 近靴向前](frames/02.png) · [03 复用窄步承重](frames/03.png) · [04 复用双靴过渡](frames/04.png) · [05 远靴踏出](frames/05.png) |
| 北 | [06 双靴回中](frames/06.png) · [07 右靴离地](frames/07.png) · [08 右靴承重、左跟提起](frames/08.png) · [09 复用回中](frames/09.png) · [10 左靴离地](frames/10.png) · [11 左靴承重、右跟提起](frames/11.png) |
| 西 | [12 双靴过渡](frames/12.png) · [13 窄步承重](frames/13.png) · [14 近靴向前](frames/14.png) · [15 复用窄步承重](frames/15.png) · [16 复用双靴过渡](frames/16.png) · [17 远靴踏出](frames/17.png) |
| 南 | [18 双靴回中](frames/18.png) · [19 画面左靴起步](frames/19.png) · [20 左靴落下](frames/20.png) · [21 复用回中](frames/21.png) · [22 画面右靴起步](frames/22.png) · [23 右靴落下](frames/23.png) |

| 原始生成图 | 用途 | 逐图记录 |
| --- | --- | --- |
| [东向母版](e-master.png) | 侧向窄步、左右靴交替及西向镜像源 | [实传参考和返回](e-master.png.generation.json) · [提示词](e-master.prompt.txt) |
| [北向母版](n-master.png) | 玉后盖、附着发条及向上行进的五相 | [实传参考和返回](n-master.png.generation.json) · [提示词](n-master.prompt.txt) |
| [南向母版](s-master.png) | 角色双眼、持槌手及向下行进的五相 | [实传参考和返回](s-master.png.generation.json) · [提示词](s-master.prompt.txt) |

三图均传入角色修正版和[玉轴机偶动作总览](../spring-native-jade-axis-automaton-role105-v1/native-contact.png)。修正版负责身份和造型，动作总览负责机械短靴步态与原生镜头。原创圆头和中空发条使轮廓留白增加，和固定发行包的矩形外壳相比，可见像素面积侧向最多减少 28.59%、北向 16.73%、南向 14.49%。全部 24 帧的两级透明边界和脚线保持原位，同向各相的覆盖差低于 5%。

[原生容器](wheel-heart-automaton.img)供 `object/cloth/cloth18507_stand.img` 与 `object/cloth/cloth18507_walk.img` 共用。[隔离清单](wheel-heart-fixture-v1/manifest.json)与[隔离回执](wheel-heart-fixture-v1/fixture-receipt.json)确认对象包只替换两条目标资源，预检、幂等和恢复通过。逐帧毫秒时长与正式对局播放待复验。

```powershell
python -B assets/creatures/spring-native-wheel-heart-automaton-role106-v1/prepare.py --check --fixture
```
