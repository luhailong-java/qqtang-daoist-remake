# 岁囊灯使的四级和七级原生动作

岁囊灯使是《灵葫大作战》新设计的对局灵伴。固定配置将 Pet25909 的四级登记为 Model 117、七级登记为 Model 118。幼年灯使身穿短枣色袄，随身系小橘囊。成年的朱红夹衣更长，背带承住绣灯纹的锦囊，沉重的囊袋随脚步回摆。正、东、背面分别作画，西面沿用原生侧向规则。

| 阶段 | 对局动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 117 | 四向驻立，行走时手袖、双足和小橘囊交替起落。 | [站立](117/stand/contact.png) · [行走](117/walk/contact.png) |
| 七级 Model 118 | 四向驻立，行走时长袖随身体摆动，腰侧大囊略滞后下坠。 | [站立](118/stand/contact.png) · [行走](118/walk/contact.png) |

内置 ImageGen 实际传入[莲童对局行走图](../spring-native-pet-growth-lotus-toddler-v1/34/walk/contact.png)参考 Q 版步态、角度和服装下摆，传入[冒险锦囊母稿](../spring-native-adventure-award-sack-v1/master.png)参考暖绸、金线、玉扣和缀物重量。[透明六视图母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

原生四向含 96 个 BGRA 帧位。每级站立保留 4 个独立姿态和 20 个方向内重复帧位，行走各有 24 个独立帧。已核对帧间关系、偏移、透明通道和低透明地影，隔离安装、重复应用及原始字节恢复均通过。客户端中的召唤、成长切换及动画播放待实机验收。[逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

~~~powershell
python -B assets/native-client-world/spring-native-pet-growth-festival-courier-v1/prepare.py --check
~~~
