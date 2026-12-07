# 铜炉龟君原生站立与行走

探险 1612 关唯一的首领实体使用 `NPCID=30038` 和 `ImageID=102`。固定发行包只有 `player102.ini` 使用 `cloth18503`，其中实际存在两条站走资源。站立与走路共用同一套 120 × 120 四向六相。东、北、南各绘五相并沿用一次原生回中别名，西向按原格式从东向镜像。关卡、角色配置、帧裁切、透明轮廓及定位信息记在[制作证据](art-evidence.json)。

取用[原有角色画](../../maps/exploration/creatures/30038-master-v1.png)中的奶白龟颊、三处铜炉口、云纹玉炉门、铜环和系红穗的木令牌。北向露出背甲和交替推进的后掌，南向用两只前掌表现交替承重，侧向展示前后掌分步与低重心。四向姿势已按[原生尺寸总览](native-contact.png)检查。

| 方位 | 回中与步骤 |
| --- | --- |
| 东 | [00 三掌承重](frames/00.png) · [01 远前掌抬起](frames/01.png) · [02 远前掌前探接地](frames/02.png) · [03 回中](frames/03.png) · [04 近侧令牌腕提起](frames/04.png) · [05 后掌向后蹬](frames/05.png) |
| 北 | [06 双侧后掌承重](frames/06.png) · [07 画面左后掌抬起](frames/07.png) · [08 画面左后掌收向甲内](frames/08.png) · [09 回中](frames/09.png) · [10 画面右后掌抬起](frames/10.png) · [11 画面右后掌收向甲内](frames/11.png) |
| 西 | [12 三掌承重](frames/12.png) · [13 远前掌抬起](frames/13.png) · [14 远前掌前探接地](frames/14.png) · [15 回中](frames/15.png) · [16 近侧令牌腕提起](frames/16.png) · [17 后掌向后蹬](frames/17.png) |
| 南 | [18 双前掌回中](frames/18.png) · [19 画面左前掌抬起](frames/19.png) · [20 画面左前掌接地](frames/20.png) · [21 回中](frames/21.png) · [22 画面右前掌抬起](frames/22.png) · [23 画面右前掌接地](frames/23.png) |

| 原始生成图 | 用途 | 逐图记录 |
| --- | --- | --- |
| [东向母版](e-master.png) | 东向侧姿与西向镜像源 | [实传参考与返回](e-master.png.generation.json) · [提示词](e-master.prompt.txt) |
| [北向母版](n-master.png) | 甲盖、尾巴与后掌及背向步法 | [实传参考与返回](n-master.png.generation.json) · [提示词](n-master.prompt.txt) |
| [南向母版](s-master.png) | 正向奶白龟颊、木令牌与两只前掌 | [实传参考与返回](s-master.png.generation.json) · [提示词](s-master.prompt.txt) |

[原生容器](copper-furnace-tortoise.img)供 `object/cloth/cloth18503_stand.img` 与 `object/cloth/cloth18503_walk.img` 共用。[隔离接入清单](copper-furnace-fixture-v1/manifest.json)与[隔离回执](copper-furnace-fixture-v1/fixture-receipt.json)记录对象包的 2 条替换、3,480 条资源保全，以及预检、幂等和恢复。逐帧播放时长与正式对局目验待确认。

```powershell
python -B assets/creatures/spring-native-copper-furnace-tortoise-role102-v1/prepare.py --check --fixture
```
