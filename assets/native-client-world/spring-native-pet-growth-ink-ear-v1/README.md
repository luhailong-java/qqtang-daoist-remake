# 墨砂耳灵的四级和七级原生动作

墨砂耳灵是《灵葫大作战》新设计的对局灵伴。固定配置将 Pet25908 的四级登记为 Model 115、七级登记为 Model 116。四级是矮胖的墨陶精灵，带短耳和贴身琥珀珠。七级长出支撑更高的细长臂足，双色泥坯之间添铜线，日光玉盘嵌入下腹。正、东、背面分别作画，西面沿用原生侧向规则。

| 阶段 | 对局动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 115 | 短足轮换落地，墨陶耳随头颈轻摆。 | [站立](115/stand/contact.png) · [行走](115/walk/contact.png) |
| 七级 Model 116 | 足踝抬落、长臂对摆，耳尖与头颈保留各自节拍。 | [站立](116/stand/contact.png) · [行走](116/walk/contact.png) |

内置 ImageGen 实际传入[玉夜蝠宠物卡原画](../../items/petcards/icons/28046-jade-night-bat-card.png)参考耳形和暖色反光，传入[药罐小灵原生动作图](../../creatures/spring-native-jar-cloth-motion-v1/native-contact.png)参考陶制四肢和略俯视的对局视角。[透明六视图母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

原生四向含 96 个 BGRA 帧位。尺寸、帧偏移、复帧、透明通道和低透明地影已逐帧回读，隔离安装、重复应用和原始字节恢复均通过。客户端中的召唤、成长切换及动画播放待实机验收。[逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

~~~powershell
python -B assets/native-client-world/spring-native-pet-growth-ink-ear-v1/prepare.py --check
~~~
