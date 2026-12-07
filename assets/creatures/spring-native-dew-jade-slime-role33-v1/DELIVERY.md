# 露玉水团

探险地图 `1601` 中的普通怪物 `NPC30036` 独占 `Role33`。水滴发卷、玉色泪眼、金钮和雪松小桶沿用项目的[原创身份图](../../maps/exploration/creatures/30036-master-v1.png)。

## 原生动画

先看[原生尺寸接触表](native-contact.png)。这里展示的是从各个最终 DIMG 回解的帧，并保留帧在原生 100×100 画布的位置。

| 动作 | 本地成品 | 帧位和顺序 |
| --- | --- | --- |
| 站立 | [四向 PNG](frames/stand) · [原生站立](native/cloth13301_stand.img) | 4 帧，右、背、左、正各 1 帧 |
| 步行 | [四向 PNG](frames/walk) · [原生步行](native/cloth13301_walk.img) | 24 帧，右、背、左、正各 6 帧，每组为经过、第一脚抬起、第一脚跨越、换重心、另一只脚抬起、另一只脚跨越 |
| 出生 | [水团凝形 PNG](frames/birth) · [原生出生](native/cloth13301_birth.img) | 8 帧，落下的露珠凝为水团，带起一圈水纹后回到站姿 |
| 破泡 | [破泡 PNG](frames/die) · [原生死亡](native/cloth13301_die.img) | 10 帧，原位受击闪换 5 帧，随后入泡、收拢、破成水花、散珠，最后仅余一点水光 |

朝左和朝右的跨步各有独立补绘，逐帧可见抬脚和承重脚交换。后向完整隐藏五官，正向保留居中的视线。泡团和露珠采用原生纵向窗口，受击闪换和末端消散沿用每帧原有 A5 像素预算。

## 本轮生成图与实际输入

| 生成原图 | 用途与实际提交的参考 |
| --- | --- |
| [四向动作图](movement-master.png) · [提示](movement-prompt.txt) · [回执](movement-master.png.generation.json) | 四向站姿、第一组承重和前后反向承重。输入[露玉水团](../../maps/exploration/creatures/30036-master-v1.png)与[玉印方灵动作板](../spring-native-jade-seal-role30-v1/movement-master.png) |
| [出生与破泡](effects-master.png) · [提示](effects-prompt.txt) · [回执](effects-master.png.generation.json) | 凝形、水环、稳定、受击和泡中收拢。输入[露玉水团](../../maps/exploration/creatures/30036-master-v1.png)与[铃童原画](../spring-native-bell-child-role103-v1/master.png) |
| [侧向反脚动作](opposite-master.png) · [提示](opposite-prompt.txt) · [回执](opposite-master.png.generation.json) | 采用右半格的向左反脚姿势。输入[露玉水团](../../maps/exploration/creatures/30036-master-v1.png)与[四向动作图](movement-master.png) |
| [右向反脚动作](right-opposite-master.png) · [提示](right-opposite-prompt.txt) · [回执](right-opposite-master.png.generation.json) | 向右的反脚姿势。输入[露玉水团](../../maps/exploration/creatures/30036-master-v1.png)与[四向动作图](movement-master.png) |
| [破泡末段露珠](last-drops-master.png) · [提示](last-drops-prompt.txt) · [回执](last-drops-master.png.generation.json) | 水花拉开、分离的露珠及最后水光。输入[露玉水团](../../maps/exploration/creatures/30036-master-v1.png)与[出生与破泡](effects-master.png) |

每个回执附有实际参考路径和 SHA-256。宿主内置工具未披露实际使用的模型和画质。

## 验证

[资源清单](manifest.json)包含 46 帧 PNG 及 4 个原生 DIMG 文件的逐图路径与哈希。[逐帧证据](render-evidence.json)记录每帧取图格、轮廓坐标、原生偏移与 A5 覆盖。所有帧位保持原生 DIMG v65536 的头和记录、尺寸、偏移、RGB565/A5 以及透明度直方图。

[固定底包清单](dew-jade-role33-fixture-v1/manifest.json)和[安装回执](dew-jade-role33-fixture-v1/fixture-receipt.json)记录隔离环境预检、安装后逐项回读、再次安装与逐字节恢复。替换四个内置资源，同时确认另外 3,478 项及夹具的 Client.exe 完整。

```powershell
python -B assets/creatures/spring-native-dew-jade-slime-role33-v1/prepare.py --fixture --check
```

地图与角色配置在原生包中固定。出生文件同层存在，仍需在固定客户端观察是否触发。当前固定证据只验证资源顺序与原生帧位，实际帧间隔需要实机测量。
