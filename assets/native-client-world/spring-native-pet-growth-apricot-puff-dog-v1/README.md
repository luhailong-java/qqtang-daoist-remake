# 杏云绒犬的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25053 的四级登记为 Model 87、七级登记为 Model 88。原创形体取材于项目 [杏团幼犬的四向脚步](../spring-native-catalog-pets-junior-second-v1/17/walk/contact.png) 和 [金铃犬概念卡](../../items/petcards/icons/28036-golden-dog-fortune-card.png) 的杏绒与金饰。

| 阶段 | 四方向造型和动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 87 | 淡杏幼绒、小圆尾、软垂耳和短腿。四爪按对角组收放。 | [站立](87/stand/contact.png) · [行走](87/walk/contact.png) |
| 七级 Model 88 | 杏红卷毛、长鼻廓、颈铃和靴口绒团。前后腿步幅拉开，垂耳与尾球随步摆动。 | [站立](88/stand/contact.png) · [行走](88/walk/contact.png) |

四条松散 BGRA 资源共 96 帧，保留源画布、帧边界、挂点、地影、复帧和原生镜像。隔离安装、重复应用及逐字节恢复通过。实机召唤、成长与播放节拍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [独立清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-apricot-puff-dog-v1/prepare.py --check
```
