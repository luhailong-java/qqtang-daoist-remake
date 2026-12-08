# 夜曜石灵的四级和七级原生动作

夜曜石灵是《灵葫大作战》新设计的对局灵伴。固定配置将 Pet25903 的四级登记为 Model 105、七级登记为 Model 106。幼体的靛紫石身刻有一弯琥珀月，额间嵌着小块天青玉。成体长出与石身铰接的双侧玉质鳍片，正背增刻黄铜星盘。正面、东面和背面分别作画，西面按原生方向规则生成。

| 阶段 | 对局动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 105 | 石身轻摆，小鳍开合贴近地面漂移。 | [静态漂浮](105/stand/contact.png) · [移动](105/walk/contact.png) |
| 七级 Model 106 | 石身偏转，两侧玉鳍错相展开和折合。 | [静态漂浮](106/stand/contact.png) · [移动](106/walk/contact.png) |

内置 ImageGen 实际传入[紫根石地图原画](../../maps/spring-festival-violet-rootstone-v1/master-v1.png)参考哑光石纹与金线镶嵌，传入[星葫飞行舱原画](../../items/surroundings/icons/3905-star-gourd-flight-pod.png)参考星相配色、暖金和青玉工艺。[透明六视图母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

原生四向含 96 个 BGRA 帧位。已核对尺寸、帧偏移、复帧、透明通道和主体下方的低透明地影，并完成隔离安装、重复应用和原始字节恢复。客户端中的召唤、成长切换和漂移动画待实机验收。[配置和逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

~~~powershell
python -B assets/native-client-world/spring-native-pet-growth-nightstone-v1/prepare.py --check
~~~
