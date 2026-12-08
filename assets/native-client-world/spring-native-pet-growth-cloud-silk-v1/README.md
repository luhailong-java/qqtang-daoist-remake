# 流霞绫灵的四级和七级原生动作

流霞绫灵是《灵葫大作战》新设计的对局灵伴。固定配置将 Pet25049 的四级登记为 Model 79、七级登记为 Model 80。四级以短绫、交领和铜色发结为辨识特征。七级发展出双层衣袖、斜披衣绫和更长的衣裾，两侧绫端各自摆动。正、东、背面独立作画，西面沿用原生侧向规则。

| 阶段 | 对局动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 79 | 收脚悬浮，漂移时短绫和衣下摆相继回弹。 | [悬停](79/stand/contact.png) · [漂移](79/walk/contact.png) |
| 七级 Model 80 | 斜披长绫随行进摆动，绫端和下摆保留不同节拍。 | [悬停](80/stand/contact.png) · [漂移](80/walk/contact.png) |

内置 ImageGen 实际传入[莲医人物原画](../../characters/runtime/lotus-healer.png)参考传统绸衣、温暖肤色和笔触，传入[仙灵光絮原画](../../items/footprints/icons/2567-fairy-wisps.png)参考浅杏、紫灰和青绿之间的色彩衔接及流线。[透明六视图母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

原生四向含 96 个 BGRA 帧位。已核对可见窗、主体与悬空地影、帧偏移、透明通道和复帧，隔离安装、重复应用和原始字节恢复均通过。客户端中的召唤、成长切换及动画播放待实机验收。[逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

~~~powershell
python -B assets/native-client-world/spring-native-pet-growth-cloud-silk-v1/prepare.py --check
~~~
