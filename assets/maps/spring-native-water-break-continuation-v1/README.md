# 水域与练习场道具的爆毁状态

六条有正生命期的爆毁资源共 22 帧，用于 29 张地图中 432 处实际放置。水域的四种道具沿用已装站立画稿的造型和配色。练习场的两种金鱼像在原包使用与水域逐字节相同的站立、爆毁资源，已装站立画稿也逐字节一致，因此共用各自的原创爆毁母图。

| 图元和用途 | 原生解码帧 |
| --- | --- |
| 5003 水域杯冠金鱼像，裂纹贯穿额冠与鱼面后落成金片 | [初裂](5003/die-00.png) · [断裂](5003/die-01.png) · [坍塌](5003/die-02.png) · [落地](5003/die-03.png) |
| 5004 水域叶冠金鱼像，金叶和橙冠分裂 | [初裂](5004/die-00.png) · [断裂](5004/die-01.png) · [坍塌](5004/die-02.png) · [落地](5004/die-03.png) |
| 5014 水域金珊瑚，带云旋的枝节折断并沉低 | [初裂](5014/die-00.png) · [折落](5014/die-01.png) · [落地](5014/die-02.png) |
| 5029 水域箍木桶，铜箍翘起后随木块崩散 | [初裂](5029/die-00.png) · [箍起](5029/die-01.png) · [落地](5029/die-02.png) |
| 15003 练习场杯冠金鱼像，含教程一 | [初裂](15003/die-00.png) · [断裂](15003/die-01.png) · [坍塌](15003/die-02.png) · [落地](15003/die-03.png) |
| 15004 练习场叶冠金鱼像，用于教程一 | [初裂](15004/die-00.png) · [断裂](15004/die-01.png) · [坍塌](15004/die-02.png) · [落地](15004/die-03.png) |

创作使用内置图像工具。四次分别附入项目拥有的对应站立画稿和[已完成的水符爆毁母版](../spring-native-water-field-props-v1/water-seal/break-master.png)。站立画稿确定造型、色彩与视角，水符母版提供碎裂节奏和块面参考。逐张母图与生成记录见 [5003 母图](5003-master.png) · [5003 生成记录](5003-master.png.generation.json) · [5004 母图](5004-master.png) · [5004 生成记录](5004-master.png.generation.json) · [5014 母图](5014-master.png) · [5014 生成记录](5014-master.png.generation.json) · [5029 母图](5029-master.png) · [5029 生成记录](5029-master.png.generation.json)。实际内置型号与画质由宿主管理，工具未披露参数。

逐帧检查了原生偏移、非像素区、透明边界和可见面积。A8、A32 外接框每边偏差不超过 1 像素，可见面积偏差不超过 12%。已在隔离夹具验证安装、重复应用和字节恢复。可运行 `python -B assets/maps/spring-native-water-break-continuation-v1/prepare.py --check --fixture` 重放。实机观感待验收。 [原生解码预览](native-contact.png) · [逐帧证据及实际地图放置](art-evidence.json) · [隔离验收回执](water-break-continuation-fixture-v1/fixture-receipt.json)
