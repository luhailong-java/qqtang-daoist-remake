# 潮玉蟹的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25032 的四级登记为 Model 53、七级为 Model 54。两级原创设计以项目[潮钳小将原稿](../../creatures/spring-native-crab-fish-role144-v1/30097-idle.png)和[四向走姿](../../creatures/spring-native-crab-fish-role144-v1/162/walk-contact.png)为造型依据，绘制新的钳、甲壳和横行脚序。

| 阶段 | 造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 53 | 双短钳、小眼柄与低矮青玉甲壳。 | [站立](53/stand/contact.png) · [横行](53/walk/contact.png) |
| 七级 Model 54 | 加长的骨白钳片和青甲护壳，双钳开合随脚步错开。 | [站立](54/stand/contact.png) · [横行](54/walk/contact.png) |

站姿画面按右侧、背面、左侧、正面排列。行走保留固定源的正面横移、左侧、镜向正面横移和右侧。壳身和地影各自使用原生窗。四条松散 BGRA 资源共 96 个帧位，逐帧保留尺寸、偏移、复帧及原生镜像。隔离安装、重复应用和逐字节恢复通过。实际召唤、成长和播放节拍待实机验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-tide-shell-crab-v1/prepare.py --check
```
