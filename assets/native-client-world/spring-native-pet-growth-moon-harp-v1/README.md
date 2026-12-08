# 月箜乐伶的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25033 的四级登记为 Model 55，七级登记为 Model 56。原创造型取材于项目[月弦使概念卡](../../items/petcards/icons/28045-yuexianshi-musician-card.png)的月形发钗、象牙色衣料和青箜篌。模型编号和阶段来自固定宠物配置。

| 阶段 | 四方向造型和动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 55 | 短襦裙、青腰带和小月钗。双足交替承重，袖口和发梢随步提落。 | [站立](55/stand/contact.png) · [行走](55/walk/contact.png) |
| 七级 Model 56 | 深青长外衫、金坠和手捧箜篌。正侧方向可见箜篌，背向显示长发和衣摆。 | [站立](56/stand/contact.png) · [行走](56/walk/contact.png) |

四条松散 BGRA 资源共 96 个帧位。逐帧保留画布、边界、挂点、复帧和原生镜向；分别定位角色和地面影。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长和播放节拍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-moon-harp-v1/prepare.py --check
```
