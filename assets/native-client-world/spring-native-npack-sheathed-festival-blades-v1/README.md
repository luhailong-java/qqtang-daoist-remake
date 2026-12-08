# 剑鞘、双剑和弯刃背饰

库房原画决定材质与配色，内置 ImageGen 绘制东、北、南三个方向的透明母图，西向沿用原生镜像关系。窄侧的象牙剑鞘保留红绦与金饰。紫纹重剑的挥动余影和双玉剑的流火分别装配在兵器后方。

| 物品 | 生成时实际传入的库房原画 | 透明母图与用途 | 原生合成逐帧图 |
| --- | --- | --- | --- |
| 134 象牙金鞘 | [class-004.png](../../native-client-ui/npack-extra-v1/painted-cells/class-004.png) | [母图 A 第一行](atlas-a.png)，白鞘、金饰、朱绦 | [站立](134/stand-contact.png) · [行走](134/walk-contact.png) |
| 135 碧玉弯月双剑 | [class-005.png](../../native-client-ui/npack-extra-v1/painted-cells/class-005.png) | [母图 A 第二行](atlas-a.png)，双弧刃和玉柄 | [站立](135/stand-contact.png) · [行走](135/walk-contact.png) |
| 434 紫柄云纹曲剑 | [class-020.png](../../native-client-ui/npack-extra-v1/painted-cells/class-020.png) | [母图 A 第三行](atlas-a.png)，蓝白 S 形剑刃 | [站立](434/stand-contact.png) · [行走](434/walk-contact.png) |
| 458 青玉钩刀 | [class-023.png](../../native-client-ui/npack-extra-v1/painted-cells/class-023.png) | [母图 A 第四行](atlas-a.png)，碧玉钩刃与卷金护手 | [站立](458/stand-contact.png) · [行走](458/walk-contact.png) |
| 2107 紫纹银脊重剑 | [class-093.png](../../native-client-ui/npack-extra-v1/painted-cells/class-093.png) | [母图 B 第一行](atlas-b.png)，银脊、紫纹、金护手 | [站立](2107/stand-contact.png) · [行走](2107/walk-contact.png) |
| 2382 错金双玉剑 | [class-107.png](../../native-client-ui/npack-extra-v1/painted-cells/class-107.png) | [母图 B 第二行](atlas-b.png)，交叉双刃与温金流火 | [站立](2382/stand-contact.png) · [行走](2382/walk-contact.png) |
| 3832 金扣翡翠鞘 | [class-144.png](../../native-client-ui/npack-extra-v1/painted-cells/class-144.png) | [母图 B 第三行](atlas-b.png)，金包边、翡翠和长红穗 | [站立](3832/stand-contact.png) · [行走](3832/walk-contact.png) |
| 4648 银脊紫玉牙刀 | [class-178.png](../../native-client-ui/npack-extra-v1/painted-cells/class-178.png) | [母图 B 第四行](atlas-b.png)，紫色刀腹、两颗背齿和浅色穗带 | [站立](4648/stand-contact.png) · [行走](4648/walk-contact.png) |

[母图 A 生成记录与提示词](atlas-a.generation.json) · [母图 B 生成记录与提示词](atlas-b.generation.json)

共 16 条原生文件和 364 个帧位。134 保留 75×52 原生画布。4648 保留 BGRA 像素格式和四帧站立、二十四帧行走的独立帧组。其余条目沿用各自原生画窗、帧偏移、像素编码和复帧关系。关羽、赵云的 Alpha 32／128 面部遮挡经过 2796 次帧位比对。隔离应用、逐字节回读、重复应用与还原均通过。实机佩戴和走动节拍待走查。

[角色四方向总览一](preview/01.png) · [角色四方向总览二](preview/02.png) · [安装清单](manifest.json) · [原生格式](source-contract.json) · [逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

在仓库根目录用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-npack-sheathed-festival-blades-v1/prepare.py --check --fixture
```
