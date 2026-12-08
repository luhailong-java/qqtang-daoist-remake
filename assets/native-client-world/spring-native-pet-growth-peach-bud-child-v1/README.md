# 桃芽童的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25018 的四级登记为 Model 35、七级为 Model 36。两级原创设计参考项目[桃芽女童概念卡](../../items/petcards/icons/28029-peach-baby-girl-card.png)的桃花发饰、暖粉衣料和双髻。概念卡提供造型参考，模型级别取自固定宠物配置。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 35 | 桃花小髻、短桃布衣。爬行时掌和膝交替支撑，从背面可见裤片和叶结。 | [停歇](35/stand/contact.png) · [爬行](35/walk/contact.png) |
| 七级 Model 36 | 桃花双髻、分瓣裙和青绢腰结。站立有轻微呼吸，走动时双脚交替、手袖和发绳随步摆动。 | [站立](36/stand/contact.png) · [行走](36/walk/contact.png) |

四条松散资源共 96 个帧位，保持原生画布、透明像素模式、每帧尺寸、偏移和复帧。读回联系图按原生画框叠放，隔离安装、重复应用及恢复通过。成长触发、召唤和对局播放仍待实机验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-peach-bud-child-v1/prepare.py --check
```
