# 云绒羊驼的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25028 的四级登记为 Model 43、七级为 Model 44。两级原创设计取材于项目[云羊驼概念卡](../../items/petcards/icons/28040-cloud-alpaca-card.png)里的米白卷毛、青绢领和金铃。概念卡提供造型参考，模型级别取自固定宠物配置。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 43 | 小团绒、短颈和细领铃，四蹄轻跳。 | [站立](43/stand/contact.png) · [行走](43/walk/contact.png) |
| 七级 Model 44 | 绒身、长颈、玉额饰和长襟青绢。抬身时四蹄收展，软耳和领铃随节拍摆动。 | [站立](44/stand/contact.png) · [行走](44/walk/contact.png) |

四条松散资源共 96 个帧位。原生帧中的实色身体和半透明地影分别定位，按各自窗口重新绘制。跳步时身体离开影子，影子继续落在原地面位置。画布、像素模式、帧尺寸、偏移和复帧均按固定源保留。隔离安装、重复应用和恢复均通过。成长触发、召唤与实际播放待实机验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-cloud-alpaca-v1/prepare.py --check
```
