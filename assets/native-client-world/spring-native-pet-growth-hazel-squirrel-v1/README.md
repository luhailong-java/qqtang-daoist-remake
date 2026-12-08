# 榛栗松鼠的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25047 的四级登记为 Model 75，七级登记为 Model 76。暖栗棕、卷尾及青扣以项目 [栗云帽概念](../../items/hats/cloud-masquerade-g/84-chestnut-cloud-coil-cap.png) 为参考，栗袋的形态取材于 [榛果原画](../../items/food/icons/26010-hazelnut-chocolate.png)。模型和阶段由固定配置给出。

| 阶段 | 四方向造型和动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 75 | 暖棕短足和向后伸的尾巴。四足低身疾步，尾尖随起步和重心压低摆动。 | [站立](75/stand/contact.png) · [行走](75/walk/contact.png) |
| 七级 Model 76 | 蓬卷尾、青绢和栗袋。成长后用双足承重，前掌与栗袋随步幅错开。 | [站立](76/stand/contact.png) · [行走](76/walk/contact.png) |

四条松散 BGRA 资源共 96 个帧位，保留原生画布、帧边界、挂点、镜像和复帧。地影按原生独立位置绘制，足部保持低身或直立的接地节奏。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长及播放节拍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-hazel-squirrel-v1/prepare.py --check
```
