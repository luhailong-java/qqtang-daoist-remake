# 霜斑林狸的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25051 的四级登记为 Model 83，七级登记为 Model 84。原创形体和四向重心参考项目 [苔林狸原画](../../creatures/spring-native-moss-civet-role128-v1/30082-move.png)，浅灰眉纹和玉绿眼色取材于 [青团猫概念卡](../../items/petcards/icons/28037-qingtuan-cat-fortune-card.png)。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 83 | 短粉耳、低身和软灰尾。小步支撑，前后肢交替着地。 | [站立](83/stand/contact.png) · [行走](83/walk/contact.png) |
| 七级 Model 84 | 尖耳长簇、长环尾、霜纹背线和青铜颈铃。前后腿步幅扩大，环尾逐相回摆。 | [站立](84/stand/contact.png) · [行走](84/walk/contact.png) |

四条松散 BGRA 资源共 96 帧。保留固定源的帧尺寸、偏移、地影位置、复帧与原生镜像。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长与播放节拍待验收。 [原画与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [独立清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-frost-civet-v1/prepare.py --check
```
