# 玉潮鲲的四级和七级原生动作

《逍遥游》中的鲲启发了这套原创宠物。四级幼体有青釉鱼身、银杏形小鳍和一枚黄铜珠。七级体形更长，鳍缘带有浅金云纹，额心增加珊瑚珠。浮游时胸鳍和尾鳍按不同拍点摆动。四个方向分别保留原生挂点、悬浮高度、地影和游动水珠的位置。

| 阶段 | 站立 | 行走 |
| --- | --- | --- |
| 四级 Model 107 | [四向逐帧读回](107/stand/contact.png) | [四向逐帧读回](107/walk/contact.png) |
| 七级 Model 108 | [四向逐帧读回](108/stand/contact.png) | [四向逐帧读回](108/walk/contact.png) |

内置 ImageGen 实际传入两张项目原画。[潮玉蟹动作参考水族质感、视角和对局尺寸](../spring-native-pet-growth-tide-shell-crab-v1/54/walk/contact.png) · [翡翠祥龙参考青釉、金边和云纹](../../items/entry-effects/world-1658/1658-auspicious-jade-dragon.png) · [透明母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

原生 Pet25904 共登记四条 BGRA 站走和 96 个帧位。107 和 108 的完整 IMG 依次对应朱绶灵狐 Model 111 与 112 的等偏移尾段。四条路径分别拼合该动作的固定原创后段，并逐条验证全长、帧头、尾段和固定哈希。安装时先装入已冻结的[朱绶灵狐](../spring-native-pet-growth-vermilion-fox-v1/overlay/manifest.json)。隔离安装、重复应用和字节恢复已验证。实机召唤与成长切换待验收。[逐帧和尾段记录](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-glazed-tide-kun-v1/prepare.py --check
```
