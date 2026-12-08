# 青团绒猫的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25035 的四级登记为 Model 59、七级登记为 Model 60。两级原创造型以项目 [青团猫概念卡](../../items/petcards/icons/28027-qingtuan-cat-three-talent-card.png) 的浅底灰纹、粉耳和青玉坠为参考。道具卡提供造型参考，模型和阶段由固定宠物配置登记。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 59 | 短尾、灰纹和露珠般的睡泡。团身停歇，移步时短爪轮替，尾尖和耳沿随动作变化。 | [停歇](59/stand/contact.png) · [移步](59/walk/contact.png) |
| 七级 Model 60 | 更宽的侧身轮廓、弯曲长尾和叶形玉铃。伸身时前爪先迈，收身时脚掌靠近腹侧。 | [停歇](60/stand/contact.png) · [移步](60/walk/contact.png) |

四条松散 BGRA 资源共 96 个帧位。保留原生画布、帧边界、偏移、复帧及原生镜像。睡泡使用单独源窗口，猫身随步态独立伸缩。Model 59 保留源地影，Model 60 沿用无地影的源轨。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长和播放节拍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-dumpling-cat-v1/prepare.py --check
```
