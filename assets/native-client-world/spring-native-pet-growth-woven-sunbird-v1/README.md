# 织彩灵雀的两级原生动作

织彩灵雀是《灵葫大作战》新设计的原创飞行灵伴。固定 `config/PetCfg.ini` 将 Pet25041 的四级登记为 Model 63、七级登记为 Model 64。从雏鸟三尾翎长到成体五尾翎与双展翼，保持原生飞行高度、体形窗口和地面影子。

| 阶段 | 原创动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 63 | 杏绒、三尾翎和青边短翼，保留短幅快拍和悬停起伏。 | [悬停](63/stand/contact.png) · [飞行](63/walk/contact.png) |
| 七级 Model 64 | 包金长羽、宽幅分层主翼和彩色尾束。主翼、尾翎和收足分开动作。 | [悬停](64/stand/contact.png) · [飞行](64/walk/contact.png) |

实看的项目参考为[赤焰凤翼开合原画](../../items/wing-adornments/world-147/phoenix-v2.png)的主翼张合、朱金羽和层叠次序，以及[素翎青尖原画](../spring-native-crane-orchid-wings-v1/crane-open-master.png)的羽脊、亮面与青尖配色。

四条松散 BGRA 资源共 96 个原生帧位，每帧分别核对飞行身体和地面投影。隔离安装、重复应用及逐字节还原通过。召唤、成长、飞行节拍和对局叠放待实机验收。 [阶段登记与逐帧证据](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离试装](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-woven-sunbird-v1/prepare.py --check
```
