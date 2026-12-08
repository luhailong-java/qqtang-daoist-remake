# 金叶灵伴与乌云灵伴的四向站走

这两款使用原生配置中登记的同编号原创模型头像。金叶灵伴保留金色绒毛和青玉领带，乌云灵伴保留乌墨卷毛、象牙色脸和小块碧玉。按面向从同一图投影侧脸和背部材质，再将每帧与原生身体和落地影的测量位置配准。保留精确的帧窗、方向、复帧、镜像和编码。

| 原生模型 | 现有原创原画 | 原生预览 |
| --- | --- | --- |
| 4 金叶灵伴，16 位站立及 24 位行走 | [同编号商城原画](../../native-client-ui/extra-icons-v1/painted-cells/class-023.png) · [回溯记录](../../native-client-ui/extra-icons-v1/painted-cells/class-023.png.provenance.json) | [站立](4/stand/contact.png) · [行走](4/walk/contact.png) |
| 6 乌云灵伴，24 位站立及 24 位行走 | [同编号商城原画](../../native-client-ui/extra-icons-v1/painted-cells/class-024.png) · [回溯记录](../../native-client-ui/extra-icons-v1/painted-cells/class-024.png.provenance.json) | [站立](6/stand/contact.png) · [行走](6/walk/contact.png) |

四个松散路径共 88 位，通过编码回读、隔离安装、重复应用和逐字节恢复。模型只在相应宠物类型符合升级条件时走这些路径，实际宠物升级、召唤和跟随待实机验收。 [等级和类型证据](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

在仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-pets-two-more-v1/prepare.py --check
```
