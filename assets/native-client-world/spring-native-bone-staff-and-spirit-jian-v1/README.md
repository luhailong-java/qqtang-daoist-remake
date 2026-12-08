# 骨铃杖与紫霄灵剑

两件背饰沿用已入库的原创商品设计，分别独立绘制三个可见角度。西向按原生镜像登记对齐。骨铃杖在侧向收窄骨首和玉环，在背向与迎面保留菱形缀饰。紫霄灵剑保留紫白锋、如意玉护手与紫绦，侧向将护手和剑锋压窄，避免挡住脸部。

| 商品与原生槽位 | ImageGen 实际上传参考 | 透明原画与回执 | 原生读回 |
| --- | --- | --- | --- |
| 4164 骨铃杖（npack265） | [商品原画的骨首、铜饰与缀玉](../../native-client-ui/npack-extra-v1/painted-cells/class-159.png) | [原画](4164/master.png) · [生成回执](4164/master.png.generation.json) · [提示词](4164/prompt.txt) | [站立](4164/stand-contact.png) · [行走](4164/walk-contact.png) |
| 4511 紫霄灵剑（npack282） | [商品原画的如意护手、紫绦和剑锋](../../native-client-ui/npack-extra-v1/painted-cells/class-175.png) | [原画](4511/master.png) · [生成回执](4511/master.png.generation.json) · [提示词](4511/prompt.txt) | [站立](4511/stand-contact.png) · [行走](4511/walk-contact.png) |

4 条原生站走路径合计 96 个帧位。逐帧验证原生挂点、复帧、镜像和脸部遮盖。隔离安装、重复应用和字节恢复已验证。实机佩戴待验收。[安装清单](manifest.json) · [逐帧记录](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-bone-staff-and-spirit-jian-v1/prepare.py --check --fixture
```
