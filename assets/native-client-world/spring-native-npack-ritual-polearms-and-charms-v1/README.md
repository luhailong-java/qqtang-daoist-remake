# 节庆兵器与法杖背饰

内置 ImageGen 根据项目库房的同号原画绘制东、北、南三向。西向采用东向镜像，逐帧保留原生资源的转向、挂点和复帧关系。星花紫玉法杖按两套独立的原生画窗制作站立和行走。

| 物品 | 生成时实际传入的库存原画 | 透明母图与用途 | 佩戴逐帧图 |
| --- | --- | --- | --- |
| 198 赤焰曲刃 | [class-008.png](../../native-client-ui/npack-extra-v1/painted-cells/class-008.png) | [母图 A 第一行](atlas-a.png)，金护手、赤珠和火纹刀刃 | [站立](198/stand-contact.png) · [行走](198/walk-contact.png) |
| 459 盘木银口号角 | [class-022.png](../../native-client-ui/npack-extra-v1/painted-cells/class-022.png) | [母图 A 第二行](atlas-a.png)，胡桃木弯握、银口、红结 | [站立](459/stand-contact.png) · [行走](459/walk-contact.png) |
| 2285 金桂弯镰 | [class-100.png](../../native-client-ui/npack-extra-v1/painted-cells/class-100.png) | [母图 A 第三行](atlas-a.png)，桂花簇、月刃、深玉长柄 | [站立](2285/stand-contact.png) · [行走](2285/walk-contact.png) |
| 2383 碧刃长钩 | [class-108.png](../../native-client-ui/npack-extra-v1/painted-cells/class-108.png) | [母图 A 第四行](atlas-a.png)，玉钩、金饰和流苏 | [站立](2383/stand-contact.png) · [行走](2383/walk-contact.png) |
| 2527 金叉戟 | [class-116.png](../../native-client-ui/npack-extra-v1/painted-cells/class-116.png) | [母图 B 第一行](atlas-b.png)，金叉、绿珏和绦穗 | [站立](2527/stand-contact.png) · [行走](2527/walk-contact.png) |
| 3774 银针礼剑 | [class-139.png](../../native-client-ui/npack-extra-v1/painted-cells/class-139.png) | [母图 B 第二行](atlas-b.png)，细剑银锋、雕金钟形护手 | [站立](3774/stand-contact.png) · [行走](3774/walk-contact.png) |
| 3998 镂金玉眼戟 | [class-155.png](../../native-client-ui/npack-extra-v1/painted-cells/class-155.png) | [母图 B 第三行](atlas-b.png)，金色双钩、玉眼、朱柄 | [站立](3998/stand-contact.png) · [行走](3998/walk-contact.png) |
| 4702 星花紫玉法杖 | [class-184.png](../../native-client-ui/npack-extra-v1/painted-cells/class-184.png) | [母图 B 第四行](atlas-b.png)，紫玉星瓣、金镶杖芯和玉柄 | [站立](4702/stand-contact.png) · [行走](4702/walk-contact.png) |

[母图 A 生成记录与原提示词](atlas-a.generation.json) · [母图 B 生成记录与原提示词](atlas-b.generation.json)

八件合计 16 条原生路径和 364 个帧位。4702 沿用 BGRA，站立四帧、行走二十四帧。其余七件沿用 RGB565 和各自的站走帧表。隔离应用、重复应用、逐字节回读与还原通过，关羽和赵云的面部遮挡逐帧比较了 2820 次。角色实际佩戴与客户端步态节拍待走查。

[角色四向总览一](preview/01.png) · [角色四向总览二](preview/02.png) · [安装清单](manifest.json) · [逐帧验证](render-evidence.json) · [隔离回执](fixture-receipt.json)

在仓库根目录用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-npack-ritual-polearms-and-charms-v1/prepare.py --check --fixture
```
