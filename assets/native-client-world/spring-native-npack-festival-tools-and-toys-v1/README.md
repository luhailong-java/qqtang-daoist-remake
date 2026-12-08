# 节庆道具背饰

内置 ImageGen 使用下列同号库房原画创作一张透明母图，东、北、南三向独立绘制。西向按原生帧复用关系镜像。筒身和杖杆保留稳定的挂点，蒸汽与玉斧的缘光作为独立视觉层随帧显隐。

| 物品 | 实际传入的库存原画 | 透明母图与用途 | 原生佩戴逐帧图 |
| --- | --- | --- | --- |
| 2521 桃木蒸汽筒 | [class-111.png](../../native-client-ui/npack-extra-v1/painted-cells/class-111.png) | [母图第一行](atlas-a.png)，朱木、黄铜箍、青玉挂坠 | [站立](2521/stand-contact.png) · [行走](2521/walk-contact.png) |
| 2647 青玉双月斧 | [class-121.png](../../native-client-ui/npack-extra-v1/painted-cells/class-121.png) | [母图第二行](atlas-a.png)，月牙玉刃、金云扣、朱穗 | [站立](2647/stand-contact.png) · [行走](2647/walk-contact.png) |
| 3829 桃纹齿耙 | [class-143.png](../../native-client-ui/npack-extra-v1/painted-cells/class-143.png) | [母图第三行](atlas-a.png)，桃金耙首和靛蓝细杆，保留生成留档 | 9898 联合回读已覆盖此物品的原生站走 |
| 3939 如意铜车炮 | [class-149.png](../../native-client-ui/npack-extra-v1/painted-cells/class-149.png) | [母图第四行](atlas-a.png)，节庆玩具、铜云纹和木轮 | [站立](3939/stand-contact.png) · [行走](3939/walk-contact.png) |

[生成时的真实参考路径、原提示与母图散列](atlas-a.generation.json)

2521、2647、3939 沿用原生 100×100 画布与 RGB565，每件四向站立和行走各二十四帧。角色实际佩戴与客户端步态节拍待走查。

[角色四向总览](preview/01.png) · [安装清单](manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

在仓库根目录用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-npack-festival-tools-and-toys-v1/prepare.py --check --fixture
```
