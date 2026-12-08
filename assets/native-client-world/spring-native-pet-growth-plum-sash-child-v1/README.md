# 梅绶喜童的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25050 的四级登记为 Model 81，七级登记为 Model 82。两级原创造型参考项目 [朱砂童概念卡](../../items/petcards/icons/28043-red-ink-child-card.png) 的暖红发和青色腰绶，以及 [春日梅花](../../ui/spring-festival-v1/ornaments/plum-blossom.png) 的花瓣与花蕊。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 81 | 低发髻、梅花簪和窄绶带。两脚独立收放，小袖跟随掌摆。 | [站立](81/stand/contact.png) · [行走](81/walk/contact.png) |
| 七级 Model 82 | 高梅冠、宽袖长摆和梅枝仪饰。正侧面可见手持梅枝，背面显示梅纹及青绶。 | [站立](82/stand/contact.png) · [行走](82/walk/contact.png) |

四条松散 BGRA 资源共 96 帧，保留固定源的帧尺寸、偏移、复帧与原生镜像，按原位绘制独立地影。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长与播放节拍待验收。 [原画与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [独立清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-plum-sash-child-v1/prepare.py --check
```
