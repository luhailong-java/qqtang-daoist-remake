# 苇鼓蛙灵的四级和七级原生动作

苇鼓蛙灵是《灵葫大作战》新设计的对局灵伴。固定配置将 Pet25911 的四级登记为 Model 121、七级登记为 Model 122。幼体有圆蛙眼、淡色咽部和短蹼脚，披一圈苇青护领。成体的胸腿更长，背一束芦苇，系一只藤编小鼓。正面、东面和背面分别作画，西面按原生方向规则生成。

| 阶段 | 对局动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 121 | 原地重心微移，双蹼交替屈伸。 | [待机](121/stand/contact.png) · [行走](121/walk/contact.png) |
| 七级 Model 122 | 左右蹼脚分相落地，前臂和背负苇束随步态摆动。 | [待机](122/stand/contact.png) · [行走](122/walk/contact.png) |

内置 ImageGen 实际传入[铃冠蛙四向原画](../../creatures/spring-native-bell-crown-frog-role104-v1/native-contact.png)参考蛙类眼形和青玉皮肤，传入[蟾灵四向原画](../../creatures/spring-native-moth-and-toad-shared-role75-111-v1/30063/native-contact.png)参考前后视转身、蹼脚和接地方式。[透明六视图母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

原生四向含 96 个 BGRA 帧位。已核对尺寸、帧偏移、复帧和透明通道，并完成隔离安装、重复应用和原始字节恢复。客户端中的召唤、成长切换和行走动画待实机验收。[配置和逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

~~~powershell
python -B assets/native-client-world/spring-native-pet-growth-reed-frog-v1/prepare.py --check
~~~
