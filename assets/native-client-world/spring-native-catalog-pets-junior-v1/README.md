# 六款灵伴的四级成长形态

固定源包的 `config/PetCfg.ini` 对同一个宠物类型分别登记四级和七级模型。此次保留四级原有站走帧位，依据项目已完成的七级原画绘制六套幼年外形。固定档案、宠物配置及原画哈希可在美术证据中复核。

| 四级与七级模型 | 固定配置中的共同宠物类型 | 新形态与项目参考 | 原生回读 |
| --- | --- | --- | --- |
| 1 桃绒团仔 / 2 桃绒灵伴 | 25001、25002、25003、25004 | 更宽的绒胸、短圆耳、软叶扣和抱爪跃步。[七级原画](../../native-client-ui/extra-icons-v1/painted-cells/class-018.png) | [站立](1/stand/contact.png) · [行走](1/walk/contact.png) |
| 3 金团幼伴 / 4 金绒灵伴 | 25036、25037、25038、25039 | 褐绒小耳、软兜带和短腰扣，跃步时交替收脚。[七级原画](../../native-client-ui/extra-icons-v1/painted-cells/class-023.png) | [站立](3/stand/contact.png) · [行走](3/walk/contact.png) |
| 5 墨绒小灵 / 6 墨绒灵使 | 25071、25072、25073、25079、25096 | 单绒冠、卷尾和青豆扣，使用独立的宽眼和浮行爪势。[七级原画](../../native-client-ui/extra-icons-v1/painted-cells/class-024.png) | [站立](5/stand/contact.png) · [行走](5/walk/contact.png) |
| 7 桃香小猪 / 8 桃绒灵猪 | 25106、25107、25114 | 荷叶背扣、个别折耳和分开的四蹄，走路时轮流承重。[七级原画](../../native-client-ui/extra-icons-v1/painted-cells/class-027.png) | [站立](7/stand/contact.png) · [行走](7/walk/contact.png) |
| 9 赤烛星芽 / 10 赤烛灵焰 | 25005 | 浅口赤盏、单根引火芯和两侧短火舌。[七级原画](../../native-client-ui/extra-icons-v1/painted-cells/class-010.png) | [站立](9/stand/contact.png) · [行走](9/walk/contact.png) |
| 11 金沙灯芽 / 12 金烛灵焰 | 25006 | 金色灯种、双尖火芽、下方垂束和小圆星，两个火尖分别偏摆。[七级原画](../../native-client-ui/extra-icons-v1/painted-cells/class-013.png) | [站立](11/stand/contact.png) · [行走](11/walk/contact.png) |

12 条松散原生资源共 272 帧位。1 和 3 的站姿各 16 帧，其余每条 24 帧。逐帧核对四向索引、画布、复帧、原生窗口、偏移、像素模式和透明度。隔离安装、重复应用和还原均通过。实际召唤、成长切换、“站走”触发和地图播放节拍待实机验收。 [固定配置和逐帧证据](overlay/art-evidence.json) · [源契约](overlay/source-contract.json) · [安装清单](junior-pets-loose-transaction-v1/manifest.json) · [隔离回执](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-pets-junior-v1/prepare.py --check
```
