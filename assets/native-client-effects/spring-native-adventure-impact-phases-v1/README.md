# 探险冲击与状态光效

两张透明母图把十二个效果画成起手、亮峰和余光三个阶段。入包时重用原生帧槽和偏移，保留每帧的透明度分布与可见范围。实际调用的效果配方、轨编号和关键时刻从固定源包逐条读回。

| 原生图 | 画面用途 | 装配首尾 |
| --- | --- | --- |
| `magic0047.img` | 蓄力时玉色竖风与金星上卷 | [起手](frames/0047/00.png) · [余光](frames/0047/20.png) |
| `magic0049.img` | 蓄力、组合技的米金气珠向外分散 | [起手](frames/0049/00.png) · [余光](frames/0049/03.png) |
| `magic0074.img` | 冰冲击波及陷阱卷出碎冰 | [起手](frames/0074/00.png) · [亮峰](frames/0074/06.png) · [余光](frames/0074/12.png) |
| `magic0075.img` | 火焰冲击波卷起短促朱红云焰 | [起手](frames/0075/00.png) · [亮峰](frames/0075/04.png) · [余光](frames/0075/07.png) |
| `magic0078.img` | 持续失血时朱色灵露重复浮起 | [起手](frames/0078/00.png) · [余光](frames/0078/10.png) |
| `magic0080.img` | 晕厥时三只金色云雀与光点盘旋 | [起手](frames/0080/00.png) · [余光](frames/0080/07.png) |
| `magic0081.img` | 减速陷阱的低位霜玉印 | [常驻](frames/0081/00.png) |
| `magic0094.img` | 冰系组合技的冰片拖光 | [起手](frames/0094/00.png) · [余光](frames/0094/03.png) |
| `magic0095.img` | 旋转剑气的浅玉回环 | [起手](frames/0095/00.png) · [亮峰](frames/0095/04.png) · [余光](frames/0095/07.png) |
| `magic0130.img` | 火焰陷阱的贴地云焰和散落火星 | [起手](frames/0130/00.png) · [余光](frames/0130/15.png) |
| `magic0134.img` | 力量图腾的金边玉印 | [常驻](frames/0134/00.png) |
| `magic0185.img` | 紫璃花命中时的紫雾和散花 | [起手](frames/0185/00.png) · [余光](frames/0185/12.png) |

| 实际传入的项目原画 | 用途和生成结果 |
| --- | --- |
| [元素图腾母图](../spring-native-elemental-totem-casts-v1/totem-master.png) | 约定两张新图中的冰、火与电色，以及透明阶段关系。 [第一张母图](atlas-a.png) · [第二张母图](atlas-b.png) |
| [气拳母图](../spring-native-qi-and-scythe-v1/fist-master.png) | 第一张的气旋轮廓、芽状卷云与玉色高光。 [生成记录](atlas-a.png.generation.json) |
| [冰系预警](../spring-native-combat-warnings-v1/frost.png) | 两张中冰霜、碎晶与冰系轮廓的冷色参考。 [第一张记录](atlas-a.png.generation.json) · [第二张记录](atlas-b.png.generation.json) |
| [火系预警](../spring-native-combat-warnings-v1/fire.png) | 第一张冲击波的朱红色、火种与暖金光。 [生成记录](atlas-a.png.generation.json) |
| [爆竹绕身母图](../spring-native-firecracker-surround-aura-v1/orbit-master.png) | 第二张火陷阱的余烬、金点和暖色轮廓。 [生成记录](atlas-b.png.generation.json) |
| [死镰母图](../spring-native-qi-and-scythe-v1/scythe-master.png) | 第二张剑气及冰拖光的弧线和冷暖层次。 [生成记录](atlas-b.png.generation.json) |

十二条包内图形共 108 帧，已经按原生像素格式解码和目检。固定源包副本完成预检、安装、重复应用和还原。 [原生预览](native-review.png) · [效果的实际消费者](consumer-routes.json) · [逐帧坐标](art-evidence.json) · [隔离回执](fixture-receipt.json)
