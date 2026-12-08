# 春节短衫与球衣的世界动作

12 套穿戴图使用各自的项目原创库存原画，保留袍襟、袖口和配色。侧向按原生衣窗收窄，镜像沿用原配对，背面用同衣画稿的布纹减弱胸前徽样。实际原图、背面再配准和四向预览按物品写入 [逐款原画和相位](render-evidence.json)。

24 条路径保留原生的帧窗、层深、偏移和复帧关系。已按关羽的衣身逐向看过合成效果，隔离副本通过装配、重复应用和逐字节恢复。4 款目前的画稿无法重建原生轮廓，保留在逐款证据的待处理列表。实时换装和节拍待实机验收。 [装配清单](manifest.json) · [隔离试装](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-jerseys-motion-v1/prepare.py --check --fixture
```
