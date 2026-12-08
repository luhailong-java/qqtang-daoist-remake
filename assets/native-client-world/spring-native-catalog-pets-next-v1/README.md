# 原生灵伴路线和粉桂灵伴站走

固定宠物配置登记 79 个类型和 124 个模型。原生客户端按宠物类型查找 `Pet<类型>`，由当前等级向前查第一个非零模型编号，房间读取对应站立图。固定资料收录 248 条站走路径。对照 6,783 图形的隔离候选，核验时已装原创世界宠物路径为 0。48 项宠物卡类商城登记里，有 10 项能按可交易宠物登记的精确名称衔接到模型类型。报告保留各项查找证据和真实的分级关系。 [复验脚本](audit.py)

本批完成模型 2 的 16 位站立和 24 位行走，适用于类型 25001、25002、25003、25004 达到第 7 级后的粉桂灵伴。世界外观沿用该模型已经装入的同编号原创头像。侧方和背方以同一幅画的桃粉脸颊绒毛投影，正面保留原画，左向沿用原生精确镜像。跳跃采用原生身体位置，地面影为本批绘制。 [实际原画](../../native-client-ui/extra-icons-v1/painted-cells/class-018.png) · [原画来源](../../native-client-ui/extra-icons-v1/painted-cells/class-018.png.provenance.json) · [站立回读](model-2/stand/contact.png) · [行走回读](model-2/walk/contact.png)

两条路径通过编码、逐帧复验、隔离安装、重复安装和逐字节恢复。固定模型 100 的压包与松散版本均存在，首批覆盖范围为单一松散路径的第 7 级模型 2。商城卡片与同编号的模型头像各有独立登记。低阶和其余灵伴的四向世界画与实机召唤、跟随、进房显示仍待验收。 [安装清单](overlay/manifest.json) · [类型与逐图来源](overlay/route-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

在仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-pets-next-v1/prepare.py --check
```
