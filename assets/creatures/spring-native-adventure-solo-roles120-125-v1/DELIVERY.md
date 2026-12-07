# 黑龙王国六只怪物的原生站走

六只怪物各有六帧原创待机及东、北、西、南各六帧行走。12 张动作原画共选用 180 个姿势，对应 12 个游戏图形路径及 11 处探险放置。夜鳞螈童和墨壳甲灵保留悬浮步态及源画的独立轻影。两位首领保留原有标记。玄羽鸦童正背向的换脚幅度较小，实机节拍待目验。 [逐帧画窗、脚点和绑定](render-evidence.json) · [安装清单](manifest.json) · [隔离试装回执](fixture-receipt.json)

| 原画与实际生成回执 | 装入用途 | 关卡与原生衣层 |
| --- | --- | --- |
| 夜鳞螈童 [A](30072-a.png) / [回执](30072-a.png.generation.json) · [B](30072-b.png) / [回执](30072-b.png.generation.json) | A 含四向悬浮起步与待机起势，B 含换脚、外鳃摆动和后段待机。 [站姿](30072/stand-contact.png) · [走姿](30072/walk-contact.png) | 1621，3 处，`cloth18601` |
| 墨壳甲灵 [A](30073-a.png) / [回执](30073-a.png.generation.json) · [B](30073-b.png) / [回执](30073-b.png.generation.json) | A 含四向起步与待机起势，B 含换脚和后段待机。 [站姿](30073/stand-contact.png) · [走姿](30073/walk-contact.png) | 1621，3 处，`cloth18602` |
| 玄羽鸦童 [A](30074-a.png) / [回执](30074-a.png.generation.json) · [B](30074-b.png) / [回执](30074-b.png.generation.json) | A 含四向拨步与待机起势，B 含换脚和后段待机。 [站姿](30074/stand-contact.png) · [走姿](30074/walk-contact.png) | 1621，1 处，`cloth18603` |
| 夜灯萤灵 [A](30075-a.png) / [回执](30075-a.png.generation.json) · [B](30075-b.png) / [回执](30075-b.png.generation.json) | A 含四向提灯起步与待机起势，B 含换脚和后段待机。 [站姿](30075/stand-contact.png) · [走姿](30075/walk-contact.png) | 1621，2 处，`cloth18604` |
| 墨棘豪君 [A](30076-a.png) / [回执](30076-a.png.generation.json) · [B](30076-b.png) / [回执](30076-b.png.generation.json) | A 含持木槌起步与待机起势，B 含承重换脚、刺冠回弹和后段待机。 [站姿](30076/stand-contact.png) · [走姿](30076/walk-contact.png) | 1620，1 处首领，`cloth18605` |
| 墨绢蝎王 [A](30077-a.png) / [回执](30077-a.png.generation.json) · [B](30077-b.png) / [回执](30077-b.png.generation.json) | A 含迈步与待机起势，B 含短足承重换脚、螯部前探与后段待机。 [站姿](30077/stand-contact.png) · [走姿](30077/walk-contact.png) | 1622，1 处首领，`cloth18606` |

A 图均实际传入同名项目角色主图和已绘动作风格参考。B 图均实际传入对应 A 图和同一动作风格参考。逐图回执记录了准确路径、哈希、提示与原始输出。原生 DIMG 保留固定源包的 12 组画窗、帧偏移、像素模式和方向数。隔离试装包括解码读回、再次装配和逐字节恢复。

```powershell
python -B assets/creatures/spring-native-adventure-solo-roles120-125-v1/prepare.py --fixture --check
```
