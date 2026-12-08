# 银纹伏虎的四级和七级原生动作

银纹伏虎是《灵葫大作战》新设计的猫形对局灵伴。固定配置将 Pet25051 的四级登记为 Model 83、七级登记为 Model 84。幼体有银灰短毛、额纹和短足；成体长出更宽的肩背和明晰的尾环，额背纹加深，颈间加一枚暖色种子扣。正、东、背面独立作画，西面沿用原生侧向规则。

| 阶段 | 对局动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 83 | 矮身贴地，尾梢轻甩，四足按对角次序交替着地。 | [站立](83/stand/contact.png) · [行走](83/walk/contact.png) |
| 七级 Model 84 | 长肢迈步和肩背随动，长尾不同步甩动。 | [站立](84/stand/contact.png) · [行走](84/walk/contact.png) |

内置 ImageGen 实际传入[青团猫宠物卡原画](../../items/petcards/icons/28037-qingtuan-cat-fortune-card.png)参考银毛、猫耳和眼部光泽，传入[青团猫成体行走图](../spring-native-pet-growth-dumpling-cat-v1/60/walk/contact.png)参考四足对局步态及前后视角。[透明六视图母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

原生四向含 96 个 BGRA 帧位。已核对各足和地影所在窗、帧偏移、透明通道和复帧，隔离安装、重复应用及原始字节恢复均通过。客户端中的召唤、成长切换及动画播放待实机验收。[逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

~~~powershell
python -B assets/native-client-world/spring-native-pet-growth-silver-tabby-v1/prepare.py --check
~~~
