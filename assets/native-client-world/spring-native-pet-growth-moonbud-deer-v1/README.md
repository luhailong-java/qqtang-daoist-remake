# 月芽鹿的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25020 的四级登记为 Model 37、七级为 Model 38。两级原创设计取材于项目[香鹿概念卡](../../items/petcards/icons/28031-xiajiaolu-festival-card.png)里的栗色绒斑、浅粉鹿角和蓝布颈结。概念卡提供造型参考，模型级别取自固定宠物配置。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 37 | 茸芽短角、小斑点和蓝布领。低身驻足，四蹄呈两组交替；前后方向保留胸口、背部与尾根辨识。 | [站立](37/stand/contact.png) · [行走](37/walk/contact.png) |
| 七级 Model 38 | 伸长颈部和腿部，展开枝杈状粉玉角，佩戴蓝领和铜铃。踏步时蹄、耳和角尖随动作有不同幅度。 | [站立](38/stand/contact.png) · [行走](38/walk/contact.png) |

四条松散资源共 96 个帧位，保持原生画布、透明像素模式、每帧尺寸、偏移和复帧。读回联系图按原生画框叠放，隔离安装、重复应用及恢复通过。成长触发、召唤和对局播放仍待实机验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-moonbud-deer-v1/prepare.py --check
```
