# 青瓷芽灵的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25056 的四级登记为 Model 93，七级登记为 Model 94。两级原创造型取材于项目 [茶雾灵的圆瓷身](../spring-native-pet-growth-tea-mist-v1/27/walk/contact.png) 和 [松灯灵树的青叶与灯饰](../spring-native-pet-growth-pine-lantern-v1/master.png)。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 93 | 奶瓷身、双芽和短足。踏步时掌、脚尖和双叶在不同相位移动。 | [站立](93/stand/contact.png) · [行走](93/walk/contact.png) |
| 七级 Model 94 | 青瓷长耳、叶绶和随步摆动的琥珀籽囊。正侧背分别绘制带扣与籽囊的叠放关系。 | [站立](94/stand/contact.png) · [行走](94/walk/contact.png) |

四条松散 BGRA 资源共 96 帧。源中两类地影分别定位，保留帧边界、挂点、原生镜像及复帧。隔离安装、重复应用及逐字节恢复通过。实机召唤、成长与节拍仍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [独立清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-celadon-seed-creature-v1/prepare.py --check
```
