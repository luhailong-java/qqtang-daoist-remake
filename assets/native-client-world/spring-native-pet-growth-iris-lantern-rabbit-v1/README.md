# 紫灯立耳兔的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25055 的四级登记为 Model 91，七级登记为 Model 92。形体参考项目 [璎珞绒兔原画](../../native-client-ui/extra-icons-v1/painted-cells/class-012.png) 的长耳和绒毛，帽沿及纸灯配色参考 [琥花小灵四向原画](../spring-native-pet-growth-amber-blossom-v1/72/stand/contact.png)。

| 阶段 | 四方向造型和动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 91 | 淡紫长耳、短青领与小绒尾。立身蓄步，前爪随落地伸缩。 | [站立](91/stand/contact.png) · [跃步](91/walk/contact.png) |
| 七级 Model 92 | 紫绸额带、叶形灯冠及绢坠。耳尖抬高，移步时耳和绢坠各有摆幅。 | [站立](92/stand/contact.png) · [跃步](92/walk/contact.png) |

四条松散 BGRA 资源共 96 帧。保留源画布、挂点、地影、近地姿态和离地位置、复帧及原生镜像。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长与播放节拍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [独立清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-iris-lantern-rabbit-v1/prepare.py --check
```
